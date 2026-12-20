"""沿用 15 秒樣片的標題、棋盤與測試矩陣，另建完整時間軸。"""
from pathlib import Path
import sys, json
base=Path('../story-preview/index.html').read_text()
head=base.split('const tl=')[0].replace('data-duration="15"', 'data-duration="126"')
head=head.replace('回到開發當時','220 項都通過了').replace('測試計畫<br>漏了<em>哪一步？</em>','這樣，就能<br><em>放心了嗎？</em>')
head=head.replace('</style>',Path('style.css').read_text()+'</style>')
subs=json.loads(Path('timing.json').read_text())['subs']
Path(sys.argv[1]).write_text(head+'const subs='+json.dumps(subs,ensure_ascii=False)+';\n'+Path('story.js').read_text()+'</script></body></html>')
