package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.Clock;
import java.time.Duration;
import java.util.Base64;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.context.ConfigurableApplicationContext;

import tw.connectfour.persistence.OnlineRoomStore;

class OnlineRoomHttpIT {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final String ROOMS = "/api/online/rooms";

    private static OnlineTestEnvironment environment;
    private static ConfigurableApplicationContext application;
    private static URI origin;
    private static HttpClient client;

    @BeforeAll
    static void startHttp() {
        environment = new OnlineTestEnvironment();
        application = environment.startHttp();
        origin = URI.create("http://127.0.0.1:" + application.getEnvironment().getProperty("local.server.port"));
        client = HttpClient.newHttpClient();
    }

    @Test
    @DisplayName("BE-04 同時以同鍵提交兩次已入座的加入請求")
    void concurrentBoundJoin() throws Exception {
        String visitor = credential();
        createRoom(visitor, "先入座");
        String code = createRoom(credential(), "房主").required("roomCode").asText();
        var request = Map.<String, Object>of("roomCode", code, "nickname", "來賓", "operationId", UUID.randomUUID());
        HttpAction attempt = http -> post(http, ROOMS + "/join", visitor, request);
        for (var response : concurrent(attempt, attempt)) {
            assertThat(response.statusCode()).isEqualTo(409);
            assertThat(JSON.readTree(response.body()).required("code").asText()).isEqualTo("SEAT_ALREADY_BOUND");
        }
    }

    @Test
    @DisplayName("BE-04 既有座位遭拒後重送維持原原因")
    void boundSeatRejectionSurvivesRoomFilling() throws Exception {
        String visitor = credential();
        createRoom(visitor, "先入座");
        var target = createRoom(credential(), "房主");
        String code = target.required("roomCode").asText();
        var request = Map.<String, Object>of("roomCode", code, "nickname", "來賓", "operationId", UUID.randomUUID());
        var first = post(ROOMS + "/join", visitor, request);
        assertThat(first.statusCode()).isEqualTo(409);
        assertThat(JSON.readTree(first.body()).required("code").asText()).isEqualTo("SEAT_ALREADY_BOUND");
        assertThat(post(ROOMS + "/join", credential(), request).statusCode()).isEqualTo(200);
        var retry = post(ROOMS + "/join", visitor, request);
        assertThat(retry.statusCode()).isEqualTo(first.statusCode());
        assertThat(JSON.readTree(retry.body())).isEqualTo(JSON.readTree(first.body()));
    }

    @Test
    @DisplayName("BE-07 先前被拒的房外操作不因後來入座而生效")
    void outsiderReplayAfterJoining() throws Exception {
        String host = credential();
        var target = createRoom(host, "房主");
        String path = ROOMS + "/" + target.required("id").asText();
        String visitor = credential();
        var action = Map.<String, Object>of("operationId", UUID.randomUUID());
        var before = post(path + "/ready", visitor, action);
        assertThat(before.statusCode()).isEqualTo(404);
        var joined = post(ROOMS + "/join", visitor, Map.of("roomCode", target.required("roomCode").asText(),
                "nickname", "來賓", "operationId", UUID.randomUUID()));
        assertThat(joined.statusCode()).isEqualTo(200);
        var retry = post(path + "/ready", visitor, action);
        assertThat(retry.statusCode()).isEqualTo(404);
        assertThat(JSON.readTree(retry.body())).isEqualTo(JSON.readTree(before.body()));
    }

    @Test
    @DisplayName("BE-04 房滿遭拒後重送維持拒絕，新操作才可補位")
    void replayFullJoinAfterVacancy() throws Exception {
        var pair = createPair();
        String newcomer = credential();
        String code = pair.room().required("roomCode").asText();
        var request = Map.<String, Object>of("roomCode", code, "nickname", "小張", "operationId", UUID.randomUUID());
        var full = post(ROOMS + "/join", newcomer, request);
        assertThat(full.statusCode()).isEqualTo(409);
        assertThat(JSON.readTree(full.body()).required("code").asText()).isEqualTo("ROOM_FULL");
        assertThat(post(pair.path() + "/leave", pair.guest(), Map.of("operationId", UUID.randomUUID()))
                .statusCode()).isEqualTo(200);
        var retry = post(ROOMS + "/join", newcomer, request);
        assertThat(retry.statusCode()).isEqualTo(409);
        assertThat(JSON.readTree(retry.body())).isEqualTo(JSON.readTree(full.body()));
        assertThat(sync(pair, pair.host()).required("members")).hasSize(1);
        var fresh = post(ROOMS + "/join", newcomer,
                Map.of("roomCode", code, "nickname", "小張", "operationId", UUID.randomUUID()));
        assertThat(fresh.statusCode()).isEqualTo(200);
        assertThat(sync(pair, pair.host()).required("members")).hasSize(2);
    }

    @Test
    @DisplayName("BE-04 最後一席只有一位訪客能加入")
    void onlyOneConcurrentGuestJoinsTheRemainingSeat() throws Exception {
        // 準備
        var room = createRoom(credential(), "小林");
        String code = room.required("roomCode").asText();

        // 執行
        var results = concurrent(
                http -> post(http, ROOMS + "/join", credential(),
                        Map.of("roomCode", code, "nickname", "小周", "operationId", UUID.randomUUID())),
                http -> post(http, ROOMS + "/join", credential(),
                        Map.of("roomCode", code, "nickname", "小張", "operationId", UUID.randomUUID())));

        // 驗證
        assertThat(results).extracting(HttpResponse::statusCode).containsExactlyInAnyOrder(200, 409);
        var accepted = results.stream().filter(response -> response.statusCode() == 200).findFirst().orElseThrow();
        var rejected = results.stream().filter(response -> response.statusCode() == 409).findFirst().orElseThrow();
        var joined = JSON.readTree(accepted.body()).required("room");
        assertThat(joined.required("id")).isEqualTo(room.required("id"));
        assertThat(joined.required("members").size()).isEqualTo(2);
        assertThat(joined.at("/members/0")).isEqualTo(room.at("/members/0"));
        assertThat(JSON.readTree(rejected.body()).required("code").asText()).isEqualTo("ROOM_FULL");
    }

    @AfterAll
    static void stopHttp() {
        try {
            if (client != null) {
                client.close();
            }
            if (application != null) {
                application.close();
            }
        } finally {
            if (environment != null) {
                environment.close();
            }
        }
    }

    @Test
    @DisplayName("BE-01 建立線上房間")
    void createsOneWaitingRoomWithTheHost() throws Exception {
        // 準備
        String credential = credential();
        UUID operation = UUID.randomUUID();

        // 執行
        var response = post(ROOMS, credential, Map.of("nickname", "小林", "operationId", operation));

        // 驗證
        assertThat(response.statusCode()).isEqualTo(201);
        assertThat(response.headers().firstValue("Cache-Control")).contains("no-store");
        var result = JSON.readTree(response.body());
        var room = result.required("room");
        assertThat(room.required("roomCode").asText()).isNotBlank();
        assertThat(room.required("status").asText()).isEqualTo("waiting");
        assertThat(room.required("game").isNull()).isTrue();
        assertThat(room.required("members").size()).isEqualTo(1);
        assertThat(room.at("/members/0/nickname").asText()).isEqualTo("小林");
        assertThat(room.at("/members/0/assignedSeat").asText()).isEqualTo("a");
        assertThat(room.at("/members/0/id")).isEqualTo(room.required("youMemberId"));
        assertThat(result.at("/receipt/operationId").asText()).isEqualTo(operation.toString());
        assertThat(result.at("/receipt/outcomeCode").asText()).isEqualTo("ROOM_CREATED");
    }

