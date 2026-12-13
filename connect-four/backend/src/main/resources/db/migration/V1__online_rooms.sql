CREATE TABLE online_rooms (
    id CHAR(36) PRIMARY KEY,
    room_code VARCHAR(16) NOT NULL UNIQUE,
    status ENUM('waiting', 'playing', 'paused', 'finished', 'closed') NOT NULL DEFAULT 'waiting',
    revision BIGINT NOT NULL DEFAULT 0,
    created_at DATETIME(6) NOT NULL,
    INDEX idx_online_rooms_status_id (status, id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;

CREATE TABLE online_room_members (
    id CHAR(36) PRIMARY KEY,
    room_id CHAR(36) NOT NULL,
    nickname VARCHAR(255) NOT NULL,
    token_hash BINARY(32) NOT NULL UNIQUE,
    assigned_seat ENUM('a', 'b') NOT NULL,
    active_seat ENUM('a', 'b'),
    ready BOOLEAN NOT NULL DEFAULT FALSE,
    joined_at DATETIME(6) NOT NULL,
    left_at DATETIME(6),
    UNIQUE KEY uq_online_members_room_active_seat (room_id, active_seat),
    UNIQUE KEY uq_online_members_room_id (room_id, id),
    CONSTRAINT fk_online_members_room FOREIGN KEY (room_id) REFERENCES online_rooms (id),
    CONSTRAINT chk_online_members_nickname CHECK (REGEXP_LIKE(nickname, '[^[:space:]]')),
    CONSTRAINT chk_online_members_seat CHECK (
        (left_at IS NULL AND active_seat IS NOT NULL AND active_seat = assigned_seat)
        OR (left_at IS NOT NULL AND active_seat IS NULL AND ready = FALSE)
    )
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;

CREATE TABLE online_operation_receipts (
    actor_token_hash BINARY(32) NOT NULL,
    operation_id CHAR(36) NOT NULL,
    operation_kind ENUM('create_room', 'join_room', 'ready', 'play_move', 'leave_room', 'send_message') NOT NULL,
    request_hash BINARY(32) NOT NULL,
    room_id CHAR(36),
    outcome_code VARCHAR(64) NOT NULL,
    outcome_data JSON,
    recorded_at DATETIME(6) NOT NULL,
    PRIMARY KEY (actor_token_hash, operation_id),
    INDEX idx_online_receipts_room (room_id),
    CONSTRAINT fk_online_receipts_room FOREIGN KEY (room_id) REFERENCES online_rooms (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;

CREATE TABLE online_room_presence (
    member_id CHAR(36) PRIMARY KEY,
    last_seen_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_online_presence_member FOREIGN KEY (member_id) REFERENCES online_room_members (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;
