# Rule 1 - 違反專案規範必須引用規範檔與條目

- 違反專案規範之處必須逐檔或逐 hunk 回報。
- 每項違反必須引用規範檔路徑與被違反的條目原文。
- 違反專案規範的發現可以標為硬性違反。

## Good Example

- 情境：`CODING_STANDARDS.md` 有一條「金額必須以整數分（cents）儲存，不得使用浮點數」；回報指出檔案、hunk 與規範出處，可直接核對。

- `billing/invoice.py` 第 2 個 hunk：`total: float = 0.0`。硬性違反：`CODING_STANDARDS.md`「金額必須以整數分（cents）儲存，不得使用浮點數」。

## Bad Example

- 同一情境的回報沒有出處，讀者無法判斷這是專案規範還是審查者偏好。

- `invoice.py` 金額型別不太好，建議改一下。

# Rule 2 - 異味基準只能以判斷題回報

- 每次審查必須以下表的 12 項 Fowler 異味（_Refactoring_ 第 3 章）比對 diff，即使專案沒有任何規範檔也必須比對。

| 異味 | 定義 | 修正方向 |
| ---- | ---- | -------- |
| Mysterious Name | 函式、變數或型別的名稱看不出它做什麼或存什麼 | 改名；想不出誠實的名稱，代表設計不清楚 |
| Duplicated Code | 同樣的邏輯形狀出現在本次修改的多個 hunk 或檔案 | 抽出共用形狀，兩處都呼叫它 |
| Feature Envy | 方法存取其他物件的資料多於自己的資料 | 把方法搬到它依戀的資料上 |
| Data Clumps | 同幾個欄位或參數總是一起傳遞（一個想誕生的型別） | 綁成一個型別再傳遞 |
| Primitive Obsession | 以基本型別或字串代表值得擁有自己型別的領域概念 | 為該概念建立小型別 |
| Repeated Switches | 同一型別上相同的 `switch`／`if` 串在本次修改中重複出現 | 改用多型，或讓各處共用一個對照表 |
| Shotgun Surgery | 一個邏輯修改迫使 diff 中許多檔案分散修改 | 把一起變動的東西集中到一個模組 |
| Divergent Change | 一個檔案或模組因多個不相關的理由被修改 | 拆開，讓每個模組只因一個理由變動 |
| Speculative Generality | 為 spec 沒有的需求加入抽象、參數或掛鉤 | 刪除並內聯回去，直到真正的需求出現 |
| Message Chains | 呼叫端依賴不該依賴的 `a.b().c().d()` 長串導覽 | 把導覽藏到第一個物件的一個方法後面 |
| Middle Man | 類別或函式大多只是往下委派 | 移除它，直接呼叫真正的目標 |
| Refused Bequest | 子類別或實作者忽略或覆寫大部分繼承的內容 | 移除繼承，改用組合 |

- 每項異味發現必須指名異味並引用對應的 hunk。
- 每項異味發現必須標為判斷題（例如「可能的 Feature Envy」），不得標為硬性違反。

## Good Example

- 異味以「可能的」標成判斷題，指名異味、引用 hunk，並附修正方向。

- 判斷題：可能的 Feature Envy。`InvoicePrinter.format_total()` 讀取 `invoice.items`、`invoice.discount`、`invoice.tax_rate` 計算總額，卻沒用到自己的欄位。→ 把計算搬到 `Invoice`。

## Bad Example

- 同一 hunk 的異味被當成硬性違反，且沒有引用 hunk。

- 硬性違反：Feature Envy，必須重構。

# Rule 3 - 專案規範優先於異味基準

- 專案規範與異味基準衝突時，必須以專案規範為準。
- 專案規範明確認可的寫法，不得以異味回報。

## Good Example

- 情境：`CONTRIBUTING.md` 規定「controller 只負責轉呼叫 service，不得含商業邏輯」；`OrderController` 全部方法都只轉呼叫 `OrderService`，回報抑制 Middle Man。

- 未回報 Middle Man：`CONTRIBUTING.md`「controller 只負責轉呼叫 service，不得含商業邏輯」明確要求這種委派。

## Bad Example

- 同一情境仍以異味回報，與專案規範衝突。

- 判斷題：可能的 Middle Man。`OrderController` 只是轉呼叫 `OrderService`。→ 移除 controller，直接呼叫 service。

# Rule 4 - 工具已強制的項目必須略過

- 專案的 linter、formatter 或型別檢查已強制的項目，不得列入回報。

## Good Example

- 情境：專案以 `ruff` 設定行長 100 並在 CI 執行；回報略過行長，只列工具無法判斷的問題。

- 判斷題：可能的 Data Clumps。`create_invoice(street, city, zip_code)` 與 `ship_order(street, city, zip_code)` 都傳遞同一組地址參數。→ 綁成 `Address` 型別。

## Bad Example

- 同一情境把工具已強制的格式問題列入回報，佔用回報篇幅。

- `billing/invoice.py` 第 42 行超過 100 字元。
- `billing/invoice.py` import 順序不正確。
