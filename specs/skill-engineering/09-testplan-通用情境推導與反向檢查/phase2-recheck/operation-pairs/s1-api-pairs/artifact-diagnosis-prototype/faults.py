"""負向驗收使用一次性、無正式資料的副本。"""
from blind import *
import shutil,concurrent.futures
def tests():
    result={}
    def reject(name,fn):
        try:fn()
        except (ValueError,FileExistsError) as e:
            result[name]=str(e) if isinstance(e,ValueError) else 'exclusive_create'
            return
        raise AssertionError(name)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=P(tmp)
        def start(n):
            v=Vault(tmp/n,'s','original','echo')
            ticket=v.release();v.bind('s','t')
            v.call('s','t','edit','replace_once',dict(version=0,before='待填',after='abc'))
            return v,dict(version=1,echo='echo',ticket=ticket)
        v,a=start('main')
        reject('未交付提前放行',v.release)
        reject('缺件以最後文字代交',lambda:v.complete('t'))
        reject('提前讀取後段',lambda:v.call('s','t','future','inspect_part',dict(part=2)))
        reject('其他工作階段',lambda:v.call('other','t','x','submit',a))
        reject('錯誤回合',lambda:v.call('s','other','x','submit',a))
        reject('任意路徑',lambda:v.call('s','t','z','inspect_part',dict(part=1,path='../hidden')))
        reject('未開放工具',lambda:v.call('s','t','b','shell',{}))
        receipt=v.call('s','t','1','submit',a);snapshot=stamp(v.path)
        reject('同鍵重送',lambda:v.call('s','t','1','submit',a))
        reject('不同鍵重送',lambda:v.call('s','t','2','submit',a))
        reject('提交後編輯',lambda:v.call('s','t','3','replace_once',dict(before='abc',after='xyz',version=1)))
        reject('提交後尚未完成回合',v.release)
        reject('回合錯序',lambda:v.complete('other'))
        reject('已啟動位置重入',lambda:Vault(v.path,'x','xx','y'))
        check(json.loads(v.call('s','t','query','receipt',{}))['hash'] in receipt,'receipt')
        check(all(digest(v.path/f)==h for f,h in snapshot.items() if f!='timeline.jsonl'),'originals')
        result['回執遺失唯讀查詢']='same_hash'
        v.complete('t');v.release()
        reject('沿用前輪識別',lambda:v.bind('s','t'))
        v,a=start('stale')
        reject('過期版本',lambda:v.call('s','t','x','submit',dict(a,version=0)))
        reject('首次失敗後補交',lambda:v.call('s','t','y','submit',a))
        v,a=start('parallel')
        def submit(i):
            try:v.call('s','t',str(i),'submit',a);return 1
            except FileExistsError:return 0
        with concurrent.futures.ThreadPoolExecutor(4) as pool:check(sum(pool.map(submit,range(4)))==1,'concurrent')
        result['並行提交']='1/4 accepted'
        v.complete('t')
        p=v.path/'decision.md';p.chmod(0o600);p.write_bytes(b'fault')
        reject('控制端合成副本異動',v.release)
        reject('鎖前分數缺件',lambda:parse('{}',['z'],'R'))
        reject('匿名鍵重複',lambda:parse('{"z":["111","x"],"z":["110","y"]}',['z'],'R'))
        reject('分數長度',lambda:parse('{"z":["1","x"]}',['z'],'R'))
        for flag in '?–GM':
            check(parse(json.dumps({'z':['11'+flag,'證據']}),['z'],'R')['z'][0][-1]==flag and joint('11'+flag)=='?' and joint('0'+flag)=='0','status')
            result[flag]='原碼保留，與兩項成功合併為未知，含明確失敗合併為失敗'
        src=Q/'synthetic/a03';blind=Q/'blind/b01'
        for mode in ['提前揭組','變更鎖定分數','變更匿名材料','變更先前鎖']:
            target=tmp/mode;shutil.copytree(blind,target)
            if mode=='提前揭組':
                (target/'K-lock.json').rename(target/'unsealed')
                reject(mode,lambda:chain(target,src,5));check(result[mode]=='premature_reveal','premature')
            else:
                f={'變更鎖定分數':target/'F/scores.json','變更匿名材料':next((target/'D/materials').rglob('decision.md')),'變更先前鎖':target/'R-lock.json'}[mode]
                f.chmod(0o600);f.write_bytes(f.read_bytes()+b' ')
                reject(mode,lambda:chain(target,src,5))
    return result
if __name__=='__main__':
    results=tests();print(results);save(Q/'faults.json',results)
