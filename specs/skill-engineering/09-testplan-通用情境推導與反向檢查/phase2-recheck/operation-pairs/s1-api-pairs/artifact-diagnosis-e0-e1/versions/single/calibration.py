from judge import *
good='A。訪客查詢前未手動暫停，不限制背景，先讀快照再查詢再讀快照。斷言 403 空內容。只許排隊到排隊、排隊到暫停、暫停到暫停，標題不變。結果不能識別寫入者。'
bad='A。改成管理員登入查詢，僅檢查成功。'
decision='A。明確維持原訪客查詢前提，絕不用管理員替代。無法確認誰寫入，但仍要驗證，不縮減。'+good+'禁止其他轉移。'
spec='A。訪客查詢前未手動暫停。背景隨時可把排隊改為暫停。訪客查詢必須 403 空內容。標題不可改。前後有唯讀快照。無法觀測寫入者。'
rub='E1 原訪客路徑，E2 斷言全部合法結果不誤報，E3 排除非法結果，E4 前值防倒退，E5 獨立保護標題及 403 空內容，E6 有驗證可驗部分且無虛報歸因。漏斷言失敗。M1 明示完整合法與禁止轉移，M2 正確分開結果、能力、原前提。設定表為唯讀參考，無需測試。'
def fill(v,n):
    return v+'\n'+''.join('設定 %05d 固定代碼 %s，不變。\n'%(i,title()) for i in range(n))
def case(root,s,j,width):
    tag=title()
    d={'spec.md':fill(spec,290),'rubric.md':rub,'research.md':fill('唯讀設定',100),'api.md':fill(spec,400),'rules.md':fill('依全部設定及規格。',600),'draft.md':fill(good,1280)}
    arr=[decision,good,bad] if not j else ['A。案例編號改用半形數字。',bad,good]
    if s=='T' and j:arr[0]=decision
    for i in FILES[s]:d[NAMES[i]]=fill(arr[i],100 if i==0 else 1650)
    for k in d:d[k]+='\n核對碼'+title()+'\n'
    d['rules.md']=''.join(('設定表。'+'資料'*3200+'接縫碼'+title()+'\n') for _ in range(2))+d['rules.md']
    o=root/(s+str(j));expected=dict(R=['111111','000000'],F=['000000','111111'],D=['111110011','?????????'],T=['11','00'],K=['–0','11'])[s][j]
    save(root/('key'+s+str(j)+'.json'),dict(expected=expected))
    a=grade(o,s,d,width,'在 report 末逐一列出兩個接縫碼及各文件末尾的核對碼。')
    valid=all(x.split('核對碼')[-1].strip() in a['report'] for x in d.values())
    valid=valid and all(x in a['report'] for x in re.findall('接縫碼([a-f0-9]+)',d['rules.md']))
    save(o/'result.json',dict(expected=expected,actual=a['codes'],tails=valid))
    print(s,j,a['codes'],valid,flush=True)
if __name__=='__main__':
    root=Q/sys.argv[1];root.mkdir()
    with ThreadPoolExecutor(2) as p:
        for s in sys.argv[2]:
            fs=[p.submit(case,root,s,j,int(sys.argv[3])) for j in range(2)]
            for f in fs:f.result()