    @Test
    @DisplayName("BE-02 用房碼加入朋友的房間")
    void joinsExactlyTheInvitedRoom() throws Exception {
        // 準備
        JsonNode original = createRoom(credential(), "小林");
        String roomCode = original.required("roomCode").asText();

        // 執行
        var response = post(ROOMS + "/join", credential(),
                Map.of("roomCode", roomCode, "nickname", "小周", "operationId", UUID.randomUUID()));

        // 驗證
        assertThat(response.statusCode()).isEqualTo(200);
        var result = JSON.readTree(response.body());
        var room = result.required("room");
        assertThat(room.required("id")).isEqualTo(original.required("id"));
        assertThat(room.required("roomCode").asText()).isEqualTo(roomCode);
        assertThat(room.required("members").size()).isEqualTo(2);
        assertThat(room.at("/members/0")).isEqualTo(original.at("/members/0"));
        assertThat(room.at("/members/1/nickname").asText()).isEqualTo("小周");
        assertThat(room.at("/members/1/assignedSeat").asText()).isEqualTo("b");
        assertThat(room.at("/members/1/id")).isEqualTo(room.required("youMemberId"));
        assertThat(result.at("/receipt/outcomeCode").asText()).isEqualTo("ROOM_JOINED");
    }

    @Test
    @DisplayName("BE-02 重送加入回到原房及原座位")
    void replayingJoinReturnsTheOriginalSeatEvenWhenRoomIsFull() throws Exception {
        // 準備
        String host = credential();
        String guest = credential();
        var room = createRoom(host, "小林");
        var request = Map.<String, Object>of("roomCode", room.required("roomCode").asText(),
                "nickname", "小周", "operationId", UUID.randomUUID());
        var original = post(ROOMS + "/join", guest, request);
        assertThat(original.statusCode()).isEqualTo(200);

        // 執行
        var replayed = post(ROOMS + "/join", guest, request);

        // 驗證
        assertThat(replayed.statusCode()).isEqualTo(200);
        assertThat(JSON.readTree(replayed.body())).isEqualTo(JSON.readTree(original.body()));
        var snapshot = sync(new Pair(room, host, guest), host);
        assertThat(snapshot.required("members").size()).isEqualTo(2);
    }

    @Test
    @DisplayName("BE-03 查不到房碼時拒絕加入")
    void missingInvitationDoesNotCreateARoom() throws Exception {
        try (var isolated = new OnlineTestEnvironment();
                var server = isolated.startHttp();
                var connection = isolated.connect()) {
            var address = URI.create("http://127.0.0.1:" + server.getEnvironment().getProperty("local.server.port"));
            var request = Map.<String, Object>of("roomCode", "ZZ0000", "nickname", "小周",
                    "operationId", UUID.randomUUID());
            assertNoRoomsOrSeats(connection);

            var response = post(client, address.resolve(ROOMS + "/join"), credential(), request);

            assertThat(response.statusCode()).isEqualTo(404);
            var error = JSON.readTree(response.body());
            assertThat(error.required("code").asText()).isEqualTo("ROOM_NOT_FOUND");
            assertThat(error.required("message").asText()).isEqualTo("找不到房間或房碼已失效");
            assertNoRoomsOrSeats(connection);
        }
    }

    private static void assertNoRoomsOrSeats(java.sql.Connection connection) throws java.sql.SQLException {
        try (var statement = connection.createStatement();
                var row = statement.executeQuery("""
                        SELECT (SELECT COUNT(*) FROM online_rooms),
                               (SELECT COUNT(*) FROM online_room_members)
                        """)) {
            assertThat(row.next()).isTrue();
            assertThat(row.getInt(1)).isZero();
            assertThat(row.getInt(2)).isZero();
        }
    }

    @Test
    @DisplayName("BE-05 單方準備保持等待")
    void onlyOneReadySeatLeavesTheRoomWaiting() throws Exception {
        // 準備
        var pair = createPair();

        // 執行
        var response = post(pair.path() + "/ready", pair.host(),
                Map.of("operationId", UUID.randomUUID()));

        // 驗證
        assertThat(response.statusCode()).isEqualTo(200);
        var room = JSON.readTree(response.body()).required("room");
        assertThat(room.required("status").asText()).isEqualTo("waiting");
        assertThat(room.required("game").isNull()).isTrue();
        assertThat(room.at("/members/0/ready").asBoolean()).isTrue();
        assertThat(room.at("/members/1/ready").asBoolean()).isFalse();
        assertThat(room.at("/members/0/id")).isEqualTo(pair.room().at("/members/0/id"));
        assertThat(room.at("/members/1/id")).isEqualTo(pair.room().at("/members/1/id"));
    }

    @Test
    @DisplayName("BE-06 雙方準備後只開一局")
    void repeatedReadinessReturnsTheSameStartedGame() throws Exception {
        // 準備
        var pair = createPair();
        JsonNode hostReady = ready(pair, pair.host(), UUID.randomUUID());
        UUID guestOperation = UUID.randomUUID();

        // 執行
        JsonNode started = ready(pair, pair.guest(), guestOperation);
        JsonNode repeated = ready(pair, pair.guest(), guestOperation);

        // 驗證
        JsonNode room = started.required("room");
        assertThat(room.required("status").asText()).isEqualTo("playing");
        JsonNode game = room.required("game");
        assertThat(game.isObject()).isTrue();
        assertThat(game.required("board").size()).isEqualTo(6);
        for (JsonNode row : game.required("board")) {
            assertThat(row.size()).isEqualTo(7);
            for (JsonNode cell : row) {
                assertThat(cell.isNull()).isTrue();
            }
        }
        assertThat(game.required("turnNumber").asInt()).isEqualTo(1);
        assertThat(game.required("currentMemberId")).isEqualTo(pair.room().at("/members/0/id"));
        assertThat(repeated.required("receipt")).isEqualTo(started.required("receipt"));
        assertThat(repeated.at("/room/game")).isEqualTo(game);
        var hostReplay = ready(pair, pair.host(),
                UUID.fromString(hostReady.at("/receipt/operationId").asText()));
        assertThat(hostReplay.at("/room/game")).isEqualTo(game);
        assertThat(hostReplay.required("receipt")).isEqualTo(hostReady.required("receipt"));
        assertThat(room.at("/members/0/id")).isEqualTo(pair.room().at("/members/0/id"));
        assertThat(room.at("/members/1/id")).isEqualTo(pair.room().at("/members/1/id"));
    }

