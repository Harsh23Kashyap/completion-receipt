from domain import decision,shortest_suffix,advance,START,DEAD,ALPHABET
from check_results import complete_oracle,suffix_oracle,syntax_oracle
from collections import deque
fixtures=['','135+111;','135+110;','24+','113+002','1+1;1','135+111+','135+111+113;']
for text in fixtures:
 assert shortest_suffix(text)==suffix_oracle(text),text
 assert decision(text,True)==complete_oracle(text),text
 assert decision(text,True,False)==syntax_oracle(text,True),text
 assert decision(text,False,False)==syntax_oracle(text,False),text
seen={START};queue=deque([START])
while queue:
 state=queue.popleft()
 for char in ALPHABET:
  child=advance(state,char)
  if child!=DEAD and child not in seen:seen.add(child);queue.append(child)
assert len(seen)==7,len(seen)
print('Independent regex/arithmetic fixtures and all seven reachable specialized DFA states checked; no native study outcomes collected')
