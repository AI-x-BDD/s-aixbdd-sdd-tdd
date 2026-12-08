"""房間內的玩家操作：改變房間狀態，由 Repository.update_room 鎖定並存檔。"""

from .models import RoomRow


def can_start(room: RoomRow, player_id: int) -> bool:
    return (
        room.host_id == player_id
        and room.status == "preparing"
        and len(room.members) == 2
        and all(m.ready for m in room.members)
    )

