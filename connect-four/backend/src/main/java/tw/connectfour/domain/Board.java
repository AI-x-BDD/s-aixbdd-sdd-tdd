package tw.connectfour.domain;

public final class Board {
    public static final int ROWS = 6;
    public static final int COLUMNS = 7;

    private final Participant[][] cells = new Participant[ROWS][COLUMNS];

    public record Position(int row, int column) {}

    public static boolean validColumn(int column) {
        return column >= 1 && column <= COLUMNS;
    }

    public Position drop(int column, Participant participant) {
        int row = landingRow(column);
        cells[row - 1][column - 1] = participant;
        return new Position(row, column);
    }

    int landingRow(int column) {
        int row = ROWS;
        while (cellAt(row, column) != null) {
            row--;
        }
        return row;
    }

    boolean hasFour(Position position, Participant participant) {
        return isLineWin(position, participant, 0, 1)
                || isLineWin(position, participant, 1, 0)
                || isLineWin(position, participant, -1, 1)
                || isLineWin(position, participant, 1, 1);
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
        while (row >= 1 && row <= ROWS && validColumn(column)
                && cellAt(row, column) == participant) {
            count++;
            row += rowStep;
            column += columnStep;
        }
        return count;
    }

    boolean isFull() {
        for (int column = 1; column <= COLUMNS; column++) {
            if (!isColumnFull(column)) {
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
