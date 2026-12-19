package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.net.http.*;
import java.security.SecureRandom;
import java.time.*;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.*;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.scheduling.concurrent.ThreadPoolTaskScheduler;
import tw.connectfour.persistence.OnlineRoomStore;

/** 每一組在自己的新房操作，固定首席先手，不讓排程代替受測命令更新狀態。 */
@TestInstance(TestInstance.Lifecycle.PER_CLASS)
abstract class OnlineV7Fixture {
    static final Instant T0 = Instant.parse("2026-12-19T00:00:00Z");
    static final String ROOMS = "/api/online/rooms";
    private final SecureRandom random = new SecureRandom();
    private final ObjectMapper json = new ObjectMapper();
    private OnlineTestEnvironment environment;
    private ConfigurableApplicationContext app;
    private HttpClient http;
    private URI base;
    OnlineRoomStore store;

    @BeforeAll void start() throws Exception {
        environment = new OnlineTestEnvironment();
        store = new OnlineRoomStore(environment::connect);
        http = HttpClient.newHttpClient();
        restart();
    }

    void restart() throws Exception {
        if (app != null) app.close();
        app = environment.startHttp();
        var pool = app.getBean(ThreadPoolTaskScheduler.class).getScheduledThreadPoolExecutor();
        pool.shutdownNow();
        assertThat(pool.awaitTermination(10, TimeUnit.SECONDS)).as("房間排程已終止").isTrue();
        base = URI.create("http://127.0.0.1:" + app.getEnvironment().getProperty("local.server.port"));
        System.out.println("v7 scheduler terminated before requests: " + pool.isTerminated());
    }

    @AfterAll void stop() {
        if (http != null) http.close();
        if (app != null) app.close();
        if (environment != null) environment.close();
    }

    void at(long millis) {
        environment.advance(Duration.between(app.getBean(Clock.class).instant(), T0.plusMillis(millis)));
    }

    String credential() {
        byte[] bytes = new byte[32];
        random.nextBytes(bytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }

    record Reply(int status, JsonNode body) {
        JsonNode expect(int expected) {
            assertThat(status).as("HTTP %s", body.path("code").asText()).isEqualTo(expected);
            return body;
        }
        void reject(int status, String code) {
            assertThat(expect(status).path("code").asText()).isEqualTo(code);
            assertThat(body.hasNonNull("room")).isFalse();
        }
    }

    Reply post(String path, String token, Map<String, Object> input) throws Exception {
        var request = HttpRequest.newBuilder(base.resolve(path)).timeout(Duration.ofSeconds(45))
                .header("Authorization", "Bearer " + token).header("Content-Type", "application/json")
                .POST(input.isEmpty() ? HttpRequest.BodyPublishers.noBody()
                        : HttpRequest.BodyPublishers.ofString(json.writeValueAsString(input))).build();
        var reply = http.send(request, HttpResponse.BodyHandlers.ofString());
        return new Reply(reply.statusCode(), json.readTree(reply.body()));
    }

    record Match(UUID room, UUID game, UUID first, UUID second, String host, String guest) {
        String path(String op) { return ROOMS + "/" + room + "/" + op; }
    }

    Reply move(Match m, String who, int turn, int col, UUID key) throws Exception {
        return post(m.path("moves"), who, Map.of("gameId",m.game(),"operationId",key,
                "expectedTurnNumber",turn,"columnNumber",col));
    }

    JsonNode sync(Match m, String who) throws Exception {
        return post(m.path("sync"),who,Map.of()).expect(200);
    }

    Reply command(Match m, String who, String action) throws Exception {
        return command(m,who,action,UUID.randomUUID());
    }

    Reply command(Match m, String who, String action, UUID key) throws Exception {
        return switch (action) {
            case "moves" -> move(m,who,2,5,key);
            case "messages" -> post(m.path(action),who,Map.of("operationId",key,"body","好棋"));
            default -> post(m.path(action),who,Map.of("operationId",key));
        };
    }

    Match match(int... columns) throws Exception {
        at(0);
        var host = credential();
        var guest = credential();
        var room = post(ROOMS,host,Map.of("operationId",UUID.randomUUID(),"nickname","小林"))
                .expect(201).required("room");
        var joined = post(ROOMS+"/join",guest,Map.of("operationId",UUID.randomUUID(),"nickname","小周",
                "roomCode",room.required("roomCode").asText())).expect(200).required("room");
        UUID id = UUID.fromString(room.required("id").asText());
        String ready = ROOMS + "/" + id + "/ready";
        post(ready,host,Map.of("operationId",UUID.randomUUID())).expect(200);
        JsonNode opening = post(ready,guest,Map.of("operationId",UUID.randomUUID())).expect(200);
        var m = new Match(id,UUID.fromString(opening.at("/room/game/id").asText()),
                UUID.fromString(room.required("youMemberId").asText()),
                UUID.fromString(joined.required("youMemberId").asText()),host,guest);
        assertThat(opening.at("/room/game/currentMemberId").asText()).isEqualTo(m.first().toString());
        for (int i=0; i<columns.length; i++)
            move(m,i%2==0 ? host : guest,i+1,columns[i],UUID.randomUUID()).expect(200);
        return m;
    }

    Instant seen(Match m, UUID id) throws Exception {
        return store.members(m.room()).stream().filter(member -> member.id().equals(id))
                .findFirst().orElseThrow().lastSeenAt();
    }

    OnlineRoomStore.SavedGame read(Match m) throws Exception {
        var game = store.savedGame(m.room()).orElseThrow();
        assertThat(game.id()).isEqualTo(m.game());
        return game;
    }

    void oneMove(Match m, OnlineRoomStore.SavedGame game) {
        assertThat(game.moves()).containsExactly(new OnlineRoomStore.Move(m.game(),1,4));
        assertThat(game.firstMemberId()).isEqualTo(m.first());
    }
}
