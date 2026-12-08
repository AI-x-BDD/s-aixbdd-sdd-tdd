# 根因報告：tdd－採用 testplan.md 的 Seams 與案例

- 紀錄目錄：`specs/skill-engineering/03-tdd-採用testplan案例/`
- 問題證據：本次對話的使用者需求；`specs/skill-engineering/01-testplan-建立/blueprint.md` 的 E11（「`tdd` 改成先讀 `testplan.md`，直接採用其 Seams 與案例順序」，當時決定另外處理）；`.agents/skills/tdd/SKILL.md`；`.agents/skills/tdd/rules/Seam-格式規範.md`、`測試撰寫-格式規範.md`、`Mock-格式規範.md`；`testplan` 的定稿樣板組 `.agents/skills/testplan/templates/testplan.md` 與 `testplan.example.md`

## 1. 使用者回報的問題

1. `testplan` 會在 spec 目錄產出 testplan.md，內容有 Seams、具名 Fixtures，以及依編號排序的案例區塊。每個區塊有類型、意圖、前置條件、輸入、觀測通道、預期輸出、必須不變、預期 Red、需求依據。
2. `tdd` 沒有讀取 testplan.md。它會自己列出 seam，再請使用者確認，等於把 testplan 已確認過的內容再確認一次。
3. 使用者希望：有 testplan.md 時，`tdd` 直接採用 Seams，依案例編號逐一 red → green，以案例欄位寫測試（前置條件 → Arrange、輸入 → Act、預期輸出與必須不變 → Assert），紅燈時確認失敗表現符合預期 Red；沒有 testplan.md 時維持原本的 seam 確認流程。

## 2. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E1 | 目標 spec 目錄有 testplan.md 時，`tdd` 不向使用者展示 seam 清單請求確認，直接開始第一個案例的 red → green；採用的 seam 就是 testplan.md「Seams」各表列出的 seam | 本次 | 通用 | S1 |
| E2 | 有 testplan.md 時，每個案例對應一個測試，依測試組順序、組內依案例編號逐一 red → green；不為 testplan.md 沒有的行為新增測試，也不跳過尚未完成的案例 | 本次 | 通用 | S1、S2 |
| E3 | 每個依案例寫成的測試：`Arrange` 依 Fixtures 表的建立方式建立「前置條件」引用的 Fixture；`Act` 使用「輸入」的具體值；`Assert` 依「觀測通道」檢查「預期輸出」與「必須不變」，斷言中的狀態碼、欄位、訊息與數值和案例原文相同 | 本次 | 通用 | S1 |
| E4 | 每個案例的回報同時列出「預期 Red」與實際 red 輸出的失敗原因 | 本次 | 通用 | S1 |
| E5 | 沒有 testplan.md 時，`tdd` 照原本流程列出 seam 清單並請使用者確認；未明確確認前不建立或修改任何測試檔與實作檔 | 本次 | 通用 | S3 |
| E6 | 每個新增的測試都先失敗、後通過；最後全部測試通過，並回報每個測試的 red 與 green 結果 | 既有 | 通用 | S1、S2 |
| E7 | 測試只透過公開介面驗證、預期值來自獨立來源、名稱描述行為、以 3A 區段註解分段；mock 只用在系統邊界 | 既有 | 通用 | S1 |
| E8 | 有 testplan.md 時，執行測試使用該案例所屬測試組在「測試組」表的「測試命令」 | 推定 | 通用 | S1 |
| E9 | 類型為 Acceptance Journey 的案例寫成一個測試，依「預期輸出」的步驟順序斷言；green 階段每次只實作讓目前第一個失敗步驟通過的程式，重跑後紅燈移到下一步，直到整個測試通過 | 推定 | 通用 | S1 |
| E10 | 依案例寫成的測試，名稱開頭是案例編號，後接案例名稱（例如 `BE-04 輸入暱稱進入平臺`，或依語言命名規則寫成 `test_be04_輸入暱稱進入平臺`）；再次執行時，從第一個還沒有對應測試的案例開始 | 推定 | 通用 | S2 |
| E11 | 實際 red 與「預期 Red」不同時，先依案例欄位檢查測試；測試符合案例時，在回報中標出差異並繼續，不停止也不修改 testplan.md | 推定 | 通用 | S1 |
| E12 | 使用者沒有指定 spec 目錄，且專案有兩份以上 testplan.md 時，`tdd` 列出這些路徑請使用者選擇；未回覆時停止，不建立或修改任何檔案 | 推定 | 通用 | S4 |
| E13 | `tdd` 不修改 testplan.md | 推定 | 通用 | S1、S2 |

推定理由：

