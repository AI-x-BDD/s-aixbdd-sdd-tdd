package tw.connectfour.controller;

import org.springframework.context.annotation.Profile;
import org.springframework.http.CacheControl;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

import tw.connectfour.domain.Game;
import tw.connectfour.persistence.OnlineRoomStore.GamePaused;
import tw.connectfour.persistence.OnlineRoomStore.InvalidMessage;
import tw.connectfour.domain.OnlineRoom;
import tw.connectfour.service.OnlineRoomService.Rejected;

@Profile("online")
@RestControllerAdvice(assignableTypes = OnlineRoomController.class)
class OnlineRoomErrorHandler {
    private record ErrorResponse(String code, String message) {}

    @ExceptionHandler(Rejected.class)
    ResponseEntity<ErrorResponse> rejected(Rejected error) {
        return error(error.status(), error.code(), error.getMessage());
    }

    @ExceptionHandler({HttpMessageNotReadableException.class, MethodArgumentTypeMismatchException.class,
            OnlineRoomController.InvalidTurn.class})
    ResponseEntity<ErrorResponse> invalidRequest() {
        return error(400, "INVALID_REQUEST", "請檢查輸入資料。");
    }

    @ExceptionHandler(OnlineRoom.WrongTurn.class)
    ResponseEntity<ErrorResponse> wrongTurn() {
        return error(409, "WRONG_TURN", "還沒輪到你");
    }

    @ExceptionHandler(Game.ColumnFullException.class)
    ResponseEntity<ErrorResponse> columnFull() {
        return error(409, "COLUMN_FULL", "這一欄已滿");
    }

    @ExceptionHandler(OnlineRoomController.InvalidColumn.class)
    ResponseEntity<ErrorResponse> invalidColumn() {
        return error(400, "INVALID_COLUMN", "請選擇第 1 到第 7 欄");
    }

    @ExceptionHandler(InvalidMessage.class)
    ResponseEntity<ErrorResponse> invalidMessage() {
        return error(400, "INVALID_MESSAGE", "請輸入 1 至 100 字的訊息");
    }

    @ExceptionHandler(OnlineRoom.GameUnavailable.class)
    ResponseEntity<ErrorResponse> gameUnavailable() {
        return error(409, "GAME_UNAVAILABLE", "棋局不存在或已結束");
    }

    private ResponseEntity<ErrorResponse> error(int status, String code, String message) {
        return ResponseEntity.status(status).cacheControl(CacheControl.noStore()).body(new ErrorResponse(code, message));
    }

    @ExceptionHandler(GamePaused.class)
    ResponseEntity<ErrorResponse> gamePaused() {
        return error(409, "GAME_PAUSED", "等待對手重連");
    }
}
