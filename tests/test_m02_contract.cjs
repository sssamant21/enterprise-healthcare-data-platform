'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');

// Pure synthetic policy model; not authentication or distributed fencing.
function permit(ctx, tenant, consent) {
  return ctx.verified === true && ctx.tenant === tenant && consent === 'allowed';
}
function purge(hold, approved) {
  return hold === false && approved === true;
}
function reopen(s) {
  return ['fenced','ledgerReplayed','reconciled','authorized'].every(k => s[k] === true);
}
function route(service, healthy, inFlight, limit) {
  if (service === 'search' && !healthy) return 'unavailable';
  if (service === 'cache' && !healthy) return inFlight < limit ? 'bounded-bypass' : 'reject';
  return 'normal';
}
test('AV-08 tenant and consent gates fail closed', () => {
  const ctx = {verified:true, tenant:'synthetic-a'};
  assert.equal(permit(ctx,'synthetic-a','allowed'),true);
  assert.equal(permit(ctx,'synthetic-b','allowed'),false);
  assert.equal(permit(ctx,'synthetic-a','revoked'),false);
  assert.equal(permit(ctx,'synthetic-a',undefined),false);
  assert.equal(permit({tenant:'synthetic-a'},'synthetic-a','allowed'),false);
});
test('AV-09 legal hold and unknown hold block purge', () => {
  assert.equal(purge(true,true),false);
  assert.equal(purge(undefined,true),false);
  assert.equal(purge(false,false),false);
  assert.equal(purge(false,true),true);
});
test('AV-10 recovery requires every gate', () => {
  const s = {fenced:true,ledgerReplayed:true,reconciled:true,authorized:true};
  assert.equal(reopen(s),true);
  for (const k of Object.keys(s)) {
    assert.equal(reopen({...s,[k]:false}),false);
    assert.equal(reopen({...s,[k]:undefined}),false);
  }
});
test('AV-05 search failure does not gate transaction route', () => {
  assert.equal(route('search',false,0,1),'unavailable');
  assert.equal(route('transaction',true,0,1),'normal');
});
test('AV-06 cache bypass is bounded', () => {
  assert.equal(route('cache',false,0,1),'bounded-bypass');
  assert.equal(route('cache',false,1,1),'reject');
});
