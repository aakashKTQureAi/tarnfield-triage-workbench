// Confirm staff changes and isolate the reviewer practice account from server actions.
for (const form of document.querySelectorAll('form[data-access]')) {
  const role = form.elements.namedItem('role')
  const action = form.dataset.access
  if (action !== 'role') form.querySelector('button').disabled = false
  if (action === 'role') {
    // @helper Disable unchanged role submissions so a no-op cannot end sessions.
    const update = () => { form.querySelector('button').disabled = role.selectedOptions[0].defaultSelected }
    role.addEventListener('change', update)
    update()
  }
  // @helper Confirm the exact account, role and impact before sending a staff change.
  form.addEventListener('submit', event => {
    const email = form.elements.namedItem('email').value
    const message = action === 'revoke'
      ? `Revoke access for ${email}? This signs them out and cancels pending login codes.`
      : action === 'grant'
        ? `Grant ${role.value} access to ${email}?`
        : `Change ${email} to ${role.value}? This ends current sessions and preserves their access status.`
    if ((action === 'role' && role.selectedOptions[0].defaultSelected) || !window.confirm(message)) event.preventDefault()
  })
}
const practice = document.querySelector('[data-practice]')
if (practice) practice.querySelector('button').disabled = false
// @helper Toggle an example only in this document. No account, storage or network writes.
practice?.querySelector('button').addEventListener('click', event => {
  const button = event.currentTarget
  const revoke = !practice.hasAttribute('data-revoked')
  if (!window.confirm(`Practice only. ${revoke ? 'Revoke' : 'Grant'} access for Robin Patel?`)) return
  practice.toggleAttribute('data-revoked', revoke)
  const status = practice.querySelector('[role=status]')
  status.textContent = revoke ? 'No access' : 'Active'
  status.className = revoke ? 'chip' : 'badge'
  button.textContent = revoke ? 'Grant access' : 'Revoke access'
})
