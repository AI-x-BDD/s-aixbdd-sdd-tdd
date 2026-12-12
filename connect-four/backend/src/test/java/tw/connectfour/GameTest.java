package tw.connectfour;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import tw.connectfour.domain.Game;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowable;
import static tw.connectfour.domain.Game.Result.IN_PROGRESS;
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
}
