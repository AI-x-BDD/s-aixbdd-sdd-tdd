"""資料持久化層：所有 MySQL 存取都經過這裡。"""

import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from .models import PlayerRow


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
