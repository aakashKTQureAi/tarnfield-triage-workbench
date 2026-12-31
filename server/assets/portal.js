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
  let holdout=false
  for(const input of document.querySelectorAll('[name=selected]:enabled')){
    if(target.id==='all'||target.id==='clear') input.checked=target.id==='all'
    if(input.checked){
      count++
      holdout ||= input.dataset.holdout==='yes'
    }
  }
  document.querySelector('#count').textContent=count+' selected'
  for(const button of document.querySelectorAll('#run button[name=op]')) button.disabled=!count||(button.value==='train'&&holdout)
}
document.addEventListener('click',selection)
document.addEventListener('change',selection)

// @helper Match the server's positive whole-dollar rule. Takes a field string and returns a boolean.
function validDollars(value){
  const digits=value.replace(/[$,]/g,'').trim()
  return /^[0-9]{1,13}$/.test(digits)&&Number(digits)>0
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
  const feedback=checkBuildingRows(property)
  if(feedback) missing.push('additional building details')
  const check=document.querySelector('#draft-check')
  check.textContent=missing.length?'Before submitting, complete: '+missing.join(', ')+'.':'Submission fields complete. Check any document warnings below.'
}
// @helper Copy the explicitly confirmed source amount into the editable Building value field.
for(const option of document.querySelectorAll('#broker-draft [name=confirmed]')){
  option.addEventListener('click',()=>{
    const building=option.form.elements.namedItem('building')
    building.value=option.value
    building.dispatchEvent(new Event('input',{bubbles:true}))
  })
}
document.querySelector('#broker-draft')?.addEventListener('input',updateDraftCheck)
document.querySelector('#broker-draft')?.addEventListener('change',updateDraftCheck)
updateDraftCheck()

// @helper Start an evidence upload when files are selected. Keep the draft save as the form action.
document.querySelector('#draft-files')?.addEventListener('change',({target})=>{
  const upload=target.form.querySelector('[data-upload-first]')
  if(!upload||!target.files.length) return
  const progress=target.form.querySelector('#upload-progress')
  progress.hidden=false
  progress.textContent='Reading your documents…'
  target.form.requestSubmit(upload)
})

// @helper Validate each building's labeled inputs and update inline messages. Returns whether a row needs changes.
function checkBuildingRows(enabled){
  let incomplete=false
  for(const row of document.querySelectorAll('.building-row')){
    const [address,use,value,contents]=row.querySelectorAll('input')
    const issues=[]
    if(enabled&&(address.value||use.value||value.value||contents.value).trim()){
      if(!address.value.trim()) issues.push('Enter the building address.')
      if(!use.value.trim()) issues.push('Enter the building use.')
      if(!validDollars(value.value)) issues.push('Enter the building value in whole dollars.')
      if(contents.value.trim()&&!validDollars(contents.value)) issues.push('Enter contents in whole dollars or leave it blank.')
    }
    const message=issues.join(' ')
    if(message) incomplete=true
    row.querySelector('.building-feedback').textContent=message
    address.setCustomValidity(message)
  }
  return incomplete
}
// @helper Add or remove a building in the draft after a button click. Keep focus in the building editor.
document.querySelector('#additional-buildings')?.addEventListener('click',({target})=>{
  if(target.id==='add-building'){
    const rows=document.querySelector('#building-rows')
    rows.append(document.querySelector('#building-template').content.cloneNode(true))
    rows.lastElementChild.querySelector('input').focus()
  }else if(target.matches('[data-remove-building]')){
    target.closest('.building-row').remove()
    document.querySelector('#add-building').focus()
  }
  updateDraftCheck()
})

// @helper Remove a pasted leading currency symbol before form validation and autosave.
document.addEventListener('input',({target})=>{
  if(target.matches('.currency-control input')&&target.value.trimStart().startsWith('$'))
    target.value=target.value.trimStart().slice(1).trimStart()
},true)
