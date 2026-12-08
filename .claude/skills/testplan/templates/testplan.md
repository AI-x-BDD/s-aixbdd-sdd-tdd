# Test Plan: {{FEATURE_TITLE}}

## 測試範疇

- **不納入**：
{{OUT_OF_SCOPE_ITEMS}}

## 待開發系統介面

{{INTERFACE_SOURCE_SENTENCE}}

| 編號 | 介面 | 端點類型 | {{INTERFACE_LOCATION_HEADER}} | 測試組 |
| ---- | ---- | -------- | ---------- | ------ |
{{INTERFACE_ROWS}}

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
{{TEST_GROUP_ROWS}}

{{INTERFACE_NOTES}}

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

{{SEAM_GROUP_BLOCKS}}

## 測試資料與環境

### 環境

{{ENVIRONMENT_ITEMS}}

### Fixtures

| Fixture | 內容 | 建立方式 |
| ------- | ---- | -------- |
{{FIXTURE_ROWS}}

{{FIXTURE_CALCULATIONS}}

## 測試案例

每個案例是一個 red → green 循環。`tdd` 依編號順序開發，{{TEST_GROUP_ORDER}}。

各欄位的用法：

- **前置條件** → Arrange：依「Fixtures」表的建立方式建立引用的 Fixture，再做本案例列出的步驟。TDD Slice 不以「接續」引用其他案例。
- **輸入** → Act：使用寫出的具體值。
- **觀測通道**：Assert 只從這裡列出的回應、回傳值或畫面讀值。
- **預期輸出** → Assert：本案例要驗證的一個行為結果。Acceptance Journey 的第 n 條對應輸入的第 n 步。
- **必須不變** → Assert：輸入前已經存在、輸入後必須相同的狀態。只從觀測通道讀取，不另做會改變狀態的操作。沒有這種狀態時寫「無」並寫出原因。
- **意圖**、**預期 Red** → 意圖驗證：意圖只寫一個要防止的錯誤；預期 Red 寫這個錯誤發生時，從觀測通道會讀到的值。功能還沒實作時的失敗（例如路由不存在的 404）不寫在預期 Red。
- **需求依據**：意圖被破壞時會違反的需求。流程經過、但沒有斷言的需求不列。

比對方式：

{{COMPARISON_ITEMS}}

{{TEST_CASE_GROUP_BLOCKS}}

## 需求涵蓋

{{COVERAGE_TABLE}}

{{COVERAGE_NOTES}}

## 風險與未涵蓋

{{RISK_ITEMS}}
