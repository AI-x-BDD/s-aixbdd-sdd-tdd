package tw.connectfour.online;

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertAll;

import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;

class OnlineRoomV7IT extends OnlineV7Fixture {
    @ParameterizedTest
    @ValueSource(strings={"1","255","256","spaces","0"})
    @DisplayName("BE-05 建房暱稱的長度與內容限制")
    void nickname(String size) throws Exception {
        // Arrange
        at(0);
        String name = size.equals("spaces") ? "   " : "林".repeat(Integer.parseInt(size));
        // Act
        var reply = post(ROOMS,credential(),Map.of("nickname",name,"operationId",UUID.randomUUID()));
        // Assert
        if (size.equals("1") || size.equals("255")) {
            assertThat(reply.expect(201).at("/room/members/0/nickname").asText()).isEqualTo(name);
        } else reply.reject(400,"INVALID_REQUEST");
    }

    @ParameterizedTest
    @ValueSource(ints={0,1,16,17})
    @DisplayName("BE-06 入房碼格式限制")
    void roomCode(int length) throws Exception {
        // Arrange
        var request = Map.<String,Object>of("nickname","小周","roomCode","Z".repeat(length),"operationId",UUID.randomUUID());
        // Act
        var response = post(ROOMS+"/join",credential(),request);
        // Assert
        if (length==0 || length==17) response.reject(400,"INVALID_REQUEST");
        else response.reject(404,"ROOM_NOT_FOUND");
    }

    @Test
    @DisplayName("BE-07 防止準備操作提前或重複開局")
    void newReadyKeyKeepsOriginalGame() throws Exception {
        // Arrange
        var m=match();
        // Act
        var room=command(m,m.guest(),"ready").expect(200).required("room");
        // Assert
        assertThat(room.at("/game/id").asText()).isEqualTo(m.game().toString());
        assertThat(room.at("/game/currentMemberId").asText()).isEqualTo(m.first().toString());
        assertThat(read(m).moves()).isEmpty();
    }

    @Test
    @DisplayName("BE-08 防止同步回傳錯誤座位或可見狀態")
    void credentialsNotInSnapshot() throws Exception {
        // Arrange
        var m = match();
        // Act
        var first = sync(m,m.host());
        var second = sync(m,m.guest());
        // Assert
        assertThat(first.required("youMemberId").asText()).isEqualTo(m.first().toString());
        assertThat(second.required("youMemberId").asText()).isEqualTo(m.second().toString());
        assertThat(first.required("game")).isEqualTo(second.required("game"));
        for (var room : List.of(first,second)) {
            assertThat(room.toString()).doesNotContain(m.host(),m.guest());
            assertThat(room.required("id").asText()).isEqualTo(m.room().toString());
        }
    }

    @ParameterizedTest
    @ValueSource(strings={"6,3,7,4,6,5,7,3,7,7,2,5,2,4,6,2,4,5,2,6","1,4,5,5,3,7,6,3,4,6,4,7,3,4,6,2,4,5"})
    @DisplayName("BE-13 防止合法末手結算為錯誤結果")
    void secondSeatDiagonal(String input) throws Exception {
        // Arrange
        int[] cols=Arrays.stream(input.split(",")).mapToInt(Integer::parseInt).toArray();
        var m=match(Arrays.copyOf(cols,cols.length-1));
        var before=read(m);
        assertThat(before.result()).isNull();
        // Act
        var response=move(m,m.guest(),cols.length,cols[cols.length-1],UUID.randomUUID());
        // Assert
        response.expect(200);
        var after=read(m);
        assertThat(after.result()).isEqualTo("connect_four");
        assertThat(after.winner()).isEqualTo(m.second());
        assertThat(after.moves()).hasSize(cols.length);
        assertThat(after.moves().subList(0,cols.length-1)).isEqualTo(before.moves());
        assertThat(sync(m,m.host()).required("game")).isEqualTo(sync(m,m.guest()).required("game"));
    }

    @Test
    @DisplayName("BE-17 對戰中離房未保存認輸終局")
    void replayResignation() throws Exception {
        // Arrange
        var m = match(4);
        var key = UUID.randomUUID();
        // Act
        var original = command(m,m.guest(),"leave",key).expect(200);
        var replay = command(m,m.guest(),"leave",key).expect(200);
        // Assert
        assertThat(replay.required("receipt")).isEqualTo(original.required("receipt"));
        for (String who : List.of(m.host(),m.guest())) command(m,who,"moves").reject(409,"GAME_UNAVAILABLE");
        var saved = read(m);
        assertThat(saved.result()).isEqualTo("resignation");
        assertThat(saved.winner()).isEqualTo(m.first());
        oneMove(m,saved);
    }

