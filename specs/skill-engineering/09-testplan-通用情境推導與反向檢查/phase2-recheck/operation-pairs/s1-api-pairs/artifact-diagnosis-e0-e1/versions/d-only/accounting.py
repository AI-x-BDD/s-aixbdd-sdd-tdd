from costs import *
def summarize():
    r=Q/'formal'
    a=get(Q/'acceptance.json')['usage'] if (Q/'acceptance.json').exists() else usage(Q)
    b=usage(r)
    return dict(synthetic=a,formal=b,total={k:a['known'][k]+b['known'][k] for k in a['known']},fee=None)
if __name__=='__main__':
    x=summarize();save(Q/'usage.json',x);print(x['total'],x['formal']['known'],x['formal']['unknown'])
