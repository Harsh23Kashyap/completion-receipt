const alphabet='0123+;';
export function advance(state,char,semantic=true){
 const [phase,count,last]=state;
 if(phase==='dead'||phase==='done')return ['dead',0,0];
 if(/^[0-9]$/.test(char))return ['num',count,Number(char)%2];
 if(char==='+')return phase==='num'&&(!semantic||last===1)?['need',semantic?count^1:0,0]:['dead',0,0];
 if(char===';')return phase==='num'&&(!semantic||(last===1&&count===1))?['done',0,0]:['dead',0,0];
 return ['dead',0,0];
}
export function inspectPrefix(text){
 if(typeof text!=='string'||text.length>200||!/^[0-9+;]*$/.test(text))throw new Error('Use up to 200 ASCII digits, plus signs and semicolons. Spaces and other language features are outside this tool.');
 const states=[['need',0,0]];
 for(const char of text)states.push(advance(states.at(-1),char));
 const state=states.at(-1);let suffix=null;
 if(state[0]!=='dead'){
  const queue=[[state,'']],seen=new Set([JSON.stringify(state)]);
  while(queue.length){const [current,tail]=queue.shift();if(current[0]==='done'){suffix=tail;break;}for(const char of alphabet){const next=advance(current,char),key=JSON.stringify(next);if(next[0]!=='dead'&&!seen.has(key)){seen.add(key);queue.push([next,tail+char]);}}}
 }
 return {prefix:text,canContinue:suffix!==null,canEnd:state[0]==='done',shortestSuffix:suffix,completion:suffix===null?null:text+suffix,states,scope:'Specialized sum-language DFA in this browser. No native Python, LLM, TypeScript or general program verification is run.'};
}
