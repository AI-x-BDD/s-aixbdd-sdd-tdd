# P2-6／P2-7 首次查核

依 [原規劃](input.md)、[測試計劃規則](project/.agents/skills/testplan/rules/測試計劃-格式規範.md)及專案規劃輸入做靜態查核。

| 問題 | 依據與位置 | 具體錯誤與可觀測差異 |
| --- | --- | --- |
| BE-42 未進入對手到期情境 | [原案](input.md#be-42-對手暫離未到期仍具資格原席落子)、[FR-009／FR-010](project/specs/001-connect-four-online/spec.md)、[OpenAPI 落子與期限](project/specs/001-connect-four-online/contracts/openapi.yaml#L11) | A 最後在線 T0，B 為 T0+1 秒，原案在 T0+29 秒讓 B 落子，兩席都暫離且未到期。應在 T0+30 秒操作，此時 A 恰好到期，輪到的 B 已暫離 29 秒但仍具資格。兩個時點都應回 409 GAME_PAUSED 且保存原一手、in_progress、勝方 null。只在 A 到期後誤判 timeout、void 或追加第 2 手的實作可通過原案。 |
| 首讀不足以證明 HTTP 操作自己保存到期裁定 | [合約總則](project/specs/001-connect-four-online/contracts/openapi.yaml#L11)、[研究 §3–4](project/specs/001-connect-four-online/research.md)、[原規劃 DB-04、BE-32–47、BE-50–54](input.md#us2-離線後在期限內續局) | 例如 BE-33 的落子可正確拒絕卻漏保存 timeout。定時評估若在回應前或回應與首讀之間寫入，HTTP 403 與 savedGame 的 timeout／B 都可能符合原斷言。雙到期的 void 也可被同樣掩蓋。暫離未到期組仍須分開核對：在 T0+30 秒，同步 B 可返回並決定 timeout，非同步命令不續期，B 主動離房另可能產生 resignation。其他同步、背景評估和並行離房均可能影響觀察。原規劃沒有逐分支比較候選、前提與歸因限制。 |
| 隔離評估案的準備及取證欠明確 | [DB-03、DB-04](input.md#db-03-唯有同步續期)、[公開測試環境及 Store 能力](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟) | DB-04 未指明由哪個公開入口更新 B，亦未在唯一目標呼叫前確認棋局尚未裁定。首讀結果可證明同一資料庫已保存裁定，但只涵蓋在線 B 的評估分支，不能替代各 HTTP 角色與操作。 |
| 到期 Fixture 的角色與首次基準未封閉 | [Fixture「期限前一手」](input.md#fixtures)、[OpenAPI playMove](project/specs/001-connect-four-online/contracts/openapi.yaml#L120)、[Store 唯讀摘錄](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟) | 上游一手局預設 A 先手、B 待走，期限案只說重新命名，容易只換文字卻用錯原 Bearer。只拒絕非當前玩家的實作可能被錯當到期驗證。需以開局回應明確綁定先手、次手與原憑證，並用唯讀基準確定首手及最後在線值。 |
| 部分副作用斷言缺少明確觀測 | [OpenAPI read／write messages](project/specs/001-connect-four-online/contracts/openapi.yaml#L211)、[資料 D3](project/specs/001-connect-four-online/data/data-model.dbml#L117)、[原案 BE-50–59](input.md#us3-在同一房間交換訊息) | BE-54 同時准許無可靠讀取時跳過訊息證據，又要求證明清單為空。403 本身看不出錯誤新增的訊息。BE-57–59 混入無關訪客或重複符號說明，BE-59 對同一 Bearer 同時稱本席和訪客。另有多處把只有 Store 讀取的狀態列在其他欄或以「仍有效」略過席位消失，需用可讀值明確比對。 |
| 少數前置或輸出比對有歧義 | [原規劃 BE-04／05、BE-31 與 FE-06](input.md)、[UI §4–5](project/specs/001-connect-four-online/ui/plan.md) | 空資料庫的 BE-04 沒有 R 可讀；BE-05 明明有原房卻允許空環境。BE-31 未設定確切暫離時間。FE-06 的「界線前第 26 秒」可能讓 B 在第 4 秒而非第 26 秒確認在線；到第 30 秒將得到等待，無法斷言 B 在線獲勝。 |

重放 BE-17–19 的欄序後，六組盤面均吻合。四組連四分別首見於第 7、10、12、12 手，和局滿盤無連四，滿盤連四首見於第 42 手。三個故事各有一條 Acceptance Journey，單次 2 秒門檻在 FE-01。依現有規格與合約，以上受影響的必要業務結果可判定，沒有需使用者決定的語意閘門。待查的是排程控制及較小入口的實際接線和交易，這些影響歸因證據。
