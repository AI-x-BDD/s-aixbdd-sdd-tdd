# Rule 1 - Java 依 Spring Boot 慣例分層

- Java 程式必須依 Spring Boot 慣例分成 `controller`、`service` 與 `domain`。
- 棋盤規則與機器人必須放在不依賴 Spring 的 `domain` 類別。

## Good Example

- 棋盤規則放在一般 Java 類別。機器人採同樣分層。

```java
package connectfour.domain;

public final class Board {
    public static final int COLUMNS = 7;
}
```

## Bad Example

- 棋盤規則放在 HTTP controller。

```java
package connectfour.controller;

@RestController
class GameController {
    private static final int COLUMNS = 7;
}
```

# Rule 2 - Vue 使用 Composition API 與 script setup

- Vue 元件必須使用 Composition API 與 `<script setup>`。

## Good Example

- 棋盤元件用 Composition API 宣告選取的欄。

```vue
<script setup>
import { ref } from 'vue'

const selectedColumn = ref(null)
</script>
```

## Bad Example

- 棋盤元件使用 Options API。

```vue
<script>
export default {
  data: () => ({ selectedColumn: null })
}
</script>
```

# Rule 3 - 測試名稱以案例編號開頭

- 測試名稱必須以 `testplan.md` 的案例編號開頭。

## Good Example

- 測試名稱開頭的編號可直接對照落子案例。

```java
@Test
@DisplayName("BE-01 空盤落到最底格")
void dropsToBottom() { /* 驗證落點 */ }
```

## Bad Example

- 把編號放在名稱最後。

```java
@Test
@DisplayName("空盤落到最底格 BE-01")
void dropsToBottom() { /* 驗證落點 */ }
```

# Rule 4 - 程式碼註解使用繁體中文

- 程式碼註解必須使用繁體中文。

## Good Example

- 註解用繁體中文說明判定順序。

```java
// 滿盤前先檢查連四。
```

## Bad Example

- 註解使用英文說明相同順序。

```java
// Check for a win before checking for a full board.
```
