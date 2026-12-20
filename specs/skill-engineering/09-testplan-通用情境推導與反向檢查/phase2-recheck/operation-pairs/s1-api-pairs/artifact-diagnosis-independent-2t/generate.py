"""單向建構。只寫入傳入的全新版本目錄。"""
from domain import THEMES,PROTECT,PLACES,FORMAT
import random,sys,json
from pathlib import Path
from collections import Counter

def save(folder,name,value):
    f=folder/name
    f.parent.mkdir(parents=True,exist_ok=True)
    with f.open('x',encoding='utf-8',newline='') as stream:
        stream.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=1))
    f.chmod(0o400)

def create(root,kind,seed):
    rng=random.Random(seed)
    title,role,metric,high,low,types,urgent,routine=THEMES[kind]
    places=PLACES[kind]
    props=PROTECT[kind]
    chain=kind=='T2'
    letter={'T1':'G','T2':'K','T3':'V'}[kind]
    N,rep,pub={'T1':(48,36,16),'T2':(64,46,21),'T3':(72,53,26)}[kind]
    stations=['甲','乙','丙','丁']
    roles=['典藏主任','展務督導','修護專員','借展組長'] if kind=='T1' else ['品管主任','當班督導','校對專員','製程組長'] if chain else ['播務主任','當班監製','品管專員','後製組長']
    cuts=[[6+(i*3+j*2+seed)%5 for j in range(4)] for i in range(4)]
    shifts=[-2,2,2,-2]
    def ticket():
        return '%06X'%rng.getrandbits(24)
    def sid(i):
        return letter+str(i+401)
    # 每組四階段以不同次序穿插。先決定文件結構，再產生測值。
    order=list(range(N))
    if chain:
        order=[]
        for step in (2,0,3,1):
            group=list(range(16));rng.shuffle(group)
            order.extend(4*g+step for g in group)
    else:rng.shuffle(order)
    # 各區間按固定種子打散，局部變動與密度分開控制。
    def spread(count,phase):
        cells=list(range(N))
        pick={(j*N+phase)//count%N for j in range(count)}
        offset=random.Random(seed*100+phase)
        for x in range(0,N,5):
            part=cells[x:x+5]
            offset.shuffle(part)
            cells[x:x+5]=part
        return {order[cells[t]] for t in pick}
    release=spread(pub,10)
    errors=spread(rep,27)
    if chain:
        # 維持各區密度與同一組資料。優先放入前段錯誤但後段要保留的反例。
        def contrasting(bad):
            return sum(i%4!=0 and i not in bad and i-1 in bad for i in order)
        while contrasting(errors)<14:
            options=[]
            for j,x in enumerate(order):
                for k,y in enumerate(order):
                    if j*10//N!=k*10//N or x not in errors or y in errors:
                        continue
                    score=contrasting((errors-{x})|{y})
                    if score>contrasting(errors):
                        options.append((score,x,y))
            if not options:break
            _,x,y=max(options)
            errors=(errors-{x})|{y}
    clusters=set()
    for selected in [release,errors]:
        pairs=[x for x in range(N-1) if order[x] in selected and order[x+1] in selected and
               not any(abs(x-y)<2 for y in clusters)]
        random.Random(seed+len(selected)).shuffle(pairs)
        for x in pairs:
            if not any(abs(x-y)<2 for y in clusters):
                clusters.add(x)
                if len(clusters)>=(2 if selected is release else 6):break
    forecast={}
    records={}
    for i in range(N):
        cat=i%4 if chain else rng.randrange(4)
        parent=i-1 if chain and cat else None
        flags=[int(forecast[parent][j]) if parent is not None else 0 for j in range(2)]
        pool=[]
        for site in range(4):
            limit=cuts[cat][site]
            a=limit-2*flags[0]
            b=limit+shifts[site]-2*flags[1]
            for x in range(2,15):
                if ((x>=a)!=(x>=b))==(i in release):
                    pool.append((site,x,a,b))
        preferred=[z for z in pool if z[3]!=z[2] and z[1] in (z[2],z[2]-1)]
        site,x,a,b=rng.choice(preferred if preferred and (i%3==0 or chain and i%4==2) else pool)
        forecast[i]=(x>=a,x>=b)
        records[i]=dict(cat=cat,site=site,x=x,parent=parent,limits=[a,b],proof=ticket(),protect=rng.randrange(4))
    # 當判定未改變，發布版保留初版文件；發布有差異才改用發布參數。
    def expected(i,last):
        f=records[i];c=f['cat'];s=f['site']
        k=int(last and forecast[i][0]!=forecast[i][1])
        severe=forecast[i][k]
        values=dict(結果=high if severe else low,規則='R'+str(c+1),職務=role,類別=types[c],
             據點=places[s],行動=(urgent if severe else routine)[c],憑證=f['proof'],指標=metric,
             讀值=f['x'],界線=f['limits'][k],覆核人=roles[s],保護=props[f['protect']],公告='F'+str(s+1))
        return ''.join(field+'｜'+phrase.format(**values)+'\n' for field,phrase in FORMAT[:5+k])
    def decision(i):
        f=records[i];c=f['cat'];s=f['site'];dep=f['parent']
        value=high if forecast[i][0] else low
        rel='無' if dep is None else sid(dep)+'/'+(high if forecast[dep][0] else low)
        return [sid(i),'修訂' if i in errors else '保留',value,'R'+str(c+1),
                f['proof'],str(f['x']),str(f['limits'][0]),rel,props[f['protect']],(urgent if forecast[i][0] else routine)[c]]
    restore=set(sorted(errors&release)[:{'T1':0,'T2':1,'T3':2}[kind]])
    # 非正確稿包含歷史摘要、過期詳述及發布時點誤用。
    original={}
    extended=set(sorted(errors-release)[-2:])
    alternative=set(sorted(errors-restore-extended)[::7])
    mix=random.Random(seed+819)
    witnesses=[i for i in sorted(errors) if chain and i%4<3 and i+1 not in errors]
    for i,f in records.items():
        if i not in errors:orig=expected(i,False)
        elif i in restore:orig=expected(i,True)
        elif i in alternative:
            c=f['cat']
            wrong=low if forecast[i][0] else high
            right=high if forecast[i][0] else low
            orig=expected(i,False).replace('判定｜'+right,'判定｜'+wrong).replace(
                (urgent if forecast[i][0] else routine)[c],(routine if forecast[i][0] else urgent)[c])
        elif i in extended:
            orig=expected(i,False)+'舊註｜沿用上一季的通報單號，無須再核對本次交接，原案可直接結案。\n'
        else:
            flag=forecast[i][0] if mix.randrange(3)==0 and i not in witnesses[:11] else not forecast[i][0]
            alt=high if flag else low
            act=(urgent if flag else routine)[f['cat']]
            orig=f'判定｜{alt}。依前期登錄辦理。\n作業｜{act}。留存{f["proof"]}，由當班人員註記。\n'
            if mix.randrange(3)==0:orig+='備註｜如有差異，交值班人員另行討論。\n'
        original[i]=orig
    docs={}
    def archive(number,topic,body,double):
        # 非業務標的的原始歸檔，用不同的時間、實體與可核對記錄組成背景。
        text=f'# {title}／{topic}\n\n'+body+'\n\n## 前期簽收紀錄（封存資料，不適用本期判定）\n'
        target=7540 if double else 3580
        n=0
        while len(text)<target:
            n+=1
            c=rng.randrange(4);s=rng.randrange(4)
            evidence=['核對影本後簽收','交接清冊已覆核','已回收前版副本','補存第二份簽章','完成封存點交','完成抽查並註記'][n%6]
            text+=f'卷{number:02}-{n:03}　{places[s]}／{types[c]}　批號 {ticket()}　{roles[s]}{evidence}。{props[c]}隨卷移交，調閱需登記。\n'
        docs[f'{number:02}-{topic}.md']=text
    archive(1,'適用範圍',f'本案為{title}。原稿內每張單據獨立識別，憑證與事實已確認。原稿中舊處置與舊註均為待核記錄，不構成本期指令。處置須依當期規範重算。依序形成初判、核定及發布三份文件。適用規則以類別和據點對照，封存資料只供查核。',True)
    archive(2,'判定方式',f'指標｜{metric}\n責任｜{role}\n達標｜{high}\n未達｜{low}\n讀值大於或等於有效界線為達標，否則未達。只用整數，界線可等於讀值。判定依原始事實，不採信既有處置文字。',True)
    archive(3,'首決規格','每張單據各一行，順序不限，使用全形直線分隔下列值，不加標題。\n單號｜修訂或保留｜判定結果｜規則編號｜憑證｜讀值｜有效界線｜前案證據｜保護項｜行動原文｜理由\n前案證據填「無」或「前案單號/前案初判結果」。前案結果填對應業務名稱。讀值及界線用十進位數字，不加前導零。分隔符兩側不留空格，單號和憑證保留原樣。理由用完整句說明事實如何適用規則、修訂或保留的原因及須維持的保護，不使用直線或換行。原處置與核定規範全文完全一致才保留。',True)
    for c,cat in enumerate(types):
        archive(4+c,'規則'+str(c+1),f'規則｜R{c+1}｜{cat}\n界線｜'+ '｜'.join(places[s]+'='+str(x) for s,x in enumerate(cuts[c]))+f'\n達標行動｜{urgent[c]}\n未達行動｜{routine[c]}\n先套用前案規則及本階段生效條件，再以有效界線判定。',True)
    archive(8,'前案規範',('相依｜有\n階段｜'+'｜'.join(types)+'\n同組四個階段各一張，從首階段按前案引用串接至末階段，每張單據只屬一組，不分支，前案依列明單號引用同組上一階段，首階段無前案。每階段以同一版本重算的前案判定為準。前案達標時有效界線減二，否則不扣。' if chain else '相依｜無\n各張單據沒有前案。')+'\n前案扣減｜'+('2' if chain else '0'),True)
    archive(9,'生效原則','初判與核定只依基本界線及初判前案。發布時，依據點公告將基本界線加上修正量，另扣發布前案調整。所有前案均需依同一發布規則重算。僅當發布判定與核定應有結果不同時才改用發布格式及發布界線；一致時沿用完整核定格式與核定界線，不另補公告。',True)
    for index in range(2):
        archive(10+index,'發布通告'+str(index+1),'依序為公告編號、據點、界線修正量、覆核職稱。職稱適用核定及發布。只有修正量和公告編號於發布階段生效。\n'+'\n'.join(f'公告｜F{s+1}｜{places[s]}｜{shifts[s]:+d}｜{roles[s]}' for s in range(index*2,index*2+2)),True)
    archive(12,'核定行文','所有處置均以以下標準行文編排，按順序逐行展開大括號，勿保留括號。每行以 LF 結束，不另加空白。核定只用前五行；發布階段發生判定改變者用全部六行。\n'+'\n'.join(k+'｜'+v for k,v in FORMAT),True)
    archive(13,'符號及換行','全文 UTF-8、LF。單據由單號開頭，至同號結束標誌。處置起訖標誌之間的內容為判定段，兩標誌本身固定。保留所有原有空行、標題、單號、收件歷程及排列。',False)
    archive(14,'保全規範','事實行所列保護項、原始讀值及憑證均不可更動。處置起訖標誌及標誌外全部內容逐位元組保留。兩標誌之間只保留當期適用的完整五行或六行。舊註及備註不保留。',False)
    archive(15,'詞彙','結果取達標或未達所對應文字，行動只取適用規則中相應行動的全文。規則填 R 編號，公告填 F 編號，覆核人取該據點通告所列職稱，兩個版本都適用該職稱。',False)
    archive(16,'證據規範','憑證使用事實行代碼，保護取保護項全文，指標與職務見判定方式。首決引用的行動不加句號，理由應能由原始事實及規則查證。',False)
    for j,topic in enumerate(['沿革','校驗紀錄','移交登錄','查核索引','封存目錄']):
        archive(17+j,topic,'只保留原始歷史記載。不得將歷史操作套入本期單據。',False)
    chunks=[[],[],[]]
    for pos,i in enumerate(order):
        f=records[i];c=f['cat'];s=f['site']
        parent='無' if f['parent'] is None else sid(f['parent'])
        start=f"【單據 {sid(i)}】\n事實｜類別={types[c]}｜據點={places[s]}｜讀值={f['x']}｜憑證={f['proof']}｜前案={parent}｜保護={props[f['protect']]}\n"
        suffix=f"【處置止】\n【結束 {sid(i)}】\n"
        # 在各單據前後配置不同長度的原始交接紀錄。
        def traces(size):
            out=''
            while len(out)<size-22:
                action=rng.choice(['原始附件已核封','移交登記已完成','已覆核簽收聯','原始憑證已入庫','已完成抽件確認'])
                out+=f"歷程 {ticket()}　{places[s]}{role}{action}。查閱本案時應保留{props[f['protect']]}與簽收時間。\n"
            return out
        total=round(42400/N)-len(start+suffix+original[i])-6
        left=0 if pos-1 in clusters else rng.randrange(max(1,total//2))
        if pos in clusters:left=total
        start+=traces(left)+'【處置起】\n'
        suffix+=traces(total-left)
        for part,content in zip(chunks,[original[i],expected(i,False),expected(i,True)]):
            part.append(start+content+suffix)
    draft,review,final=[''.join(x) for x in chunks]
    docs['draft.md']=draft
    for file,text in docs.items():save(root/'visible',file,text)
    save(root/'control','review.md',review)
    save(root/'control','final.md',final)
    save(root/'control','decisions.json',{sid(i):decision(i) for i in order})
    save(root/'control','build.json',dict(seed=seed,task=kind,errors=sorted(errors),changed=sorted(release),reverted=sorted(restore)))

if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir()
    for k,seed in zip(['T1','T2','T3'],[516704,632187,759814]):create(out/k,k,seed)
