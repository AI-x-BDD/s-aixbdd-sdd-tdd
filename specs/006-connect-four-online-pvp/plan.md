# Implementation Plan: 四子棋線上雙人對戰

**Branch**: `006-connect-four-online-pvp` | **Date**: 2026-12-13 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/006-connect-four-online-pvp/spec.md`

## Project Structure

### Documentation (this feature)

```text
specs/006-connect-four-online-pvp/
├── spec.md                     # 使用者故事、規則及驗收情境
├── checklists/requirements.md  # 規格品質清單
├── research.md                 # 技術研究與取捨
├── techstack.md                # 技術堆疊
├── plan.md                     # 系統介面及分析順序
├── data/data-model.dbml        # 持久化資料結構與一致性約束
├── contracts/openapi.yaml      # 線上模式 HTTP 合約
├── ui/plan.md                  # 畫面狀態、流程與斷言
└── ui/index.html               # 兩位玩家的互動雛形入口
```

### Source Code (repository root)

```text
connect-four/                              # 四子棋應用程式
├── backend/                              # Spring Boot 對局服務與資料存取
│   ├── src/main/java/tw/connectfour/
│   │   ├── controller/                   # HTTP 操作、認證與回應
│   │   ├── service/                      # 房間使用案例與交易
│   │   ├── domain/                       # 純 Java 棋局及房間規則
│   │   └── persistence/                  # 線上房間與棋局的 JDBC 儲存
│   ├── src/main/resources/db/migration/  # 線上 MySQL 遷移
│   └── src/test/                         # 規則、HTTP 和 MySQL 驗證
└── frontend/                             # Vue 使用者介面
    ├── src/                              # 線上房間畫面與共享棋盤
    ├── test/                             # 狀態同步的單元測試
    └── e2e/                              # Playwright 雙頁與既有模式驗收
```

**Structure Decision**: 依 research §1、§3、§5 延用現有應用與棋局規則。線上模式在後端獨立處理房間交易與儲存，在前端重用棋盤呈現。根目錄的 1A2B 前後端是參考範例。

## 分析流程規劃

### 系統介面盤點

本次需求涉及 3 種技術端點：資料庫、後端、前端，共盤出 16 個介面。

| 編號 | 介面 | 端點類型 | 需求依據 |
| --- | --- | --- | --- |
| D1 | 房間、訪客座位與準備 | 資料庫（後端 → MySQL） | FR-001 建房與入座；FR-002 座位容量；FR-003 準備及開局；FR-007 釋出座位；FR-016 同時入座和重送 |
| D2 | 線上棋局、落子與結果 | 資料庫（後端 → MySQL） | FR-005 合法棋步；FR-006 最終結果；FR-008 認輸結果；FR-015 保存歷程；FR-016 一次生效 |
| D3 | 報到與重連期限 | 資料庫（後端 → MySQL） | FR-009 暫離；FR-010 逾時裁定；FR-011 重啟重連；FR-015 保存座位 |
| D4 | 聊天與訊息讀回 | 資料庫（後端 → MySQL） | FR-012 房間訊息順序；FR-015 恢復訊息；FR-016 防重送 |
| B1 | 建立線上房間 | 後端（前端 → 後端） | US1 情境 1 的建房；FR-001 取得房碼 |
| B2 | 以房碼加入 | 後端（前端 → 後端） | FR-001 入座；FR-002 拒絕不存在或已滿；FR-016 座位一致性 |
| B3 | 報到、查房與恢復狀態 | 後端（前端 → 後端） | FR-004 雙頁同步；FR-009 暫離；FR-010 逾時裁定；FR-011 恢復身分；FR-015 恢復資料；NFR-001 落子同步 |
| B4 | 準備與自動開局 | 後端（前端 → 後端） | FR-003 兩人準備後開局；FR-016 重送一致 |
| B5 | 落子並結算 | 後端（前端 → 後端） | FR-005 合法落子；FR-006 終局；FR-016 同一手只寫一次；SC-003 競爭結果 |
| B6 | 離房與認輸 | 後端（前端 → 後端） | US2 情境 1、2 的離開；FR-007 釋出座位；FR-008 認輸 |
| B7 | 傳送房內文字 | 後端（前端 → 後端） | US3 情境 1、2 的聊天；FR-012 文字符合順序；FR-013 拒絕無權或不合法訊息；FR-016 重送一致 |
| F1 | 線上模式、開房與入房 | 前端（玩家 → 前端） | US1 情境 1、2 的邀請；FR-001 選線上模式；FR-002 顯示加入錯誤 |
| F2 | 大廳、準備與開局 | 前端（玩家 → 前端） | FR-003 等待與自動開局；FR-007 開局前離開 |
| F3 | 線上棋盤、回合與結局 | 前端（玩家 → 前端） | FR-004 顯示回合及避免狀態倒退；FR-005 落子限制；FR-006 顯示結果；NFR-001 雙頁同步；SC-001 完整對局；SC-002 同步延遲 |
| F4 | 離開、暫離與恢復 | 前端（玩家 → 前端） | US2 情境 2～6 的恢復與裁定；FR-008 認輸；FR-009 暫停；FR-010 逾時；FR-011 重連；SC-004 恢復原局 |
| F5 | 房內聊天室 | 前端（玩家 → 前端） | US3 情境 1～3 的傳送與讀回；FR-012 回合外可聊天；FR-013 錯誤；FR-014 純文字；SC-005 房內可見 |

### 分析流程安排

本次規劃 3 個 Wave。

**Wave 1：資料庫**

- 涵蓋介面：D1、D2、D3、D4。
- 排序理由：先定義持久化實體、一致性約束與重啟後需要的狀態。

**Wave 2：後端**

- 涵蓋介面：B1、B2、B3、B4、B5、B6、B7。
- 依賴：Wave 1 的房間、座位、棋局、落子、在線狀態及訊息。
- 排序理由：先有持久化定義，再規劃請求、回傳、安全與錯誤語意。

**Wave 3：前端**

- 涵蓋介面：F1、F2、F3、F4、F5。
- 依賴：Wave 2 的入座、準備、同步、落子、離開及聊天合約。
- 排序理由：使用實際回傳的房間狀態及錯誤定義畫面轉換。
