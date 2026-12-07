"""US3：雙方設定秘密答案並由房主開局（FR-011～FR-013、FR-015）。"""

import pytest
from players import Player


def in_same_room(client):
    a, b = Player(client, "小明"), Player(client, "小華")
    a.match("1234")
    b.match("1234")
    return a, b


def player_in(room: dict, player: Player) -> dict:
    return next(p for p in room["players"] if p["id"] == player.id)


def test_opponent_sees_ready_state_but_not_secret(client):
    a, b = in_same_room(client)

    assert b.put("secret", {"secret": "5079"}).status_code == 200
    assert b.post("ready").status_code == 200

    seen_by_a = a.room()
    assert player_in(seen_by_a, b)["ready"] is True
    assert player_in(seen_by_a, a)["ready"] is False
    assert "5079" not in str(seen_by_a)
    assert b.room()["my_secret"] == "5079"


def test_cannot_ready_before_setting_secret(client):
    a, b = in_same_room(client)

    res = b.post("ready")

    assert res.status_code == 409
    assert res.json()["detail"] == "請先設定秘密答案"
    assert player_in(a.room(), b)["ready"] is False


@pytest.mark.parametrize("secret", ["1123", "123", "12345", "12a4", ""])
def test_malformed_secret_is_rejected_with_hint(client, secret):
    a, _ = in_same_room(client)

    res = a.put("secret", {"secret": secret})

    assert res.status_code == 422
    assert res.json()["detail"] == "請輸入 4 個不重複的數字"
    assert a.room()["my_secret"] is None


def test_secret_may_start_with_zero(client):
    a, _ = in_same_room(client)

    assert a.put("secret", {"secret": "0371"}).status_code == 200
    assert a.room()["my_secret"] == "0371"


def test_changing_secret_after_ready_cancels_ready(client):
    a, b = in_same_room(client)
    b.put("secret", {"secret": "5079"})
    b.post("ready")

    b.put("secret", {"secret": "5078"})

    assert player_in(a.room(), b)["ready"] is False
    assert player_in(b.room(), b)["ready"] is False


def both_ready(client):
    a, b = in_same_room(client)
    a.put("secret", {"secret": "1234"})
    a.post("ready")
    b.put("secret", {"secret": "5079"})
    b.post("ready")
    return a, b


def test_host_starts_game_when_both_ready(client):
    a, b = both_ready(client)
    assert a.room()["can_start"] is True

    assert a.post("start").status_code == 200

    assert a.room()["status"] == "playing"
    assert b.room()["status"] == "playing"


def test_host_cannot_start_until_opponent_is_ready(client):
    a, _b = in_same_room(client)
    a.put("secret", {"secret": "1234"})
    a.post("ready")

    assert a.room()["can_start"] is False
    res = a.post("start")

    assert res.status_code == 409
    assert res.json()["detail"] == "請等對手準備好再開始"
    assert a.room()["status"] == "preparing"


def test_host_alone_cannot_start(client):
    a = Player(client, "小明")
    a.match("1234")
    a.put("secret", {"secret": "1234"})
    a.post("ready")

    assert a.room()["can_start"] is False
    assert a.post("start").status_code == 409
    assert a.room()["status"] == "waiting"


def test_non_host_has_no_start_action(client):
    _a, b = both_ready(client)

    assert b.room()["can_start"] is False
    res = b.post("start")

    assert res.status_code == 403
    assert res.json()["detail"] == "只有房主可以開始遊戲，請等待房主開始"
    assert b.room()["status"] == "preparing"


def test_leaving_before_game_clears_ready_states(client):
    a, b = both_ready(client)

    a.post("leave")

    room = b.room()
    assert player_in(room, b)["ready"] is False
    assert room["host_id"] == b.id
