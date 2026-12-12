package tw.connectfour.domain;

public final class Board {
    private static final int ROWS = 6;
    private static final int COLUMNS = 7;

    private final Participant[][] cells = new Participant[ROWS][COLUMNS];

    public record Position(int row, int column) {}

    public Position drop(int column, Participant participant) {
        int row = ROWS;
        while (cellAt(row, column) != null) {
            row--;
        }
        cells[row - 1][column - 1] = participant;
        return new Position(row, column);
    }

    boolean isHorizontalWin(Position position, Participant participant) {
        int count = 1;
        for (int column = position.column() - 1;
                column >= 1 && cellAt(position.row(), column) == participant; column--) {
            count++;
        }
        for (int column = position.column() + 1;
                column <= COLUMNS && cellAt(position.row(), column) == participant; column++) {
            count++;
        }
        return count >= 4;
    }

    public boolean isColumnFull(int column) {
        return cellAt(1, column) != null;
    }

    public Participant cellAt(int row, int column) {
        return cells[row - 1][column - 1];
    }
}
