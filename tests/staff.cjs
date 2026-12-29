const {chromium}=require('playwright-core')
const {test}=require('node:test')
const assert=require('node:assert/strict')
// @main Exercise local signup with a test context. Returns a promise that rejects on broken validation or early approval.
test('staff invitation validates email and requires signup before approval',async t=>{
  const browser=await chromium.launch({channel:'chrome'})
  // @helper Close test Chrome without inputs. Returns the cleanup promise.
  t.after(()=>browser.close())
  const p=await browser.newPage()
  p.setDefaultTimeout(3000)
  await p.goto('http://127.0.0.1:8765/')
  await require('./signin.js')(p)
  await p.click('[data-action=role4]')
  await p.fill('[name=person]','Sam Green')
  for(const value of ['','invalid','REED@example.test','sam@example.test']){
    await p.getByLabel("Work email").fill(value)
    await p.getByRole("button",{name:"Simulate invitation"}).click()
    assert.equal(await p.locator('tbody tr').count(),value==='sam@example.test'?4:2)
  }
  assert.equal(await p.locator('[data-action=approve0]').count(),0)
  await p.click('[data-action=signup0]')
  await p.fill('#join [name=mobile]','+1 202 555 0150')
  await p.fill('#join [name=code]','246810')
  await p.click('#join button')
  await p.click('[data-action=approve0]')
  assert.match(await p.innerText('tbody tr:first-child'),/Active/)
})
