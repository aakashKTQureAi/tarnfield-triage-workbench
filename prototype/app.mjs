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
