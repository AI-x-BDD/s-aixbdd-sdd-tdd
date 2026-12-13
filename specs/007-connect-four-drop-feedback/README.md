# 四子棋落子手感｜試玩與驗證

## 試玩

1. 開啟 [三種模式](http://127.0.0.1:5193/)，選「雙人對戰」。若瀏覽器偏好減少動態，遊戲會直接顯示落點。
2. 連按兩次第 4 欄。第一顆撞底較低沉，第二顆疊子較清脆，滑音也較短。
3. 依序按第 1、7 欄。棋盤應向落子側輕傾，再回到原位。試按右上角「靜音」，再按「開啟音效」。
4. 選「與機器人對戰」，下第 4 欄，觀察自己和機器人的兩次落子。
5. 線上模式用一般視窗與無痕視窗分別建房和加入，同按「準備」。雙方輪流下棋，確認等待提示不推動棋盤。

只有同機和人機時也可用 [5191](http://127.0.0.1:5191/)。兩個網址的音效偏好分開儲存。瀏覽器限制自動播放時，先在頁面操作一次。若服務已停止，依 [啟動說明](../../connect-four/README.md) 開啟線上前後端。勿在相同埠重複啟動。

## 設計與限制

- 空欄落下 240 ms。碰撞後 160 ms 歸位，最大下沉 5 CSS px、傾斜 0.4°。落差比例取平方根，讓接近滿欄時仍看得見輕微回彈。
- 滑音加入低音量的摩擦聲，撞底基頻 245 Hz，疊子 435 Hz。只播滑音和撞擊兩段。重整保留靜音偏好。減少動態時省略滑音。
- 自動量測以 Chromium 的畫格、聲源啟動及輸出波形為準。實體喇叭延遲、震動舒適度與音色喜好留給玩家確認。
- [手機畫面](qa/mobile.png) · [同機勝局](qa/local-win.png) · [人機勝局](qa/robot-win.png) · [驗收紀錄](progress.md) · [代理決定](decisions.md)

## 2026-12-13 技術驗收

命令從對應目錄執行，線上測試先依 [研究 §3](research.md) 啟動獨立的 mysql-e2e。完整程式碼與測試版本見 [進度](progress.md)。

| 目錄 | 命令 | 結果 |
|---|---|---|
| connect-four/frontend | `npm run build` | 成功 |
| connect-four/frontend | `node --test test/*.test.js` | 1 通過 |
| connect-four/frontend | `npx playwright test --fully-parallel --workers 3` | 同機與人機 22 通過 |
| connect-four/frontend | `npx playwright test --config playwright.online.config.js --fully-parallel --workers 4` | 線上 25 通過 |
| connect-four/backend | `mvn -B -Ponline-tests clean verify` | 一般 31、整合 55 通過 |

共 134 項，失敗、錯誤及略過均為零。後端 JaCoCo 行 922/1030，分支 386/500。前端以需求與案例對照，未計算行覆蓋率。詳見 [量測摘要](qa/results.json) 及 [收斂檢查](convergence.md)。

- 兩頁 1280 與 390 px 等待位移均由 38 px 降至 0。長錯誤加重連由 32 px 降至 0。
- 各頁四手均輸出八段音訊。落點首幀與聲源啟動相差約 0.4、0.3 ms。輸出端取樣峰值 0.376。
- 5193 實測按下「開啟音效」時棋子仍在落點上方約 316 px。該手保持安靜，下一手兩段聲音。
