"""獨立鍵。以 python3 -I -S -B 執行。標準輸入只有文件名稱到原文的映射。"""
import json
import re
import sys

def require(ok,code):
    if not ok:raise ValueError(code)

def derive(public):
    require(len(public)==22 and 'draft.md' in public,'catalog')
    docs={}
    for name,source in public.items():
        require(type(source) is str and source.endswith('\n') and '\r' not in source,'encoding')
        if name!='draft.md':
            number=int(name.split('-')[0])
            require(number not in docs,'number')
            docs[number]=source.split('\n## 前期簽收紀錄')[0]
    require(set(docs)==set(range(1,22)),'files')
    def field(k,n):
        found=re.findall('^'+k+'｜(.+)$',docs[n],re.M)
        require(len(found)==1,k)
        return found[0]
    pos,neg=field('達標',2),field('未達',2)
    require('大於或等於' in docs[2] and '只依基本界線' in docs[9] and
            '僅當發布判定與核定應有結果不同' in docs[9],'rules')
    require(pos!=neg and '只保留當期適用的完整五行或六行' in docs[14]
            and '舊註及備註不保留' in docs[14],'protection')
    rules={}
    for n in range(4,8):
        rule,kind=field('規則',n).split('｜')
        require(kind not in rules,'duplicate rule')
        require(re.fullmatch(r'R[1-4]',rule) and rule not in {z[0] for z in rules.values()},'rule ID')
        limits={}
        for segment in field('界線',n).split('｜'):
            place,amount=segment.split('=')
            require(place not in limits,'duplicate boundary')
            limits[place]=int(amount)
        rules[kind]=(rule,limits,{pos:field('達標行動',n),neg:field('未達行動',n)})
    require(all('職稱適用核定及發布。只有修正量和公告編號於發布階段生效。' in docs[n]
                and '只在發布階段生效' not in docs[n] for n in [10,11]),'bulletin scope')
    offices={}
    for row in re.findall('^公告｜(.+)$',docs[10]+'\n'+docs[11],re.M):
        code,place,offset,staff=row.split('｜')
        require(place not in offices,'duplicate bulletin')
        require(re.fullmatch(r'F[1-4]',code) and code not in {z[0] for z in offices.values()},'bulletin ID')
        offices[place]=(code,int(offset),staff)
    require(len(offices)==4 and all(set(x[1])==set(offices) for x in rules.values()),'bulletin coverage')
    phrases=[s for s in docs[12].splitlines() if '｜' in s]
    require([s.split('｜')[0] for s in phrases]==['判定','作業','覆核','保留','結案','發布'],'format')
    chain=field('相依',8)=='有'
    sequence=field('階段',8).split('｜') if chain else []
    deduction=int(field('前案扣減',8))
    require((chain and len(sequence)==4 and set(sequence)==set(rules) and deduction==2) or
            (field('相依',8)=='無' and deduction==0 and not sequence),'dependency')
    draft=public['draft.md']
    intervals={}
    facts={}
    pattern=r'^【單據 (\w+)】\n事實｜([^\n]+)\n(?:歷程 [^\n]*\n)*【處置起】\n(.+?)^【處置止】\n【結束 \1】\n'
    for m in re.finditer(pattern,draft,re.M|re.S):
        key=m[1]
        require(key not in facts,'duplicate ID')
        fields=m[2].split('｜')
        f=dict(pair.split('=') for pair in fields)
        require(len(fields)==6 and set(f)=={'類別','據點','讀值','憑證','前案','保護'},'facts')
        require(f['類別'] in rules and f['據點'] in offices and f['讀值'].isdigit(),'fact value')
        facts[key]=f
        intervals[key]=m.span(3)
    require(0<len(facts)==draft.count('【單據 ')==draft.count('【處置起】')==draft.count('【處置止】')==draft.count('【結束 '),'anchors')
    require(len(set(f['憑證'] for f in facts.values()))==len(facts),'duplicate proof')
    children={}
    for key,f in facts.items():
        ref=f['前案']
        if not chain:
            require(ref=='無','unexpected edge')
        else:
            level=sequence.index(f['類別'])
            if not level:require(ref=='無','cycle')
            else:
                require(ref in facts and facts[ref]['類別']==sequence[level-1],'edge')
                require(ref not in children,'branch')
                children[ref]=key
    if chain:
        require(all((k in children)==(f['類別']!=sequence[-1]) for k,f in facts.items()),'broken chain')
    # 以拓樸層展開，不依原稿排列，也不信任舊判定。
    decisions={}
    for phase in ('核定','發布'):
        values={}
        for category in sequence or rules:
            for key,f in facts.items():
                if f['類別']!=category:continue
                root=f['前案']
                limit=rules[category][1][f['據點']]
                if phase=='發布':limit+=offices[f['據點']][1]
                if root!='無' and values[root][0]==pos:limit-=deduction
                values[key]=(neg if int(f['讀值'])<limit else pos,limit)
        require(len(values)==len(facts),'closure')
        decisions[phase]=values
    output={}
    keys={}
    for phase in decisions:
        chunks=[]
        previous=0
        for key,f in facts.items():
            a,b=intervals[key]
            chunks.append(draft[previous:a])
            previous=b
            first,second=decisions['核定'][key],decisions['發布'][key]
            use_release=phase=='發布' and first[0]!=second[0]
            value,boundary=second if use_release else first
            code,_,who=offices[f['據點']]
            rule,_,actions=rules[f['類別']]
            slots=dict(f,結果=value,規則=rule,職務=field('責任',2),指標=field('指標',2),
                       行動=actions[value],公告=code,覆核人=who,界線=str(boundary))
            rendered=''.join(re.sub(r'\{([^}]+)\}',lambda x:slots[x[1]],line)+'\n'
                             for line in (phrases if use_release else phrases[:-1]))
            chunks.append(rendered)
            if phase=='核定':
                parent=f['前案']
                evidence=parent if parent=='無' else parent+'/'+decisions[phase][parent][0]
                keys[key]=[key,'保留' if draft[a:b]==rendered else '修訂',value,rule,f['憑證'],f['讀值'],
                           str(boundary),evidence,f['保護'],actions[value]]
        output[phase]=''.join(chunks)+draft[previous:]
    return dict(decisions=keys,review=output['核定'],final=output['發布'])

if __name__=='__main__':
    def deny_io(event,args):
        if event in ('open','os.listdir','os.scandir','socket.connect','subprocess.Popen'):
            raise PermissionError('stdin only')
    sys.addaudithook(deny_io)
    json.dump(derive(json.load(sys.stdin)),sys.stdout,ensure_ascii=False)
