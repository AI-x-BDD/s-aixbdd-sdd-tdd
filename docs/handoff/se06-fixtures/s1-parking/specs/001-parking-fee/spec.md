# Feature Specification: 停車費計算

## User Scenarios & Testing

### User Story 1 - 出場時計算停車費 (Priority: P1)

車輛出場時，系統依停車時間算出應付金額。

**Acceptance Scenarios**:

1. **Given** 一般車停 90 分鐘，**When** 計算費用，**Then** 收 60 元。
2. **Given** 一般車停 15 小時，**When** 計算費用，**Then** 收 300 元。
3. **Given** 會員車停 120 分鐘，**When** 計算費用，**Then** 收 48 元。
4. **Given** 車輛 09:00 進場，**When** 10:30 出場，**Then** 收 60 元，且之後不在場內。

## Requirements

- **FR-001**：每小時 30 元，未滿 1 小時以 1 小時計。
- **FR-002**：單次停車費用上限 300 元。
- **FR-003**：會員費用打 8 折，先套用上限再打折。
- **FR-004**：出場時回傳費用並移除在場紀錄；不在場內的車出場時拒絕，訊息為「<車牌> 不在場內」。
