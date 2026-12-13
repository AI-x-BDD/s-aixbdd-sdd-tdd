package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.security.SecureRandom;
import java.time.Duration;
import java.util.Base64;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.context.ConfigurableApplicationContext;

class OnlineRoomHttpIT {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final String ROOMS = "/api/online/rooms";

    private static OnlineTestEnvironment environment;
    private static ConfigurableApplicationContext application;
    private static URI origin;
    private static HttpClient client;

    @BeforeAll
    static void startHttp() {
        environment = new OnlineTestEnvironment();
        application = environment.startHttp();
        origin = URI.create("http://127.0.0.1:" + application.getEnvironment().getProperty("local.server.port"));
        client = HttpClient.newHttpClient();
    }

    @AfterAll
    static void stopHttp() {
        try {
            if (client != null) {
                client.close();
            }
            if (application != null) {
                application.close();
            }
        } finally {
            if (environment != null) {
                environment.close();
            }
        }
    }

    @Test
    @DisplayName("BE-01 建立線上房間")
    void createsOneWaitingRoomWithTheHost() throws Exception {
        // 準備
        String credential = credential();
        UUID operation = UUID.randomUUID();

        // 執行
        var response = post(ROOMS, credential, Map.of("nickname", "小林", "operationId", operation));

        // 驗證
        assertThat(response.statusCode()).isEqualTo(201);
        assertThat(response.headers().firstValue("Cache-Control")).contains("no-store");
        var result = JSON.readTree(response.body());
        var room = result.required("room");
        assertThat(room.required("roomCode").asText()).isNotBlank();
        assertThat(room.required("status").asText()).isEqualTo("waiting");
        assertThat(room.required("game").isNull()).isTrue();
        assertThat(room.required("members").size()).isEqualTo(1);
        assertThat(room.at("/members/0/nickname").asText()).isEqualTo("小林");
        assertThat(room.at("/members/0/assignedSeat").asText()).isEqualTo("a");
        assertThat(room.at("/members/0/id")).isEqualTo(room.required("youMemberId"));
        assertThat(result.at("/receipt/operationId").asText()).isEqualTo(operation.toString());
        assertThat(result.at("/receipt/outcomeCode").asText()).isEqualTo("ROOM_CREATED");
    }

    private static HttpResponse<String> post(String path, String credential, Map<String, Object> body) throws Exception {
        var request = HttpRequest.newBuilder(origin.resolve(path))
                .timeout(Duration.ofSeconds(10))
                .header("Authorization", "Bearer " + credential)
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(JSON.writeValueAsString(body)))
                .build();
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }

    private static String credential() {
        byte[] token = new byte[32];
        RANDOM.nextBytes(token);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(token);
    }
}
