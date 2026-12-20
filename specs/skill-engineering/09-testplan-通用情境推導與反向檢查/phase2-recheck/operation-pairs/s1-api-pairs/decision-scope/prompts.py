from lab import *
old=load('../rewrite-trace/instructions.json')
base0=old['starts'][1]
marker='在實際編輯前先交付'
extra='形成合併、排除或移除的決定前，逐一確認其理由在每個受影響的業務條件下是否成立。'
starts=[base0,base0.replace(marker,extra+marker)]
later=old['later']
