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

{{TEST_CASE_GROUP_BLOCKS}}

## 需求涵蓋

{{COVERAGE_TABLE}}

{{COVERAGE_NOTES}}

## 風險與未涵蓋

{{RISK_ITEMS}}
