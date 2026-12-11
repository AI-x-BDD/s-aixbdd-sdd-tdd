"""房間的存取：在 MySQL 資料列和 domain.Room 之間轉換。

transaction() 鎖住讀到的房間；區塊正常結束時，把房間的變更寫回資料庫。
"""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session, sessionmaker

from ..domain.player import Player
from ..domain.room import (
    ChatMessage,
    EndReason,
    GuessRecord,
    Room,
    RoomStatus,
    Seat,
    SkillKind,
    SkillUse,
)
from ..domain.rules import Score
from .tables import (
    DepartureRow,
    GuessRow,
    MemberRow,
    MessageRow,
    RoomRow,
    SkillUseRow,
)


class ConcurrentUpdate(Exception):
    """另一個請求同時改了同一筆資料，可以重試。"""


class RoomStore:
    def __init__(self, sessions: sessionmaker[Session]):
        self._sessions = sessions

    def current_room_id(self, player_id: int) -> int | None:
        """玩家最近進入的房間；被移到別的房間後，回傳新的房間。"""
        with self._sessions() as session:
            return session.scalar(
                select(MemberRow.room_id)
                .where(MemberRow.player_id == player_id)
                .order_by(MemberRow.id.desc())
                .limit(1)
            )

    @contextmanager
    def transaction(self) -> Iterator["LockedRooms"]:
        try:
            with self._sessions.begin() as session:
                rooms = LockedRooms(session)
                yield rooms
                rooms.save_changes()
        except (IntegrityError, OperationalError) as error:
            raise ConcurrentUpdate from error


class LockedRooms:
    """一個交易裡鎖住的房間。"""

    def __init__(self, session: Session):
        self._session = session
        self._tracked: list[tuple[Room, RoomRow]] = []

    def get(self, room_id: int) -> Room | None:
        row = self._session.get(RoomRow, room_id, with_for_update=True)
        return None if row is None else self._track(row)

    def find_waiting(self, code: str) -> Room | None:
        """同一組配對碼正在等待對手的房間；最多只有一間。"""
        row = self._session.scalars(
            select(RoomRow).where(RoomRow.waiting_code == code).with_for_update()
        ).first()
        return None if row is None else self._track(row)

    def add(self, room: Room) -> None:
        """新增房間並取得 id；同配對碼已有等待中房間時丟出 IntegrityError。"""
        row = RoomRow(code=room.code)
        _write(room, row)
        self._session.add(row)
        self._session.flush()
        room.id = row.id
        self._tracked.append((room, row))

    def save_changes(self) -> None:
        for room, row in self._tracked:
            _write(room, row)
        self._session.flush()  # 新增的資料列這時才有 id
        for room, row in self._tracked:
            for use, use_row in zip(room.skill_uses, row.skill_uses):
                use.id = use_row.id

    def _track(self, row: RoomRow) -> Room:
        room = _read(row)
        self._tracked.append((room, row))
        return room


def _read(row: RoomRow) -> Room:
    return Room(
        id=row.id,
        code=row.code,
        status=RoomStatus(row.status),
        host_id=row.host_id,
        seats=[
            Seat(
                player=Player(m.player_id, m.player.nickname),
                last_seen_at=m.last_seen_at,
                secret=m.secret,
                ready=m.ready,
            )
            for m in row.members
        ],
        guesses=[
            GuessRecord(Player(g.player_id, g.player.nickname), g.guess, Score(g.a, g.b))
            for g in row.guesses
        ],
        messages=[
            ChatMessage(Player(m.player_id, m.player.nickname), m.text)
            for m in row.messages
        ],
        skill_uses=[
            SkillUse(u.player_id, SkillKind(u.skill), u.guess_count, u.stun_pending, u.id)
            for u in row.skill_uses
        ],
        departed={d.player_id for d in row.departures},
        first_player_id=row.first_player_id,
        turn_player_id=row.turn_player_id,
        winner_id=row.winner_id,
        end_reason=EndReason(row.end_reason) if row.end_reason else None,
        revealed_secrets=_decode_secrets(row.revealed_secrets),
    )


def _write(room: Room, row: RoomRow) -> None:
    row.host_id = room.host_id
    row.set_status(room.status)
    row.first_player_id = room.first_player_id
    row.turn_player_id = room.turn_player_id
    row.winner_id = room.winner_id
    row.end_reason = room.end_reason
    row.revealed_secrets = _encode_secrets(room.revealed_secrets)
    _write_seats(room, row)
    _write_messages(room, row)
    _write_skill_uses(room, row)
    for player_id in room.departed - {d.player_id for d in row.departures}:
        row.departures.append(DepartureRow(player_id=player_id))
    for record in room.guesses[len(row.guesses) :]:
        row.guesses.append(
            GuessRow(
                player_id=record.player.id,
                guess=record.number,
                a=record.score.a,
                b=record.score.b,
            )
        )


def _write_messages(room: Room, row: RoomRow) -> None:
    if not room.messages:
        row.messages.clear()
    for message in room.messages[len(row.messages) :]:
        row.messages.append(MessageRow(player_id=message.player.id, text=message.text))


def _write_skill_uses(room: Room, row: RoomRow) -> None:
    for use, use_row in zip(room.skill_uses, row.skill_uses):
        use_row.stun_pending = use.stun_pending
    for use in room.skill_uses[len(row.skill_uses) :]:
        row.skill_uses.append(
            SkillUseRow(
                player_id=use.player_id,
                skill=use.skill,
                guess_count=use.guess_count,
                stun_pending=use.stun_pending,
            )
        )


def _write_seats(room: Room, row: RoomRow) -> None:
    seats = {seat.player.id: seat for seat in room.seats}
    for member in list(row.members):
        seat = seats.pop(member.player_id, None)
        if seat is None:
            row.members.remove(member)
            continue
        member.secret = seat.secret
        member.ready = seat.ready
        member.last_seen_at = seat.last_seen_at
    for seat in seats.values():  # 新加入的玩家
        row.members.append(
            MemberRow(
                player_id=seat.player.id,
                joined_at=datetime.now(),
                last_seen_at=seat.last_seen_at,
                secret=seat.secret,
                ready=seat.ready,
            )
        )


# 資料庫格式："player_id:secret,player_id:secret"


def _encode_secrets(secrets: dict[int, str] | None) -> str | None:
    if secrets is None:
        return None
    return ",".join(f"{player_id}:{secret}" for player_id, secret in secrets.items())


def _decode_secrets(text: str | None) -> dict[int, str] | None:
    if text is None:
        return None
    pairs = (pair.split(":") for pair in text.split(","))
    return {int(player_id): secret for player_id, secret in pairs}
