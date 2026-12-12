package tw.connectfour;

import java.util.Map;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import tw.connectfour.domain.Board;
import tw.connectfour.domain.Participant;

import static org.assertj.core.api.Assertions.assertThat;
import static tw.connectfour.domain.Participant.FIRST;
import static tw.connectfour.domain.Participant.SECOND;

class BoardTest {
    @Test
    @DisplayName("BE-01 空盤落到最底格")
    void dropsToBottomOfEmptyBoard() {
        // Arrange 準備
        var board = new Board();

        // Act 執行
        var position = board.drop(4, FIRST);

        // Assert 驗證
        assertThat(position).isEqualTo(new Board.Position(6, 4));
        assertCells(board, Map.of(new Board.Position(6, 4), FIRST));
    }

    @Test
    @DisplayName("BE-02 同欄第二顆疊在上方")
    void stacksSecondPieceAboveFirst() {
        // Arrange 準備
        var board = new Board();
        board.drop(4, FIRST);

        // Act 執行
        var position = board.drop(4, SECOND);

        // Assert 驗證
        assertThat(position).isEqualTo(new Board.Position(5, 4));
        assertCells(board, Map.of(
                new Board.Position(5, 4), SECOND,
                new Board.Position(6, 4), FIRST));
    }

    private void assertCells(Board board, Map<Board.Position, Participant> occupied) {
        for (int row = 1; row <= 6; row++) {
            for (int column = 1; column <= 7; column++) {
                assertThat(board.cellAt(row, column))
                        .as("第 %d 列、第 %d 欄", row, column)
                        .isEqualTo(occupied.get(new Board.Position(row, column)));
            }
        }
    }
}
