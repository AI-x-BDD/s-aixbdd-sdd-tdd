from acceptance import *
def test():
    z={}
    for role in ['one','two']:
        p=Q/'probe01'/role
        z[role]=verify_rpc(p,ACT)
    for p in sorted(Q.glob('cal0[12]/*/rpc')):
        verify_rpc(p,JT)
    for p in sorted(Q.glob('extra01/**/rpc')):
        verify_rpc(p,JT)
    f=get(Q/'instructions.json')
    text=f['starts'][1].encode();delta=f['diff'];i=delta['offset'];x=bytes.fromhex(delta['insert'])
    check(text[i:i+len(x)]==x and text[:i]+text[i+len(x):]==f['starts'][0].encode(),'diff')
    check(all(t not in str(f) for t in ('寄存櫃','H6','Q1','Q7','對照組','實驗組')),'leak')
    z['input']=len(real_docs());z['tools']=list(map(lambda t:t['name'],ACT))
    z['width']=1
    return z
if __name__=='__main__':save(Q/'checks-extra.json',test())
