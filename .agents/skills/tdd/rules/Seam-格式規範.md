# Rule 1 - seam 必須是公開邊界

- 每個 seam 必須是能觀察行為、不需伸入內部的公開介面，例如模組的匯出函式、類別的公開方法、HTTP 端點或 CLI 命令。
- 不得把私有方法、內部輔助函式或內部資料結構列為 seam。

## Good Example

- 購物車結帳功能以公開的 `checkout(cart, paymentClient)` 作為 seam。

| seam | 介面 |
| ---- | ---- |
| 結帳 | `checkout(cart, paymentClient)` 回傳的 `status` |

## Bad Example

- 同一個結帳功能，把內部用來計算折扣的私有函式列為 seam。

| seam | 介面 |
| ---- | ---- |
| 折扣計算 | `_applyDiscountRules(items)` |

# Rule 2 - 每個 seam 必須說明能抓到與抓不到的問題

- seam 清單中的每個 seam 必須附一行說明，同時寫出在這個 seam 測試能抓到的問題與抓不到的問題。

## Good Example

- 結帳 seam 同時說明能抓到與抓不到的問題。

| seam | 能抓到 | 抓不到 |
| ---- | ------ | ------ |
| `checkout(cart, paymentClient)` | 金額計算錯誤、付款失敗未回報 | 付款閘道真實 API 的格式變更 |

## Bad Example

- 同一個結帳 seam 只寫測試目標，沒有說明抓不到的問題，使用者無法評估風險。

| seam | 說明 |
| ---- | ---- |
| `checkout(cart, paymentClient)` | 測試結帳 |

# Rule 3 - seam 必須集中在關鍵路徑與複雜邏輯

- seam 清單必須涵蓋本次需求的關鍵路徑與含分支或計算的複雜邏輯。
- 不得為每個 edge case 或簡單的取值、設值另立 seam；這類行為應在所屬 seam 的行為清單中處理。

## Good Example

- 結帳需求只列出結帳與退款兩個 seam，空購物車放在結帳 seam 的行為清單中。

| seam | 依序要驗證的行為 |
| ---- | ---------------- |
| `checkout(cart, paymentClient)` | 有效購物車結帳成功；付款失敗時回傳 `failed`；空購物車拒絕結帳 |
| `refund(orderId)` | 已付款訂單可退款 |

## Bad Example

- 同一個結帳需求，為每個 getter 與 edge case 各立一個 seam，測試心力分散在不重要的地方。

| seam | 依序要驗證的行為 |
| ---- | ---------------- |
| `cart.items` | 回傳陣列 |
| `cart.isEmpty()` | 空購物車回傳 `true` |
| `checkout` 空購物車 | 拒絕結帳 |
| `checkout` 有效購物車 | 結帳成功 |
