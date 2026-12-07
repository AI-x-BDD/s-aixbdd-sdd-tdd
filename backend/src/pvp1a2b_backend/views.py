"""把房間狀態轉成某位玩家看得到的內容。"""

from .actions import can_start
from .models import RoomRow


def room_view(room: RoomRow, viewer_id: int) -> dict:
    me = next(m for m in room.members if m.player_id == viewer_id)
    return {
        "id": room.id,
        "code": room.code,
        "status": room.status,
        "host_id": room.host_id,
        "players": [
            {"id": m.player_id, "nickname": m.player.nickname, "ready": m.ready}
            for m in room.members
        ],
        "my_secret": me.secret,
        "can_start": can_start(room, viewer_id),
        "game": _game_view(room) if room.first_player_id else None,
    }


def _game_view(room: RoomRow) -> dict:
    return {
        "first_player_id": room.first_player_id,
        "turn_player_id": room.turn_player_id,
        "guesses": [
            {
                "player_id": g.player_id,
                "nickname": g.player.nickname,
                "guess": g.guess,
                "a": g.a,
                "b": g.b,
            }
            for g in room.guesses
        ],
        "winner_id": room.winner_id,
        "end_reason": room.end_reason,
        "secrets": _revealed(room.revealed_secrets),
    }


def _revealed(text: str | None) -> dict[str, str] | None:
    if text is None:
        return None
    return dict(pair.split(":") for pair in text.split(","))
