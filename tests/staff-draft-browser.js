const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {test}=require('node:test')

// @main Check assistant prefill, unsaved edits, and explicit broker request in isolated Chrome.
test('assistant edits a prefilled broker question',async t=>{
  const browser=await chromium.launch({channel:'chrome'})
  t.after(()=>browser.close())
  const page=await browser.newPage({viewport:{width:390,height:844}})
  const base='http://127.0.0.1:8767'
  // @helper Sign in as the supplied sample account. Return after the portal loads.
  async function login(index){
    await page.context().clearCookies()
    await page.goto(base)
    await page.selectOption('#demo',String(index))
    await page.getByRole('button',{name:'Get verification code →'}).click()
    await page.getByRole('button',{name:'Continue',exact:true}).click()
  }
  await login(0)
  await page.goto(base+'/?new')
  await page.getByRole('button',{name:'Review a conflict',exact:true}).click()
  await page.locator('[name=confirmed][value="3000000"]').check()
  await page.getByRole('button',{name:'Submit for review →'}).click()
  const url=page.url()
  await login(1)
  await page.goto(url)
  await page.getByText('AI draft',{exact:true}).waitFor()
  const question=page.getByRole('textbox',{name:'Question for the broker'})
  assert.match(await question.inputValue(),/current claims report/)
  await question.fill('Please attach a dated claims report covering five years.')
  await page.reload()
  assert.match(await question.inputValue(),/dated claims report/)
  await page.getByRole('button',{name:'Request broker details'}).click()
  await login(0)
  await page.goto(url)
  await page.getByText('Please attach a dated claims report covering five years.',{exact:true}).waitFor()
})
