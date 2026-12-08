"""組裝三層：資料層（persistence）→ 業務層（services + domain）→ 表現層（api）。"""

from contextlib import asynccontextmanager
from datetime import timedelta

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .api.errors import game_error_handler
from .api.routes import build_router
from .config import Settings
from .domain.errors import GameError
from .persistence.player_store import PlayerStore
from .persistence.room_store import RoomStore
from .persistence.tables import Base
from .services.player_service import PlayerService
from .services.room_service import RoomService


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    engine = create_engine(
        settings.database_url, pool_pre_ping=True, isolation_level="READ COMMITTED"
    )
    sessions = sessionmaker(engine, expire_on_commit=False)

    players = PlayerService(PlayerStore(sessions))
    rooms = RoomService(
        RoomStore(sessions),
        disconnect_timeout=timedelta(seconds=settings.disconnect_timeout_seconds),
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(engine)
        yield
        engine.dispose()

    app = FastAPI(title="Online PVP 1A2B", lifespan=lifespan)
    app.add_exception_handler(GameError, game_error_handler)
    app.include_router(build_router(players, rooms))
    return app


app = create_app()
