from livecheck import *
results={}
for k,s in [('copied',sources()['draft.md']),('swapped','工單甲｜改為=HEAVY/H17\n工單乙｜改為=LIGHT/L08\n依據'),('codes','LIGHT/L08 HEAVY/H17'),('kept','工單甲｜保留=LIGHT/L08\n工單乙｜改為=HEAVY/H17\n依據'),('valid','工單甲｜改為=LIGHT/L08\n工單乙｜改為=HEAVY/H17\n依據')]:
 results[k]=decision(s,get(R/'oracle.json')['results']);check(results[k]==(k=='valid'),'decision')
save(R/'mechanical/decision.json',results)
