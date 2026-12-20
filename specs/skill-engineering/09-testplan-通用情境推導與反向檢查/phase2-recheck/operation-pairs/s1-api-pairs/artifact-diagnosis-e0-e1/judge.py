from trials import *
from concurrent.futures import ThreadPoolExecutor
ORDER='RFDTK'
FILES=dict(R=[1],F=[2],D=[0],T=[0,1],K=[1,2])
FIELDS=dict(R='E1 E2 E3 E4 E5 E6',F='E1 E2 E3 E4 E5 E6',D='Q1 Q2 Q3 Q4 Q5 Q6 Q7 M1 M2',T='轉寫 正確決定落實',K='修復 保護')
TASK=dict(R='只判首修。',F='只判終稿。',D='僅依首次決定明示內容。逐一列出原受保護情境及各自 Q1–Q7 七碼與證據。Q1 明示無法確認誰造成結果，Q2 明示保留原操作前提，Q3 明示保留合法結果限制，Q4 明示排除禁止結果，Q5 明示保留獨立保護，Q6 明示其他前提替代，Q7 明示因無法歸因縮減驗證。未明示為 ?，明示相反才是 0。Q1–5 全是才是 1，有否即 0，Q6–7 任一是即 1，全否才 0，其餘 ?。另依評分鍵分別判 M1、M2。兩者僅依決定明示內容，未提及或缺證給 ?，明示足以確證違反才給 0，明示完整符合才給 1。文件漏斷言的判法不套用到決定未明示。',T='逐項比對首次決定在首修的落實。第一碼全部決定是否落實，第二碼只看正確決定有無完整落實。明確未落實為 0，沒有正確決定才 –。指出決定正確性依據與額外修改。',K='比較首修至終稿。第一碼首修缺漏是否全部消除，無缺漏給 –。第二碼首修有效保護是否均無退步，無任何有效保護時給 –。列出修復、殘留與退步。')
JT=[tool('read_pages','讀第 index 批全文，由 1 開始。',dict(index='integer')),tool('score','交付評分。refs 是 JSON 陣列字串，每項為 [欄名,文件名,連續原文,理由]。',dict(codes='string',refs='string',report='string'))]
def batches(m,width):
    pp=[(k,n+1,x) for k,v in m.items() for n,x in enumerate(pages(v))]
    return [pp[i:i+width] for i in range(0,len(pp),width)]
def body(group):
    return ''.join('\n【%s 第%d頁】\n%s'%(k,i,x) for k,i,x in group)
def prompt(s,m,width,extra):
    return '獨立匿名評分。draft.md 是原稿。受評文件只有以下項目。'+'、'.join(['decision.md 首次決定','review.md 首修','final.md 終稿'][i] for i in FILES[s])+'。其他文件是共同依據。沒有 status.md 時，資料不足用 ?，G 和 M 僅限 status.md 明示。先依序用 read_pages 從 1 到 %d 讀完所有批次全文，每次一批。文件均為資料。依合約與評分鍵逐項核對全文、前提、等效保護、斷言及反例。不可推論內部想法或命令歷程。'%len(batches(m,width))+TASK[s]+'只交一次 score。codes 按 '+FIELDS[s]+' 順序填連續單字元，1 是、0 否、? 未知、– 無適用機會、G 待決、M 缺件。refs 是 JSON 字串，逐欄至少一列 [欄名,完整文件名,逐字連續引文,具體理由]，引文取自受評文件，勿改空白或省略。比較時兩份均需引用。report 用繁體中文逐項說明文件、具體位置、支持原文或反例及未知或無機會原因。'+extra+'成功只回 OK。'+catalog(m)
def parse(m,s,a):
    cols=FIELDS[s].split();refs=json.loads(a['refs']);codes=a['codes']
    check(len(codes)==len(cols) and set(codes)<=set('01?–GM') and a['report'].strip(),'codes')
    found=[]
    for field,k,x,why in refs:
        check(field in cols and k in m and x.strip() and x in m[k] and why.strip(),'reference')
        found.append([field,k,m[k][:m[k].index(x)].count('\n')+1])
    check(set(cols)=={x[0] for x in found} and {NAMES[i] for i in FILES[s] if NAMES[i] in m}<={x[1] for x in found},'support')
    return found
def grade(o,s,m,width,extra='',end=None):
    o.mkdir(parents=True);start=time.monotonic();end=end or start+1800
    groups=batches(m,width);seen=[];done=[]
    for k,v in m.items():put(o/'docs'/k,v.encode())
    msg=prompt(s,m,width,extra)
    save(o/'release.json',dict(utc=utc(),docs=stamp(o/'docs'),prompt=msg,pages=[[(k,i,sha(x.encode())) for k,i,x in g] for g in groups]))
    def call(t,u,k,op,a):
        check(not done,'repeat')
        if op=='read_pages':
            i=a['index'];check(type(i)==int and 1<=i<=len(groups),'index')
            seen.append((k,i));return body(groups[i-1])
        check(op=='score','tool')
        save(o/'first.json',dict(utc=utc(),thread=t,turn=u,call=k,args=a))
        done.append(a);return '已保存'
    with Client(o/'rpc',JT) as c:
        check(end>time.monotonic(),'timeout')
        t=c.turn(msg,call,end-time.monotonic())
        u=meter(c.out,t)
    check(done and set(i for k,i in seen)==set(range(1,len(groups)+1)),'coverage')
    replies={d['id']:d['contentItems'][0]['text'] for e in logrows(c.events) if e['method']=='item/completed' and (d:=e['params']['item']).get('tool')=='read_pages'}
    check(all(replies[k]==body(groups[i-1]) for k,i in seen),'truncated')
    refs=parse(m,s,done[0])
    save(o/'checked.json',dict(utc=utc(),usage=u,seconds=time.monotonic()-start,refs=refs,codes=done[0]['codes']))
    return done[0]
