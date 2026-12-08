"""玩家進入平臺：不用註冊，輸入暱稱就拿到一張通行證（FR-014）。"""

import secrets
from dataclasses import dataclass

from ..domain.errors import NotSignedIn
from ..domain.player import Player
from ..domain.rules import parse_nickname
from ..persistence.player_store import PlayerStore


@dataclass(frozen=True)
class PlayerPass:
    """玩家之後每次操作都帶著 token，系統用它認出玩家。"""

    player: Player
    token: str


class PlayerService:
    def __init__(self, players: PlayerStore):
        self._players = players

    def enter(self, nickname: str) -> PlayerPass:
        token = secrets.token_hex(32)
        player = self._players.add(parse_nickname(nickname), token)
        return PlayerPass(player, token)

    def identify(self, token: str) -> Player:
        player = self._players.find_by_token(token) if token else None
        if player is None:
            raise NotSignedIn("請先輸入暱稱進入平臺")
        return player
