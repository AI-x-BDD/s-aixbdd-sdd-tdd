# 技術研究與決策紀錄 (Research): 落子手感

**Feature Branch**: `007-connect-four-drop-feedback`  
**Date**: 2026-12-13  
**Spec**: [spec.md](./spec.md)

## 1. 一手一次

- **Decision**: 沿用 App 逐手呈現與 GameBoard。OnlineRoom 統一處理同步與命令回應。先合併快照，再依同局 id、moveCount 增一和 lastMove 判定。重連建立新基準。使用固定提示區。
- **Rationale**: 006 contracts/openapi.yaml 提供上述欄位。onlineRoomSnapshot.js 已過濾過期資料。聊天也可能先帶回新棋盤。
- **Alternatives considered**: 只看 revision 會把聊天當落子。只看 receipt 會漏對手。

## 2. 動畫與聲音

- **Decision**: 使用 [Web Animations](https://developer.mozilla.org/en-US/docs/Web/API/Animation/finished) 完成落下時同步開始碰撞動畫和 [Web Audio](https://developer.mozilla.org/en-US/docs/Web/API/AudioContext/resume) 合成。從玩家操作啟用聲音。用 [GainNode](https://developer.mozilla.org/en-US/docs/Web/API/GainNode) 控制振幅，音效偏好存 localStorage。
- **Rationale**: GameBoard 已使用 animate。固定外框，內層 transform。空欄 240 ms，撞擊 160 ms，最大 5 px、0.4°。底部低頻共鳴，疊子提高頻率。中斷時取消動畫與聲源。瀏覽器未允許播放時跳過。
- **Alternatives considered**: 固定計時器容易在畫面延遲時提早撞擊。錄音檔難以隨高度調整。

## 3. 驗證與隔離

- **Decision**: 依 connect-four/README.md。在 connect-four/backend 執行 `mvn -B -Ponline-tests clean verify` 含 JaCoCo。在 connect-four/frontend 執行 `npm run build`、`node --test test/*.test.js`、`npx playwright test`、`npx playwright test --config playwright.online.config.js`。線上套件先從根目錄執行 `docker compose -f connect-four/compose.online.yml --profile e2e up -d --wait mysql-e2e`。測試用 5192/8192、5194/8194、3309。Vite 代理 /api。
- **Rationale**: 雙頁觀察兩端動畫，取樣輸出波形並記錄畫格。單元測試可控制重複快照。
- **Alternatives considered**: 單頁模擬無法證明對手的實際體驗。