    @ParameterizedTest
    @ValueSource(ints={4999,5000,5001})
    @DisplayName("BE-18 報到在暫離界線轉換錯誤")
    void presenceBoundary(int millis) throws Exception {
        // Arrange
        var m=match(4);
        at(millis);
        // Act
        var room=sync(m,m.host());
        // Assert
        assertThat(room.required("status").asText()).isEqualTo(millis<5000 ? "playing":"paused");
        assertThat(room.at("/members/1/presence").asText()).isEqualTo(millis<5000 ? "online":"temporarily_away");
        assertThat(read(m).result()).isNull();
        oneMove(m,read(m));
    }

    @ParameterizedTest
    @ValueSource(ints={30000,30001})
    @DisplayName("BE-20 到期報到仍可續期")
    void expiredSync(int millis) throws Exception {
        // Arrange
        var m=match(4);
        at(29000);
        sync(m,m.host());
        at(millis);
        // Act
        var room=sync(m,m.guest());
        // Assert
        assertThat(room.at("/members/1/presence").asText()).isEqualTo("timed_out");
        assertThat(seen(m,m.second())).isEqualTo(T0);
        assertThat(room.at("/game/result").asText()).isEqualTo("timeout");
        assertThat(read(m).winner()).isEqualTo(m.first());
        assertThat(sync(m,m.guest()).required("game")).isEqualTo(room.required("game"));
    }

    @ParameterizedTest
    @ValueSource(booleans={true,false})
    @DisplayName("BE-21 同步過早判定雙離線的勝負")
    void staggeredDeadlines(boolean returns) throws Exception {
        // Arrange
        var m=match(4);
        at(1000);
        sync(m,m.host());
        at(30000);
        // Act
        var waiting=sync(m,m.guest());
        at(returns ? 30500 : 31000);
        sync(m,returns ? m.host() : m.guest());
        var saved=read(m);
        // Assert
        assertThat(waiting.required("status").asText()).isEqualTo("paused");
        assertThat(waiting.at("/game/result").isNull()).isTrue();
        assertThat(waiting.at("/game/winnerMemberId").isNull()).isTrue();
        assertThat(saved.result()).isEqualTo(returns ? "timeout":"voided");
        assertThat(saved.winner()).isEqualTo(returns ? m.first():null);
        oneMove(m,saved);
    }

    @ParameterizedTest
    @ValueSource(ints={29999,30000})
    @DisplayName("BE-22 重啟後遺失原席或重設期限")
    void restartAtDeadline(int millis) throws Exception {
        // Arrange
        var m=match(4);
        // 30 秒組讓對手仍在線。原稿 25 秒至 30 秒恰滿暫離門檻。
        at(millis==30000 ? 29000 : 25000);
        sync(m,m.host());
        restart();
        at(millis);
        // Act
        var room=sync(m,m.guest());
        // Assert
        assertThat(room.required("youMemberId").asText()).isEqualTo(m.second().toString());
        oneMove(m,read(m));
        if (millis==29999) {
            assertThat(room.required("status").asText()).isEqualTo("playing");
            assertThat(room.at("/game/currentMemberId").asText()).isEqualTo(m.second().toString());
        } else {
            assertThat(room.at("/game/result").asText()).isEqualTo("timeout");
            assertThat(read(m).winner()).isEqualTo(m.first());
            restart();
            assertThat(sync(m,m.host()).required("game")).isEqualTo(room.required("game"));
        }
    }

    @ParameterizedTest
    @ValueSource(ints={5000,29999})
    @DisplayName("BE-23 對手剛暫離時原合法落子未拒絕")
    void pauseBeforeMove(int millis) throws Exception {
        // Arrange
        var m=match(4);
        at(millis==5000 ? 4000 : 29000);
        sync(m,m.guest());
        at(millis);
        // Act
        var response=command(m,m.guest(),"moves");
        var saved=read(m);
        // Assert
        response.reject(409,"GAME_PAUSED");
        assertThat(saved.result()).isNull();
        oneMove(m,saved);
        assertThat(sync(m,m.guest()).required("status").asText()).isEqualTo("paused");
    }

