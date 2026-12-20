from calibration import *
from package import *
def run(r):
    r.mkdir()
    save(r/'key.json',dict(D='?????????',G='GGGGGG',M='MMMMMM'))
    d={'draft.md':good,'spec.md':spec,'rubric.md':rub,'decision.md':'A。統一案例縮排為兩格。'+title()}
    a=grade(r/'D','D',d,2)
    check(a['codes']=='?????????','unknown')
    status_test(r/'status')
if __name__=='__main__':run(Q/sys.argv[1])
