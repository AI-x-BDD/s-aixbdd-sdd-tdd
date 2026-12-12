package tw.connectfour.service;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.stereotype.Service;
import tw.connectfour.domain.Game;
import tw.connectfour.domain.Participant;

@Service
public class GameService {
    public enum Mode { LOCAL, ROBOT }

    public record GameSnapshot(UUID gameId, Mode mode, Participant[][] board,
            Participant nextParticipant, Integer turnNumber, Game.Result result, Participant winner) {}

    public record MoveResponse(GameSnapshot game, List<Game.Move> moves) {}

    public static final class GameNotFoundException extends RuntimeException {}

    public static final class GameFinishedException extends RuntimeException {}

    public static final class StaleTurnException extends RuntimeException {}

    private record Session(Mode mode, Game game, Instant lastActivity) {}

    private static final Duration IDLE_TIMEOUT = Duration.ofMinutes(30);
    private final Map<UUID, Session> games = new HashMap<>();
    private final Clock clock;

    public GameService(ObjectProvider<Clock> clock) {
        this.clock = clock.getIfAvailable(Clock::systemUTC);
    }

    public synchronized GameSnapshot create(Mode mode) {
        Instant now = clock.instant();
        games.values().removeIf(session -> expired(session, now));
        UUID id = UUID.randomUUID();
        var session = new Session(mode, new Game(), now);
        games.put(id, session);
        return snapshot(id, session);
    }

    public synchronized GameSnapshot get(UUID id) {
        return snapshot(id, find(id));
    }

    public synchronized MoveResponse play(UUID id, int column, int expectedTurn) {
        var session = find(id);
        var state = session.game().snapshot();
        if (state.result() != Game.Result.IN_PROGRESS) {
            throw new GameFinishedException();
        }
        if (!Objects.equals(state.turnNumber(), expectedTurn)) {
            throw new StaleTurnException();
        }
        var move = session.game().play(column);
        games.put(id, new Session(session.mode(), session.game(), clock.instant()));
        return new MoveResponse(snapshot(id, session), List.of(move));
    }

    private Session find(UUID id) {
        var session = games.get(id);
        if (session == null || expired(session, clock.instant())) {
            games.remove(id);
            throw new GameNotFoundException();
        }
        return session;
    }

    private boolean expired(Session session, Instant now) {
        return !now.isBefore(session.lastActivity().plus(IDLE_TIMEOUT));
    }

    private GameSnapshot snapshot(UUID id, Session session) {
        var game = session.game();
        var state = game.snapshot();
        var cells = new Participant[6][7];
        for (int row = 0; row < cells.length; row++) {
            for (int column = 0; column < cells[row].length; column++) {
                cells[row][column] = game.cellAt(row + 1, column + 1);
            }
        }
        return new GameSnapshot(id, session.mode(), cells, state.nextParticipant(),
                state.turnNumber(), state.result(), state.winner());
    }
}
