# 隔離副本與重驗範圍

原始碼來自 [指定提交](https://github.com/openai/codex/tree/def35dcf1e9d26e96d542cbe87d9db15d088cb6b)。本次工作目錄為 `/tmp/goal2ac-501-W5H9RGA0`，屬暫存空間。正式證據保存在此目錄的子目錄。未覆寫安裝版。沒有投放入口。

1. [freeze](freeze) 列出來源壓縮檔、套件、控制器、工具鏈和鎖檔。官方版來自本機 npm 套件，版本檢查為 0.179.0。沒有獨立驗證官方二進位與指定提交的對應。只在準備階段取得公開來源與依賴，使用空白 HOME。ICU 和 V8 改取鎖定提交的淺層副本。[首次紀錄](early/prep.log)與[後續紀錄](early/more.log)保留。V8 預建庫和 binding 對照 [SHA-256](early/v8.sha)。
2. `base` 保留來源原樣。[首次建置](early/plain.log)因版本不同拒絕更新鎖檔。`inspect` 和 `edit` 共用 [181 行版本修正](version.patch)，外部依賴不變。只有 edit 套用 [16 個 Rust 檔案的修改](adapter.patch)。從乾淨來源根目錄可分別用 git apply --check 檢查。只在隔離副本使用。
3. [build](build) 使用 [offline](offline) 禁網、清空環境、停用增量編譯。需在隔離目錄準備 tool、home/cache、V8 兩檔及兩份來源。兩次編譯共用 target。建置有 rust-objcopy 找不到 libLLVM.dylib 的警告，無法確認已移除除錯資訊。不可將這些二進位當作正式版本。
4. 隔離測試從該暫存目錄使用 [run](run)。它用 [local.sb](local.sb) 限制到 localhost 的 39562 埠，禁止讀取使用者家目錄及專案磁碟。只有合成輸入、假 API key、檔案登入、獨立 HOME、CODEX_HOME、TMPDIR 和工作目錄。只執行 App Server stdio。測試腳本必須放到隔離目錄，另複製未修改的 [controller.py](../goal2ab/controller.py)。用不同批名，依序執行 [testset](testset)。參數為二進位路徑、新批名及 base 或 edit。不得直接從專案啟動假服務。
5. [bridge.py](bridge.py) 將 2AB 交付事件轉成本機許可。handshake 是建連許可，warmup 記為 disabled，inference 依傳輸和回合核發許可。這三個紀錄只代表本機交付。每批分母為 2，主要案例用第一個編號，停批後測試拒發第二個編號。沒有宣稱兩個都完成。工具回合檢查 thread、turn、call、名稱、參數與一次性物件。額外案例 ws_owner 共用 ws_tool 工具計畫，故障名稱由目錄與主機事件識別。
6. [fake.py](fake.py) 記錄 host、receipts 和 fields。[extra_fake.py](extra_fake.py) 增加連線上限、上下文超限、401 與假身分變更。[verify.py](verify.py) 逐欄比較正常案例。fields 以摘要保存欄位值，先替換工作目錄、UUID 與 ISO 時間。其他差異全列出。未保留原始推論內容、憑證、錯誤本體或模型推理。原始請求另有長度與摘要。比對範圍不含所有回覆欄位。
7. sender 內 connect、http、write 表示進入送端，frame_attempt、frame_return 包住 WebSocket 交付，flushed 表示完成 flush。stop 於落盤後記錄。receipts 由假服務獨立產生。請求計數不能證明下層封包或供應商執行次數。兩程序的 ns 各有起點，只用 wall 比較跨程序時間。notice 為控制器通知標記。證據清單只封存列出的檔案，不包含整份測試 HOME。

最終三版批名為 control、local、final，分別使用 npm 版、plain2、modified2。皆使用 plugins=false，另有 _extra 和僅適用研究版的 _http。早期 modified 沒有 Direct 防護。首次補丁見 [first.patch](early/first.patch)。最終補丁另加 http-client/src/transport.rs。隔離測試用的 [ac_private.rs](ac_private.rs) 和 [ac_direct.rs](ac_direct.rs) 從指定來源 codex-api/tests/clients.rs 擷取合成資料與請求建構，放在 edit/codex-rs/codex-api/tests 下，獨立於 CLI。建置用 cargo test --offline --locked -p codex-api --test ac_private --test ac_direct --no-run，執行使用 private_run 和 prestop_run。

[parallel.py](parallel.py) 使用 native_http/http_normal/config.toml 同一份合成設定。兩個 App Server 共用 stop。regular 批次的 host_check 是控制器拒絕重派的檢查，並未重啟宿主程序。verify.py 在原始隔離目錄讀取 notice 的時間戳記，複製後以 result.json 封存值為準。assertions.py 列出失敗欄位，空陣列僅表示該列檢查符合預期。工具失敗及宿主截止不要求 Rust 先寫 stop。重驗時不得把這些列等同於分支或全案通過。
