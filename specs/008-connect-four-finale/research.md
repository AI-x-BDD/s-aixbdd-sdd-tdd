# 技術研究與決策紀錄 (Research): 終局提醒

**Feature Branch**: `008-connect-four-finale`
**Date**: 2026-12-13
**Spec**: [spec.md](./spec.md)

## 1. 終局與呈現

- **Decision**: App 及 OnlineRoom 共用 Vue 浮卡。父元件在確認新結果且落子已停穩時呼叫。用遊戲結果決定勝方，掃描四方向連續棋子集合只供標記。線上以會員 id 判斷，保留既有結果區及操作。
- **Rationale**: 005 FR-008、006 FR-006、008 FR-001～005。Vue [defineExpose](https://vuejs.org/api/sfc-script-setup.html#defineexpose) 提供顯式操作，[onUnmounted](https://vuejs.org/api/composition-api-lifecycle.html#onunmounted) 清理計時與鍵盤監聽。只有線上狀態轉入終局時提醒。初次還原已結束房間不播放。
- **Alternatives considered**: modal 會截斷聊天與再玩。以每次輪詢直接觸發會重播。

## 2. 風格與音訊

- **Decision**: 米白圓角浮卡配自繪獎盃、放射線和金色連線圈。保留勝方粗框。沿用 dropAudio.js 的 Web Audio 波形合成，短旋律合成一段，依視角選上行或柔和收尾。靜音、減少動態獨立處理。
- **Rationale**: [Chatzam 的四子棋](https://chatzam.com/en/four-in-a-row) 用圓圈和脈動指出連線。採用圈選概念，配合既有桌遊配色。依 007 的播放與關閉生命週期，無需新增檔案下載。
- **Alternatives considered**: 全螢幕爆炸會遮住棋盤，背景音樂會干擾每手回饋。
## 3. 驗證與隔離

- **Decision**: 依 connect-four/README.md。在 connect-four/backend 執行 `mvn -B -Ponline-tests clean verify` 含 JaCoCo。在 connect-four/frontend 執行 `npm run build`、`node --test test/*.test.js`、`npx playwright test`、`npx playwright test --config playwright.online.config.js`。線上套件先從根目錄執行 `docker compose -f connect-four/compose.online.yml --profile e2e up -d --wait mysql-e2e`。測試用 5192/8192、5194/8194、3309。Vite 代理 /api。
- **Rationale**: 雙頁觀察兩端動畫，取樣輸出波形並記錄畫格。逐幀核對浮卡和連線。
- **Alternatives considered**: 單頁模擬無法證明對手的實際體驗。
