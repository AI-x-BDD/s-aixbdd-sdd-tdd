"""FR-015：遊戲結束前，任何人都看不到別人的秘密答案；不在房間裡的人不能看房間。"""

from players import Player


def test_request_without_player_token_is_rejected(client):
    res = client.post("/api/matches", json={"code": "1234"})

    assert res.status_code == 401
    assert res.json()["detail"] == "請先輸入暱稱進入平臺"


def test_player_outside_room_cannot_view_it(client):
    a, outsider = Player(client, "小明"), Player(client, "路人")
    a.match("1234")
    a.put("secret", {"secret": "5079"})
    outsider.room_id = a.room_id

    res = client.get(f"/api/rooms/{a.room_id}", headers=outsider.headers)

    assert res.status_code == 404
    assert "5079" not in res.text
