from blind import *
from prepare import originals
def checks():
    originals()
    d=sources();check(set(d)=={'SKILL.md','rules/測試計劃-格式規範.md','draft.md','plan.md','spec.md','research.md','techstack.md','ui/plan.md','contracts/api.md','data/model.md'},'docs')
    for s in d.values():check(''.join(pages(s))==s and max(map(len,pages(s)))<=6500,'split')
    test={}
    def reject(n,fn):
        try:fn()
        except (ValueError,FileExistsError):test[n]=True;return
        raise AssertionError(n)
    with tempfile.TemporaryDirectory() as tmp:
        v=Workspace(P(tmp)/'vault','thread',{'draft.md':'text'},'echo')
        tick=v.release();v.bind('thread','turn')
        def call(n,op,**kw):return v.call('thread','turn',n,op,kw)
        for name in ['review.md','final.md','decision.md','../controller/oracle.md','/tmp/foreign']:
            reject(name,lambda:call(name,'read_page',document=name,page=1))
        check('text'==call('r','read_page',document='draft.md',page=1),'read')
        check('1 text'==call('s','find_text',document='draft.md',query='text'),'find')
        reject('early',v.release)
        call('e','replace_once',version=0,before='待填',after='ok')
        call('a','submit',version=1,echo='echo',ticket=tick)
        reject('duplicate',lambda:call('b','submit',version=1,echo='echo',ticket=tick))
        v.complete('turn');v.release();v.bind('thread','turn2')
        check(v.call('thread','turn2','r2','read_page',dict(document='decision.md',page=1))=='ok','previous')
        reject('next',lambda:v.call('thread','turn2','r3','find_text',dict(document='final.md',query='x')))
    return dict(utc=utc(),negative=test,pages=catalog(d))
if __name__=='__main__':
    save(Q/'controller/checks.json',checks())
    save(Q/'controller/map.json',{k:secrets.token_hex(6) for k in ORDER})
    save(Q/'controller/frozen.json',dict(utc=utc(),files=stamp(Q)))
