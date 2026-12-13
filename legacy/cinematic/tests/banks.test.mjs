import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';import {resolve,compileEpisode} from '../bank-runtime.mjs';import {validate,total} from '../core.mjs';
const read=p=>JSON.parse(readFileSync(new URL('../'+p,import.meta.url)));
const manifest=read('banks/manifest.json');const b=Object.fromEntries(manifest.banks.map(n=>[n,read('banks/'+n+'.json')]));
test('unique ids',()=>{for(const bank of Object.values(b))assert.equal(new Set(bank.items.map(x=>x.id)).size,bank.items.length)});
test('reject spec-only',()=>assert.throws(()=>resolve(b.locomotion,'run')));
test('compile pilot',()=>{const e=validate(compileEpisode(read('episodes/pilot.json'),b));assert.equal(total(e),360);assert.equal(e.shots[2].action,'install');});
test('missing action rejected',()=>{const e=read('episodes/pilot.json');e.shots[0].performance='missing';assert.throws(()=>compileEpisode(e,b));});
