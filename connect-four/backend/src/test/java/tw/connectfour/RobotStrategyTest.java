package tw.connectfour;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import tw.connectfour.domain.Board;
import tw.connectfour.domain.Participant;
import tw.connectfour.domain.RobotStrategy;

import static org.assertj.core.api.Assertions.assertThat;
import static tw.connectfour.domain.Participant.FIRST;
import static tw.connectfour.domain.Participant.SECOND;

class RobotStrategyTest {
    @Test
    @DisplayName("BE-17 有勝著優先獲勝")
    void winsBeforeBlocking() {
        // Arrange 準備
        var board = boardWithMoves(1, 7, 1, 7, 1, 7, 2);
        var before = cells(board);

        // Act 執行
        int column = new RobotStrategy().chooseColumn(board, SECOND);

        // Assert 驗證
        assertThat(column).isEqualTo(7);
        assertThat(cells(board)).isEqualTo(before);
    }

    @Test
    @DisplayName("BE-18 唯一威脅優先堵住")
    void blocksOnlyThreat() {
        // Arrange 準備
        var board = boardWithMoves(1, 4, 1, 4, 1);
        var before = cells(board);

        // Act 執行
        int column = new RobotStrategy().chooseColumn(board, SECOND);

        // Assert 驗證
        assertThat(column).isEqualTo(1);
        assertThat(cells(board)).isEqualTo(before);
    }

    private Board boardWithMoves(int... columns) {
        var board = new Board();
        var participant = FIRST;
        for (int column : columns) {
            board.drop(column, participant);
            participant = participant == FIRST ? SECOND : FIRST;
        }
        return board;
    }

    private List<Participant> cells(Board board) {
        var cells = new ArrayList<Participant>();
        for (int row = 1; row <= 6; row++) {
            for (int column = 1; column <= 7; column++) {
                cells.add(board.cellAt(row, column));
            }
        }
        return cells;
    }
}