    @Test
    @DisplayName("BE-24 期限內的當前席落子未計為返回")
    void returningMove() throws Exception {
        // Arrange
        var m=match(4);
        at(29000);
        sync(m,m.host());
        at(29999);
        // Act
        var reply=command(m,m.guest(),"moves");
        // Assert
        var game=reply.expect(200).at("/room/game");
        assertThat(seen(m,m.second())).isEqualTo(T0.plusMillis(29999));
        assertThat(game.at("/board/5/4").asText()).isEqualTo("b");
        assertThat(game.required("turnNumber").asInt()).isEqualTo(3);
        assertThat(game.required("currentMemberId").asText()).isEqualTo(m.first().toString());
        assertThat(read(m).moves()).hasSize(2);
    }

    @Test
    @DisplayName("BE-25 返回被落子資格拒絕一併取消")
    void wrongTurnStillReturns() throws Exception {
        // Arrange
        var m=match(4);
        at(29000);
        sync(m,m.guest());
        at(29999);
        // Act
        var response=command(m,m.host(),"moves");
        // Assert
        response.reject(409,"WRONG_TURN");
        assertThat(seen(m,m.first())).isEqualTo(T0.plusMillis(29999));
        oneMove(m,read(m));
        assertThat(sync(m,m.guest()).required("status").asText()).isEqualTo("playing");
    }

    @ParameterizedTest(name="{0}")
    @CsvSource({"BE-27,29000,29999,resignation","BE-28,29000,30000,timeout","BE-29,1000,30000,timeout"})
    @DisplayName("BE-27 期限內離房未先承認返回、BE-28 對手到期時離房錯判成認輸、BE-29 暫離玩家離房時漏計返回並錯過逾時勝")
    void leaveOrder(String id, int lastSync, int time, String result) throws Exception {
        // Arrange
        var m=match(4);
        at(lastSync);
        sync(m,time==29999 ? m.host() : m.guest());
        at(time);
        // Act
        var response=command(m,m.guest(),"leave");
        var saved=read(m);
        // Assert
        assertThat(saved.result()).as(id).isEqualTo(result);
        assertThat(saved.winner()).isEqualTo(time==29999 ? m.first():m.second());
        assertThat(response.expect(200).at("/receipt/result").asText()).isEqualTo(result);
        assertThat(seen(m,m.second())).isEqualTo(T0.plusMillis(time));
        oneMove(m,saved);
        assertThat(sync(m,m.guest()).at("/game/result").asText()).isEqualTo(result);
    }

    @Test
    @DisplayName("BE-30 離房覆寫已保存的終局")
    void leaveAfterWin() throws Exception {
        // Arrange
        var m=match(1,2,1,2,1,2,1);
        var before=read(m);
        // Act
        var response=command(m,m.guest(),"leave");
        // Assert
        assertThat(response.expect(200).at("/receipt/result").asText()).isEqualTo("connect_four");
        assertThat(read(m)).isEqualTo(before);
        assertThat(before.winner()).isEqualTo(m.first());
    }

