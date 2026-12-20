from lab import *
old=load('../rewrite-trace/instructions.json')
base0=old['starts'][1]
marker='在實際編輯前先交付'
extra='形成修改決定前，依各項可確認的操作前狀態，推導操作後允許與禁止的狀態轉移。'
starts=[base0,base0.replace(marker,extra+marker)]
later=old['later']
