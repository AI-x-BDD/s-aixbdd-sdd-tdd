# 2B 至 2C
完整程式差異見候選目錄 delta.diff，新增測試與控制端入口均列入。custody、stats 原樣。access 與 classifier 負責參數、狀態與唯一變體，A01–11 防止誤判。rpc 記錄送出並約束截止與身分，evidence 核回傳、用量及必要頁，A08–12 測斷線。trials 取消舊生成器與歷史入口，以新清冊全部文件為必要來源。verify 保留逐版比對，依事件名稱取得 sealed，移除歷史資料入口。common 僅留共用工具。scheduler、budget、package、judge 僅攜入離線排程、成本、投影及階段定義，不攜入舊正式投放與評分入口。B01–12 測回歸。控制器新增成本為逐次完整性驗證與拒絕後額外請求。拒絕回覆可能改變注意力，須分開記錄。
