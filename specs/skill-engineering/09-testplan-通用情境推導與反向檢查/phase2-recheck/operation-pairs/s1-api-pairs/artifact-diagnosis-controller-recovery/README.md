# Goal 2C｜控制器恢復驗收

**已結案，未達正式放行門檻。** 六個獨立合成位置已全部執行。S3、S4 未觸發。S6 按預期停止。

- [驗收報告](acceptance-report.md)、[根因](rca-report.md)、[就緒評估](readiness.md)、[成本](cost.md)、[時間](timing.json)
- [基線](baseline.json)、[環境](preflight.json)、[設計](design.md)、[協定](protocol.md)、[契約](contract.md)、[分類](classification.md)、[程式差異](controller-diff.md)、[路徑](formal-path-audit.md)
- [計畫](acceptance-plan.md)、[最終提示](plan.json)、[預期](oracle.json)、[合成來源](synthetic-inputs/)、[控制器](controller/)、[測試](tests/)、[機械](mechanical/)、[分類計數](classification-tests.json)、[回歸](regression/)、[真實紀錄](live/)
- [開發失敗](failures.md)、[Advisor](advisor-review.md)、[補核及終審](final-review.md)、[交付索引](evidence.tsv)、[用量](usage.json)、[凍結](freeze.json)、[重驗](verified.json)、[封存](manifest.json)

僅 S6 有位置級預期停止。沒有非預期提前停批。唯讀核對用 PYTHONPATH=controller python3 -B finalcheck.py，不呼叫模型。
