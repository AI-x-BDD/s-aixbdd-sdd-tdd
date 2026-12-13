package tw.connectfour;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Stream;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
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

    @ParameterizedTest(name = "{displayName}（{0}）")
    @MethodSource("fallbackCases")
    @DisplayName("BE-19 依靠中間順序挑合法欄")
    void picksFirstLegalColumn(String example, int expected, int[] moves) {
        // Arrange 準備
        var board = boardWithMoves(moves);
        var before = cells(board);

        // Act 執行
        int column = new RobotStrategy().chooseColumn(board, SECOND);

        // Assert 驗證
        assertThat(column).as("子案例 %s", example).isEqualTo(expected);
        assertThat(cells(board)).isEqualTo(before);
    }

    static Stream<Arguments> fallbackCases() {
        return Stream.of(
                Arguments.of("A", 4, new int[] {1}),
                Arguments.of("B", 3, new int[] {4, 4, 4, 4, 4, 4, 1}),
                Arguments.of("C", 5, new int[] {5, 4, 3, 3, 3, 4, 3, 3, 4, 3, 4, 4, 4}),
                Arguments.of("D", 2, new int[] {2, 4, 5, 5, 5, 5, 5, 3, 5, 4, 4, 4, 3, 3, 4, 3, 3, 4, 3}),
                Arguments.of("E", 6, new int[] {
                    2, 6, 4, 3, 2, 4, 3, 4, 4, 2, 2, 3, 2, 2, 4, 5, 5, 4, 5, 3, 5, 5, 5, 3, 3
                }),
                Arguments.of("F", 1, new int[] {
                    4, 4, 6, 5, 4, 4, 4, 2, 1, 2, 6, 5, 6, 2, 4, 3, 3, 6, 6, 6, 5, 5, 2, 3, 2, 2, 5, 5, 3, 3, 3
                }),
                Arguments.of("G", 7, new int[] {
                    5, 7, 4, 6, 1, 1, 5, 6, 4, 4, 4, 3, 5, 2, 3, 5, 6, 2, 1, 5, 5, 6, 4, 1, 1, 4,
                    1, 3, 3, 3, 3, 6, 6, 2, 2, 2, 2
                }));
    }

    @Test
    @DisplayName("BE-20 雙重威脅只堵優先欄")
    void blocksHigherPriorityOfTwoThreats() {
        // Arrange 準備
        var board = boardWithMoves(4, 4, 6, 4, 5);
        var before = cells(board);

        // Act 執行
        int column = new RobotStrategy().chooseColumn(board, SECOND);

        // Assert 驗證
        assertThat(column).isEqualTo(3);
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
