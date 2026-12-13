<!--
OWNER: Yunus Emre Manav
STATUS: to do
-->

## Global software control

> **TODO (Yunus)** – how requests start and how subsystems synchronize.
>
> - **Control flow style**: event-driven. The clients are event-driven (user actions); the backend handles each REST request in Node.js's event loop (request → RestApi → facade → control → Storage); time-based behaviour is started by the Scheduler (SS-15).
> - **How requests are initiated**: user-initiated (REST requests), time-initiated (Scheduler: day rollover, reminders, weekly review prompt, calendar polling every 15 min), externally initiated (calendar changes found by polling).
> - **One UML sequence diagram** of a typical request crossing subsystems, e.g. "user completes a task" or "day rollover" across RestApi → PlanningService → DayRolloverControl → TaskService → Storage (`uml/sdd_seq_*.puml`, Figure 3.6-1). Use correct activation bars, replies and `create` messages – this was the most common error in the RAD reviews.
> - **Concurrency and synchronization issues** and how they are solved: (1) the same task edited on web and mobile at the same time (last-write-wins with an updatedAt check), (2) rollover running twice (run in one database transaction, keyed by date, idempotent), (3) a calendar change arriving while the user edits the appointment (FR-57), (4) reminders sent twice after a restart (mark as sent in the database).
