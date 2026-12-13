"""Recheck native records, specialized witnesses, projections and withheld primary."""
import hashlib,json,math
from pathlib import Path
from check_results import complete_oracle,suffix_oracle,syntax_oracle
from make_cohort import generate
ROOT=Path(__file__).resolve().parent

def main():
 for manifest in ['FREEZE.json','qa/first-raw-seal.json','qa/first-collection-seal.json','qa/fresh-collection-seal.json','qa/investigation-seal.json']:
  data=json.loads((ROOT/manifest).read_text())
  for name,value in data.get('files',data).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value,(manifest,name)
 study=json.loads((ROOT/'website/study.json').read_text());report=json.loads((ROOT/'INVESTIGATION_CHECKED.json').read_text())
 assert study['mode']=='boundary-investigation' and study['registered_primary'] is None and report==study['report']
 assert all(report['decision_witness_exception_replay'].values()) and report['registered_primary'] is None
 cohort=json.loads((ROOT/'cohort.json').read_text());assert cohort==generate() and len(study['cases'])==1811
 for collection in ['first','fresh']:
  registered=json.loads((ROOT/'results'/collection/'CHECKED.json').read_text());assert registered['primary'] is None and not registered['complete']
  for arm in ['native','syntax','dfa']:
   path=ROOT/'results'/collection/f'{arm}.jsonl';assert hashlib.sha256(path.read_bytes()).hexdigest()==study['source_sha256'][str(path.relative_to(ROOT))]
   rows=[json.loads(line) for line in path.read_text().splitlines()];assert len(rows)==1811
   correct=exceptions=calls=0;seconds=0
   for expected,row,projected in zip(cohort,rows,study['cases']):
    assert expected['id']==row['id']==projected['id'] and expected['prefix']==row['prefix']==projected['prefix'] and expected['group']==projected['group']
    suffix=suffix_oracle(row['prefix']);assert suffix==row['shortest_suffix']==projected['shortest_suffix']
    assert len(row['queries'])==2
    assert [{k:v for k,v in q.items() if k!='seconds'} for q in row['queries']]==projected['observed'][collection][arm]
    for query,final in zip(row['queries'],[False,True]):
     assert query['final']==final and math.isfinite(query['seconds']) and query['seconds']>=0
     expected_answer=complete_oracle(row['prefix']) if final else suffix is not None
     assert query['native_called']==(arm=='native' or arm=='syntax' and syntax_oracle(row['prefix'],final))
     if query['error']:
      assert row['id']==0 and final and arm=='native' and query['answer'] is None and query['error']=="IndexError('tuple index out of range')";exceptions+=1
     else:assert query['answer']==expected_answer;correct+=1
     calls+=query['native_called'];seconds+=query['seconds']
   summary=report['collections'][collection]['arms'][arm]
   assert (correct,exceptions,calls)==(summary['correct_answers'],len(summary['exceptions']),summary['native_calls'])
   assert math.isclose(seconds,summary['wall_seconds_descriptive'],rel_tol=1e-12,abs_tol=1e-15)
 print('All21732saved query outcomes, 1811witness projections and frozen records checked; registered primary remains null')

if __name__=='__main__':main()
