package tw.connectfour.persistence;

import java.sql.Connection;
import java.sql.SQLException;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.UUID;
import java.util.function.IntSupplier;
import tw.connectfour.domain.Game;
import tw.connectfour.domain.OnlineRoom;

public final class OnlineRoomStore {
    @FunctionalInterface
    public interface Connections {
        Connection open() throws SQLException;
    }

    @FunctionalInterface
    private interface Write<T> {
        T apply(Connection connection) throws SQLException;
    }

    private static final int DUPLICATE_KEY = 1062;

    public enum Seat {
        A, B
    }

    public record Member(UUID id, String nickname, Seat seat, boolean ready, Instant lastSeenAt) {}

    public record Room(UUID id, String code, long revision, String status, List<Member> members, List<Message> messages) {}
    public record SavedGame(UUID id, UUID firstMemberId, List<Move> moves, String result, UUID winner) {
        SavedGame(UUID id, UUID firstMemberId) {
            this(id, firstMemberId, List.of(), null, null);
        }

        public OnlineRoom restore(List<Member> members) {
            var first = members.stream().filter(member -> member.id().equals(firstMemberId)).findFirst().orElseThrow();
            var second = members.stream().filter(member -> !member.id().equals(firstMemberId)).findFirst().orElseThrow();
            var game = new OnlineRoom(id, side(first), side(second), moves.stream().map(Move::column).toList());
            if (result != null) {
                game.finish(result, winner);
            }
            return game;
        }

        private static OnlineRoom.Side side(Member member) {
            return new OnlineRoom.Side(member.id(), member.seat().name().toLowerCase(Locale.ROOT));
        }
    }
    public record ReceiptData(String outcomeCode, UUID gameId, OnlineRoom.Move move, String result, UUID winnerMemberId,
            UUID roomId, UUID memberId, Long messageNumber) {
        ReceiptData(String outcomeCode, UUID gameId, OnlineRoom.Move move, String result, UUID winnerMemberId,
                UUID roomId, UUID memberId) {
            this(outcomeCode, gameId, move, result, winnerMemberId, roomId, memberId, null);
        }

        ReceiptData(String outcomeCode, UUID gameId) {
            this(outcomeCode, gameId, null, null, null, null, null);
        }

        ReceiptData(String outcomeCode, UUID gameId, OnlineRoom.Move move, String result, UUID winnerMemberId) {
            this(outcomeCode, gameId, move, result, winnerMemberId, null, null);
        }
    }
    public record Membership(Room room, UUID memberId, SavedGame game, ReceiptData receipt) {
        // 離房後只可讀取同一操作的回執。
        static Membership receiptOnly(ReceiptData receipt) {
            return new Membership(null, null, null, receipt);
        }
    }
    public record Played(Room room, UUID memberId, OnlineRoom.GameSnapshot game, ReceiptData receipt) {
        static Played rejection(ReceiptData receipt) {
            return new Played(null, null, null, receipt);
        }
    }
    public record Admission(UUID roomId, UUID memberId, Membership membership) {}

    private record LockedRoom(String code, long revision, String status) {}

    public record Message(long messageNumber, UUID senderMemberId, String nickname, String body, Instant sentAt) {}

    public Optional<Message> sendMessage(UUID roomId, byte[] tokenHash, UUID operationId, byte[] requestHash,
            String body, Instant now) throws SQLException {
        return sendMessageSnapshot(roomId, tokenHash, operationId, requestHash, body, Clock.fixed(now, ZoneOffset.UTC))
                .filter(sent -> sent.room() != null)
                .map(sent -> sent.room().messages().stream()
                        .filter(message -> message.messageNumber() == sent.receipt().messageNumber())
                        .findFirst().orElseThrow());
    }

    public Optional<Membership> sendMessageSnapshot(UUID roomId, byte[] tokenHash, UUID operationId,
            byte[] requestHash, String body, Clock clock) throws SQLException {
        if (body == null) {
            return write(connection -> {
                if (lockedRoom(connection, roomId).isEmpty()
                        || activeMemberId(connection, roomId, tokenHash).isEmpty()) {
                    return Optional.empty();
                }
                throw new InvalidMessage();
            });
        }
        var key = new CommandKey(tokenHash, operationId, requestHash, "send_message");
        return writeCommand(key, clock.instant(), connection -> {
            var locked = lockedRoom(connection, roomId);
            if (locked.isEmpty()) {
                return Optional.empty();
            }
            var member = activeMemberId(connection, roomId, tokenHash);
            var prior = readReceipt(connection, tokenHash, operationId, requestHash);
            if (member.isEmpty()) {
                return prior.map(Membership::receiptOnly);
            }
            var now = clock.instant();
            var row = assess(connection, roomId, locked.get(), now, member.get());
            ReceiptData receipt;
            long revision = row.revision();
            if (prior.isPresent()) {
                receipt = prior.get();
            } else {
                if (hasLostPlayingRights(connection, roomId, row, member.get(), now)) {
                    return Optional.empty();
                }
                long number = appendMessage(connection, roomId, member.get(), body, now);
                receipt = new ReceiptData("MESSAGE_SENT", null, null, null, null, roomId, null, number);
                saveReceipt(connection, tokenHash, operationId, requestHash, roomId, "send_message", receipt, now);
                incrementRevision(connection, roomId);
                revision++;
            }
            var room = roomSnapshot(connection, roomId, row.code(), revision, row.status(),
                    members(connection, roomId));
            return Optional.of(new Membership(room, member.get(), savedGame(connection, roomId).orElse(null), receipt));
        });
    }

