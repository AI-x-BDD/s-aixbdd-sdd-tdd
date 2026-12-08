from dataclasses import dataclass

PlayerId = int


@dataclass(frozen=True)
class Player:
    """在平臺上遊玩的人，以暱稱標示，不需要帳號（FR-014）。"""

    id: PlayerId
    nickname: str
