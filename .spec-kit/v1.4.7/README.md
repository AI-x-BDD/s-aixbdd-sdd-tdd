# Spec Kit v1.4.7 部分檔案

本目錄放 Spec Kit v1.4.7 中，和原本 `v1.4.2/` 同一組路徑的檔案（`v1.4.2/` 內容相同，已刪除），用來確認基因來源在新版是否有變。

- 上游：https://github.com/github/spec-kit
- tag：`v1.4.7`（tag 物件 `6b378ada1ebcb4eb30ee896c84de492a5b38dfce`）
- commit：`d368e78c2a790f0312b09ec599edde34404a1b1d`（2026-12-02，`chore: bump version to 1.4.7`）
- 複製日期：2026-12-03
- 複製方式：原樣複製，路徑保留上游 repo 根目錄的相對路徑，內容沒有修改。
- 授權：MIT，見 [`.spec-kit/LICENSE`](../LICENSE)。

## 和 v1.4.2 的差異

- 本目錄 18 個檔案和 `v1.4.2/` 的同路徑檔案逐位元相同。
- v1.4.2 → v1.4.7 之間，上游的 `templates/`、`extensions/assess/`、`extensions/bug/`、`extensions/agent-context/`、`extensions/selftest/`、`presets/lean/`、`presets/scaffold/`、`presets/constitution-sync/` 都沒有變更。
- 有變更的部分是 CLI 程式、測試、`extensions/git`／`extensions/github` 的腳本與版本號、`extensions/template/extension.yml` 的註解，以及 catalog 與社群文件。這些都不是 Skill 指令內容，沒有複製進來。

## 檔案與用途

| 上游路徑 | 供哪一批使用 | 用途 |
|---|---|---|
| `extensions/bug/`（`extension.yml`、`README.md`、`commands/speckit.bug.{assess,fix,test}.md`） | 批 1 | 錯誤修正流程 `bug-assess`、`bug-fix`、`bug-test` 的基因來源 |
| `extensions/assess/`（`extension.yml`、`README.md`、`commands/speckit.assess.{intake,research,define,shape,decide}.md`） | 批 6 | 構想評估 `idea-assess` 的基因來源 |
| `templates/commands/converge.md` | 批 3 | 新建 `converge`、`tasks` 附加模式的基因來源 |
| `templates/commands/tasks.md` | 批 2、3 | 欄位引用（`Entity.field`）規則；converge 附加任務的格式 |
| `templates/commands/analyze.md` | 批 2 | Constrained-Field Coverage 表、任務順序檢查、嚴重度細節 |
| `templates/tasks-template.md` | 批 2 | 任務樣板，對照欄位引用的寫法 |
| `docs/how-to/contract-driven-development.md` | 批 5 | `api-plan` 的行為語意與權威擁有者 |
| `docs/how-to/evolving-specs.md` | 批 1 | 缺陷與意圖改變的分流（`bug-assess` 的「意圖改變」判定） |
