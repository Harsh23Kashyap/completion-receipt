"""Post-collection failure investigation; registered primary remains withheld."""
import hashlib,json
from pathlib import Path
from check_results import complete_oracle,suffix_oracle,syntax_oracle
ROOT=Path(__file__).resolve().parent

def main():
 for manifest in ['FREEZE.json','qa/first-raw-seal.json','qa/first-collection-seal.json','qa/fresh-collection-seal.json']:
  data=json.loads((ROOT/manifest).read_text())
  for name,value in data.get('files',data).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value,(manifest,name)
 cohort=json.loads((ROOT/'cohort.json').read_text());collections={};saved={}
 for collection in ['first','fresh']:
  registered=json.loads((ROOT/'results'/collection/'CHECKED.json').read_text());assert registered['primary'] is None and not registered['complete']
  arms={};saved[collection]={}
  for arm in ['native','syntax','dfa']:
   rows=[json.loads(line) for line in (ROOT/'results'/collection/f'{arm}.jsonl').read_text().splitlines()];assert len(rows)==1811
   errors=[];correct=0;calls=0;seconds=0;witness_lengths=[]
   for case,row in zip(cohort,rows):
    assert row['id']==case['id'] and row['prefix']==case['prefix'] and len(row['queries'])==2
    suffix=suffix_oracle(case['prefix']);assert row['shortest_suffix']==suffix
    if suffix is not None:assert complete_oracle(case['prefix']+suffix);witness_lengths.append(len(suffix))
    for query,final in zip(row['queries'],[False,True]):
     expected=complete_oracle(case['prefix']) if final else suffix is not None
     assert query['native_called']==(arm=='native' or arm=='syntax' and syntax_oracle(case['prefix'],final))
     calls+=query['native_called'];seconds+=query['seconds']
     if query['error'] is not None:
      assert arm=='native' and case['id']==0 and final and query['error']=="IndexError('tuple index out of range')" and query['answer'] is None
      errors.append({'id':0,'prefix':'','final':True,'error':query['error']})
     else:assert query['answer']==expected,(collection,arm,case['id'],final);correct+=1
   assert len(errors)==(1 if arm=='native' else 0)
   arms[arm]={'correct_answers':correct,'exceptions':errors,'queries':3622,'native_calls':calls,'wall_seconds_descriptive':seconds,'positive_prefix_receipts':len(witness_lengths),'max_shortest_suffix_length':max(witness_lengths)}
   saved[collection][arm]=[{**row,'queries':[{k:v for k,v in query.items() if k!='seconds'} for query in row['queries']]} for row in rows]
  collections[collection]={'arms':arms,'calls_skipped_descriptive':arms['native']['native_calls']-arms['syntax']['native_calls'],'syntax_native_wall_ratio_descriptive':arms['syntax']['wall_seconds_descriptive']/arms['native']['wall_seconds_descriptive'],'registered_primary':None}
 replay={arm:saved['first'][arm]==saved['fresh'][arm] for arm in ['native','syntax','dfa']};assert all(replay.values())
 report={'scope':'Post-collection failure investigation, not a changed registered analysis or completed primary. Specialized finite sum-language domain; no LLM generation.','collections':collections,'decision_witness_exception_replay':replay,'frozen_records_unchanged':True,'registered_primary':None,'finding':'Pinned native API raises on empty final input; syntax-first and exact-domain control return false. Other recorded decisions agree with independent oracle.'}
 (ROOT/'INVESTIGATION_CHECKED.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
