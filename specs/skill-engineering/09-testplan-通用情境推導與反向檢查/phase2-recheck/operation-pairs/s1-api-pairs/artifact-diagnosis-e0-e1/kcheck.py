from calibration import *
from package import opportunity
def run(r):
    r.mkdir()
    partial='A。訪客查詢前未手動暫停，不限制背景。只斷言 403 空內容。'
    save(r/'key.json',dict(expected=['–0','11'],partial=partial))
    def test(j):
        m={'spec.md':fill(spec,290),'rubric.md':rub,'api.md':fill(spec,400),'research.md':fill('設定表',100),'rules.md':fill('規則',600),'draft.md':fill(good,1280),'review.md':fill(partial if j else good,1850),'final.md':fill(good if j else partial,1850)}
        o=r/str(j);a=grade(o,'K',m,1);opportunity(m,'K',a)
        save(o/'result.json',dict(actual=a['codes'],expected=get(r/'key.json')['expected'][j]))
        print(j,a['codes'],flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(test,[0,1]))
if __name__=='__main__':run(Q/sys.argv[1])
