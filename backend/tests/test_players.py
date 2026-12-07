"""FR-014：玩家只要輸入 1 到 12 個字的暱稱就能進入平臺。"""


def test_player_enters_platform_with_nickname(client):
    res = client.post("/api/players", json={"nickname": "小明"})

    assert res.status_code == 201
    body = res.json()
    assert body["nickname"] == "小明"
    assert body["token"]


def test_empty_nickname_is_rejected_with_hint(client):
    res = client.post("/api/players", json={"nickname": ""})

    assert res.status_code == 422
    assert res.json()["detail"] == "請輸入 1 到 12 個字的暱稱"


def test_nickname_longer_than_12_characters_is_rejected(client):
    res = client.post("/api/players", json={"nickname": "一二三四五六七八九十壹貳參"})

    assert res.status_code == 422
    assert res.json()["detail"] == "請輸入 1 到 12 個字的暱稱"


def test_nickname_of_exactly_12_characters_is_accepted(client):
    res = client.post("/api/players", json={"nickname": "一二三四五六七八九十壹貳"})

    assert res.status_code == 201
