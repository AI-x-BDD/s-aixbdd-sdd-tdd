package tw.connectfour;

import com.fasterxml.jackson.databind.JsonNode;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.boot.test.context.SpringBootTest.WebEnvironment.RANDOM_PORT;

@SpringBootTest(webEnvironment = RANDOM_PORT)
@Import(GameHttpTest.FixedClock.class)
class GameHttpTest {
    @Autowired
    private TestRestTemplate client;

    @Test
    @DisplayName("BE-11 以 HTTP 建立雙人空局")
    void createsEmptyLocalGame() {
        // Act 執行
        var response = createGame("LOCAL");

        // Assert 驗證
        assertThat(response.getStatusCode().value()).isEqualTo(201);
        var game = response.getBody();
        assertThat(game).isNotNull();
        var id = UUID.fromString(game.required("gameId").asText());
        assertThat(response.getHeaders().getLocation()).hasToString("/api/games/" + id);
        assertThat(game.required("mode").asText()).isEqualTo("LOCAL");
        assertThat(game.required("turnNumber").asInt()).isEqualTo(1);
        assertThat(game.required("nextParticipant").asText()).isEqualTo("FIRST");
        assertThat(game.required("result").asText()).isEqualTo("IN_PROGRESS");
        assertThat(game.required("winner").isNull()).isTrue();
        var board = game.required("board");
        assertThat(board).hasSize(6);
        for (var row : board) {
            assertThat(row).hasSize(7).allMatch(JsonNode::isNull);
        }

        var malformed = postRawJson("/api/games", """
                {"mode":"LOCAL"} {}
                """);
        assertThat(malformed.getStatusCode().value()).isEqualTo(400);
        assertThat(malformed.getBody().required("code").asText()).isEqualTo("INVALID_REQUEST");
    }

    @Test
    @DisplayName("BE-12 依 ID 讀回相同快照")
    void readsTheRequestedGameSnapshot() {
        // Arrange 準備
        var local = createGame("LOCAL");
        var robot = createGame("ROBOT");
        assertThat(local.getStatusCode().value()).isEqualTo(201);
        assertThat(robot.getStatusCode().value()).isEqualTo(201);
        assertThat(robot.getBody().required("gameId")).isNotEqualTo(local.getBody().required("gameId"));
        var path = "/api/games/" + local.getBody().required("gameId").asText();

        // Act 執行
        var response = client.getForEntity(path, JsonNode.class);

        // Assert 驗證
        assertThat(response.getStatusCode().value()).isEqualTo(200);
        assertThat(response.getBody()).isEqualTo(local.getBody());
    }

    @Test
    @DisplayName("BE-13 雙人落子回傳落點與快照")
    void returnsLocalMoveAndUpdatedSnapshot() {
        // Arrange 準備
        var path = createLocalGamePath();

        // Act 執行
        var response = playMove(path, 4, 1);

        // Assert 驗證
        assertThat(response.getStatusCode().value()).isEqualTo(200);
        var body = response.getBody();
        var moves = body.required("moves");
        var game = body.required("game");
        assertThat(moves).hasSize(1);
        assertMove(moves.required(0), "FIRST", 4, 6, 1);
        assertThat(game.required("mode").asText()).isEqualTo("LOCAL");
        assertThat(game.required("nextParticipant").asText()).isEqualTo("SECOND");
        assertThat(game.required("turnNumber").asInt()).isEqualTo(2);
        for (int row = 0; row < 6; row++) {
            for (int column = 0; column < 7; column++) {
                var cell = game.required("board").required(row).required(column);
                if (row == 5 && column == 3) {
                    assertThat(cell.asText()).isEqualTo("FIRST");
                } else {
                    assertThat(cell.isNull()).isTrue();
                }
            }
        }

        // Act 改用帶小數與指數的 JSON 整數，先確認非法值不會改變盤面
        var alternatePath = createLocalGamePath();
        var before = readGame(alternatePath);
        for (String invalid : List.of(
                """
                {"column":4,"expectedTurnNumber":1} {}
                """,
                """
                {"column":"4","expectedTurnNumber":1}
                """,
                """
                {"column":4.0000000000000001,"expectedTurnNumber":1}
                """,
                """
                {"column":4,"expectedTurnNumber":1.0000000000000001}
                """,
                """
                {"column":2147483648,"expectedTurnNumber":1}
                """,
                """
                {"column":0,"expectedTurnNumber":1}
                """,
                """
                {"column":8,"expectedTurnNumber":1}
                """,
                """
                {"column":4,"expectedTurnNumber":43}
                """)) {
            var rejected = postRawJson(alternatePath + "/moves", invalid);
            assertThat(rejected.getStatusCode().value()).as(invalid).isEqualTo(400);
            assertThat(rejected.getBody().required("code").asText()).isEqualTo("INVALID_REQUEST");
        }
        assertThat(readGame(alternatePath)).isEqualTo(before);

        var equivalent = postRawJson(alternatePath + "/moves", """
                {"column":4.0,"expectedTurnNumber":1e0}
                """);

        // Assert 合法的兩種表示得到相同落點與快照
        assertThat(equivalent.getStatusCode().value()).isEqualTo(200);
        var equivalentMove = equivalent.getBody();
        assertThat(equivalentMove.required("moves")).isEqualTo(moves);
        var equivalentGame = equivalentMove.required("game");
        assertThat(equivalentGame.required("gameId")).isEqualTo(before.required("gameId"));
        for (String field : List.of("board", "mode", "turnNumber", "nextParticipant", "result", "winner")) {
            assertThat(equivalentGame.required(field)).isEqualTo(game.required(field));
        }
    }