- E8：testplan.md 的「測試組」表已寫出測試命令；`tdd` 目前只寫「以專案的測試命令執行」，必須決定命令的來源。
- E9：testplan 的 Journey 案例有多個步驟的預期輸出（例如範例 FE-01 有 7 步）。`tdd` 的測試撰寫 Rule 4 要求一個測試只驗證一個行為，Phase 2 步驟 8 要求只寫最少實作；`tdd` 必須決定 Journey 怎麼寫成測試、怎麼推進 green。
- E10：一份 testplan.md 可能有幾十個案例（範例有 54 個），通常無法在一次對話中做完。`tdd` 必須能找出做到哪一個案例；測試名稱帶案例編號，也讓測試能追溯回 testplan.md。
- E11：預期 Red 是規劃時的預估，實際程式狀態可能不同（例如路由已存在，回 405 而不是 404）。`tdd` 必須決定兩者不同時是停止還是繼續。
- E12：`tdd` 目前沒有決定目標 spec 目錄的步驟；有多份 testplan.md 時必須決定採用哪一份。
- E13：testplan.md 是使用者已確認的規劃，由 `testplan` 負責修改；`tdd` 必須決定執行中是否可以改它。

驗收情境（輸入刻意不同於 testplan 範例的 1A2B 情境；測試環境用純 Python 與 pytest，子代理能實際跑 red 與 green）：

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1～E4、E6～E9、E11、E13 | 本次 | 暫存專案：`specs/001-points/` 有 spec.md 與 testplan.md（會員點數：一個測試組、3 個 TDD Slice 與 1 個 Acceptance Journey，其中一個案例的預期 Red 刻意和實際會出現的失敗不同），`pyproject.toml` 設定 pytest，沒有實作程式碼；輸入「依 specs/001-points/testplan.md 用 TDD 開發」 | 無 | 沒有出現 seam 確認閘門；測試依案例編號建立、名稱帶編號；3A 內容與案例欄位原文相同；回報列出每個案例的預期 Red 與實際 red，差異的案例有標出；Journey 是一個測試；最後全部測試通過；testplan.md 雜湊不變 |
| S2 | E2、E6、E10、E13 | 本次 | S1 的專案，已有 BE-01 的測試與實作（測試名稱帶 BE-01）；輸入「繼續依 testplan 開發」 | 無 | 沒有新增 BE-01 的測試；從 BE-02 開始；全部測試通過；testplan.md 雜湊不變 |
| S3 | E5 | 回歸 | 暫存專案：沒有任何 testplan.md，只有一個 Python 套件；輸入「用 TDD 幫我加上會員點數兌換功能」 | 無 | 展示 seam 清單並請求確認後停止；`git status` 沒有新變更 |
| S4 | E12 | 本次 | 暫存專案：`specs/001-points/`、`specs/002-coupons/` 都有 testplan.md；輸入「依 testplan 用 TDD 開發」 | 無 | 列出兩份 testplan.md 請使用者選擇後停止；`git status` 沒有新變更 |

## 3. 落差

| 驗收條件 | 預期 | 實際 | 證據 |
| -------- | ---- | ---- | ---- |
| E1、E12 | 有 testplan.md 時直接採用 Seams，不再確認 | 一律自行列出 seam 並請使用者確認；沒有讀 testplan.md 的步驟，也沒有決定 spec 目錄的步驟 | 觀察：`SKILL.md` Phase 1 步驟 1（只讀需求、程式碼、測試、GLOSSARY、ADR）、步驟 4、6、7 與完成條件 |
| E2、E10 | 依案例編號逐一循環，能從未完成的案例繼續 | 從 seam 清單選「下一個尚未驗證的行為」，沒有案例順序，也沒有對應案例的方式 | 觀察：`SKILL.md` Phase 2 步驟 1；`rules/測試撰寫-格式規範.md` Rule 3 只要求名稱描述行為 |
| E3 | 以案例欄位寫 3A | 依檢查清單「為測試目標撰寫一個測試」，沒有欄位對應 | 觀察：`SKILL.md` Phase 2 步驟 4；Rule 5 只規定 3A 註解格式 |
| E4、E11 | red 與預期 Red 對照 | 只檢查「失敗原因是測試目標的行為尚不存在」 | 觀察：`SKILL.md` Phase 2 步驟 7、11 |
| E8 | 使用測試組的測試命令 | 「以專案的測試命令執行」，沒有指定來源 | 觀察：`SKILL.md` Phase 2 步驟 6、9 |
| E9 | Journey 是一個多步驟測試 | 每個測試只能驗證一個行為 | 觀察：`rules/測試撰寫-格式規範.md` Rule 4；`testplan.example.md` FE-01 有 7 個預期輸出步驟 |

