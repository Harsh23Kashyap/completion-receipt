import itertools,json,random
from pathlib import Path

def generate():
 alphabet='0123+;'
 short=[''.join(chars) for length in range(5) for chars in itertools.product(alphabet,repeat=length)]
 rng=random.Random(90300);long=[];seen=set(short)
 while len(long)<256:
  terms=[str(rng.randrange(10000)) for _ in range(rng.randrange(2,16))]
  text='+'.join(terms)+';';mode=len(long)%4
  if mode==0:text=text[:rng.randrange(5,len(text)+1)]
  elif mode==1:text=text[:rng.randrange(len(text))]+';'+text[rng.randrange(len(text)):]
  elif mode==2:text=text.replace('+','++',1)
  if 5<=len(text)<=200 and text not in seen:seen.add(text);long.append(text)
 return [{'id':i,'prefix':text,'group':'exhaustive_short' if i<len(short) else 'authored_long'} for i,text in enumerate(short+long)]

if __name__=='__main__':Path('cohort.json').write_text(json.dumps(generate(),indent=2)+'\n')
