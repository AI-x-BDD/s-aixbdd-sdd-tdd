package tw.connectfour.domain;

import java.util.OptionalInt;

public final class RobotStrategy {
    private static final int[] COLUMN_ORDER = {4, 3, 5, 2, 6, 1, 7};

    public int chooseColumn(Board board, Participant robot) {
        return winningColumn(board, robot).orElseThrow();
    }

    private OptionalInt winningColumn(Board board, Participant participant) {
        for (int column : COLUMN_ORDER) {
            if (board.isColumnFull(column)) {
                continue;
            }
            int row = 6;
            while (board.cellAt(row, column) != null) {
                row--;
            }
            if (board.hasFour(new Board.Position(row, column), participant)) {
                return OptionalInt.of(column);
            }
        }
        return OptionalInt.empty();
    }
}
