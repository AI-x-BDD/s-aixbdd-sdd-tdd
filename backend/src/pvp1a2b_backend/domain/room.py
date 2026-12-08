"""房間：兩位玩家從配對、準備到對戰結束的所有規則都在這裡。

這裡只有純 Python，不知道資料庫，也不知道 HTTP。
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum

from .errors import NotAllowedNow
from .rules import Score, parse_number

PlayerId = int


class RoomStatus(StrEnum):
    WAITING = "waiting"  # 只有房主，等對手輸入同一組配對碼
    PREPARING = "preparing"  # 兩人到齊，各自設定答案並準備
    PLAYING = "playing"  # 對戰中，輪流猜測
    FINISHED = "finished"  # 分出勝負
    CLOSED = "closed"  # 沒有人了


class EndReason(StrEnum):
    GUESSED = "guessed"  # 有人猜到 4A
    OPPONENT_LEFT = "opponent_left"  # 對手離開或斷線


@dataclass(frozen=True)
class Player:
    id: PlayerId
    nickname: str


@dataclass
class Seat:
    """一位玩家在這間房裡的狀態。"""

    player: Player
    last_seen_at: datetime
    secret: str | None = None
    ready: bool = False


@dataclass(frozen=True)
class GuessRecord:
    player: Player
    number: str
    score: Score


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

    # ---- 查詢 ----

    def has_player(self, player_id: PlayerId) -> bool:
        return any(seat.player.id == player_id for seat in self.seats)

    def seat_of(self, player_id: PlayerId) -> Seat:
        return next(seat for seat in self.seats if seat.player.id == player_id)

    def opponent_of(self, player_id: PlayerId) -> Seat:
        return next(seat for seat in self.seats if seat.player.id != player_id)

    def can_start(self, player_id: PlayerId) -> bool:
        """房主、兩人到齊、都已準備，才可以開始（FR-013）。"""
        return (
            player_id == self.host_id
            and self.status == RoomStatus.PREPARING
            and len(self.seats) == 2
            and all(seat.ready for seat in self.seats)
        )

    # ---- 準備 ----

    def set_secret(self, player_id: PlayerId, secret: str) -> None:
        """設定秘密答案；改答案會取消準備（FR-011、FR-012）。"""
        seat = self.seat_of(player_id)
        seat.secret = parse_number(secret)
        seat.ready = False

    def get_ready(self, player_id: PlayerId) -> None:
        """設好答案才可以準備（FR-012）。"""
        seat = self.seat_of(player_id)
        if seat.secret is None:
            raise NotAllowedNow("請先設定秘密答案")
        seat.ready = True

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
