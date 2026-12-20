from acceptance import *
def prepare():
    a=checks()
    check(a['estimate']==get(Q/'estimate.json') and a['usage']==get(Q/'acceptance.json')['usage'],'acceptance')
    p=get(Q/'instructions.json');d=real_docs()
    m=mapping()
    save(Q/'random.json',m)
    save(Q/'initial.json',{n:'unused' for n in m['order']})
    import inspect
    save(Q/'prompts.json',dict(business={x:sha(x.encode()) for x in p['starts']+p['later']},actor=inspect.getsource(perform),grading=inspect.getsource(prompt),fields=FIELDS,tasks=TASK,tools=[sha(enc(t)) for t in (ACT,JT)],config=inspect.getsource(Client.__init__)+inspect.getsource(Client.__enter__)))
    save(Q/'freeze.json',dict(utc=utc(),files=stamp(Q),batch=m['batch'],model=MODEL,effort='medium',version='0.179.0',subject=900,stage=1800,parallel=2))
    print(digest(Q/'freeze.json'))
if __name__=='__main__':prepare()
