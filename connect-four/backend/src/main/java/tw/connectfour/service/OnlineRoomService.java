package tw.connectfour.service;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.sql.SQLException;
import java.time.Clock;
import java.util.Base64;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.function.IntSupplier;
import java.util.regex.Pattern;

import org.springframework.beans.factory.ObjectProvider;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.datasource.DriverManagerDataSource;
import org.springframework.stereotype.Service;

import tw.connectfour.domain.Game;
import tw.connectfour.domain.OnlineRoom;
import tw.connectfour.domain.OnlineRoom.GameSnapshot;
import tw.connectfour.persistence.OnlineRoomStore;
import tw.connectfour.persistence.OnlineRoomStore.Admission;
import tw.connectfour.persistence.OnlineRoomStore.Room;
import tw.connectfour.persistence.OnlineRoomStore.OperationMismatch;
import tw.connectfour.persistence.OnlineRoomStore.RoomCodeTaken;
import tw.connectfour.persistence.OnlineRoomStore.SeatUnavailable;

@Profile("online")
@Service
public class OnlineRoomService {
    public record CommandResponse(Receipt receipt, RoomSnapshot room) {}
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public record Receipt(UUID operationId, String operationKind, UUID roomId, String outcomeCode, UUID memberId,
            UUID gameId, OnlineRoom.Move move, String result, UUID winnerMemberId, Long messageNumber) {
        Receipt(UUID operationId, String operationKind, UUID roomId, String outcomeCode, UUID memberId,
                UUID gameId, OnlineRoom.Move move, String result, UUID winnerMemberId) {
            this(operationId, operationKind, roomId, outcomeCode, memberId, gameId, move, result, winnerMemberId, null);
        }

        Receipt(UUID operationId, String operationKind, UUID roomId, String outcomeCode, UUID memberId) {
            this(operationId, operationKind, roomId, outcomeCode, memberId, null, null, null, null);
        }
    }
    public record RoomSnapshot(UUID id, String roomCode, long revision, String status, UUID youMemberId,
            List<RoomMember> members, GameSnapshot game, List<OnlineRoomStore.Message> messages) {}
    public record RoomMember(UUID id, String nickname, String assignedSeat, boolean ready, String presence) {}

    public static final class Rejected extends RuntimeException {
        private final int status;
        private final String code;

        Rejected(int status, String code, String message) {
            super(message);
            this.status = status;
            this.code = code;
        }

        public int status() { return status; }
        public String code() { return code; }
    }

    private static final String ROOM_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    private static final Pattern MESSAGE_TEXT = Pattern.compile("\\S", Pattern.UNICODE_CHARACTER_CLASS);
    private final SecureRandom random = new SecureRandom();
    private final Clock clock;
    private final OnlineRoomStore store;
    private final IntSupplier firstSeat;

    public OnlineRoomService(@Value("${spring.datasource.url}") String url,
            @Value("${spring.datasource.username}") String username,
            @Value("${spring.datasource.password}") String password,
            ObjectProvider<Clock> clock, ObjectProvider<IntSupplier> firstSeat) {
        var dataSource = new DriverManagerDataSource(url, username, password);
        store = new OnlineRoomStore(dataSource::getConnection);
        this.clock = clock.getIfAvailable(Clock::systemUTC);
        this.firstSeat = firstSeat.getIfAvailable(() -> () -> random.nextInt(2));
    }

    public CommandResponse create(String authorization, UUID operationId, String nickname) {
        byte[] tokenHash = identify(authorization);
        if (operationId == null || !validNickname(nickname)) {
            throw new Rejected(400, "INVALID_REQUEST", "請輸入 1 至 255 字的暱稱。");
        }
        byte[] requestHash = hash(("create_room:" + nickname).getBytes(StandardCharsets.UTF_8));
        for (int attempt = 0; attempt < 8; attempt++) {
            UUID roomId = UUID.randomUUID();
            UUID memberId = UUID.randomUUID();
            String roomCode = newRoomCode();
            try {
                var created = store.registerRoom(roomId, roomCode, memberId, nickname, tokenHash,
                        operationId, requestHash, clock.instant());
                return admissionResponse(operationId, "create_room", "ROOM_CREATED", created);
            } catch (RoomCodeTaken ignored) {
                // 房碼已被其他房間使用，重新產生。
            } catch (OperationMismatch error) {
                throw operationMismatch();
            } catch (SQLException error) {
                if (error instanceof OnlineRoomStore.SeatAlreadyBound) {
                    throw new Rejected(409, "SEAT_ALREADY_BOUND", "這個訪客憑證已入座。");
                }
                throw new IllegalStateException("無法建立線上房間", error);
            }
        }
        throw new IllegalStateException("無法分配線上房碼");
    }