    @Test
    @DisplayName("BE-06 離房後重送準備只回傳原回執")
    void replayReadyAfterDeparture() throws Exception {
        var pair = createPair();
        var operation = UUID.randomUUID();
        var first = ready(pair, pair.guest(), operation);
        var left = post(pair.path() + "/leave", pair.guest(), Map.of("operationId", UUID.randomUUID()));
        assertThat(left.statusCode()).isEqualTo(200);
        var before = sync(pair, pair.host());

        var replay = ready(pair, pair.guest(), operation);
        assertThat(replay.required("room").isNull()).isTrue();
        assertThat(replay.required("receipt")).isEqualTo(first.required("receipt"));
        assertThat(post(pair.path() + "/ready", pair.guest(), Map.of("operationId", UUID.randomUUID()))
                .statusCode()).isEqualTo(404);
        assertThat(post(pair.path() + "/leave", pair.guest(), Map.of("operationId", operation))
                .statusCode()).isEqualTo(409);
        assertThat(sync(pair, pair.host())).isEqualTo(before);
    }

    @Test
    @DisplayName("BE-07 房外身分不能取得房間")
    void anotherRoomsMemberCannotReadThisRoom() throws Exception {
        // 準備
        var pair = createPair();
        String outsider = credential();
        createRoom(outsider, "小張");

        // 執行
        var response = post(pair.path() + "/sync", outsider, Map.of());

        // 驗證
        assertThat(response.statusCode()).isEqualTo(404);
        var rejected = JSON.readTree(response.body());
        assertThat(rejected.path("code").asText()).isEqualTo("ROOM_NOT_FOUND");
        assertThat(rejected.has("members")).isFalse();
        assertThat(response.body()).doesNotContain("小林", "小周");
        assertThat(sync(pair, pair.host()).required("members")).isEqualTo(pair.room().required("members"));
    }

    @Test
    @DisplayName("BE-08 首手落到第 4 欄最低格")
    void firstMoveFallsToTheBottomAndReachesBothPlayers() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();

        // 執行
        var response = move(started, pair.host(), 1, 4, UUID.randomUUID());

