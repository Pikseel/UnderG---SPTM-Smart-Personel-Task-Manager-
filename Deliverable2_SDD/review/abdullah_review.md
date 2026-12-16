# Abdullah Sağlam — technical review

Reviewed on 16 December 2026. Scope: SDD Sections 2, 4, 5 and 6, checked against the RAD DOCX, the checked-in subsystem/class/schema diagrams, Sections 3.1–3.7 and the supplied traceability rows for Yunus's sections. This is an AI-assisted technical review performed at Abdullah's request; it does not record a human team member's approval.

## Corrections completed

| Finding | Correction |
|---|---|
| A Mission return value cannot reliably enumerate life roles with no goal association. | Added MissionService.getRoles and getGoals; narrowed getMissionTree's description to the mission hierarchy. |
| Task progress notes could be written, but their read contract was implicit. | Added getTaskNotes, separate from the task description and restricted to the authenticated owner. |
| updateTask could appear to bypass completeTask's completion-date and daily-list rules. | Both paths now share completion rules. Completion from the Master Task List ensures exactly one DailyTaskEntry for the completion date without introducing a TaskManagement-to-DailyPlanning call cycle. |
| Inbox conversion concurrency and transaction sharing were unspecified. | Added a locked source InboxItem row, one shared transaction, conflict on an already-consumed item and rollback of both steps on failure. |
| Converting an Inbox item to a daily note could erase an existing note. | The existing note must be shown and replacement explicitly confirmed before the conversion commits. |
| Archived tasks and long-deferred tasks needed clearer rollover rules. | Exclude archived tasks, preserve historical entries and query due deferrals directly even when absent from recent daily lists. |
| Unclassified entries had no ordering rule. | Display them after C without storing a class or rank automatically; use a stable entry identifier for ties. |
| Authentication, confirmation and version parameters were hidden by abbreviated signatures. | Clarified the sign-in exception, owner-side identifier resolution and request metadata for version checks and confirmation. |
| Returning CalendarAccount could imply exposing stored credentials. | Explicitly require public projections for account reads and connection responses; exclude access and refresh tokens. |
| Changes to reminder settings could leave old reminders scheduled. | Specify invalidation/recomputation of affected pending reminders and a settings recheck before dispatch. |
| Goal/mission progress on an empty task set was undefined. | Specify 0%, with progress recalculated on subsequent reads after status or relationship changes. |

## Source and terminology checks

All 12 survey links [7]–[18] were reopened using the vendors' public documentation. Platform, offline synchronization, calendar and notification claims are supported at the level stated in Section 2. The survey avoids guessing the vendors' private technology stacks. Todoist's current calendar documentation distinguishes showing external events from synchronizing scheduled tasks; Microsoft's documentation describes shared Exchange Online tasks rather than equating To Do tasks with calendar events. Sources remain individually cited in Section 2 and linked in DOCX/PDF.

The glossary retains all 24 terms from RAD Table 20 and adds design terms for 51 unique alphabetically ordered entries. The distinction between planning roles and access-control roles, CalendarProvider's interface and enumeration names, and session/identity/calendar tokens is preserved.

## Cross-section findings still requiring reconciliation

These are concrete design findings in the existing shared architecture. Sections 4 and 6 identify them rather than claiming that a requirement-to-class link resolves them. No other owner's final source or diagram was rewritten as part of Abdullah's review.

| ID | Finding and evidence | Required reconciliation | Responsible area |
|---|---|---|---|
| OPEN-1 — high | FR-54 propagates appointment deletion and FR-58 retries after failure. Figure 3.4-2 makes SyncRecord.appointmentId required and provides no pending operation kind. Keeping a generic PENDING record is insufficient to define a retriable delete after the Appointment is removed. | Choose and document durable outbound deletion state, for example a deletion record independent of the removed row with account, external event identifier and operation kind. Check offline provider deletion, backend restart and repeated delete. Reconcile the schema, Section 3.4 and the Section 4 contract together. | Storage/data design (Yusuf) with calendar/control design (Akif/Yunus). |
| OPEN-2 — medium, optional feature | FR-82 requires archived goals with completion dates. Figure 3.4-1 gives Goal an archivedOn date but no completion date. Archiving later than completion must not silently substitute one date for the other. | Define completion semantics and preserve the completion date independently if FR-14/FR-82 ship; align Goal storage, archiveGoal and getAchievements. This does not block the Must requirement mapping. | Storage/data design (Yusuf) with MissionManagement services (Abdullah/Akif). |
| OPEN-3 — medium | NFR-P4 sets a 15-minute visibility target. Sections 3.3 and 3.6 schedule polling at 15-minute intervals; a change immediately after a poll also incurs the next request and processing time. A polling interval is not an end-to-end bound. | Allocate a shorter polling interval or another provider-compatible strategy that leaves a measured request/processing budget. Retain refresh-triggered polling and distinguish provider outage behaviour from healthy-provider latency. Reconcile the scheduling text and implementation acceptance check. | Scheduler/calendar control (Yunus), deployment/API limits (Yusuf), performance verification. |

The existing FR-77/FR-81 Could versus NFR-L1 Must priority conflict remains explicitly documented in Section 6; both service contracts are present. The release plan must preserve the Must privacy obligation. Application code, runtime performance measurements, deployment scripts and application unit tests are later implementation deliverables and are not represented as completed by this document review.

## Verification

Run from Deliverable2_SDD:

```text
python build/validate.py
python build/build.py --final --no-uml --word
python build/validate.py --artifacts
```

The validator compares requirement identifiers directly with the RAD and checks 83 unique functional rows, 33 non-functional rows, 8 design goals, 16 exact subsystem identifiers, service-table coverage of all 52 Must functional requirements, preservation of original facade/interface signatures, valid Markdown table widths, referenced images, glossary coverage/order and all 12 survey citation labels. Artifact checks additionally compare generated DOCX requirement rows, updated contents entries, external hyperlinks, embedded diagrams and PDF freshness.

The Word build reuses unchanged diagram PNGs, updates the table of contents and exports PDF. Selected rendered pages are inspected for clipped tables, missing source text and broken pagination. These checks establish document consistency; OPEN-1–OPEN-3 and team sign-off remain explicit.

Result: source and artifact validation passed after the corrections, including all 50 original facade/interface operation signatures. The Word build completed successfully and produced a 47-page PDF. The generated contents place Sections 4, 5 and 6 on pages 27, 37 and 39. Rendered pages 29 and 47 were inspected after the rebuild; the sampled table content and final review text are readable and not clipped. Earlier visual checks also covered the survey, glossary and traceability tables.

Follow-up on 17 December 2026: the actual two-page assignment and supplied course template were received and checked. See [assignment_compliance.md](assignment_compliance.md) for the superseding assignment-level comparison and delivery requirements. Section 4 now explicitly lists operations for all 16 subsystems, and all 116 FR/NFR mappings name affected model classes/interfaces. The artifact page counts above record the 16 December build; the subsequent corrected build updates pagination.
