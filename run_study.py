"""Run both prospective collections serially, inspect outcomes only at terminal."""
import hashlib,json,os,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
 freeze=json.loads((ROOT/'FREEZE.json').read_text())
 for name,value in freeze['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value,name
 for name,value in freeze['author_files'].items():assert hashlib.sha256((ROOT/'author-code'/name).read_bytes()).hexdigest()==value,name
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT/'author-code',text=True).strip()==freeze['upstream_head']
 assert not subprocess.check_output(['git','diff','--name-only'],cwd=ROOT/'author-code',text=True).strip()
 env=os.environ.copy();env['PYTHONPATH']=str(ROOT/'author-code');allcomplete=True
 for collection,arms in [('first',['native','syntax','dfa']),('fresh',['dfa','syntax','native'])]:
  folder=ROOT/'results'/collection;folder.mkdir(parents=True,exist_ok=False);executions=[]
  for arm in arms:
   start=time.monotonic()
   with (folder/f'{arm}.log').open('wb') as log:
    try:
     result=subprocess.run([str(ROOT/'.venv/bin/python'),str(ROOT/'collect.py'),collection,arm],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1800)
     row={'arm':arm,'exit_code':result.returncode,'timeout':False}
    except subprocess.TimeoutExpired:row={'arm':arm,'exit_code':None,'timeout':True}
   row['elapsed_seconds']=time.monotonic()-start;executions.append(row);allcomplete&=row['exit_code']==0
   (folder/'executions.json').write_text(json.dumps(executions,indent=2)+'\n');print(collection,arm,'terminal',flush=True)
  if collection=='first':
   hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob('*')) if p.is_file()}
   (ROOT/'qa/first-raw-seal.json').write_text(json.dumps(hashes,indent=2)+'\n')
 if not allcomplete:raise SystemExit('At least one arm incomplete; partial records retained, full primary withheld')
 for collection in ['first','fresh']:subprocess.run([str(ROOT/'.venv/bin/python'),str(ROOT/'check_results.py'),collection],cwd=ROOT,check=True)

if __name__=='__main__':main()
