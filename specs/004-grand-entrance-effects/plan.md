# Implementation Plan: 大氣的封面與進場過場 (Grand Entrance Effects)

**Branch**: `004-grand-entrance-effects` | **Date**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/004-grand-entrance-effects/spec.md`

## Project Structure

### Documentation (this feature)

```text
specs/004-grand-entrance-effects/
├── spec.md                  # 封面與進場過場的功能需求規格
├── research.md              # 技術研究與選型決策紀錄
├── techstack.md             # 採用與不引入的技術堆疊總覽
├── plan.md                  # 本系統分析規劃文件
├── checklists/              # 規格品質檢查
│   └── requirements.md      # spec.md 的品質清單
└── ui/                      # 前端畫面規劃與雛形
    ├── plan.md              # 畫面範疇、視覺風格、畫面與流程、狀態、驗證與錯誤回饋
    └── index.html           # 可互動雛形入口，其餘頁面依畫面流程決定
```

### Source Code (repository root)

```text
frontend/                             # 瀏覽器端畫面
├── playwright.config.js              # 既有測試設定；motion 專案加入過場測試
├── src/                              # 前端程式碼
│   ├── App.jsx                       # 既有畫面；換新標題、大字配對碼輸入，並觸發配對閃光與開始過場
│   ├── App.css                       # 既有樣式；封面、標題開場動畫與配對碼位數格的樣式
│   ├── EntranceEffects.jsx           # 新增：配對閃光與開始過場的特效層
│   └── EntranceEffects.css           # 新增：閃光、發亮與大門的關鍵影格
└── e2e/                              # Playwright 端對端測試
    └── entrance.spec.js              # 新增：開場、配對閃光、開始過場與動效暫停的測試
```

**Structure Decision**: 沿用現有的 `frontend/` + `backend/` 雙目錄結構，本次只修改 `frontend/`。依 research §1，後端與資料庫沿用現有的配對、開始遊戲與輪詢，不修改也不安裝新套件；依 research §2、§3，過場由前端依已知的房間狀態觸發，以 React 19 元件與 CSS 動畫實作，特效集中在新的 `EntranceEffects` 元件；依 research §4，以新的 Playwright 測試檔驗證，不另建頂層目錄。

## 分析流程規劃

### 系統介面盤點

本次需求涉及 1 種技術端點：前端，共盤出 4 個介面。

| 編號 | 介面 | 端點類型 | 需求依據 |
| --- | --- | --- | --- |
| F1 | 封面標題與大字輸入介面 | 前端（使用者 → 前端） | US1 情境 1–4；FR-001 開啟網頁時「咻」地展開標題；FR-002 新標題取代頁首標題；FR-003 回到封面不重播；FR-004 先輸入暱稱，再以 4 個大字位數格輸入配對碼；NFR-001 開場動畫 2 秒內結束且不擋輸入；SC-004 2 秒內看到完整標題；Edge Cases 離開房間回到封面、重新整理網頁 |
| F2 | 配對閃光過場介面 | 前端（使用者 → 前端） | US2 情境 1–5；FR-005 配對成功後閃光、顯示「配對，已進入對戰房間」再進房；FR-006 配對失敗不閃光；NFR-002 過場 2 秒內完成；SC-001 2 秒內進入房間；Edge Cases 配對碼格式錯誤、開新房後對手才加入 |
| F3 | 開始遊戲大門過場介面 | 前端（使用者 → 前端） | US3 情境 1–4；FR-007 雙方畫面兩位玩家發亮、閃光、大門打開後進入對戰；FR-008 過場中狀態改變時結束後顯示最新畫面；NFR-003 過場 3 秒內結束；SC-002 4 秒內雙方進入對戰；Edge Cases 開始過場期間對手離開或斷線 |
| F4 | 動效暫停與閃光安全介面 | 前端（使用者 → 前端） | FR-009 暫停動效或減少動態時三段動畫都不播放；FR-010 播放中按暫停動效立即結束；NFR-004 任何 1 秒內閃光不超過 3 次；SC-003 暫停或減少動態時看到過場的次數為 0；Edge Cases 玩家已暫停動效或系統設定減少動態、動畫播放中按下暫停動效 |

### 分析流程安排

本次規劃 1 個 Wave。

**Wave 1：前端**

- 涵蓋介面：F1、F2、F3、F4
- 排序理由：本次只有前端一種端點類型，後端與資料庫沿用不改（research §1），沒有其他端點類型需要等待或平行分析，所以只有一個 Wave。
