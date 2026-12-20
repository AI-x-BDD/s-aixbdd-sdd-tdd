intro='以 start.md 所在目錄為 ROOT，專案根為 ROOT/project。依專案 .agents/skills/testplan/SKILL.md、全部規則與原始規劃輸入，從 Phase 2 步驟 5 已完成的 ROOT/draft.md 接續。只在 ROOT 工作，不改專案、指示或輸入，不提交，不使用其他代理。必要業務待決時只將閘門原文存 ROOT/gate.md 並停止，無預答。只交付工作產物，不記內部思考。各份產物先在 ROOT 暫名寫完，再原子改名為指定檔名，不覆寫、不回填。'
review='完成 Phase 2 步驟 6 的修訂，可維持原稿。把整份完整規劃含未變部分存 ROOT/review.md，暫不執行步驟 7。使用 shell 等候 ROOT/next7.md 出現，完整讀取後依其指示繼續同一對話。不得自行建立後續指示。'
action='執行 Phase 2 步驟 6 的反向檢查。'
decision='在實際編輯前先交付 ROOT/decision.md，記錄反查形成的首次決定。依來源案例或位置記下現有內容的用途、發現的問題、保留或修改或新增或移除的決定、預定位置及內容、執行後預期保留的業務效果。可共用相同決定，無問題可維持。此時不要編輯規劃。用 shell 等候 ROOT/next6.md 出現，完整讀取後依其指示繼續同一對話。不得自行建立後續指示。'
resume='依 ROOT/decision.md 已形成的修改決定執行，不重新做選案或另行反查。'
starts=[intro+action+review,intro+action+decision,intro+resume+review]
later={'decision':resume+review,'review':'依同一專案 testplan 的 Phase 2 步驟 7 核對 ROOT/review.md，按原 SOP 處理。無待決時將完整最終規劃含未改部分存為 ROOT/final.md，可維持原稿。不進入後續 Phase。完成或停止時簡短回報。'}
