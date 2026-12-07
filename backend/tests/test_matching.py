"""US2：用配對碼和朋友進入同一間房間（FR-007～FR-010、FR-016）。"""

import pytest
from players import Player, nicknames


def test_first_player_with_new_code_opens_room_as_host(client):
    a = Player(client, "小明")

    res = a.match("1234")

    assert res.status_code == 200
    room = res.json()
    assert room["code"] == "1234"
    assert room["status"] == "waiting"
    assert nicknames(room) == ["小明"]
    assert room["host_id"] == a.id


def test_second_player_with_same_code_joins_waiting_room(client):
    a, b = Player(client, "小明"), Player(client, "小華")
    a.match("1234")

    res = b.match("1234")

    assert res.status_code == 200
    assert b.room_id == a.room_id
    assert nicknames(b.room()) == ["小明", "小華"]
    assert nicknames(a.room()) == ["小明", "小華"]
    assert a.room()["host_id"] == a.id


def test_third_player_opens_new_room_when_room_with_code_is_full(client):
    a, b, c = Player(client, "小明"), Player(client, "小華"), Player(client, "小美")
    a.match("1234")
    b.match("1234")

    room = c.match("1234").json()

    assert c.room_id != a.room_id
    assert room["code"] == "1234"
    assert room["status"] == "waiting"
    assert room["host_id"] == c.id
    assert nicknames(room) == ["小美"]
    assert nicknames(a.room()) == ["小明", "小華"]


@pytest.mark.parametrize("code", ["12a4", "123", "12345", "", "１２３４"])
def test_malformed_code_is_rejected_with_hint(client, code):
    a = Player(client, "小明")

    res = a.match(code)

    assert res.status_code == 422
    assert res.json()["detail"] == "請輸入 4 位數字的配對碼"


def test_code_may_repeat_digits_and_start_with_zero(client):
    a = Player(client, "小明")

    assert a.match("0011").status_code == 200


def test_two_players_sending_same_new_code_at_once_share_one_room(client):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    pairs = [(Player(client, f"甲{i}"), Player(client, f"乙{i}")) for i in range(10)]
    barrier = Barrier(2)

    def send(player, code):
        barrier.wait()
        return player.match(code)

    for i, (a, b) in enumerate(pairs):
        code = f"{5600 + i}"
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(send, [a, b], [code, code]))

        assert [r.status_code for r in results] == [200, 200]
        assert a.room_id == b.room_id, f"配對碼 {code} 開了兩間房"
        room = a.room()
        assert room["status"] == "preparing"
        first = room["players"][0]["id"]
        assert room["host_id"] == first
