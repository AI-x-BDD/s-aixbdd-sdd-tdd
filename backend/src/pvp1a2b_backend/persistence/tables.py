"""MySQL 資料表。只有 persistence 層會用到。"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.mysql import DATETIME
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class PlayerRow(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(primary_key=True)
    nickname: Mapped[str] = mapped_column(String(12))
    token: Mapped[str] = mapped_column(String(64), unique=True)


class RoomRow(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(4), index=True)
    status: Mapped[str] = mapped_column(String(16))
    host_id: Mapped[int | None] = mapped_column(ForeignKey("players.id"))
    # 只在等待對手時等於 code，其他狀態為 NULL；唯一索引保證同一配對碼最多一間等待中房間（FR-009）
    waiting_code: Mapped[str | None] = mapped_column(String(4), unique=True)
    first_player_id: Mapped[int | None] = mapped_column(ForeignKey("players.id"))
    turn_player_id: Mapped[int | None] = mapped_column(ForeignKey("players.id"))
    winner_id: Mapped[int | None] = mapped_column(ForeignKey("players.id"))
    end_reason: Mapped[str | None] = mapped_column(String(16))
    # 結束時的雙方答案，格式 "player_id:secret,player_id:secret"；離開的玩家已不在 members
    revealed_secrets: Mapped[str | None] = mapped_column(String(64))

    def set_status(self, status: str) -> None:
        self.status = status
        self.waiting_code = self.code if status == "waiting" else None

    members: Mapped[list["MemberRow"]] = relationship(
        back_populates="room", order_by="MemberRow.id", cascade="all, delete-orphan"
    )
    guesses: Mapped[list["GuessRow"]] = relationship(
        order_by="GuessRow.id", cascade="all, delete-orphan"
    )
    messages: Mapped[list["MessageRow"]] = relationship(
        order_by="MessageRow.id", cascade="all, delete-orphan"
    )
    departures: Mapped[list["DepartureRow"]] = relationship(
        cascade="all, delete-orphan"
    )
    skill_uses: Mapped[list["SkillUseRow"]] = relationship(
        order_by="SkillUseRow.id", cascade="all, delete-orphan"
    )


class MemberRow(Base):
    """房間裡的一位玩家，以及他在這間房的秘密答案與準備狀態。"""

    __tablename__ = "room_members"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"))
    joined_at: Mapped[datetime] = mapped_column(DateTime)
    secret: Mapped[str | None] = mapped_column(String(4))
    ready: Mapped[bool] = mapped_column(Boolean, default=False)
    last_seen_at: Mapped[datetime] = mapped_column(DATETIME(fsp=6))

    room: Mapped[RoomRow] = relationship(back_populates="members")
    player: Mapped[PlayerRow] = relationship(lazy="joined")


class MessageRow(Base):
    """聊天訊息：依 id 排序就是送出順序。"""

    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"))
    text: Mapped[str] = mapped_column(String(100))

    player: Mapped[PlayerRow] = relationship(lazy="joined")


class DepartureRow(Base):
    """遊戲結束後離開房間的玩家；用獨立資料表，既有資料庫不必改欄位。"""

    __tablename__ = "room_departures"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"))


class GuessRow(Base):
    """猜測紀錄：依 id 排序就是猜測順序。"""

    __tablename__ = "guesses"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"))
    guess: Mapped[str] = mapped_column(String(4))
    a: Mapped[int] = mapped_column(Integer)
    b: Mapped[int] = mapped_column(Integer)

    player: Mapped[PlayerRow] = relationship(lazy="joined")


class SkillUseRow(Base):
    """技能使用紀錄；用獨立資料表，既有資料庫不必改欄位。"""

    __tablename__ = "skill_uses"
    # 每位玩家每局每個技能最多用一次（FR-009）
    __table_args__ = (
        UniqueConstraint(
            "room_id", "player_id", "skill", name="uq_skill_uses_room_player_skill"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"))
    skill: Mapped[str] = mapped_column(
        Enum("triple_guess", "change_secret", name="skill_kind")
    )
    guess_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    stun_pending: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="0"
    )
