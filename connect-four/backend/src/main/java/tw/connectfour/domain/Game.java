package tw.connectfour.domain;

public final class Game {
    public enum Result { IN_PROGRESS }

    public record Move(Participant participant, int column, int row, int turnNumber) {}

    public record Snapshot(Participant nextParticipant, Integer turnNumber, Result result) {}

    public static final class ColumnFullException extends RuntimeException {}

    public Participant cellAt(int row, int column) {
        throw new UnsupportedOperationException("尚未實作對局格位查詢");
    }

    private final Board board = new Board();
    private Participant nextParticipant = Participant.FIRST;
    private int turnNumber = 1;

    public Move play(int column) {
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
