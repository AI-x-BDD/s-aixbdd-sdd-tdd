package tw.connectfour.controller;

import com.fasterxml.jackson.databind.JsonNode;
import java.util.UUID;

import org.springframework.context.annotation.Profile;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import tw.connectfour.domain.Board;
import tw.connectfour.domain.Game;
import tw.connectfour.service.OnlineRoomService;
import tw.connectfour.service.OnlineRoomService.CommandResponse;
import tw.connectfour.service.OnlineRoomService.RoomSnapshot;

@Profile("online")
@RestController
@RequestMapping("/api/online/rooms")
class OnlineRoomController {
    record CreateRequest(UUID operationId, String nickname) {}
    record JoinRequest(UUID operationId, String roomCode, String nickname) {}
    record MessageRequest(UUID operationId, JsonNode body) {}
    record OperationRequest(UUID operationId) {}
    record MoveRequest(UUID operationId, UUID gameId, JsonNode expectedTurnNumber, JsonNode columnNumber) {}
    static final class InvalidColumn extends IllegalArgumentException {}
    static final class InvalidTurn extends IllegalArgumentException {}

    private final OnlineRoomService rooms;

    OnlineRoomController(OnlineRoomService rooms) {
        this.rooms = rooms;
    }

    @PostMapping
    ResponseEntity<CommandResponse> createOnlineRoom(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestBody CreateRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED).cacheControl(CacheControl.noStore())
                .body(rooms.create(authorization, request.operationId(), request.nickname()));
    }

    @PostMapping("/join")
    ResponseEntity<CommandResponse> joinOnlineRoom(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestBody JoinRequest request) {
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .body(rooms.join(authorization, request.operationId(), request.roomCode(), request.nickname()));
    }

    @PostMapping("/{roomId}/ready")
    ResponseEntity<CommandResponse> readyOnlineRoom(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @PathVariable UUID roomId, @RequestBody OperationRequest request) {
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .body(rooms.ready(authorization, roomId, request.operationId()));
    }

    @PostMapping("/{roomId}/leave")
    ResponseEntity<CommandResponse> leaveOnlineRoom(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @PathVariable UUID roomId, @RequestBody OperationRequest request) {
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .body(rooms.leave(authorization, roomId, request.operationId()));
    }

    @PostMapping("/{roomId}/sync")
    ResponseEntity<RoomSnapshot> syncOnlineRoom(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @PathVariable UUID roomId) {
        return ResponseEntity.ok().cacheControl(CacheControl.noStore()).body(rooms.sync(authorization, roomId));
    }

    @PostMapping("/{roomId}/messages")
    ResponseEntity<CommandResponse> sendOnlineMessage(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @PathVariable UUID roomId, @RequestBody MessageRequest request) {
        var body = request.body();
        String text = body != null && body.isTextual() ? body.textValue() : null;
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .body(rooms.sendMessage(authorization, roomId, request.operationId(), text));
    }

    @PostMapping("/{roomId}/moves")
    ResponseEntity<CommandResponse> playOnlineMove(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @PathVariable UUID roomId, @RequestBody MoveRequest request) {
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .body(rooms.play(authorization, roomId, request.operationId(), request.gameId(),
                        turnNumber(request.expectedTurnNumber()), columnNumber(request.columnNumber())));
    }

    private int columnNumber(JsonNode value) {
        if (!inRange(value, Board.COLUMNS)) {
            throw new InvalidColumn();
        }
        return value.intValue();
    }

    private int turnNumber(JsonNode value) {
        if (!inRange(value, Game.MAX_TURNS)) {
            throw new InvalidTurn();
        }
        return value.intValue();
    }

    private boolean inRange(JsonNode value, int maximum) {
        return value != null && value.canConvertToExactIntegral() && value.canConvertToInt()
                && value.intValue() >= 1 && value.intValue() <= maximum;
    }
}
