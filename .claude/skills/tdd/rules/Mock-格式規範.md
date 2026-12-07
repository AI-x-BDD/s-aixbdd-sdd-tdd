# Rule 1 - 只在系統邊界 mock

- 測試只能 mock 系統邊界：外部 API（付款、寄信等）、資料庫、時間與亂數、檔案系統。
- 資料庫與檔案系統應使用測試用的真實資源（例如測試資料庫、暫存目錄）；真實資源無法在測試中建立時，才可以 mock。
- 不得 mock 專案自己的類別或模組、內部協作者，或任何專案自己控制的程式碼。

## Good Example

- 只替換付款閘道這個外部 API，`checkout` 與購物車都走真實程式碼。

```typescript
test("user can checkout with valid cart", async () => {
  // Arrange
  const paymentClient = { charge: async () => ({ ok: true }) };
  const cart = createCart();
  cart.add(product);

  // Act
  const result = await checkout(cart, paymentClient);

  // Assert
  expect(result.status).toBe("confirmed");
});
```

## Bad Example

- 同一個結帳情境，mock 了專案自己的 `paymentService` 內部協作者，並斷言它被呼叫。

```typescript
test("checkout calls paymentService.process", async () => {
  // Arrange
  const mockPayment = jest.mock(paymentService);

  // Act
  await checkout(cart, payment);

  // Assert
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

# Rule 2 - 系統邊界的依賴必須從外部傳入

- 實作中使用系統邊界依賴的函式或類別，必須以參數或建構子接收該依賴（dependency injection）。
- 不得在函式內部自行建立系統邊界的用戶端，或直接讀取環境變數取得其設定。

## Good Example

- 付款用戶端由呼叫者傳入，測試可以直接傳入替身。

```typescript
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}
```

## Bad Example

- 同一個付款函式在內部建立 `StripeClient`，測試無法替換。

```typescript
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

# Rule 3 - 外部操作必須各自有獨立函式

- 包裝外部服務時，每個外部操作必須有一個獨立函式（SDK 風格），讓每個 mock 只回傳一種形狀。
- 不得只提供一個以參數決定端點的通用 fetcher，使 mock 需要依參數分支回傳。

## Good Example

- 每個端點各有一個函式，測試只替換本次會用到的函式，不需要條件判斷。

```typescript
const api = {
  getUser: (id) => fetch(`/users/${id}`),
  getOrders: (userId) => fetch(`/users/${userId}/orders`),
  createOrder: (data) => fetch("/orders", { method: "POST", body: data }),
};
```

## Bad Example

- 同一組 API 只有一個通用 `fetch`，mock 必須依 `endpoint` 分支回傳不同形狀。

```typescript
const api = {
  fetch: (endpoint, options) => fetch(endpoint, options),
};
```