    @Test
    @DisplayName("BE-14 HTTP 拒絕滿欄並保留狀態")
    void rejectsFullColumnOverHttp() {
        // Arrange 準備
        var path = createLocalGamePath();
        for (int turn = 1; turn <= 6; turn++) {
            assertThat(playMove(path, 1, turn).getStatusCode().value()).isEqualTo(200);
        }
        var before = readGame(path);

        // Act 執行
        var rejected = playMove(path, 1, 7);

        // Assert 驗證
        assertConflict(rejected, "COLUMN_FULL");
        assertThat(readGame(path)).isEqualTo(before);
    }

    private void assertConflict(ResponseEntity<JsonNode> response, String code) {
        assertThat(response.getStatusCode().value()).isEqualTo(409);
        assertThat(response.getBody().required("code").asText()).isEqualTo(code);
    }

    private String createLocalGamePath() {
        return createGamePath("LOCAL");
    }

    private String createGamePath(String mode) {
        var response = createGame(mode);
        assertThat(response.getStatusCode().value()).isEqualTo(201);
        return "/api/games/" + response.getBody().required("gameId").asText();
    }

    private ResponseEntity<JsonNode> playMove(String path, int column, int turn) {
        return client.postForEntity(path + "/moves",
                Map.of("column", column, "expectedTurnNumber", turn), JsonNode.class);
    }

    private ResponseEntity<JsonNode> postRawJson(String path, String json) {
        var headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        return client.postForEntity(path, new HttpEntity<>(json, headers), JsonNode.class);
    }

    private JsonNode readGame(String path) {
        var response = client.getForEntity(path, JsonNode.class);
        assertThat(response.getStatusCode().value()).isEqualTo(200);
        return response.getBody();
    }

    @Test
    @DisplayName("BE-15 HTTP 拒絕已送過的手數")
    void rejectsRepeatedTurnOverHttp() {
        // Arrange 準備
        var path = createLocalGamePath();
        var first = playMove(path, 4, 1);
        assertThat(first.getStatusCode().value()).isEqualTo(200);
        var before = first.getBody().required("game");

        // Act 執行
        var rejected = playMove(path, 4, 1);

        // Assert 驗證
        assertConflict(rejected, "STALE_TURN");
        assertThat(readGame(path)).isEqualTo(before);
    }

    @Test
    @DisplayName("BE-16 HTTP 拒絕結束後落子")
    void rejectsMovesAfterGameEnds() {
        // Arrange 準備
        var path = createLocalGamePath();
        int turn = 1;
        for (int column : new int[] {1, 2, 1, 2, 1, 2, 1}) {
            assertThat(playMove(path, column, turn++).getStatusCode().value()).isEqualTo(200);
        }
        var before = readGame(path);

        // Act 執行
        var rejected = playMove(path, 3, 8);

        // Assert 驗證
        assertConflict(rejected, "GAME_FINISHED");
        assertThat(before.required("result").asText()).isEqualTo("WIN");
        assertThat(before.required("winner").asText()).isEqualTo("FIRST");
        assertThat(readGame(path)).isEqualTo(before);
    }

