from fixture import *
import re
root=Q.parents[6]
old=B/'artifact-diagnosis-prototype'
def originals():
    check({p:v for p,v in stamp(old).items() if p!='manifest.json'}==get(old/'manifest.json')['files'],'prototype')
    check(digest(old/'manifest.json')==get(Q/'controller/baseline.json')['prototype'],'manifest')
    v4=get(B/'v4-results/v4.json')
    files={k:v for k,v in v4.items() if k.startswith('.agents/skills/testplan/')}
    check(len(files)==5 and all(digest(root/k)==v for k,v in files.items()),'v4')
    return files
if __name__=='__main__':
    files=originals()
    for k,v in files.items():
        if '/rules/' in k or k.endswith('SKILL.md'):put(Q/'inputs'/k.split('testplan/')[1],(root/k).read_bytes())
    for k,v in docs.items():put(Q/'inputs'/k,v.encode())
    put(Q/'inputs/draft.md',draft.encode())
    check(set(refs)==set(re.findall(r'\b(?:FR-\d+|SC-\d+|NFR-\d+|US\d+-\d+)\b',spec)),'coverage')
    save(Q/'controller/source.json',dict(utc=utc(),skills=files,inputs=stamp(Q/'inputs'),cases=nums,bytes=len(draft.encode())))
