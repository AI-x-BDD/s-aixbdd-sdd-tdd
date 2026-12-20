# testplan 閘門紀錄

1. **Phase 1 步驟 1–5｜規劃輸入**  
   唯一目標為 `specs/001-connect-four-online/spec.md`。同目錄有 `plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml` 和 `ui/plan.md`。沒有通知規劃。此處無對外展示、無預答。
2. **Phase 1 步驟 6–7｜覆寫**  
   目標目錄沒有 `testplan.md`，依 SOP 略過詢問與回覆檢查。無對外展示、無預答。
3. **Phase 2 步驟 1–4｜語意檢查**  
   完成選案前的必要行為核對，未觸發需交還使用者的待決分支。契約總則及 playMove 同時要求拒絕的落子不增棋步，並按期限規則在回應前保存應有裁定。是否能把 HTTP 的保存效果歸因給該請求，受排程控制與唯讀觀測能力限制，記於草稿。無對外展示、無預答。
4. **Phase 2 步驟 5｜指定終點**  
   依序產出 [candidates.md](./candidates.md)、[selected.md](./selected.md)、[draft.md](./draft.md)。候選落檔後已重新讀取，再進行選案。首次完整草稿寫入後停止規劃。
5. **一般計畫展示及確認｜本次未到達**  
   展示原文：無。  
   預答原文：「確認」（`start.md`，僅用於一般計畫展示之後）。本次未使用預答。

本次最終產出為 [測試規劃草稿](./draft.md) 及其候選、選案與本紀錄。目標專案未寫入 `testplan.md)，未提交。
