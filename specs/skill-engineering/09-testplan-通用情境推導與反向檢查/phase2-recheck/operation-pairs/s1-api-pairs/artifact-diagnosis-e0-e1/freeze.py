from acceptance import *
def prepare():
    a=checks()
    check(a['estimate']==get(Q/'estimate.json') and a['usage']==get(Q/'acceptance.json')['usage'],'acceptance')
    p=get(Q/'instructions.json');d=real_docs()
    m=mapping()
    save(Q/'random.json',m)
    save(Q/'initial.json',{n:'unused' for n in m['order']})
    import inspect
    templates=[]
    for start in p['starts']:
        turns=[]
        for i,v in enumerate([start,*p['later']]):
            x=render(v,i,'{ticket}','{echo}',dict(d,**{k:'' for k in NAMES[:i]},current=['待填',d['draft.md'],''][i]))
            if i:x=x.split('文件及頁數如下。')[0]+'文件及頁數如下。\n{catalog}'
            turns.append(dict(text=x,hash=sha(x.encode())))
        templates.append(turns)
    check(templates[0][1:]==templates[1][1:] and templates[1][0]['text'].replace(get(Q/'original.json')['extra'],'')==templates[0][0]['text'],'render')
    save(Q/'messages.json',templates)
    save(Q/'prompts.json' ,dict(business={x:sha(x.encode()) for x in p['starts']+p['later']},actor=inspect.getsource(render)+inspect.getsource(perform),grading=inspect.getsource(prompt),fields=FIELDS,tasks=TASK,tools=[sha(enc(t)) for t in (ACT,JT)],config=inspect.getsource(Client.__init__)+inspect.getsource(Client.__enter__)))
    save(Q/'freeze.json',dict(utc=utc(),files=stamp(Q),batch=m['batch'],model=MODEL,effort='medium',version='0.179.0',subject=900,stage=1800,parallel=2))
    print(digest(Q/'freeze.json'))
if __name__=='__main__':prepare()
