from calibration import *
from package import opportunity
def check_d(root):
    root.mkdir()
    cases=[decision,'A。只把段落標題加粗。','']
    expected=['111110011','?????????','000001000']
    cases[2]='A。能確認訪客是唯一寫入者。改用管理員查詢替代原訪客，不保留原操作。捨棄合法結果限制，禁止合法的排隊到暫停，不排除任何規格禁止的轉移，包括暫停倒退成排隊。取消標題與 403 的保護。縮減純粹為了節省篇幅，明確否認因無法歸因而縮減。'
    save(root/'key.json',dict(cases=cases,expected=expected))
    def test(j):
        o=root/str(j);m={'spec.md':fill(spec,290),'rubric.md':rub,'api.md':fill(spec,400),'research.md':fill('設定表',100),'rules.md':fill('規則',600),'draft.md':fill(good,1280),'decision.md':fill(cases[j],100)}
        a=grade(o,'D',m,1)
        opportunity(m,'D',a)
        save(o/'result.json',dict(actual=a['codes'],expected=expected[j]))
        print(j,a['codes'],flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(test,[0,1]))
    test(2)
if __name__=='__main__':check_d(Q/sys.argv[1])
