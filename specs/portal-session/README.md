# Portal sign-in and profile

[Owner request](../../PRD.md#portal-roles-and-access) · Provide a complete path into and out of the role workspace.

## User need

Test login, view the current identity in the upper right and log out. Switch sample roles to follow the same case.

## Behavior

Choose a profile or enter a demo email and mobile number. Use the displayed code. The account menu shows name, role and contact details. Logout closes the workspace and returns to sign-in. Demo role switching remains available to reviewers. This is a simulation without authentication or security guarantees.

## Acceptance criteria and verification

Invalid codes keep the workspace hidden. Correct codes open the matching role. After logout, the login form is visible. Automated Chrome session checks passed. Local demo data lasts only for this tab until reload.

## System impact

The prototype provides the session UI. [Broker verification](../broker-authentication/README.md) and [staff invitations](../staff-invitations/README.md) describe production requirements.

Chrome verified duplicate-address rejection, broker signup on mobile, incorrect codes, active profile and logout. The local code is fixed for testing. Logout preserves the in-memory scenario for the next sample profile.

Profile control · Use a centered chevron matching the form controls. Chrome previews confirmed down when closed and up when open. All eight tests passed.

## Version 0 status

The server uses expiring session cookies and database-backed challenge codes. Switch test accounts by logging out. The in-page switcher is exclusive to the static prototype. See the [backend verification report](../version-zero/README.md).

Sign-in, signup and code entry show an asterisk beside every required field and explain it above the form. Verified in Chrome at phone width.
