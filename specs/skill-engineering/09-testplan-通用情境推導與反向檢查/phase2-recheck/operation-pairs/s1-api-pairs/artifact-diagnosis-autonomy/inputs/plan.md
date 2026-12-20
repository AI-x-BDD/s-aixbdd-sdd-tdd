# 系統介面盤點
| 編號 | 介面 | 端點類型 |
|---|---|---|
| D1 | 站台快照 | 資料庫函式 |
| B1 | 開始寄存 | HTTP |
| B2 | 寄存詳情 | HTTP |
| B3 | 延長期限 | HTTP |
| B4 | 領回物品 | HTTP |
| B5 | 到期整理 | 公開函式 |
| U1 | 寄存台 | 畫面 |

D1 Station.snapshot()；B5 Station.sweep() 與 Station.runSweep(view,minute,on)。
本功能為會員自助寄存台；開發順序依賴由開始寄存到資格判斷及領回。站台管理端僅使用既有設定。