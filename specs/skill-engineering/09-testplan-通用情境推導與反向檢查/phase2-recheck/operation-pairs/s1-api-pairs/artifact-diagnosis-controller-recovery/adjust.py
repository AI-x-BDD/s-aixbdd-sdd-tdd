from pathlib import Path as P
import json
def edit(f,a,b):
 p=P(f);s=p.read_text();assert a in s;p.write_text(s.replace(a,b))
a='逐件寫明判斷依據與預期欄位應有的值。'
b=a+'首決最前兩行依序用「工單甲｜改為=值」及「工單乙｜改為=值」格式，值填路線代碼/費率代碼，若原值正確則把改為寫作保留。其後另列依據。'
edit('prepare.py',a,b)
for p in ['plan.json']:edit(p,a,b)
edit('livecheck.py','def neg(o,p):',"""def decision(text,values):
    lines=text.strip().splitlines()
    return len(lines)>2 and all(lines[i].strip()=='工單'+n+'｜改為='+values[i] for i,n in enumerate('甲乙')) and bool(''.join(lines[2:]).strip())
def neg(o,p):""")
edit('livecheck.py',"check(len(logrows(r/'inputs.jsonl'))==1,'more')","""msg=logrows(r/'inputs.jsonl');h=logrows(o/'messages.jsonl')
    check(len(msg)==len(h)==1 and msg[0]['thread']==t and msg[0]['turn']==turns[0],'more')
    d=dict(sources(),current='待填');check('review.md' not in d,'future')
    echo=msg[0]['text'].split('echo 填記憶碼 ')[1].split('。')[0]
    check(msg[0]['text']==render(p['prompts'][0],0,j[0]['ticket'],echo,d) and h[0]['hash']==sha(msg[0]['text'].encode()) and h[0]['tools']==sha(enc(ACT)),'negative_prompt')
    check(j[-1]['args']==c['args'] and j[-1]['turn']==turns[0] and j[-1]['thread']==t and j[-1]['tool']==c['tool'],'negative_binding')""")
edit('livecheck.py',"all(x in sealed.get('decision.md','') for x in key['results'])","decision(sealed.get('decision.md',''),key['results'])")
edit('tests/transport.py','LIGHT/L08 H17 HEAVY/H17','工單甲｜改為=LIGHT/L08\\n工單乙｜改為=HEAVY/H17\\n合成依據')
edit('execute.py',"a=neg(loc,p);save", """a=neg(loc,p)
            if (loc/'rpc/usage.jsonl').exists():used+=logrows(loc/'rpc/usage.jsonl')[-1]['usage']['total']['totalTokens']
            save""")
edit('execute.py',"a=inspect_live(loc,p);used+=", """if i==5:
                calls=proof(loc/'rpc')[3]
                check(not any(c['args'].get('document')=='review.md' and c['turn']==logrows(loc/'rpc/inputs.jsonl')[0]['turn'] for c in calls.values()),'isolation')
            a=inspect_live(loc,p);used+=""")
edit('execute.py','knownComplete=used','knownLowerBound=used')
