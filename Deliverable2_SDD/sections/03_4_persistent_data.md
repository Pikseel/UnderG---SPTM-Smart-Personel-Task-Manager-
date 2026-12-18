<!--
OWNER: Yusuf Eren Nalbant
STATUS: complete (16 Dec)
-->

## Persistent data management

This section describes which objects of SPTM outlive a single execution of the system, where they are stored and how they are accessed. The server database is the single source of truth (DG-2); the clients keep only a cache and, on the phone, an offline queue.

**Persistent objects.** Almost all entity objects of the RAD object model are persistent, because the user's plans, history and settings must survive a restart of the server and must be visible on both clients. Table 3.4-1 lists the objects that are stored and those that are deliberately not stored.

Table 3.4-1. Persistent and non-persistent objects

| Objects | Persistent? | Where | Reason |
|---|---|---|---|
| User, Settings, Vision, Value, Mission, MissionVersion, Role, Goal | Yes | Server database | Long-term planning data; mission history (FR-5, FR-6) and achievement log with the completion date of each goal (FR-82) must be kept. |
| InboxItem, Task, Context, ChecklistItem, TimeEntry, TaskNote | Yes | Server database | Tasks and their details are used on both clients and kept for reports after archiving (FR-34). |
| DailyPlan, DailyTaskEntry, DailyNote | Yes | Server database | Past days must be shown exactly as they were (FR-46); the daily priority belongs to the day (MTG-3). |
| Appointment, RecurrenceRule, AppointmentNote, CalendarAccount, SyncRecord | Yes | Server database | Appointments and the state of the synchronization with external calendars (FR-55, FR-57, FR-58). |
| Habit, HabitCheck, WeeklyPlan, KeyTask, WeeklyReview | Yes | Server database | Habit history and past weeks are displayed again (FR-60, FR-71). |
| Reminder, DeviceRegistration | Yes | Server database | Reminders must be sent when no client is open; the devices to which they are sent. |
| Suggestion | No | Computed on request | A suggestion is computed from the stored data when a list or the weekly review is opened (FR-43, FR-70). Accepting it stores its effect (e.g. the priority class on DailyTaskEntry); rejecting it stores nothing. |
| Derived values: goal progress (/progress), task quadrant (/quadrant), weekly summary, reports, habit grid and completion rates | No | Computed on request | Derived from stored data (FR-13, FR-25, FR-62, FR-67, FR-74); storing them would allow them to become inconsistent. |
| Boundary and control objects, session tokens | No | Memory of the client or backend process | Exist only while a request or screen is active; the session token is a signed token that is checked, not looked up (Section 3.5). |
| Local cache, offline queue | Yes, temporarily | App storage on the Android phone | Fast start of the mobile client (NFR-P1) and offline changes (NFR-R4); never authoritative. |

**Database management system and rationale.** The server data is stored in a relational database, **PostgreSQL 16**, for the following reasons:

- *Structure of the data.* The object model has many associations with fixed multiplicities (a Task belongs to exactly one Mission, a DailyTaskEntry links one DailyPlan and one Task, hierarchies of missions, goals and tasks). Tables with foreign keys and unique constraints let the database itself reject invalid data, for example a task without a mission (FR-19) or the same task twice on one day.
- *Transactions.* The day rollover changes several rows at once and must move every unfinished task exactly once (FR-37, NFR-R1, NFR-R2, DG-1). PostgreSQL runs it in one ACID transaction, so a failure leaves no half-finished day.
- *Queries.* The Daily Task List, the Master Task List, the weekly summary and the reports join and aggregate data of several tables (FR-28, FR-67, FR-74). These are simple SQL queries with indexes.
- *Cost and licence.* PostgreSQL is free, open source with a permissive licence (NFR-L4, DG-8), runs in a standard Docker container and is supported by Prisma.

A **document store such as Firestore** was considered and rejected. It would have to store the associations either as copies inside documents, which must then be kept consistent by the application, or as references that need several reads for one screen. Transactions over many documents are more limited, the queries for reports would have to be computed in the backend, and the data would be bound to one commercial provider, whose free quota limits the number of reads per day. Because SPTM has a fixed and strongly connected schema and a single small server, a relational database is the simpler and safer choice.

**Data schema.** Figures 3.4-1 and 3.4-2 show the tables, derived from the RAD domain model (Figures 4 and 5 of the RAD) and the entity classes of Section 3.2. The schema is written once as a Prisma schema file in the repository; Prisma generates the SQL migrations and the database client from it.

