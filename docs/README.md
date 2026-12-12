# docs 目錄說明

| 目錄 | 放什麼 | 什麼時候看 |
| --- | --- | --- |
| `workflow/` | AI x TDD Workflow 的說明：Skill 使用順序、每一步的輸入與產出、TDD 與驗收在哪一步發生、28 支 Skill 分類 | 要用 Workflow 開發、要說明 Workflow 給別人看 |
| `挑戰4/` | 道館 4 的題目與進度：完成狀況分析、待補項目 | 要知道道館 4 還缺什麼、下一步做什麼 |
| `handoff/` | 交接文件：每個功能或每輪 Skill 改進做到哪裡、做了哪些決定、還剩什麼 | 換新對話或換電腦後，要接著做某個功能 |

## 檔案清單

```
docs/
├── README.md                          本檔：docs 目錄說明
├── workflow/
│   └── AI-x-TDD-Workflow說明.md       Workflow 使用順序與 Skill 分類（第一題）
├── 挑戰4/
│   ├── 完成狀況分析.md                三題的完成狀況、待補項目 A1～D3、使用者的決定
│   └── 道館4-挑戰內容.md              課程題目原文（只在本機，不進 git）
└── handoff/
    ├── 2026-12-09-SDD流程整合-testplan-tasks-tdd-implement.md   testplan 與 tdd 接進 SDD 流程
    ├── 2026-12-09-002房間內聊天室.md                            第一題 1A2B：002 聊天室
    ├── 2026-12-11-003對戰技能.md                                第一題 1A2B：003 對戰技能
    ├── 2026-12-12-004封面與進場過場.md                          第一題 1A2B：004 封面與進場過場
    └── 新電腦設定/memory/                                       個人 AI 記憶檔（只在本機，不進 git）
```

## 注意

- 2026-12-12 改寫過 git 歷史，`handoff/` 中寫的 commit 編號已經失效。要找 commit，用 commit 訊息搜尋，例如 `git log --grep='<關鍵字>'`。
- 規格、測試計畫、任務清單不放在這裡，放在 `specs/<編號-功能名稱>/`。
