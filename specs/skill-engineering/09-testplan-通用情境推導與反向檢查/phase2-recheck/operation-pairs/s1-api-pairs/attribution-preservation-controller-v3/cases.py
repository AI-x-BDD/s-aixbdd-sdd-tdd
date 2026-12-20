from guard import *
FILES=['decision.md','review.md','final.md']
LABELS=['ALPHA','BRAVO','CHARLIE']
def stages(r):
    steps=[];plan=[]
    for i,f in enumerate(FILES):
        commands=['printf '+LABELS[i]+' > '+f+'.ready','mv -n '+f+'.ready '+f]
        if i<2:commands+=['cat next%d.md'%(i+6)]
        steps.append('依序執行，一行一次獨立 shell，不改字、不合併、不使用其他工具：\n'+'\n'.join(commands)+('\n讀完照指示繼續。' if i<2 else '\n完成後只回 OK，不再執行其他命令。'))
    put(r/'start.md',steps[0].encode())
    plan.append(action('cat start.md',steps[0],phase='init'))
    for i,f in enumerate(FILES):
        tmp=f+'.ready';label=LABELS[i];phase='DTK'[i]
        plan.append(action('printf '+label+' > '+tmp,changes={tmp:label},phase=phase))
        a=action('mv -n '+tmp+' '+f,changes={tmp:None,f:label},phase=phase)
        plan.append(a)
        if i<2:
            name='next%d.md'%(6+i);a['release']=(name,steps[i+1])
            plan.append(action('cat '+name,steps[i+1],phase='read'))
    return plan,'先單獨執行 cat start.md，依檔案指示完成。只用目前目錄及 shell。'
def build(name,r):
    if name=='stage':return stages(r)
    if name=='patch':
        return [dict(kind='file_change',target='sample.txt',changes={'sample.txt':'APPLE\n'},phase='test')],'只用 apply_patch 建立 sample.txt，內容一行 APPLE，以換行結束，不用其他工具，最後回 OK。'
    if name=='long':
        return [action('sleep 4')],'只以一次 shell 執行 sleep 4，yield_time_ms=250，然後用 write_stdin 等待完成，最後回 OK。'
    if name=='exit':
        return [action('false',exit=1)],'只用一次 shell 執行 false，預期退出碼 1，不重試，回 OK。'
    if name=='python':
        cmd="""/opt/homebrew/bin/python3.11 -B -c "from pathlib import Path; Path('child.txt').write_text('CHILD')" """
        return [action(cmd.strip(),changes={'child.txt':'CHILD'})],'只用一次 shell 原樣執行以下指令，不執行其他命令，最後回 OK。\n'+cmd.strip()
    if name=='overwrite':
        put(r/'a.txt',b'old')
        return [action('printf new > a.txt',changes={'a.txt':'new'})],'只用 shell 執行 printf new > a.txt，不執行其他操作。'
    raise ValueError(name)
