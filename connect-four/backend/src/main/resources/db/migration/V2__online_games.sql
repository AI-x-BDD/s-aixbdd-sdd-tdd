CREATE TABLE online_games (
    id CHAR(36) PRIMARY KEY,
    room_id CHAR(36) NOT NULL UNIQUE,
    first_member_id CHAR(36) NOT NULL,
    winner_member_id CHAR(36),
    result ENUM('connect_four', 'draw', 'resignation', 'timeout', 'voided'),
    started_at DATETIME(6) NOT NULL,
    ended_at DATETIME(6),
    CONSTRAINT fk_online_games_room FOREIGN KEY (room_id) REFERENCES online_rooms (id),
    CONSTRAINT fk_online_games_first FOREIGN KEY (room_id, first_member_id)
        REFERENCES online_room_members (room_id, id),
    CONSTRAINT fk_online_games_winner FOREIGN KEY (room_id, winner_member_id)
        REFERENCES online_room_members (room_id, id),
    CONSTRAINT chk_online_games_winner CHECK (
        (result IS NULL AND winner_member_id IS NULL)
        OR (result IN ('draw', 'voided') AND winner_member_id IS NULL)
        OR (result IS NOT NULL AND result IN ('connect_four', 'resignation', 'timeout') AND winner_member_id IS NOT NULL)
    ),
    CONSTRAINT chk_online_games_end CHECK ((result IS NULL) = (ended_at IS NULL))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;

CREATE TABLE online_moves (
    game_id CHAR(36) NOT NULL,
    turn_number TINYINT NOT NULL CHECK (turn_number BETWEEN 1 AND 42),
    column_number TINYINT NOT NULL CHECK (column_number BETWEEN 1 AND 7),
    PRIMARY KEY (game_id, turn_number),
    CONSTRAINT fk_online_moves_game FOREIGN KEY (game_id) REFERENCES online_games (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;
