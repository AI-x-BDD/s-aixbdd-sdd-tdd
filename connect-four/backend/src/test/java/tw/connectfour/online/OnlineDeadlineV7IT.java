package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;
import java.util.UUID;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class OnlineDeadlineV7IT extends OnlineV7Fixture {
    @Test
    @DisplayName("BE-26 對手剛到期時合法落子未先完成逾時裁定")
    void rejectedMoveCommitsTimeoutBeforeSync() throws Exception {
        // Arrange
        var m = match(4);
        at(29_000);
        sync(m,m.guest());
        assertThat(seen(m,m.first())).isEqualTo(T0);
        assertThat(seen(m,m.second())).isEqualTo(T0.plusSeconds(29));
        assertThat(read(m).result()).isNull();
        at(30_000);

        // Act
        var response = move(m,m.guest(),2,5,UUID.randomUUID());
        var saved = read(m);

        // Assert
        response.expect(409);
        assertThat(saved.result()).as("第 30 秒落子回應後、同步前的逾時裁定").isEqualTo("timeout");
        assertThat(saved.winner()).isEqualTo(m.second());
        oneMove(m,saved);
        response.reject(409,"GAME_UNAVAILABLE");
        var game = sync(m,m.guest()).required("game");
        assertThat(game.required("turnNumber").isNull()).isTrue();
        assertThat(game.required("currentMemberId").isNull()).isTrue();
    }

    @Test
    @DisplayName("BE-37 逾時與制勝落子讓棋局出現第二終局")
    void deadlinePreventsSeventhMoveWithoutOtherWriters() throws Exception {
        // Arrange
        var m = match(1,2,1,2,1,2);
        var before = read(m);
        at(29_000);
        sync(m,m.host());
        assertThat(read(m).result()).isNull();
        at(30_000);

        // Act
        var reply = move(m,m.host(),7,1,UUID.randomUUID());
        var saved = read(m);

        // Assert
        reply.expect(409);
        assertThat(saved.result()).as("制勝手遭拒時保存的結果").isEqualTo("timeout");
        assertThat(saved.winner()).isEqualTo(m.first());
        assertThat(saved.moves()).isEqualTo(before.moves());
        reply.reject(409,"GAME_UNAVAILABLE");
    }
}
