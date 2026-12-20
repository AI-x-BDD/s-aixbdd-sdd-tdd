package tw.connectfour.online;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.IntSupplier;

import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.boot.test.util.TestPropertyValues;
import org.springframework.context.ConfigurableApplicationContext;
import org.testcontainers.containers.MySQLContainer;

import tw.connectfour.ConnectFourApplication;

public final class OnlineTestEnvironment implements AutoCloseable {
    private static final Instant INITIAL_TIME = Instant.parse("2026-12-13T00:00:00Z");

    private final MySQLContainer<?> database = new MySQLContainer<>("mysql:8.4")
            .withDatabaseName("connect_four_test");
    private final AtomicReference<Instant> currentTime = new AtomicReference<>(INITIAL_TIME);
    private final Clock clock = new TestClock(currentTime, ZoneOffset.UTC);
    private final IntSupplier firstSeat = () -> 0;

    public OnlineTestEnvironment() {
        database.start();
    }

    public Connection connect() throws SQLException {
        return DriverManager.getConnection(database.getJdbcUrl(), database.getUsername(), database.getPassword());
    }

    public void advance(Duration elapsed) {
        currentTime.updateAndGet(instant -> instant.plus(elapsed));
    }

    public ConfigurableApplicationContext startHttp() {
        return new SpringApplicationBuilder(ConnectFourApplication.class)
                .profiles("online")
                .initializers(context -> {
                    // 每次啟動 HTTP 服務都連到這個試驗環境自己的資料庫。
                    TestPropertyValues.of(
                            "server.port=0",
                            "spring.datasource.url=" + database.getJdbcUrl(),
                            "spring.datasource.username=" + database.getUsername(),
                            "spring.datasource.password=" + database.getPassword(),
                            "spring.flyway.url=" + database.getJdbcUrl(),
                            "spring.flyway.user=" + database.getUsername(),
                            "spring.flyway.password=" + database.getPassword()
                    ).applyTo(context);
                    context.getBeanFactory().registerSingleton("onlineTestClock", clock);
                    context.getBeanFactory().registerSingleton("onlineTestFirstSeat", firstSeat);
                })
                .run();
    }

    @Override
    public void close() {
        database.stop();
    }

    private static final class TestClock extends Clock {
        private final AtomicReference<Instant> currentTime;
        private final ZoneId zone;

        TestClock(AtomicReference<Instant> currentTime, ZoneId zone) {
            this.currentTime = currentTime;
            this.zone = zone;
        }

        @Override
        public Instant instant() {
            return currentTime.get();
        }

        @Override
        public ZoneId getZone() {
            return zone;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return new TestClock(currentTime, zone);
        }
    }
}
