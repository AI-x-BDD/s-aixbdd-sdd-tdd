"""房間：兩位玩家從配對、準備到對戰結束的所有規則都在這裡。

這裡只有純 Python，不知道資料庫，也不知道 HTTP。
"""

import random
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum

from .errors import InvalidInput, NotAllowedNow, NotHost
from .player import Player, PlayerId
from .rules import Score, parse_number, score


TRIPLE_GUESSES = 3


class RoomStatus(StrEnum):
    WAITING = "waiting"  # 只有房主，等對手輸入同一組配對碼
    PREPARING = "preparing"  # 兩人到齊，各自設定答案並準備
    PLAYING = "playing"  # 對戰中，輪流猜測
    FINISHED = "finished"  # 分出勝負
    CLOSED = "closed"  # 沒有人了


class EndReason(StrEnum):
    GUESSED = "guessed"  # 有人猜到 4A
    OPPONENT_LEFT = "opponent_left"  # 對手離開或斷線


@dataclass
class Seat:
    """一位玩家在這間房裡的狀態。"""

    player: Player
    last_seen_at: datetime
    secret: str | None = None
    ready: bool = False


class SkillKind(StrEnum):
    TRIPLE_GUESS = "triple_guess"  # 連猜三次
    CHANGE_SECRET = "change_secret"  # 更改答案


@dataclass
class SkillUse:
    """一位玩家用過的一個技能。"""

    player_id: PlayerId
    skill: SkillKind
    guess_count: int  # 使用時本局已有的猜測數
    stun_pending: bool = False
    id: int | None = None


@dataclass(frozen=True)
class GuessRecord:
    player: Player
    number: str
    score: Score


@dataclass(frozen=True)
class ChatMessage:
    player: Player
    text: str


