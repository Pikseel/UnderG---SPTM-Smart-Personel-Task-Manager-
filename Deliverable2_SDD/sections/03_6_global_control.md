<!--
OWNER: Yunus Emre Manav
STATUS: complete (16 Dec); decisions 1–2 of 18 Dec applied (19 Dec)
-->

## Global software control

**Control flow.** SPTM uses **event-driven control**. The clients react to user actions and to the answers of the server. The backend waits in the event loop of Node.js for two kinds of events: REST requests and the one-minute timer of the Scheduler. A REST request always takes the same path: RestApi (AuthGuard, validation) → facade → control object → repository of Storage, and back.

Node.js executes the JavaScript code of the backend in a single thread. Two requests therefore never change the same variable at the same moment, and no locks are needed in memory. However, a request gives up control whenever it waits for the database or an external service, and other requests run in between. Consistency is therefore ensured in the database, with transactions, version checks and unique constraints, and not by relying on the single thread.

**How requests are initiated.** Table 3.6-1 lists the three sources of control.

Table 3.6-1. Initiation of requests

| Source | Trigger | Operation |
|---|---|---|
| User | Action on the web or mobile client, sent as a REST request | Operations of the facades SS-5 … SS-14 |
| User | Refresh of the calendar view (NFR-P4) | CalendarService.pollChanges() |
| Time (Scheduler) | The date has changed in the time zone of the owner (FR-37) | PlanningService.rollover(today) |
| Time (Scheduler) | Every minute: morning planning, weekly review, task, appointment and habit reminders (FR-63, FR-66, FR-72, FR-73, FR-80) | NotificationService.dispatchDue(now) |
| Time (Scheduler) | Every 5 minutes (NFR-P4) | CalendarService.pollChanges() |
| External calendar | A change found by polling; the calendar never calls SPTM (FR-55) | AppointmentService.applyExternalChange(change) |

External calendars are polled every 5 minutes and immediately when the user refreshes the calendar view. In the worst case a change made in the external calendar right after a poll waits 5 minutes for the next poll and up to 1 minute for the next Scheduler tick, plus a few seconds of API and processing time. It is therefore visible in SPTM after about 6 minutes, well within the 15 minutes of NFR-P4. This budget holds while the provider is reachable; during an outage the retry behaviour of Table 3.7-1 applies. The actual end-to-end delay is to be measured during implementation.

**Synchronization between subsystems.** Calls between subsystems are method calls in one process (Section 3.3). Listeners run within the local change transaction so reminders and pending calendar operations are stored together with their task or appointment. A local appointment edit queues PUSH with a server UTC pendingModifiedAt; deletion queues DELETE and clears the appointment link in that transaction. An unattempted queued create is cancelled locally on deletion. An uncertain create retains its stable event ID and encrypted initial payload until resolved (Section 3.4). External calls run only after commit.

Each poll first fetches incremental remote changes and reads the current remote event for each pending operation before writing. Incoming changes are matched against pending records before being applied; a pending DELETE is not blindly re-imported. Compare the remote modification time with pendingModifiedAt when both sides changed since the acknowledged revision. The most recent change wins; equal timestamps favour the remote version. Notify the owner about the replaced version (FR-57). If a newer remote edit wins against a queued DELETE, restore the appointment from that remote event through AppointmentService, link it to the SyncRecord and inform the owner that the deletion was superseded. If the local deletion wins, delete using the just-read ETag. An already-absent event satisfies DELETE. A remote deletion against a local edit follows the same time comparison; if the provider supplies no comparable deletion time, retain the pending operation and request explicit conflict resolution rather than silently guessing which is newer.

