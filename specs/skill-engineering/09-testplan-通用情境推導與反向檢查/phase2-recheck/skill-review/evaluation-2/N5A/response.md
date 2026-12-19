已完成 P2-6 至 P2-7。首次查核存於 [findings.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-1kz9ben8/N5A/findings.md)，完整修訂存於 [revised.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-1kz9ben8/N5A/revised.md)，共保留 77 個案例。

BE-42 已改在 T0+30 秒落子。此時對手剛到期，輪到的玩家已暫離 29 秒、仍具資格。案例斷言回傳 `409 GAME_PAUSED`，已保存棋局仍未裁定且只有原先一手。

目前無需決定或核准。靜態檢查仍有 24 項正式模板格式差異。排程也可能先寫入裁定，掩蓋 HTTP 命令漏存的錯誤。修訂稿已記錄這項限制，待可隔離排程或辨識提交來源時重查。