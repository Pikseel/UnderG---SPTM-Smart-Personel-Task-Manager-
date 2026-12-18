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

**Synchronization between subsystems.** Calls between subsystems are method calls in one process (Section 3.3). Listeners (TaskListener, AppointmentListener) are called within the transaction of the request, so a reminder is stored or changed together with its task or appointment. External services are never called inside a transaction. When an appointment changes, CalendarSyncControl only sets the pending operation of its SyncRecord to PUSH in the transaction and sends the change to the calendar after the commit. When an appointment is deleted, the pending operation is set to DELETE and the link to the appointment is cleared in the same transaction as the local delete, so the external event identifier survives the deleted row (FR-54). The external delete is sent after the commit. Every poll first sends the pending operations of the account and then fetches the external changes, so a failed push or delete is retried at the next poll until it succeeds; a SyncRecord with DELETE is removed only after the provider has confirmed the delete. A slow or unreachable calendar therefore neither delays nor undoes the user's change (FR-58).

**Example: day rollover.** Figure 3.6-1 shows the most critical flow, which crosses the subsystems Scheduler, DailyPlanning, TaskManagement and Storage. It starts without a client.

![Figure 3.6-1. Sequence diagram – day rollover (UC-10)](uml/sdd_seq_rollover.png)

ClockGateway calls the facade PlanningService, which delegates to DayRolloverControl. Each missed day is processed in its own transaction, in date order (NFR-R2). The plan of the new day is created only if it does not exist, because the user may already have added tasks to it (FR-38). Every task that is neither completed nor deferred beyond the new day gets a new DailyTaskEntry with its previous class and rank; a task that is already on the new list is skipped. Tasks whose deferral ends on the new day are added with the status Not Started (UC-10). Finally the previous day is marked as rolled over. If the transaction fails, the loop ends and ClockGateway repeats the call at the next tick.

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
| An appointment was changed in SPTM and in the external calendar since the last synchronization. | CalendarSyncControl compares the two modification times, keeps the most recent change and informs the user about the replaced version (FR-57). |
| The same external delete is sent twice, for example after a restart or because the answer of the provider was lost. | The SyncRecord with DELETE is removed only after a successful answer. If the provider answers that the event no longer exists, this is treated as success and the record is removed, so a repeated delete has no further effect. |
| An imported change is sent back to the calendar it came from. | CalendarSyncControl ignores the AppointmentListener call for a change that it is applying itself. |
| A reminder is sent twice after a restart. | ReminderControl sets `Reminder.sentAt` and commits before it sends the message, and selects only reminders without `sentAt`. If sending fails, `sentAt` is cleared and the reminder is tried again. |

The last solution is a trade-off: if the server crashes between the commit and the sending, this one reminder is lost. This was preferred to repeated notifications, because the task or appointment itself is still visible in the Daily Task List.