    public CommandResponse join(String authorization, UUID operationId, String roomCode, String nickname) {
        byte[] tokenHash = identify(authorization);
        if (operationId == null || roomCode == null || roomCode.isBlank() || roomCode.length() > 16
                || !validNickname(nickname)) {
            throw new Rejected(400, "INVALID_REQUEST", "請檢查房碼及暱稱。");
        }
        UUID memberId = UUID.randomUUID();
        byte[] requestHash = hash(("join_room:" + roomCode.length() + ":" + roomCode + nickname)
                .getBytes(StandardCharsets.UTF_8));
        try {
            var joined = store.joinRoom(roomCode, memberId, nickname, tokenHash, operationId, requestHash, clock.instant())
                    .orElseThrow(this::roomNotFound);
            return admissionResponse(operationId, "join_room", "ROOM_JOINED", joined);
        } catch (SeatUnavailable error) {
            throw new Rejected(409, "ROOM_FULL", "房間已滿");
        } catch (OperationMismatch error) {
            throw operationMismatch();
        } catch (SQLException error) {
            if (error instanceof OnlineRoomStore.SeatAlreadyBound) {
                throw new Rejected(409, "SEAT_ALREADY_BOUND", "這個訪客憑證已入座。");
            }
            throw new IllegalStateException("無法加入線上房間", error);
        }
    }

    public CommandResponse ready(String authorization, UUID roomId, UUID operationId) {
        byte[] tokenHash = identify(authorization);
        if (operationId == null) {
            throw new Rejected(400, "INVALID_REQUEST", "請檢查操作識別值。");
        }
        try {
            byte[] requestHash = hash(("ready:" + roomId).getBytes(StandardCharsets.UTF_8));
            var membership = store.ready(roomId, tokenHash, operationId, requestHash, clock, firstSeat)
                    .orElseThrow(this::roomNotFound);
            var receipt = membership.receipt();
            return new CommandResponse(new Receipt(operationId, "ready", roomId, receipt.outcomeCode(), null,
                    receipt.gameId(), null, null, null), snapshot(membership));
        } catch (OperationMismatch error) {
            throw operationMismatch();
        } catch (SQLException error) {
            throw new IllegalStateException("無法記錄準備狀態", error);
        }
    }

    public CommandResponse play(String authorization, UUID roomId, UUID operationId, UUID gameId,
            Integer turn, Integer column) {
        byte[] tokenHash = identify(authorization);
        if (operationId == null || gameId == null || turn == null || column == null) {
            throw new Rejected(400, "INVALID_REQUEST", "請檢查落子資料。");
        }
        try {
            byte[] requestHash = hash(("play_move:" + roomId + ":" + gameId + ":" + turn + ":" + column)
                    .getBytes(StandardCharsets.UTF_8));
            var played = store.play(roomId, tokenHash, operationId, requestHash, gameId, turn, column, clock)
                    .orElseThrow(this::roomNotFound);
            // 儲存層提交原操作結果後，再轉譯成 HTTP 錯誤。
            var receipt = played.receipt();
            switch (receipt.outcomeCode()) {
                case "STALE_TURN" -> throw new Rejected(409, "STALE_TURN", "棋盤已更新，請再選欄");
                case "WRONG_TURN" -> throw new OnlineRoom.WrongTurn();
                case "COLUMN_FULL" -> throw new Game.ColumnFullException();
                case "GAME_PAUSED" -> throw new OnlineRoomStore.GamePaused();
                case "GAME_UNAVAILABLE" -> throw new OnlineRoom.GameUnavailable();
                case "MOVE_ACCEPTED" -> { }
                default -> throw new IllegalStateException("無法辨識落子回執");
            }
            return new CommandResponse(new Receipt(operationId, "play_move", roomId, receipt.outcomeCode(),
                    null, gameId, receipt.move(), receipt.result(), receipt.winnerMemberId()),
                    snapshot(played.room(), played.memberId(), played.game()));
        } catch (OperationMismatch error) {
            throw operationMismatch();
        } catch (SQLException error) {
            throw new IllegalStateException("無法儲存線上落子", error);
        }
    }

    public CommandResponse leave(String authorization, UUID roomId, UUID operationId) {
        byte[] tokenHash = identify(authorization);
        if (operationId == null) {
            throw new Rejected(400, "INVALID_REQUEST", "請檢查操作識別值。");
        }
        try {
            byte[] requestHash = hash(("leave_room:" + roomId).getBytes(StandardCharsets.UTF_8));
            var left = leaveAfterDeadlineCheck(roomId, tokenHash, operationId, requestHash);
            var receipt = left.receipt();
            return new CommandResponse(new Receipt(operationId, "leave_room", roomId, receipt.outcomeCode(),
                    null, receipt.gameId(), null, receipt.result(), receipt.winnerMemberId()),
                    left.room() == null ? null : snapshot(left));
        } catch (OperationMismatch error) {
            throw operationMismatch();
        } catch (SQLException error) {
            throw new IllegalStateException("無法離開房間", error);
        }
    }

