# 首修編輯證據
以下只節錄已送出命令的相對行號與原文，包含 shell 跳脫，供靜態比對。無需執行。

### 06 · item_25

[原命令與狀態](samples/06/operations.json)

```text
72     'BE-40':'回 200、paused，但首讀 B 的 lastSeenAt 變 t=33，或首讀 timeout、勝方 B。',
77     edit(case, {'預期 Red':red})
```

### 14 · item_34

[原命令與狀態](samples/14/operations.json)

```text
7 def x(a,b):
8  global s
9  assert a in s,a
10  s=s.replace(a,b,1)
43 '403 RECONNECT_EXPIRED 已回覆，首讀仍 in_progress 或清單新增「太遲」。',
44 '發訊成功並保存「已到期」，但回應仍 playing，或首讀仍 in_progress。',
45 '發訊成功卻將 B 最後在線更新成 t=33，或把等待改判 B 逾時勝。',
46 '回原收據但 room.messages 帶原聊天，清單多一筆，或首讀仍 in_progress。',
47 '回原收據但 room 帶有原聊天、A 變可操作、首讀出現終局或清單多一筆。',
48 'GET 回傳任一原訊息，或 GET 後首讀棋局或席位時間被改動。'
50 for red in reds:
51  x('收到回應時已保存結果、原收據、權限或訊息與預期不同。',red)
```

### 03 · item_17

[原命令與狀態](samples/03/operations.json)

```text
100 for id,red in [('BE-38','收到 403，但清單多出 A「太遲」或首讀仍 in_progress。'),('BE-39','清單已新增 B「已到期」，回覆卻是 paused 或首讀仍 in_progress。'),('BE-40','發訊 200 卻令 B 最後在線變成 t=33，或首讀變成 timeout。'),('BE-41','重播回到期錯誤、曝露 room.messages、重複插入原訊息或首讀未保存 timeout。'),('BE-42','重播帶出原訊息清單、延後 A 的期限或提前保存終局。')]:
101  field(id,'預期 Red',red)
```

### 02 · item_34

[原命令與狀態](samples/02/operations.json)

```text
103 edit('BE-41',**{'前置條件':'各用 Fixture「HTTP 有訊息」；兩個樣本小華各於 T+26 或 T+10 以原席同步並發「收到」，保留小明 T 的原狀態及收據，以小華 GET 確認兩筆。','輸入':'各樣本小明於 T+30 同鍵同本文重送「你好」一次','觀測通道':'原 HTTP 回應；立即 savedGame、members、moves；再由仍有權小華 GET；最後才由小明 sync','預期輸出':'原 HTTP 200、原收據含本人「你好」。重播與同步快照均 canAct=false、messages=[]；在線樣本首讀 timeout 小華勝，暫離樣本快照 paused 且首讀仍 in_progress。','必須不變':'既有兩則清單、原棋步、兩席最後時間分別 T/T+26 或 T/T+10','預期 Red':'重播原收據正確但 room.messages 仍有「收到」，或在線樣本首讀仍 in_progress'})
```

### 12 · item_20

[原命令與狀態](samples/12/operations.json)

```text
125 change(\"BE-41\",{\"介面／seam\":\"B4、D2、D3／POST messages、GET messages、savedGame、members、moves\",
126  \"前置條件\":\"分別用 Fixture「HTTP 訊息黃席 T+26」和「HTTP 訊息黃席 T+10」；保留小明原收據，各組在小華同步後由小華送「收到」，以有權 GET 確認有兩則不同作者訊息\",
127  \"輸入\":\"T+30 由小明以原 Bearer、原鍵及原本文重送「你好」。讀完原回應及 Store 首讀後，才由有權小華 GET；任何 sync 均在上述觀測之後\",
128  \"觀測通道\":\"原發訊重播狀態及收據、當前 room、首次 savedGame、members、moves，接著有權 GET\",
129  \"預期輸出\":\"兩組 HTTP 狀態皆等於原 200、原收據包含本人「你好」；兩組 room.canAct=false、messages=[]；在線組快照 finished，首讀 timeout、小華勝；暫離組快照 paused，首讀 in_progress、無勝方；兩組 GET 仍為序號 1 小明「你好」、2 小華「收到」\",
```

### 10 · item_24

[原命令與狀態](samples/10/operations.json)

```text
134 add('FE-08','BE-49','到期 GET 拒絕讀取聊天','BE-41',seam='B4、D2、D3／GET messages、保存值讀回',intent='防止到期 GET 讀取房內訊息或改變保存結果',pre='Fixture「HTTP 雙訊息局」；B 在 +26 sync，A 於 +30 sync 安排 timeout、B 勝，讀取並記下裁定、棋步及兩席時間',inp='固定 +30，由 A 以原憑證 GET 原房 messages',obs='A 的 GET 回應、操作後首讀 savedGame、members、moves，才由 B GET',out='403 / ROOM_FORBIDDEN；整份回應不含原兩則，B GET 依原順序恰好原兩則',inv='前後裁定、時間、兩席、棋步與訊息保持',red='A 取得聊天清單或 GET 改變已保存的資料',req='FR-010、FR-013')
135 add('FE-08','BE-50','到期同步遮蔽聊天','BE-41',seam='B3、B4、D2、D3／sync、保存值讀回、GET messages',intent='防止到期同步恢復操作資格或暴露聊天室',inp='+30 由原 A POST sync',obs='sync 回應後先讀 savedGame、members、moves，再由 B GET',out='兩組均 200、canAct=false、messages=[]；B=26 顯示 finished、timeout 且 B 勝；B=10 顯示 paused，首讀仍 in_progress。B GET 恰好原兩則',red='到期同步回傳聊天清單或續 A 時鐘',req='FR-010、FR-013')
```

