package tw.connectfour.domain;

import java.time.Instant;
import java.util.List;
import java.util.Objects;
import java.util.UUID;

public final class OnlineRoom {
    public record GameSnapshot(UUID id, String[][] board, UUID firstMemberId, UUID currentMemberId,
            Integer turnNumber, int moveCount, Move lastMove, String result, UUID winnerMemberId) {}

    public record Move(int turnNumber, int columnNumber, int rowNumber, String assignedSeat) {}
    public record Side(UUID id, String seat) {}

    public static final class WrongTurn extends IllegalStateException {}
    public static final class StaleTurn extends IllegalStateException {}
    public static final class GameUnavailable extends IllegalStateException {}

    private final Game game = new Game();
    private final UUID id;
    private final Side first;
    private final Side second;
    private Move lastMove;
    private GameSnapshot finished;

    public void resign(UUID member) {
        finish("resignation", first.id().equals(member) ? second.id() : first.id());
    }

    public void finish(String result, UUID winner) {
        var current = snapshot();
        if (current.result() == null) {
            finished = new GameSnapshot(id, current.board(), first.id(), null, null, current.moveCount(),
                    lastMove, result, winner);
        }
    }

    public OnlineRoom(UUID id, Side first, Side second, List<Integer> columns) {
        this.id = id;
        this.first = first;
        this.second = second;
        for (int column : columns) {
            playColumn(column);
        }
    }

    public Move play(UUID player, int expectedTurn, int column) {
        var state = game.snapshot();
        if (finished != null || state.result() != Game.Result.IN_PROGRESS) {
            throw new GameUnavailable();
        }
        if (!Objects.equals(state.turnNumber(), expectedTurn)) {
            throw new StaleTurn();
        }
        if (!side(state.nextParticipant()).id().equals(player)) {
            throw new WrongTurn();
        }
        return playColumn(column);
    }

    private Move playColumn(int column) {
        var step = game.play(column);
        lastMove = new Move(step.turnNumber(), column, step.row(), side(step.participant()).seat());
        return lastMove;
    }

    public GameSnapshot snapshot() {
        if (finished != null) {
            return finished;
        }
        var state = game.snapshot();
        var cells = new String[Board.ROWS][Board.COLUMNS];
        for (int row = 0; row < Board.ROWS; row++) {
            for (int column = 0; column < Board.COLUMNS; column++) {
                var participant = game.cellAt(row + 1, column + 1);
                if (participant != null) {
                    cells[row][column] = side(participant).seat();
                }
            }
        }
        String result = switch (state.result()) {
            case WIN -> "connect_four";
            case DRAW -> "draw";
            case IN_PROGRESS -> null;
        };
        return new GameSnapshot(id, cells, first.id(), memberId(state.nextParticipant()), state.turnNumber(),
                lastMove == null ? 0 : lastMove.turnNumber(), lastMove, result, memberId(state.winner()));
    }

    private UUID memberId(Participant participant) {
        return participant == null ? null : side(participant).id();
    }

    private Side side(Participant participant) {
        return participant == Participant.FIRST ? first : second;
    }

    public record RoomState(String status, GameSnapshot game) {}

    public static boolean canStart(String status, int seats, boolean allReady) {
        return status.equals("waiting") && seats == 2 && allReady;
    }

    public static String presenceStatus(Instant firstSeen, Instant secondSeen, Instant now) {
        return away(firstSeen, now) || away(secondSeen, now) ? "paused" : "playing";
    }

    public RoomState evaluate(Instant firstSeen, Instant secondSeen, Instant now) {
        return new RoomState(presenceStatus(firstSeen, secondSeen, now), snapshot());
    }

    public RoomState checkIn(UUID member, Instant firstSeen, Instant secondSeen, Instant now) {
        boolean firstExpired = expired(firstSeen, now);
        boolean secondExpired = expired(secondSeen, now);
        if (firstExpired && secondExpired) {
            finish("voided", null);
        } else if (firstExpired && (second.id().equals(member) || !away(secondSeen, now))) {
            finish("timeout", second.id());
        } else if (secondExpired && (first.id().equals(member) || !away(firstSeen, now))) {
            finish("timeout", first.id());
        } else {
            return evaluate(firstSeen, secondSeen, now);
        }
        return new RoomState("finished", snapshot());
    }

    public static boolean away(Instant seen, Instant now) {
        return !now.isBefore(seen.plusSeconds(5));
    }

    public static boolean expired(Instant seen, Instant now) {
        return !now.isBefore(seen.plusSeconds(30));
    }
}
