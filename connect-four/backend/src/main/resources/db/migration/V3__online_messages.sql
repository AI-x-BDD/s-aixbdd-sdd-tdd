CREATE TABLE online_messages (
    room_id CHAR(36) NOT NULL,
    message_number BIGINT NOT NULL,
    sender_member_id CHAR(36) NOT NULL,
    body VARCHAR(100) NOT NULL,
    sent_at DATETIME(6) NOT NULL,
    PRIMARY KEY (room_id, message_number),
    INDEX idx_online_messages_sender (room_id, sender_member_id),
    CONSTRAINT fk_online_messages_room FOREIGN KEY (room_id) REFERENCES online_rooms (id),
    CONSTRAINT fk_online_messages_sender FOREIGN KEY (room_id, sender_member_id)
        REFERENCES online_room_members (room_id, id),
    CONSTRAINT chk_online_messages_body CHECK (REGEXP_LIKE(body, '[^[:space:]]'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;
