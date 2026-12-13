"""Independent lexical/arithmetic oracle and brute-force witness checker."""
import argparse,itertools,json,math,re
from functools import lru_cache
from pathlib import Path
from make_cohort import generate
ROOT=Path(__file__).resolve().parent


def complete_oracle(text):
 if not re.fullmatch(r'[0-9]+(?:\+[0-9]+)*;',text):return False
 values=[int(x) for x in text[:-1].split('+')]
 return all(x%2==1 for x in values) and sum(values)%2==0


def syntax_oracle(text,final):
 if final:return bool(re.fullmatch(r'[0-9]+(?:\+[0-9]+)*;',text))
 return bool(re.fullmatch(r'(?:[0-9]+\+)*[0-9]*',text)) or bool(re.fullmatch(r'[0-9]+(?:\+[0-9]+)*;',text))


@lru_cache(maxsize=None)
def suffix_oracle(text):
 for size in range(5):
  for chars in itertools.product('0123+;',repeat=size):
   suffix=''.join(chars)
   if complete_oracle(text+suffix):return suffix
 return None


def main():
 parser=argparse.ArgumentParser();parser.add_argument('collection',choices=['first','fresh']);args=parser.parse_args()
 cohort=json.loads((ROOT/'cohort.json').read_text());assert cohort==generate() and len(cohort)==1811
 folder=ROOT/'results'/args.collection;byarm={};errors=[]
 for arm in ['native','syntax','dfa']:
  proof=json.loads((folder/f'{arm}-complete.json').read_text());assert proof['complete'] and proof['cases']==1811 and proof['llm_calls']==0
  rows=[json.loads(line) for line in (folder/f'{arm}.jsonl').read_text().splitlines()];assert len(rows)==1811
  for case,row in zip(cohort,rows):
   assert row['id']==case['id'] and row['prefix']==case['prefix'] and len(row['queries'])==2
   suffix=suffix_oracle(case['prefix']);assert row['shortest_suffix']==suffix,(arm,case['id'],'witness')
   for query,final in zip(row['queries'],[False,True]):
    assert query['final']==final and math.isfinite(query['seconds']) and query['seconds']>=0
    expected=complete_oracle(case['prefix']) if final else suffix is not None
    expected_call=arm=='native' or (arm=='syntax' and syntax_oracle(case['prefix'],final))
    assert query['native_called']==expected_call
    if query['error'] or query['answer']!=expected:errors.append({'arm':arm,'id':case['id'],'final':final,'actual':query['answer'],'expected':expected,'error':query['error']})
  byarm[arm]=rows
 calls={arm:sum(q['native_called'] for row in rows for q in row['queries']) for arm,rows in byarm.items()}
 timings={arm:sum(q['seconds'] for row in rows for q in row['queries']) for arm,rows in byarm.items()}
 primary={'native_calls':calls,'syntax_fraction_native_calls_avoided':1-calls['syntax']/calls['native'],'logical_queries_per_arm':3622,'query_seconds_descriptive':timings,'syntax_native_wall_ratio':timings['syntax']/timings['native'],'dfa_native_wall_ratio':timings['dfa']/timings['native'],'scope':'Finite authored sum-language census; logical calls are not speedup. Exact domain DFA is stronger specialized control.'} if not errors else None
 report={'collection':args.collection,'complete':not errors,'cases':1811,'disagreements':errors,'primary':primary}
 (folder/'CHECKED.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'complete':not errors,'disagreements':len(errors),'primary':primary}))
 if errors:raise SystemExit(1)

if __name__=='__main__':main()
