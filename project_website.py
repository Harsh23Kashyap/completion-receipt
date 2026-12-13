"""Expose the checked investigation while preserving the failed registered primary."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
 report=json.loads((ROOT/'INVESTIGATION_CHECKED.json').read_text());assert report['registered_primary'] is None and all(report['decision_witness_exception_replay'].values())
 for manifest in ['FREEZE.json','qa/first-collection-seal.json','qa/fresh-collection-seal.json','qa/investigation-seal.json']:
  obj=json.loads((ROOT/manifest).read_text())
  for name,value in obj.get('files',obj).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value,(manifest,name)
 cases=json.loads((ROOT/'cohort.json').read_text());source={};records={}
 for collection in ['first','fresh']:
  records[collection]={}
  for arm in ['native','syntax','dfa']:
   path=ROOT/'results'/collection/f'{arm}.jsonl';source[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
   records[collection][arm]=[json.loads(line) for line in path.read_text().splitlines()]
 for case in cases:
  case['shortest_suffix']=records['first']['dfa'][case['id']]['shortest_suffix']
  case['observed']={collection:{arm:[{'final':q['final'],'answer':q['answer'],'error':q['error'],'native_called':q['native_called']} for q in records[collection][arm][case['id']]['queries']] for arm in ['native','syntax','dfa']} for collection in ['first','fresh']}
 value={'mode':'boundary-investigation','registered_primary':None,'report':report,'source_sha256':source,'cases':cases,'upstream':'7a88a5b67f4f1940cec18e7f9fb654bdbb73ee23'}
 (ROOT/'website/study.json').write_text(json.dumps(value,separators=(',',':'))+'\n');print('1811source-bound prefix receipts projected; failed registered primary retained')

if __name__=='__main__':main()
