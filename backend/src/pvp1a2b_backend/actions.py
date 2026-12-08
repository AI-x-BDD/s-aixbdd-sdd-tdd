"""房間內的玩家操作：改變房間狀態，由 Repository.update_room 鎖定並存檔。"""

from datetime import datetime, timedelta

from .models import MemberRow, RoomRow


def _member(room: RoomRow, player_id: int) -> MemberRow:
    return next(m for m in room.members if m.player_id == player_id)


def can_start(room: RoomRow, player_id: int) -> bool:
    return (
        room.host_id == player_id
        and room.status == "preparing"
        and len(room.members) == 2
        and all(m.ready for m in room.members)
    )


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
