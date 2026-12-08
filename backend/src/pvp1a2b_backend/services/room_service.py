"""房間的使用案例：每個方法是玩家的一個操作。

流程都一樣：鎖住房間 → 交給 Room 執行規則 → 存檔。
"""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta

from ..domain.errors import NotFound
from ..domain.room import Player, Room, RoomStatus
from ..persistence.room_store import RoomStore


class RoomService:
    def __init__(self, rooms: RoomStore, disconnect_timeout: timedelta):
        self._rooms = rooms
        self._disconnect_timeout = disconnect_timeout

    def look(self, player: Player, room_id: int) -> Room:
        """看房間的最新狀態（前端輪詢時呼叫）。"""
        with self._room_of(player, room_id) as room:
            return room

    def set_secret(self, player: Player, room_id: int, secret: str) -> Room:
        with self._room_of(player, room_id) as room:
            room.set_secret(player.id, secret)
        return room

    def get_ready(self, player: Player, room_id: int) -> Room:
        with self._room_of(player, room_id) as room:
            room.get_ready(player.id)
        return room

    def start(self, player: Player, room_id: int) -> Room:
        with self._room_of(player, room_id) as room:
            room.start(player.id, datetime.now())
        return room

    def guess(self, player: Player, room_id: int, number: str) -> Room:
        with self._room_of(player, room_id) as room:
            room.guess(player.id, number)
        return room

    def leave(self, player: Player, room_id: int) -> None:
        self._check_in(player, room_id)
        with self._rooms.transaction() as rooms:
            room = rooms.get(room_id)
            room.leave(player.id)
            if room.status == RoomStatus.WAITING:
                other = rooms.find_waiting(room.code)
                if other is not None:
                    room.move_waiting_player_to(other, datetime.now())

    @contextmanager
    def _room_of(self, player: Player, room_id: int) -> Iterator[Room]:
        """先報到，再鎖住房間交給呼叫者修改，結束時存檔。"""
        self._check_in(player, room_id)
        with self._rooms.transaction() as rooms:
            yield rooms.get(room_id)

    def _check_in(self, player: Player, room_id: int) -> None:
        """玩家每次操作房間都先報到，並單獨存檔。

        操作失敗時，報到的結果（例如判對手斷線）仍然保留。
        """
        with self._rooms.transaction() as rooms:
            room = rooms.get(room_id)
            if room is None or not room.has_player(player.id):
                raise NotFound("找不到這間房間，請重新輸入配對碼")
            room.check_in(player.id, datetime.now(), self._disconnect_timeout)
