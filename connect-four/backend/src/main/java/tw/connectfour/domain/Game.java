package tw.connectfour.domain;

public final class Game {
    public enum Result { IN_PROGRESS, WIN }

    public record Move(Participant participant, int column, int row, int turnNumber) {}

    public record Snapshot(Participant nextParticipant, Integer turnNumber, Result result, Participant winner) {
        public Snapshot(Participant nextParticipant, Integer turnNumber, Result result) {
            this(nextParticipant, turnNumber, result, null);
        }
    }

    public static final class ColumnFullException extends RuntimeException {}

    public Participant cellAt(int row, int column) {
        return board.cellAt(row, column);
    }

    private final Board board = new Board();
    private Participant nextParticipant = Participant.FIRST;
    private int turnNumber = 1;
    private Participant winner;

    public Move play(int column) {
        if (board.isColumnFull(column)) {
            throw new ColumnFullException();
        }
        var position = board.drop(column, nextParticipant);
        var move = new Move(nextParticipant, position.column(), position.row(), turnNumber);
        if (board.isHorizontalWin(position, nextParticipant)
                || board.isVerticalWin(position, nextParticipant)
                || board.isAscendingWin(position, nextParticipant)
                || board.isDescendingWin(position, nextParticipant)) {
            winner = nextParticipant;
            return move;
        }
        nextParticipant = nextParticipant == Participant.FIRST ? Participant.SECOND : Participant.FIRST;
        turnNumber++;
        return move;
    }

    public Snapshot snapshot() {
        if (winner != null) {
            return new Snapshot(null, null, Result.WIN, winner);
        }
        return new Snapshot(nextParticipant, turnNumber, Result.IN_PROGRESS);
    }
}
