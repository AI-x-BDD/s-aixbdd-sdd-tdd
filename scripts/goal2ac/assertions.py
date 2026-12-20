from pathlib import Path
import json,sys
data=json.load(open(sys.argv[1]))
for group,cases in data.items():
 if not group.startswith(('final','native','patched')):continue
 for case,x in sorted(cases.items()):
  ok=case in ('ws_ok','ws_tool','http_normal')
  tool=case=='ws_failtool'
  a=case.startswith('http_')
  handshake=case in ('426','auth_ws')
  expected={'POST':1} if a else {'GET':1} if handshake else {'GET':1,'create':2 if case=='ws_tool' else 1}
  host=x['status'] or {}
  status=(host.get('status')=='completed' and x['stop'] is None) if ok else (host.get('status')=='failed' or host.get('fault') in ('tool','deadline')) and x['notice'] and x['stop'] and x['refusal'] and all(r['second_refused'] and r['recreate_refused'] for r in x['refusal'])
  checks=dict(host=bool(status),chain=x['chain'],rx=x['rx']==expected,match=x['equal_counts'],order=ok or tool or case=='http_timeout' or (x['before_notice'] and x['post_stop']==[]))
  print(group,case,x['rx'],x['stop'],[k for k,v in checks.items() if not v])
