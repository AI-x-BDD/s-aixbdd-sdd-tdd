# 首次失敗
機械 a01 為 63/64。A09 第 43 號預設兩頁，實際切成 13、6489、13 字的三頁。控制器正確拒絕缺頁，ValueError required_pages。保留 mechanical/a01/source.py、plan.json、results.jsonl 及所有事件。更正測試操作讀完三頁，另用新資料 a02 驗證，未改控制器。

放行審查後的開發工具 adjust.py 首次未能寫入候選唯讀 plan.json，衍生 decision 未定義、sim02 尚不存在，cut02 缺檔。首版保留在 candidate01/prior。完成開發期調整後另驗 sim02、cut03。a03 與 b02 的控制器重驗各自通過。未啟動任何真實位置。
