# Broker submission template

[Approved POC design](../../PRD.md#broker-submission-template) · The project owner chose the requirements and enforcement below. [Client discovery](../../PRD.md#client-discovery) Q2 supplied the claims-history request and identified insured-value errors as critical.

## User need

Brokers need to know what they can defer, what prevents submission and what staff will still need to review.

## Required and optional information

| Stage | Broker information |
| --- | --- |
| Start a draft | Legal business name, coverage type and requested start date |
| Submit any coverage | Keep the draft fields and add broker name, agency, business address, operating locations and a description of operations. Reuse the verified profile email and mobile number and confirm the WhatsApp number with country code. |
| Property | For each building, provide address and use. Include its insured value if covered and the contents value if contents coverage is requested. |
| General liability | Per-occurrence limit, aggregate limit and applicable exposure such as sales, payroll or area |
| Both lines | Complete both coverage sections |
| Optional | Alternate contact, trading name, prior carrier, preferred deductible, notes and extra supporting files |

## Behavior

Use the [verified profile](../broker-authentication/README.md) for email and mobile without asking the broker to retype them. Confirm the WhatsApp destination separately. During [portal review](../broker-upload/README.md), accept typed data or extracted values confirmed by the broker. An unconfirmed suggestion alone cannot satisfy a required field. Apply the selected coverage requirements and check each building separately. Show the broker only their submission data and validation feedback.

Missing required fields and [unconfirmed building value conflicts](../building-value-conflicts/README.md) block final submission. Retain source evidence and the broker’s confirmation. Missing, incomplete or stale claims history produces warnings only. After submission, claims-history warnings trigger [assistant review](../assistant-flags/README.md). Display all outstanding warnings at submission to the [assigned underwriter](../assignment/README.md) and in [assistant preparation](../intake/README.md).

## Acceptance examples

Assume all unrelated requirements are met.

| Test | Expected behavior |
| --- | --- |
| Omit each draft field in turn | Cannot start a draft. With all three, drafting can begin without the remaining fields. |
| Omit a common submission field | Keep the draft editable and prevent submission. Confirming an extracted value satisfies the field. |
| Verified profile available but WhatsApp number missing its country code | Keep the draft editable. Reuse the profile email and require the complete WhatsApp destination before submission for [broker alerts](../notifications/README.md). |
| Two property locations, second covered building missing its insured value | Block until supplied. Require contents value only when requested. |
| Liability only, both limits supplied but applicable exposure absent | Block until exposure is supplied. Property fields are unnecessary. |
| Both lines, property complete but aggregate limit missing | Block. Confirm the extracted aggregate limit and allow submission without optional fields. |
| Five complete years of claims issued 90 days ago, then 91 days ago | No age warning at 90 days. Warn and allow submission at 91. |
| No claims report, or a recent report with a gap | Warn and allow submission in either case. |
| Four years of history issued 91 days ago plus a $2M versus $3M building conflict | Show both claims warnings but block for the conflict. After broker confirmation, keep both sources, allow submission and show both warnings to the assigned underwriter and assistant. |

## Verification plan

Run the examples with synthetic drafts. Check that blocked attempts consume no rotation turn, a successful submission consumes one, and the underwriter sees all warnings before assistant review. Compare the broker and staff views for private data. No implementation has been tested.

## Open questions

Which exposure measure applies to each type of operation? Which warnings warrant a follow-up request?
