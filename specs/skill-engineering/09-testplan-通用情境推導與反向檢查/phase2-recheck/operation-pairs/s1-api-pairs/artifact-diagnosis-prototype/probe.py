from rpc import *
with Client(Q/'probes'/sys.argv[1],[tool('receipt','只接受測試回執',{'value':'string'})]) as c:
    print(c.turn('只呼叫一次 receipt，value 填 apple。完成後回答 OK。',lambda *a:'accepted'))
