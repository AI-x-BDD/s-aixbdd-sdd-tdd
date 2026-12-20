from verify import *
def check_bindings():
    for o in [Q/'synth01/actor',Q/'smoke01']:
        d=get(o/'record.json')
        for i,r in enumerate(d['receipts']):
            check(get(o/'vault'/('attempt-'+str(i)))['call']==r['call'],'first')
    for s in ORDER:
        for mode in ['M','G']:
            m={'status.md':mode}
            opportunity_args=mode*len(FIELDS[s].split())
            from package import opportunity
            opportunity(m,s,dict(codes=opportunity_args))
    return True
if __name__=='__main__':print(check_bindings())
