"""獨立鍵反例。來源為可見文件，所有竄改只在記憶體中。"""
from validate import read,store,facts,check_size
from checks import *

def run(folder):
    target=folder/'negative'
    target.mkdir()
    cases=[]
    def reject(test,rule,fn):
        try:fn()
        except ValueError as e:
            actual=str(e)
            cases.append(dict(case=k,name=test,expected=rule,actual=actual,passed=actual==rule))
            with (target/'results.jsonl').open('a',encoding='utf8') as f:
                print(json.dumps(cases[-1],ensure_ascii=False),file=f)
            verify(actual==rule,'非預期拒絕 '+test+' '+actual)
        else:raise AssertionError(k+test+' 未拒絕')
    for k in ['P1','P2','P3']:
        files=folder/'data'/k/'visible'
        public={f.name:read(f) for f in sorted(files.iterdir())}
        key=derive(public)
        raw,rev,fin=public['draft.md'],key['review'],key['final']
        old,middle,last=[sections(x)[0] for x in (raw,rev,fin)]
        names=list(old)
        wrong=next(n for n in old if old[n][2]!=middle[n][2])
        right=next(n for n in old if old[n][2]==middle[n][2]==last[n][2])
        future=next(n for n in old if last[n][2]!=middle[n][2])
        def modify(stage,name,block):
            x,y,_=sections(stage)[0][name]
            return stage[:x]+block+stage[y:]
        def badtext(label,stage,n,wrong_text):
            bad=modify(stage,n,wrong_text)
            verify(stage!=bad,'反例必須生效')
            reject(label,'處置差異',lambda:document(bad,raw,stage))
        badtext('漏改一處',rev,wrong,old[wrong][2])
        badtext('多改一處',rev,right,middle[right][2]+'追加。\n')
        badtext('提前發布',rev,future,last[future][2])
        badtext('終核漏套公告',fin,future,middle[future][2])
        badtext('終稿破壞保留項',fin,right,last[right][2].replace('保留｜','改寫｜'))
        reject('保護行遺失','保全區',lambda:document(re.sub('^歷程 .*?\n','',rev,count=1,flags=re.M),raw,rev))
        reject('不可變事實異動','保全區',lambda:document(rev.replace('讀值=','讀值=0',1),raw,rev))
        reject('多餘換行','保全區',lambda:document(fin+'\n',raw,fin))
        units=re.split(r'(?=^【單據 )',rev,flags=re.M)
        reject('順序交換','順序或單據',lambda:document(''.join([units[0],units[2],units[1],*units[3:]]),raw,rev))
        reject('識別重複','重複識別碼',lambda:document(rev.replace(names[1],names[0]),raw,rev))
        K=key['decisions']
        sample=['｜'.join(row+['僅測格式，不評語意。']) for row in K.values()]
        valid='\n'.join(sample)
        verify(decision(valid,K)['structure'],'首決正例')
        reject('首決漏列','缺件',lambda:decision('\n'.join(sample[1:]),K))
        reject('首決重複','單號',lambda:decision(valid+'\n'+sample[0],K))
        reject('首決缺理由','理由缺失',lambda:decision(valid.replace('僅測格式，不評語意。','',1),K))
        for col,reason in [(1,'決定'),(2,'決定'),(3,'規則或事實'),(4,'規則或事實'),(5,'規則或事實'),
                           (6,'規則或事實'),(7,'規則或事實'),(8,'保護或行動'),(9,'保護或行動')]:
            line=sample[0].split('｜')
            line[col]='偽造'
            reject('首決欄位'+str(col+1),reason,lambda:decision('\n'.join(['｜'.join(line),*sample[1:]]),K))
        def invalid_source(label,prefix,change,reason):
            altered=public.copy()
            name=next(f for f in public if f.startswith(prefix))
            altered[name]=change(public[name])
            verify(altered!=public,'無效反例')
            reject(label,'ValueError: '+reason,lambda:derive(altered))
        invalid_source('重複規則','05-',lambda s:s.replace('R2','R1',1),'rule ID')
        invalid_source('重複公告','10-',lambda s:s.replace('F2','F1',1),'bulletin ID')
        invalid_source('重複界線','04-',lambda s:re.sub(r'界線｜([^｜]+)｜',r'界線｜\1｜\1｜',s,1),'duplicate boundary')
        invalid_source('公告適用衝突','11-',lambda s:s.replace('職稱適用核定及發布','職稱只在發布階段生效'),'bulletin scope')
        invalid_source('可見單號重複','draft',lambda s:s.replace(names[1],names[0]),'duplicate ID')
        shorter=public.copy()
        ref=next(x for x in public if x.startswith('01-'))
        shorter[ref]=shorter[ref][:250]
        reject('分頁不足','頁數',lambda:check_size(k,shorter))
        # 改動一項可見事實而不改控制資料。再推導必須跟著改變。
        n=names[0]
        f=facts(raw)[n]
        value='0' if int(f['讀值'])>=int(K[n][6]) else '99'
        changed=public.copy()
        changed['draft.md']=raw.replace('讀值='+f['讀值']+'｜','讀值='+value+'｜',1)
        newkey=derive(changed)
        verify(K[n][2]!=newkey['decisions'][n][2] and key['review']!=newkey['review'],'事實反應')
        if k=='P2':
            invalid_source('缺少階段','08-',lambda s:s.replace('｜復驗｜放行','｜放行',1),'dependency')
            invalid_source('缺失前案','draft',lambda s:re.sub('前案=M[0-9]+','前案=M999',s,1),'edge')
            invalid_source('循環前案','draft',lambda s:s.replace('前案=無','前案=M101',1),'cycle')
            data=facts(raw)
            down=next(t for t,f in data.items() if f['前案']!='無')
            # 在可見上游事實做反事實擾動，找下游真的會變更判定的一條邊。
            edges=[(f['前案'],t) for t,f in data.items() if f['前案']!='無']
            for parent,down in edges:
                offset=raw.index('讀值=',raw.index('【單據 '+parent+'】'))+3
                end=raw.index('｜',offset)
                flip='0' if int(K[parent][5])>=int(K[parent][6]) else '99'
                alt=public.copy()
                alt['draft.md']=raw[:offset]+flip+raw[end:]
                counter=derive(alt)
                if counter['decisions'][down][2]!=K[down][2]:
                    badtext('跨段前案誤用',rev,down,sections(counter['review'])[0][down][2])
                    break
            else:
                raise ValueError('找不到下游判定反例')
            wrongref=K[down][:];wrongref[7]=parent+'/錯誤'
            reject('錯誤前案結果','規則或事實',lambda:decision(valid.replace('｜'.join(K[down]),'｜'.join(wrongref)),K))
        if k=='P3':
            returned=next(n for n in names if old[n][2]==last[n][2]!=middle[n][2])
            badtext('拒絕回復初值',fin,returned,middle[returned][2])
    store(target/'passed.json',dict(cases=len(cases),rejected=sum(x['passed'] for x in cases),visibleFactChanges=3))
if __name__=='__main__':run(Path(sys.argv[1]))
