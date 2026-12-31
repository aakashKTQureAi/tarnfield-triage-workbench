# Pre-existing reviewer cases

**Status** — Implemented in the isolated reviewer workspace. [Reviewer test account](../reviewer-access/README.md)

## Purpose

Give reviewers six realistic starting points while preserving the option to upload an unseen synthetic submission.

| Case | Coverage | Starting point |
| --- | --- | --- |
| TF-DEMO-01 Northstar Bike Workshop | Property | Complete evidence, under review |
| TF-DEMO-02 Harborlight Janitorial | General liability | Payroll exposure and requested limits, under review |
| TF-DEMO-03 Maple Junction Furniture | Both | $12M building value requires senior authority |
| TF-DEMO-04 Rivermill Packaging | Property | Draft with conflicting application and schedule values |
| TF-DEMO-05 Westhaven Bakery | Property | Older loss runs and prior fire, waiting for the broker |
| TF-DEMO-06 Pinefield Ceramic Studio | Property | Documented guide exception requires referral |

Each case has a synthetic broker application PDF, risk schedule XLSX and five-year loss-run XLSX. Westhaven also has a synthetic incident notice PNG. All are original fixtures with fictional details. Claims dates are set when the workspace is seeded so the designated current reports remain within the 90-day window during the review month.

The [reviewer test documents](../../reviewers-test-preferences/README.md) export each case to its own upload-ready folder.

## Behavior

Seed the cases once on reviewer startup through the existing intake, evidence and assignment paths, with model calls disabled for seeding. Case IDs are fixed and startup leaves later reviewer edits intact. The portal labels the cases in navigation and the case header. The same visibility rules apply by role. Recorded submissions contribute to dashboard totals. New submissions remain available.

## Verification

Automated checks assert that all six case IDs have accessible evidence, seeding is safe to repeat, simulated histories and authority routing are as intended, and startup uses local evidence checks. The six PDFs, 12 workbooks and one incident notice were exported from the same reviewer database records and validated. See the [system design](../../system.excalidraw).
