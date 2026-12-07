"""房間與對戰存在 MySQL：重新啟動 server 後，玩家仍看到同一局的狀態。"""

import httpx
from conftest import start_server
from test_game import started_in_order


def test_game_state_survives_server_restart(client):
    first, second = started_in_order(client, secret_a="5079", secret_b="0371")
    first.post("guesses", {"guess": "1458"})
    before = first.room()

    server, thread, url = start_server()
    try:
        with httpx.Client(base_url=url, timeout=10) as other:
            first.client = other
            after = first.room()
    finally:
        server.should_exit = True
        thread.join()

    assert after["game"]["guesses"] == before["game"]["guesses"]
    assert after["game"]["turn_player_id"] == second.id
    assert after["my_secret"] == before["my_secret"]
