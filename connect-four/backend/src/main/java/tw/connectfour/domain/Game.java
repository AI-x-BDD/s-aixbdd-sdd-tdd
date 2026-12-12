package tw.connectfour.domain;

public final class Game {
    public enum Result { IN_PROGRESS }

    public record Move(Participant participant, int column, int row, int turnNumber) {}

    public record Snapshot(Participant nextParticipant, Integer turnNumber, Result result) {}

    public Move play(int column) {
        throw new UnsupportedOperationException("尚未實作對局落子");
    }

    public Snapshot snapshot() {
        throw new UnsupportedOperationException("尚未實作對局快照");
    }
}
