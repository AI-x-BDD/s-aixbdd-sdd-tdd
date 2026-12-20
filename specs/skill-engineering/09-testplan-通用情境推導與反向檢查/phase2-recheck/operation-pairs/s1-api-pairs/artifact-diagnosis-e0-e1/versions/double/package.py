from scheduler import *
def package(d,s,v,blocked,forbidden):
    common={'rubric.md':(Q/'rubric.md').read_text()}
    common.update({P(k).name:x for k,x in d.items() if P(k).name in ['draft.md','spec.md','openapi.yaml','research.md','測試計劃-格式規範.md']})
    check(len(common)==6,'common')
    for i in FILES[s]:
        name=NAMES[i]
        if (v/name).exists():
            x=(v/name).read_bytes().decode()
            check(not any(z in x for z in forbidden+['記憶碼','ticket=','/Volumes/','/Users/','artifact-diagnosis','threadId','實驗組','對照組','若無法確認誰造成結果，請明列','形成修改決定前，依各項可確認的操作前狀態','next6.md','next7.md']),'leak')
            common[name]=x
        else:common['status.md']=('G 業務待決' if blocked else 'M 缺件')+'。本階段所需交付不齊。'
    return common
def exception(m,s):
    if 'status.md' not in m:return ''
    return '本階段必要文件不齊，請逐欄使用 status.md 的狀態碼並引用該檔，另引用任何可用的受評文件，不以其他文件補造缺件。'
def opportunity(m,s,a):
    codes=a['codes']
    if 'status.md' in m:check(set(codes)=={m['status.md'][0]},'missing_status')
    else:check(set(codes)<=set('01?'+('–' if s in 'TK' else '')) and (s not in 'TK' or codes[0 if s=='T' else 1]!='–'),'opportunity')
def status_test(root):
    root.mkdir()
    def test(j):
        o=root/str(j)
        m={'draft.md':'測試原稿。','status.md':['G 業務待決。','M 缺件。'][j]}
        a=grade(o,'R',m,2,exception(m,'R'));opportunity(m,'R',a)
        return a['codes']
    with ThreadPoolExecutor(2) as pool:save(root/'results.json',list(pool.map(test,range(2))))
if __name__=='__main__':status_test(Q/sys.argv[1])