![Figure 3.4-1. Database schema – planning core tables](uml/sdd_data_schema.png)

![Figure 3.4-2. Database schema – appointments, calendars, habits, weekly review and notifications](uml/sdd_data_schema_support.png)

The object model was mapped to tables with the following rules:

1. **One table per persistent entity class**, with the same name. Every table has a primary key `id` of type UUID. Identifiers are created on the client when an object is created offline, so a change that is sent twice from the offline queue does not create a duplicate.
2. **Owner of every row.** Every table has a column `ownerId` that references `User.id` with `ON DELETE CASCADE`. Every repository query is filtered by the `ownerId` of the signed-in user (Section 3.5), and deleting the user deletes all of their data (FR-81).
3. **One-to-many associations** become a foreign key on the "many" side, e.g. `Task.missionId` (not null, FR-19) and `Task.goalId` (nullable). The rule that the goal of a task belongs to the task's mission (FR-20) is checked by TaskControl before saving.
4. **Hierarchies** (sub-missions, sub-goals, subtasks) are self-references: `Mission.parentMissionId`, `Goal.parentGoalId`, `Task.parentTaskId`. Archiving or deleting a task with subtasks is applied to all subtasks in one transaction after the user's confirmation (FR-35).
5. **The association class DailyTaskEntry** becomes its own table with the foreign keys `dailyPlanId` and `taskId` and the columns `priorityClass`, `rank` and `carriedOver`. The unique constraint on (`dailyPlanId`, `taskId`) guarantees that a task appears at most once per day. A carried-over task gets a new row for the new day, and the rows of past days are kept, so a completed task stays on the day it was completed (FR-30, FR-46).
6. **Many-to-many associations** become join tables: `TaskContext` (Task–Context) and `KeyTask`, which realizes the "weekly focus" and "covers" associations of WeeklyPlan with the role and the optional day of each key task (FR-64, FR-65).
7. **The abstract class Note** has no table. Each concrete subclass (TaskNote, DailyNote, AppointmentNote) has its own table with a foreign key to the object it belongs to, because the three kinds of notes are never listed together.
8. **One-to-one parts** use the owner's key as primary key: `Settings.ownerId`, `RecurrenceRule.appointmentId`, `WeeklyReview.weeklyPlanId`. The settings of the RAD class User are kept in the table Settings, as in Figure 3.2-4.
9. **Derived attributes and derivable associations are not stored.** `/progress` and `/quadrant` are calculated (see Table 3.4-1). The association between DailyPlan and Appointment ("shows") is not stored, because the appointments of a date are found by their start time.
10. **Enumerations** of the RAD (TaskStatus, PriorityClass, Frequency, HabitType, CalendarProvider) become PostgreSQL enum types. Four enumerations are added for the design: SyncOperation (NONE, PUSH, DELETE) as in Figure 3.2-3, SyncStatus (SYNCED, FAILED: result of the last attempt, shown to the user as "will sync later"), ReminderPurpose (TASK, APPOINTMENT, HABIT, MORNING_PLAN, WEEKLY_REVIEW) and ChannelType (FCM, WEB_PUSH).
11. **Synchronization state.** `SyncRecord` stores `calendarAccountId`, `externalEventId`, `lastSyncedAt`, `status`, `pendingOperation` (NONE, PUSH, DELETE) and `retryCount` for every appointment that is mirrored in an external calendar; `CalendarAccount.syncToken` stores the position of the last incremental poll. Together they allow conflict detection (FR-57) and retries (FR-58). The link to the appointment, `SyncRecord.appointmentId`, is nullable (multiplicity 0..1 on both sides) and its foreign key uses `ON DELETE SET NULL`, so a SyncRecord can outlive its appointment. When the user deletes a mirrored appointment, its SyncRecord is set to `pendingOperation = DELETE` and unlinked in the same transaction as the local delete (FR-83). The external delete is sent after the commit with the account and `externalEventId` kept in the record; it is retried at every poll until it succeeds, and only then is the SyncRecord removed (FR-54, FR-58). `externalEventId` is empty only until the first PUSH of a new appointment has succeeded; the unique constraint on (`calendarAccountId`, `externalEventId`) prevents the same external event from being imported twice.
12. **Goal dates.** `Goal.completedOn` is set when the status of the goal changes to completed and is cleared if the goal is reopened; `Goal.archivedOn` is set when the user archives the goal (FR-14). The two dates are kept separately, and the achievement log lists archived goals with `completedOn` as their completion date, never the later archive date (FR-82).
13. **Time values** are stored as `timestamptz` (UTC); calendar dates (`DailyPlan.date`, `HabitCheck.date`, `WeeklyPlan.weekStart`) are stored as `date` in the owner's time zone.

