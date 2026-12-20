建房與重送：C01 小明用新身分及暱稱建房 →□□□□□□□□□□□□□□□□□□□□□□□｜ FR-001/015，建房表單、B1 POST rooms、Service.create、Store.registerRoom/createRoom，members 首讀；
C02 建房成功回應遺失後以同一憑證及請求重送 →□□□□□□□□□□□□□□□｜ FR-016，B1、Service.create、Store.registerRoom；
C03 同一憑證及操作識別同時送不同目標或輸入 →□□□□□□□□□□□□□□□□□□□□｜ FR-016、D1 收據複合鍵，B1、Service.create/join、Store.registerRoom/joinRoom，members 首讀；
C04 暱稱空白或房碼未填 →□□□□□□□□□□□□□□｜ FR-001、UI §5，建房及加入表單、B1
加入與補位：C05 小華持有效碼加入一席房 →□□□□□□□□□□□□□｜ FR-001，加入表單、B1 POST rooms/join、Service.join、Store.joinRoom/addMember，members 首讀；
C06 已兩席的等候房遭第三人加入 →□□□□□□□□□｜ FR-002，B1、Service.join、Store.joinRoom、F1；
C07 查無的有效格式碼或已關房碼 →□□□□□□□□□｜ FR-002/007，B1、Service.join、Store.joinRoom、F1；
C08 小華及小美同時搶最後一席 →□□□□□□□□□□□□□□□｜ FR-002/016，B1、Service.join、Store.joinRoom/addMember，members 首讀；
C09 同一加入操作重送及回應遺失 →□□□□□□□□□｜ FR-016，B1、Service.join、Store.joinRoom；
C10 成員以新操作再次加入 →□□□□□□□□□□｜ B1 ALREADY_JOINED、FR-016，B1、Service.join、Store.joinRoom；
C11 打到暫停或終局時房外訪客以房碼替代原人 →□□□□□□□□□□□□｜ FR-011、B1，加入表單、Service.join、Store.joinRoom；
C12 等候房有人離開，剩餘成員已準備 →□□□□□□□□□□□□□□｜ FR-007，F1、B3 leave、Service.leave、Store.leave，members 首讀；
C13 等候房最後一位離開 →□□□□□□｜ FR-007，B3 leave 後 B1 join、Service.leave、Store.leave；
C14 離開等候室成功後原請求重送或舊憑證嘗試操作 →□□□□□□□□□□□□□□□□□｜ FR-007/016，B3 leave/sync、Service.leave/sync、Store.leave/sync
準備：C15 雙人房一方準備 →□□□□□□□□□□□□□□□□□□□｜ FR-003，F1、B1 ready、Service.ready、Store.ready，members/savedGame 首讀；
C16 第二席準備，分別控制兩位為先手 →□□□□□□□□□□□□□□□□□□□｜ FR-003，F1、B1 ready/sync、Service.ready、Store.ready/createGame，savedGame 首讀；
C17 準備同時、重送或合法新操作再準備 →□□□□□□□□□□□□□□□□｜ FR-003/016，B1、Service.ready、Store.ready，moves/savedGame 首讀；
C18 房外身分試準備 →□□□□□□□｜ FR-016，B1、Service.ready、Store.ready
行棋、同步與顯示：C19 當前玩家在空欄及非滿欄落子 →□□□□□□□□□□□□□□□□｜ FR-004/005，F2、B2 moves、Service.play、Store.play/addMove、OnlineRoom.play，moves 首讀；
C20 同一手同時提交兩次或成功未收到後重送 →□□□□□□□□□□□□□｜ FR-016/SC-003，B2、Service.play、Store.play，moves 首讀；
C21 同一先手同時送不同操作識別但同一手、不同欄 →□□□□□□□□□□□□□□□□□□□｜ FR-005/016，B2、Service.play、Store.play，moves 首讀；
C22 非當前玩家送合法欄與下一手 →□□□□□□□□□□□□□□□□□□□｜ FR-005，B2、Service.play、Store.play、OnlineRoom.play、F2；
C23 當前玩家送舊手或舊局 →□□□□□□□□□□□□□□□□□□□｜ FR-005、B2，Service.play、Store.play、OnlineRoom.play 可測手數，F2；
C24 第 3 欄已有 5 顆而當前人再下第 3 欄 →□□□□□□□□□□□□□□□□□□□□□□□｜ FR-005，B2、Service.play、Store.play、OnlineRoom.play、F2；
C25 當前玩家送欄 0 或 8 →□□□□□□□□□□□□□□□□□□□□□□□｜ FR-005，B2、Service.play、Store.play、OnlineRoom.play、F2；
C26 終局後嘗試新落子 →□□□□□□□□□□｜ FR-005/006/016，B2、Service.play、Store.play、OnlineRoom.play、F2；
C27 房外有效憑證送棋 →□□□□□□□□□□｜ FR-016，B2、Service.play、Store.play；
C28 送出落子但成功回應延遲，對手先收到較高 revision 後再收到同房舊盤 →□□□□□□□□□□□□□□□□□□□｜ FR-004、UI §3.4–5，F2/B3 sync 與瀏覽器回應時序；
C29 已切換到新房才收到前一房回應 →□□□□□□□｜ UI §3.4，F1/F2/B3；
C30 本機兩頁前景，一方成功確認非終局落子 →□□□□□□□□□□□□□□□□□｜ NFR-001/SC-002，F2、B2/B3
正常終局與持久化：C31 雙頁從建房到欄 1/2 交替七手 →□□□□□□□□□□□□□□□□｜ US1 Independent Test、FR-001/003/004/006、SC-001，F1/F2、B1–B3；
C32 橫向連四、兩個方向的斜連四 →□□□□□□□□□□□｜ FR-006，OnlineRoom.play/snapshot、B2、Service.play、Store.play，savedGame 首讀；
C33 第 42 手滿盤且無連四 →□□□□□□□□｜ FR-006，OnlineRoom.play/snapshot，B2、Service.play、Store.play；
C34 第 42 手同時滿盤及連四 →□□□□□□｜ FR-006，OnlineRoom.play/snapshot，B2、Service.play、Store.play；
C35 終局棋步與離開競爭，先落子或先離開 →□□□□□□□□□□□□□□□□□□□□□｜ FR-006/008/016，B2/B3、Service.play/leave、Store.play/leave、OnlineRoom.play/resign；
C36 落子和收據提交中斷，或提交後失去回應 →□□□□□□□□□□□□□□□□□□□｜ FR-015/016、D1/D2，B2、Service.play、Store.play，moves/savedGame 首讀；
C37 服務重啟後原身分讀終局 →□□□□□□□□□□□□｜ FR-011/015/016，F3、B3、Service.sync、Store.sync，savedGame 首讀
離開與暫離：C38 正在下棋或暫停且雙方未過期時，仍具資格成員主動離開 →□□□□□□□□□□□□□□｜ FR-008、B3 leave，F3、Service.leave、Store.leave、OnlineRoom.resign；
C39 已終局主動離開、重送或另一席也離開 →□□□□□□□□□□□□□□□□□｜ FR-008/016、B3 leave，Service.leave、Store.leave，savedGame 首讀；
C40 同一對局對手未同步至 4.999 秒，當前在線者嘗試走棋 →□□□□□□□□□□□□□｜ FR-009，B2、Service.play、Store.play、OnlineRoom.away/evaluate；
C41 同前提至 5 秒或 5.001 秒，當前在線者送有效落子 →□□□□□□□□□□□□｜ FR-009，F3、B2、Service.play、Store.play、OnlineRoom.evaluate，B3 sync/Store.assessRooms 也可暫停；
C42 暫離且未到期的原人送合法落子或發訊息，或在仍有資格時離開 →□□□□□□□□□□□□□□□□□□□□□｜ FR-008–010/012，B2/B3 leave/B4、Service.play/leave、Store.play/leave，members 首讀；
C43 在線未過期的成員各自正常落子或發訊息 →□□□□□□□□□□□□□□□□□□□□□｜ FR-010/012，B2/B4、Service.play、Store.play，members 首讀；
C44 明確兩席最後在線時間，Clock 到門檻而無其他請求，定時評估失敗後下一次重判 →□□□□□□□□□□□□□□□□｜ plan B3、D2/D3、FR-010/015，Store.assessRooms，排程器為另一寫入者，members/savedGame 首讀
返回、逾時與裁定：C45 先前落一手後隔離對手，兩席皆未過期，原人 29.999 秒同步且對手在線 →□□□□□□□□□□□□□｜ FR-009–011、SC-004，F3、B3 sync、Service.sync、Store.sync、OnlineRoom.checkIn；
C46 兩席皆 away 未過期，一方先同步 →□□□□□□□□□□□□□□□□□□□□□｜ FR-009/010，B3、Service.sync、Store.sync、OnlineRoom.checkIn；
C47 HTTP 停止後同庫重啟，分別在期限內及期限已屆後以原人同步 →□□□□□□□□□□□□□□□□□□□□□□□｜ FR-010/011/015、SC-004，F3、B3、Service.sync、Store.sync，members/savedGame 首讀；
C48 正好 tA+30 秒已過期者同步，對手在線 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-010、B3 sync、Service.sync、Store.sync、OnlineRoom.checkIn/evaluate，savedGame/members 首讀，Store.assessRooms 也可裁定；
C49 正好 tA+30 秒逾期者同步，對手仍 away 且未到期 →□□□□□□□□□□□□□□｜ FR-010，B3、Service.sync、Store.sync、OnlineRoom.checkIn，首讀 savedGame/members；
C50 A 已到期且 B 尚可返回的等待狀態，B 原身分同步 →□□□□□□□□□□□□□□□□｜ FR-010，B3、Service.sync、Store.sync、OnlineRoom.checkIn，savedGame/members 首讀；
C51 雙席同時到期或等待至最後一席到期 →□□□□□□□□□□□□□□□□□□□□｜ FR-010/016，B3、Service.sync、Store.sync/assessRooms、OnlineRoom.evaluate/checkIn，savedGame/members 首讀；
C52 Online A 到期而另一席已藉同步維持在線的瞬間，輪到已過期者送有效棋 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-005/010、OpenAPI info/moves，B2、Service.play、Store.play、OnlineRoom.evaluate/play，B3 sync/assessRooms 可寫，savedGame/members/moves 首讀；
C53 同前提改由仍在線且輪到的對手發同類棋 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-005/010、OpenAPI info/moves，B2、Service.play、Store.play、OnlineRoom.evaluate/play，B3 sync/assessRooms 可寫，savedGame/members/moves 首讀；
C54 到期者離開，對手在線 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-008/010、OpenAPI info/leave，B3、Service.leave、Store.leave、OnlineRoom.evaluate/resign，sync/assessRooms 可寫，savedGame/members 首讀；
C55 到期瞬間由仍在線的對手離開 →□□□□□□□□□□□□□□□□□□□□□｜ FR-008/010、OpenAPI info/leave，B3、Service.leave、Store.leave、OnlineRoom.evaluate/resign，sync/assessRooms 可寫，savedGame/members 首讀；
C56 已到期者送合法訊息且對手在線 →□□□□□□□□□□□□□□□□□□□□□□□｜ FR-010/012/016、OpenAPI info/messages，B4 POST、B4 GET 可讀訊息，savedGame/members 首讀，sync/assessRooms 可寫；
C57 另一席在線且合法傳訊，對手剛到期 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-010/012、OpenAPI info/messages、spec 入房前提，B4 POST/GET，savedGame/members 首讀，sync/assessRooms 可寫；
C58 尚未反映的雙席到期，以落子、離房或傳訊先觸發 →□□□□□□□□□□□□□□□□□□□□□｜ FR-010、OpenAPI info，B2/B3/B4、Service.play/leave、Store.play/leave、OnlineRoom.evaluate，savedGame/members 首讀；
C59 A 過期而 B 仍在重連期限內離線，已過期 A 先落子、離開或傳訊 →□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-010、OpenAPI info，B2/B3/B4、Service.play/leave、Store.play/leave、OnlineRoom.evaluate，members/savedGame/moves 或 GET messages 首讀；
C60 等待另一席返回期間，B 離線尚未逾期，送落子、傳訊或主動離開 →□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-008–010/012、B2/B3/B4，Service.play/leave、Store.play/leave、OnlineRoom.evaluate/resign，savedGame/members 首讀；
C61 未裁定狀態剛到期時單獨定時評估 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ plan B3、FR-009/010，Store.assessRooms、OnlineRoom.evaluate；公開同步及各相關指令也可能觸發，但觀測用 members/savedGame；
C62 一手已裁定勝負後進到第 30 秒再同步或操作 →□□□□□□□□□□□｜ FR-006/010/016，B3、Store.assessRooms/sync、Service.sync、OnlineRoom.evaluate，savedGame 首讀；
C63 原憑證失去後以房碼加入或以房外 Bearer 同步 →□□□□□□□□□□□□□□｜ FR-011/016、B1/B3、F3，Service.join/sync、Store.joinRoom/sync
聊天與恢復：C64 等候、對局及終局的原席合法發送 →□□□□□□□□□□□□□□□□□□□□｜ FR-012–015、spec 入房前提，F4、B4 POST/GET、B3 sync；
C65 1／99／100 個 Unicode 碼位且非純空白與含補充平面字的第 100 碼位 →□□□□□□□□｜ FR-013、B4 POST/GET、F4；
C66 101 個碼位、純空白或空字串 →□□□□□□□□□□□□□□□□□□□□｜ FR-013，B4 POST/GET、F4；
C67 不同房成員與第三頁持房碼 GET 或 POST 目標房 →□□□□□□□□□□□□｜ FR-013/016、SC-005，B4、B3 sync、F4，原席 GET 首讀；
C68 兩個合法送出重疊 →□□□□□□□□□□□□□□□□□｜ FR-012/016、D4，B4 POST/GET；
C69 同一訊息同時送兩次或回應遺失後同鍵重送 →□□□□□□□□□□□□□□｜ FR-016、B4 POST/GET；
C70 相同憑證及鍵改送不同正文 →□□□□□□□□□□□□｜ FR-016、B4 POST/GET；
C71 有效成員送出後 GET 訊息 →□□□□□□□□□□□□□□□｜ FR-010/012/015、B4 GET，members/savedGame 首讀；
C72 小明與小華各送一則，第三頁驗隔離，原頁重整 →□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ US3 Independent Test、FR-012/013/015、SC-004/005，F4、B4、B3；
C73 送出 <b>將軍</b> →□□□□□□□□□□□□□□□□□□□｜ FR-014，F4、B4；
C74 同庫重啟讀回有棋步及終局的房內聊天 →□□□□□□□□□□□□□□□□｜ FR-015、SC-004，B4 GET、B3 sync、F3/F4，savedGame 首讀；
C75 訊息與收據提交中斷 →□□□□□□□□□□□□□□□□□｜ FR-015/016、D1/D4，B4 POST/GET
既有模式與視覺：C76 選同機雙人落兩手 →□□□□□□□□□□□□□□｜ FR-017，F1 既有模式選單及棋盤；
C77 選人機並下第一手 →□□□□□□□□□□□□□□□□□□□｜ FR-017，F1 既有模式選單及棋盤；
C78 開線上房及雙人棋盤 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-018、UI §2，F1/F2
