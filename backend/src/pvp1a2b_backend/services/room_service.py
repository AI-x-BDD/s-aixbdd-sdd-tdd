"""房間的使用案例：每個方法是玩家的一個操作。

流程都一樣：玩家報到 → 鎖住房間 → 交給 Room 執行規則 → 存檔。
業務規則都在 domain.Room，這裡只負責「什麼時候鎖、鎖哪幾間、什麼時候存」。
"""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta

from ..domain.errors import NotFound
from ..domain.player import Player
from ..domain.room import Room
from ..domain.rules import parse_match_code
from ..persistence.room_store import ConcurrentUpdate, RoomStore

MATCH_ATTEMPTS = 10


class RoomService:
    def __init__(self, rooms: RoomStore, disconnect_timeout: timedelta):
        self._rooms = rooms
        self._disconnect_timeout = disconnect_timeout

    def match(self, player: Player, code: str) -> Room:
        """加入同配對碼的等待中房間；沒有的話開一間新房（FR-008～FR-010）。

        兩人同時用同一組新配對碼開房時，只有一人開房成功，另一人重試後加入那間房。
        """
        code = parse_match_code(code)
        for _ in range(MATCH_ATTEMPTS):
            try:
                return self._join_or_open(player, code)
            except ConcurrentUpdate:
                continue
        raise RuntimeError(f"配對碼 {code} 重試 {MATCH_ATTEMPTS} 次仍失敗")

    def _join_or_open(self, player: Player, code: str) -> Room:
        now = datetime.now()
        with self._rooms.transaction() as rooms:
            room = rooms.find_waiting(code)
            if room is None:
                room = Room.open(code, host=player, now=now)
                rooms.add(room)
            else:
                room.join(player, now)
        return room

    def current_room(self, player: Player) -> Room:
        """玩家目前所在的房間；被系統移到別的房間時也會跟過去（FR-016）。"""
        room_id = self._rooms.current_room_id(player.id)
        if room_id is None:
            raise NotFound("你還沒有進入房間，請輸入配對碼")
        return self.look(player, room_id)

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

    def use_triple_guess(self, player: Player, room_id: int) -> Room:
        with self._room_of(player, room_id) as room:
            room.use_triple_guess(player.id)
        return room

    def change_secret(self, player: Player, room_id: int, secret: str) -> Room:
        with self._room_of(player, room_id) as room:
            room.change_secret(player.id, secret)
        return room

    def send_message(self, player: Player, room_id: int, text: str) -> Room:
        with self._room_of(player, room_id) as room:
            room.send_message(player.id, text)
        return room

    def leave(self, player: Player, room_id: int) -> None:
        self._check_in(player, room_id)
        with self._rooms.transaction() as rooms:
            room = rooms.get(room_id)
            room.leave(player.id)
            if not room.is_waiting_for_opponent:
                return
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
