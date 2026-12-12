package tw.connectfour.domain;

public final class Game {
    public enum Result { IN_PROGRESS, WIN }

    public record Move(Participant participant, int column, int row, int turnNumber) {}

    public record Snapshot(Participant nextParticipant, Integer turnNumber, Result result) {
        public Participant winner() {
            throw new UnsupportedOperationException("尚未實作勝方");
        }
    }

    public static final class ColumnFullException extends RuntimeException {}

    public Participant cellAt(int row, int column) {
        return board.cellAt(row, column);
    }

    private final Board board = new Board();
    private Participant nextParticipant = Participant.FIRST;
    private int turnNumber = 1;

    public Move play(int column) {
        if (board.isColumnFull(column)) {
            throw new ColumnFullException();
        }
        var position = board.drop(column, nextParticipant);
        var move = new Move(nextParticipant, position.column(), position.row(), turnNumber);
        nextParticipant = nextParticipant == Participant.FIRST ? Participant.SECOND : Participant.FIRST;
        turnNumber++;
        return move;
    }

    public Snapshot snapshot() {
        return new Snapshot(nextParticipant, turnNumber, Result.IN_PROGRESS);
    }
}
