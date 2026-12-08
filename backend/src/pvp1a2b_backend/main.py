from contextlib import asynccontextmanager
from datetime import timedelta
from typing import Annotated

from fastapi import Depends, FastAPI, Header
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .api.errors import game_error_handler
from .api.presenters import present_room
from .config import Settings
from .domain.errors import GameError
from .domain.player import Player
from .persistence.player_store import PlayerStore
from .persistence.room_store import RoomStore
from .persistence.tables import Base
from .services.player_service import PlayerService
from .services.room_service import RoomService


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
    player_service = PlayerService(PlayerStore(sessions))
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
        player_pass = player_service.enter(body.nickname)
        player = player_pass.player
        return {"id": player.id, "nickname": player.nickname, "token": player_pass.token}

    def current_player(authorization: str = Header(default="")):
        return player_service.identify(authorization.removeprefix("Bearer ").strip())

    Me = Annotated[Player, Depends(current_player)]

    @app.post("/api/matches")
    def match(body: Match, player: Me):
        return present_room(room_service.match(player, body.code), player.id)

    @app.get("/api/players/me/room")
    def get_current_room(player: Me):
        return present_room(room_service.current_room(player), player.id)

    @app.get("/api/rooms/{room_id}")
    def get_room(room_id: int, player: Me):
        return present_room(room_service.look(player, room_id), player.id)

    @app.post("/api/rooms/{room_id}/leave", status_code=204)
    def leave(room_id: int, player: Me):
        room_service.leave(player, room_id)

    @app.put("/api/rooms/{room_id}/secret")
    def set_secret(room_id: int, body: SetSecret, player: Me):
        room = room_service.set_secret(player, room_id, body.secret)
        return present_room(room, player.id)

    @app.post("/api/rooms/{room_id}/ready")
    def ready(room_id: int, player: Me):
        room = room_service.get_ready(player, room_id)
        return present_room(room, player.id)

    @app.post("/api/rooms/{room_id}/start")
    def start(room_id: int, player: Me):
        room = room_service.start(player, room_id)
        return present_room(room, player.id)

    @app.post("/api/rooms/{room_id}/guesses")
    def guess(room_id: int, body: Guess, player: Me):
        room = room_service.guess(player, room_id, body.guess)
        return present_room(room, player.id)

    return app


app = create_app()
