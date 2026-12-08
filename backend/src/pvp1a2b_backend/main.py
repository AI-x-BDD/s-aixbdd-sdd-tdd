from contextlib import asynccontextmanager
from datetime import timedelta
from typing import Annotated

from fastapi import Depends, FastAPI, Header
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from . import actions
from .config import Settings
from .api.errors import game_error_handler
from .api.presenters import present_room
from .domain.errors import GameError, NotFound, NotSignedIn
from .models import Base, PlayerRow, RoomRow
from .persistence.room_store import RoomStore
from .repository import Repository
from .services.room_service import RoomService
from .domain.room import Player
from .domain.rules import parse_match_code, parse_nickname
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
    sessions = sessionmaker(engine, expire_on_commit=False)
    repo = Repository(sessions)
    room_service = RoomService(
        RoomStore(sessions), timedelta(seconds=settings.disconnect_timeout_seconds)
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(engine)
        yield
        engine.dispose()

    app = FastAPI(title="Online PVP 1A2B", lifespan=lifespan)

    app.add_exception_handler(GameError, game_error_handler)

    @app.post("/api/players", status_code=201)
    def create_player(body: CreatePlayer):
        player = repo.create_player(parse_nickname(body.nickname))
        return {"id": player.id, "nickname": player.nickname, "token": player.token}

    def current_player(authorization: str = Header(default="")):
        token = authorization.removeprefix("Bearer ").strip()
        player = repo.find_player_by_token(token) if token else None
        if player is None:
            raise NotSignedIn("請先輸入暱稱進入平臺")
        return player

    def as_player(row: PlayerRow) -> Player:
        return Player(row.id, row.nickname)

    Me = Annotated[PlayerRow, Depends(current_player)]

    @app.post("/api/matches")
    def match(body: Match, player: Me):
        room_id = repo.match(parse_match_code(body.code), player.id)
        return room_view(repo.load_room(room_id), player.id)

    def member_room(room_id: int, player: PlayerRow) -> RoomRow:
        room = repo.load_room(room_id)
        if room is None or all(m.player_id != player.id for m in room.members):
            raise NotFound("找不到這間房間，請重新輸入配對碼")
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
            raise NotFound("你還沒有進入房間，請輸入配對碼")
        return present_room(room_service.look(as_player(player), room_id), player.id)

    @app.get("/api/rooms/{room_id}")
    def get_room(room_id: int, player: Me):
        return present_room(room_service.look(as_player(player), room_id), player.id)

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
        room = room_service.set_secret(as_player(player), room_id, body.secret)
        return present_room(room, player.id)

    @app.post("/api/rooms/{room_id}/ready")
    def ready(room_id: int, player: Me):
        room = room_service.get_ready(as_player(player), room_id)
        return present_room(room, player.id)

    @app.post("/api/rooms/{room_id}/start")
    def start(room_id: int, player: Me):
        return act(room_id, player, lambda r: actions.start(r, player.id))

    @app.post("/api/rooms/{room_id}/guesses")
    def guess(room_id: int, body: Guess, player: Me):
        return act(room_id, player, lambda r: actions.guess(r, player.id, body.guess))

    return app


app = create_app()
