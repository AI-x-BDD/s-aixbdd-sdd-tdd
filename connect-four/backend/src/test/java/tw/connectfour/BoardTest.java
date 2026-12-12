package tw.connectfour;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import tw.connectfour.domain.Board;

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
        for (int row = 1; row <= 6; row++) {
            for (int column = 1; column <= 7; column++) {
                assertThat(board.cellAt(row, column))
                        .as("第 %d 列、第 %d 欄", row, column)
                        .isEqualTo(row == 6 && column == 4 ? FIRST : null);
            }
        }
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
        for (int row = 1; row <= 6; row++) {
            for (int column = 1; column <= 7; column++) {
                var expected = column == 4 ? switch (row) {
                    case 5 -> SECOND;
                    case 6 -> FIRST;
                    default -> null;
                } : null;
                assertThat(board.cellAt(row, column))
                        .as("第 %d 列、第 %d 欄", row, column)
                        .isEqualTo(expected);
            }
        }
    }
}