    private long appendMessage(Connection connection, UUID roomId, UUID memberId, String body, Instant now)
            throws SQLException {
        long number;
        try (var query = connection.prepareStatement(
                "SELECT COALESCE(MAX(message_number), 0) + 1 FROM online_messages WHERE room_id = ?")) {
            query.setString(1, roomId.toString());
            try (var row = query.executeQuery()) {
                row.next();
                number = row.getLong(1);
            }
        }
        try (var insert = connection.prepareStatement("""
                INSERT INTO online_messages (room_id, message_number, sender_member_id, body, sent_at)
                VALUES (?, ?, ?, ?, ?)
                """)) {
            insert.setString(1, roomId.toString());
            insert.setLong(2, number);
            insert.setString(3, memberId.toString());
            insert.setString(4, body);
            insert.setObject(5, LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            insert.executeUpdate();
        }
        return number;
    }

    public List<Message> messages(UUID roomId) throws SQLException {
        try (var connection = connections.open()) {
            return readMessages(connection, roomId);
        }
    }

    private List<Message> readMessages(Connection connection, UUID roomId) throws SQLException {
        try (var query = connection.prepareStatement("""
                SELECT message_number, sender_member_id, nickname, body, sent_at
                FROM online_messages
                JOIN online_room_members ON online_room_members.id = sender_member_id
                WHERE online_messages.room_id = ?
                ORDER BY message_number
                FOR SHARE
                """)) {
            query.setString(1, roomId.toString());
            try (var rows = query.executeQuery()) {
                List<Message> messages = new ArrayList<>();
                while (rows.next()) {
                    messages.add(new Message(rows.getLong("message_number"), UUID.fromString(rows.getString("sender_member_id")),
                            rows.getString("nickname"), rows.getString("body"),
                            rows.getObject("sent_at", LocalDateTime.class).toInstant(ZoneOffset.UTC)));
                }
                return List.copyOf(messages);
            }
        }
    }

    public record Move(UUID gameId, int turn, int column) {}

    public static final class RoomCodeTaken extends SQLException {
        RoomCodeTaken(SQLException cause) {
            super(cause);
        }
    }

    public static final class SeatUnavailable extends SQLException {}
    public static final class SeatAlreadyBound extends SQLException {}
    private static final class RoomNotFound extends SQLException {}
    public static final class OperationMismatch extends SQLException {}
    public static final class InvalidMessage extends IllegalArgumentException {}

    private final Connections connections;

    public OnlineRoomStore(Connections connections) {
        this.connections = connections;
    }

    private boolean isDuplicate(SQLException error) {
        return error.getErrorCode() == DUPLICATE_KEY;
    }

    public void createRoom(UUID roomId, String roomCode, UUID hostId, String nickname,
            byte[] tokenHash, Instant now) throws SQLException {
        write(connection -> {
            insertRoom(connection, roomId, roomCode, hostId, nickname, tokenHash, now);
            return null;
        });
    }

    private void insertRoom(Connection connection, UUID roomId, String roomCode, UUID hostId, String nickname,
            byte[] tokenHash, Instant now) throws SQLException {
        try (var insert = connection.prepareStatement(
                "INSERT INTO online_rooms (id, room_code, created_at) VALUES (?, ?, ?)")) {
            insert.setString(1, roomId.toString());
            insert.setString(2, roomCode);
            insert.setObject(3, LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            try {
                insert.executeUpdate();
            } catch (SQLException error) {
                if (isDuplicate(error)) {
                    throw new RoomCodeTaken(error);
                }
                throw error;
            }
        }
        insertMember(connection, roomId, hostId, nickname, Seat.A, tokenHash, now);
    }

    public Admission registerRoom(UUID roomId, String roomCode, UUID hostId, String nickname, byte[] tokenHash,
            UUID operationId, byte[] requestHash, Instant now) throws SQLException {
        var key = new CommandKey(tokenHash, operationId, requestHash, "create_room");
        return writeCommand(key, now, connection -> {
            var previous = readReceipt(connection, tokenHash, operationId, requestHash);
            if (previous.isPresent()) {
                return Optional.of(admission(connection, tokenHash, previous.orElseThrow()));
            }
            insertRoom(connection, roomId, roomCode, hostId, nickname, tokenHash, now);
            var receipt = new ReceiptData("ROOM_CREATED", null, null, null, null, roomId, hostId);
            saveReceipt(connection, tokenHash, operationId, requestHash, roomId, "create_room", receipt, now);
            return Optional.of(admission(connection, tokenHash, receipt));
        }).orElseThrow(SeatAlreadyBound::new);
    }

    private record CommandKey(byte[] actor, UUID id, byte[] hash, String kind) {}

    private <T> Optional<T> writeCommand(CommandKey key, Instant now, Write<Optional<T>> action) throws SQLException {
        try {
            return executeCommand(key, now, action);
        } catch (RoomNotFound missing) {
            return Optional.empty();
        }
    }

    private <T> Optional<T> executeCommand(CommandKey key, Instant now, Write<Optional<T>> action) throws SQLException {
        try {
            return write(connection -> {
                var result = action.apply(connection);
                if (result.isEmpty()) {
                    saveReceipt(connection, key.actor(), key.id(), key.hash(), null, key.kind(),
                            new ReceiptData("ROOM_NOT_FOUND", null), now);
                }
                return result;
            });
        } catch (SQLException conflict) {
            if (!isDuplicate(conflict)) throw conflict;
            // 原交易已回滾。若競爭者先提交回執，必須以新交易比對原輸入。
            if (key.kind().equals("create_room") || key.kind().equals("join_room")) {
                recordSeatConflict(key, now, conflict);
            }
            return write(connection -> {
                if (readReceipt(connection, key.actor(), key.id(), key.hash()).isEmpty()) throw conflict;
                return action.apply(connection);
            });
        }
    }

    private void recordSeatConflict(CommandKey key, Instant now, SQLException conflict) throws SQLException {
        try {
            write(connection -> {
                if (readReceipt(connection, key.actor(), key.id(), key.hash()).isEmpty()) {
                    if (!hasSeatRecord(connection, key.actor())) throw conflict;
                    saveReceipt(connection, key.actor(), key.id(), key.hash(), null, key.kind(),
                            new ReceiptData("SEAT_ALREADY_BOUND", null), now);
                }
                return null;
            });
        } catch (SQLException error) {
            // 同鍵競爭時，下一筆交易會取回勝出的回執或拒絕異內容。
            if (error == conflict || !isDuplicate(error)) throw error;
        }
    }

    private boolean hasSeatRecord(Connection connection, byte[] actor) throws SQLException {
        try (var query = connection.prepareStatement("SELECT 1 FROM online_room_members WHERE token_hash = ?")) {
            query.setBytes(1, actor);
            try (var row = query.executeQuery()) {
                return row.next();
            }
        }
    }

    private Admission admission(Connection connection, byte[] tokenHash, ReceiptData receipt) throws SQLException {
        UUID roomId = receipt.roomId();
        UUID member = receipt.memberId();
        var locked = lockedRoom(connection, roomId);
        var active = activeMemberId(connection, roomId, tokenHash);
        if (locked.isEmpty() || active.isEmpty() || !active.orElseThrow().equals(member)) {
            return new Admission(roomId, member, null);
        }
        var row = locked.orElseThrow();
        var room = roomSnapshot(connection, roomId, row);
        return new Admission(roomId, member, new Membership(room, member, savedGame(connection, roomId).orElse(null), receipt));
    }

    public boolean addMember(UUID roomId, UUID memberId, String nickname, Seat seat,
            byte[] tokenHash, Instant now) throws SQLException {
        try {
            return write(connection -> {
                insertMember(connection, roomId, memberId, nickname, seat, tokenHash, now);
                return true;
            });
        } catch (SQLException error) {
            if (error.getErrorCode() == DUPLICATE_KEY) {
                return false;
            }
            throw error;
        }
    }

    private <T> T write(Write<T> operation) throws SQLException {
        try (var connection = connections.open()) {
            connection.setAutoCommit(false);
            try {
                T result = operation.apply(connection);
                connection.commit();
                return result;
            } catch (SQLException | RuntimeException error) {
                try {
                    connection.rollback();
                } catch (SQLException rollbackError) {
                    error.addSuppressed(rollbackError);
                }
                throw error;
            }
        }
    }

    private void insertMember(Connection connection, UUID roomId, UUID memberId, String nickname,
            Seat seat, byte[] tokenHash, Instant now) throws SQLException {
        String seatValue = seat.name().toLowerCase(Locale.ROOT);
        var time = LocalDateTime.ofInstant(now, ZoneOffset.UTC);
        try (var member = connection.prepareStatement("""
                INSERT INTO online_room_members (id, room_id, nickname, token_hash, assigned_seat, active_seat, joined_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """);
                var presence = connection.prepareStatement(
                        "INSERT INTO online_room_presence (member_id, last_seen_at) VALUES (?, ?)")) {
            member.setString(1, memberId.toString());
            member.setString(2, roomId.toString());
            member.setString(3, nickname);
            member.setBytes(4, tokenHash);
            member.setString(5, seatValue);
            member.setString(6, seatValue);
            member.setObject(7, time);
            member.executeUpdate();
            presence.setString(1, memberId.toString());
            presence.setObject(2, time);
            presence.executeUpdate();
        }
    }

    public List<Member> members(UUID roomId) throws SQLException {
        try (var connection = connections.open()) {
            return members(connection, roomId);
        }
    }

    private List<Member> members(Connection connection, UUID roomId) throws SQLException {
        try (var query = connection.prepareStatement("""
                        SELECT id, nickname, active_seat, ready, last_seen_at
                        FROM online_room_members JOIN online_room_presence ON member_id = id
                        WHERE room_id = ? AND active_seat IS NOT NULL
                        ORDER BY active_seat
                        """)) {
            query.setString(1, roomId.toString());
            try (var rows = query.executeQuery()) {
                List<Member> members = new ArrayList<>();
                while (rows.next()) {
                    members.add(new Member(UUID.fromString(rows.getString("id")), rows.getString("nickname"),
                            Seat.valueOf(rows.getString("active_seat").toUpperCase(Locale.ROOT)),
                            rows.getBoolean("ready"),
                            rows.getObject("last_seen_at", LocalDateTime.class).toInstant(ZoneOffset.UTC)));
                }
                return List.copyOf(members);
            }
        }
    }

    public Optional<Admission> joinRoom(String code, UUID memberId, String nickname, byte[] tokenHash,
            UUID operationId, byte[] requestHash, Instant now)
            throws SQLException {
        var key = new CommandKey(tokenHash, operationId, requestHash, "join_room");
        var result = this.<Admission>writeCommand(key, now, connection -> {
            try (var find = connection.prepareStatement("""
                    SELECT id, status FROM online_rooms WHERE room_code = ? FOR UPDATE
                    """)) {
                find.setString(1, code);
                try (var row = find.executeQuery()) {
                    var previous = readReceipt(connection, tokenHash, operationId, requestHash);
                    if (previous.isPresent()) {
                        var receipt = previous.orElseThrow();
                        return Optional.of(admission(connection, tokenHash, receipt));
                    }
                    if (!row.next()) {
                        return Optional.empty();
                    }
                    UUID id = UUID.fromString(row.getString("id"));
                    String status = row.getString("status");
                    if (status.equals("closed")) {
                        return Optional.empty();
                    }
                    var currentMembers = members(connection, id);
                    if (!status.equals("waiting") || currentMembers.size() >= 2) {
                        saveReceipt(connection, tokenHash, operationId, requestHash, id, "join_room",
                                new ReceiptData("ROOM_FULL", null), now);
                        return Optional.of(new Admission(id, null, null));
                    }
                    Seat seat = currentMembers.stream().anyMatch(member -> member.seat() == Seat.A) ? Seat.B : Seat.A;
                    insertMember(connection, id, memberId, nickname, seat, tokenHash, now);
                    incrementRevision(connection, id);
                    var receipt = new ReceiptData("ROOM_JOINED", null, null, null, null, id, memberId);
                    saveReceipt(connection, tokenHash, operationId, requestHash, id, "join_room", receipt, now);
                    return Optional.of(admission(connection, tokenHash, receipt));
                }
            }
        });
        // 先提交拒絕回執，避免拋錯時回滾，導致重送意外入座。
        if (result.isPresent() && result.get().memberId() == null) throw new SeatUnavailable();
        return result;
    }

    private void incrementRevision(Connection connection, UUID id) throws SQLException {
        try (var update = connection.prepareStatement(
                "UPDATE online_rooms SET revision = revision + 1 WHERE id = ?")) {
            update.setString(1, id.toString());
            update.executeUpdate();
        }
    }

    public Optional<Membership> ready(UUID roomId, byte[] tokenHash, UUID operationId, byte[] requestHash,
            Clock clock, IntSupplier firstSeat) throws SQLException {
        var key = new CommandKey(tokenHash, operationId, requestHash, "ready");
        return writeCommand(key, clock.instant(), connection -> {
            var room = lockedRoom(connection, roomId);
            if (room.isEmpty()) {
                return Optional.empty();
            }
            var prior = readReceipt(connection, tokenHash, operationId, requestHash);
            var memberId = activeMemberId(connection, roomId, tokenHash);
            if (memberId.isEmpty()) {
                return prior.map(Membership::receiptOnly);
            }
            UUID member = memberId.orElseThrow();
            var now = clock.instant();
            var locked = assess(connection, roomId, room.orElseThrow(), now, member);
            if (prior.isPresent()) {
                return Optional.of(new Membership(
                        roomSnapshot(connection, roomId, locked),
                        member, savedGame(connection, roomId).orElse(null), prior.orElseThrow()));
            }
            if (hasLostPlayingRights(connection, roomId, locked, member, now)) {
                return Optional.empty();
            }
            boolean changed = markReady(connection, member);
            var members = members(connection, roomId);
            var game = savedGame(connection, roomId).orElse(null);
            String status = locked.status();
            var receipt = new ReceiptData("READY", null);
            if (OnlineRoom.canStart(status, members.size(), members.stream().allMatch(Member::ready))) {
                game = new SavedGame(UUID.randomUUID(), members.get(firstSeat.getAsInt()).id());
                insertGame(connection, roomId, game.id(), game.firstMemberId(), now);
                try (var activate = connection.prepareStatement("UPDATE online_rooms SET status = 'playing' WHERE id = ?")) {
                    activate.setString(1, roomId.toString());
                    activate.executeUpdate();
                }
                status = "playing";
                changed = true;
                receipt = new ReceiptData("GAME_STARTED", game.id());
            }
            if (changed) {
                incrementRevision(connection, roomId);
            }
            saveReceipt(connection, tokenHash, operationId, requestHash, roomId, "ready", receipt, now);
            return Optional.of(new Membership(roomSnapshot(connection, roomId, locked.code(),
                    locked.revision() + (changed ? 1 : 0), status, members), member, game, receipt));
        });
    }

    private boolean markReady(Connection connection, UUID member) throws SQLException {
        try (var update = connection.prepareStatement("""
                UPDATE online_room_members SET ready = TRUE WHERE id = ? AND ready = FALSE
                """)) {
            update.setString(1, member.toString());
            return update.executeUpdate() == 1;
        }
    }

    private Optional<ReceiptData> readReceipt(Connection connection, byte[] tokenHash, UUID operationId,
            byte[] requestHash) throws SQLException {
        try (var query = connection.prepareStatement("""
                SELECT request_hash, outcome_code, room_id,
                    JSON_UNQUOTE(JSON_EXTRACT(outcome_data, '$.gameId')) AS game_id,
                    JSON_UNQUOTE(JSON_EXTRACT(outcome_data, '$.seat')) AS seat,
                    JSON_EXTRACT(outcome_data, '$.turn') AS turn_number,
                    JSON_EXTRACT(outcome_data, '$.column') AS column_number,
                    JSON_EXTRACT(outcome_data, '$.row') AS move_row,
                    JSON_UNQUOTE(JSON_EXTRACT(outcome_data, '$.result')) AS game_result,
                    JSON_UNQUOTE(JSON_EXTRACT(outcome_data, '$.winnerMemberId')) AS winner_id,
                    JSON_EXTRACT(outcome_data, '$.messageNumber') AS message_number,
                    JSON_UNQUOTE(JSON_EXTRACT(outcome_data, '$.memberId')) AS member_id
                FROM online_operation_receipts WHERE actor_token_hash = ? AND operation_id = ?
                """)) {
            query.setBytes(1, tokenHash);
            query.setString(2, operationId.toString());
            try (var row = query.executeQuery()) {
                if (!row.next()) {
                    return Optional.empty();
                }
                if (!Arrays.equals(row.getBytes("request_hash"), requestHash)) {
                    throw new OperationMismatch();
                }
                switch (row.getString("outcome_code")) {
                    case "ROOM_NOT_FOUND" -> throw new RoomNotFound();
                    case "SEAT_ALREADY_BOUND" -> throw new SeatAlreadyBound();
                    case "ROOM_FULL" -> throw new SeatUnavailable();
                }
                String gameId = row.getString("game_id");
                String seat = row.getString("seat");
                var move = seat == null ? null : new OnlineRoom.Move(row.getInt("turn_number"),
                        row.getInt("column_number"), row.getInt("move_row"), seat);
                String winner = row.getString("winner_id");
                String roomId = row.getString("room_id");
                String member = row.getString("member_id");
                return Optional.of(new ReceiptData(row.getString("outcome_code"),
                        gameId == null ? null : UUID.fromString(gameId), move, row.getString("game_result"),
                        winner == null ? null : UUID.fromString(winner),
                        roomId == null ? null : UUID.fromString(roomId), member == null ? null : UUID.fromString(member), row.getObject("message_number", Long.class)));
            }
        }
    }

    private void saveReceipt(Connection connection, byte[] tokenHash, UUID operationId, byte[] requestHash,
            UUID roomId, String kind, ReceiptData receipt, Instant now) throws SQLException {
        try (var insert = connection.prepareStatement("""
                INSERT INTO online_operation_receipts
                    (actor_token_hash, operation_id, operation_kind, request_hash, room_id, outcome_code, outcome_data, recorded_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """)) {
            insert.setBytes(1, tokenHash);
            insert.setString(2, operationId.toString());
            insert.setString(3, kind);
            insert.setBytes(4, requestHash);
            insert.setString(5, roomId == null ? null : roomId.toString());
            insert.setString(6, receipt.outcomeCode());
            insert.setString(7, receiptDataJson(receipt));
            insert.setObject(8, LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            insert.executeUpdate();
        }
    }

    private String receiptDataJson(ReceiptData receipt) {
        if (receipt.messageNumber() != null) {
            return "{\"messageNumber\":" + receipt.messageNumber() + "}";
        }
        if (receipt.memberId() != null) {
            return "{\"memberId\":\"" + receipt.memberId() + "\"}";
        }
        if (receipt.gameId() == null) {
            return null;
        }
        var move = receipt.move();
        String json = "{\"gameId\":\"" + receipt.gameId() + "\"";
        if (move != null) {
            json += ",\"seat\":\"%s\",\"turn\":%d,\"column\":%d,\"row\":%d"
                    .formatted(move.assignedSeat(), move.turnNumber(), move.columnNumber(), move.rowNumber());
        }
        if (receipt.result() != null) {
            json += ",\"result\":\"" + receipt.result() + "\"";
        }
        if (receipt.winnerMemberId() != null) {
            json += ",\"winnerMemberId\":\"" + receipt.winnerMemberId() + "\"";
        }
        return json + "}";
    }

    private Optional<SavedGame> savedGame(Connection connection, UUID roomId) throws SQLException {
        try (var query = connection.prepareStatement("SELECT id, first_member_id, result, winner_member_id FROM online_games WHERE room_id = ?")) {
            query.setString(1, roomId.toString());
            try (var row = query.executeQuery()) {
                if (!row.next()) {
                    return Optional.empty();
                }
                UUID id = UUID.fromString(row.getString("id"));
                String winner = row.getString("winner_member_id");
                return Optional.of(new SavedGame(id, UUID.fromString(row.getString("first_member_id")),
                        moves(connection, id), row.getString("result"), winner == null ? null : UUID.fromString(winner)));
            }
        }
    }

    public Optional<Played> play(UUID roomId, byte[] tokenHash, UUID operationId, byte[] requestHash,
            UUID gameId, int turn, int column, Clock clock) throws SQLException {
        var key = new CommandKey(tokenHash, operationId, requestHash, "play_move");
        return writeCommand(key, clock.instant(), connection -> {
            var locked = lockedRoom(connection, roomId);
            if (locked.isEmpty()) {
                return Optional.empty();
            }
            var member = activeMemberId(connection, roomId, tokenHash);
            if (member.isEmpty()) {
                return Optional.empty();
            }
            UUID memberId = member.orElseThrow();
            var now = clock.instant();
            var previous = readReceipt(connection, tokenHash, operationId, requestHash);
            var row = assess(connection, roomId, locked.get(), now, memberId);
            var saved = savedGame(connection, roomId).filter(data -> data.id().equals(gameId));
            if (previous.isPresent() && previous.get().move() == null) {
                return Optional.of(Played.rejection(previous.get()));
            }
            if (saved.isEmpty()) {
                return rejectMove(connection, roomId, tokenHash, operationId, requestHash, "GAME_UNAVAILABLE", now);
            }
            var members = members(connection, roomId);
            var game = saved.get().restore(members);
            if (previous.isPresent()) {
                return Optional.of(new Played(roomSnapshot(connection, roomId, row.code(), row.revision(), row.status(), members),
                        memberId, game.snapshot(), previous.get()));
            }
            if (!row.status().equals("playing")) {
                String code = row.status().equals("paused") ? "GAME_PAUSED" : "GAME_UNAVAILABLE";
                return rejectMove(connection, roomId, tokenHash, operationId, requestHash, code, now);
            }
            OnlineRoom.Move step;
            try {
                step = game.play(memberId, turn, column);
            } catch (OnlineRoom.StaleTurn rejected) {
                return rejectMove(connection, roomId, tokenHash, operationId, requestHash, "STALE_TURN", now);
            } catch (OnlineRoom.WrongTurn rejected) {
                return rejectMove(connection, roomId, tokenHash, operationId, requestHash, "WRONG_TURN", now);
            } catch (Game.ColumnFullException rejected) {
                return rejectMove(connection, roomId, tokenHash, operationId, requestHash, "COLUMN_FULL", now);
            }
            insertMove(connection, gameId, turn, column);
            var snapshot = game.snapshot();
            String status = row.status();
            if (snapshot.result() != null) {
                finishGame(connection, roomId, snapshot, now);
                status = "finished";
            }
            incrementRevision(connection, roomId);
            var receipt = new ReceiptData("MOVE_ACCEPTED", gameId, step, snapshot.result(), snapshot.winnerMemberId());
            saveReceipt(connection, tokenHash, operationId, requestHash, roomId, "play_move", receipt, now);
            return Optional.of(new Played(roomSnapshot(connection, roomId, row.code(), row.revision() + 1, status, members),
                    memberId, snapshot, receipt));
        });
    }

    private Optional<Played> rejectMove(Connection connection, UUID roomId, byte[] tokenHash,
            UUID operationId, byte[] requestHash, String code, Instant now) throws SQLException {
        var receipt = new ReceiptData(code, null);
        saveReceipt(connection, tokenHash, operationId, requestHash, roomId, "play_move", receipt, now);
        return Optional.of(Played.rejection(receipt));
    }

    private void finishGame(Connection connection, UUID roomId, OnlineRoom.GameSnapshot game, Instant now)
            throws SQLException {
        try (var finish = connection.prepareStatement("""
                UPDATE online_games SET result = ?, winner_member_id = ?, ended_at = ?
                WHERE id = ? AND result IS NULL
                """);
                var updateRoom = connection.prepareStatement("UPDATE online_rooms SET status = 'finished' WHERE id = ?")) {
            finish.setString(1, game.result());
            finish.setString(2, game.winnerMemberId() == null ? null : game.winnerMemberId().toString());
            finish.setObject(3, LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            finish.setString(4, game.id().toString());
            if (finish.executeUpdate() != 1) {
                throw new IllegalStateException("棋局結果已存在");
            }
            updateRoom.setString(1, roomId.toString());
            updateRoom.executeUpdate();
        }
    }

    private Optional<LockedRoom> lockedRoom(Connection connection, UUID roomId) throws SQLException {
        try (var find = connection.prepareStatement("""
                SELECT room_code, revision, status FROM online_rooms WHERE id = ? FOR UPDATE
                """)) {
            find.setString(1, roomId.toString());
            try (var row = find.executeQuery()) {
                if (!row.next()) {
                    return Optional.empty();
                }
                return Optional.of(new LockedRoom(row.getString("room_code"), row.getLong("revision"),
                        row.getString("status")));
            }
        }
    }

    private Room roomSnapshot(Connection connection, UUID roomId, LockedRoom row) throws SQLException {
        return roomSnapshot(connection, roomId, row.code(), row.revision(), row.status(), members(connection, roomId));
    }

    private Room roomSnapshot(Connection connection, UUID roomId, String code, long revision, String status,
            List<Member> members) throws SQLException {
        return new Room(roomId, code, revision, status, members, readMessages(connection, roomId));
    }

    public Optional<Membership> sync(UUID roomId, byte[] tokenHash, Clock clock) throws SQLException {
        return write(connection -> {
            var locked = lockedRoom(connection, roomId);
            if (locked.isEmpty()) {
                return Optional.empty();
            }
            var memberId = activeMemberId(connection, roomId, tokenHash);
            if (memberId.isEmpty()) {
                return Optional.empty();
            }
            UUID member = memberId.orElseThrow();
            Instant now = clock.instant();
            var row = assess(connection, roomId, locked.get(), now, member);
            var room = roomSnapshot(connection, roomId, row);
            return Optional.of(new Membership(room, member, savedGame(connection, roomId).orElse(null), null));
        });
    }

    private Optional<UUID> activeMemberId(Connection connection, UUID roomId, byte[] tokenHash) throws SQLException {
        try (var query = connection.prepareStatement("""
                SELECT id FROM online_room_members
                WHERE room_id = ? AND token_hash = ? AND active_seat IS NOT NULL
                FOR SHARE
                """)) {
            query.setString(1, roomId.toString());
            query.setBytes(2, tokenHash);
            try (var row = query.executeQuery()) {
                return row.next() ? Optional.of(UUID.fromString(row.getString("id"))) : Optional.empty();
            }
        }
    }

    public void createGame(UUID roomId, UUID gameId, UUID firstMemberId, Instant now) throws SQLException {
        write(connection -> {
            insertGame(connection, roomId, gameId, firstMemberId, now);
            return null;
        });
    }

    private void insertGame(Connection connection, UUID roomId, UUID gameId, UUID firstMemberId, Instant now)
            throws SQLException {
        try (var insert = connection.prepareStatement("""
                    INSERT INTO online_games (id, room_id, first_member_id, started_at)
                    VALUES (?, ?, ?, ?)
                """)) {
            insert.setString(1, gameId.toString());
            insert.setString(2, roomId.toString());
            insert.setString(3, firstMemberId.toString());
            insert.setObject(4, LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            insert.executeUpdate();
        }
    }

    public boolean addMove(UUID gameId, int turn, int column) throws SQLException {
        try {
            return write(connection -> {
                insertMove(connection, gameId, turn, column);
                return true;
            });
        } catch (SQLException error) {
            if (error.getErrorCode() == DUPLICATE_KEY) {
                return false;
            }
            throw error;
        }
    }

    private void insertMove(Connection connection, UUID gameId, int turn, int column) throws SQLException {
        try (var insert = connection.prepareStatement("""
                INSERT INTO online_moves (game_id, turn_number, column_number) VALUES (?, ?, ?)
                """)) {
            insert.setString(1, gameId.toString());
            insert.setInt(2, turn);
            insert.setInt(3, column);
            insert.executeUpdate();
        }
    }

    public List<Move> moves(UUID gameId) throws SQLException {
        try (var connection = connections.open()) {
            return moves(connection, gameId);
        }
    }

    private List<Move> moves(Connection connection, UUID gameId) throws SQLException {
        try (var query = connection.prepareStatement("""
                        SELECT turn_number, column_number FROM online_moves WHERE game_id = ? ORDER BY turn_number
                        """)) {
            query.setString(1, gameId.toString());
            try (var rows = query.executeQuery()) {
                List<Move> moves = new ArrayList<>();
                while (rows.next()) {
                    moves.add(new Move(gameId, rows.getInt("turn_number"), rows.getInt("column_number")));
                }
                return List.copyOf(moves);
            }
        }
    }

    public Optional<Membership> leave(UUID roomId, byte[] tokenHash, UUID operationId, byte[] requestHash,
            Clock clock) throws SQLException {
        var key = new CommandKey(tokenHash, operationId, requestHash, "leave_room");
        return writeCommand(key, clock.instant(), connection -> {
            var locked = lockedRoom(connection, roomId);
            var prior = readReceipt(connection, tokenHash, operationId, requestHash);
            var member = activeMemberId(connection, roomId, tokenHash);
            if (locked.isEmpty() || (member.isEmpty() && prior.isEmpty())) {
                return Optional.empty();
            }
            var row = locked.get();
            ReceiptData receipt;
            if (prior.isPresent()) {
                receipt = prior.get();
            } else {
                var now = clock.instant();
                if (row.status().equals("waiting")) {
                    releaseSeat(connection, roomId, member.get(), now);
                    incrementRevision(connection, roomId);
                    receipt = new ReceiptData("ROOM_LEFT", null);
                } else {
                    row = assess(connection, roomId, row, now, member.get());
                    if (row.status().equals("paused") && members(connection, roomId).stream()
                            .anyMatch(seat -> seat.id().equals(member.get()) && OnlineRoom.expired(seat.lastSeenAt(), now))) {
                        return Optional.of(new Membership(roomSnapshot(connection, roomId, row), member.get(), null, null));
                    }
                    receipt = finishOrReadResult(connection, roomId, member.get(), row, now);
                    row = lockedRoom(connection, roomId).orElseThrow();
                }
                saveReceipt(connection, tokenHash, operationId, requestHash, roomId, "leave_room", receipt, now);
            }
            if (receipt.gameId() == null) {
                return Optional.of(new Membership(null, null, null, receipt));
            }
            var room = roomSnapshot(connection, roomId, row);
            return Optional.of(new Membership(room, member.get(), savedGame(connection, roomId).orElseThrow(), receipt));
        });
    }

    private void releaseSeat(Connection connection, UUID roomId, UUID member, Instant now) throws SQLException {
        try (var release = connection.prepareStatement("""
                UPDATE online_room_members SET active_seat = NULL, left_at = ?, ready = FALSE WHERE id = ?
                """);
                var reset = connection.prepareStatement("UPDATE online_room_members SET ready = FALSE WHERE room_id = ?")) {
            release.setObject(1, LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            release.setString(2, member.toString());
            release.executeUpdate();
            reset.setString(1, roomId.toString());
            reset.executeUpdate();
        }
        if (members(connection, roomId).isEmpty()) {
            try (var close = connection.prepareStatement("UPDATE online_rooms SET status = 'closed' WHERE id = ?")) {
                close.setString(1, roomId.toString());
                close.executeUpdate();
            }
        }
    }

    private ReceiptData finishOrReadResult(Connection connection, UUID roomId, UUID member, LockedRoom row,
            Instant now) throws SQLException {
        var saved = savedGame(connection, roomId).orElseThrow();
        if (row.status().equals("finished")) {
            return new ReceiptData("GAME_FINISHED", saved.id(), null, saved.result(), saved.winner());
        }
        var game = saved.restore(members(connection, roomId));
        game.resign(member);
        var end = game.snapshot();
        finishGame(connection, roomId, end, now);
        incrementRevision(connection, roomId);
        return new ReceiptData("GAME_FINISHED", end.id(), null, end.result(), end.winnerMemberId());
    }



    public static final class GamePaused extends IllegalStateException {}

    // 先在房間交易內裁定，再拒絕新命令。讓 writeCommand 提交狀態和原有的拒絕回執。
    private boolean hasLostPlayingRights(Connection connection, UUID roomId, LockedRoom row,
            UUID member, Instant now) throws SQLException {
        // assess 已完成本次期限評估，只有暫停中或因期限終局的房間可能有到期席位。
        if (row.status().equals("finished")) {
            var game = savedGame(connection, roomId).orElseThrow();
            return "voided".equals(game.result())
                    || ("timeout".equals(game.result()) && !member.equals(game.winner()));
        }
        return row.status().equals("paused") && members(connection, roomId).stream()
                .anyMatch(seat -> seat.id().equals(member) && OnlineRoom.expired(seat.lastSeenAt(), now));
    }

    private LockedRoom assess(Connection connection, UUID roomId, LockedRoom row, Instant now, UUID member) throws SQLException {
        var seats = members(connection, roomId);
        boolean active = row.status().equals("playing") || row.status().equals("paused");
        if (active && seats.stream().anyMatch(seat -> OnlineRoom.expired(seat.lastSeenAt(), now))) {
            var end = evaluateDeadline(connection, roomId, seats, member, now);
            if (end.result() != null) {
                if (member != null && member.equals(end.winnerMemberId())) {
                    checkIn(connection, member, now);
                }
                finishGame(connection, roomId, end, now);
                incrementRevision(connection, roomId);
                return new LockedRoom(row.code(), row.revision() + 1, "finished");
            }
        }
        if (member != null && (row.status().equals("waiting") || (active && seats.stream().anyMatch(seat ->
                seat.id().equals(member) && !OnlineRoom.expired(seat.lastSeenAt(), now))))) {
            checkIn(connection, member, now);
            seats = members(connection, roomId);
        }
        if (!active) {
            return row;
        }
        String status = OnlineRoom.presenceStatus(seats.get(0).lastSeenAt(), seats.get(1).lastSeenAt(), now);
        if (status.equals(row.status())) {
            return row;
        }
        try (var update = connection.prepareStatement(
                "UPDATE online_rooms SET status = ?, revision = revision + 1 WHERE id = ?")) {
            update.setString(1, status);
            update.setString(2, roomId.toString());
            update.executeUpdate();
        }
        return new LockedRoom(row.code(), row.revision() + 1, status);
    }

    public void assessRooms(Clock clock) throws SQLException {
        List<UUID> rooms = new ArrayList<>();
        try (var connection = connections.open();
                var query = connection.prepareStatement(
                        "SELECT id FROM online_rooms WHERE status IN ('playing', 'paused')");
                var rows = query.executeQuery()) {
            while (rows.next()) {
                rooms.add(UUID.fromString(rows.getString(1)));
            }
        }
        for (var room : rooms) {
            write(connection -> {
                var row = lockedRoom(connection, room).orElseThrow();
                return assess(connection, room, row, clock.instant(), null);
            });
        }
    }

    private void checkIn(Connection connection, UUID member, Instant now) throws SQLException {
        try (var checkIn = connection.prepareStatement("""
                UPDATE online_room_presence SET last_seen_at = ? WHERE member_id = ?
                """)) {
            checkIn.setObject(1, LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            checkIn.setString(2, member.toString());
            checkIn.executeUpdate();
        }
    }

    private OnlineRoom.GameSnapshot evaluateDeadline(Connection connection, UUID roomId, List<Member> seats,
            UUID member, Instant now) throws SQLException {
        var saved = savedGame(connection, roomId).orElseThrow();
        var game = saved.restore(seats);
        var first = seats.get(0).id().equals(saved.firstMemberId()) ? seats.get(0) : seats.get(1);
        var second = first == seats.get(0) ? seats.get(1) : seats.get(0);
        return game.checkIn(member, first.lastSeenAt(), second.lastSeenAt(), now).game();
    }

    /** 讀取已提交房態，不報到、不觸發期限評估。 */
    public Optional<String> savedRoomStatus(UUID roomId) throws SQLException {
        try (var connection = connections.open();
                var query = connection.prepareStatement("SELECT status FROM online_rooms WHERE id = ?")) {
            query.setString(1, roomId.toString());
            try (var row = query.executeQuery()) {
                return row.next() ? Optional.of(row.getString(1)) : Optional.empty();
            }
        }
    }

    public Optional<SavedGame> savedGame(UUID roomId) throws SQLException {
        return write(connection -> savedGame(connection, roomId));
    }
}
