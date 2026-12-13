package tw.connectfour.persistence;

import java.sql.Connection;
import java.sql.SQLException;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

public final class OnlineRoomStore {
    @FunctionalInterface
    public interface Connections {
        Connection open() throws SQLException;
    }

    public enum Seat {
        A, B
    }

    public record Member(UUID id, String nickname, Seat seat, boolean ready) {}

    public OnlineRoomStore(Connections connections) {}

    public void createRoom(UUID roomId, String roomCode, UUID hostId, String nickname,
            byte[] tokenHash, Instant now) {
        throw new UnsupportedOperationException();
    }

    public boolean addMember(UUID roomId, UUID memberId, String nickname, Seat seat,
            byte[] tokenHash, Instant now) {
        throw new UnsupportedOperationException();
    }

    public List<Member> members(UUID roomId) {
        throw new UnsupportedOperationException();
    }
}