    @ParameterizedTest(name="{0} {1} 對手最後在線毫秒={2}")
    @CsvSource({
        "BE-31,moves,29000", "BE-31,moves,1000", "BE-31,moves,0",
        "BE-33,ready,29000", "BE-33,ready,1000", "BE-33,ready,0",
        "BE-44,messages,29000", "BE-44,messages,1000", "BE-44,messages,0"
    })
    @DisplayName("BE-31、BE-33、BE-44 到期者操作遭拒時仍須依對手狀態保存裁定")
    void expiredCommand(String id, String op, int last) throws Exception {
        // Arrange
        var m=match(4);
        if (last!=0) {
            at(last);
            sync(m,m.host());
        }
        var before=read(m);
        assertThat(before.result()).isNull();
        at(30000);

        // Act
        var key=UUID.randomUUID();
        var reply=command(m,m.guest(),op,key);
        var saved=read(m);
        var status=store.savedRoomStatus(m.room()).orElseThrow();
        var messages=store.messages(m.room());
        var lastSeen=seen(m,m.second());

        // Assert
        System.out.printf("%s op=%s other=%d status=%d result=%s winner=%s messages=%d lastSeen=%s%n",
                id,op,last,reply.status(),saved.result(),saved.winner(),messages.size(),lastSeen);
        assertAll(id+" "+op+" 對手最後在線 "+last,
            () -> assertThat(reply.status()).as("到期命令必須明確拒絕").isBetween(400,499),
            () -> assertThat(status).isEqualTo(last == 1000 ? "paused" : "finished"),
            () -> assertThat(messages).as("到期不得新增訊息").isEmpty(),
            () -> assertThat(saved.result()).isEqualTo(last==0 ? "voided" : last==1000 ? null : "timeout"),
            () -> assertThat(saved.winner()).isEqualTo(last==29000 ? m.first():null),
            () -> assertThat(lastSeen).isEqualTo(T0),
            () -> oneMove(m,saved));
        if (!op.equals("moves")) reply.reject(404, "ROOM_NOT_FOUND");
        var repeated = command(m, m.guest(), op, key);
        assertThat(repeated).as("同鍵重送保留拒絕").isEqualTo(reply);
        assertThat(read(m)).isEqualTo(saved);
        assertThat(store.messages(m.room())).isEmpty();
        assertThat(seen(m,m.second())).isEqualTo(T0);
    }

    @ParameterizedTest
    @ValueSource(strings={"ready", "messages"})
    @DisplayName("BE-33、BE-44 到期後重送已完成的操作只回放原收據")
    void replayAfterExpiry(String op) throws Exception {
        // Arrange
        var m = match(4);
        var key = UUID.randomUUID();
        var original = command(m, m.guest(), op, key).expect(200).required("receipt");
        var messages = store.messages(m.room());
        at(29000);
        sync(m, m.host());
        at(30000);

        // Act
        var replay = command(m, m.guest(), op, key);
        var saved = read(m);

        // Assert
        assertThat(replay.expect(200).required("receipt")).isEqualTo(original);
        assertThat(saved.result()).isEqualTo("timeout");
        assertThat(saved.winner()).isEqualTo(m.first());
        assertThat(seen(m, m.second())).isEqualTo(T0);
        assertThat(store.messages(m.room())).isEqualTo(messages);
        oneMove(m, saved);
        command(m, m.guest(), op).reject(404, "ROOM_NOT_FOUND");
        assertThat(store.messages(m.room())).isEqualTo(messages);
        assertThat(read(m)).isEqualTo(saved);
    }

    @ParameterizedTest(name="BE-32 對手最後在線毫秒={0}")
    @ValueSource(ints={29000, 1000, 0})
    @DisplayName("BE-32 到期者離房等待裁定並重送原終局收據")
    void leaveAfterExpiry(int last) throws Exception {
        // Arrange
        var m = match(4);
        if (last != 0) {
            at(last);
            sync(m, m.host());
        }
        assertThat(read(m).result()).isNull();
        assertThat(seen(m, m.second())).isEqualTo(T0);
        var key = UUID.randomUUID();
        at(30000);

        // Act
        Reply reply;
        if (last == 1000) {
            try (var worker = Executors.newSingleThreadExecutor()) {
                var pending = worker.submit(() -> command(m, m.guest(), "leave", key));
                try {
                    awaitPendingLeave(m, pending);
                } finally {
                    // t=1 最後報到的另一席在 t=31 才到期。
                    at(31000);
                }
                reply = pending.get(5, TimeUnit.SECONDS);
            }
        } else {
            reply = command(m, m.guest(), "leave", key);
        }
        var saved = read(m);

        // Assert
        var receipt = reply.expect(200).required("receipt");
        assertThat(receipt.required("outcomeCode").asText()).isEqualTo("GAME_FINISHED");
        assertThat(receipt.required("operationId").asText()).isEqualTo(key.toString());
        assertThat(receipt.required("gameId").asText()).isEqualTo(m.game().toString());
        assertThat(saved.result()).isEqualTo(last == 29000 ? "timeout" : "voided");
        assertThat(receipt.required("result").asText()).isEqualTo(saved.result());
        assertThat(saved.winner()).isEqualTo(last == 29000 ? m.first() : null);
        assertThat(receipt.path("winnerMemberId").asText(null))
                .isEqualTo(last == 29000 ? m.first().toString() : null);
        assertThat(seen(m, m.second())).isEqualTo(T0);
        oneMove(m, saved);
        assertThat(command(m, m.guest(), "leave", key).expect(200).required("receipt")).isEqualTo(receipt);
    }