Indexes are created for the frequent queries: (`ownerId`, `date`) on DailyPlan, (`ownerId`, `status`, `archived`) on Task for the Master Task List, (`ownerId`, `start`) on Appointment for the calendar views, and (`remindAt`) on unsent Reminders for the Scheduler. With these indexes the data of one day is read with a few indexed queries, which supports NFR-P1.

**Transactions.** Every REST request that changes data is executed in one database transaction, and the client is told that the change is saved only after the commit (NFR-R1). The day rollover is executed by DayRolloverControl in one transaction per day: it creates the DailyPlan of the new day, inserts a DailyTaskEntry with `carriedOver = true` for every unfinished task of the previous day and sets `rolledOver = true` on the previous day's plan. If the transaction fails, nothing is changed and the rollover is repeated at the next tick. Because of the `rolledOver` flag and the unique constraints, a repeated or interrupted rollover can never move a task twice. Missed days are processed one after another in date order (NFR-R2). Calls to external services (Google Calendar, FCM) are never made inside a database transaction: the pending operation is committed first and sent afterwards, so a slow or unreachable provider cannot block or roll back a local change.

**Encapsulation of the database.** Only the Storage subsystem (SS-16) accesses the database. It offers one repository class per group of entity classes, for example UserRepository, MissionRepository, TaskRepository, DailyPlanRepository, AppointmentRepository, CalendarAccountRepository, HabitRepository, WeeklyPlanRepository and ReminderRepository. The repositories use the Prisma Client internally and return the entity objects of Section 3.2; no other subsystem sees SQL, Prisma or table names. This has three effects:

- the control objects can be unit tested with in-memory repositories, without a database (DG-7, NFR-S2);
- encryption and decryption of the protected columns happen in one place (see below);
- the database could be replaced by changing only SS-16.

Schema changes are made in the Prisma schema file and delivered as migration files in the repository. The migrations are applied when the backend starts (Section 3.7).

**Encrypted data.** The following columns are encrypted at rest (NFR-L2, NFR-L5, DG-6): the calendar refresh tokens (`CalendarAccount.refreshTokenEnc`), the vision and mission statements and their versions, all notes (task, daily and appointment notes) and the answers of the weekly retrospective. They are encrypted with AES-256-GCM using the `crypto` module built into Node.js, inside the repositories, so the rest of the backend works with plain text. The key is not stored in the database or in the repository (Section 3.5). Encrypted columns cannot be searched or sorted by the database; this is acceptable because the RAD has no search over these texts. Task titles and other fields used for filtering and ordering are not encrypted.

**Backups (NFR-R3).** Once a week a scheduled job on the server host creates a dump of the database with `pg_dump`, encrypts the file and copies it to a storage location outside the server. The last four weekly backups are kept, so data deleted by the user (FR-81) disappears from all backups after four weeks at the latest (NFR-L1). Restoring a backup into an empty database is described in the deployment instructions (NFR-PK3).

**Storage on the clients.**

- *Mobile client (NFR-R4, NFR-P1).* The app stores in its private storage a cache of the recently opened days and of the Master Task List, which is shown immediately at start and then replaced by the server's data. Changes made without a connection are stored in an **offline queue**: an ordered list of the REST requests with the client-generated identifiers and the time of the change. When the connection returns, the queue is sent in order. If the server rejects an entry because the data was changed on another client in the meantime, the server's version is kept and the user is informed. The cache and the queue are deleted when the user signs out.
- *Web client.* The web client stores no planning data in the browser; it always loads the data from the server.

**Data export and deletion (FR-77, FR-81, NFR-L1).** AccountService.exportData() reads all rows of the owner through the repositories and returns one **JSON file** that the user downloads over HTTPS. The file contains a format version and one array per table, with the encrypted texts decrypted, times in ISO 8601 format and the internal `ownerId` left out. JSON was chosen because it is readable, keeps the hierarchies and links between objects, and can be imported again by a later version of SPTM. AccountService.deleteAllData() revokes the stored calendar tokens at the provider, deletes the user's device registrations and finally deletes the User row; all other rows are removed by the `ON DELETE CASCADE` foreign keys in the same transaction.
