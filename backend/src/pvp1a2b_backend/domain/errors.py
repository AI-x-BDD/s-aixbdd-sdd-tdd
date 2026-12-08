"""業務規則被違反時丟出的錯誤；message 是給玩家看的臺灣繁體中文提示。

這裡不知道 HTTP，對應的狀態碼由 api 層決定。
"""


class GameError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class InvalidInput(GameError):
    """輸入格式不對，例如配對碼不是 4 位數字。"""


class NotAllowedNow(GameError):
    """現在的房間狀態不允許這個操作，例如還沒輪到你。"""


class NotHost(GameError):
    """只有房主可以做這件事。"""


class NotFound(GameError):
    """找不到玩家要的房間。"""


class NotSignedIn(GameError):
    """還沒有輸入暱稱進入平臺。"""
