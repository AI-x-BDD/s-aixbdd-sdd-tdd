from lab import *
a=load('../rewrite-trace/instructions.json')
b=a['starts'][2]
extra='執行修改時，逐項維持原稿中各業務條件、操作與受保護效果之間的對應關係。'
starts=[b,b.replace('完成 Phase 2 步驟 6',extra+'完成 Phase 2 步驟 6')]
later={'review':a['later']['review']}
