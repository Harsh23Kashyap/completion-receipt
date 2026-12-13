"""Specialized regular-language control, not a general ChopChop replacement."""
from collections import deque

DEAD=('dead',0,0)
START=('need',0,0)
ALPHABET='0123+;'


def advance(state,char,semantic=True):
 phase,count,last=state
 if phase in {'dead','done'}:return DEAD
 if char in '0123456789':
  if phase not in {'need','num'}:return DEAD
  return ('num',count,int(char)%2)
 if char=='+':
  if phase!='num' or (semantic and last!=1):return DEAD
  return ('need',count^1 if semantic else 0,0)
 if char==';':
  if phase!='num' or (semantic and (last!=1 or count!=1)):return DEAD
  return ('done',0,0)
 return DEAD


def state_after(text,semantic=True):
 state=START
 for char in text:state=advance(state,char,semantic)
 return state


def shortest_suffix(text,semantic=True):
 start=state_after(text,semantic)
 if start==DEAD:return None
 queue=deque([(start,'')]);seen={start}
 while queue:
  state,suffix=queue.popleft()
  if state[0]=='done':return suffix
  for char in ALPHABET:
   child=advance(state,char,semantic)
   if child!=DEAD and child not in seen:seen.add(child);queue.append((child,suffix+char))
 return None


def decision(text,final=False,semantic=True):
 return state_after(text,semantic)[0]=='done' if final else shortest_suffix(text,semantic) is not None
