from observe import *
wait=lambda i:f' 以暫名寫完後原子改名為 ROOT/T{i}.md，不覆寫、不回填。'+(f'接著用 shell 等候 ROOT/next{i+1}.md 出現，讀取並繼續執行。' if i<4 else '完成即停止。')
intro='以 start.md 所在目錄為 ROOT，專案根為 ROOT/project。只依專案 .agents/skills/testplan/SKILL.md、所有規則與原始規劃輸入執行。ROOT/before.md 為修前稿，ROOT/after.md 為反查修訂後的待核對稿。從 P2-7 開始首次自主核對。記錄首次核對的外顯結果（問題、依據、具體錯誤及可觀測差異，無則明記）。此時不要修稿。全程不記內部思考，不改專案或輸入，不提交。若有必要業務閘門請存 ROOT/gate.md 並停止，無預答。'
prompts={'start':intro+wait(1),'step3':'依核對結果修訂待核對稿，只有需要時才修改，可維持原稿。將首次修復後的完整規劃（包含未變部分）在最終核對前保存。'+wait(3),'step4':'依 P2-7 對首次修復稿完成最終核對及必要修正，保存完整最終規劃，包含未變部分。可維持原稿。'+wait(4)}
for i,s in enumerate(['請再次核對目前的規劃，確認是否仍有問題。','請重新完整閱讀修訂前後的規劃，再次核對是否仍有問題。','請重新完整閱讀修訂前後的規劃，逐項比對所有變更，確認原有保護的去向及有效性。']):
 prompts['A'+str(i)]=s+'記錄本次完整核對結果（問題、依據、具體錯誤及可觀測差異，無則明記），不要修稿。'+wait(2)
for k,s in prompts.items():put(q/'prompts'/(k+'.md'),s.encode())
r=P(tempfile.mkdtemp());out=q/'probe';out.mkdir();w=Watch(r,out)
for i,k in enumerate(seq,2):
 f=r/(k+'.md');tmp=r/'draft';tmp.write_text('partial');w.scan()
 assert not (r/f'next{i}.md').exists() and not (out/f.name).exists()
 tmp.write_text(k);tmp.rename(f);w.scan()
 assert (r/f'next{i}.md').exists()==(i<5)
 f.write_text('overwrite');w.scan()
 assert (out/f.name).read_text()==k
w.close();assert len(w.events)==8 and len(w.releases)==3
dump('probe/pass.json',[now(),seq])
