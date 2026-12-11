"""HTTP 路由：解析請求 → 呼叫服務 → 把結果轉成 JSON。這裡沒有業務規則。"""

from typing import Annotated

from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel

from ..domain.player import Player
from ..services.player_service import PlayerService
from ..services.room_service import RoomService
from .presenters import present_room


class EnterRequest(BaseModel):
    nickname: str


class MatchRequest(BaseModel):
    code: str


class SecretRequest(BaseModel):
    secret: str


class GuessRequest(BaseModel):
    guess: str


class MessageRequest(BaseModel):
    text: str


def build_router(players: PlayerService, rooms: RoomService) -> APIRouter:
    router = APIRouter(prefix="/api")

    def signed_in_player(authorization: str = Header(default="")) -> Player:
        return players.identify(authorization.removeprefix("Bearer ").strip())

    Me = Annotated[Player, Depends(signed_in_player)]

    @router.post("/players", status_code=201)
    def enter(body: EnterRequest):
        player_pass = players.enter(body.nickname)
        return {
            "id": player_pass.player.id,
            "nickname": player_pass.player.nickname,
            "token": player_pass.token,
        }

    @router.post("/matches")
    def match(body: MatchRequest, me: Me):
        return present_room(rooms.match(me, body.code), me.id)

    @router.get("/players/me/room")
    def current_room(me: Me):
        return present_room(rooms.current_room(me), me.id)

    @router.get("/rooms/{room_id}")
    def look(room_id: int, me: Me):
        return present_room(rooms.look(me, room_id), me.id)

    @router.post("/rooms/{room_id}/leave", status_code=204)
    def leave(room_id: int, me: Me):
        rooms.leave(me, room_id)

    @router.put("/rooms/{room_id}/secret")
    def set_secret(room_id: int, body: SecretRequest, me: Me):
        return present_room(rooms.set_secret(me, room_id, body.secret), me.id)

    @router.post("/rooms/{room_id}/ready")
    def get_ready(room_id: int, me: Me):
        return present_room(rooms.get_ready(me, room_id), me.id)

    @router.post("/rooms/{room_id}/start")
    def start(room_id: int, me: Me):
        return present_room(rooms.start(me, room_id), me.id)

    @router.post("/rooms/{room_id}/guesses")
    def guess(room_id: int, body: GuessRequest, me: Me):
        return present_room(rooms.guess(me, room_id, body.guess), me.id)

    @router.post("/rooms/{room_id}/skills/triple-guess")
    def use_triple_guess(room_id: int, me: Me):
        return present_room(rooms.use_triple_guess(me, room_id), me.id)

    @router.post("/rooms/{room_id}/skills/change-secret")
    def use_change_secret(room_id: int, body: SecretRequest, me: Me):
        return present_room(rooms.change_secret(me, room_id, body.secret), me.id)

    @router.post("/rooms/{room_id}/messages")
    def send_message(room_id: int, body: MessageRequest, me: Me):
        return present_room(rooms.send_message(me, room_id, body.text), me.id)

    return router
