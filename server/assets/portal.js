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
