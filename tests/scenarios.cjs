const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {test}=require('node:test')
// @main Run alternate cases with a test context. Returns a promise, closes Chrome and fails on incorrect state.
test('authority, decline, admin selection and mobile layout',async t=>{
  const browser=await chromium.launch({channel:'chrome'})
  // @helper Release test resources after the case. No inputs. Returns a completion promise.
  t.after(()=>browser.close())
  const p=await browser.newPage()
  p.setDefaultTimeout(2500)
  // @helper Click the named button. Returns a browser promise.
  const hit=name=>p.getByRole('button',{name,exact:true}).click()
  await p.goto('http://127.0.0.1:8765')
  await require('./signin.js')(p)
  for(const index of [1,2,3]){
    await p.selectOption('#scenario',{index})
    await hit('Submit for review →')
    await hit('Underwriter')
    if(index===1) await p.selectOption('[name=choice]','Decline')
    else assert.equal(await p.inputValue('[name=choice]'),'Refer')
    await p.fill('[name=reason]','Initial review reason')
    await hit('Record decision')
    if(index!==1){
      assert.equal(await p.locator('#release').count(),0)
      await p.fill('[name=source]','Valuation.pdf')
      await p.fill('[name=reason]','Senior review reason')
      await hit('Record decision')
      assert.match(await p.innerText('main'),/Senior review reason/)
    }
    assert.match(await p.innerText('main'),/Initial review reason/)
    await hit('Send to broker')
  }
  await hit('System admin')
  await hit('Approve')
  await hit('Training examples')
  await hit('Select all eligible')
  await hit('Simulate training (2)')
  await p.selectOption('[name=category]','Claims history')
  await hit('Apply filters')
  await hit('Select all eligible')
  assert.equal(await p.locator('input:checked').count(),1)
  await p.setViewportSize({width:390,height:844})
  for(const name of ['System admin','Underwriter','Broker','Auditor']){
    await hit(name)
    // @helper Read document width in Chrome. No inputs. Returns pixels.
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390)
  }
})
