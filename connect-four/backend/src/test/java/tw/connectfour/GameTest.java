package tw.connectfour;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import tw.connectfour.domain.Game;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowable;
import static tw.connectfour.domain.Game.Result.DRAW;
import static tw.connectfour.domain.Game.Result.IN_PROGRESS;
import static tw.connectfour.domain.Game.Result.WIN;
import static tw.connectfour.domain.Participant.FIRST;
import static tw.connectfour.domain.Participant.SECOND;

class GameTest {
    @Test
    @DisplayName("BE-03 合法落子後換手")
    void switchesTurnAfterLegalMove() {
        // Arrange 準備
        var game = new Game();

        // Act 執行
        var move = game.play(6);

        // Assert 驗證
        assertThat(move).isEqualTo(new Game.Move(FIRST, 6, 6, 1));
        assertThat(game.snapshot()).isEqualTo(new Game.Snapshot(SECOND, 2, IN_PROGRESS));
    }

    @Test
    @DisplayName("BE-04 滿欄拒絕落子")
    void rejectsFullColumnWithoutChangingGame() {
        // Arrange 準備
        var game = new Game();
        for (int turn = 1; turn <= 6; turn++) {
            game.play(1);
        }

        // Act 執行
        var rejection = catchThrowable(() -> game.play(1));

        // Assert 驗證
        assertThat(rejection).isInstanceOf(Game.ColumnFullException.class);
        assertThat(game.snapshot()).isEqualTo(new Game.Snapshot(FIRST, 7, IN_PROGRESS));
        for (int row = 1; row <= 6; row++) {
            assertThat(game.cellAt(row, 1)).isEqualTo(row % 2 == 0 ? FIRST : SECOND);
            for (int column = 2; column <= 7; column++) {
                assertThat(game.cellAt(row, column)).isNull();
            }
        }
    }

    @Test
    @DisplayName("BE-05 橫連四")
    void winsWithHorizontalFour() {
        // Arrange 準備
        var game = new Game();
        for (int column : new int[] {1, 1, 2, 2, 3, 3}) {
            game.play(column);
        }

        // Act 執行
        var move = game.play(4);

        // Assert 驗證
        assertThat(move).isEqualTo(new Game.Move(FIRST, 4, 6, 7));
        assertThat(game.snapshot().result()).isEqualTo(WIN);
        assertThat(game.snapshot().winner()).isEqualTo(FIRST);
        for (int row = 1; row <= 6; row++) {
            for (int column = 1; column <= 7; column++) {
                var expected = row == 6 && column <= 4 ? FIRST
                        : row == 5 && column <= 3 ? SECOND : null;
                assertThat(game.cellAt(row, column)).isEqualTo(expected);
            }
        }
    }

    @Test
    @DisplayName("BE-06 直連四")
    void winsWithVerticalFour() {
        // Arrange 準備
        var game = new Game();
        for (int column : new int[] {1, 2, 1, 2, 1, 2}) {
            game.play(column);
        }

        // Act 執行
        var move = game.play(1);

        // Assert 驗證
        assertThat(move).isEqualTo(new Game.Move(FIRST, 1, 3, 7));
        assertThat(game.snapshot().result()).isEqualTo(WIN);
        assertThat(game.snapshot().winner()).isEqualTo(FIRST);
        for (int row = 1; row <= 6; row++) {
            for (int column = 1; column <= 7; column++) {
                var expected = column == 1 && row >= 3 ? FIRST
                        : column == 2 && row >= 4 ? SECOND : null;
                assertThat(game.cellAt(row, column)).isEqualTo(expected);
            }
        }
    }

    @Test
    @DisplayName("BE-07 左下到右上斜連四")
    void winsFromBottomLeftToTopRight() {
        // Arrange 準備
        var game = new Game();
        for (int column : new int[] {1, 2, 2, 3, 7, 3, 3, 4, 7, 4, 6, 4}) {
            game.play(column);
        }

        // Act 執行
        var move = game.play(4);

        // Assert 驗證
        assertThat(move).isEqualTo(new Game.Move(FIRST, 4, 3, 13));
        assertThat(game.snapshot().result()).isEqualTo(WIN);
        assertThat(game.snapshot().winner()).isEqualTo(FIRST);
        assertBoard(game, ".......", ".......", "...A...", "..AB...", ".ABB..A", "ABBB.AA");
    }

    @Test
    @DisplayName("BE-08 左上到右下斜連四")
    void winsFromTopLeftToBottomRight() {
        // Arrange 準備
        var game = new Game();
        for (int column : new int[] {7, 6, 6, 5, 1, 5, 5, 4, 1, 4, 2, 4}) {
            game.play(column);
        }

        // Act 執行
        var move = game.play(4);

        // Assert 驗證
        assertThat(move).isEqualTo(new Game.Move(FIRST, 4, 3, 13));
        assertThat(game.snapshot().result()).isEqualTo(WIN);
        assertThat(game.snapshot().winner()).isEqualTo(FIRST);
        assertBoard(game, ".......", ".......", "...A...", "...BA..", "A..BBA.", "AA.BBBA");
    }

    @Test
    @DisplayName("BE-09 滿盤無連四判和局")
    void drawsOnFullBoardWithoutFour() {
        // Arrange 準備
        var game = new Game();
        for (int column : new int[] {
                6, 3, 3, 4, 5, 7, 1, 7, 7, 2, 2, 6, 5, 3, 5, 7, 7, 1, 7, 5, 2,
                1, 5, 3, 6, 5, 1, 3, 2, 1, 1, 4, 6, 6, 6, 4, 3, 2, 4, 2, 4}) {
            game.play(column);
        }

        // Act 執行
        var move = game.play(4);

        // Assert 驗證
        assertThat(move).isEqualTo(new Game.Move(SECOND, 4, 1, 42));
        assertThat(game.snapshot()).isEqualTo(new Game.Snapshot(null, null, DRAW, null));
        assertBoard(game, "ABABBAA", "BBBAABA", "AABABAB", "BABBAAA", "BAABABB", "ABBBAAB");
    }

    @Test
    @DisplayName("BE-10 滿盤連四先判勝")
    void awardsWinOnLastOpenCell() {
        // Arrange 準備
        var game = new Game();
        for (int column : new int[] {
                7, 3, 3, 3, 5, 5, 2, 2, 6, 2, 5, 1, 5, 4, 1, 2, 2, 6, 4, 4, 4,
                7, 7, 6, 1, 4, 2, 4, 3, 3, 3, 5, 1, 5, 7, 1, 1, 6, 7, 7, 6}) {
            game.play(column);
        }

        // Act 執行
        var move = game.play(6);

        // Assert 驗證
        assertThat(move).isEqualTo(new Game.Move(SECOND, 6, 1, 42));
        assertThat(game.snapshot()).isEqualTo(new Game.Snapshot(null, null, WIN, SECOND));
        assertBoard(game, "AAABBBB", "BABBBAA", "ABAAABA", "ABBBABA", "ABAABBB", "BABBAAA");
    }

    private void assertBoard(Game game, String... expectedRows) {
        for (int row = 1; row <= 6; row++) {
            for (int column = 1; column <= 7; column++) {
                var expected = switch (expectedRows[row - 1].charAt(column - 1)) {
                    case 'A' -> FIRST;
                    case 'B' -> SECOND;
                    case '.' -> null;
                    default -> throw new IllegalArgumentException("未知的棋格");
                };
                assertThat(game.cellAt(row, column))
                        .as("第 %d 列、第 %d 欄", row, column)
                        .isEqualTo(expected);
            }
        }
    }
}
