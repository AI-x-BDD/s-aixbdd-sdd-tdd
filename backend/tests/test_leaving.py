"""FR-016：遊戲開始前有玩家離開房間。"""

from players import Player, nicknames


def player_ready(room: dict, player: Player) -> bool:
    return next(p for p in room["players"] if p["id"] == player.id)["ready"]


def test_room_closes_when_lone_host_leaves(client):
    a, b = Player(client, "小明"), Player(client, "小華")
    a.match("1234")
    old_room = a.room_id

    assert a.post("leave").status_code == 204

    room = b.match("1234").json()
    assert b.room_id != old_room
    assert room["host_id"] == b.id
    assert room["status"] == "waiting"


def test_remaining_player_becomes_host_and_room_waits_again(client):
    a, b, c = Player(client, "小明"), Player(client, "小華"), Player(client, "小美")
    a.match("1234")
    b.match("1234")

    a.post("leave")

    room = b.room()
    assert room["host_id"] == b.id
    assert room["status"] == "waiting"
    assert room["code"] == "1234"
    assert nicknames(room) == ["小華"]

    c.match("1234")
    assert c.room_id == b.room_id
    assert nicknames(c.room()) == ["小華", "小美"]


def test_remaining_player_moves_to_other_waiting_room_with_same_code(client):
    a, b, c = Player(client, "小明"), Player(client, "小華"), Player(client, "小美")
    a.match("1234")
    b.match("1234")
    b.put("secret", {"secret": "5079"})
    b.post("ready")
    c.match("1234")  # 第一間已滿，C 開第二間等待中房間
    old_room = b.room_id

    assert a.post("leave").status_code == 204

    room = b.current_room()
    assert room["id"] == c.room_id
    assert room["host_id"] == c.id
    assert room["status"] == "preparing"
    assert nicknames(room) == ["小美", "小華"]
    assert player_ready(room, b) is False
    assert nicknames(c.room()) == ["小美", "小華"]
    res = client.get(f"/api/rooms/{old_room}", headers=b.headers)
    assert res.status_code == 404


def test_moved_player_lets_code_have_no_waiting_room(client):
    a, b, c, d = (Player(client, n) for n in ("小明", "小華", "小美", "小強"))
    a.match("1234")
    b.match("1234")
    c.match("1234")
    a.post("leave")

    d.match("1234")

    assert nicknames(d.room()) == ["小強"]
    assert d.room_id != b.current_room()["id"]


def test_current_room_follows_player_who_just_matched(client):
    a = Player(client, "小明")
    a.match("4321")

    assert a.current_room()["id"] == a.room_id
