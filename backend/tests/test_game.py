"""US1：與對手輪流猜數字進行 1A2B 對戰（FR-001～FR-006、FR-015）。"""

import pytest
from players import Player


def start_game(client, code="1234", secret_a="5079", secret_b="1234"):
    a, b = Player(client, "小明"), Player(client, "小華")
    a.match(code)
    b.match(code)
    a.put("secret", {"secret": secret_a})
    a.post("ready")
    b.put("secret", {"secret": secret_b})
    b.post("ready")
    assert a.post("start").status_code == 200
    return a, b


def test_both_players_see_same_randomly_chosen_first_player(client):
    first_players = set()
    for i in range(20):
        a, b = start_game(client, code=f"{i:04d}")
        game_a, game_b = a.room()["game"], b.room()["game"]

        assert game_a["first_player_id"] == game_b["first_player_id"]
        assert game_a["first_player_id"] in (a.id, b.id)
        assert game_a["turn_player_id"] == game_a["first_player_id"]
        first_players.add("host" if game_a["first_player_id"] == a.id else "guest")

    assert first_players == {"host", "guest"}


def guesses(player: Player) -> list[tuple[str, str, str]]:
    return [
        (g["nickname"], g["guess"], f"{g['a']}A{g['b']}B")
        for g in player.room()["game"]["guesses"]
    ]


@pytest.mark.parametrize(
    "guess, result",
    [
        ("1458", "1A1B"),
        ("4321", "0A4B"),
        ("5678", "0A0B"),
        ("1243", "2A2B"),
        ("1235", "3A0B"),
    ],
)
def test_guess_is_scored_against_opponent_secret_and_turn_passes(client, guess, result):
    a, b = start_game(client, secret_a="1234", secret_b="1234")
    first, second = (a, b) if a.room()["game"]["first_player_id"] == a.id else (b, a)

    res = first.post("guesses", {"guess": guess})

    assert res.status_code == 200
    assert guesses(first) == [(first.nickname, guess, result)]
    assert guesses(second) == [(first.nickname, guess, result)]
    assert second.room()["game"]["turn_player_id"] == second.id


def started_in_order(client, secret_a="5079", secret_b="1234"):
    a, b = start_game(client, secret_a=secret_a, secret_b=secret_b)
    return (a, b) if a.room()["game"]["first_player_id"] == a.id else (b, a)


def test_player_cannot_guess_out_of_turn(client):
    first, second = started_in_order(client)

    res = second.post("guesses", {"guess": "1234"})

    assert res.status_code == 409
    assert res.json()["detail"] == "還沒輪到你"
    assert guesses(first) == []
    assert first.room()["game"]["turn_player_id"] == first.id


@pytest.mark.parametrize("bad", ["1123", "123", "12a4", "12345"])
def test_malformed_guess_is_rejected_and_turn_stays(client, bad):
    first, _ = started_in_order(client)

    res = first.post("guesses", {"guess": bad})

    assert res.status_code == 422
    assert res.json()["detail"] == "請輸入 4 個不重複的數字"
    assert guesses(first) == []
    assert first.room()["game"]["turn_player_id"] == first.id


def test_cannot_guess_before_game_starts(client):
    a, b = Player(client, "小明"), Player(client, "小華")
    a.match("1234")
    b.match("1234")

    res = a.post("guesses", {"guess": "1234"})

    assert res.status_code == 409
    assert res.json()["detail"] == "遊戲還沒開始"


def test_guessing_4a_ends_game_and_reveals_both_secrets(client):
    first, second = started_in_order(client, secret_a="5079", secret_b="0371")
    secret_of = {p.id: p.room()["my_secret"] for p in (first, second)}

    res = first.post("guesses", {"guess": secret_of[second.id]})

    assert res.status_code == 200
    for viewer in (first, second):
        room = viewer.room()
        assert room["status"] == "finished"
        assert room["game"]["winner_id"] == first.id
        assert room["game"]["end_reason"] == "guessed"
        assert room["game"]["secrets"] == {
            str(first.id): secret_of[first.id],
            str(second.id): secret_of[second.id],
        }


def test_secrets_stay_hidden_while_playing(client):
    first, second = started_in_order(client, secret_a="5079", secret_b="0371")
    first.post("guesses", {"guess": "1458"})

    view = first.room()
    assert view["game"]["secrets"] is None
    assert second.room()["my_secret"] not in str(view)


def test_no_more_guesses_after_game_ends(client):
    first, second = started_in_order(client, secret_a="5079", secret_b="0371")
    first.post("guesses", {"guess": second.room()["my_secret"]})

    res = second.post("guesses", {"guess": "1234"})

    assert res.status_code == 409
    assert res.json()["detail"] == "遊戲已經結束"


def test_players_can_enter_new_code_after_game_ends(client):
    first, second = started_in_order(client, secret_a="5079", secret_b="0371")
    first.post("guesses", {"guess": second.room()["my_secret"]})

    first.match("8888")
    second.match("8888")

    assert first.room_id == second.room_id
    assert first.room()["status"] == "preparing"


def test_leaving_during_game_makes_opponent_win(client):
    first, second = started_in_order(client)

    assert second.post("leave").status_code == 204

    room = first.room()
    assert room["status"] == "finished"
    assert room["game"]["winner_id"] == first.id
    assert room["game"]["end_reason"] == "opponent_left"