    private void awaitPendingLeave(Match m, Future<Reply> pending) throws Exception {
        // 等到房間交易確實已將狀態從 playing 改為 paused，避免在請求進入前推進時鐘。
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
        while (!store.savedRoomStatus(m.room()).orElseThrow().equals("paused")) {
            if (pending.isDone() || System.nanoTime() >= deadline) {
                Assertions.fail("到期離房應先進入等待狀態");
            }
            Thread.sleep(10);
        }
        Assertions.assertThrows(TimeoutException.class, () -> pending.get(500, TimeUnit.MILLISECONDS));
        assertThat(read(m).result()).isNull();
    }

    @ParameterizedTest(name="{0} {1} 對手最後在線毫秒={2}")
    @CsvSource({
        "BE-34,ready,29000", "BE-34,ready,1000", "BE-34,ready,0",
        "BE-43,messages,29000", "BE-43,messages,1000", "BE-43,messages,0"
    })
    @DisplayName("BE-34、BE-43 期限內再次準備或發訊先承認返回")
    void returningCommand(String id, String op, int other) throws Exception {
        // Arrange
        var m=match(4);
        at(other==0 ? 1000 : other);
        sync(m,other==0 ? m.guest():m.host());
        long time=other==0 ? 30000:29999;
        at(time);
        // Act
        var response=command(m,m.guest(),op);
        var saved=read(m);
        // Assert
        var room=response.expect(200).required("room");
        assertThat(room.at("/members/1/presence").asText()).as(id).isEqualTo("online");
        assertThat(seen(m,m.second())).isEqualTo(T0.plusMillis(time));
        assertThat(room.required("status").asText()).isEqualTo(other==0 ? "finished" : other==1000 ? "paused":"playing");
        assertThat(saved.result()).isEqualTo(other==0 ? "timeout":null);
        assertThat(saved.winner()).isEqualTo(other==0 ? m.second():null);
        oneMove(m,saved);
        if (op.equals("messages")) assertThat(store.messages(m.room())).extracting(x -> x.body()).containsExactly("好棋");
    }

    @ParameterizedTest(name="{0} {1}")
    @CsvSource({"BE-35,ready","BE-45,messages"})
    @DisplayName("BE-35、BE-45 在線者再次準備或發訊時保存本人逾時勝")
    void onlineCommand(String id, String op) throws Exception {
        // Arrange
        var m=match(4);
        at(29000);
        sync(m,m.guest());
        assertThat(read(m).result()).isNull();
        at(30000);
        // Act
        var response=command(m,m.guest(),op);
        var saved=read(m);
        // Assert
        assertThat(saved.result()).as(id+" "+op+" 同步前的裁定").isEqualTo("timeout");
        assertThat(saved.winner()).isEqualTo(m.second());
        oneMove(m,saved);
        var room=response.expect(200).required("room");
        assertThat(room.required("status").asText()).isEqualTo("finished");
        assertThat(room.at("/game/id").asText()).isEqualTo(m.game().toString());
        assertThat(room.at("/game/result").asText()).isEqualTo("timeout");
        assertThat(room.at("/game/winnerMemberId").asText()).isEqualTo(m.second().toString());
        if (op.equals("messages")) {
            assertThat(room.required("messages")).hasSize(1);
            assertThat(store.messages(m.room())).extracting(x -> x.body()).containsExactly("好棋");
        }
    }

    @ParameterizedTest(name="{0} {1}")
    @CsvSource({"BE-38,ready","BE-46,messages"})
    @DisplayName("BE-38、BE-46 返回後跨過舊期限不應逾時")
    void crossOldDeadline(String id, String op) throws Exception {
        // Arrange
        var m=match(4);
        at(29000);
        sync(m,m.host());
        at(29999);
        // Act
        var command=command(m,m.guest(),op);
        var lastSeen=seen(m,m.second());
        at(30001);
        var room=sync(m,m.guest());
        // Assert
        command.expect(200);
        assertThat(lastSeen).as(id).isEqualTo(T0.plusMillis(29999));
        assertThat(room.required("status").asText()).isEqualTo("playing");
        assertThat(room.at("/members/1/presence").asText()).isEqualTo("online");
        assertThat(room.at("/game/currentMemberId").asText()).isEqualTo(m.second().toString());
        assertThat(read(m).result()).isNull();
        oneMove(m,read(m));
    }

