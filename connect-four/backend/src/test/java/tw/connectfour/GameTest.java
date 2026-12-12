package tw.connectfour;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import tw.connectfour.domain.Game;

import static org.assertj.core.api.Assertions.assertThat;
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
}
