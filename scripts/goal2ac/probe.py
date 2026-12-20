import os,socket,sys
s=socket.socket()
s.bind(('127.0.0.1',39562))
s.listen()
for p in (39563,39562):
 try: socket.create_connection(('127.0.0.1',p),1);print('allowed',p)
 except OSError as e: print(p,e.errno)