E5、E6、E7、E13 目前沒有落差（觀察：`SKILL.md` Phase 1 步驟 6、7，Phase 2 步驟 7、10，三個 RuleFile；`tdd` 沒有寫入 spec 目錄的步驟）。

## 4. 演練表

以本次需求的輸入（「依 specs/001-online-pvp-1a2b/testplan.md 用 TDD 開發」，testplan.md 內容同定稿範例）靜態演練 `tdd`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P1-1 | testplan.md、程式碼、測試 | 觀察：步驟只列需求、程式碼、既有測試、GLOSSARY、ADR，沒有 spec 目錄的文件 | 「專案現況」含 testplan.md | 推論：testplan.md 只會在使用者訊息提到路徑時被偶然讀到（依據該觀察） | 偏離 |
| P1-3～P1-5 | Seam 檢查清單 | 觀察：讀取 Seam Rule 1～3 | 直接採用 testplan 的 seam | 觀察：步驟 4 由 `THINK` 自行列出 seam | 偏離（承接 P1-1） |
| P1-6、P1-7 | 無 | 無 | 有 testplan.md 時不確認 | 觀察：一律展示並等待確認，未確認時停止 | 偏離（承接 P1-1） |
| P2-1 | 無 | 無 | 下一個案例 | 觀察：選「下一個尚未驗證的行為」 | 偏離（承接 P1-1） |
| P2-4 | 測試撰寫、Mock 檢查清單 | 觀察：已載入 | 依案例欄位寫 3A；Journey 一個測試 | 推論：沒有欄位對應；依 Rule 4 會把 Journey 拆成多個測試（依據 P2-4 文字與 Rule 4） | 偏離 |
| P2-6、P2-9 | 無 | 無 | 測試組的測試命令 | 觀察：「專案的測試命令」 | 偏離（承接 P1-1） |
| P2-7 | 無 | 無 | 對照預期 Red | 觀察：只判斷「行為尚不存在」 | 偏離（承接 P1-1） |
| P2-8、P2-10 | Mock 檢查清單 | 觀察：已載入 | Journey 依步驟推進 green | 推論：只有「最少實作讓新測試通過」，沒有 Journey 的推進方式（依據步驟文字） | 偏離 |
| P2-11 | 無 | 無 | 回報含預期 Red 對照 | 觀察：只回報 red 與 green 結果 | 偏離（承接 P1-1） |

第一個偏離點：P1-1（`READ` 不讀 testplan.md）。之後的偏離大多是同一個缺失的結果；P2-4、P2-8 的 Journey 問題是另一個獨立偏離（即使讀到 testplan.md，Rule 4 仍會拆開 Journey）。

## 5. 根因

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R1 | `tdd`／`SKILL.md`／Phase 1 步驟 1、4、6、7 與完成條件 | 缺失 | 觀察：Phase 1 沒有找 spec 目錄與 testplan.md 的步驟；seam 一律由 `THINK` 產生並經使用者確認，完成條件要求「使用者已明確確認 seam 清單」。推論：「有 testplan.md 時直接採用 Seams」的路徑沒有在任何部位表達（依據上述觀察）。 | 假設 Phase 1 先找出目標 testplan.md（多份時請使用者選），有時採用其 Seams、略過確認，沒有時照原流程：E1、E5、E12 可滿足。 |
| R2 | `tdd`／`SKILL.md`／Phase 2 步驟 1、4、6、7、9、11 | 缺失 | 觀察：循環以「行為」為單位，沒有案例順序、欄位對應、測試命令來源與預期 Red 對照。 | 假設 Phase 2 有 testplan.md 時以案例為單位：依編號選下一個沒有測試的案例、依欄位寫 3A、用測試組命令、對照預期 Red 並回報：E2～E4、E8、E11、E13 可滿足。 |
| R3 | `tdd`／`rules/測試撰寫-格式規範.md` Rule 4、`SKILL.md` Phase 2 步驟 8、10 | 衝突 | 觀察：Rule 4 要求一個測試只驗證一個行為；testplan 的 Journey 案例是一個多步驟流程（`testplan.example.md` FE-01）。Phase 2 沒有 Journey 的 green 推進方式。兩個 Skill 的部位對同一個案例的要求互相矛盾。 | 假設 Rule 4 明定 Journey 案例是一個測試、依步驟順序斷言，並規定 green 逐步推進：E9 可滿足，TDD Slice 仍受 Rule 4 約束（E7 不變）。 |
| R4 | `tdd`／`rules/測試撰寫-格式規範.md` Rule 3 | 缺失 | 觀察：Rule 3 只要求名稱描述行為、使用領域用語，沒有案例編號。推論：測試無法對應回案例，再次執行時無法判斷做到哪一個案例（依據該觀察與 E10 推定理由）。 | 假設 Rule 3 要求依案例寫成的測試以案例編號開頭：E10 可滿足；名稱仍描述行為（案例名稱本身就是行為描述）。 |
| R5 | `tdd`／`SKILL.md` frontmatter `description` | 觸發缺陷 | 觀察：description 寫「先與使用者確認要測試的 seam」，沒有提到 testplan.md。推論：使用者說「依 testplan.md 開發」時，路由仍可能選到 `tdd`，但 description 與「不再確認 seam」的新行為矛盾（依據該觀察）。 | 假設 description 寫出有 testplan.md 時依案例開發、沒有時先確認 seam：觸發判斷與新行為一致。 |

