package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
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
import tw.connectfour.persistence.OnlineRoomStore.Move;
import tw.connectfour.persistence.OnlineRoomStore.Seat;
import tw.connectfour.service.OnlineRoomService;

class OnlineRoomStoreIT {
    private static final Instant NOW = Instant.parse("2026-12-13T00:00:00Z");

    private static OnlineTestEnvironment environment;
    private static ConfigurableApplicationContext application;

    @BeforeAll
    static void startDatabase() {
        environment = new OnlineTestEnvironment();
        application = environment.startHttp();
    }

    @AfterAll
    static void stopDatabase() {
        try {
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
    @DisplayName("DB-01 房間座位容量由資料庫保護")
    void onlyOnePlayerCanOccupyTheSecondSeat() throws Exception {
        // 準備
        var store = new OnlineRoomStore(environment::connect);
        UUID room = UUID.randomUUID();
        UUID host = UUID.randomUUID();
        byte[] hostToken = tokenHash("小林");
        byte[] firstToken = tokenHash("小周");
        byte[] secondToken = tokenHash("小張");
        store.createRoom(room, "ABCD12", host, "小林", hostToken, NOW);
        var start = new CyclicBarrier(2);

        // 執行
        boolean first;
        boolean second;
        try (var workers = Executors.newFixedThreadPool(2)) {
            var firstAttempt = workers.submit(() -> {
                start.await(5, TimeUnit.SECONDS);
                return store.addMember(room, UUID.randomUUID(), "小周", Seat.B, firstToken, NOW);
            });
            var secondAttempt = workers.submit(() -> {
                start.await(5, TimeUnit.SECONDS);
                return store.addMember(room, UUID.randomUUID(), "小張", Seat.B, secondToken, NOW);
            });
            first = firstAttempt.get(10, TimeUnit.SECONDS);
            second = secondAttempt.get(10, TimeUnit.SECONDS);
        }

        // 驗證
        assertThat(List.of(first, second)).containsExactlyInAnyOrder(true, false);
        assertThat(store.members(room)).satisfiesExactly(
                member -> {
                    assertThat(member.id()).isEqualTo(host);
                    assertThat(member.nickname()).isEqualTo("小林");
                    assertThat(member.seat()).isEqualTo(Seat.A);
                },
                member -> {
                    assertThat(member.nickname()).isEqualTo(first ? "小周" : "小張");
                    assertThat(member.seat()).isEqualTo(Seat.B);
                });
    }

    @Test
    @DisplayName("DB-02 同局手數具有唯一性")
    void onlyOneMoveCanOccupyTheFirstTurn() throws Exception {
        // 準備
        var store = new OnlineRoomStore(environment::connect);
        UUID room = UUID.randomUUID();
        UUID game = UUID.randomUUID();
        UUID host = UUID.randomUUID();
        store.createRoom(room, "ABCD34", host, "小林", tokenHash("DB-02 小林"), NOW);
        store.addMember(room, UUID.randomUUID(), "小周", Seat.B, tokenHash("DB-02 小周"), NOW);
        store.createGame(room, game, host, NOW);
        var start = new CyclicBarrier(2);

        // 執行
        boolean fourthColumn;
        boolean fifthColumn;
        try (var workers = Executors.newFixedThreadPool(2)) {
            var first = workers.submit(() -> {
                start.await(5, TimeUnit.SECONDS);
                return store.addMove(game, 1, 4);
            });
            var second = workers.submit(() -> {
                start.await(5, TimeUnit.SECONDS);
                return store.addMove(game, 1, 5);
            });
            fourthColumn = first.get(10, TimeUnit.SECONDS);
            fifthColumn = second.get(10, TimeUnit.SECONDS);
        }

        // 驗證
        assertThat(List.of(fourthColumn, fifthColumn)).containsExactlyInAnyOrder(true, false);
        assertThat(store.moves(game)).containsExactly(new Move(game, 1, fourthColumn ? 4 : 5));
    }

    private static byte[] tokenHash(String text) throws Exception {
        return MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8));
    }

