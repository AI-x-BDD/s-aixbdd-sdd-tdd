package tw.connectfour.controller;

import com.fasterxml.jackson.databind.JsonNode;
import java.net.URI;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import tw.connectfour.domain.Board;
import tw.connectfour.domain.Game;
import tw.connectfour.service.GameService;

@RestController
@RequestMapping("/api/games")
class GameController {
    private record ApiError(String code, String message) {}

    private final GameService games;

    GameController(GameService games) {
        this.games = games;
    }

    @PostMapping
    ResponseEntity<GameService.GameSnapshot> createGame(@RequestBody JsonNode request) {
        var mode = GameService.Mode.valueOf(request.path("mode").asText());
        var game = games.create(mode);
        return ResponseEntity.created(URI.create("/api/games/" + game.gameId())).body(game);
    }

    @GetMapping("/{gameId}")
    GameService.GameSnapshot getGame(@PathVariable String gameId) {
        return games.get(parseId(gameId));
    }

    @PostMapping("/{gameId}/moves")
    GameService.MoveResponse playMove(@PathVariable String gameId, @RequestBody JsonNode request) {
        UUID id = parseId(gameId);
        int column = requiredInt(request, "column", Board.COLUMNS);
        int expectedTurn = requiredInt(request, "expectedTurnNumber", Game.MAX_TURNS);
        return games.play(id, column, expectedTurn);
    }

    private int requiredInt(JsonNode request, String field, int maximum) {
        JsonNode value = request.path(field);
        if (!value.canConvertToExactIntegral() || !value.canConvertToInt()
                || value.intValue() < 1 || value.intValue() > maximum) {
            throw new IllegalArgumentException("落子資料格式錯誤");
        }
        return value.intValue();
    }

    private UUID parseId(String gameId) {
        UUID id = UUID.fromString(gameId);
        if (!id.toString().equalsIgnoreCase(gameId)) {
            throw new IllegalArgumentException("對局 ID 格式錯誤");
        }
        return id;
    }

    @ExceptionHandler({IllegalArgumentException.class, HttpMessageNotReadableException.class})
    ResponseEntity<ApiError> invalidRequest() {
        return ResponseEntity.badRequest().body(new ApiError("INVALID_REQUEST", "請檢查輸入資料。"));
    }

    @ExceptionHandler(GameService.GameFinishedException.class)
    ResponseEntity<ApiError> gameFinished() {
        return conflict("GAME_FINISHED", "這場對局已結束。");
    }

    @ExceptionHandler(GameService.StaleTurnException.class)
    ResponseEntity<ApiError> staleTurn() {
        return conflict("STALE_TURN", "回合已更新，請查看最新棋盤。");
    }

    @ExceptionHandler(Game.ColumnFullException.class)
    ResponseEntity<ApiError> columnFull() {
        return conflict("COLUMN_FULL", "這一欄已滿，請選擇其他欄。");
    }

    private ResponseEntity<ApiError> conflict(String code, String message) {
        return ResponseEntity.status(409).body(new ApiError(code, message));
    }

    @ExceptionHandler(GameService.GameNotFoundException.class)
    ResponseEntity<ApiError> gameNotFound() {
        return ResponseEntity.status(404)
                .body(new ApiError("GAME_NOT_FOUND", "找不到這場對局，請選擇模式重新開始。"));
    }
}
