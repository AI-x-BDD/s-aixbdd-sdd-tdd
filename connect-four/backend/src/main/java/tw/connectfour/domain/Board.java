package tw.connectfour.domain;

public final class Board {
    public record Position(int row, int column) {}

    public Position drop(int column, Participant participant) {
        throw new UnsupportedOperationException("尚未實作落子");
    }

    public Participant cellAt(int row, int column) {
        throw new UnsupportedOperationException("尚未實作格位查詢");
    }
}
