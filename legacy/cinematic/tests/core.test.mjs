import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';import {validate,sample,total} from '../core.mjs';
const e=JSON.parse(readFileSync(new URL('../episodes/pilot.json',import.meta.url)));
test('contract and length',()=>{validate(e);assert.equal(total(e),360);});
test('deterministic seek',()=>{const a=sample(e,240);sample(e,12);assert.deepEqual(sample(e,240),a);});
test('walk phase and facing',()=>{assert.ok(sample(e,45).walk);assert.notEqual(sample(e,45).phase,0);assert.equal(sample(e,45).facing,1);});
test('installation persists',()=>{assert.equal(sample(e,179).installed,false);assert.equal(sample(e,269).installed,true);assert.equal(sample(e,270).installed,true);});
test('reject invalid continuity',()=>{const bad=structuredClone(e);bad.shots[1].from[0]=99;assert.throws(()=>validate(bad));});
test('reject invalid frames',()=>assert.throws(()=>sample(e,360)));
test('every shot has unique angle and max 90 frames',()=>{for(let i=0;i<e.shots.length;i++){assert.ok(e.shots[i].frames<=90);if(i)assert.notEqual(e.shots[i].kind,e.shots[i-1].kind);}});
