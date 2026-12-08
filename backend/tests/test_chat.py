"""002 房間內聊天室：依 specs/002-in-room-chat/testplan.md 的案例。"""

import time
from datetime import datetime

from conftest import TEST_DATABASE_URL
from players import Player
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from pvp1a2b_backend.domain.room import Room
from pvp1a2b_backend.persistence.player_store import PlayerStore
from pvp1a2b_backend.persistence.room_store import RoomStore


def chat(room: dict) -> list[str]:
    return [f"{m['nickname']}：{m['text']}" for m in room["messages"]]


def say(player: Player, text: str):
    return player.post("messages", {"text": text})


def waiting_room(client):
    ming, hua, mei, jie = (Player(client, n) for n in ("小明", "小華", "小美", "小傑"))
    ming.match("1234")
    return ming, hua, mei, jie


def preparing_room(client):
    ming, hua, mei, jie = waiting_room(client)
    hua.match("1234")
    return ming, hua, mei, jie


def test_be01_訊息存入後能讀回(client):
    # Arrange
    engine = create_engine(TEST_DATABASE_URL)
    sessions = sessionmaker(engine, expire_on_commit=False)
    players = PlayerStore(sessions)
    ming = players.add("小明", "token-xiaoming")
    hua = players.add("小華", "token-xiaohua")
    store = RoomStore(sessions)
    now = datetime(2026, 3, 1, 10, 0, 0)
    with store.transaction() as rooms:
        room = Room.open("1234", ming, now)
        rooms.add(room)
        room.join(hua, now)

    # Act
    with store.transaction() as rooms:
        rooms.get(room.id).send_message(ming.id, "你好")
    with store.transaction() as rooms:
        saved = rooms.get(room.id)

    # Assert
    assert [(m.player.nickname, m.text) for m in saved.messages] == [("小明", "你好")]
    assert [s.player.nickname for s in saved.seats] == ["小明", "小華"]
    engine.dispose()


def test_be02_對手讀得到訊息(client):
    # Arrange
    ming, hua, _, _ = preparing_room(client)

    # Act
    res = say(ming, "你好")

    # Assert
    assert 200 <= res.status_code < 300, res.text
    seen = hua.room()
    assert chat(seen) == ["小明：你好"]
    assert seen["status"] == "preparing"


def test_be03_依送出順序排列(client):
    # Arrange
    ming, hua, _, _ = preparing_room(client)
    say(ming, "你好")

    # Act
    say(hua, "開始吧")

    # Assert
    assert chat(ming.room()) == ["小明：你好", "小華：開始吧"]
    assert chat(hua.room()) == ["小明：你好", "小華：開始吧"]


def playing_room(client):
    ming, hua, mei, jie = preparing_room(client)
    for player, secret in ((hua, "0371"), (ming, "5079")):
        player.put("secret", {"secret": secret})
        player.post("ready")
    started = ming.post("start").json()
    turn = started["game"]["turn_player_id"]
    first, second = (ming, hua) if turn == ming.id else (hua, ming)
    return ming, hua, first, second


def finished_room(client):
    ming, hua, first, _ = playing_room(client)
    first.post("guesses", {"guess": "0371" if first is ming else "5079"})
    return ming, hua


def test_be04_沒輪到也能傳(client):
    # Arrange
    _, _, first, second = playing_room(client)

    # Act
    res = say(second, "快點")

    # Assert
    assert 200 <= res.status_code < 300, res.text
    seen = first.room()
    assert chat(seen) == [f"{second.nickname}：快點"]
    assert seen["status"] == "playing"


def test_be05_聊天不改變輪次與猜測紀錄(client):
    # Arrange
    _, _, first, second = playing_room(client)
    before = first.room()["game"]

    # Act
    say(second, "1234")

    # Assert
    after = first.room()["game"]
    assert after["turn_player_id"] == before["turn_player_id"]
    assert after["guesses"] == []
    assert after["winner_id"] is None


def test_be06_聊天不改變準備狀態(client):
    # Arrange
    ming, hua, _, _ = preparing_room(client)
    hua.put("secret", {"secret": "0371"})
    hua.post("ready")

    # Act
    say(hua, "我好了")

    # Assert
    ready = {p["nickname"]: p["ready"] for p in ming.room()["players"]}
    assert ready == {"小明": False, "小華": True}


def test_be07_猜中結束後仍能傳(client):
    # Arrange
    ming, hua = finished_room(client)
    winner = ming.room()["game"]["winner_id"]

    # Act
    res = say(ming, "再來")

    # Assert
    assert 200 <= res.status_code < 300, res.text
    seen = hua.room()
    assert chat(seen) == ["小明：再來"]
    assert seen["game"]["winner_id"] == winner


