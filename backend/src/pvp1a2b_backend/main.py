from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from . import actions
from .config import Settings
from .errors import GameError
from .models import Base, PlayerRow, RoomRow
from .repository import Repository
from .rules import validate_code, validate_nickname
from .views import room_view


class CreatePlayer(BaseModel):
    nickname: str


class Match(BaseModel):
    code: str


class SetSecret(BaseModel):
    secret: str


class Guess(BaseModel):
    guess: str


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    engine = create_engine(
        settings.database_url, pool_pre_ping=True, isolation_level="READ COMMITTED"
    )
    repo = Repository(sessionmaker(engine, expire_on_commit=False))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(engine)
        yield
        engine.dispose()

    app = FastAPI(title="Online PVP 1A2B", lifespan=lifespan)

    @app.exception_handler(GameError)
    async def game_error_handler(request: Request, exc: GameError):
        return JSONResponse(status_code=exc.status, content={"detail": exc.message})

    @app.post("/api/players", status_code=201)
    def create_player(body: CreatePlayer):
        player = repo.create_player(validate_nickname(body.nickname))
        return {"id": player.id, "nickname": player.nickname, "token": player.token}

    def current_player(authorization: str = Header(default="")):
        token = authorization.removeprefix("Bearer ").strip()
        player = repo.find_player_by_token(token) if token else None
        if player is None:
            raise GameError(401, "請先輸入暱稱進入平臺")
        return player

    Me = Annotated[PlayerRow, Depends(current_player)]

    @app.post("/api/matches")
    def match(body: Match, player: Me):
        room_id = repo.match(validate_code(body.code), player.id)
        return room_view(repo.load_room(room_id), player.id)

    def member_room(room_id: int, player: PlayerRow) -> RoomRow:
        room = repo.load_room(room_id)
        if room is None or all(m.player_id != player.id for m in room.members):
            raise GameError(404, "找不到這間房間，請重新輸入配對碼")
        repo.update_room(
            room_id,
            lambda r: actions.heartbeat(
                r, player.id, settings.disconnect_timeout_seconds
            ),
        )
        return repo.load_room(room_id)

    @app.get("/api/players/me/room")
    def get_current_room(player: Me):
        room_id = repo.current_room_id(player.id)
        if room_id is None:
            raise GameError(404, "你還沒有進入房間，請輸入配對碼")
        return room_view(member_room(room_id, player), player.id)

    @app.get("/api/rooms/{room_id}")
    def get_room(room_id: int, player: Me):
        return room_view(member_room(room_id, player), player.id)

    @app.post("/api/rooms/{room_id}/leave", status_code=204)
    def leave(room_id: int, player: Me):
        member_room(room_id, player)
        repo.leave(room_id, player.id)

    def act(room_id: int, player, change):
        member_room(room_id, player)
        repo.update_room(room_id, change)
        return room_view(repo.load_room(room_id), player.id)

    @app.put("/api/rooms/{room_id}/secret")
    def set_secret(room_id: int, body: SetSecret, player: Me):
        return act(
            room_id, player, lambda r: actions.set_secret(r, player.id, body.secret)
        )

    @app.post("/api/rooms/{room_id}/ready")
    def ready(room_id: int, player: Me):
        return act(room_id, player, lambda r: actions.ready(r, player.id))

    @app.post("/api/rooms/{room_id}/start")
    def start(room_id: int, player: Me):
        return act(room_id, player, lambda r: actions.start(r, player.id))

    @app.post("/api/rooms/{room_id}/guesses")
    def guess(room_id: int, body: Guess, player: Me):
        return act(room_id, player, lambda r: actions.guess(r, player.id, body.guess))

    return app


app = create_app()
