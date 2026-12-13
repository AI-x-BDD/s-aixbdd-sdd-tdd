package tw.connectfour.domain;

import java.util.Arrays;
import java.util.OptionalInt;
import java.util.stream.IntStream;

public final class RobotStrategy {
    private static final int[] COLUMN_ORDER = {4, 3, 5, 2, 6, 1, 7};

    public int chooseColumn(Board board, Participant robot) {
        var win = winningColumn(board, robot);
        if (win.isPresent()) {
            return win.getAsInt();
        }
        var opponent = robot == Participant.FIRST ? Participant.SECOND : Participant.FIRST;
        return winningColumn(board, opponent).orElseGet(() -> legalColumns(board)
                .findFirst()
                .orElseThrow());
    }

    private IntStream legalColumns(Board board) {
        return Arrays.stream(COLUMN_ORDER).filter(column -> !board.isColumnFull(column));
    }

    private OptionalInt winningColumn(Board board, Participant participant) {
        return legalColumns(board)
                .filter(column -> winsAtDrop(board, participant, column))
                .findFirst();
    }

    private boolean winsAtDrop(Board board, Participant participant, int column) {
        int row = 6;
        while (board.cellAt(row, column) != null) {
            row--;
        }
        return board.hasFour(new Board.Position(row, column), participant);
    }
}
