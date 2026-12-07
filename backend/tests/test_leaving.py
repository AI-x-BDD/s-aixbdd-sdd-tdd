"""FR-016：遊戲開始前有玩家離開房間。"""

from players import Player, nicknames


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


def test_leaving_does_not_fail_when_another_room_with_same_code_is_waiting(client):
    a, b, c = Player(client, "小明"), Player(client, "小華"), Player(client, "小美")
    a.match("1234")
    b.match("1234")
    c.match("1234")  # 第一間已滿，C 開第二間等待中房間

    assert a.post("leave").status_code == 204

    assert b.room()["status"] == "waiting"
    assert b.room()["host_id"] == b.id
