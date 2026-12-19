package tw.connectfour.online;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

// 只選 BE-31 的三組輸入。驗證方法與環境都來自正式測試檔。
class ExpiredMovesOnlyIT {
    @ParameterizedTest
    @ValueSource(ints={29000,1000,0})
    void selectExpiredMove(int last) throws Exception {
        var test = new OnlineRoomV7IT();
        try {
            test.start();
            test.expiredCommand("BE-31","moves",last);
        } finally {
            test.stop();
        }
    }
}
