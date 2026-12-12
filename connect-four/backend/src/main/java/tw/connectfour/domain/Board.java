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
        return isLineWin(position, participant, 0, 1);
    }

    boolean isVerticalWin(Position position, Participant participant) {
        return isLineWin(position, participant, 1, 0);
    }

    boolean isAscendingWin(Position position, Participant participant) {
        return isLineWin(position, participant, -1, 1);
    }

    boolean isDescendingWin(Position position, Participant participant) {
        return isLineWin(position, participant, 1, 1);
    }

    private boolean isLineWin(Position position, Participant participant, int rowStep, int columnStep) {
        int forward = countInDirection(position, participant, rowStep, columnStep);
        int backward = countInDirection(position, participant, -rowStep, -columnStep);
        return 1 + forward + backward >= 4;
    }

    private int countInDirection(Position position, Participant participant, int rowStep, int columnStep) {
        int count = 0;
        int row = position.row() + rowStep;
        int column = position.column() + columnStep;
        while (row >= 1 && row <= ROWS && column >= 1 && column <= COLUMNS
                && cellAt(row, column) == participant) {
            count++;
            row += rowStep;
            column += columnStep;
        }
        return count;
    }

    public boolean isColumnFull(int column) {
        return cellAt(1, column) != null;
    }

    public Participant cellAt(int row, int column) {
        return cells[row - 1][column - 1];
    }
}
