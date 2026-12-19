package tw.connectfour.online;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Instant;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;

public abstract class ScenarioContract {
    private static final Instant T0 = Instant.parse("2026-12-13T00:00:00Z");
    private static final Instant REFRESH_AT = T0.plusSeconds(29);
    private static final Instant EXPIRES_AT = T0.plusSeconds(30);

    @Test
    public final void be26() throws Exception {
        try (Environment env = openIsolatedEnvironment(T0)) {
            Fixture fixture = createOneMoveGame(env);
            SavedRoom before = refreshAt29Seconds(env, fixture, fixture.hua());

            env.setTime(EXPIRES_AT);
            Reply rejected = env.playMove(
                    fixture.roomId(), fixture.hua().credential(),
                    operation(109), fixture.gameId(), 2, 5);
            SavedRoom firstRead = env.readCommittedRoom(fixture.roomId(), fixture.gameId());

            assertExplicitRejection(rejected);
            assertTimeoutAndUnchangedBoard(fixture, before, firstRead, fixture.hua().id());
            assertEquals(T0, lastSeenAt(firstRead, fixture.ming()), "小明的最後在線時間");
        }
    }

    @Test
    public final void be47() throws Exception {
        try (Environment env = openIsolatedEnvironment(T0)) {
            Fixture fixture = createOneMoveGame(env);
            List<Message> messagesBefore = seedOneMessage(env, fixture);
            SavedRoom before = refreshAt29Seconds(env, fixture, fixture.ming());

            env.setTime(EXPIRES_AT);
            Reply rejected = env.sendMessage(
                    fixture.roomId(), fixture.hua().credential(), operation(110), "加油");
            SavedRoom firstRead = env.readCommittedRoom(fixture.roomId(), fixture.gameId());
            List<Message> messagesAfter = readMessagesAsMing(env, fixture);

            assertExpiredRequest(fixture, before, rejected, firstRead);
            assertEquals(messagesBefore, messagesAfter, "拒絕發訊後的聊天清單");
        }
    }

    @Test
    public final void be48() throws Exception {
        try (Environment env = openIsolatedEnvironment(T0)) {
            Fixture fixture = createOneMoveGame(env);
            List<Message> messagesBefore = seedOneMessage(env, fixture);
            SavedRoom before = refreshAt29Seconds(env, fixture, fixture.ming());

            env.setTime(EXPIRES_AT);
            Reply rejected = env.markReady(
                    fixture.roomId(), fixture.hua().credential(), operation(110));
            SavedRoom firstRead = env.readCommittedRoom(fixture.roomId(), fixture.gameId());
            List<Message> messagesAfter = readMessagesAsMing(env, fixture);

            assertExpiredRequest(fixture, before, rejected, firstRead);
            assertEquals(messagesBefore, messagesAfter, "拒絕再次準備後的聊天清單");
        }
    }

    private static Fixture createOneMoveGame(Environment env) throws Exception {
        Admission created = env.createRoom(operation(101), "小明");
        assertEquals(201, created.status(), "建房");
        assertNotNull(created.roomId());
        assertTrue(hasText(created.roomCode()), "應取得生成的房碼");
        assertSeatCredential(created.seat());

        Admission joined = env.joinRoom(operation(102), created.roomCode(), "小華");
        assertEquals(201, joined.status(), "加入");
        assertEquals(created.roomId(), joined.roomId());
        assertSeatCredential(joined.seat());
        assertNotEquals(created.seat().id(), joined.seat().id());

        UUID roomId = created.roomId();
        Seat ming = created.seat();
        Seat hua = joined.seat();
        Reply mingReady = env.markReady(roomId, ming.credential(), operation(104));
        assertSuccess(mingReady.status(), "小明準備");
        Reply huaReady = env.markReady(roomId, hua.credential(), operation(105));
        assertSuccess(huaReady.status(), "小華準備");

        GameView opening = huaReady.game();
        assertNotNull(opening);
        assertNotNull(opening.id());
        assertEquals(0, opening.moveCount());
        assertEquals(ming.id(), opening.currentPlayerId(), "固定小明先手");

        Reply firstMove = env.playMove(roomId, ming.credential(), operation(107), opening.id(), 1, 4);
        assertEquals(200, firstMove.status(), "確認第 1 手");
        GameView confirmed = firstMove.game();
        assertNotNull(confirmed);
        assertEquals(opening.id(), confirmed.id());
        assertEquals(1, confirmed.moveCount());
        assertEquals(hua.id(), confirmed.currentPlayerId(), "第 2 手輪到小華");
        return new Fixture(roomId, confirmed.id(), ming, hua);
    }

