"""E2E：對戰技能（specs/003-battle-skills）。"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from pvp1a2b_backend.domain.errors import NotAllowedNow
from pvp1a2b_backend.domain.room import Room, RoomStatus

from players import Player

NOW = datetime(2026, 3, 1, 10, 0, 0)


def room_in_battle(room_store, player_store) -> tuple[int, int, int]:
    """Fixture「Repository 中的對戰」：小明先手，雙方答案都是 1234。回傳房間、小明、小華的 id。"""
    ming = player_store.add("小明", "token-xiaoming")
    hua = player_store.add("小華", "token-xiaohua")
    room = Room.open("2468", ming, NOW)
    room.join(hua, NOW)
    for player in (ming, hua):
        room.set_secret(player.id, "1234")
        room.get_ready(player.id)
    room.start(ming.id, NOW, pick_first=lambda player_ids: ming.id)
    with room_store.transaction() as rooms:
        rooms.add(room)
    return room.id, ming.id, hua.id


def test_be01_連猜三次的使用紀錄存入後能讀回(room_store, player_store):
    # Arrange
    room_id, ming_id, _ = room_in_battle(room_store, player_store)

    # Act
    with room_store.transaction() as rooms:
        rooms.get(room_id).use_triple_guess(ming_id)
    with room_store.transaction() as rooms:
        room = rooms.get(room_id)
        room.guess(ming_id, "5678")

    # Assert
    assert room.turn_player_id == ming_id
    assert room.status == RoomStatus.PLAYING


def test_be02_待執行的停牌存入後能讀回(room_store, player_store):
    # Arrange
    room_id, ming_id, hua_id = room_in_battle(room_store, player_store)

    # Act
    with room_store.transaction() as rooms:
        room = rooms.get(room_id)
        room.use_triple_guess(ming_id)
        for number in ("5678", "5687", "5768"):
            room.guess(ming_id, number)
    with room_store.transaction() as rooms:
        room = rooms.get(room_id)
        room.guess(hua_id, "5678")

    # Assert
    assert room.turn_player_id == hua_id
    assert room.status == RoomStatus.PLAYING


def test_be03_已執行的停牌存入後不再執行(room_store, player_store):
    # Arrange
    room_id, ming_id, hua_id = room_in_battle(room_store, player_store)

    # Act
    with room_store.transaction() as rooms:
        room = rooms.get(room_id)
        room.use_triple_guess(ming_id)
        for number in ("5678", "5687", "5768"):
            room.guess(ming_id, number)
    with room_store.transaction() as rooms:
        rooms.get(room_id).guess(hua_id, "5678")
    with room_store.transaction() as rooms:
        room = rooms.get(room_id)
        room.guess(hua_id, "5687")

    # Assert
    assert room.turn_player_id == ming_id
    assert room.status == RoomStatus.PLAYING


def battle(client, hua_secret: str = "1234") -> tuple[Player, Player]:
    """Fixture「對戰中房間」：回傳 (A, B)，A 是先手，雙方答案都是 1234。"""
    ming = Player(client, "小明")
    hua = Player(client, "小華")
    for player in (ming, hua):
        player.match("2468")
    for player, secret in ((ming, "1234"), (hua, hua_secret)):
        player.put("secret", {"secret": secret})
        player.post("ready")
    game = ming.post("start").json()["game"]
    return (ming, hua) if game["first_player_id"] == ming.id else (hua, ming)


def test_be04_使用連猜三次後對手讀得到技能紀錄(client):
    # Arrange
    a, b = battle(client)

    # Act
    res = a.post("skills/triple-guess")

    # Assert
    assert res.status_code == 200
    game = b.current_room()["game"]
    [use] = game["skill_uses"]
    assert use["player_id"] == a.id
    assert use["nickname"] == a.nickname
    assert use["skill"] == "triple_guess"
    assert game["turn_player_id"] == a.id


def a_used_triple_guess(client) -> tuple[Player, Player]:
    """Fixture「A 已用連猜三次」：輪到 A，還可以猜 3 次。"""
    a, b = battle(client)
    a.post("skills/triple-guess")
    return a, b


def test_be05_連猜中猜錯仍輪到同一位玩家(client):
    # Arrange
    a, b = a_used_triple_guess(client)

    # Act
    res = a.post("guesses", {"guess": "5678"})

    # Assert
    assert res.status_code == 200
    assert res.json()["game"]["turn_player_id"] == a.id
    assert res.json()["status"] == "playing"


def test_be06_連猜中猜錯後剩餘次數減1(client):
    # Arrange
    a, b = a_used_triple_guess(client)

    # Act
    a.post("guesses", {"guess": "1458"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        assert room["game"]["triple_guess_remaining"] == 2
        assert room["status"] == "playing"


def test_be07_連猜的結果立即寫入猜測紀錄(client):
    # Arrange
    a, b = a_used_triple_guess(client)

    # Act
    a.post("guesses", {"guess": "1458"})

    # Assert
    room = b.current_room()
    [guess] = room["game"]["guesses"]
    assert guess["player_id"] == a.id
    assert guess["guess"] == "1458"
    assert (guess["a"], guess["b"]) == (1, 1)
    assert room["status"] == "playing"


def a_has_two_guesses_left(client) -> tuple[Player, Player]:
    """Fixture「A 連猜剩 2 次」：輪到 A，猜測紀錄有 1458（1A1B）。"""
    a, b = a_used_triple_guess(client)
    a.post("guesses", {"guess": "1458"})
    return a, b


def test_be08_連猜三次都猜錯後換對手(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    a.post("guesses", {"guess": "5678"})
    res = a.post("guesses", {"guess": "5687"})

    # Assert
    assert res.json()["game"]["turn_player_id"] == b.id
    assert res.json()["status"] == "playing"


def test_be09_連猜途中猜中立即結束(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    res = a.post("guesses", {"guess": "1234"})

    # Assert
    assert res.status_code == 200
    assert res.json()["status"] == "finished"
    game = res.json()["game"]
    assert game["winner_id"] == a.id
    assert game["end_reason"] == "guessed"
    assert game["guesses"][0]["guess"] == "1458"


def test_be10_猜中後剩餘次數作廢(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    a.post("guesses", {"guess": "1234"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        assert room["game"]["triple_guess_remaining"] is None
        assert room["game"]["guesses"][0]["guess"] == "1458"


def test_be11_連猜中格式錯誤被拒絕(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    res = a.post("guesses", {"guess": "1123"})

    # Assert
    assert res.status_code == 422
    assert res.json()["detail"] == "請輸入 4 個不重複的數字"
    assert len(b.current_room()["game"]["guesses"]) == 1


def test_be12_連猜中格式錯誤不扣次數(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    a.post("guesses", {"guess": "1123"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        assert room["game"]["triple_guess_remaining"] == 2
        assert len(room["game"]["guesses"]) == 1


def a_used_up_triple_guess(client) -> tuple[Player, Player]:
    """Fixture「A 用完連猜三次」：輪到 B，A 的停牌待執行。"""
    a, b = a_has_two_guesses_left(client)
    a.post("guesses", {"guess": "5678"})
    a.post("guesses", {"guess": "5687"})
    return a, b


def stun_pending_of(player: Player, game: dict) -> bool:
    [use] = [u for u in game["skill_uses"] if u["player_id"] == player.id]
    return use["stun_pending"]


def test_be13_連猜用完後雙方讀得到停牌(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    a.post("guesses", {"guess": "5678"})
    a.post("guesses", {"guess": "5687"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        assert stun_pending_of(a, room["game"]) is True
        assert room["status"] == "playing"


def test_be14_停牌的回合自動跳過(client):
    # Arrange
    a, b = a_used_up_triple_guess(client)

    # Act
    res = b.post("guesses", {"guess": "5678"})

    # Assert
    assert res.status_code == 200
    assert res.json()["game"]["turn_player_id"] == b.id
    assert res.json()["status"] == "playing"


def test_be15_停牌執行後狀態改為已執行(client):
    # Arrange
    a, b = a_used_up_triple_guess(client)

    # Act
    b.post("guesses", {"guess": "5678"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        assert stun_pending_of(a, room["game"]) is False
        assert room["status"] == "playing"


def a_stun_skipped(client) -> tuple[Player, Player]:
    """Fixture「A 的停牌已跳過」：A 停牌後，再次輪到 B。"""
    a, b = a_used_up_triple_guess(client)
    b.post("guesses", {"guess": "5678"})
    return a, b


def test_be16_停牌只跳過一個回合(client):
    # Arrange
    a, b = a_stun_skipped(client)

    # Act
    res = b.post("guesses", {"guess": "5687"})

    # Assert
    assert res.status_code == 200
    assert res.json()["game"]["turn_player_id"] == a.id
    assert res.json()["status"] == "playing"


def test_be17_雙方都停牌時各跳過一個回合(client):
    # Arrange
    a, b = a_used_up_triple_guess(client)
    b.post("skills/triple-guess")
    b.post("guesses", {"guess": "5678"})
    b.post("guesses", {"guess": "5687"})

    # Act
    res = b.post("guesses", {"guess": "5768"})

    # Assert
    assert res.status_code == 200
    game = res.json()["game"]
    assert game["turn_player_id"] == a.id
    assert stun_pending_of(a, game) is False
    assert stun_pending_of(b, game) is False
    assert res.json()["status"] == "playing"


def test_be18_連猜途中離開由對手獲勝(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    a.post("leave")

    # Assert
    room = b.current_room()
    assert room["status"] == "finished"
    assert room["game"]["winner_id"] == b.id
    assert room["game"]["end_reason"] == "opponent_left"
    assert len(room["game"]["guesses"]) == 1


def a_turn_again(client) -> tuple[Player, Player]:
    """Fixture「再次輪到 A」：A 已用過連猜三次，停牌結束後輪到 A。"""
    a, b = a_stun_skipped(client)
    b.post("guesses", {"guess": "5687"})
    return a, b


def test_be19_用過的連猜三次不能再用(client):
    # Arrange
    a, b = a_turn_again(client)

    # Act
    res = a.post("skills/triple-guess")

    # Assert
    assert res.status_code == 409
    assert res.json()["detail"] == "這個技能已用過"
    assert len(b.current_room()["game"]["skill_uses"]) == 1


def test_be20_還沒輪到的玩家不能用連猜三次(client):
    # Arrange
    a, b = battle(client)

    # Act
    res = b.post("skills/triple-guess")

    # Assert
    assert res.status_code == 409
    assert res.json()["detail"] == "還沒輪到你"
    game = a.current_room()["game"]
    assert game["skill_uses"] == []
    assert game["turn_player_id"] == a.id


def test_be21_用過連猜三次後不再列為可用(client):
    # Arrange
    a, b = battle(client)

    # Act
    a.post("skills/triple-guess")

    # Assert
    for room in (a.current_room(), b.current_room()):
        available = room["game"]["available_skills"]
        assert available[str(a.id)] == ["change_secret"]
        assert available[str(b.id)] == ["triple_guess", "change_secret"]


def test_be22_同時送出兩次連猜三次只算一次(client):
    # Arrange
    a, b = battle(client)

    # Act
    with ThreadPoolExecutor(max_workers=2) as pool:
        requests = [pool.submit(a.post, "skills/triple-guess") for _ in range(2)]
        statuses = sorted(request.result().status_code for request in requests)

    # Assert
    assert statuses == [200, 409]
    assert b.current_room()["game"]["turn_player_id"] == a.id


def test_be23_新答案存入後能讀回(room_store, player_store):
    # Arrange
    room_id, ming_id, hua_id = room_in_battle(room_store, player_store)

    # Act
    with room_store.transaction() as rooms:
        rooms.get(room_id).change_secret(ming_id, "5079")
    with room_store.transaction() as rooms:
        room = rooms.get(room_id)

    # Assert
    assert room.seat_of(ming_id).secret == "5079"
    assert room.seat_of(hua_id).secret == "1234"


def test_be24_更改答案的使用紀錄存入後能讀回(room_store, player_store):
    # Arrange
    room_id, ming_id, _ = room_in_battle(room_store, player_store)

    # Act
    with room_store.transaction() as rooms:
        rooms.get(room_id).change_secret(ming_id, "5079")
    with room_store.transaction() as rooms:
        room = rooms.get(room_id)
        try:
            room.change_secret(ming_id, "0567")
            rejected = None
        except NotAllowedNow as error:
            rejected = error

    # Assert
    assert isinstance(rejected, NotAllowedNow)
    assert room.seat_of(ming_id).secret == "5079"


def b_turn(client) -> tuple[Player, Player]:
    """Fixture「輪到 B 的對戰」：輪到 B，猜測紀錄有 A 的 1458（1A1B）。"""
    a, b = battle(client)
    a.post("guesses", {"guess": "1458"})
    return a, b


def test_be25_更改答案後仍輪到自己(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    res = b.post("skills/change-secret", {"secret": "5079"})

    # Assert
    assert res.status_code == 200
    assert res.json()["game"]["turn_player_id"] == b.id
    assert res.json()["status"] == "playing"


def b_changed_secret(client) -> tuple[Player, Player]:
    """Fixture「B 已更改答案」：輪到 B，B 的答案是 5079。"""
    a, b = b_turn(client)
    b.post("skills/change-secret", {"secret": "5079"})
    return a, b


def test_be26_更改答案後完成一般猜測(client):
    # Arrange
    a, b = b_changed_secret(client)

    # Act
    res = b.post("guesses", {"guess": "5678"})

    # Assert
    assert res.status_code == 200
    game = res.json()["game"]
    assert game["guesses"][1]["player_id"] == b.id
    assert game["guesses"][1]["guess"] == "5678"
    assert game["turn_player_id"] == a.id
    assert game["guesses"][0]["guess"] == "1458"


def b_changed_secret_and_guessed(client) -> tuple[Player, Player]:
    """Fixture「B 已更改答案並猜完」：輪到 A，B 的答案是 5079。"""
    a, b = b_changed_secret(client)
    b.post("guesses", {"guess": "5678"})
    return a, b


def test_be27_猜中新答案獲勝(client):
    # Arrange
    a, b = b_changed_secret_and_guessed(client)

    # Act
    res = a.post("guesses", {"guess": "5079"})

    # Assert
    assert res.status_code == 200
    assert res.json()["status"] == "finished"
    assert res.json()["game"]["winner_id"] == a.id
    assert res.json()["game"]["guesses"][0]["guess"] == "1458"


def test_be28_猜舊答案依新答案計分(client):
    # Arrange
    a, b = b_changed_secret_and_guessed(client)

    # Act
    a.post("guesses", {"guess": "1234"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        guess = room["game"]["guesses"][2]
        assert guess["player_id"] == a.id
        assert guess["guess"] == "1234"
        assert (guess["a"], guess["b"]) == (0, 0)
        assert room["status"] == "playing"


def test_be29_新答案格式錯誤被拒絕(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    res = b.post("skills/change-secret", {"secret": "1123"})

    # Assert
    assert res.status_code == 422
    assert res.json()["detail"] == "請輸入 4 個不重複的數字"
    assert b.current_room()["my_secret"] == "1234"


def test_be30_新答案和目前答案相同被拒絕(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    res = b.post("skills/change-secret", {"secret": "1234"})

    # Assert
    assert res.status_code == 422
    assert res.json()["detail"] == "新答案要和目前的答案不同"
    assert b.current_room()["my_secret"] == "1234"


def test_be31_被拒絕的新答案不算用過(client):
    # Arrange
    a, b = b_turn(client)
    b.post("skills/change-secret", {"secret": "1123"})

    # Act
    res = b.post("skills/change-secret", {"secret": "5079"})

    # Assert
    assert res.status_code == 200
    assert res.json()["my_secret"] == "5079"
    assert res.json()["game"]["turn_player_id"] == b.id


def test_be32_更改答案後舊紀錄不變(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    b.post("skills/change-secret", {"secret": "5079"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        [guess] = room["game"]["guesses"]
        assert guess["guess"] == "1458"
        assert (guess["a"], guess["b"]) == (1, 1)
        assert room["status"] == "playing"


def test_be33_更改答案的位置可以讀到(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    b.post("skills/change-secret", {"secret": "5079"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        [use] = room["game"]["skill_uses"]
        assert use["player_id"] == b.id
        assert use["skill"] == "change_secret"
        assert use["guess_count"] == 1
        assert len(room["game"]["guesses"]) == 1


def battle_with_different_secrets(client) -> tuple[Player, Player]:
    """Fixture「答案不同的對戰」：回傳 (A, B)，輪到 A，小明的答案是 1234，小華的答案是 0567。"""
    return battle(client, hua_secret="0567")


def test_be34_對手看不到新舊答案(client):
    # Arrange
    a, b = battle_with_different_secrets(client)
    a_original_secret, b_original_secret = ("1234", "0567") if a.nickname == "小明" else ("0567", "1234")

    # Act
    a.post("skills/change-secret", {"secret": "5079"})

    # Assert
    res = b.client.get("/api/players/me/room", headers=b.headers)
    assert a_original_secret not in res.text
    assert "5079" not in res.text
    assert res.json()["game"]["secrets"] is None
    assert res.json()["my_secret"] == b_original_secret


def test_be35_結束後公開最後的答案(client):
    # Arrange
    a, b = b_changed_secret_and_guessed(client)

    # Act
    a.post("guesses", {"guess": "5079"})

    # Assert
    a_room, b_room = a.current_room(), b.current_room()
    for room in (a_room, b_room):
        assert room["game"]["secrets"][str(b.id)] == "5079"
    assert a_room["my_secret"] == "1234"


def test_be36_用過更改答案後不再列為可用(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    b.post("skills/change-secret", {"secret": "5079"})

    # Assert
    for room in (a.current_room(), b.current_room()):
        available = room["game"]["available_skills"]
        assert available[str(b.id)] == ["triple_guess"]
        assert available[str(a.id)] == ["triple_guess", "change_secret"]


def test_be37_更改答案後不能再用連猜三次(client):
    # Arrange
    a, b = b_changed_secret(client)

    # Act
    res = b.post("skills/triple-guess")

    # Assert
    assert res.status_code == 409
    assert res.json()["detail"] == "一回合只能用一個技能"
    assert len(a.current_room()["game"]["skill_uses"]) == 1


def test_be38_連猜中不能更改答案(client):
    # Arrange
    a, b = a_has_two_guesses_left(client)

    # Act
    res = a.post("skills/change-secret", {"secret": "5079"})

    # Assert
    assert res.status_code == 409
    assert res.json()["detail"] == "一回合只能用一個技能"
    assert a.current_room()["my_secret"] == "1234"


def test_be39_不使用技能時照常換人(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    res = b.post("guesses", {"guess": "5678"})

    # Assert
    assert res.status_code == 200
    assert res.json()["game"]["turn_player_id"] == a.id
    assert res.json()["game"]["guesses"][0]["guess"] == "1458"


def test_be40_送出猜測後不能更改答案(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    res = a.post("skills/change-secret", {"secret": "5079"})

    # Assert
    assert res.status_code == 409
    assert res.json()["detail"] == "還沒輪到你"
    assert a.current_room()["my_secret"] == "1234"


def test_be41_用過的更改答案不能再用(client):
    # Arrange
    a, b = b_changed_secret_and_guessed(client)
    a.post("guesses", {"guess": "1234"})

    # Act
    res = b.post("skills/change-secret", {"secret": "0567"})

    # Assert
    assert res.status_code == 409
    assert res.json()["detail"] == "這個技能已用過"
    assert b.current_room()["my_secret"] == "5079"


def test_be42_對戰中不能用設定答案改答案(client):
    # Arrange
    a, b = b_turn(client)

    # Act
    res = b.put("secret", {"secret": "5079"})

    # Assert
    assert res.status_code == 409
    assert b.current_room()["my_secret"] == "1234"


def test_be43_結束後不能用設定答案改答案(client):
    # Arrange
    a, b = battle(client)
    a.post("guesses", {"guess": "1234"})

    # Act
    res = b.put("secret", {"secret": "5079"})

    # Assert
    assert res.status_code == 409
    assert b.current_room()["my_secret"] == "1234"
