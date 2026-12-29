const roles = ['Broker','Underwriting assistant','Underwriter','Auditor','System admin']
const scenarios = ['Missing claims report','Ready for quote','Senior referral','Guideline exception']
const $ = selector => document.querySelector(selector) // @helper Find the first DOM element for a CSS selector, or null.
const screen = $('#screen')
let role = 0, state, tab, timer
/** @helper Render a button with visible text, action identifier and optional CSS class. Returns HTML. */
function button(text, action, style='') {
  return `<button type="button" class="${style}" data-action="${action}">${text}</button>`
}
/** @helper Escape a display value for HTML text or quoted attributes. Returns a safe string. */
function esc(value) {
  return String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
}
/** @helper Show a short status message in the page and clear it after four seconds. Returns nothing. */
function notify(text) {
  clearTimeout(timer)
  $('#notice').textContent = text
  // @helper Clear the live message after its timeout. No arguments or return.
  timer = setTimeout(() => $('#notice').textContent = '',4000)
}
import {sample,tier,advice} from './model.mjs'
/** @helper Build a labeled draft input from a state key, label and optional type. Returns HTML. */
function field(key,label,type='text') {
  return `<label>${label}<input required name="${key}" type="${type}" value="${esc(state[key]??'')}"></label>`
}
/** @helper Build a picker from a field key, label, choices and current selection. Returns HTML. */
function select(key,label,choices,current) {
  let options=''
  for(const item of choices) options+=`<option ${item===current?'selected':''}>${esc(item)}</option>`
  return `<label>${label}<select name="${key}">${options}</select></label>`
}
/** @helper Render filenames from the current case as inert labels. No arguments. Returns HTML. */
function files() {
  let html=''
  for(const name of state.files) html+=`<div class="line"><b class="file ${name.endsWith('xlsx')?'xls':''}">${name.endsWith('xlsx')?'XLS':'PDF'}</b><div><h3>${esc(name)}</h3><p>${name==='Schedule.xlsx'?'Building schedule · 1 location':'Submission evidence'}</p></div></div>`
  return html
}
/** @main Render the current broker draft, its sample inputs and validation summary. No arguments. Returns HTML. */
function draft() {
  const s=state, conflict=s.n===0 && s.coverage!=='General liability'
  let choices=''
  for(const [value,source] of [[2,'Application · p. 3'],[3,'Schedule · row 8']]) choices+=`<label class="choice"><input required type="radio" name="value" value="${value}" ${s.value==value?'checked':''}><span>$${value},000,000<p>${source}</p></span></label>`
  return `<form id="draft"><div class="grid"><div><article><h2>Business details</h2><div class="fields">
  ${field('name','Legal business name')}${select('coverage','Coverage',['Property','General liability','Both'],s.coverage)}
  ${field('date','Requested start date','date')}${select('category','Submission category',['New business','Renewal','Other'],s.category)}</div>
  <details><summary>Broker, locations and coverage details</summary><div class="fields">
  ${field('broker','Broker name')}${field('agency','Agency')}${field('location','Business and operating address')}${field('use','Operations and building use')}
  ${s.coverage!=='Property'?field('limits','Occurrence / aggregate limits')+field('sales','Annual sales'):''}
  </div><p>Verified demo contacts · alex@example.test · +1 202 555 0149</p></details></article>
  <article><div class="row"><h2>Submission files</h2><small>${s.files.length} files</small></div>${files()}
  <label class="upload">Add sample files · Names only<input type="file" multiple accept=".pdf,.xlsx,.png,.jpg"></label></article></div>
  <article><h2>Submission check</h2>
  ${conflict?`<div class="warn"><b>Confirm the building value</b><p>Two documents show different amounts. Choose the correct one.</p></div><div class="stack">${choices}</div>`:`<div class="line good">✓　${s.coverage==='General liability'?'Liability selected':'Building value · $'+s.value+'M'}</div>`}
  ${s.claims?'<div class="line good">✓　Claims history provided</div>':'<div class="warn"><b>Claims history missing</b><p>You can submit now. We may ask for the last five years.</p></div>'}
  <div class="stack"><button class="primary">Submit for review　→</button></div><p>Draft saved in this tab. Uploaded files are simulated.</p></article></div></form>`
}
/** @helper Render the current case events. A true publicOnly flag hides internal events. Returns HTML. */
function timeline(publicOnly=false) {
  let rows=''
  for(const e of state.history) if(!publicOnly||e.public) rows+=`<div><h3>${esc(e.title)}</h3><p>${esc(e.detail)}</p><small>${e.time} · ${esc(e.actor)}</small></div>`
  return `<article><h2>${publicOnly?'Submission progress':'Case history · Read only'}</h2><div class="track">${rows}</div></article>`
}
/** @main Show the submitted case to its broker, including released messages only. Returns HTML without arguments. */
function track() {
  const s=state
  let next='<h2>Review in progress</h2><p>No action needed. Check here for updates.</p>'
  if(s.status==='Action needed') next=`<h2>Reply to underwriting</h2><p>${esc(s.question)}</p>
  <form id="reply" class="stack"><label>Your reply<textarea required name="answer">Here is the updated five-year claims report.</textarea></label>
  <p>Sample attachment · Claims-history.pdf</p><button class="primary">Send reply</button></form>`
  if(s.status==='Decision made') next=s.sent?`<h2>${s.final} · Released</h2><p>${esc(s.sent)}</p>`:'<h2>Decision made</h2><p>Your message is awaiting release.</p>'
  return `<div class="grid"><div>${timeline(true)}</div><div><article>${next}</article><article><h2>Submitted files</h2>${files()}</article></div></div>`
}
/** @helper Render the private sample scores and rationale for the active case. Returns HTML without arguments. */
function signals() {
  const s=state, ready=advice(s)!=='Unavailable', confidence=ready?0.93:0.62
  return `<article><div class="row"><h2>Internal assessment</h2><small>Simulated AI</small></div>
  <div class="pair"><div>Evidence confidence<strong>${confidence}</strong><progress value="${confidence}" max="1"></progress></div>
  <div>Guideline fit<strong>${ready?s.n===3?'0.21':'0.86':'Unavailable'}</strong></div></div>
  <b>Recommendation · ${advice(s)}</b><p>${!ready?'Verify five years of claims history.':s.n===3?'Demo guide exception · Senior review required.':tier(s)>s.level?'Value exceeds current authority.':'Within sample guide and authority.'}</p></article>`
}
/** @helper Show case documents, current findings and label picker. Returns HTML without arguments. */
function evidence() {
  const s=state
  let labels=''
  for(const tag of s.labels) labels+=`<span class="chip">${esc(tag)}</span>`
  let options=''
  for(const tag of library) options+=`<option>${esc(tag)}</option>`
  return `<article><h2>Evidence</h2><p>${esc(s.coverage)} · ${esc(s.location)} · ${esc(s.use)}</p>
  ${s.coverage!=='General liability'?`<p>Building · $${s.value}M ${s.n===0?'confirmed from $2M application / $3M schedule':''}</p>`:''}
  ${files()}<div class="${s.claims?'line good':'warn'}">${s.claims?'Five-year report · 12 days old':'Missing five-year claims report'}</div>
  <p>${esc(s.reply)}</p></article><article><h2>Case labels</h2>${labels}
  <form id="label" class="stack"><input aria-label="Case label" required list="tags" name="tag" placeholder="Choose or create a label"><datalist id="tags">${options}</datalist><button>Add or create label</button></form></article>`
}
const levels=['Standard','Senior','CUO']
/** @helper List immutable review entries for the current case. No arguments. Returns HTML. */
function reviews() {
  let html=''
  for(const r of state.reviews) html+=`<article><small>${r.actor} · ${r.time}</small><h2>${r.choice} ${r.destination?'→ '+r.destination:''}</h2><p>${esc(r.reason)}</p><p>${esc(r.terms)}</p><p>Evidence · ${esc(r.source)}</p></article>`
  return html
}
/** @main Show assistant work for the current exception only. No arguments. Returns HTML. */
function assistant() {
  const s=state
  if(s.n!==0 || s.verified) return '<article><h2>No open flags</h2><p>Underwriter records are read-only.</p></article>'
  if(s.status==='Action needed') return `<article><h2>Waiting for broker</h2><p>${esc(s.question)}</p></article>`
  return `<article><h2>${s.claims?'Verify the updated report':'Check missing claims history'}</h2>
  <p>${s.claims?'Compare the reply with the original files.':'No claims report was found. Ask for five years of history.'}</p>
  <form id="assistant" class="stack"><label>${s.claims?'Your findings':'Broker question'}<textarea required name="note">${s.claims?'Verified five years of claims history against the new report.':'Please send five years of claims history issued within the last 90 days.'}</textarea></label>
  <button class="primary">${s.claims?'Verify and return to underwriter':'Request broker details'}</button></form>
  <p>Email and WhatsApp alerts are simulated. Underwriter records are read-only.</p></article>`
}
/** @main Render the current authorized decision or review-before-send step. No arguments. Returns HTML. */
function decision() {
  const s=state, last=s.reviews.at(-1)
  if(s.sent) return `<article><h2>Released to broker</h2><p>${esc(s.sent)}</p><p>Policy handoff · Simulated</p></article>`
  if(s.final) return `<article><h2>Review broker message</h2><p>Decision saved. The broker sees the outcome only after Send.</p>
  <form class="stack" id="release"><textarea required aria-label="Broker message" name="message">${s.final==='Quote'?'We offer '+esc(last.terms):'We are unable to offer coverage for this submission.'}</textarea><button class="primary">Send to broker</button></form></article>`
  if(advice(s)==='Unavailable') return '<article><h2>Assistant review needed</h2><p>Resolve the evidence flag before a decision.</p></article>'
  const must=tier(s)>s.level
  return `<article><h2>${levels[s.level]} review</h2><p>${['Authority through $10M','Authority through $50M','Highest authority'][s.level]} · Assistant findings are read-only</p><p>${esc(s.finding||'')}</p>
  <form id="decision" class="stack">${select('choice','Human decision',must?['Refer']:s.level===2?['Quote','Decline']:['Quote','Decline','Refer'],s.choice)}
  ${must||s.choice==='Refer'?`<p>Destination · ${levels[Math.max(tier(s),s.level+1)]}</p>`:s.choice==='Decline'?'':`<div class="fields">${field('offer','Offered coverage')}${field('premium','Premium')}${field('limit','Limit')}${field('deductible','Deductible')}${field('conditions','Conditions')}</div>`}
  ${field('source','Evidence references or added document name')}
  <label>Reason · What did you verify and why?<textarea required name="reason">${esc(s.reason||'')}</textarea></label>
  <button class="primary">Record decision</button></form></article>`
}
const staffRoles=roles.slice(1)
let staff, library, examples, filter, feedback
/** @helper Return matching sample rows based on the current date range and category. No arguments. */
function matches() {
  // @helper Test one sample against active filters. Returns a boolean.
  return examples.filter(e=>(!filter.from||e.date>=filter.from)&&(!filter.to||e.date<=filter.to)&&(filter.category==='All'||e.tags.includes(filter.category)||e.auto.includes(filter.category)))
}
/** @main Render admin tabs using current sample users and examples. No arguments. Returns HTML. */
function admin() {
  let rows=''
  const tabs=`<footer>${button('Staff access','access',tab?'':'active')}${button('Training examples','dataset',tab?'active':'')}</footer>`
  if(!tab){
    for(const [i,user] of staff.entries()){
      const status=user.invited?'Invited':user.active?'Active':'Pending approval'
      const action=user.invited?button('Preview email','preview'+i):button(user.active?'Suspend':'Approve','approve'+i)
      rows+=`<tr><td><b>${esc(user.name)}</b><p>${esc(user.email)}</p></td><td>${select('user'+i,'',staffRoles,user.role)}</td><td>${status}</td><td>${action}</td></tr>`
      if(user.invited&&user.preview) rows+=`<tr><td colspan="4"><div class="guide"><small>Simulated email · To ${esc(user.email)}</small>
      <h2>Join Tarnfield as ${esc(user.role)}</h2><p>Hi ${esc(user.name)}, use your invitation to finish setting up staff access.</p>
      <footer>${button('Open signup link','signup'+i,'primary')}</footer></div></td></tr>`
    }
    return tabs+`<article><h2>Invite staff</h2><p>Use a sample address. Preview the signup email below, then approve the account after signup.</p>
    <form id="staff"><div class="fields"><label>Staff name<input name="person" required></label><label>Work email<input type="email" name="email" required placeholder="name@example.test"></label>
    ${select('permission','Role',staffRoles)}<footer><button class="primary">Simulate invitation</button></footer></div></form></article>
    <article><h2>Staff access</h2><div class="scroll"><table><thead><tr><th>Staff member</th><th>Role</th><th>Status</th><th>Access</th></tr></thead><tbody>${rows}</tbody></table></div></article>`
  }
  let count=0
  for(const e of matches()){
    const i=examples.indexOf(e)
    if(e.selected) count++
    rows+=`<tr><td><input type="checkbox" aria-label="Select ${e.id}" data-index="${i}" ${e.status==='Approved'?'':'disabled'} ${e.selected?'checked':''}></td>
    <td><b>${e.id}</b><p>${e.date}</p></td><td>${e.auto}<p>${e.choice}</p></td>
    <td><input aria-label="Labels for ${e.id}" name="tags${i}" value="${esc(e.tags.join(', '))}"></td><td>${select('status'+i,'',['Approved','Excluded','Unreviewed'],e.status)}</td></tr>`
  }
  return tabs+`<article><h2>Training examples</h2><p>Only approved cases can be selected. Applying filters clears the selection.</p>
  <form id="filter" class="fields"><label>Added from<input name="from" type="date" value="${filter.from}"></label>
  <label>Added to<input name="to" type="date" value="${filter.to}"></label>
  ${select('category','Case label',['All','Contested','Override','No recommendation',...library],filter.category)}
  <footer><button>Apply filters</button>${button('Reset','clearFilter')}</footer></form>
  <footer>${button('Select all eligible','all')}${button('Clear selection','none')}<b>${count} selected</b></footer>
  <div class="scroll"><table><thead><tr><th></th><th>Submission</th><th>Capture / decision</th><th>Labels</th><th>Review</th></tr></thead><tbody>${rows}</tbody></table></div>
  <footer>${button('Evaluate only','evaluate')}${button('Decline training','decline')}<button class="primary" data-action="train" ${count?'':'disabled'}>Simulate training (${count})</button></footer>
  <p>${esc(feedback)} No training or deployment occurs.</p></article>`
}
const paths=['M3 20v-2a6 6 0 0112 0v2 M13 7a4 4 0 11-8 0 4 4 0 018 0 M17 9h5m-2-2v4','M4 3h13v7M4 3v18h8M8 7h5M8 11h3M20 16a4 4 0 11-8 0 4 4 0 018 0m-1 3 3 3','M12 2 3 6v6q0 6 9 10 9-4 9-10V6zM8 12l3 3 5-6','M3 12a9 9 0 1 0 3-7L3 8m0-5v5h5m4-1v6l4 2','M3 6h7m4 0h7M3 18h12m4 0h2M3 12h2m4 0h12M10 4h4v4h-4zM5 10h4v4H5zm10 6h4v4h-4z']
/** @helper Add a time-stamped event to the local timeline using title, details, visibility and optional actor. No return. */
function log(title,detail='',visible=false,actor=roles[role]) {
  state.history.push({title,detail,public:visible,actor,time:new Date().toLocaleTimeString()})
}
/** @main Reset all local demo state for the selected scenario. No inputs or return. */
function reset() {
  seen.clear()
  state=sample($('#scenario').selectedIndex)
  Object.assign(state,{offer:state.coverage,premium:'$8,400',limit:'$3M',deductible:'$5,000',conditions:'None',source:'Schedule · row 8',limits:'$1M / $2M',sales:'$850,000'})
  role=0;tab=false;feedback=''
  library=new Set(['Claims history','Valuation','Occupancy'])
  staff=[{name:'M. Ellis',email:'ellis@example.test',role:'Auditor',active:false},{name:'A. Reed',email:'reed@example.test',role:'Underwriter',active:true}]
  examples=[]
  for(const [i,auto] of ['Contested · Override','No recommendation','Contested','Contested · Override'].entries())
    examples.push({id:'TF-'+(1035+i),date:'2027-02-0'+(i+1),auto,choice:['Quote','Refer','Quote upheld','Decline'][i],tags:[[...library][i%3]],status:['Approved','Approved','Excluded','Unreviewed'][i]})
  filter={from:'',to:'',category:'All'}
  render()
}
/** @main Paint the current role's screen from in-memory state. No arguments or return. */
function render() {
  const s=state
  $('#roles').innerHTML=''
  for(const [i,name] of roles.entries()) $('#roles').innerHTML+=button(`<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="${paths[i]}"/></svg>${name}`,'role'+i,i===role?'active':'')
  $('#role').textContent=roles[role]
  $('#alerts').innerHTML=role===1||role===2?alerts():''
  $('#account').innerHTML=profile()
  const title=role===4?'Administration':role===0&&s.status==='Draft'?'Prepare a submission':esc(s.name)
  const lead=`<div class="row lead"><div><small>${role===4?'System settings':'Submission　/　'+s.id}</small><h1>${title}</h1></div>${role===4?'':`<span class="badge">${s.status}</span>`}</div>`
  let body=''
  if(role===4) body=admin()
  else if(!role) body=s.status==='Draft'?draft():track()
  else if(s.status==='Draft') body=`<article><h2>Waiting for submission</h2><p>Drafts are private to the broker. Submit the sample to start the workflow.</p><footer>${button('Open broker draft','role0','primary')}</footer></article>`
  else if(role===3) body=`<div class="grid"><div>${timeline()}</div><div><article><h2>Original evidence</h2>${files()}</article>${reviews()}</div></div>`
  else body=`<div class="grid"><div>${signals()}${role===1?assistant():decision()}${reviews()}</div><div>${evidence()}</div></div>`
  screen.innerHTML=lead+(role<3&&s.status!=='Draft'?guide(s):'')+body
}
/** @helper Record a completed decision form, preserving prior rows and evidence. Returns nothing. */
function record(data) {
  const s=state, actor=levels[s.level]+' · '+['A. Reed','S. Chen','J. Park'][s.level]
  const next=Math.max(tier(s),s.level+1)
  const destination=data.choice==='Refer'?levels[next]:''
  const terms=data.choice==='Quote'?`${data.offer} · Premium ${data.premium} · Limit ${data.limit} · Deductible ${data.deductible} · Conditions: ${data.conditions}`:''
  const original=advice(s)
  log(data.choice+(destination?' to '+destination:''),`Model: ${original}. ${data.reason} · ${data.source} ${terms}`,false,actor)
  s.reviews.push({...data,terms,destination,actor,time:s.history.at(-1).time})
  if(data.choice!==original) examples.unshift({id:s.id,date:new Date().toLocaleDateString('sv-SE'),auto:'Contested · Override',choice:data.choice,tags:[...s.labels],status:'Unreviewed'})
  if(destination){
    s.level=next; s.choice='Quote'; s.reason=''; s.source=''
    notify('Referral recorded. Now viewing the '+destination+' review.')
  } else {
    s.final=data.choice; s.status='Decision made'
    log(s.status,'Awaiting release',true,'Workbench')
  }
}
/** @main Process a valid form submission event locally. Reject blank text or inverted dates. No return value. */
function submit(event) {
  event.preventDefault()
  const s=state, form=event.target, data=Object.fromEntries(new FormData(form))
  for(const input of form.elements) if(input.required&&!input.value.trim()) return notify('Please enter a value.')
  if(form.id==='staff'&&known(data.email)) return notify('This email already has an account or invitation.')
  switch(form.id){
    case 'draft':
      Object.assign(s,data);s.value=s.coverage==='General liability'?0:Number(s.value)
      s.offer=s.coverage;s.limit=s.value?'$'+s.value+'M':s.limits
      log('Submitted',s.files.join(', '),true)
      log('Assigned','An underwriter has been assigned.',true,'Workbench')
      s.status='Under review';log(s.status,'Evidence checks in progress.',true,'Workbench')
      log('Initial assessment',advice(s)+' · '+(s.claims?'Claims report present':'Claims history missing'),false,'Simulated AI')
      notify(s.n===0?'Next role · Underwriting assistant':'Next role · Underwriter');break
    case 'assistant':
      if(s.claims){s.finding=data.note;s.verified=true;log('Evidence verified',data.note);log('Reassessment',advice(s),false,'Simulated AI');notify('Next role · Underwriter')}
      else {s.status='Action needed';s.question=data.note;log(s.status,s.question,true,'Underwriting team');notify('Next role · Broker')}
      break
    case 'reply':
      s.claims=true;s.files.push('Claims-history.pdf');s.reply=data.answer;s.status='Under review'
      log('Reply received',s.reply+' · Claims-history.pdf (v2)',true);notify('Next role · Underwriting assistant');break
    case 'decision':record(data);break
    case 'release':
      s.sent=data.message;log('Outcome released',s.sent,true,'Underwriting team')
      log('Release authorized',s.reviews.at(-1).actor,false,'Workbench');log('Policy handoff','Simulated confirmation',false,'Workbench');notify('Released to sample broker');break
    default: manage(form.id,data)
  }
  render()
}
/** @helper Apply a label, staff form or filter by form ID and submitted fields. No return. */
function manage(id,data) {
  if(id==='label'){
    const tag=data.tag.trim()
    if(!state.labels.includes(tag)){
      library.add(tag);state.labels.push(tag);log('Label added',tag)
      for(const e of examples) if(e.id===state.id&&!e.tags.includes(tag)) e.tags.push(tag)
    }
  }
  if(id==='staff'){
    const email=data.email.trim().toLowerCase()
    staff.unshift({name:data.person.trim(),email,role:data.permission,active:false,invited:true,preview:true})
    notify('Invitation simulated. No email sent.')
  }
  if(id==='filter'){
    if(data.from&&data.to&&data.from>data.to) return notify('Choose a valid date range.')
    filter=data
    for(const e of examples) e.selected=false
  }
}
/** @main Route a click event to a local screen or explicit simulation. No return value. */
function click(event) {
  const a=event.target.closest('button')?.dataset.action
  if(!a) return
  if(a==='logout') return login()
  if(a.startsWith('role')) {role=Number(a.slice(4));window.scrollTo(0,0);$('#notice').textContent=''}
  if(a.startsWith('alert-')){
    seen.add(role+'-'+a.slice(6))
    $('#alerts').innerHTML=alerts()
    screen.scrollIntoView()
    return
  }
  if(a==='access'||a==='dataset') tab=a==='dataset'
  if(a.startsWith('preview')) {const u=staff[a.slice(7)];u.preview=!u.preview}
  if(a==='register') return signup()
  if(a.startsWith('signup')) return signup(staff[a.slice(6)])
  if(a==='cancelInvite') {document.body.classList.remove('locked');return render()}
  if(a.startsWith('approve')) {const u=staff[a.slice(7)];if(!u.invited) u.active=!u.active}
  if(a==='clearFilter') manage('filter',{category:'All',from:'',to:''})
  if(['all','none','decline'].includes(a)) for(const e of matches()) e.selected=a==='all'&&e.status==='Approved'
  if(a==='train'||a==='evaluate'||a==='decline'){
    const ids=[]
    for(const e of matches()) if(e.selected&&e.status==='Approved') ids.push(e.id)
    feedback=a==='train'?'Simulated run · '+ids.join(', '):a==='evaluate'?'Evaluation preview only.':'Training declined.'
    notify(feedback)
  }
  render()
}
/** @main Apply changed fields, sample filenames or admin row controls from the browser event. Returns nothing. */
function change({target:t}) {
  const k=t.name
  if(t.type==='file'){for(const f of t.files) state.files.push(f.name)}
  else if(t.type==='checkbox') examples[t.dataset.index].selected=t.checked
  else if(k.startsWith('user')) staff[k.slice(4)].role=t.value
  else if(k.startsWith('status')) Object.assign(examples[k.slice(6)],{status:t.value,selected:false})
  else if(k.startsWith('tags')) {examples[k.slice(4)].tags=t.value.split(', ');for(const tag of examples[k.slice(4)].tags) library.add(tag)}
  else if(['draft','decision'].includes(t.form?.id)){
    state[k]=t.value
    if(!['coverage','choice'].includes(k)) return
    if(k==='coverage') state.value=sample(state.n).value
  }else return
  render()
}
const seen=new Set()
/** @helper Render the current staff role's notifications from local events and read markers. No arguments. Returns button and inbox HTML. */
function alerts() {
  const titles=role===1?{'Reply received':'Broker replied'}:{Assigned:'New submission assigned',Reassessment:'Assistant review complete'}
  if(role===1&&state.n===0) titles.Assigned='Missing claims report needs review'
  let rows='', count=0
  for(const [i,e] of state.history.entries()){
    const text=role===2&&e.title.startsWith('Refer to ')?e.title+' · review requested':titles[e.title]
    if(!text) continue
    const unread=!seen.has(role+'-'+i)
    if(unread) count++
    rows=button(`${unread?'● ':''}${text}<p>${state.id} · ${esc(state.name)} · ${e.time}</p>`,'alert-'+i)+rows
  }
  return `<details class="menu"><summary aria-label="Notifications, ${count} unread">
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M5 10a7 7 0 0 1 14 0c0 5 2 5 2 7H3c0-2 2-2 2-7M10 20q2 3 4 0M12 2v1"/></svg>
    ${count?`<b>${count}</b>`:''}</summary><div class="popup"><h2>Notifications</h2>${rows||'<p>No notifications yet.</p>'}</div></details>`
}
for(const scenario of scenarios) $('#scenario').add(new Option(scenario))
$('#scenario').onchange=reset
$('#reset').onclick=reset
document.addEventListener('click',click)
screen.addEventListener('change',change)
screen.addEventListener('submit',submit)
// @helper Reveal collapsed fields on invalid browser input. Takes a validation event and returns nothing.
screen.addEventListener('invalid',({target})=>{
  const details=target.closest('details')
  if(details) details.open=true
},true)
/** @helper Given a submitted sample, return the next role shortcut. No information about a private decision enters a broker message. */
function guide(s) {
  let next=2, task='Review the submission'
  if(s.sent){next=role===0?3:0;task=role===0?'Inspect case history':'View the released message'}
  else if(s.status==='Action needed'){next=0;task='Reply with the sample report'}
  else if(!s.verified&&s.n===0){next=1;task=s.claims?'Verify the new evidence':'Request the missing report'}
  else if(s.final) task='Review the broker message'
  else if(s.level) task='Continue the '+levels[s.level]+' review'
  if(next===role) return ''
  return `<div class="row guide"><span><b>Demo walkthrough</b>　${task}</span>${button('Switch to '+roles[next]+' →','role'+next)}</div>`
}
const demoUsers=[
  ['Alex Brooks','alex'],['Jamie Lin','lin'],['A. Reed','reed'],['Taylor Ray','ray'],['Sam Park','park']
]
let signed, pending, registered
/** @helper Return the selected role's demo contact or the signed-in profile for that role. Takes a role index. */
function identity(i) {
  if(signed?.role===roles[i]) return signed
  return {name:demoUsers[i][0],email:demoUsers[i][1]+'@example.test',role:roles[i],mobile:'+1 202 555 014'+i}
}
/** @helper Render name and account actions for the current role. No inputs. Returns menu HTML. */
function profile() {
  const u=identity(role)
  return `<details class="menu"><summary aria-label="Profile and account"><span class="avatar">${esc(u.name[0])}</span>${esc(u.name)}<svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16"><path d="M3.5 6 8 10.5 12.5 6" fill="none" stroke="#485d73" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>
  <div class="popup"><small>Demo profile</small><h2>${esc(u.name)}</h2><b>${esc(u.role)}</b><p>${esc(u.email)}</p><p>${esc(u.mobile)}</p>${button('Log out','logout')}</div></details>`
}
/** @main Show the local login for a selected demo role index. Reset pending sign-in. Returns nothing. */
function login(index=0) {
  pending=null;signed=null;$('#notice').textContent=''
  document.body.classList.add('locked')
  const user=identity(index)
  $('#entryContent').innerHTML=`<span class="badge">Demo mode</span><h1>Sign in</h1><p>Choose a sample profile or enter your demo details.</p>
  <form class="stack" id="login">${select('demo','Sample profile',roles,roles[index])}
  <label>Email address<input name="email" type="email" required value="${user.email}"></label>
  <label>Mobile number<input name="mobile" required type="tel" value="${user.mobile}"></label>
  <button class="primary">Get demo code →</button></form>${button('Create a broker account','register')}
  <p>Use sample information only. No real messages will be sent.</p>`
}
/** @main Validate the local login or demo code form event. Show a challenge or enter the workspace. Returns nothing. */
function authenticate(event) {
  event.preventDefault()
  const data=Object.fromEntries(new FormData(event.target))
  if(event.target.id==='join') return finishSignup(data)
  if(event.target.id==='login'){
    const email=data.email.trim().toLowerCase()
    const candidates=[...staff,registered]
    for(const i of roles.keys()) candidates.push(identity(i))
    for(const u of candidates){
      if(u?.email===email&&u.mobile===data.mobile.trim()&&u.active!==false) pending=u
    }
    if(!pending) return notify('Use an active demo account and matching mobile number.')
    $('#entryContent').innerHTML=`<small>Mobile verification</small><h1>Enter your code</h1><p>Simulated for ${esc(pending.mobile)}. Demo code <b>246810</b>.</p>
    <form class="stack" id="verify"><label>One-time code<input required inputmode="numeric" name="code" maxlength="6" autocomplete="one-time-code"></label><button class="primary">Sign in</button></form>${button('Back to sign in','logout')}`
    return
  }
  if(data.code!=='246810') return notify('Incorrect demo code. Please try again.')
  $('#notice').textContent=''
  signed=pending;role=roles.indexOf(signed.role);pending=null;tab=false
  document.body.classList.remove('locked')
  $('#entryContent').replaceChildren()
  render()
}
$('#entry').onsubmit=authenticate
reset()
// @helper Update prefilled contact details on a demo profile change. Takes a change event. Returns nothing.
$('#entry').onchange=({target})=>{
  if(target.name==='demo') login(target.selectedIndex)
}
// @helper Dismiss open menus on an outside click. Takes a click event. Returns nothing.
document.addEventListener('click',({target})=>{
  for(const menu of document.querySelectorAll('.menu[open]')) if(!menu.contains(target)) menu.open=false
})
login()
/** @helper Check an email against reserved demo users, staff and broker records. Returns true for a duplicate. */
function known(email) {
  const key=email.trim().toLowerCase()
  for(const [,alias] of demoUsers) if(key===alias+'@example.test') return true
  for(const user of staff) if(key===user.email) return true
  return registered?.email===key
}
/** @main Show broker signup or a bound staff invitation. Receives an optional invited record. Returns nothing. */
function signup(invite) {
  pending=invite
  document.body.classList.add('locked')
  $('#entryContent').innerHTML=`<small>Demo signup</small><h1>${invite?'Join Tarnfield':'Create broker account'}</h1>
    <p>${invite?'Invitation for '+esc(invite.role)+'. Admin approval follows signup.':'Use fictional details. Email verification is simulated.'}</p>
    <form class="stack" id="join">
    <label>Full name<input required name="person" value="${esc(invite?.name||'')}"></label>
    <label>Work email<input type="email" name="email" required value="${esc(invite?.email||'')}" ${invite?'readonly':''}></label>
    <label>Mobile number<input name="mobile" type="tel" required pattern="[+0-9 ()-]{7,22}" placeholder="+1 202 555 0150"></label>
    ${invite?'':'<label class="choice"><input type="checkbox" required>Simulate opening the email verification link</label>'}
    <label>Mobile code · Demo code 246810<input required name="code" maxlength="6" inputmode="numeric"></label>
    <button class="primary">Finish signup</button></form>${button('Cancel',invite?'cancelInvite':'logout')}`
}
/** @helper Validate local signup fields, returning invited staff to approval or signing in a verified broker. No return. */
function finishSignup(data) {
  if(!data.person.trim()||data.mobile.replace(/\D/g,'').length<7) return notify('Enter a name and valid sample mobile.')
  if(data.code!=='246810') return notify('Incorrect demo code.')
  if(pending?.invited){
    Object.assign(pending,{name:data.person.trim(),mobile:data.mobile.trim(),invited:false})
    notify('Signup simulated. Awaiting admin approval.')
  }else{
    if(known(data.email)) return notify('Email already in use.')
    registered=signed={name:data.person.trim(),email:data.email.toLowerCase(),mobile:data.mobile.trim(),role:'Broker'}
    role=0
  }
  pending=null
  document.body.classList.remove('locked')
  $('#entryContent').replaceChildren()
  render()
}
