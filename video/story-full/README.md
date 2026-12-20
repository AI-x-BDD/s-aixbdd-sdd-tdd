# 道館四故事版｜AI 多想到的一步

[播放 126 秒完整版](https://youtu.be/hGOc1H6A2a4) · [旁白稿](lines.txt) · [字幕與音訊時碼](timing.json)

| 起點 | 內容 | 依據 |
| --- | --- | --- |
| 00:00 | 致勝落子實拍、完整回歸 220 項 | [前端 72、後端 148](../../docs/挑戰4/第三題-計畫對照/改善點.md) |
| 00:10 | 從規格到任務，以斜向連線示範先寫測試 | [勝方亮圈開發紀錄](../../specs/008-connect-four-finale/progress.md) |
| 00:27 | 小明斷線滿 30 秒未重連，小華仍在線，依[重連規則](../../specs/006-connect-four-online-pvp/spec.md#L67)判小華獲勝。重現期限剛到時的第二手 | [測試操作與首讀](../../specs/skill-engineering/10-testplan-候選情境表/game/blind/ScenarioContract.java#L20) |
| 00:56 | 原計畫漏列，測試實作時才補上 | [原始落差](../../specs/skill-engineering/09-testplan-通用情境推導與反向檢查/rca-report.md#L33) |
| 01:11 | v7 候選情境、提問、觀測時機與案例去向 | [客製化說明](../../docs/挑戰4/第三題-客製化說明.md) |
| 01:37 | 同題跨批比較、歷史版本測試 | [提問與固定回應](../../specs/skill-engineering/10-testplan-候選情境表/stage2/evaluation-report.md#L47)、[前置調整](../../specs/skill-engineering/10-testplan-候選情境表/game/run/fixture.diff) |
| 01:54 | 修正版拒絕落子，保存小華獲勝的結果 | [歷史測試結果](../../docs/挑戰4/第三題-客製化說明.md#L21) |

實拍片頭取自舊宣傳片的原始錄影。斷線情境以空棋盤加動畫重現歷史測試，時間經壓縮。220 項是後來的回歸結果。提問 5/5 只代表這一題的提問表現。

## 在製作電腦重製

使用 Node.js、npm、Python 3、uv、FFmpeg、HyperFrames 0.10.55 和 GSAP 3.15.1。由專案根目錄執行下列指令。腳本沿用相鄰的 story-preview 版面、原始錄影及配樂目錄 ~/Movies/Connect-Four/production，另從本機讀取 ElevenLabs 旁白 narration.mp3 和同目錄的 reconnect.mp3。音訊與影片未納入版控。

```sh
bash video/story-full/build.sh "$PWD/video/.private/story-full/narration.mp3"
```

腳本會在終端機印出的暫存目錄產生 story.mp4。音訊時碼只適用這次採用的旁白。若更換音檔，請重新標定 timing.json 和 story.js。
