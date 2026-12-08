"""把業務錯誤轉成 HTTP 回應：{"detail": "<提示>"}。"""

from fastapi import Request
from fastapi.responses import JSONResponse

from ..domain.errors import (
    GameError,
    InvalidInput,
    NotAllowedNow,
    NotFound,
    NotHost,
    NotSignedIn,
)

STATUS_CODES: dict[type[GameError], int] = {
    InvalidInput: 422,
    NotAllowedNow: 409,
    NotHost: 403,
    NotFound: 404,
    NotSignedIn: 401,
}


async def game_error_handler(request: Request, error: GameError) -> JSONResponse:
    return JSONResponse(
        status_code=STATUS_CODES[type(error)], content={"detail": error.message}
    )
