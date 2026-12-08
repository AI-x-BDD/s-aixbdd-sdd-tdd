"""房間內的玩家操作：改變房間狀態，由 Repository.update_room 鎖定並存檔。"""

import random
from datetime import datetime, timedelta

from .domain.errors import NotAllowedNow, NotHost
from .models import GuessRow, MemberRow, RoomRow
from .domain.rules import parse_number, score


def _member(room: RoomRow, player_id: int) -> MemberRow:
    return next(m for m in room.members if m.player_id == player_id)


def set_secret(room: RoomRow, player_id: int, secret: str) -> None:
    member = _member(room, player_id)
    member.secret = parse_number(secret)
    member.ready = False


def ready(room: RoomRow, player_id: int) -> None:
    member = _member(room, player_id)
    if member.secret is None:
        raise NotAllowedNow("請先設定秘密答案")
    member.ready = True


def can_start(room: RoomRow, player_id: int) -> bool:
    return (
        room.host_id == player_id
        and room.status == "preparing"
        and len(room.members) == 2
        and all(m.ready for m in room.members)
    )


def start(room: RoomRow, player_id: int) -> None:
    if room.host_id != player_id:
        raise NotHost("只有房主可以開始遊戲，請等待房主開始")
    if not can_start(room, player_id):
        raise NotAllowedNow("請等對手準備好再開始")
    room.set_status("playing")
    for m in room.members:  # 開局前的閒置不算斷線
        m.last_seen_at = datetime.now()
    room.first_player_id = random.choice(room.members).player_id
    room.turn_player_id = room.first_player_id


def guess(room: RoomRow, player_id: int, guess: str) -> None:
    if room.status == "finished":
        raise NotAllowedNow("遊戲已經結束")
    if room.status != "playing":
        raise NotAllowedNow("遊戲還沒開始")
    if room.turn_player_id != player_id:
        raise NotAllowedNow("還沒輪到你")
    guess = parse_number(guess)
    opponent = next(m for m in room.members if m.player_id != player_id)
    result = score(opponent.secret, guess)
    room.guesses.append(GuessRow(player_id=player_id, guess=guess, a=result.a, b=result.b))
    room.turn_player_id = opponent.player_id
    if result.is_all_correct:
        finish(room, winner_id=player_id, reason="guessed")


def finish(room: RoomRow, winner_id: int, reason: str) -> None:
    room.revealed_secrets = ",".join(f"{m.player_id}:{m.secret}" for m in room.members)
    room.set_status("finished")
    room.winner_id = winner_id
    room.end_reason = reason
    room.turn_player_id = None


def heartbeat(room: RoomRow, player_id: int, timeout_seconds: float) -> None:
    """記錄玩家還在線上；對戰中對手超過時限沒有動靜，就判對手離開（FR-006）。"""
    now = datetime.now()
    _member(room, player_id).last_seen_at = now
    if room.status != "playing":
        return
    opponent = next(m for m in room.members if m.player_id != player_id)
    if now - opponent.last_seen_at > timedelta(seconds=timeout_seconds):
        finish(room, winner_id=player_id, reason="opponent_left")
