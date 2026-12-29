// @helper Fill local credentials from the selected sample account. Change event in, no return.
document.querySelector('#demo')?.addEventListener('change',({target})=>{
  target.form.email.value='user'+target.value+'@example.test'
  target.form.phone.value='+1202555014'+target.value
})
// @helper Return to the previous form. No inputs or return.
document.querySelector('#back')?.addEventListener('click',()=>history.back())
// @helper Dismiss header menus outside the click target. Returns nothing.
document.addEventListener('click',({target})=>{
  for(const menu of document.querySelectorAll('.menu[open]')) if(!menu.contains(target)) menu.open=false
})
// @helper Show applicable quote and coverage controls. No inputs or return.
function adjust(){
  for(const box of document.querySelectorAll('[data-choice]')) box.disabled=box.hidden=document.querySelector('[name=choice]').value!=='Quote'
  for(const box of document.querySelectorAll('[data-coverage]')){
    const value=document.querySelector('select[name=coverage]').value
    box.disabled=box.hidden=value!==box.dataset.coverage&&value!=='Both'
  }
}
document.addEventListener('change',adjust)
adjust()
// @helper Count enabled selections and update training controls after a click or change. No return.
function selection({target}){
  if(!document.querySelector('#run')) return
  let count=0
  for(const input of document.querySelectorAll('[name=selected]:enabled')){
    if(target.id==='all'||target.id==='clear') input.checked=target.id==='all'
    if(input.checked) count++
  }
  document.querySelector('#count').textContent=count+' selected'
  for(const button of document.querySelectorAll('#run button[name=op]')) button.disabled=!count
}
document.addEventListener('click',selection)
document.addEventListener('change',selection)

// @helper Match the server's positive whole-dollar rule. Takes a field string and returns a boolean.
function validDollars(value){
  const digits=value.replace(/[$,]/g,'').trim()
  return /^[0-9]{1,13}$/.test(digits)&&Number(digits)>0
}
// @helper Return missing or invalid entries by line for the optional building schedule.
function scheduleFeedback(value){
  const messages=[]
  for(const [index,line] of value.split(/\r?\n/).entries()){
    if(!line.trim()) continue
    // @helper Trim surrounding whitespace from each schedule column.
    const [address,use,building,contents,...extra]=line.split('|').map(part=>part.trim())
    const issues=[]
    if(!address) issues.push('add the address')
    if(!use) issues.push('add building use')
    if(!building) issues.push('add the building value')
    else if(!validDollars(building)) issues.push('use a positive whole-dollar building value')
    if(contents&&!validDollars(contents)) issues.push('use a positive whole-dollar contents value')
    if(extra.length) issues.push('keep only address, use, building value and optional contents')
    if(issues.length) messages.push(`Line ${index+1} · ${issues.join(', ')}`)
  }
  return messages.join(' | ')
}
// @main Update the broker draft checklist and building feedback after edits. No network calls or return value.
function updateDraftCheck(){
  const form=document.querySelector('#broker-draft')
  if(!form) return
  // @helper Look up a named control within the broker form. Returns its DOM element.
  const active=name=>form.elements.namedItem(name)
  const property=active('coverage').value!=='General liability'
  const liability=active('coverage').value!=='Property'
  const missing=[]
  const fields=[['name','legal business name'],['start','requested start date'],['agency','agency'],
    ['address','business address'],['locations','operating locations'],['operations','business operations']]
  if(liability) fields.push(['limits','per occurrence limit'],['aggregate','aggregate limit'],['exposure','exposure'])
  for(const [name,label] of fields) if(!active(name).value.trim()) missing.push(label)
  if(property&&!validDollars(active('building').value)) missing.push('positive whole-dollar building value')
  if(property&&active('contents').value.trim()&&!validDollars(active('contents').value)) missing.push('valid optional contents value')
  if(!active('whatsapp').checked) missing.push('WhatsApp confirmation')
  const building=Number(active('building').value.replace(/[$,]/g,''))
  // @helper The amount comparison below checks each extracted source against the entered value.
  const sourced=form.querySelectorAll('[name=confirmed]')
  const chosen=form.querySelector('[name=confirmed]:checked')
  if(property&&building&&Array.from(sourced).some(source=>Number(source.value)!==building)&&Number(chosen?.value)!==building)
    missing.push('confirmation of the building amount against the sources')
  const feedback=property?scheduleFeedback(active('additional').value):''
  document.querySelector('#schedule-feedback').textContent=feedback
  active('additional').setCustomValidity(feedback)
  if(feedback) missing.push('additional building details')
  const check=document.querySelector('#draft-check')
  check.textContent=missing.length?'Before submitting, complete: '+missing.join(', ')+'.':'Submission fields complete. Check any document warnings below.'
}
document.querySelector('#broker-draft')?.addEventListener('input',updateDraftCheck)
document.querySelector('#broker-draft')?.addEventListener('change',updateDraftCheck)
updateDraftCheck()
