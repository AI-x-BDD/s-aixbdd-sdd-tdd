package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import tw.connectfour.persistence.OnlineRoomStore;
import tw.connectfour.persistence.OnlineRoomStore.Seat;

class OnlineRoomStoreIT {
    private static final Instant NOW = Instant.parse("2026-12-13T00:00:00Z");

    @Test
    @DisplayName("DB-01 房間座位容量由資料庫保護")
    void onlyOnePlayerCanOccupyTheSecondSeat() throws Exception {
        try (var environment = new OnlineTestEnvironment(); var application = environment.startHttp()) {
            // 準備
            var store = new OnlineRoomStore(environment::connect);
            UUID room = UUID.randomUUID();
            UUID host = UUID.randomUUID();
            byte[] hostToken = tokenHash("小林");
            byte[] firstToken = tokenHash("小周");
            byte[] secondToken = tokenHash("小張");
            store.createRoom(room, "ABCD12", host, "小林", hostToken, NOW);
            var start = new CyclicBarrier(2);

            // 執行
            boolean first;
            boolean second;
            try (var workers = Executors.newFixedThreadPool(2)) {
                var firstAttempt = workers.submit(() -> {
                    start.await(5, TimeUnit.SECONDS);
                    return store.addMember(room, UUID.randomUUID(), "小周", Seat.B, firstToken, NOW);
                });
                var secondAttempt = workers.submit(() -> {
                    start.await(5, TimeUnit.SECONDS);
                    return store.addMember(room, UUID.randomUUID(), "小張", Seat.B, secondToken, NOW);
                });
                first = firstAttempt.get(10, TimeUnit.SECONDS);
                second = secondAttempt.get(10, TimeUnit.SECONDS);
            }

            // 驗證
            assertThat(List.of(first, second)).containsExactlyInAnyOrder(true, false);
            assertThat(store.members(room)).satisfiesExactly(
                    member -> {
                        assertThat(member.id()).isEqualTo(host);
                        assertThat(member.nickname()).isEqualTo("小林");
                        assertThat(member.seat()).isEqualTo(Seat.A);
                    },
                    member -> {
                        assertThat(member.nickname()).isEqualTo(first ? "小周" : "小張");
                        assertThat(member.seat()).isEqualTo(Seat.B);
                    });
        }
    }

    private static byte[] tokenHash(String text) throws Exception {
        return MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8));
    }
}
