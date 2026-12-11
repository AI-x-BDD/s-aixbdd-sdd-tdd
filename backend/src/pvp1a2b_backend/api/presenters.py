"""把房間轉成某位玩家看得到的 JSON；遊戲結束前不會出現對手的答案（FR-015）。"""

from ..domain.player import PlayerId
from ..domain.room import Room


def present_room(room: Room, viewer_id: PlayerId) -> dict:
    return {
        "id": room.id,
        "code": room.code,
        "status": room.status,
        "host_id": room.host_id,
        "players": [
            {"id": seat.player.id, "nickname": seat.player.nickname, "ready": seat.ready}
            for seat in room.seats
        ],
        "my_secret": room.seat_of(viewer_id).secret,
        "can_start": room.can_start(viewer_id),
        "game": _present_game(room) if room.first_player_id else None,
        "opponent_left": room.opponent_has_left,
        "messages": [
            {"player_id": m.player.id, "nickname": m.player.nickname, "text": m.text}
            for m in room.messages
        ],
    }


def _present_game(room: Room) -> dict:
    return {
        "first_player_id": room.first_player_id,
        "turn_player_id": room.turn_player_id,
        "guesses": [
            {
                "player_id": record.player.id,
                "nickname": record.player.nickname,
                "guess": record.number,
                "a": record.score.a,
                "b": record.score.b,
            }
            for record in room.guesses
        ],
        "winner_id": room.winner_id,
        "end_reason": room.end_reason,
        "secrets": _present_secrets(room.revealed_secrets),
        "skill_uses": [
            {
                "id": use.id,
                "player_id": use.player_id,
                "nickname": room.seat_of(use.player_id).player.nickname,
                "skill": use.skill,
                "guess_count": use.guess_count,
                "stun_pending": use.stun_pending,
            }
            for use in room.skill_uses
        ],
        "available_skills": {
            str(seat.player.id): room.available_skills_of(seat.player.id)
            for seat in room.seats
        },
        "triple_guess_remaining": room.triple_guess_remaining,
    }


def _present_secrets(secrets: dict[PlayerId, str] | None) -> dict[str, str] | None:
    if secrets is None:
        return None
    return {str(player_id): secret for player_id, secret in secrets.items()}