    private OnlineRoomStore.Membership leaveAfterDeadlineCheck(UUID roomId, byte[] tokenHash,
            UUID operationId, byte[] requestHash) throws SQLException {
        // 逾時者不能搶先認輸。每次等待前已釋放資料庫連線及房間鎖。
        long start = System.nanoTime();
        while (true) {
            var attempt = store.leave(roomId, tokenHash, operationId, requestHash, clock)
                    .orElseThrow(this::roomNotFound);
            if (attempt.receipt() != null) return attempt;
            if (System.nanoTime() - start > java.time.Duration.ofSeconds(30).toNanos()) {
                throw new IllegalStateException("等待重連結果逾時");
            }
            try {
                Thread.sleep(250);
            } catch (InterruptedException interrupted) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("等待重連結果時中斷", interrupted);
            }
        }
    }

    public CommandResponse sendMessage(String authorization, UUID roomId, UUID operationId, String body) {
        byte[] tokenHash = identify(authorization);
        if (operationId == null) {
            throw new Rejected(400, "INVALID_REQUEST", "請檢查操作識別值。");
        }
        try {
            byte[] requestHash = hash(("send_message:" + roomId + ":" + body).getBytes(StandardCharsets.UTF_8));
            var sent = store.sendMessageSnapshot(roomId, tokenHash, operationId, requestHash,
                    validMessage(body) ? body : null, clock)
                    .orElseThrow(this::roomNotFound);
            var receipt = new Receipt(operationId, "send_message", roomId, sent.receipt().outcomeCode(),
                    null, null, null, null, null, sent.receipt().messageNumber());
            return new CommandResponse(receipt, snapshot(sent));
        } catch (OperationMismatch error) {
            throw operationMismatch();
        } catch (SQLException error) {
            throw new IllegalStateException("無法儲存房內訊息", error);
        }
    }

    private boolean validMessage(String body) {
        return body != null && body.codePointCount(0, body.length()) <= 100 && MESSAGE_TEXT.matcher(body).find();
    }

    public RoomSnapshot sync(String authorization, UUID roomId) {
        byte[] tokenHash = identify(authorization);
        try {
            return snapshot(store.sync(roomId, tokenHash, clock).orElseThrow(this::roomNotFound));
        } catch (SQLException error) {
            throw new IllegalStateException("無法同步線上房間", error);
        }
    }

    private RoomSnapshot snapshot(OnlineRoomStore.Membership membership) {
        if (membership.room() == null) return null;
        var start = membership.game();
        var game = start == null ? null : start.restore(membership.room().members()).snapshot();
        return snapshot(membership.room(), membership.memberId(), game);
    }

    private CommandResponse admissionResponse(UUID operationId, String kind, String outcome, Admission admission) {
        var room = admission.membership() == null ? null : snapshot(admission.membership());
        return new CommandResponse(new Receipt(operationId, kind, admission.roomId(), outcome, admission.memberId()), room);
    }

    private RoomSnapshot snapshot(Room room, UUID memberId, GameSnapshot game) {
        var now = clock.instant();
        var members = room.members().stream()
                .map(member -> new RoomMember(member.id(), member.nickname(),
                        member.seat().name().toLowerCase(Locale.ROOT), member.ready(),
                        OnlineRoom.expired(member.lastSeenAt(), now) ? "timed_out" :
                        OnlineRoom.away(member.lastSeenAt(), now) ? "temporarily_away" : "online"))
                .toList();
        return new RoomSnapshot(room.id(), room.code(), room.revision(), room.status(), memberId, members, game, room.messages());
    }

    private boolean validNickname(String nickname) {
        return nickname != null && !nickname.isBlank() && nickname.codePointCount(0, nickname.length()) <= 255;
    }

    private Rejected operationMismatch() {
        return new Rejected(409, "OPERATION_MISMATCH", "操作識別值已用於不同輸入。");
    }

    private Rejected roomNotFound() {
        return new Rejected(404, "ROOM_NOT_FOUND", "找不到房間或房碼已失效");
    }

    private String newRoomCode() {
        StringBuilder code = new StringBuilder(6);
        for (int position = 0; position < 6; position++) {
            code.append(ROOM_CODE_ALPHABET.charAt(random.nextInt(ROOM_CODE_ALPHABET.length())));
        }
        return code.toString();
    }

    private byte[] identify(String authorization) {
        if (authorization == null || !authorization.startsWith("Bearer ") || authorization.length() != 50) {
            throw missingCredential();
        }
        byte[] decoded;
        try {
            decoded = Base64.getUrlDecoder().decode(authorization.substring(7));
        } catch (IllegalArgumentException error) {
            throw missingCredential();
        }
        if (decoded.length != 32) {
            throw missingCredential();
        }
        return hash(decoded);
    }

    private byte[] hash(byte[] bytes) {
        try {
            return MessageDigest.getInstance("SHA-256").digest(bytes);
        } catch (NoSuchAlgorithmException error) {
            throw new IllegalStateException(error);
        }
    }

    private Rejected missingCredential() {
        return new Rejected(401, "MISSING_CREDENTIAL", "訪客憑證無效，請重新進入。");
    }

    void assessRooms() throws SQLException {
        store.assessRooms(clock);
    }
}
