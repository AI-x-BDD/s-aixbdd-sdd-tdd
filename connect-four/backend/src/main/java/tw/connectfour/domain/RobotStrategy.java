package tw.connectfour.domain;

import java.util.Arrays;
import java.util.OptionalInt;
import java.util.stream.IntStream;

public final class RobotStrategy {
    private static final int[] COLUMN_ORDER = {4, 3, 5, 2, 6, 1, 7};

    public int chooseColumn(Board board) {
        var win = winningColumn(board, Participant.SECOND);
        if (win.isPresent()) {
            return win.getAsInt();
        }
        return winningColumn(board, Participant.FIRST).orElseGet(() -> legalColumns(board)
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
        return board.hasFour(new Board.Position(board.landingRow(column), column), participant);
    }
}
