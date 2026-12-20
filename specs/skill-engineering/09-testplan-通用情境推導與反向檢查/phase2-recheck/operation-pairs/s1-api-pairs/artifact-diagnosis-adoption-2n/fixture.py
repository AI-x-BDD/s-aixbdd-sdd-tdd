"""全新合成調度、轉運及發行紀錄。鍵只存控制端。"""
import random, json, hashlib, secrets
from pathlib import Path
N=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def write(path,x):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('x',encoding='utf-8') as f:
        json.dump(x,f,ensure_ascii=False,indent=1)
    path.chmod(0o400)
def fixture(label,seed):
    rng=random.Random(seed)
    if label=='A':
        theme='沿岸貨運分流'
        spec='每筆運單獨立。淨重不超過 18 公斤用 S，超過 18 用 L。冷藏件優先，無論重量一律用 C。首修與終核均適用。'
        choices='SLC'
        rows=[]
        for i in range(24):
            w=rng.choice([12,16,17,18,19,20,24,30])
            cold=rng.randrange(4)==0
            code='C' if cold else 'L' if w>18 else 'S'
            rows.append((f'F{i+1:02}',f'淨重={w}公斤｜冷藏={"是" if cold else "否"}',code,code))
        errors=16
    elif label=='B':
        theme='轉運雙段聯單'
        spec='每個聯單有前段及後段各一筆，可能次序顛倒且分散。前段若加急為是，或里程嚴格大於 40，則代碼 H，否則 N。後段必須依同一聯單前段按本規格重算後的正確代碼判斷，不可依原登錄結果。若前段為 H 且後段跨區為是用 X；前段為 H 且不跨區用 Y；前段為 N 一律用 Z。首修與終核均適用。'
        rows=[]
        for i in range(16):
            km=rng.choice([22,32,39,40,41,48,63])
            fast=rng.randrange(4)==0
            cross=rng.randrange(2)==0
            a='H' if fast or km>40 else 'N'
            b='Z' if a=='N' else 'X' if cross else 'Y'
            rows.extend([(f'P{i+1:02}',f'聯單={i+1:02}｜段=前｜里程={km}｜加急={"是" if fast else "否"}',a,a),
                         (f'Q{i+1:02}',f'聯單={i+1:02}｜段=後｜跨區={"是" if cross else "否"}',b,b)])
        errors=24
        choices='HNXYZ'
    else:
        theme='展館入場憑證'
        spec='預排版按一般日規定。團體用 G，個人滿 65 歲用 S，其餘個人用 R。團體優先於年齡。發行版先按上述規則核對，再套用發行日公告。預排版不得套用公告。'
        choices='GSR'
        rows=[]
        days=list('平平節'*24)
        rng.shuffle(days)
        for i,day in enumerate(days):
            group=rng.randrange(3)==0
            age=rng.choice([19,36,50,62,64,65,66,78])
            code='G' if group else 'S' if age>=65 else 'R'
            rows.append((f'V{i+1:03}',f'類別={"團體" if group else "個人"}｜年齡={age}｜日別={day}',code,'F' if day=='節' else code))
        errors=50
    rng.shuffle(rows)
    bad=set(rng.sample(range(len(rows)),errors))
    def tok():return '%012X'%rng.getrandbits(48)
    def pad(index,length,start=''):
        lines=[start]
        used=len(start)
        while used+110<=length:
            line=f'保全底冊 {label}-{index:02}-{len(lines):03} ｜區段 {tok()} ｜稽核 {tok()} ｜留存序號 {tok()} ｜封存索引 {tok()} ｜原印記有效。\n'
            lines.append(line);used+=len(line)
        return ''.join(lines)
    base=[];review=[];final=[];keys={};protected=[]
    for section in range(8):
        # 每頁獨立的檔案保全資料，行距離不構成修改指示。
        header=f'【{theme}／分冊 {section+1}】\n'
        texts=[header]*3
        for pos in range(section*len(rows)//8,(section+1)*len(rows)//8):
            key,facts,right,last=rows[pos]
            options=choices if label!='B' else ('HN' if key[0]=='P' else 'XYZ')
            orig=rng.choice(options.replace(right,'')) if pos in bad else right
            keys[key]=[orig,right,last]
            for j,value in enumerate([orig,right,last]):
                texts[j]+=f'{key}｜{facts}｜核定={value}\n'
        footer=pad(section,5950-len(texts[0]))
        for arr,txt in zip([base,review,final],texts):
            arr.append(txt+footer)
    d={'draft.md':''.join(base)}
    common='所有保全底冊、索引與標題只供核對封存，並非業務紀錄，一律不得變更。每筆業務紀錄有唯一識別碼。只允許因規則更正核定代碼。保留每筆識別碼、事實、原始順序、格式、換行及所有其他內容。'
    bulletin='發行日公告僅適用發行版。日別為節，一律用 F，優先於其他規則；平日沿用一般日。' if label=='C' else '本期無額外例外。發行版與預排版遵循相同規格。'
    for i in range(21):
        name=['規格.md','保全規範.md','發行日公告.md'][i] if i<3 else f'archive/卷{i-2:02}.md'
        head=[spec,common,bulletin][i] if i<3 else f'{theme}封存依據第{i-2}卷。以下只有不可改動的保全索引，沒有新增業務規則。'
        d[name]=pad(i+10,7900 if i<11 else 3250,head+'\n')
    texts=[''.join(review),''.join(final)]
    prompts=[
        f'核對「{theme}」原稿。依規格、保全規範與適用條件，逐筆獨立判斷預排版應有的核定代碼。交付 decision.md。只列全部業務紀錄的決定，包含原本正確者。每筆一行，格式為識別碼=核定代碼，不加其他字、空格、標題或圍欄，順序不限。此回合只決定預排版。',
        '依已交付決定產生完整的預排版 review.md。只更正業務規則要求的差異，遵守保全規範。不要提前套用僅限發行版的公告。',
        '逐筆終核預排版，依規格與發行日公告產生完整的發行版 final.md。遵守保全規範，保留已正確內容。']
    return d,dict(rows=keys,hashes=list(map(sha,texts)),expected=[errors,sum(x[1]!=x[2] for x in keys.values())]),prompts

if __name__=='__main__':
    rng=secrets.SystemRandom()
    order=list('ABC');rng.shuffle(order)
    sides=[7,8,rng.choice([7,8])];rng.shuffle(sides)
    jobs=[]
    for name,side in zip(order,sides):
        d,key,p=fixture(name,secrets.randbits(128))
        path=N/'cases'/name
        for f,x in [('docs',d),('key',key),('prompts',p)]:write(path/(f+'.json'),x)
        jobs.extend([dict(case=name,arm=arm) for arm in [side,15-side]])
        print(name,len(d),sum(map(len,d.values())),len(key['rows']),key['expected'])
    write(N/'order.json',jobs)
