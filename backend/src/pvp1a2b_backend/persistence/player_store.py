"""玩家的存取。"""

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from ..domain.player import Player
from .tables import PlayerRow


class PlayerStore:
    def __init__(self, sessions: sessionmaker[Session]):
        self._sessions = sessions

    def add(self, nickname: str, token: str) -> Player:
        with self._sessions.begin() as session:
            row = PlayerRow(nickname=nickname, token=token)
            session.add(row)
            session.flush()
            return Player(row.id, row.nickname)

    def find_by_token(self, token: str) -> Player | None:
        with self._sessions() as session:
            row = session.scalars(select(PlayerRow).where(PlayerRow.token == token)).first()
            return None if row is None else Player(row.id, row.nickname)
