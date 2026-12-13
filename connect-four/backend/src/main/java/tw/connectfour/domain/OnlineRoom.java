package tw.connectfour.domain;

import java.util.UUID;

public final class OnlineRoom {
    public record GameSnapshot(UUID id, String[][] board, UUID firstMemberId, UUID currentMemberId,
            Integer turnNumber, int moveCount, Move lastMove, String result, UUID winnerMemberId) {}

    public record Move(int turnNumber, int columnNumber, int rowNumber, String assignedSeat) {}

    private OnlineRoom() {}

    public static GameSnapshot emptyGame(UUID id, UUID firstMemberId) {
        var initial = new Game().snapshot();
        return new GameSnapshot(id, new String[Board.ROWS][Board.COLUMNS], firstMemberId, firstMemberId,
                initial.turnNumber(), 0, null, null, null);
    }
}
