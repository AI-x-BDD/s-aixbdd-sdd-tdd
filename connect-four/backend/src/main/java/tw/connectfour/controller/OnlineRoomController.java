package tw.connectfour.controller;

import java.util.UUID;

import org.springframework.context.annotation.Profile;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import tw.connectfour.service.OnlineRoomService;
import tw.connectfour.service.OnlineRoomService.CommandResponse;
import tw.connectfour.service.OnlineRoomService.RoomSnapshot;

@Profile("online")
@RestController
@RequestMapping("/api/online/rooms")
class OnlineRoomController {
    record CreateRequest(UUID operationId, String nickname) {}
    record JoinRequest(UUID operationId, String roomCode, String nickname) {}
    record OperationRequest(UUID operationId) {}
    record MoveRequest(UUID operationId, UUID gameId, Integer expectedTurnNumber, Integer columnNumber) {}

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

    @PostMapping("/{roomId}/sync")
    ResponseEntity<RoomSnapshot> syncOnlineRoom(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @PathVariable UUID roomId) {
        return ResponseEntity.ok().cacheControl(CacheControl.noStore()).body(rooms.sync(authorization, roomId));
    }

    @PostMapping("/{roomId}/moves")
    ResponseEntity<CommandResponse> playOnlineMove(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @PathVariable UUID roomId, @RequestBody MoveRequest request) {
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .body(rooms.play(authorization, roomId, request.operationId(), request.gameId(),
                        request.expectedTurnNumber(), request.columnNumber()));
    }
}
