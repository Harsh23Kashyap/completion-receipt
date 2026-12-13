import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {inspectPrefix} from './website/domain.mjs';
const study=JSON.parse(readFileSync('website/study.json','utf8'));assert.equal(study.registered_primary,null);
let exceptions=0;
for(const row of study.cases){const computed=inspectPrefix(row.prefix);assert.equal(computed.shortestSuffix,row.shortest_suffix);for(const collection of ['first','fresh'])for(const arm of ['native','syntax','dfa'])for(const query of row.observed[collection][arm]){if(query.error){assert.equal(arm,'native');assert.equal(row.prefix,'');assert.equal(query.final,true);assert.equal(query.error,"IndexError('tuple index out of range')");exceptions++;}else assert.equal(query.answer,query.final?computed.canEnd:computed.canContinue);}}
assert.equal(exceptions,2);
for(const value of ['a','1 +1;','1'.repeat(201),null])assert.throws(()=>inspectPrefix(value));
assert.equal(inspectPrefix('').canContinue,true);assert.equal(inspectPrefix('').canEnd,false);
console.log(`All ${study.cases.length}browser prefix/witness decisions match checked saved arms; two native boundary exceptions retained`);