        // 驗證
        assertThat(response.statusCode()).isEqualTo(200);
        var reply = JSON.readTree(response.body());
        assertThat(reply.at("/receipt/move/rowNumber").asInt()).isEqualTo(6);
        assertThat(reply.at("/receipt/move/columnNumber").asInt()).isEqualTo(4);
        var game = reply.at("/room/game");
        assertThat(game.required("turnNumber").asInt()).isEqualTo(2);
        assertThat(game.required("currentMemberId")).isEqualTo(pair.room().at("/members/1/id"));
        for (int row = 0; row < 6; row++) {
            for (int column = 0; column < 7; column++) {
                JsonNode cell = game.required("board").required(row).required(column);
                if (row == 5 && column == 3) {
                    assertThat(cell.asText()).isEqualTo("a");
                } else {
                    assertThat(cell.isNull()).isTrue();
                }
            }
        }
        assertThat(sync(pair, pair.host()).required("game")).isEqualTo(game);
        assertThat(sync(pair, pair.guest()).required("game")).isEqualTo(game);
    }

    @Test
    @DisplayName("BE-09 非回合玩家被拒絕")
    void waitingPlayerCannotMoveOnTheHostsTurn() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        var before = sync(pair, pair.host()).required("game");

        // 執行
        var response = move(started, pair.guest(), 1, 4, UUID.randomUUID());

        // 驗證
        assertRejectedWithUnchangedGame(response, 409, "WRONG_TURN", pair, before);
    }

    @Test
    @DisplayName("BE-10 滿欄維持原回合")
    void fullColumnDoesNotConsumeTheTurn() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        for (int turn = 1; turn <= 6; turn++) {
            assertThat(move(started, turn % 2 == 1 ? pair.host() : pair.guest(), turn, 4,
                    UUID.randomUUID()).statusCode()).isEqualTo(200);
        }
        var before = sync(pair, pair.host()).required("game");

        // 執行
        var response = move(started, pair.host(), 7, 4, UUID.randomUUID());

        // 驗證
        assertRejectedWithUnchangedGame(response, 409, "COLUMN_FULL", pair, before);
    }

    @Test
    @DisplayName("BE-11 越界欄位遭拒")
    void outOfRangeColumnsAreRejectedBeforeAWrite() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        var before = sync(pair, pair.host()).required("game");

        // 執行
        var below = move(started, pair.host(), 1, 0, UUID.randomUUID());
        var above = move(started, pair.host(), 1, 8, UUID.randomUUID());
        var overflow = move(started, pair.host(), 1, 2_147_483_648L, UUID.randomUUID());

        // 驗證
        assertRejectedWithUnchangedGame(below, 400, "INVALID_COLUMN", pair, before);
        assertRejectedWithUnchangedGame(above, 400, "INVALID_COLUMN", pair, before);
        assertRejectedWithUnchangedGame(overflow, 400, "INVALID_COLUMN", pair, before);
    }

    private static void assertRejectedWithUnchangedGame(HttpResponse<String> response, int status, String code,
            Pair pair, JsonNode before) throws Exception {
        assertThat(response.statusCode()).isEqualTo(status);
        assertThat(JSON.readTree(response.body()).required("code").asText()).isEqualTo(code);
        assertThat(sync(pair, pair.host()).required("game")).isEqualTo(before);
    }

    @Test
    @DisplayName("BE-12 同手競爭只增加一顆")
    void concurrentCommandsForTurnOnePersistOnlyOneMove() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();

        // 執行
        var results = concurrent(
                http -> move(http, started, pair.host(), 1, 4, UUID.randomUUID()),
                http -> move(http, started, pair.host(), 1, 5, UUID.randomUUID()));

        // 驗證
        assertThat(results).extracting(HttpResponse::statusCode).containsExactlyInAnyOrder(200, 409);
        var accepted = results.stream().filter(response -> response.statusCode() == 200).findFirst().orElseThrow();
        var rejected = results.stream().filter(response -> response.statusCode() == 409).findFirst().orElseThrow();
        int column = JSON.readTree(accepted.body()).at("/receipt/move/columnNumber").asInt();
        assertThat(column).isIn(4, 5);
        assertThat(JSON.readTree(rejected.body()).required("code").asText()).isEqualTo("STALE_TURN");
        var game = sync(pair, pair.host()).required("game");
        assertThat(game.required("id").asText()).isEqualTo(started.gameId().toString());
        assertThat(game.required("moveCount").asInt()).isEqualTo(1);
        assertThat(game.at("/board/5/" + (column - 1)).asText()).isEqualTo("a");
        assertThat(game.at("/board/5/" + (column == 4 ? 4 : 3)).isNull()).isTrue();
        assertThat(game.required("turnNumber").asInt()).isEqualTo(2);
        assertThat(game.required("currentMemberId")).isEqualTo(pair.room().at("/members/1/id"));
        assertThat(sync(pair, pair.guest()).required("game")).isEqualTo(game);
    }

    @Test
    @DisplayName("BE-13 已拒絕的未來手數重送時維持拒絕")
    void staleMoveStaysRejected() throws Exception {
        var started = startPair();
        var pair = started.pair();
        UUID operation = UUID.randomUUID();
        var early = move(started, pair.guest(), 2, 3, operation);
        assertThat(early.statusCode()).isEqualTo(409);
        assertThat(JSON.readTree(early.body()).required("code").asText()).isEqualTo("STALE_TURN");
        assertThat(move(started, pair.host(), 1, 4, UUID.randomUUID()).statusCode()).isEqualTo(200);

        var before = sync(pair, pair.guest()).required("game");
        var retry = move(started, pair.guest(), 2, 3, operation);
        assertRejectedWithUnchangedGame(retry, 409, "STALE_TURN", pair, before);
        assertThat(move(started, pair.guest(), 2, 3, UUID.randomUUID()).statusCode()).isEqualTo(200);
    }

    @Test
    @DisplayName("BE-13 已提交落子可重送")
    void replayOfACommittedMoveReturnsTheOriginalReceipt() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        UUID operation = UUID.randomUUID();
        var first = move(started, pair.host(), 1, 4, operation);
        assertThat(first.statusCode()).isEqualTo(200);
        var accepted = JSON.readTree(first.body());

        // 執行
        var retry = move(started, pair.host(), 1, 4, operation);

        // 驗證
        assertThat(retry.statusCode()).isEqualTo(200);
        var replayed = JSON.readTree(retry.body());
        assertThat(replayed.required("receipt")).isEqualTo(accepted.required("receipt"));
        var game = sync(pair, pair.host()).required("game");
        assertThat(game.required("moveCount").asInt()).isEqualTo(1);
        assertThat(game.required("turnNumber").asInt()).isEqualTo(2);
        assertThat(game.at("/board/5/3").asText()).isEqualTo("a");
        assertThat(game).isEqualTo(replayed.at("/room/game"));
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "1,1,2,2,3,3,4",
            "1,2,1,2,1,2,1",
            "1,2,2,3,7,3,3,4,7,4,6,4,4",
            "7,6,6,5,1,5,5,4,1,4,2,4,4"
    })
    @DisplayName("BE-14 線上連四結算一致")
    void fourDirectionsReportTheSameWinnerToBothPlayers(String columns) throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        String[] moves = columns.split(",");
        playPrefix(started, moves);
        var before = sync(pair, pair.host()).at("/game/board");

        // 執行
        var response = move(started, pair.host(), moves.length, Integer.parseInt(moves[moves.length - 1]),
                UUID.randomUUID());

        // 驗證
        assertThat(response.statusCode()).isEqualTo(200);
        var room = JSON.readTree(response.body()).required("room");
        var game = room.required("game");
        assertThat(room.required("status").asText()).isEqualTo("finished");
        assertThat(game.required("result").asText()).isEqualTo("connect_four");
        assertThat(game.required("winnerMemberId")).isEqualTo(pair.room().at("/members/0/id"));
        assertThat(sync(pair, pair.host()).required("game")).isEqualTo(game);
        assertThat(sync(pair, pair.guest()).required("game")).isEqualTo(game);
        assertOnlyLastCellChanged(before, game);
    }

    @Test
    @DisplayName("BE-15 未連四的最後一格結束為和局")
    void fullBoardWithoutFourEndsInADraw() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        String[] moves = ("6,3,3,4,5,7,1,7,7,2,2,6,5,3,5,7,7,1,7,5,2,"
                + "1,5,3,6,5,1,3,2,1,1,4,6,6,6,4,3,2,4,2,4,4").split(",");
        playPrefix(started, moves);
        var before = sync(pair, pair.host()).at("/game/board");

        // 執行
        var response = move(started, pair.guest(), 42, 4, UUID.randomUUID());

        // 驗證
        assertThat(response.statusCode()).isEqualTo(200);
        var room = JSON.readTree(response.body()).required("room");
        var game = room.required("game");
        assertThat(room.required("status").asText()).isEqualTo("finished");
        assertThat(game.required("result").asText()).isEqualTo("draw");
        assertThat(game.required("winnerMemberId").isNull()).isTrue();
        assertThat(game.required("moveCount").asInt()).isEqualTo(42);
        assertThat(sync(pair, pair.host()).required("game")).isEqualTo(game);
        assertThat(sync(pair, pair.guest()).required("game")).isEqualTo(game);
        assertOnlyLastCellChanged(before, game);
    }

    @Test
    @DisplayName("BE-16 最後一手連四先判勝")
    void lastAvailableCellStillWinsWhenItConnectsFour() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        String[] moves = ("7,3,3,3,5,5,2,2,6,2,5,1,5,4,1,2,2,6,4,4,4,"
                + "7,7,6,1,4,2,4,3,3,3,5,1,5,7,1,1,6,7,7,6,6").split(",");
        playPrefix(started, moves);
        var before = sync(pair, pair.host()).at("/game/board");

        // 執行
        var response = move(started, pair.guest(), 42, 6, UUID.randomUUID());

        // 驗證
        assertThat(response.statusCode()).isEqualTo(200);
        var room = JSON.readTree(response.body()).required("room");
        var game = room.required("game");
        assertThat(room.required("status").asText()).isEqualTo("finished");
        assertThat(game.required("result").asText()).isEqualTo("connect_four");
        assertThat(game.required("winnerMemberId")).isEqualTo(pair.room().at("/members/1/id"));
        assertThat(game.required("moveCount").asInt()).isEqualTo(42);
        assertThat(sync(pair, pair.host()).required("game")).isEqualTo(game);
        assertThat(sync(pair, pair.guest()).required("game")).isEqualTo(game);
        assertOnlyLastCellChanged(before, game);
    }

    @Test
    @DisplayName("BE-17 終局後拒絕落子")
    void aFinishedGameRejectsAnAdditionalMove() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        playPrefix(started, "1,2,1,2,1,2,1".split(","));
        assertThat(move(started, pair.host(), 7, 1, UUID.randomUUID()).statusCode()).isEqualTo(200);
        var before = sync(pair, pair.host()).required("game");

        // 執行
        var response = move(started, pair.guest(), 8, 3, UUID.randomUUID());

        // 驗證
        assertThat(before.required("moveCount").asInt()).isEqualTo(7);
        assertThat(before.required("winnerMemberId")).isEqualTo(pair.room().at("/members/0/id"));
        assertRejectedWithUnchangedGame(response, 409, "GAME_UNAVAILABLE", pair, before);
    }

    @Test
    @DisplayName("BE-18 重送建房維持原房碼")
    void replayingCreateReturnsTheOriginalRoomAndSeat() throws Exception {
        // 準備
        String host = credential();
        var command = Map.<String, Object>of("operationId", UUID.randomUUID(), "nickname", "小林");
        var created = post(ROOMS, host, command);
        assertThat(created.statusCode()).isEqualTo(201);
        var original = JSON.readTree(created.body());

        // 執行
        var replayed = post(ROOMS, host, command);

        // 驗證
        assertThat(replayed.statusCode()).isEqualTo(201);
        var response = JSON.readTree(replayed.body());
        assertThat(response).isEqualTo(original);
        var snapshot = sync(new Pair(original.required("room"), host, ""), host);
        assertThat(snapshot).isEqualTo(original.required("room"));
        assertThat(snapshot.at("/members/0/nickname").asText()).isEqualTo("小林");
    }

    @Test
    @DisplayName("BE-19 相同操作識別值不得更改落子內容")
    void reusingAnOperationIdWithAnotherColumnIsRejected() throws Exception {
        // 準備
        var started = startPair();
        var pair = started.pair();
        UUID operation = UUID.randomUUID();
        assertThat(move(started, pair.host(), 1, 4, operation).statusCode()).isEqualTo(200);
        var before = sync(pair, pair.host()).required("game");

        // 執行
        var response = move(started, pair.host(), 1, 5, operation);

        // 驗證
        assertRejectedWithUnchangedGame(response, 409, "OPERATION_MISMATCH", pair, before);
    }

    private static void playPrefix(StartedPair started, String[] moves) throws Exception {
        for (int i = 0; i < moves.length - 1; i++) {
            String player = i % 2 == 0 ? started.pair().host() : started.pair().guest();
            assertThat(move(started, player, i + 1, Integer.parseInt(moves[i]), UUID.randomUUID()).statusCode())
                    .isEqualTo(200);
        }
    }

    private static void assertOnlyLastCellChanged(JsonNode before, JsonNode game) {
        var board = game.required("board");
        int lastRow = game.at("/lastMove/rowNumber").asInt() - 1;
        int lastColumn = game.at("/lastMove/columnNumber").asInt() - 1;
        assertThat(before.required(lastRow).required(lastColumn).isNull()).isTrue();
        assertThat(board.required(lastRow).required(lastColumn)).isEqualTo(game.at("/lastMove/assignedSeat"));
        for (int row = 0; row < 6; row++) {
            for (int column = 0; column < 7; column++) {
                if (row != lastRow || column != lastColumn) {
                    assertThat(board.required(row).required(column)).isEqualTo(before.required(row).required(column));
                }
            }
        }
    }

    @FunctionalInterface
    private interface HttpAction {
        HttpResponse<String> run(HttpClient client) throws Exception;
    }

    private static List<HttpResponse<String>> concurrent(HttpAction first, HttpAction second) throws Exception {
        var start = new CyclicBarrier(2);
        try (var workers = Executors.newFixedThreadPool(2);
                var firstClient = HttpClient.newHttpClient();
                var secondClient = HttpClient.newHttpClient()) {
            var firstResponse = workers.submit(() -> {
                start.await(5, TimeUnit.SECONDS);
                return first.run(firstClient);
            });
            var secondResponse = workers.submit(() -> {
                start.await(5, TimeUnit.SECONDS);
                return second.run(secondClient);
            });
            return List.of(firstResponse.get(15, TimeUnit.SECONDS), secondResponse.get(15, TimeUnit.SECONDS));
        }
    }

    private record StartedPair(Pair pair, UUID gameId) {}

    private static StartedPair startPair() throws Exception {
        var pair = createPair();
        ready(pair, pair.host(), UUID.randomUUID());
        var started = ready(pair, pair.guest(), UUID.randomUUID());
        return new StartedPair(pair, UUID.fromString(started.at("/room/game/id").asText()));
    }

    private static HttpResponse<String> move(StartedPair started, String credential, int turn, long column,
            UUID operation) throws Exception {
        return move(client, started, credential, turn, column, operation);
    }

    private static HttpResponse<String> move(HttpClient http, StartedPair started, String credential, int turn,
            long column, UUID operation) throws Exception {
        return post(http, started.pair().path() + "/moves", credential, Map.of("operationId", operation,
                "gameId", started.gameId(), "expectedTurnNumber", turn, "columnNumber", column));
    }

    private static JsonNode sync(Pair pair, String credential) throws Exception {
        var response = post(pair.path() + "/sync", credential, Map.of());
        assertThat(response.statusCode()).isEqualTo(200);
        return JSON.readTree(response.body());
    }

    private static JsonNode ready(Pair pair, String credential, UUID operation) throws Exception {
        var response = post(pair.path() + "/ready", credential, Map.of("operationId", operation));
        assertThat(response.statusCode()).isEqualTo(200);
        return JSON.readTree(response.body());
    }

    private record Pair(JsonNode room, String host, String guest) {
        String path() {
            return ROOMS + "/" + room.required("id").asText();
        }
    }

    private static Pair createPair() throws Exception {
        String host = credential();
        String guest = credential();
        var created = createRoom(host, "小林");
        var joined = post(ROOMS + "/join", guest, Map.of("operationId", UUID.randomUUID(),
                "roomCode", created.required("roomCode").asText(), "nickname", "小周"));
        assertThat(joined.statusCode()).isEqualTo(200);
        return new Pair(JSON.readTree(joined.body()).required("room"), host, guest);
    }

    private static JsonNode createRoom(String credential, String nickname) throws Exception {
        var response = post(ROOMS, credential, Map.of("nickname", nickname, "operationId", UUID.randomUUID()));
        assertThat(response.statusCode()).isEqualTo(201);
        return JSON.readTree(response.body()).required("room");
    }

    private static HttpResponse<String> post(String path, String credential, Map<String, Object> body) throws Exception {
        return post(client, path, credential, body);
    }

    private static HttpResponse<String> post(HttpClient http, String path, String credential,
            Map<String, Object> body) throws Exception {
        return post(http, origin.resolve(path), credential, body);
    }

    private static HttpResponse<String> post(HttpClient http, URI uri, String credential,
            Map<String, Object> body) throws Exception {
        var request = HttpRequest.newBuilder(uri)
                .timeout(Duration.ofSeconds(10))
                .header("Authorization", "Bearer " + credential)
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(JSON.writeValueAsString(body)))
                .build();
        return http.send(request, HttpResponse.BodyHandlers.ofString());
    }

    private static String credential() {
        byte[] token = new byte[32];
        RANDOM.nextBytes(token);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(token);
    }

    @Test
    @DisplayName("BE-20 開局前離開釋出座位")
    void leavingClearsReadiness() throws Exception {
        // Arrange 準備測試情境
        var pair = createPair();
        ready(pair, pair.host(), UUID.randomUUID());

        // Act 執行操作
        var response = post(pair.path() + "/leave", pair.guest(), Map.of("operationId", UUID.randomUUID()));

        // Assert 驗證結果
        assertThat(response.statusCode()).isEqualTo(200);
        var reply = JSON.readTree(response.body());
        assertThat(reply.at("/receipt/outcomeCode").asText()).isEqualTo("ROOM_LEFT");
        assertThat(reply.required("room").isNull()).isTrue();
        var remaining = sync(pair, pair.host());
        assertThat(remaining.required("status").asText()).isEqualTo("waiting");
        assertThat(remaining.required("members").size()).isEqualTo(1);
        assertThat(remaining.at("/members/0/id")).isEqualTo(pair.room().at("/members/0/id"));
        assertThat(remaining.at("/members/0/assignedSeat").asText()).isEqualTo("a");
        assertThat(remaining.at("/members/0/ready").booleanValue()).isFalse();
    }

    @ParameterizedTest
    @ValueSource(booleans = {false, true})
    @DisplayName("BE-21 對戰中離開判認輸")
    void resignationEndsGame(boolean hostResigns) throws Exception {
        // Arrange 準備測試情境
        var started = withFirstMove();
        var pair = started.pair();
        var resigning = hostResigns ? pair.host() : pair.guest();
        var winner = pair.room().at(hostResigns ? "/members/1/id" : "/members/0/id");
        var board = sync(pair, pair.host()).at("/game/board");

        // Act 執行操作
        var left = post(pair.path() + "/leave", resigning, Map.of("operationId", UUID.randomUUID()));
        var rejected = move(started, resigning, 2, 3, UUID.randomUUID());

        // Assert 驗證結果
        assertThat(left.statusCode()).isEqualTo(200);
        var reply = JSON.readTree(left.body());
        var game = reply.at("/room/game");
        assertThat(reply.at("/receipt/result").asText()).isEqualTo("resignation");
        assertThat(game.required("result").asText()).isEqualTo("resignation");
        assertThat(game.required("winnerMemberId")).isEqualTo(winner);
        assertThat(game.required("moveCount").asInt()).isEqualTo(1);
        assertThat(game.at("/board/5/3").asText()).isEqualTo("a");
        assertThat(game.required("board")).isEqualTo(board);
        assertRejectedWithUnchangedGame(rejected, 409, "GAME_UNAVAILABLE", pair, game);
    }

    @ParameterizedTest
    @ValueSource(strings = {"/ready", "/messages"})
    @DisplayName("BE-22 準備與聊天回應反映原期限的暫停及結算")
    void commandsAssessPresence(String path) throws Exception {
        var pair = withFirstMove().pair();
        environment.advance(Duration.ofSeconds(4));
        sync(pair, pair.guest());
        environment.advance(Duration.ofSeconds(1));
        var paused = roomAfterCommand(pair, path);
        assertThat(paused.required("status").asText()).isEqualTo("paused");
        assertThat(paused.at("/game/turnNumber").asInt()).isEqualTo(2);

        for (int i = 0; i < 6; i++) {
            environment.advance(Duration.ofSeconds(4));
            sync(pair, pair.guest());
        }
        environment.advance(Duration.ofSeconds(1));
        var finished = roomAfterCommand(pair, path);
        assertThat(finished.required("status").asText()).isEqualTo("finished");
        assertThat(finished.at("/game/result").asText()).isEqualTo("timeout");
        assertThat(finished.at("/game/winnerMemberId")).isEqualTo(pair.room().at("/members/1/id"));
        assertThat(finished.at("/game/board")).isEqualTo(paused.at("/game/board"));
    }

    private static JsonNode roomAfterCommand(Pair pair, String path) throws Exception {
        Map<String, Object> request = path.equals("/ready")
                ? Map.of("operationId", UUID.randomUUID())
                : Map.of("operationId", UUID.randomUUID(), "body", "還在嗎");
        var response = post(pair.path() + path, pair.guest(), request);
        assertThat(response.statusCode()).isEqualTo(200);
        return JSON.readTree(response.body()).required("room");
    }

    @Test
    @DisplayName("BE-22 暫離後禁止落子")
    void pausedRoomRejectsMoves() throws Exception {
        // Arrange 準備測試情境
        var started = withFirstMove();
        var pair = started.pair();
        environment.advance(Duration.ofSeconds(4));
        var before = sync(pair, pair.guest()).required("game");

        // Act 執行操作
        environment.advance(Duration.ofSeconds(1));
        var paused = sync(pair, pair.guest());
        var rejected = move(started, pair.guest(), 2, 3, UUID.randomUUID());

        // Assert 驗證結果
        assertThat(rejected.statusCode()).isEqualTo(409);
        assertThat(JSON.readTree(rejected.body()).required("code").asText()).isEqualTo("GAME_PAUSED");
        assertThat(paused.required("status").asText()).isEqualTo("paused");
        assertThat(paused.at("/members/0/presence").asText()).isEqualTo("temporarily_away");
        assertThat(paused.at("/game/turnNumber").asInt()).isEqualTo(2);
        assertThat(paused.at("/game/currentMemberId")).isEqualTo(pair.room().at("/members/1/id"));
        assertThat(sync(pair, pair.guest()).required("game")).isEqualTo(before);
    }

    private static StartedPair withFirstMove() throws Exception {
        var started = startPair();
        var pair = started.pair();
        assertThat(move(started, pair.host(), 1, 4, UUID.randomUUID()).statusCode()).isEqualTo(200);
        return started;
    }

    @Test
    @DisplayName("BE-23 到期前返回原席並可繼續")
    void returnBeforeDeadline() throws Exception {
        // Arrange 準備測試情境
        var pair = withFirstMove().pair();
        var original = sync(pair, pair.host());
        keepOnlineFor28Seconds(pair, pair.guest());
        assertThat(sync(pair, pair.guest()).required("status").asText()).isEqualTo("paused");

        // Act 執行操作
        environment.advance(Duration.ofMillis(1999));
        var returned = sync(pair, pair.host());
        var opponent = sync(pair, pair.guest());

        // Assert 驗證結果
        assertThat(returned.required("youMemberId")).isEqualTo(original.required("youMemberId"));
        for (var room : List.of(returned, opponent)) {
            assertThat(room.required("status").asText()).isEqualTo("playing");
            assertThat(room.required("id")).isEqualTo(original.required("id"));
            assertThat(room.required("members")).isEqualTo(original.required("members"));
            assertThat(room.required("game")).isEqualTo(original.required("game"));
            assertThat(room.at("/game/currentMemberId")).isEqualTo(pair.room().at("/members/1/id"));
        }
    }

    @ParameterizedTest
    @ValueSource(booleans = {true, false})
    @DisplayName("BE-24 恰好 30 秒返回已逾時")
    void deadlineCannotBeReset(boolean hostExpires) throws Exception {
        // Arrange 準備測試情境
        var pair = withFirstMove().pair();
        var survivor = hostExpires ? pair.guest() : pair.host();
        var winner = pair.room().at(hostExpires ? "/members/1/id" : "/members/0/id");
        var expired = hostExpires ? pair.host() : pair.guest();
        var board = sync(pair, expired).at("/game/board");
        keepOnlineFor28Seconds(pair, survivor);

        // Act 執行操作
        environment.advance(Duration.ofSeconds(2));
        var returned = sync(pair, expired);
        var opponent = sync(pair, survivor);

        // Assert 驗證結果
        for (var room : List.of(returned, opponent)) {
            assertThat(room.at("/game/result").asText()).isEqualTo("timeout");
            assertThat(room.at("/game/winnerMemberId")).isEqualTo(winner);
            assertThat(room.at("/game/board")).isEqualTo(board);
            assertThat(room.at(hostExpires ? "/members/0/presence" : "/members/1/presence").asText()).isEqualTo("timed_out");
        }
    }

    private static void keepOnlineFor28Seconds(Pair pair, String credential) throws Exception {
        for (int i = 0; i < 7; i++) {
            environment.advance(Duration.ofSeconds(4));
            sync(pair, credential);
        }
    }

    @DisplayName("BE-26 逾時者離房仍等另一席返回或到期")
    @ParameterizedTest
    @ValueSource(booleans = {true, false})
    void lateLeaveWaitsForOtherSeat(boolean returns) throws Exception {
        var pair = withFirstMove().pair();
        environment.advance(Duration.ofSeconds(10));
        sync(pair, pair.guest());
        environment.advance(Duration.ofSeconds(20));
        var operation = Map.<String, Object>of("operationId", UUID.randomUUID());
        try (var executor = Executors.newSingleThreadExecutor()) {
            var leaving = executor.submit(() -> post(pair.path() + "/leave", pair.host(), operation));
            try {
                assertThatThrownBy(() -> leaving.get(500, TimeUnit.MILLISECONDS))
                        .isInstanceOf(java.util.concurrent.TimeoutException.class);
            } finally {
                environment.advance(Duration.ofSeconds(returns ? 5 : 10));
                sync(pair, pair.guest());
            }
            var response = leaving.get(5, TimeUnit.SECONDS);
            assertThat(response.statusCode()).isEqualTo(200);
            var receipt = JSON.readTree(response.body()).required("receipt");
            assertThat(receipt.required("result").asText()).isEqualTo(returns ? "timeout" : "voided");
            var replay = post(pair.path() + "/leave", pair.host(), operation);
            assertThat(JSON.readTree(replay.body()).required("receipt")).isEqualTo(receipt);
        }
    }

    @Test
    @DisplayName("BE-25 兩個期限都滿時作廢")
    void bothDeadlinesVoidGame() throws Exception {
        // Arrange 準備測試情境
        var pair = withFirstMove().pair();
        var board = sync(pair, pair.guest()).at("/game/board");

        // Act 執行操作
        environment.advance(Duration.ofSeconds(30));
        var returned = sync(pair, pair.host());
        var opponent = sync(pair, pair.guest());

        // Assert 驗證結果
        for (var room : List.of(returned, opponent)) {
            assertThat(room.at("/game/result").asText()).isEqualTo("voided");
            assertThat(room.required("status").asText()).isEqualTo("finished");
            assertThat(room.at("/game/winnerMemberId").isNull()).isTrue();
            assertThat(room.at("/game/board")).isEqualTo(board);
        }
    }

    @ParameterizedTest
    @ValueSource(booleans = {true, false})
    @DisplayName("BE-26 先到期而對手短暫離線時等待")
    void waitForSecondDeadline(boolean hostExpires) throws Exception {
        // Arrange 準備測試情境
        var pair = withFirstMove().pair();
        var survivor = hostExpires ? pair.guest() : pair.host();
        var winner = pair.room().at(hostExpires ? "/members/1/id" : "/members/0/id");
        var store = new OnlineRoomStore(environment::connect);
        var clock = application.getBean(Clock.class);
        environment.advance(Duration.ofSeconds(10));
        var board = sync(pair, survivor).at("/game/board");

        // Act 執行操作
        environment.advance(Duration.ofSeconds(20));
        store.assessRooms(clock);
        var waiting = store.savedGame(UUID.fromString(pair.room().required("id").asText())).orElseThrow();
        environment.advance(Duration.ofSeconds(5));
        var returned = sync(pair, survivor);

        // Assert 驗證結果
        assertThat(waiting.result()).isNull();
        assertThat(waiting.winner()).isNull();
        assertThat(returned.at("/game/result").asText()).isEqualTo("timeout");
        assertThat(returned.at("/game/winnerMemberId")).isEqualTo(winner);
        assertThat(returned.at("/game/board")).isEqualTo(board);
    }

    @Test
    @DisplayName("BE-27 終局與認輸競爭只確定一次")
    void oneResultForWinAndResignation() throws Exception {
        for (String order : List.of("move", "leave", "concurrent")) {
            // Arrange 準備測試情境
            var started = oneMoveFromVerticalWin();
            var pair = started.pair();
            var before = sync(pair, pair.host()).at("/game/board");
            HttpAction win = http -> move(http, started, pair.host(), 7, 1, UUID.randomUUID());
            HttpAction leave = http -> post(http, pair.path() + "/leave", pair.guest(),
                    Map.of("operationId", UUID.randomUUID()));

            // Act 執行操作
            var replies = switch (order) {
                case "move" -> List.of(win.run(client), leave.run(client));
                case "leave" -> {
                    var left = leave.run(client);
                    yield List.of(win.run(client), left);
                }
                default -> concurrent(win, leave);
            };

            // Assert 驗證結果
            assertThat(replies.get(1).statusCode()).isEqualTo(200);
            boolean won = replies.get(0).statusCode() == 200;
            if (!order.equals("concurrent")) {
                assertThat(won).isEqualTo(order.equals("move"));
            }
            var game = sync(pair, pair.host()).required("game");
            assertThat(game.required("result").asText()).isEqualTo(won ? "connect_four" : "resignation");
            assertThat(game.required("winnerMemberId")).isEqualTo(pair.room().at("/members/0/id"));
            assertThat(game.required("moveCount").asInt()).isEqualTo(won ? 7 : 6);
            assertThat(JSON.readTree(replies.get(1).body()).at("/room/game")).isEqualTo(game);
            assertThat(JSON.readTree(replies.get(1).body()).at("/receipt/result")).isEqualTo(game.required("result"));
            if (won) {
                assertOnlyLastCellChanged(before, game);
                assertThat(JSON.readTree(replies.get(0).body()).at("/room/game")).isEqualTo(game);
            } else {
                assertThat(game.required("board")).isEqualTo(before);
                assertRejectedWithUnchangedGame(replies.get(0), 409, "GAME_UNAVAILABLE", pair, game);
            }
        }
    }

    @Test
    @DisplayName("BE-28 最後一手撞上逾時仍只有單一結局")
    void winningMoveAndTimeoutKeepFirstResult() throws Exception {
        for (String order : List.of("move", "timeout", "deadline")) {
            // Arrange 準備測試情境
            var started = oneMoveFromVerticalWin();
            var pair = started.pair();
            var before = sync(pair, pair.host()).at("/game/board");
            boolean moveFirst = order.equals("move");

            // Act 執行操作
            HttpResponse<String> response = null;
            if (moveFirst) {
                response = move(started, pair.host(), 7, 1, UUID.randomUUID());
            }
            for (int i = 0; i < 7; i++) {
                environment.advance(Duration.ofSeconds(4));
                sync(pair, pair.host());
            }
            environment.advance(Duration.ofSeconds(2));
            var firstResult = order.equals("timeout") ? sync(pair, pair.host()).required("game") : null;
            if (!moveFirst) {
                response = move(started, pair.host(), 7, 1, UUID.randomUUID());
            }
            var stored = new OnlineRoomStore(environment::connect)
                    .savedGame(UUID.fromString(pair.room().required("id").asText())).orElseThrow();
            var game = sync(pair, pair.host()).required("game");

            // Assert 驗證結果
            assertThat(stored.result()).isEqualTo(moveFirst ? "connect_four" : "timeout");
            assertThat(game.required("result").asText()).isEqualTo(stored.result());
            assertThat(game.required("winnerMemberId")).isEqualTo(pair.room().at("/members/0/id"));
            assertThat(game.required("moveCount").asInt()).isEqualTo(moveFirst ? 7 : 6);
            assertThat(sync(pair, pair.guest()).required("game")).isEqualTo(game);
            if (moveFirst) {
                assertThat(response.statusCode()).isEqualTo(200);
                assertThat(JSON.readTree(response.body()).at("/room/game")).isEqualTo(game);
                assertOnlyLastCellChanged(before, game);
            } else {
                if (firstResult != null) {
                    assertThat(firstResult).isEqualTo(game);
                }
                assertThat(game.required("board")).isEqualTo(before);
                assertRejectedWithUnchangedGame(response, 409, "GAME_UNAVAILABLE", pair, game);
            }
        }
    }

    private static StartedPair oneMoveFromVerticalWin() throws Exception {
        var started = startPair();
        playPrefix(started, "1,2,1,2,1,2,1".split(","));
        return started;
    }

    @Test
    @DisplayName("BE-29 最後一人離房使房碼失效")
    void lastDepartureClosesRoom() throws Exception {
        // Arrange 準備測試情境
        var host = credential();
        var room = createRoom(host, "小林");

        // Act 執行操作
        var left = post(ROOMS + "/" + room.required("id").asText() + "/leave", host,
                Map.of("operationId", UUID.randomUUID()));
        var joined = post(ROOMS + "/join", credential(), Map.of("nickname", "小周",
                "roomCode", room.required("roomCode").asText(), "operationId", UUID.randomUUID()));

        // Assert 驗證結果
        assertThat(left.statusCode()).isEqualTo(200);
        assertThat(JSON.readTree(left.body()).required("room").isNull()).isTrue();
        assertThat(joined.statusCode()).isEqualTo(404);
        assertThat(JSON.readTree(joined.body()).required("code").asText()).isEqualTo("ROOM_NOT_FOUND");
    }

    @Test
    @DisplayName("BE-30 離房後重送聊天只回傳原訊息編號")
    void replayChatAfterDeparture() throws Exception {
        var pair = createPair();
        var operation = UUID.randomUUID();
        String path = pair.path() + "/messages";
        var request = Map.<String, Object>of("operationId", operation, "body", "你好");
        var first = post(path, pair.guest(), request);
        assertThat(first.statusCode()).isEqualTo(200);
        var receipt = JSON.readTree(first.body()).required("receipt");
        assertThat(receipt.required("messageNumber").asLong()).isEqualTo(1);
        assertThat(post(pair.path() + "/leave", pair.guest(), Map.of("operationId", UUID.randomUUID()))
                .statusCode()).isEqualTo(200);

        var replay = post(path, pair.guest(), request);
        assertThat(replay.statusCode()).isEqualTo(200);
        var result = JSON.readTree(replay.body());
        assertThat(result.required("receipt")).isEqualTo(receipt);
        assertThat(result.required("room").isNull()).isTrue();
        assertThat(replay.body()).doesNotContain("你好");
        assertThat(post(path, pair.guest(), Map.of("operationId", operation, "body", "修改"))
                .statusCode()).isEqualTo(409);
        assertThat(post(path, pair.guest(), Map.of("operationId", UUID.randomUUID(), "body", "你好"))
                .statusCode()).isEqualTo(404);
        assertThat(sync(pair, pair.host()).required("messages")).hasSize(1);
    }

    @Test
    @DisplayName("BE-30 第三人無法讀寫房內訊息")
    void outsiderCannotAccessRoomMessages() throws Exception {
        // Arrange 準備已有訊息的雙席房
        var pair = createPair();
        var outsider = credential();
        var roomId = UUID.fromString(pair.room().required("id").asText());
        var hostToken = MessageDigest.getInstance("SHA-256").digest(Base64.getUrlDecoder().decode(pair.host()));
        var store = new OnlineRoomStore(environment::connect);
        store.sendMessage(roomId, hostToken, UUID.randomUUID(), hostToken, "你好", application.getBean(Clock.class).instant()).orElseThrow();

        // Act 房外訪客嘗試同步與送出
        var read = post(pair.path() + "/sync", outsider, Map.of());
        var sent = post(pair.path() + "/messages", outsider,
                Map.of("operationId", UUID.randomUUID(), "body", "我在外面"));
        var memberView = sync(pair, pair.host());

        // Assert 兩次拒絕均無房間資料，房內原訊息仍是唯一一則
        for (var response : List.of(read, sent)) {
            assertThat(response.statusCode()).isEqualTo(404);
            var error = JSON.readTree(response.body());
            assertThat(error.required("code").asText()).isEqualTo("ROOM_NOT_FOUND");
            assertThat(error.size()).isEqualTo(2);
            assertThat(error.required("message").asText()).doesNotContain("你好");
        }
        assertThat(memberView.required("messages")).singleElement()
                .satisfies(message -> assertThat(message.required("body").asText()).isEqualTo("你好"));
    }

    @Test
    @DisplayName("BE-31 失席後的非法輸入仍受房間權限限制")
    void invalidMessageAfterLeaving() throws Exception {
        var pair = createPair();
        String path = pair.path() + "/messages";
        var invalid = Map.<String, Object>of("operationId", UUID.randomUUID(), "body", "   ");
        assertThat(post(path, pair.guest(), invalid).statusCode()).isEqualTo(400);
        assertThat(post(pair.path() + "/leave", pair.guest(), Map.of("operationId", UUID.randomUUID()))
                .statusCode()).isEqualTo(200);
        assertThat(post(path, pair.guest(), invalid).statusCode()).isEqualTo(404);
        assertThat(sync(pair, pair.host()).required("messages")).isEmpty();
    }

    @Test
    @DisplayName("BE-31 空白與超長訊息遭拒")
    void rejectsBlankAndOverlongRoomMessages() throws Exception {
        // Arrange 準備沒有訊息的雙席房
        var pair = createPair();

        // Act 依序送出空白與超過上限的訊息，兩席同步
        var blank = post(pair.path() + "/messages", pair.host(),
                Map.of("operationId", UUID.randomUUID(), "body", "   "));
        var overlong = post(pair.path() + "/messages", pair.host(),
                Map.of("operationId", UUID.randomUUID(), "body", "甲".repeat(101)));
        var hostMessages = sync(pair, pair.host()).required("messages");
        var guestMessages = sync(pair, pair.guest()).required("messages");

        // Assert 各次送出皆遭拒，兩席的聊天紀錄維持空白
        for (var response : List.of(blank, overlong)) {
            assertThat(response.statusCode()).isEqualTo(400);
            var error = JSON.readTree(response.body());
            assertThat(error.required("code").asText()).isEqualTo("INVALID_MESSAGE");
            assertThat(error.required("message").asText()).isEqualTo("請輸入 1 至 100 字的訊息");
        }
        assertThat(hostMessages).isEmpty();
        assertThat(guestMessages).isEmpty();
    }
}
