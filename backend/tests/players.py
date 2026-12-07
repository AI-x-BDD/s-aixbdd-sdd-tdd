"""測試用的玩家：用真實 HTTP API 操作，像一個真的瀏覽器使用者。"""

import httpx


class Player:
    def __init__(self, client: httpx.Client, nickname: str):
        self.client = client
        res = client.post("/api/players", json={"nickname": nickname})
        assert res.status_code == 201, res.text
        body = res.json()
        self.id = body["id"]
        self.nickname = nickname
        self.headers = {"Authorization": f"Bearer {body['token']}"}
        self.room_id = None

    def match(self, code: str) -> httpx.Response:
        res = self.client.post(
            "/api/matches", json={"code": code}, headers=self.headers
        )
        if res.status_code == 200:
            self.room_id = res.json()["id"]
        return res

    def room(self) -> dict:
        res = self.client.get(f"/api/rooms/{self.room_id}", headers=self.headers)
        assert res.status_code == 200, res.text
        return res.json()

    def post(self, action: str, json: dict | None = None) -> httpx.Response:
        return self.client.post(
            f"/api/rooms/{self.room_id}/{action}", json=json, headers=self.headers
        )

    def put(self, action: str, json: dict) -> httpx.Response:
        return self.client.put(
            f"/api/rooms/{self.room_id}/{action}", json=json, headers=self.headers
        )


def nicknames(room: dict) -> list[str]:
    return [p["nickname"] for p in room["players"]]
