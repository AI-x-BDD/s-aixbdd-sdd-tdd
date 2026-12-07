class GameError(Exception):
    """玩家看得到的錯誤：status 為 HTTP 狀態碼，message 為臺灣繁體中文提示。"""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def invalid_input(message: str) -> GameError:
    return GameError(422, message)


def conflict(message: str) -> GameError:
    return GameError(409, message)