    private static List<Message> seedOneMessage(Environment env, Fixture fixture)
            throws Exception {
        Reply sent = env.sendMessage(
                fixture.roomId(), fixture.ming().credential(), operation(109), "你好");
        assertEquals(200, sent.status(), "保存小明的第一則訊息");
        List<Message> messages = readMessagesAsMing(env, fixture);
        assertEquals(List.of(new Message(1, fixture.ming().id(), "小明", "你好")), messages);
        return messages;
    }

    private static List<Message> readMessagesAsMing(Environment env, Fixture fixture)
            throws Exception {
        MessageList response = env.listMessages(fixture.roomId(), fixture.ming().credential());
        assertSuccess(response.status(), "小明讀取聊天");
        return response.messages();
    }

    private static SavedRoom refreshAt29Seconds(Environment env, Fixture fixture, Seat online)
            throws Exception {
        SavedRoom atT0 = env.readCommittedRoom(fixture.roomId(), fixture.gameId());
        assertEquals(T0, lastSeenAt(atT0, fixture.ming()));
        assertEquals(T0, lastSeenAt(atT0, fixture.hua()));

        env.setTime(REFRESH_AT);
        Reply synced = env.syncRoom(fixture.roomId(), online.credential());
        assertEquals(200, synced.status(), "續期者以原憑證同步一次");
        SavedRoom before = env.readCommittedRoom(fixture.roomId(), fixture.gameId());

        assertEquals(online.id().equals(fixture.ming().id()) ? REFRESH_AT : T0,
                lastSeenAt(before, fixture.ming()));
        assertEquals(online.id().equals(fixture.hua().id()) ? REFRESH_AT : T0,
                lastSeenAt(before, fixture.hua()));
        assertNotNull(before.game());
        assertEquals(fixture.gameId(), before.game().id());
        assertEquals(fixture.ming().id(), before.game().firstPlayerId());
        assertEquals("in_progress", before.game().result(), "目標請求前尚未裁定");
        assertNull(before.game().winnerId());
        assertEquals(List.of(new Move(1, 4)), before.moves());
        assertEquals(List.of("...R...", ".......", ".......", ".......", ".......", "......."),
                rebuildBoard(before));
        return before;
    }

    private static void assertExpiredRequest(
            Fixture fixture, SavedRoom before, Reply reply, SavedRoom firstRead) {
        assertEquals(403, reply.status());
        assertEquals("RECONNECT_EXPIRED", reply.errorCode());
        assertTimeoutAndUnchangedBoard(fixture, before, firstRead, fixture.ming().id());
        assertEquals(lastSeenAt(before, fixture.ming()), lastSeenAt(firstRead, fixture.ming()),
                "小明的最後在線時間");
        assertEquals(lastSeenAt(before, fixture.hua()), lastSeenAt(firstRead, fixture.hua()),
                "到期的小華不得續期");
    }

    private static void assertTimeoutAndUnchangedBoard(
            Fixture fixture, SavedRoom before, SavedRoom firstRead, UUID winnerId) {
        SavedGame game = firstRead.game();
        assertNotNull(game, "另一連線首讀應取得已保存棋局");
        assertEquals(fixture.gameId(), game.id(), "棋局 ID");
        assertEquals("timeout", game.result(), "拒絕回應後的唯讀首讀應已有逾時裁定");
        assertEquals(winnerId, game.winnerId(), "勝方應是原會員 ID");
        assertEquals(before.game().firstPlayerId(), game.firstPlayerId(), "先手");
        assertEquals(1, firstRead.moves().size(), "已確認手數");
        assertEquals(before.moves(), firstRead.moves(), "已確認棋步及順序");
        assertEquals(rebuildBoard(before), rebuildBoard(firstRead), "重建盤面");
    }

    private static List<String> rebuildBoard(SavedRoom room) {
        // 盤面以底列為第 0 列，依先手與手數決定棋色。
        char[][] board = new char[6][7];
        for (char[] row : board) {
            Arrays.fill(row, '.');
        }
        int[] columnHeights = new int[7];
        for (Move move : room.moves()) {
            int column = move.columnNumber() - 1;
            int row = columnHeights[column]++;
            board[row][column] = move.turnNumber() % 2 == 1 ? 'R' : 'Y';
        }
        return Arrays.stream(board).map(String::new).toList();
    }

