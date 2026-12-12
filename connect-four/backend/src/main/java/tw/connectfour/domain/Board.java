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
        int left = countHorizontal(position, participant, -1);
        int right = countHorizontal(position, participant, 1);
        return 1 + left + right >= 4;
    }

    private int countHorizontal(Position position, Participant participant, int step) {
        int count = 0;
        for (int column = position.column() + step;
                column >= 1 && column <= COLUMNS && cellAt(position.row(), column) == participant;
                column += step) {
            count++;
        }
        return count;
    }

    boolean isVerticalWin(Position position, Participant participant) {
        if (position.row() + 3 > ROWS) {
            return false;
        }
        for (int row = position.row() + 1; row <= position.row() + 3; row++) {
            if (cellAt(row, position.column()) != participant) {
                return false;
            }
        }
        return true;
    }

    public boolean isColumnFull(int column) {
        return cellAt(1, column) != null;
    }

    public Participant cellAt(int row, int column) {
        return cells[row - 1][column - 1];
    }
}
