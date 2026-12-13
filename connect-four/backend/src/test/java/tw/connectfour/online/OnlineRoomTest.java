package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import tw.connectfour.domain.OnlineRoom;

class OnlineRoomTest {
    private static final Instant START = Instant.parse("2026-12-13T00:00:00Z");
    private final OnlineRoom.Side host = new OnlineRoom.Side(UUID.randomUUID(), "a");
    private final OnlineRoom.Side guest = new OnlineRoom.Side(UUID.randomUUID(), "b");
    private final UUID gameId = UUID.randomUUID();

    private OnlineRoom emptyGame() {
        return new OnlineRoom(gameId, host, guest, List.of());
    }

    @Test
    @DisplayName("DO-01 線上房間用可控制時鐘判定暫離")
    void pauseStartsAtFiveSeconds() throws Exception {
        // Arrange 準備測試情境
        var before = emptyGame();
        var boundary = emptyGame();

        // Act 執行操作
        var playing = before.evaluate(START.plusMillis(4999), START, START.plusMillis(4999));
        var paused = boundary.evaluate(START.plusSeconds(5), START, START.plusSeconds(5));

        // Assert 驗證結果
        assertThat(playing.status()).isEqualTo("playing");
        assertThat(paused.status()).isEqualTo("paused");
        for (var state : List.of(playing, paused)) {
            assertThat(state.game().result()).isNull();
            assertThat(state.game().turnNumber()).isEqualTo(1);
            assertThat(state.game().board()).isDeepEqualTo(new String[6][7]);
        }
    }

    @Test
    @DisplayName("DO-02 線上房間用可控制時鐘裁定雙方逾時")
    void lateCheckInCannotWin() throws Exception {
        // Arrange 準備測試情境
        var room = emptyGame();

        // Act 執行操作
        var state = room.checkIn(host.id(), START, START, START.plusSeconds(30));

        // Assert 驗證結果
        assertThat(state.game().result()).isEqualTo("voided");
        assertThat(state.game().winnerMemberId()).isNull();
        assertThat(state.game().moveCount()).isZero();
        assertThat(state.game().board()).isDeepEqualTo(new String[6][7]);
    }
}