@dataclass
class Room:
    code: str
    status: RoomStatus
    host_id: PlayerId
    seats: list[Seat]
    id: int | None = None
    guesses: list[GuessRecord] = field(default_factory=list)
    first_player_id: PlayerId | None = None
    turn_player_id: PlayerId | None = None
    winner_id: PlayerId | None = None
    end_reason: EndReason | None = None
    revealed_secrets: dict[PlayerId, str] | None = None
    messages: list[ChatMessage] = field(default_factory=list)
    departed: set[PlayerId] = field(default_factory=set)
    skill_uses: list[SkillUse] = field(default_factory=list)

    @classmethod
    def open(cls, code: str, host: Player, now: datetime) -> "Room":
        """用配對碼開一間新房，開房的玩家是房主，等待對手（FR-009、FR-010）。"""
        return cls(
            code=code,
            status=RoomStatus.WAITING,
            host_id=host.id,
            seats=[Seat(host, last_seen_at=now)],
        )

    # ---- 查詢 ----

    @property
    def is_waiting_for_opponent(self) -> bool:
        return self.status == RoomStatus.WAITING

    def has_player(self, player_id: PlayerId) -> bool:
        return any(seat.player.id == player_id for seat in self.seats)

    def seat_of(self, player_id: PlayerId) -> Seat:
        return next(seat for seat in self.seats if seat.player.id == player_id)

    def opponent_of(self, player_id: PlayerId) -> Seat:
        return next(seat for seat in self.seats if seat.player.id != player_id)

    @property
    def opponent_has_left(self) -> bool:
        """對戰中離開、斷線，或結束後離開，聊天室就只能看不能傳。"""
        return self.end_reason == EndReason.OPPONENT_LEFT or bool(self.departed)

    def can_start(self, player_id: PlayerId) -> bool:
        """房主、兩人到齊、都已準備，才可以開始（FR-013）。"""
        return (
            player_id == self.host_id
            and self.status == RoomStatus.PREPARING
            and len(self.seats) == 2
            and all(seat.ready for seat in self.seats)
        )

    # ---- 進出房間 ----

    def join(self, player: Player, now: datetime, secret: str | None = None) -> None:
        """第二位玩家加入，兩人開始準備（FR-008）。"""
        self.seats.append(Seat(player, last_seen_at=now, secret=secret))
        self.status = RoomStatus.PREPARING

    def leave(self, player_id: PlayerId) -> None:
        """玩家離開房間（FR-006、FR-016）。

        - 對戰中離開：對手獲勝。
        - 開局前離開：留下的玩家成為房主，清除準備，回到等待對手。
        - 最後一個人離開：房間關閉。
        """
        if self.status == RoomStatus.FINISHED:
            self.departed.add(player_id)  # 座位保留給結束畫面，只記下他走了
            return
        if self.status == RoomStatus.PLAYING:
            winner = self.opponent_of(player_id).player.id
            self._finish(winner_id=winner, reason=EndReason.OPPONENT_LEFT)
            return
        self.seats.remove(self.seat_of(player_id))
        if not self.seats:
            self.status = RoomStatus.CLOSED
            return
        self.messages.clear()  # 下一位對手不該看到這段對話
        remaining = self.seats[0]
        remaining.ready = False
        self.host_id = remaining.player.id
        self.status = RoomStatus.WAITING

    def move_waiting_player_to(self, other: "Room", now: datetime) -> None:
        """同一組配對碼只能有一間等待中的房間（FR-009、FR-016）：

        把這間房裡等待的玩家移到另一間等待中的房間，這間關閉。
        """
        seat = self.seats.pop()
        self.status = RoomStatus.CLOSED
        other.join(seat.player, now, secret=seat.secret)

    # ---- 準備 ----

    def set_secret(self, player_id: PlayerId, secret: str) -> None:
        """設定秘密答案；改答案會取消準備（FR-011、FR-012）。"""
        if self.status == RoomStatus.PLAYING:
            raise NotAllowedNow("遊戲已經開始，不能再設定答案")
        if self.status == RoomStatus.FINISHED:
            raise NotAllowedNow("遊戲已經結束")
        seat = self.seat_of(player_id)
        seat.secret = parse_number(secret)
        seat.ready = False

    def get_ready(self, player_id: PlayerId) -> None:
        """設好答案才可以準備（FR-012）。"""
        seat = self.seat_of(player_id)
        if seat.secret is None:
            raise NotAllowedNow("請先設定秘密答案")
        seat.ready = True

    def start(
        self,
        player_id: PlayerId,
        now: datetime,
        pick_first: Callable[[list[PlayerId]], PlayerId] = random.choice,
    ) -> None:
        """房主開始遊戲，系統隨機決定先手（FR-001、FR-013）。"""
        if player_id != self.host_id:
            raise NotHost("只有房主可以開始遊戲，請等待房主開始")
        if not self.can_start(player_id):
            raise NotAllowedNow("請等對手準備好再開始")
        self.status = RoomStatus.PLAYING
        for seat in self.seats:  # 開局前的閒置不算斷線
            seat.last_seen_at = now
        self.first_player_id = pick_first([seat.player.id for seat in self.seats])
        self.turn_player_id = self.first_player_id

    # ---- 技能 ----

    def use_triple_guess(self, player_id: PlayerId) -> None:
        """使用後這一回合可以猜三次（FR-001）。"""
        self._require_turn_of(player_id)
        self._require_no_skill_this_turn(player_id)
        self._require_skill_unused(player_id, SkillKind.TRIPLE_GUESS)
        self._record_skill_use(player_id, SkillKind.TRIPLE_GUESS)

    def change_secret(self, player_id: PlayerId, secret: str) -> None:
        """對戰中換成新答案；檢查都通過才算用過（FR-005、FR-006）。"""
        self._require_turn_of(player_id)
        self._require_no_skill_this_turn(player_id)
        self._require_skill_unused(player_id, SkillKind.CHANGE_SECRET)
        seat = self.seat_of(player_id)
        secret = parse_number(secret)
        if secret == seat.secret:
            raise InvalidInput("新答案要和目前的答案不同")
        self._record_skill_use(player_id, SkillKind.CHANGE_SECRET)
        seat.secret = secret

    def _require_no_skill_this_turn(self, player_id: PlayerId) -> None:
        """一回合只能用一個技能：用過後還沒換人就是同一回合（FR-010）。"""
        used_since_last_guess = any(
            use.player_id == player_id and use.guess_count == len(self.guesses)
            for use in self.skill_uses
        )
        if used_since_last_guess or self._triple_guesses_left(player_id) > 0:
            raise NotAllowedNow("一回合只能用一個技能")

    def _require_skill_unused(self, player_id: PlayerId, skill: SkillKind) -> None:
        """每個技能每局只能用一次（FR-009）。"""
        if self._skill_use_of(player_id, skill) is not None:
            raise NotAllowedNow("這個技能已用過")

    def _record_skill_use(self, player_id: PlayerId, skill: SkillKind) -> None:
        self.skill_uses.append(SkillUse(player_id, skill, len(self.guesses)))

    def available_skills_of(self, player_id: PlayerId) -> list[SkillKind]:
        """玩家這一局還沒用過的技能（FR-009）。"""
        return [
            skill for skill in SkillKind if self._skill_use_of(player_id, skill) is None
        ]

    @property
    def triple_guess_remaining(self) -> int | None:
        """進行中的連猜還可以猜幾次；沒有進行中的連猜時是 None（FR-001）。"""
        return self._triple_guesses_left(self.turn_player_id) or None

    def _triple_guesses_left(self, player_id: PlayerId) -> int:
        """連猜三次還可以猜幾次；沒有在連猜時是 0。"""
        use = self._skill_use_of(player_id, SkillKind.TRIPLE_GUESS)
        if use is None:
            return 0
        return max(0, TRIPLE_GUESSES - (len(self.guesses) - use.guess_count))

    def _skill_use_of(self, player_id: PlayerId, skill: SkillKind) -> SkillUse | None:
        """玩家這個技能的使用紀錄；還沒用過是 None。"""
        for use in self.skill_uses:
            if use.player_id == player_id and use.skill == skill:
                return use
        return None

    # ---- 對戰 ----

    def guess(self, player_id: PlayerId, number: str) -> None:
        """輪到的玩家猜對手的答案；猜到 4A 就獲勝，否則換對手（FR-002～FR-005）。"""
        self._require_turn_of(player_id)
        number = parse_number(number)
        is_last_of_triple = self._triple_guesses_left(player_id) == 1
        result = score(self.opponent_of(player_id).secret, number)
        self.guesses.append(GuessRecord(self.seat_of(player_id).player, number, result))
        if result.is_all_correct:
            self._finish(winner_id=player_id, reason=EndReason.GUESSED)
        elif self._triple_guesses_left(player_id) == 0:
            if is_last_of_triple:  # 連猜用完，下一個回合停牌（FR-003）
                use = self._skill_use_of(player_id, SkillKind.TRIPLE_GUESS)
                use.stun_pending = True
            self._pass_turn()

    def _pass_turn(self) -> None:
        """換對手；輪到的玩家有待執行的停牌時，跳過他的回合再換下一位（FR-003）。"""
        self.turn_player_id = self.opponent_of(self.turn_player_id).player.id
        use = self._skill_use_of(self.turn_player_id, SkillKind.TRIPLE_GUESS)
        if use is not None and use.stun_pending:
            use.stun_pending = False
            self._pass_turn()

    def _require_turn_of(self, player_id: PlayerId) -> None:
        if self.status == RoomStatus.FINISHED:
            raise NotAllowedNow("遊戲已經結束")
        if self.status != RoomStatus.PLAYING:
            raise NotAllowedNow("遊戲還沒開始")
        if self.turn_player_id != player_id:
            raise NotAllowedNow("還沒輪到你")

    # ---- 聊天 ----

    def send_message(self, player_id: PlayerId, text: str) -> None:
        if self.is_waiting_for_opponent:
            raise NotAllowedNow("請等對手加入再聊天")
        if not text.strip() or len(text) > 100:
            raise InvalidInput("請輸入 1 到 100 個字的訊息")
        if self.opponent_has_left:
            raise NotAllowedNow("對手已離開，不能再傳訊息")
        self.messages.append(ChatMessage(self.seat_of(player_id).player, text))

    # ---- 在線判定 ----

    def check_in(self, player_id: PlayerId, now: datetime, timeout: timedelta) -> None:
        """玩家報到；對戰中對手超過時限沒有報到，就判對手離開（FR-006）。"""
        self.seat_of(player_id).last_seen_at = now
        if self.status != RoomStatus.PLAYING:
            return
        if now - self.opponent_of(player_id).last_seen_at > timeout:
            self._finish(winner_id=player_id, reason=EndReason.OPPONENT_LEFT)

    # ---- 結束 ----

    def _finish(self, winner_id: PlayerId, reason: EndReason) -> None:
        """結束遊戲，並公開雙方答案（FR-005、FR-015）。"""
        self.status = RoomStatus.FINISHED
        self.winner_id = winner_id
        self.end_reason = reason
        self.turn_player_id = None
        self.revealed_secrets = {seat.player.id: seat.secret for seat in self.seats}