def test_be08_等待對手時不能傳(client):
    # Arrange
    ming, _, _, _ = waiting_room(client)

    # Act
    res = say(ming, "有人嗎")

    # Assert
    assert 400 <= res.status_code < 500, res.text
    assert chat(ming.room()) == []


def test_be09_全空白訊息被拒絕(client):
    # Arrange
    ming, hua, _, _ = preparing_room(client)

    # Act
    responses = [say(ming, "  　 "), say(ming, "")]

    # Assert
    for res in responses:
        assert 400 <= res.status_code < 500, res.text
        assert "1 到 100 個字" in res.json()["detail"]
    assert chat(hua.room()) == []


def test_be10_長度上限是100個字(client):
    # Arrange
    ming, hua, _, _ = preparing_room(client)

    # Act
    too_long = say(ming, "好" * 101)
    just_fits = say(ming, "好" * 100)

    # Assert
    assert 400 <= too_long.status_code < 500, too_long.text
    assert "1 到 100 個字" in too_long.json()["detail"]
    assert 200 <= just_fits.status_code < 300, just_fits.text
    assert chat(hua.room()) == ["小明：" + "好" * 100]


def test_be11_房外玩家不能傳進房間(client):
    # Arrange
    ming, _, mei, _ = preparing_room(client)
    mei.room_id = ming.room_id

    # Act
    res = say(mei, "偷聽")

    # Assert
    assert 400 <= res.status_code < 500, res.text
    assert chat(ming.room()) == []


def test_be12_同配對碼的另一間房看不到(client):
    # Arrange
    ming, _, mei, jie = preparing_room(client)
    mei.match("1234")
    jie.match("1234")
    rooms_before = (mei.room()["id"], jie.room()["id"])

    # Act
    say(ming, "只給小華看")

    # Assert
    assert mei.room_id != ming.room_id and jie.room_id == mei.room_id
    assert chat(mei.room()) == []
    assert chat(jie.room()) == []
    assert (mei.current_room()["id"], jie.current_room()["id"]) == rooms_before


def test_be13_對手離開結束畫面後不能傳(client):
    # Arrange
    ming, hua = finished_room(client)
    say(ming, "好玩")

    # Act
    hua.post("leave")
    res = say(ming, "還在嗎")

    # Assert
    assert 400 <= res.status_code < 500, res.text
    assert "對手已離開" in res.json()["detail"]
    assert chat(ming.room()) == ["小明：好玩"]


def test_be14_對戰中對手離開後不能傳(client):
    # Arrange
    ming, hua, _, _ = playing_room(client)
    say(ming, "加油")

    # Act
    hua.post("leave")
    res = say(ming, "人呢")

    # Assert
    assert 400 <= res.status_code < 500, res.text
    assert "對手已離開" in res.json()["detail"]
    assert chat(ming.room()) == ["小明：加油"]


def test_be15_對手斷線超過時限後不能傳(short_timeout_client):
    # Arrange
    ming, _, _, _ = playing_room(short_timeout_client)

    # Act
    time.sleep(1.6)
    res = say(ming, "斷了嗎")

    # Assert
    assert 400 <= res.status_code < 500, res.text
    assert chat(ming.room()) == []


def test_be16_重新連上看得到漏掉的訊息(client):
    # Arrange
    ming, hua, _, _ = playing_room(client)
    hua.room()
    say(ming, "還在嗎")

    # Act
    reads = [hua.current_room(), hua.current_room()]

    # Assert
    for seen in reads:
        assert chat(seen) == ["小明：還在嗎"]
        assert seen["status"] == "playing"


def two_players_talked(client):
    ming, hua, mei, _ = preparing_room(client)
    say(ming, "只給小華看")
    return ming, hua, mei


def test_be17_新對手加入原房間時聊天室是空的(client):
    # Arrange
    ming, hua, mei = two_players_talked(client)
    room_id = hua.room_id

    # Act
    ming.post("leave")
    after_leave = hua.room()
    joined = mei.match("1234").json()
    after_join = hua.room()

    # Assert
    assert [chat(after_leave), chat(joined), chat(after_join)] == [[], [], []]
    assert after_join["id"] == room_id


def test_be18_被移到另一間房後聊天室是空的(client):
    # Arrange
    ming, hua, mei = two_players_talked(client)
    mei.match("1234")

    # Act
    ming.post("leave")

    # Assert
    moved, host = hua.current_room(), mei.current_room()
    assert moved["id"] == host["id"]
    assert chat(moved) == [] and chat(host) == []
    assert host["host_id"] == mei.id


def test_be19_換對手後只看到新訊息(client):
    # Arrange
    ming, hua, mei = two_players_talked(client)
    ming.post("leave")
    mei.match("1234")

    # Act
    say(mei, "嗨")

    # Assert
    for seen in (hua.room(), mei.room()):
        assert chat(seen) == ["小美：嗨"]
        assert seen["status"] == "preparing"
