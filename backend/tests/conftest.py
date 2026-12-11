"""E2E 測試環境：啟動真的 uvicorn server，連真的 MySQL 測試資料庫。"""

import os
import socket
import threading
import time

import httpx
import pytest
import uvicorn
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from pvp1a2b_backend.config import Settings
from pvp1a2b_backend.main import create_app
from pvp1a2b_backend.persistence.player_store import PlayerStore
from pvp1a2b_backend.persistence.room_store import RoomStore

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "mysql+pymysql://pvp:pvp@127.0.0.1:3307/pvp1a2b_test?charset=utf8mb4",
)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_server(disconnect_timeout_seconds: float = 30):
    app = create_app(
        Settings(
            database_url=TEST_DATABASE_URL,
            disconnect_timeout_seconds=disconnect_timeout_seconds,
        )
    )
    port = _free_port()
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started:
        if time.time() > deadline:
            raise RuntimeError("server did not start")
        time.sleep(0.02)
    return server, thread, f"http://127.0.0.1:{port}"


def _drop_all_tables():
    engine = create_engine(TEST_DATABASE_URL)
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for (table,) in conn.execute(text("SHOW TABLES")).all():
            conn.execute(text(f"DROP TABLE `{table}`"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    engine.dispose()


@pytest.fixture(scope="session")
def base_url():
    _drop_all_tables()  # 每次測試跑都用最新的 schema 重建
    server, thread, url = start_server()
    yield url
    server.should_exit = True
    thread.join()


@pytest.fixture(autouse=True)
def clean_database(base_url):
    engine = create_engine(TEST_DATABASE_URL)
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for (table,) in conn.execute(text("SHOW TABLES")).all():
            conn.execute(text(f"TRUNCATE TABLE `{table}`"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    engine.dispose()
    yield


@pytest.fixture
def sessions():
    engine = create_engine(TEST_DATABASE_URL, isolation_level="READ COMMITTED")
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


@pytest.fixture
def room_store(sessions):
    return RoomStore(sessions)


@pytest.fixture
def player_store(sessions):
    return PlayerStore(sessions)


@pytest.fixture
def client(base_url):
    with httpx.Client(base_url=base_url, timeout=10) as c:
        yield c


SHORT_DISCONNECT_TIMEOUT = 1.0


@pytest.fixture(scope="session")
def short_timeout_base_url():
    server, thread, url = start_server(
        disconnect_timeout_seconds=SHORT_DISCONNECT_TIMEOUT
    )
    yield url
    server.should_exit = True
    thread.join()


@pytest.fixture
def short_timeout_client(short_timeout_base_url):
    """斷線時限只有 1 秒的 server，用來測 FR-006 的斷線判定。"""
    with httpx.Client(base_url=short_timeout_base_url, timeout=10) as c:
        yield c