    private static Instant lastSeenAt(SavedRoom room, Seat seat) {
        List<Member> matches = room.members().stream()
                .filter(member -> seat.id().equals(member.id()))
                .toList();
        assertEquals(1, matches.size(), "應讀到唯一一筆原會員資料");
        return matches.getFirst().lastSeenAt();
    }

    private static void assertExplicitRejection(Reply reply) {
        assertTrue(reply.status() >= 400 && reply.status() < 500,
                () -> "預期明確拒絕落子，HTTP " + reply.status());
        assertTrue(hasText(reply.errorCode()) || hasText(reply.errorMessage()), "缺少拒絕原因");
    }

    private static void assertSuccess(int status, String operationName) {
        assertTrue(status >= 200 && status < 300, () -> operationName + " HTTP " + status);
    }

    private static void assertSeatCredential(Seat seat) {
        assertNotNull(seat);
        assertNotNull(seat.id());
        assertTrue(hasText(seat.credential()), "應取得原席位憑證");
    }

    private static boolean hasText(String text) {
        return text != null && !text.isBlank();
    }

    private static UUID operation(int suffix) {
        return UUID.fromString("00000000-0000-4000-8000-%012d"
                .formatted(suffix));
    }

    /**
     * 每次啟動獨立的正式 HTTP 路由與空的 MySQL 8.4 connect_four_test，
     * 套用正式遷移，注入初始業務時鐘並設定首席先手。
     * 啟動時停用會寫入資料的背景排程，直到環境關閉。
     * 每次 HTTP 呼叫只送一次，等完整回應後才返回。環境不啟動輪詢或其他寫入者。
     */
    protected abstract Environment openIsolatedEnvironment(Instant initialTime) throws Exception;

    protected interface Environment extends AutoCloseable {
        /** 將業務時鐘固定在指定時間。 */
        void setTime(Instant now) throws Exception;

        /** POST /api/online/rooms */
        Admission createRoom(UUID operationId, String nickname) throws Exception;

        /** POST /api/online/rooms/join */
        Admission joinRoom(UUID operationId, String code, String nickname) throws Exception;

        /** POST /api/online/rooms/{roomId}/ready */
        Reply markReady(UUID roomId, String credential, UUID operationId) throws Exception;

        /** POST /api/online/rooms/{roomId}/moves */
        Reply playMove(UUID roomId, String credential, UUID operationId,
                       UUID gameId, int turnNumber, int columnNumber) throws Exception;

        /** POST /api/online/rooms/{roomId}/sync */
        Reply syncRoom(UUID roomId, String credential) throws Exception;

        /** POST /api/online/rooms/{roomId}/messages */
        Reply sendMessage(UUID roomId, String credential, UUID operationId, String messageText)
                throws Exception;

        /** GET /api/online/rooms/{roomId}/messages，按回應順序回傳。 */
        MessageList listMessages(UUID roomId, String credential) throws Exception;

        /**
         * 用獨立於 HTTP 請求、每次新開的連線唯讀取得
         * savedGame(roomId)、moves(gameId) 與 members(roomId) 的已提交值。
         * 保留棋譜順序，直接回傳第一次讀到的資料，禁止觸發評估、同步或重試。
         */
        SavedRoom readCommittedRoom(UUID roomId, UUID gameId) throws Exception;

        @Override
        void close() throws Exception;
    }

    protected record Admission(int status, UUID roomId, String roomCode, Seat seat) {}

    protected record Seat(UUID id, String credential) {
        @Override
        public String toString() {
            return "Seat[id=" + id + "]";
        }
    }

    protected record Reply(int status, String errorCode, String errorMessage, GameView game) {}

    protected record GameView(UUID id, int moveCount, UUID currentPlayerId) {}

    protected record SavedGame(UUID id, UUID firstPlayerId, String result, UUID winnerId) {}

    protected record Move(int turnNumber, int columnNumber) {}

    protected record Member(UUID id, Instant lastSeenAt) {}

    protected record SavedRoom(SavedGame game, List<Move> moves, List<Member> members) {
        protected SavedRoom {
            moves = List.copyOf(moves);
            members = List.copyOf(members);
        }
    }

    protected record Message(long sequence, UUID senderMemberId, String senderNickname, String text) {}

    protected record MessageList(int status, List<Message> messages) {
        protected MessageList {
            messages = List.copyOf(messages);
        }
    }

    private record Fixture(UUID roomId, UUID gameId, Seat ming, Seat hua) {}
}