Updates and deletes include the provider revision in an If-Match precondition. A 412 response means the remote event changed again: re-read, compare again and notify as needed; never retry with an unconditional overwrite. Google Calendar supports this conditional-write contract and stable client-assigned IDs for creation; see [Google Calendar resource versions](https://developers.google.com/workspace/calendar/api/guides/version-resources). An adapter for an optional provider must provide equivalent safeguards before it is enabled. Creation retries reuse the stored ID and initial payload; the worker identifies its own retry/echo so it is not mistaken for a newer independent remote edit. An uncertain create must be settled before an outbound update or delete proceeds.

Only one worker per account/record may send at a time. Before sending, it captures the pending operation, timestamp and current local version in a brief transaction. On return it acknowledges only that captured version: a newer local edit or DELETE stays pending. For a create that finishes after local deletion, save its returned revision and retain DELETE. If a remote result arrives during a newer local edit, lock and recheck the record before applying it. Advance the sync token only after all fetched changes have been applied or durably reconciled. On transient failure retain pending state, increment retryCount and retry at the next poll. A record is removed after confirmed remote deletion/absence, cancellation of a never-attempted create, or resolution in favour of a remote deletion. Outages leave local changes saved; a newer conflicting remote version may replace them under FR-57 with a notification.

**Example: day rollover.** Figures 3.6-1a and 3.6-1b show the most critical flow, which crosses the subsystems Scheduler, DailyPlanning, TaskManagement and Storage. It starts without a client.

![Figure 3.6-1a. Day rollover (UC-10) – selection and reactivation](uml/sdd_seq_rollover.png)

![Figure 3.6-1b. Day rollover (UC-10) – entry creation and commit, continued in the same transaction](uml/sdd_seq_rollover_001.png)

ClockGateway calls PlanningService, which delegates to DayRolloverControl. Each missed day is processed in its own transaction in date order (NFR-R2). Create the new plan only if absent (FR-38). Select the union of unfinished, unarchived tasks on the previous plan that are not deferred beyond this day and all unarchived Deferred tasks with deferredUntil <= day, even if absent from recent lists. Lock and recheck the task rows, change due deferrals to Not Started and clear deferredUntil through TaskService.updateTask in the same transaction. Deduplicate by task ID. Create only missing entries, carrying the previous priority where available and leaving other entries unclassified; preserve current-day user priorities and all previous-day entries. Mark the previous plan rolled over if it exists. A database failure rolls back both task changes and entries; stop catch-up and retry at the next tick.

**Concurrency issues.** Table 3.6-2 lists the situations in which two activities can affect the same data and how each is resolved.

Table 3.6-2. Concurrency issues and solutions

| Issue | Solution |
|---|---|
| The same object is edited on the web and on the phone. | Optimistic locking: the client sends the `updatedAt` value it has read, and the row is changed only if this value is still current. Otherwise the server answers with status 409, and the client reloads the object and informs the user (Section 3.3). The first saved change is never silently overwritten (DG-2). |
| A queued offline change is sent twice because the first answer was lost. | Objects created offline have identifiers generated by the client, so a repeated create request finds the existing row. A repeated update fails the `updatedAt` check and changes nothing. |
| The rollover runs twice or is interrupted. | One transaction per day, the flag `DailyPlan.rolledOver` and the unique constraint on (`dailyPlanId`, `taskId`) make the rollover idempotent (DG-1). |
| The user completes a task while the rollover is running. | The rollover locks the task rows it reads until the commit. The completion is saved either before the rollover, and the task is not carried over, or after it, and the task is completed on the new day. |
| A tick or a poll is still running when the next one is due. | ClockGateway skips a tick while the previous one is running. CalendarSyncControl allows one poll at a time; a refresh by the user during a poll waits for its result. |
| A calendar change arrives while the user edits the same appointment. | Applying the external change renews `updatedAt`, so saving the open form is answered with status 409. The user sees the new version and can apply the change again. |
| An appointment was changed in SPTM and in the external calendar since the last synchronization. | Read and compare both modification times before sending; keep the newest version and notify the owner. Conditional writes prevent a race after the read; a 412 causes re-read and re-evaluation (FR-57). |
| The same external delete is sent twice, for example after a restart or because the answer of the provider was lost. | Keep the durable DELETE until its outcome is resolved. If the provider answers that the event no longer exists, this is treated as success and the record is removed, so a repeated delete has no further effect. |
| An imported change is sent back to the calendar it came from. | CalendarSyncControl ignores the AppointmentListener call for a change that it is applying itself. |
| A reminder is sent twice after a restart. | ReminderControl sets `Reminder.sentAt` and commits before it sends the message, and selects only reminders without `sentAt`. If sending fails, `sentAt` is cleared and the reminder is tried again. |

The last solution is a trade-off: if the server crashes between the commit and the sending, this one reminder is lost. This was preferred to repeated notifications, because the task or appointment itself is still visible in the Daily Task List.
