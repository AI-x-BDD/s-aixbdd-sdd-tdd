# 技術堆疊 (Tech Stack): 終局提醒

**Feature Branch**: `008-connect-four-finale`
**Date**: 2026-12-13
**Spec**: [spec.md](./spec.md)
**Research**: [research.md](./research.md)

## 技術堆疊總覽

| 分層 | 角色 | 採用技術 | 決策來源 |
|---|---|---|---|
|前端|呈現與建置|Vue 3、Vite 7|研究 1|
|瀏覽器|動態、音訊與偏好|Web Animations、Web Audio、localStorage|研究 2|
|品質與測試|驗證|Node test、Playwright、Maven verify、JaCoCo，命令見研究 3|研究 3|

## 本次開發不引入的技術

| 技術類別 | 代表技術 | 決策來源 |
|---|---|---|
|外部音訊引擎|Howler|研究 2|
