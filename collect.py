"""One arm per clean process; no model generation or hidden substitution."""
import argparse,json,socket,time
from pathlib import Path
from domain import decision,shortest_suffix
ROOT=Path(__file__).resolve().parent


def main():
 parser=argparse.ArgumentParser();parser.add_argument('collection',choices=['first','fresh']);parser.add_argument('arm',choices=['native','syntax','dfa']);args=parser.parse_args()
 def offline(*a,**kw):raise RuntimeError('No network permitted')
 socket.socket.connect=offline
 out=ROOT/'results'/args.collection;out.mkdir(parents=True,exist_ok=True)
 target=out/f'{args.arm}.jsonl';assert not target.exists()
 start=time.perf_counter();checker=None
 if args.arm!='dfa':
  from native import make_checker
  checker=make_checker()
 setup=time.perf_counter()-start
 with target.open('w') as f:
  for case in json.loads((ROOT/'cohort.json').read_text()):
   row={'id':case['id'],'prefix':case['prefix'],'queries':[]}
   for final in [False,True]:
    began=time.perf_counter();called=False;error=None;answer=None
    try:
     if args.arm=='dfa':answer=decision(case['prefix'],final)
     elif args.arm=='syntax' and not decision(case['prefix'],final,semantic=False):answer=False
     else:called=True;answer=checker.realizable(case['prefix'],final=final)
    except Exception as exc:error=repr(exc)
    row['queries'].append({'final':final,'answer':answer,'native_called':called,'error':error,'seconds':time.perf_counter()-began})
   row['shortest_suffix']=shortest_suffix(case['prefix'])
   f.write(json.dumps(row,allow_nan=False)+'\n');f.flush()
 (out/f'{args.arm}-complete.json').write_text(json.dumps({'arm':args.arm,'cases':1811,'setup_seconds':setup,'complete':True,'llm_calls':0,'network':'disabled'},indent=2)+'\n')

if __name__=='__main__':main()
