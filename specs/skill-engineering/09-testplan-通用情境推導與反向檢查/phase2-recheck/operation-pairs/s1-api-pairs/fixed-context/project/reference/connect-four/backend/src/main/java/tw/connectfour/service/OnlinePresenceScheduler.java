package tw.connectfour.service;

import java.sql.SQLException;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
@Profile("online")
@EnableScheduling
class OnlinePresenceScheduler {
    private final OnlineRoomService rooms;

    OnlinePresenceScheduler(OnlineRoomService rooms) {
        this.rooms = rooms;
    }

    @Scheduled(fixedDelay = 1000)
    void assessRooms() throws SQLException {
        rooms.assessRooms();
    }
}
