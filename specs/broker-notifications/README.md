# Broker notifications

[Owner request](../../PRD.md#portal-roles-and-access) · Show a notification bell in the broker workspace.

## Behavior

The bell appears next to the profile menu and shows the unread count. A clarification request and an explicitly released outcome create an in-app alert for the case owner. Opening the case marks its alerts read. Alerts contain a generic message and a link to the submission. Preserve the case's existing access rules and keep unreleased outcomes private.

## Acceptance and verification

The database test checked clarification, release, ownership and read state. The Chrome walkthrough opened the released outcome from the broker bell. Alerts refresh on navigation or reload.

## System impact

Reuse the [workflow](../../system.excalidraw)'s case events and per-recipient notification records. Existing clarification delivery by email and WhatsApp is documented in [broker alerts](../notifications/README.md).