    @Test
    @DisplayName("DB-03 重啟後保留已提交的落子")
    void restartRetainsCommittedMove() throws Exception {
        // Arrange 準備測試情境
        var service = application.getBean(OnlineRoomService.class);
        String host = "Bearer " + "A".repeat(43);
        String guest = "Bearer " + "B".repeat(43);
        var room = service.create(host, UUID.randomUUID(), "小林").room();
        var joined = service.join(guest, UUID.randomUUID(), room.roomCode(), "小周").room();
        service.ready(host, room.id(), UUID.randomUUID());
        var game = service.ready(guest, room.id(), UUID.randomUUID()).room().game();
        service.play(host, room.id(), UUID.randomUUID(), game.id(), 1, 4);

        // Act 執行操作
        application.close();
        environment.advance(Duration.ofSeconds(2));
        application = environment.startHttp();
        var store = new OnlineRoomStore(environment::connect);
        var seats = store.members(room.id());
        var restarted = application.getBean(OnlineRoomService.class);
        var first = restarted.sync(host, room.id());
        var second = restarted.sync(guest, room.id());

        // Assert 驗證結果
        assertThat(store.moves(game.id())).containsExactly(new Move(game.id(), 1, 4));
        assertThat(first.youMemberId()).isEqualTo(room.youMemberId());
        assertThat(second.youMemberId()).isEqualTo(joined.youMemberId());
        var board = new String[6][7];
        board[5][3] = "a";
        for (var restored : List.of(first, second)) {
            assertThat(restored.id()).isEqualTo(room.id());
            assertThat(restored.roomCode()).isEqualTo(room.roomCode());
            assertThat(restored.members()).extracting(OnlineRoomService.RoomMember::id)
                    .containsExactly(room.youMemberId(), joined.youMemberId());
            assertThat(restored.game().id()).isEqualTo(game.id());
            assertThat(restored.game().board()).isDeepEqualTo(board);
            assertThat(restored.game().turnNumber()).isEqualTo(2);
            assertThat(restored.game().currentMemberId()).isEqualTo(joined.youMemberId());
        }
        assertThat(seats).extracting(OnlineRoomStore.Member::lastSeenAt).containsExactly(NOW, NOW);
    }

    @ParameterizedTest
    @ValueSource(booleans = {false, true})
    @DisplayName("DB-04 訊息同操作重送只寫一次")
    void replayKeepsOneMessage(boolean hasEarlierMessage) throws Exception {
        // Arrange 準備房間與發送操作
        var store = new OnlineRoomStore(environment::connect);
        UUID room = UUID.randomUUID();
        UUID host = UUID.randomUUID();
        UUID guest = UUID.randomUUID();
        UUID operation = UUID.randomUUID();
        String code = hasEarlierMessage ? "ABCD78" : "ABCD56";
        byte[] hostToken = tokenHash(hasEarlierMessage ? "DB-04 房主" : "DB-04 小林");
        byte[] guestToken = tokenHash(hasEarlierMessage ? "DB-04 來賓" : "DB-04 小周");
        byte[] request = tokenHash("你好");
        store.createRoom(room, code, host, "小林", hostToken, NOW);
        store.addMember(room, guest, "小周", Seat.B, guestToken, NOW);

        if (hasEarlierMessage) {
            store.sendMessage(room, hostToken, UUID.randomUUID(), tokenHash("早安"), "早安", NOW).orElseThrow();
        }
        var before = store.messages(room);
        assertThat(before).hasSize(hasEarlierMessage ? 1 : 0);

        // Act 重送相同操作
        var first = store.sendMessage(room, guestToken, operation, request, "你好", NOW).orElseThrow();
        var replay = store.sendMessage(room, guestToken, operation, request, "你好", NOW).orElseThrow();

        // Assert 舊訊息不變，同一操作只新增一則
        var messages = store.messages(room);
        assertThat(messages).hasSize(before.size() + 1);
        assertThat(messages.subList(0, before.size())).isEqualTo(before);
        assertThat(messages.subList(before.size(), messages.size())).singleElement().satisfies(message -> {
            assertThat(message.messageNumber()).isEqualTo(before.size() + 1L);
            assertThat(message.body()).isEqualTo("你好");
            assertThat(message).isEqualTo(first).isEqualTo(replay);
        });
        assertThat(store.members(room)).extracting(OnlineRoomStore.Member::id).containsExactly(host, guest);
    }
}
