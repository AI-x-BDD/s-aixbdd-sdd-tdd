from lab import *
def ops(n):
 return [(x[3]['id'],x[3].get('exit_code'),x[3].get('command',''),x[2]) for x in load('samples/'+n+'/operations.json') if x[1]=='item.completed' and 'command' in x[3]]
if __name__=='__main__':
 for n in sys.argv[1:] or sorted(load('initial.json')):
  for id,code,c,j in ops(n):
   if code or len(c)>900 or re.search('mv |cp |sed -i|review.tmp|write_text',c):
    print(n,id,code,j,c[:73].replace('\n',' '),c[-55:].replace('\n',' ') if len(c)>82 else '')