    private Reply message(Match m, String sender, UUID key, String body) throws Exception {
        return post(m.path("messages"),sender,Map.of("operationId",key,"body",body));
    }

    @Test
    @DisplayName("BE-39 未輪到的原席無法合法聊天")
    void orderedText() throws Exception {
        // Arrange
        var m=match(4);
        var texts=List.of("<b>你好</b>","好棋","棋".repeat(100));
        // Act
        for (int i=0; i<texts.size(); i++) {
            var response=message(m,i==1 ? m.guest():m.host(),UUID.randomUUID(),texts.get(i));
            assertThat(response.expect(200).at("/receipt/outcomeCode").asText()).isEqualTo("MESSAGE_SENT");
        }
        // Assert
        var all=store.messages(m.room());
        assertThat(all).extracting(x -> x.body()).containsExactlyElementsOf(texts);
        assertThat(all).extracting(x -> x.nickname()).containsExactly("小林","小周","小林");
        assertThat(all).extracting(x -> x.messageNumber()).doesNotHaveDuplicates().isSorted();
        assertThat(sync(m,m.host()).required("messages")).isEqualTo(sync(m,m.guest()).required("messages"));
        oneMove(m,read(m));
    }

    @ParameterizedTest
    @ValueSource(ints={3,101})
    @DisplayName("BE-41 無效文字仍進入聊天紀錄")
    void rejectWithoutClearing(int length) throws Exception {
        // Arrange
        var m=match(4);
        message(m,m.host(),UUID.randomUUID(),"房內訊息").expect(200);
        // Act
        var reply=message(m,m.guest(),UUID.randomUUID(),length==3 ? "   ":"棋".repeat(101));
        // Assert
        reply.reject(400,"INVALID_MESSAGE");
        assertThat(store.messages(m.room())).extracting(x -> x.body()).containsExactly("房內訊息");
        oneMove(m,read(m));
    }

    @Test
    @DisplayName("BE-42 發訊失去回應或重啟後重送造成重複訊息")
    void replayAfterRestart() throws Exception {
        // Arrange
        var m=match(4);
        var op=UUID.randomUUID();
        var first=message(m,m.host(),op,"你好").expect(200);
        restart();
        // Act
        var repeat=message(m,m.host(),op,"你好");
        var changed=message(m,m.host(),op,"改文");
        // Assert
        assertThat(repeat.expect(200).required("receipt")).isEqualTo(first.required("receipt"));
        changed.reject(409,"OPERATION_MISMATCH");
        assertThat(store.messages(m.room())).extracting(x -> x.body()).containsExactly("你好");
        oneMove(m,read(m));
    }

    @Test
    @DisplayName("BE-47 同時發訊的房內順序一致")
    void concurrentMessages() throws Exception {
        // Arrange
        var m=match(4);
        var start=new CyclicBarrier(2);
        var values=List.of("先看第4欄","我看第5欄");
        // Act
        try (var workers=Executors.newFixedThreadPool(2)) {
            var futures=new ArrayList<Future<Reply>>();
            for (int index=0;index<2;index++) {
                int i=index;
                futures.add(workers.submit(() -> {
                    start.await(5,TimeUnit.SECONDS);
                    return message(m,i==0 ? m.host():m.guest(),UUID.randomUUID(),values.get(i));
                }));
            }
            var a=futures.get(0).get(15,TimeUnit.SECONDS);
            var b=futures.get(1).get(15,TimeUnit.SECONDS);
            // Assert
            var saved=store.messages(m.room());
            assertThat(saved).hasSize(2);
            assertThat(saved).extracting(x -> x.messageNumber()).doesNotHaveDuplicates().isSorted();
            for (int i=0;i<2;i++) {
                long number=(i==0 ? a:b).expect(200).at("/receipt/messageNumber").asLong();
                var row=saved.stream().filter(x -> x.messageNumber()==number).findFirst().orElseThrow();
                assertThat(row.senderMemberId()).isEqualTo(i==0 ? m.first():m.second());
                assertThat(row.body()).isEqualTo(values.get(i));
            }
            assertThat(sync(m,m.host()).required("messages")).isEqualTo(sync(m,m.guest()).required("messages"));
            oneMove(m,read(m));
        }
    }
}
