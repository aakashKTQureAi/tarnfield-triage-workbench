# Tarnfield Triage Workbench

## Run the local walkthrough

From the main checkout, run the following command and open [the local portal](http://127.0.0.1:8765/).

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory prototype
```

The server only serves static files. Use synthetic data. Reloading, changing scenario or clicking Reset discards edits. The demo holds one submission in memory. It never uploads documents, sends messages or makes live underwriting decisions. The role switcher simulates different views without security enforcement.

## Sign in and try the accounts

Select a sample profile, request the demo code and enter **246810**. The top-right menu shows the active profile and Log out. Use the staff bell to open a case update and mark it read. Changing roles is a testing shortcut. Logging out preserves the current scenario in memory so you can sign back in during a walkthrough. Reloading clears it.

To test invitations, choose System admin, enter a fictional staff name, work email and role, then select Simulate invitation. Open the signup link in the sample email, add a fictional mobile number and complete the code step. Approve the new account. Log out and replace the sample email and mobile with the invited details to test the new account before reloading.

## Try the four examples

| Scenario | Actions | Expected result |
| --- | --- | --- |
| Missing claims report | Pick a building value and submit. Follow the role shortcuts to request details, reply with the sample report and verify it. | The same submission moves through Action needed and Under review. The assistant's finding reaches the underwriter. |
| Ready for quote | Submit, switch to Underwriter, choose Quote or Decline and enter a reason. Record it. Check Broker before and after Send. | The outcome remains hidden until release. |
| Senior referral | Submit the $12M risk. Record a referral with rationale. Enter the senior review evidence and reason. | Two review rows remain visible. Only the second review can release a final outcome. |
| Guideline exception | Submit and inspect the recommendation and authority restriction. | The sample exception requires referral even below $10M. |

Switch to Auditor to inspect the case timeline. System admin has sample staff approvals and training examples. Try selecting all approved cases and then filtering by Claims history. The training controls simulate results only. Synthetic file names and form changes do not drive a real model.

## How the UI works

- [Page shell](prototype/index.html) and [styles](prototype/style.css) define the workspace and responsive navigation.
- [Scenario model](prototype/model.mjs) creates fresh fixtures and calculates sample advice and referral tiers.
- [Browser controller](prototype/app.mjs) draws role views from shared state. Input events update drafts. Form submissions append local history and update the next visible step. Review entries are separate from the released message.
- [Prototype spec](specs/interactive-prototype/README.md) tracks review criteria. The [PRD](PRD.md) describes the larger planned system.

## Tests and delivery

With the local site running, Chrome installed and Node 22 or newer available, run these commands in another terminal.

```sh
npm install --prefix .local-tests --ignore-scripts playwright-core@1.66.1
NODE_PATH="$PWD/.local-tests/node_modules" node --test prototype/model.test.mjs tests/*.cjs
```

The [Actions workflow](.github/workflows/prototype.yml) runs tests on pushes and pull requests to main and packages four static files. To publish the synthetic UI, first enable GitHub Pages with GitHub Actions as its source. Manually run the workflow on main with Publish selected. This publishes only the static demo. Keep real credentials, customer information and backend services out of it.
