已完成 P2-6、P2-7。先保存 [首次查核結果](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/N5A/findings.md)，再產出 [完整修訂規劃](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/N5A/revised.md)。已核對輸入與專案檔案的雜湊均未變更。

[BE-42](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/N5A/revised.md:794) 保留第 29 秒的原案例，補上第 30 秒對手恰好到期、落子方仍可重連但尚未返回的資料組。兩組都應回 `409 GAME_PAUSED`，棋局維持一手且無勝方。

沒有待決的業務閘門。實際測試尚未執行。若要證明是哪個操作保存了裁定，仍需排程隔離或能辨識寫入者與順序的證據。[風險與未涵蓋](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/N5A/revised.md:1217)