// @helper Return editable draft controls, including each building row and excluding file inputs.
function draftControls(form){
  return form.querySelectorAll('input:not([type=hidden]):not([type=file]),select,textarea')
}
// @main Keep in-progress fields in this browser tab. Restore only for the same broker and saved version.
function enableDraftAutosave(form){
  const prefix='tarnfield:draft:'+form.dataset.broker+':'
  const key=prefix+(form.elements.namedItem('cid')?.value||'new')
  const version=form.elements.namedItem('version')?.value||''
  const status=document.querySelector('#draft-autosave')
  const url=new URL(location.href)
  try {
    if(url.searchParams.has('created')){
      sessionStorage.removeItem(prefix+'new')
      url.searchParams.delete('created')
      history.replaceState(null,'',url)
    }
    const saved=JSON.parse(sessionStorage.getItem(key)||'null')
    if(saved?.version===version){
      const rows=form.querySelector('#building-rows')
      const template=form.querySelector('#building-template')
      rows.replaceChildren()
      for(let i=0;i<saved.rows;i++) rows.append(template.content.cloneNode(true))
      for(const [i,field] of draftControls(form).entries()){
        if(field.name!==saved.fields[i]?.name) continue
        if(field.type==='radio'||field.type==='checkbox') field.checked=saved.fields[i].checked
        else field.value=saved.fields[i].value
      }
      adjust()
      updateDraftCheck()
      status.textContent='Unsaved edits restored from this tab.'
    }
  }catch{ status.textContent='Auto-save unavailable. Use Save draft to keep changes.' }
  // @helper Snapshot visible and inactive fields and row count. Return no value and report storage failures.
  function save(){
    // @helper Read a form field's name, value and checked state for tab recovery.
    const fields=Array.from(draftControls(form),({name,value,checked})=>({name,value,checked}))
    try{
      sessionStorage.setItem(key,JSON.stringify({version,fields,rows:form.querySelector('#building-rows').children.length}))
      status.textContent='Edits saved in this tab.'
    }catch{ status.textContent='Auto-save unavailable. Use Save draft to keep changes.' }
  }
  form.addEventListener('input',save)
  form.addEventListener('change',save)
  // @helper Save row additions and removals after the editor updates the form.
  form.addEventListener('click',event=>{
    if(event.target.matches('#add-building,[data-remove-building]')) save()
  })
}
const autosaveForm=document.querySelector('#broker-draft')
if(autosaveForm) enableDraftAutosave(autosaveForm)
