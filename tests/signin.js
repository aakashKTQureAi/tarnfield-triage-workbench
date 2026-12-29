/** @helper Complete broker sign-in on an open Playwright page. Returns a promise that rejects if the demo fails. */
module.exports=async function signIn(page){
  await page.click('#login .primary')
  await page.fill('#verify input','246810')
  await page.click('#verify .primary')
}
