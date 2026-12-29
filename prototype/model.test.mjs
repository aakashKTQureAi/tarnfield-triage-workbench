import {test} from 'node:test'
import assert from 'node:assert/strict'
import {sample,tier,advice} from './model.mjs'
// @main Check sample independence and abstention. No inputs or outputs. Throws on mismatch.
test('separate cases and missing evidence',()=>{
  const s=sample(0)
  s.labels.push('Claims')
  assert.deepEqual(sample(0).labels,[])
  assert.equal(advice(s),'Unavailable')
  assert.equal(advice(sample(1)),'Quote')
  assert.equal(advice(sample(3)),'Refer')
})
// @main Check exact authority boundaries using synthetic values. No inputs or outputs. Throws on mismatch.
test('authority boundaries',()=>{
  for(const [value,result] of [[10,0],[10.01,1],[50,1],[51,2]]) assert.equal(tier({value}),result)
})