    @Test
    @DisplayName("BE-21 機器人模式同一回應含兩手")
    void returnsPlayerAndRobotMovesInOneResponse() {
        // Arrange 準備
        var path = createGamePath("ROBOT");

        // Act 執行
        var response = playMove(path, 4, 1);

        // Assert 驗證
        assertThat(response.getStatusCode().value()).isEqualTo(200);
        var body = response.getBody();
        var moves = body.required("moves");
        var snapshot = body.required("game");
        assertThat(moves).hasSize(2);
        assertMove(moves.required(0), "FIRST", 4, 6, 1);
        assertMove(moves.required(1), "SECOND", 4, 5, 2);
        assertThat(snapshot.required("mode").asText()).isEqualTo("ROBOT");
        assertThat(snapshot.required("nextParticipant").asText()).isEqualTo("FIRST");
        assertThat(snapshot.required("turnNumber").asInt()).isEqualTo(3);
        var cells = snapshot.required("board");
        assertThat(cells).hasSize(6);
        for (int row = 0; row < 6; row++) {
            assertThat(cells.required(row)).hasSize(7);
            for (int column = 0; column < 7; column++) {
                var cell = cells.required(row).required(column);
                if (column == 3 && row == 5) {
                    assertThat(cell.asText()).isEqualTo("FIRST");
                } else if (column == 3 && row == 4) {
                    assertThat(cell.asText()).isEqualTo("SECOND");
                } else {
                    assertThat(cell.isNull()).isTrue();
                }
            }
        }

        // Act 第 4 欄填滿後，玩家改下第 7 欄
        for (int turn : new int[] {3, 5}) {
            assertThat(playMove(path, 4, turn).getStatusCode().value()).isEqualTo(200);
        }
        var afterFullColumn = playMove(path, 7, 7);

        // Assert 機器人保留滿欄棋子，改在第 3 欄回手
        assertThat(afterFullColumn.getStatusCode().value()).isEqualTo(200);
        var updatedGame = afterFullColumn.getBody().required("game");
        var nextMoves = afterFullColumn.getBody().required("moves");
        assertThat(nextMoves).hasSize(2);
        assertMove(nextMoves.required(0), "FIRST", 7, 6, 7);
        assertMove(nextMoves.required(1), "SECOND", 3, 6, 8);
        assertThat(updatedGame.required("nextParticipant").asText()).isEqualTo("FIRST");
        assertThat(updatedGame.required("turnNumber").asInt()).isEqualTo(9);
        for (int row = 0; row < 6; row++) {
            var expected = row % 2 == 0 ? "SECOND" : "FIRST";
            assertThat(updatedGame.required("board").required(row).required(3).asText())
                    .isEqualTo(expected);
        }
    }

    private void assertMove(JsonNode move, String participant, int column, int row, int turn) {
        assertThat(move.required("participant").asText()).isEqualTo(participant);
        assertThat(move.required("column").asInt()).isEqualTo(column);
        assertThat(move.required("row").asInt()).isEqualTo(row);
        assertThat(move.required("turnNumber").asInt()).isEqualTo(turn);
    }

    @Test
    @DisplayName("BE-22 機器人對局玩家勝利後不加手")
    void stopsRobotReplyAfterPlayerWins() {
        // Arrange 準備
        var path = createGamePath("ROBOT");
        int turn = 1;
        for (int column : new int[] {4, 6, 5}) {
            var response = playMove(path, column, turn);
            assertThat(response.getStatusCode().value()).isEqualTo(200);
            turn += 2;
        }

        // Act 執行
        var response = playMove(path, 7, 7);

        // Assert 驗證
        assertThat(response.getStatusCode().value()).isEqualTo(200);
        var body = response.getBody();
        var moves = body.required("moves");
        var game = body.required("game");
        assertThat(moves).hasSize(1);
        assertMove(moves.required(0), "FIRST", 7, 6, 7);
        assertThat(game.required("result").asText()).isEqualTo("WIN");
        assertThat(game.required("winner").asText()).isEqualTo("FIRST");
        assertThat(game.required("nextParticipant").isNull()).isTrue();
        assertThat(game.required("turnNumber").isNull()).isTrue();
        var rows = new String[] {".......", ".......", ".......", "...B...", "...B...", "..BAAAA"};
        for (int row = 0; row < 6; row++) {
            for (int column = 0; column < 7; column++) {
                String expected = switch (rows[row].charAt(column)) {
                    case 'A' -> "FIRST";
                    case 'B' -> "SECOND";
                    default -> "null";
                };
                assertThat(game.required("board").required(row).required(column).asText()).isEqualTo(expected);
            }
        }
    }

    private ResponseEntity<JsonNode> createGame(String mode) {
        return client.postForEntity("/api/games", Map.of("mode", mode), JsonNode.class);
    }

    @TestConfiguration(proxyBeanMethods = false)
    static class FixedClock {
        @Bean
        Clock clock() {
            return Clock.fixed(Instant.parse("2026-12-13T00:00:00Z"), ZoneOffset.UTC);
        }
    }
}
