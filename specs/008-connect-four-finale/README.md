# 四子棋終局提醒

[開啟三種模式](http://127.0.0.1:5193/) · [啟動說明](../../connect-four/README.md) · [技術驗收](progress.md)

## 快速試玩

1. 選「與機器人對戰」。依序下第 4、6、5、7 欄。機器人會回第 4、4、3 欄。
2. 最後一顆停穩時，查看「你贏了！」提示、金色連線圈與勝方外框。預設能聽到四個上行音。
3. 等約四秒或按 Escape。確認勝方外框和四個亮圈仍在。按「再玩一局」回空盤。
4. 另一局依序下第 1、1、2、2 欄，聽聽機器人獲勝時的柔和收尾。

同機雙人依序下 1、2、1、2、1、2、1，玩家 A 直連四。線上雙人用一般與無痕視窗各開一頁，建房和加入後按準備，交替使用相同欄序。兩邊都會標示同一席位，原聊天室仍可使用。

右上角控制音效。設定減少動態時，浮卡直接出現，亮圈保持靜止。瀏覽器可能要求玩家操作後才能播放聲音。重整已結束房間時，只顯示結果與靜態標記。

## 畫面

- [桌面雙人](qa/win-1280.png) 與 [手機雙人](qa/win-390.png)
- [人機勝局](qa/robot-390.png)
- [線上桌面](qa/online-1280.png) 與 [線上手機](qa/online-390.png)

## 驗證方式

在 repo 根目錄執行以下命令。先確認測試埠 5192、8192、5194、8194、3309 可用且 Docker 已啟動。

```sh
docker compose -f connect-four/compose.online.yml --profile e2e up -d --wait mysql-e2e
(
  cd connect-four/frontend || exit 1
  npm run build &&
  node --test test/*.test.js &&
  npx playwright test --fully-parallel --workers 3 &&
  npx playwright test --config playwright.online.config.js --fully-parallel --workers 4
)
(cd connect-four/backend && mvn -B -Ponline-tests clean verify)
docker compose -f connect-four/compose.online.yml --profile e2e stop mysql-e2e
```

只停止本次啟動的測試資料庫。實際勝負由既有後端裁定。前端只查詢勝方連線供顯示。測試檢查聲音是否輸出，音色喜好由玩家確認。

## 2026-12-13 技術驗收

建置成功，152 項測試通過，沒有失敗或略過。後端一般 31、整合 55、前端單元 7、同機與人機 31、線上 28。後端 JaCoCo 行 922/1030、分支 386/500。前端以行為案例核對，未計算行覆蓋率。

390 px 浮卡停留 4002 ms，1280 px 為 4000 ms。兩者棋盤位移均為零。試玩入口實測人機勝局結尾音長 0.94 秒，畫面出現後的音訊取樣峰值 0.185。減少動態單獨開啟時全頁零動畫，仍有四個靜態亮圈及一段結尾音。技術驗收與[使用者試玩驗收](progress.md#使用者驗收通過)均已通過。

[量測與測試清單](qa/results.json) · [決策](decisions.md) · [規格收斂](convergence.md) · [設計參考](research.md)
