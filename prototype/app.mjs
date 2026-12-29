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