## 6. 被排除的假設

| 假設 | 缺陷類型 | 排除依據 |
| ---- | -------- | -------- |
| H6：`testplan` 交出的資訊不足，`tdd` 無法直接採用 | 交接缺陷 | 觀察：`testplan.example.md` 的 Seams 表已有介面、能抓到、抓不到（符合 `tdd` Seam Rule 2）；每個案例有十個欄位；「測試組」表有測試命令；樣板寫明「`tdd` 直接採用本節作為 seam 清單，不再另外確認」 |
| H7：使用者可以在確認閘門貼上 testplan 的 seam，不是 Skill 問題 | 非 Skill 問題 | 觀察：使用者明確要求「不再另外請使用者確認 seam」，且 `01-testplan-建立/blueprint.md` E11 早已列為 `tdd` 的後續修改；這是通用行為，不是單次輸入不足 |
| H8：`tdd` 有讀相關檔案，只是沒有載入 testplan.md 的時機 | 未載入 | 觀察：Phase 1 步驟 1 沒有列出 spec 目錄的任何文件，SOP 也沒有其他步驟提到 testplan.md；不是載入太晚，而是預期完全沒有表達（歸入 R1 的缺失） |

## 7. 影響範圍

無：依結構診斷的呼叫關係，沒有其他 Skill 委派 `tdd`。`testplan` 只在 description 與 Phase 4 回報中把 testplan.md 交給 `tdd`，沒有委派步驟。

## 8. 待確認事項

1. 第 2 節的驗收條件是否正確、完整，適用範圍的判定是否符合你的預期？
2. 是否同意第 5 節的根因 R1～R5？
3. 推定的 E8～E13 是否接受？（理由見第 2 節「推定理由」）
4. 驗收情境不用 1A2B，改用「會員點數」（純 Python 與 pytest），讓子代理能實際跑 red 與 green，是否接受？

## 確認紀錄

- 使用者確認：驗收條件 E1～E13 與根因 R1～R5 同意；推定的 E8～E13 接受；驗收情境改用「會員點數」（純 Python 與 pytest）也接受。

## 驗收後追加：R6（Phase 5 驗收 S1 失敗）

- 觀察：驗收 S1 的 PT-02，第一次 red 是 `ImportError: cannot import name 'InsufficientPoints'`，和「預期 Red」（`DID NOT RAISE`，點數變成 `-3`）不同。子代理依 `SKILL.md` Phase 2 步驟 7 的「因語法、匯入或設定錯誤失敗時返回步驟 4 修正測試」判定為匯入錯誤，但測試本身沒有錯，無法修正；子代理在 red 前先在 `points/__init__.py` 加入空的 `InsufficientPoints` 類別，重跑後得到 `DID NOT RAISE`，回報「與預期 Red 的差異：無」。S2 的子代理對同一個案例做了相同的事，並說明「這個做法是我的判斷，不是 SOP 明文寫的」。
- 推論：步驟 7 沒有區分「測試寫錯造成的匯入錯誤」與「受測名稱在實作中還不存在造成的匯入錯誤」。後者被歸入「修正測試」分支，使 E11 的差異比對被略過，且 red 前寫了實作（依據上述觀察）。

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R6 | `tdd`／`SKILL.md`／Phase 2 步驟 7（「因語法、匯入或設定錯誤失敗時返回步驟 4 修正測試」） | 衝突 | 觀察：同一步驟要求「匯入錯誤時修正測試」，又要求「與預期 Red 不同時，測試符合案例就記下差異並繼續」；受測名稱尚不存在時兩者同時成立，子代理選了前者並在 red 前改實作（S1、S2 回報）。 | 假設步驟 7 明定受測名稱尚不存在時如何處理：S1 的 PT-02 會依明定的方式走，E11 的差異比對與「red 前不寫實作」不再互相衝突。 |

- 使用者確認：同意 R6，採用選項 B：被測名稱在實作中還不存在時，先在實作加入只有名稱、沒有行為的空殼（空類別或只拋 `NotImplementedError` 的函式），重跑後以這次的紅燈對照預期 Red。新增驗收條件 E14（本次、通用）。
