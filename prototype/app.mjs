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
