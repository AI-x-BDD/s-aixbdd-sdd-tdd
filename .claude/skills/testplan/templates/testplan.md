# Test Plan: {{FEATURE_TITLE}}

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Created**: {{CREATED_DATE}}

**Input**: `{{SPEC_DIR}}` 的 {{INPUT_FILE_LIST}}

**Status**: Draft

## 測試範疇

- **納入**：{{IN_SCOPE_REQUIREMENTS}}
- **不納入**：
{{OUT_OF_SCOPE_ITEMS}}

## 待開發系統介面

介面編號沿用 plan.md 的「系統介面盤點」。

| 編號 | 介面 | 端點類型 | 測試組 |
| ---- | ---- | -------- | ------ |
{{INTERFACE_ROWS}}

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
{{TEST_GROUP_ROWS}}

{{INTERFACE_NOTES}}

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

{{SEAM_GROUP_BLOCKS}}

## 測試案例

每一列是一個 red → green 循環。`tdd` 依編號順序開發，{{TEST_GROUP_ORDER}}。

{{TEST_CASE_GROUP_BLOCKS}}

## 需求涵蓋

{{COVERAGE_TABLE}}

{{COVERAGE_NOTES}}

## 測試資料與環境

{{TEST_DATA_AND_ENVIRONMENT_ITEMS}}

## 風險與未涵蓋

{{RISK_ITEMS}}
