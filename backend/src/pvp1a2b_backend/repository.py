"""資料持久化層：所有 MySQL 存取都經過這裡。"""

import secrets
from collections.abc import Callable
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session, sessionmaker

from .actions import finish
from .models import MemberRow, PlayerRow, RoomRow


class Repository:
    def __init__(self, session_factory: sessionmaker[Session]):
        self._sessions = session_factory

    def create_player(self, nickname: str) -> PlayerRow:
        with self._sessions.begin() as s:
            row = PlayerRow(nickname=nickname, token=secrets.token_hex(32))
            s.add(row)
            s.flush()
            s.expunge(row)
            return row

    def find_player_by_token(self, token: str) -> PlayerRow | None:
        with self._sessions() as s:
            return s.scalars(select(PlayerRow).where(PlayerRow.token == token)).first()

    def match(self, code: str, player_id: int) -> int:
        """加入同一配對碼的等待中房間；沒有的話開一間新房，玩家成為房主。

        兩人同時開同一組配對碼時，waiting_code 唯一索引只讓一人開房成功，
        另一人重試後會加入那間房。
        """
        for _ in range(10):
            try:
                return self._match_once(code, player_id)
            except (IntegrityError, OperationalError):
                continue
        raise RuntimeError(f"match retry exhausted for code {code}")

    def _match_once(self, code: str, player_id: int) -> int:
        with self._sessions.begin() as s:
            room = s.scalars(
                select(RoomRow).where(RoomRow.waiting_code == code).with_for_update()
            ).first()
            if room is None:
                room = RoomRow(code=code, host_id=player_id)
                room.set_status("waiting")
                s.add(room)
            else:
                room.set_status("preparing")
            now = datetime.now()
            room.members.append(
                MemberRow(player_id=player_id, joined_at=now, last_seen_at=now)
            )
            s.flush()
            return room.id

    def leave(self, room_id: int, player_id: int) -> None:
        with self._sessions.begin() as s:
            room = s.get(RoomRow, room_id, with_for_update=True)
            if room.status == "finished":
                return
            if room.status == "playing":
                opponent = next(m for m in room.members if m.player_id != player_id)
                finish(room, winner_id=opponent.player_id, reason="opponent_left")
                return
            member = next(m for m in room.members if m.player_id == player_id)
            room.members.remove(member)
            if not room.members:
                room.set_status("closed")
                return
            remaining = room.members[0]
            with s.no_autoflush:
                other = s.scalars(
                    select(RoomRow)
                    .where(RoomRow.waiting_code == room.code)
                    .with_for_update()
                ).first()
            if other is not None:
                # 同配對碼已有等待中房間：關閉這間，把留下的玩家移過去（FR-016）
                room.members.remove(remaining)
                room.set_status("closed")
                now = datetime.now()
                other.members.append(
                    MemberRow(
                        player_id=remaining.player_id,
                        joined_at=now,
                        last_seen_at=now,
                        secret=remaining.secret,
                        ready=False,
                    )
                )
                other.set_status("preparing")
                return
            room.host_id = remaining.player_id
            remaining.ready = False
            room.set_status("waiting")

    def current_room_id(self, player_id: int) -> int | None:
        """玩家最近加入的房間；被移到別的房間後，回傳新的房間。"""
        with self._sessions() as s:
            return s.scalar(
                select(MemberRow.room_id)
                .where(MemberRow.player_id == player_id)
                .order_by(MemberRow.id.desc())
                .limit(1)
            )

    def update_room(self, room_id: int, change: Callable[[RoomRow], None]) -> None:
        """鎖住房間，套用 change，再一起存檔；change 丟出例外時不存檔。"""
        with self._sessions.begin() as s:
            room = s.get(RoomRow, room_id, with_for_update=True)
            change(room)

    def load_room(self, room_id: int) -> RoomRow | None:
        with self._sessions() as s:
            room = s.get(RoomRow, room_id)
            if room is not None:
                for m in room.members:
                    _ = m.player
                for g in room.guesses:
                    _ = g.player
            return room
