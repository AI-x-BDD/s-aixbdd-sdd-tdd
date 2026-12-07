"""FR-006：對戰中斷線超過時限，由留下的玩家獲勝。

測試 server 的斷線時限設為 1 秒（正式環境 30 秒，見 DISCONNECT_TIMEOUT_SECONDS）。
玩家每次呼叫房間 API（包含前端輪詢 GET 房間）都算一次「還在線上」。
"""

import time

from test_game import started_in_order


def keep_polling(player, seconds: float) -> dict:
    deadline = time.time() + seconds
    room = player.room()
    while time.time() < deadline:
        room = player.room()
        time.sleep(0.2)
    return room


def test_opponent_silent_longer_than_timeout_loses(short_timeout_client):
    first, _second = started_in_order(short_timeout_client)

    room = keep_polling(first, 1.6)

    assert room["status"] == "finished"
    assert room["game"]["winner_id"] == first.id
    assert room["game"]["end_reason"] == "opponent_left"


def test_both_players_active_keeps_game_going(short_timeout_client):
    first, second = started_in_order(short_timeout_client)

    deadline = time.time() + 1.6
    while time.time() < deadline:
        first.room()
        second.room()
        time.sleep(0.2)

    assert first.room()["status"] == "playing"


def test_idle_time_before_game_start_does_not_count(short_timeout_client):
    from players import Player

    a, b = Player(short_timeout_client, "小明"), Player(short_timeout_client, "小華")
    a.match("1234")
    b.match("1234")
    b.put("secret", {"secret": "5079"})
    b.post("ready")
    a.put("secret", {"secret": "1234"})
    a.post("ready")
    time.sleep(1.3)  # B 在開局前閒置超過時限
    a.post("start")

    assert a.room()["status"] == "playing"
