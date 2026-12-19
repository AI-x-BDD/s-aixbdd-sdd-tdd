package tw.connectfour.online;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.net.http.*;
import java.security.SecureRandom;
import java.time.*;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.scheduling.concurrent.ThreadPoolTaskScheduler;
import tw.connectfour.persistence.OnlineRoomStore;

public class GameScenarioIT extends ScenarioContract {
    @Override protected Environment openIsolatedEnvironment(Instant initialTime) throws Exception {
        return new HttpEnvironment(initialTime);
    }

    static final class HttpEnvironment implements Environment {
        final OnlineTestEnvironment db = new OnlineTestEnvironment();
        final ConfigurableApplicationContext app = db.startHttp();
        final OnlineRoomStore store = new OnlineRoomStore(db::connect);
        final URI rooms = URI.create("http://127.0.0.1:" + app.getEnvironment().getProperty("local.server.port")
                + "/api/online/rooms");
        final ObjectMapper json = new ObjectMapper();
        final HttpClient http = HttpClient.newHttpClient();
        final SecureRandom random = new SecureRandom();
        Instant now;

        HttpEnvironment(Instant t) throws Exception {
            // 在建立第一間房之前停止排程，等正在執行的任務結束。
            var executor = app.getBean(ThreadPoolTaskScheduler.class).getScheduledThreadPoolExecutor();
            executor.shutdownNow();
            if (!executor.awaitTermination(10, TimeUnit.SECONDS)) throw new IllegalStateException("scheduler active");
            now = app.getBean(Clock.class).instant();
            if (!now.equals(t)) throw new IllegalStateException("unexpected clock");
            System.out.println("SCHEDULER terminated=" + executor.isTerminated() + " before fixture");
        }
        public void setTime(Instant t) {
            db.advance(Duration.between(now, t));
            now = t;
        }
        record Result(int status, JsonNode data) {}
        Result request(String path, String credential, Map<String,Object> body) throws Exception {
            var request = HttpRequest.newBuilder(URI.create(rooms + path)).timeout(Duration.ofSeconds(15))
                    .header("Authorization","Bearer " + credential).header("Content-Type","application/json");
            if (body == null) request.GET();
            else request.POST(HttpRequest.BodyPublishers.ofString(json.writeValueAsString(body)));
            var raw = http.send(request.build(),HttpResponse.BodyHandlers.ofString());
            var node = json.readTree(raw.body());
            System.out.printf("HTTP %s %s status=%d code=%s%n", now, path, raw.statusCode(), node.path("code").asText("-"));
            return new Result(raw.statusCode(), node);
        }
        UUID uuid(JsonNode node) { return node.isTextual() ? UUID.fromString(node.asText()) : null; }
        Admission admission(String path, Map<String,Object> body) throws Exception {
            byte[] bytes = new byte[32];
            random.nextBytes(bytes);
            String token = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
            var r = request(path,token,body);
            var room = r.data().path("room");
            return new Admission(r.status(),uuid(room.path("id")),room.path("roomCode").asText(),
                    new Seat(uuid(room.path("youMemberId")),token));
        }
        public Admission createRoom(UUID op,String nickname) throws Exception {
            return admission("",Map.of("operationId",op,"nickname",nickname));
        }
        public Admission joinRoom(UUID op,String code,String nickname) throws Exception {
            return admission("/join",Map.of("operationId",op,"roomCode",code,"nickname",nickname));
        }
        Reply reply(Result response) {
            var data = response.data();
            var game = data.has("room") ? data.at("/room/game") : data.path("game");
            return new Reply(response.status(),data.path("code").asText(null),data.path("message").asText(null),
                    game.isObject() ? new GameView(uuid(game.path("id")),game.path("moveCount").asInt(),
                            uuid(game.path("currentMemberId"))) : null);
        }
        public Reply markReady(UUID room,String token,UUID op) throws Exception {
            return reply(request("/"+room+"/ready",token,Map.of("operationId",op)));
        }
        public Reply playMove(UUID room,String token,UUID op,UUID game,int turn,int column) throws Exception {
            return reply(request("/"+room+"/moves",token,Map.of("operationId",op,"gameId",game,
                    "expectedTurnNumber",turn,"columnNumber",column)));
        }
        public Reply syncRoom(UUID room,String token) throws Exception {
            return reply(request("/"+room+"/sync",token,Map.of()));
        }
        public Reply sendMessage(UUID room,String token,UUID op,String text) throws Exception {
            return reply(request("/"+room+"/messages",token,Map.of("operationId",op,"messageText",text)));
        }
        public MessageList listMessages(UUID room,String token) throws Exception {
            var response = request("/"+room+"/messages",token,null);
            var messages = new ArrayList<Message>();
            for (var m : response.data().path("messages")) messages.add(new Message(m.path("sequenceNumber").asLong(),
                    uuid(m.path("senderMemberId")),m.path("senderNickname").asText(),m.path("messageText").asText()));
            return new MessageList(response.status(),messages);
        }
        public SavedRoom readCommittedRoom(UUID room,UUID game) throws Exception {
            var s = store.savedGame(room).orElseThrow();
            var moves = store.moves(game).stream().map(m -> new Move(m.turn(),m.column())).toList();
            var members = store.members(room).stream().map(m -> new Member(m.id(),m.lastSeenAt())).toList();
            System.out.printf("READ %s result=%s winner=%s moves=%s members=%s%n",now,s.result(),s.winner(),moves,members);
            return new SavedRoom(new SavedGame(s.id(),s.firstMemberId(),s.result(),s.winner()),moves,members);
        }
        public void close() {
            http.close();
            app.close();
            db.close();
        }
    }
}
