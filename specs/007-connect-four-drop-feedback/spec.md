# Feature Specification: 四子棋落子手感

**Feature Branch**: `007-connect-four-drop-feedback`

**Created**: 2026-12-13

**Status**: Draft

**Input**: User description: "三種模式一致的棋盤震動與落子音效，修正線上提示造成的跳動。"

## Clarifications

### Session 2026-12-13

- Q: 重新連線時補播嗎？ (FR-003) → A: 依 V2 只顯示現況。
- Q: 靜音保留多久？ (FR-005) → A: 同一瀏覽器記住選擇，直到再次切換或清除偏好（代理決定）。

## User Scenarios & Testing *(mandatory)*

### User Story 1 - 看見棋子撞擊 (Priority: P1)

玩家能分辨真正的落子與等待提示。

**Why this priority**: 棋盤意外移位會干擾選欄。

**Independent Test**: 靜音後以兩個視窗交替落子，比對棋盤位置與動畫次數。

**Acceptance Scenarios**:

1. **Given** 線上玩家已選欄，**When** 等待或提交失敗，**Then** 提示清楚，棋盤不移位且不震動。
2. **Given** 空盤，**When** 依序投入左、中、右欄與疊子，**Then** 雙方看見棋子加速下落、回彈，棋盤隨位置傾斜並歸位，疊子較輕。
3. **Given** 正在對局，**When** 對手或機器人回手，**Then** 每手依序播放一次，重整、重連和相同局面不補播。
4. **Given** 偏好減少動態，**When** 落子成功，**Then** 直接顯示落點。

**Functional Requirements**:

- **FR-001**: 系統必須 (MUST) 保留線上狀態提示，等待、換行、錯誤與恢復時棋盤外框位置不變。
- **FR-002**: 系統必須 (MUST) 讓棋子加速落下並輕彈。棋盤和盤內棋子一起下沉、回彈、衰減歸位，左右隨落點傾斜，中欄垂直。落差越短，動作越輕，周圍控制保持穩定。減少動態時跳過動作。
- **FR-003**: 系統必須 (MUST) 依序呈現雙方每個新落子一次。初載、拒絕、重複、重連與換局不得播出舊手。

---

### User Story 2 - 聽見落點並控制音效 (Priority: P1)

玩家能從聲音分辨撞底和疊子，也能安靜遊玩。

**Why this priority**: 撞擊聲是這次體驗的另一個主要回饋。

**Independent Test**: 同欄落兩手，靜音後重新整理再試。

**Acceptance Scenarios**:

1. **Given** 預設有聲，**When** 同欄連下兩手，**Then** 第二聲滑音較短，碰撞較輕脆，第一聲低沉。每手只響一次。
2. **Given** 減少動態，**When** 成功落子，**Then** 只在顯示落點時播放撞擊聲。
3. **Given** 玩家用鍵盤靜音後重整或裝置無法播放，**When** 繼續下棋，**Then** 安靜完成回合。解除靜音後可播放的新手才發聲。

**Functional Requirements**:

- **FR-004**: 系統必須 (MUST) 只為新落子播放下降滑音與同步撞擊。短落差滑音較短且撞擊較弱，撞底低沉、疊子清脆。減少動態時只播撞擊。
- **FR-005**: 系統必須 (MUST) 預設開啟音效，提供鍵盤可用且記住偏好的靜音控制。播放失敗不得阻止下棋或延後補播。

**Non-Functional Requirements**:

- **NFR-001**: 系統必須 (MUST) 在可播放時使撞擊聲啟動與落點顯示相差不超過 50 ms（推定）。

---

### Edge Cases

- **快速操作**：滿欄、重送和過期回應不增加回饋。勝局仍播最後一手。離開與再玩不殘留效果。

## Requirements *(mandatory)*

### Key Entities

- **落子**：一局中的一手，有落點、玩家及順序。
- **音效偏好**：玩家在此瀏覽器的開關選擇。

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 桌面與 390 像素寬畫面，等待前後棋盤外框位移為零。
- **SC-002**: 同機、人機與線上雙方每個有效新手各收到一次符合偏好的回饋。舊手零次。
- **SC-003**: 可播放的撞擊時差在 50 ms 內，靜音後重整仍無聲。

## Out of Scope

- **其他聲音**（V2）：不加入音樂、按鈕聲或勝利音。
- **玩法**（V2）：沿用原規則與連線方式。

## Assumptions

- （依賴）沿用 005 的棋盤與 006 的房間對局。音效需裝置允許播放。
- 推定門檻見 NFR-001。
