<!--
OWNER: Abdullah Sağlam
STATUS: complete; final design decisions applied (18 Dec); final integration and team sign-off pending
-->

# Subsystem services

Tables 4-1–4-11 specify the application facades of SS-5–SS-15. Signatures match Figures 3.2-2–3.2-4, including explicit goal transitions and revision-checked calendar operations. Operations marked **Extension** extend the corresponding facade in Section 3.2 to cover requirements not expressed by its abbreviated operation list; they add no subsystem. Parameter types ending in Data, Filter, Summary or Grid are request/response values, not new persistent entity classes. An omitted return type means no result beyond success or an error. A multiplicity of [*] denotes a collection.

**Common contract.** Client calls pass through ApiClient and RestApi; the Used by column names the originating screen or internal caller. Sign-in is the unauthenticated exception. For every protected call, AuthGuard obtains the owner from the session, RestApi validates inputs and repositories restrict queries to that owner. Identifiers supplied by a client are resolved again under that owner; callers cannot submit a trusted entity or owner identifier. Mutating calls commit before reporting success and use the version checks of Sections 3.4 and 3.6. The client's expected updatedAt value is request metadata, omitted from the abbreviated domain signatures below. Errors follow Section 3.7: 400 for invalid input, 401 for invalid authentication, 404 for an unavailable object, 409 for a stale version and 503 for unavailable storage. Client confirmation precedes destructive actions, and the request carries that explicit choice even when the unchanged facade signature omits a confirmation parameter. Dates use the owner's time zone; instants use UTC. Only internal backend code can call Scheduler operations and time-triggered operations such as rollover and dispatchDue.

**SS-5 MissionManagement — MissionService.**

Table 4-1. MissionManagement services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| getVision() : Vision | Read the vision and its values. | VisionBoardView | FR-11 |
| saveVision(text : String) : Vision | **Extension.** Save the current vision statement. | VisionBoardView | FR-1 |
| saveValue(data : ValueData) : Value; deleteValue(value : Value) | **Extension.** Add, edit or delete a personal value. | VisionBoardView | FR-2 |
| draftMission(answers : MissionAnswers) : String | **Extension.** Compose an editable draft from the wizard's reflection answers; save only on confirmation. | MissionWizard | FR-3 |
| saveMission(text : String) : Mission | Save the main mission and preserve its previous text and save date as a MissionVersion in the same transaction. | MissionWizard, VisionBoardView, WeeklyReviewView | FR-4, FR-5, FR-69 |
| getMissionTree() : Mission | Read the main mission and sub-missions for the board and mission selectors. Goals and independent life roles use the read operations below. | VisionBoardView, TaskForm, TaskListView | FR-11, FR-12, FR-19 |
| getRoles() : Role[*]; getGoals(mission : Mission) : Goal[*] | **Extension.** List all life roles, including roles not attached to a goal, and list the selected mission's goals for board display and task/weekly-plan selection. | VisionBoardView, TaskForm, WeeklyPlanView | FR-8, FR-11, FR-20, FR-64 |
| getMissionHistory(mission : Mission) : MissionVersion[*] | **Extension.** Read previous versions in date order. | VisionBoardView | FR-6 |
| saveSubMission(data : MissionData) : Mission; deleteSubMission(mission : Mission) | **Extension.** Maintain the hierarchy, rejecting cycles and references that would leave a task without its required mission. | VisionBoardView | FR-7, FR-19 |
| saveRole(data : RoleData) : Role; deleteRole(role : Role) | **Extension.** Maintain life roles and validate dependent weekly-plan references. | VisionBoardView | FR-8 |
| createGoal(data : GoalData) : Goal | Store title, description, target date, mission, optional role and optional parent goal. | VisionBoardView | FR-9, FR-10 |
| getGoalProgress(goal : Goal) : Percent; getMissionProgress(mission : Mission) : Percent | The first operation is in Figure 3.2-2; the second is an **Extension** for mission progress. Compute percentages from current linked tasks rather than storing derived values. With no linked tasks, return 0%; reopening or relinking a task changes the next result. | VisionBoardView, ReportView | FR-13 |
| completeGoal(goal : Goal, date : Date); reopenGoal(goal : Goal) | Mark an unarchived goal Completed and record its validated completion date in the owner's time zone in one transaction. Repeated completion preserves the original date. Reopening an unarchived goal sets Active and clears completedOn. Reading progress never changes status or dates. | VisionBoardView | FR-14, FR-82 |
| archiveGoal(goal : Goal, confirmed : Boolean); getAchievements() : Goal[*] | **Extension.** Require Completed status and a non-null completedOn; archive by setting Goal.archivedOn while preserving its recorded Goal.completedOn. Retrieve archived goals with completedOn as their completion date; never substitute the later archive date. Goal.completedOn is a nullable date distinct from archivedOn. | VisionBoardView, ReportView | FR-14, FR-82 |

**SS-6 TaskManagement — TaskService.**

Table 4-2. TaskManagement services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| capture(text : String) : InboxItem | Store a short text; optional SpeechGateway supplies recognized text through this same operation. | CaptureView on any main screen | FR-15, FR-16, NFR-U1, NFR-IF3 |
| getInbox() : InboxItem[*] | **Extension.** Read unprocessed items for the processing screen. | InboxView | FR-17 |
| processItem(item : InboxItem, data : TaskData) : Task | Convert an item to a validated task and consume the item in one transaction. | InboxView | FR-17, FR-18, FR-19 |
| discardInboxItem(item : InboxItem, confirmed : Boolean) | **Extension.** Discard an item or remove it after a confirmed conversion to another object; conversion coordination is described below. | InboxView | FR-17 |
| createTask(data : TaskData) : Task | Store task attributes and an optional parent task or goal; reject a missing mission and a goal outside that mission. A follow-up may reference its source appointment. | TaskForm, InboxView, AppointmentForm | FR-18, FR-19, FR-20, FR-21, FR-50 |
| updateTask(task : Task, data : TaskData) | Update attributes and relationships; derive the quadrant from importance/urgency. The data can include status, context tags, Next Action and deferral date. A transition to Completed delegates to completeTask's rules so it cannot bypass the completion date or daily entry. Reject parent cycles and cross-mission goal links. Notify TaskListener implementations. | TaskForm, TaskListView | FR-23, FR-24, FR-25, FR-29, FR-30, FR-31, FR-79 |
| completeTask(task : Task, date : Date) | Record Completed and the completion date and retain exactly one entry on that day's list. If the task is completed from the Master Task List and has no entry that day, TaskControl creates the missing DailyTaskEntry through Storage in the same transaction; it does not call back into DailyPlanning. Repeated completion preserves the original date. Notify listeners so obsolete reminders are removed. | DailyPlanView, TaskListView | FR-29, FR-30 |
| findTasks(filter : TaskFilter) : Task[*] | Read list/quadrant results, mission/context/date/status filters, subtasks and Next Actions. The Master Task List excludes completed and archived tasks. | TaskListView, QuadrantView, PlanningService, InsightService | FR-21, FR-26, FR-27, FR-28, FR-79 |
| saveChecklistItem(task : Task, data : ChecklistData) : ChecklistItem | **Extension.** Add or update a step, including its checked state and position. | TaskForm | FR-22 |
| addTaskNote(task : Task, text : String) : TaskNote | **Extension.** Append a dated progress note separately from the task description. | TaskForm | FR-32 |
| getTaskNotes(task : Task) : TaskNote[*] | **Extension.** Read dated progress notes for the task detail screen; they remain separate from the description and are decrypted only for the authenticated owner. | TaskForm | FR-32 |
| recordTime(task : Task, date : Date, durationMin : Integer) : TimeEntry | **Extension.** Record time spent, distinct from the task's total estimated effort. | TaskForm, ReportView | FR-33 |
| archiveTask(task : Task, confirmed : Boolean) | **Extension.** Exclude the task and all subtasks from active lists in one transaction, retaining historical daily entries and report data; require confirmation for the subtree. Archived tasks must not be carried into a new day. | TaskForm, TaskListView | FR-34, FR-35, FR-46 |
| deleteTask(task : Task, confirmed : Boolean) | **Extension.** Permanently delete the task and its subtree after confirmation, including dependent entries and reminders. | TaskForm, TaskListView | FR-35, FR-78 |

**Inbox conversion (FR-17).** InboxView offers task, appointment, daily note and discard. Task conversion uses processItem. For an appointment or note, RestApi coordinates AppointmentService.createAppointment or PlanningService.saveDailyNote with TaskService.discardInboxItem in one Storage transaction shared by both facade calls. The transaction first locks the owner's InboxItem row; the second conversion waits and, if the item was already consumed, returns a conflict without creating another target. If either step fails, both are rolled back and the item remains. An existing daily note is shown before conversion and is replaced only with explicit confirmation; processing an item must not silently erase it. This orchestration stays above the application facades, preserving the acyclic subsystem dependencies in Figure 3.2-1.

**SS-7 DailyPlanning — PlanningService.**

Table 4-3. DailyPlanning services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| getDailyPlan(date : Date) : DailyPlan | Read entries ordered by class then rank and the daily note, including past dates and archived tasks still referenced by historical entries. Per-date membership/priorities are retained; task attributes and date-selected appointments use current stored values rather than immutable snapshots. Permanent task deletion removes dependent entries (FR-78). Unclassified entries appear after C entries without receiving a stored class or rank automatically; a stable entry identifier breaks ties. RestApi combines the result with appointments in the same day response. | DailyPlanView, CalendarView | FR-36, FR-41, FR-42, FR-46, NFR-P1 |
| addTask(date : Date, task : Task) | Add at most one entry for the task on that date; reject a task deferred beyond that date. | DailyPlanView, ReviewService | FR-38, FR-65 |
| prioritize(entry : DailyTaskEntry, cls : PriorityClass, rank : Integer) | Save the user's confirmed A/B/C class and within-class rank for this date, then return the updated order on reload. Suggestions never call this without acceptance. | DailyPlanView | FR-39, FR-40, FR-41, FR-42 |
| rollover(today : Date) | Internal operation: carry unfinished, unarchived tasks forward in date order, preserving existing entries and reactivating expired deferrals. Take the deduplicated union of eligible previous-day tasks and all unarchived Deferred tasks with deferredUntil <= day, including tasks absent from recent lists. Lock/recheck them; set due deferrals to Not Started and clear deferredUntil through TaskService.updateTask within the shared transaction. Preserve previous daily entries and existing current-day priorities; carry prior priority where available, otherwise leave unclassified. One transaction per missed day; repeated execution has no additional effect. | ClockGateway, Scheduler start-up | FR-31, FR-34, FR-37, FR-46, NFR-R2 |
| saveDailyNote(date : Date, text : String) | Store or edit the daily note, including conversion of an Inbox item through RestApi coordination. | DailyPlanView, InboxView | FR-17, FR-45 |
| hasUnfinishedA(date : Date) : Boolean | **Extension.** Supply the condition for the optional B/C-start warning; the UI asks before submitting the status change to TaskService. | DailyPlanView | FR-44 |

**SS-8 AppointmentManagement — AppointmentService.**

Table 4-4. AppointmentManagement services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| createAppointment(data : AppointmentData) : Appointment | Store title, start/end, location and optional mission; an optional RecurrenceRule limits repetition to daily or selected weekdays and an end date. Notify AppointmentListener. | AppointmentForm, InboxView | FR-17, FR-47, FR-48 |
| updateAppointment(a : Appointment, data : AppointmentData) | Validate and update the appointment and recurrence, then notify listeners in the transaction. | AppointmentForm | FR-47, FR-48, FR-54 |
| deleteAppointment(a : Appointment) | Delete after UI confirmation and cancel reminders. Cancel a never-attempted queued create locally. Otherwise queue DELETE with pendingModifiedAt and clear SyncRecord.appointmentId in the same transaction. Retain the stable external identity and, for an uncertain create, the encrypted initial payload. Settle that create before conditional deletion; Section 3.6 governs a newer conflicting remote edit and owner notification. | AppointmentForm, CalendarView | FR-83, FR-54, FR-58 |
| getAppointments(from : Date, to : Date) : Appointment[*] | Read the selected day/week/month, expanding recurrence and including source-calendar labels and appointment notes. | CalendarView, DailyPlanView, RestApi day response | FR-36, FR-46, FR-49, FR-51, FR-56 |
| applyExternalChange(change : ExternalChange) | Internal operation: create, update or delete the imported appointment and notify listeners without echoing the change back to its provider. | CalendarSyncControl | FR-52, FR-53, FR-55, FR-57 |
| addAppointmentNote(a : Appointment, text : String) : AppointmentNote | **Extension.** Store a dated note with the appointment. | AppointmentForm | FR-49 |

For an optional follow-up (FR-50), AppointmentForm pre-fills TaskData from the appointment or selected note and calls TaskService.createTask. It copies the appointment's mission; if none exists, the user must select one before saving (FR-19). No dependency from AppointmentManagement to TaskManagement is introduced.

**SS-9 CalendarIntegration — CalendarService.**

Table 4-5. CalendarIntegration services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| connectAccount(provider : ProviderType, authCode : String) : CalendarAccount | Exchange an authorization code, store protected credentials and import initial events through AppointmentService. Google is required; other providers are conditional. | SettingsView | FR-52, FR-53, NFR-IF1, NFR-L2, NFR-L3 |
| disconnectAccount(acc : CalendarAccount) | Revoke authorization and stop synchronization for the account without implicitly deleting the user's appointments. | SettingsView | NFR-L3 |
| pollChanges() | Fetch remote changes and reconcile them with pending PUSH/DELETE records before applying them. Read the current event before outbound writes, compare modification times and keep the newest change with owner notification (Section 3.6). Updates/deletes use the read revision; on 412 re-read and re-evaluate. Cancel never-attempted creates locally; settle uncertain creates with the same ID/payload before deletion. Acknowledge only the captured pending version, preserving newer local edits. Retain failed operations and increment retryCount for the next poll. A simultaneous refresh joins the current pass. | ClockGateway every 5 minutes, CalendarView refresh | FR-54, FR-55, FR-57, FR-58, NFR-P4 |
| getAccounts() : CalendarAccount[*] | **Extension.** Return a public account projection with names, provider and synchronization state, excluding access/refresh tokens. The entity-shaped return types in connectAccount and getAccounts never authorize serializing the stored credential fields. | SettingsView, CalendarView | FR-52, FR-53, FR-56, NFR-L2 |

The current deployment targets Android and Google Calendar. Outlook and device-calendar adapters are optional (FR-53); Android Calendar Provider and Apple EventKit are the conditional interfaces of NFR-IF2, not implemented components promised by this SDD. ProviderType selects an implementation; it is distinct from the CalendarProvider interface name.

**SS-10 HabitTracking — HabitService.**

Table 4-6. HabitTracking services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| saveHabit(data : HabitData) : Habit | Create or edit a build/quit habit, target frequency and optional reminder time. | HabitTrackerView | FR-59, FR-63 |
| toggleCheck(h : Habit, date : Date) | Switch the selected daily check between done and not done. A retry uses the request's version check to avoid toggling twice. | HabitTrackerView | FR-61 |
| getMonth(month : YearMonth) : HabitGrid | Read the habit/day grid and derive optional completion rates from HabitCheck data. | HabitTrackerView, ReviewService, InsightService | FR-60, FR-62, FR-67 |

**SS-11 WeeklyReview — ReviewService.**

Table 4-7. WeeklyReview services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| getWeekSummary(week : Week) : WeekSummary | Compute completed/carried-over tasks, habit completion and time per mission. Missing optional time entries do not prevent the review. | WeeklyReviewView | FR-67 |
| saveRetrospective(week : Week, data : RetroData) | Store the three answers: went well, went badly and proud of. | WeeklyReviewView | FR-68 |
| saveWeeklyPlan(week : Week, keyTasks : KeyTask[*]) | Save key tasks per role; add dated key tasks to DailyPlanning through addTask in the same request transaction. | WeeklyPlanView | FR-64, FR-65 |
| getWeeklyPlan(week : Week) : WeeklyPlan; getRetrospective(week : Week) : WeeklyReview | **Extension.** Read the current or a past week's plan and retrospective. | WeeklyPlanView, WeeklyReviewView | FR-64, FR-68, FR-71 |

The weekly-review prompt is dispatched by NotificationService (FR-66). Revisiting the mission opens the existing mission editor and uses MissionService (FR-69); next-week suggestions use InsightService and change the plan only after acceptance (FR-70).

**SS-12 Notification — NotificationService.**

Table 4-8. Notification services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| scheduleReminder(target : ReminderTarget, at : DateTime) | Internal operation: persist or reschedule a task, appointment, habit, morning-plan or weekly-review reminder from current settings. Cancel obsolete reminders when the source is completed or deleted. | ReminderControl, registered task/appointment listeners, settings change handling | FR-63, FR-66, FR-72, FR-73, FR-75, FR-80 |
| dispatchDue(now : DateTime) | Internal operation: select due reminders, check habit completion if relevant and deliver through NotificationChannel. Retry and stale-reminder handling follow Section 3.7. | ClockGateway | FR-63, FR-66, FR-72, FR-73, FR-80, NFR-IF4 |
| registerDevice(token : String, channel : ChannelType) | Register or refresh the signed-in client's notification destination after permission is granted. Invalid registrations are removed on delivery failure. | WebClient, MobileClient | FR-72, FR-73, FR-80, NFR-IF4 |

Notification reads updated settings before scheduling/dispatch. Morning and weekly prompts are derived from Settings, so changing the schedule invalidates the old pending prompt. Notifications carry a title and time, never mission texts or notes (Section 3.5). Delivery has the crash-window trade-off documented in Section 3.6; it does not guarantee exactly-once delivery to a device.

**SS-13 Insight — InsightService.**

Table 4-9. Insight services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| getReport(period : Period) : Report | Derive task completion, goal progress and recorded time per mission for a day/week/month; the clients render the charts. | ReportView | FR-13, FR-74 |
| suggestPriorities(date : Date) : Suggestion[*] | If enabled, suggest classes only for unclassified entries using deadline and remaining effort. Return proposals without saving priorities. | DailyPlanView | FR-42, FR-43 |
| suggestNextWeek(week : Week) : Suggestion[*] | If enabled, propose adjustments using previous task/habit completion. Accepted proposals are saved through ReviewService or PlanningService. | ReviewService, WeeklyReviewView | FR-70 |

**SS-14 AccountSettings — AccountService.**

Table 4-10. AccountSettings services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| signIn(googleIdToken : String) : Session | Verify Google identity, register or recognize the sole Owner and issue a session; reject any other account. | Sign-in screen | NFR-L1, NFR-L2; Section 3.5, OI-1 |
| getSettings() : Settings | Read time zone, prompt times, lead times and feature switches; optional features default to disabled. | SettingsView, NotificationService | FR-75, NFR-U3 |
| saveSettings(s : Settings) | Save settings for subsequent scheduling and both clients' next refresh. Changes to times, time zone or feature switches invalidate and recompute affected pending reminders; the next tick rechecks the new settings before sending. The UI exposes only supported feature switches. | SettingsView | FR-75, NFR-U3 |
| exportData() : File | Download owner data in versioned JSON through the repositories. Exclude OAuth credentials, session secrets and device tokens; encrypted personal texts are decrypted for the owner. | SettingsView | FR-77, NFR-L1 |
| deleteAllData() | After explicit UI confirmation, perform provider revocation as an external step and delete the owner's database rows and registrations transactionally. A provider failure must not block local deletion; do not log discarded credentials. Backup retention follows Section 3.4. | SettingsView | FR-81, NFR-L1 |

The credential exclusions above refine the export format of Section 3.4: the file contains the owner's content, settings and calendar metadata, not reusable authentication material. Authentication is a design decision for the single-user deployment, not a new functional requirement or a role system.

**SS-15 Scheduler — SchedulerService and ClockGateway.**

Table 4-11. Scheduler services

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| start() | Apply missed rollovers in order, then start the timer; do not expose this operation as an endpoint. | Backend start-up | FR-37, NFR-R2 |
| stop() | Stop new ticks and allow in-flight work to finish within the shutdown grace period. | Backend shutdown | NFR-R1; Section 3.7 |
| tick(now : DateTime) | ClockGateway operation from Figure 3.2-4: check the owner's date for rollover, dispatch reminders every minute and poll calendars every 5 minutes. Calendar refresh also triggers polling. Skip overlap with a previous tick. | Internal timer | FR-37, FR-55, FR-63, FR-66, FR-72, FR-73, FR-80, NFR-P4 |

**Listener and provider contracts.**

Table 4-12. Interfaces between subsystems and external adapters

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| TaskListener.taskChanged(task : Task) | TaskControl invokes registered listeners within the change transaction; ReminderControl uses current task state to update or cancel reminders. No dependency on Notification is added to TaskManagement. | TaskControl; implemented by ReminderControl | FR-23, FR-29, FR-30, FR-73 |
| AppointmentListener.appointmentChanged(a : Appointment, kind : ChangeKind) | Report create/update/delete within the transaction. CalendarSyncControl records PUSH for a local create/update; for a local delete it cancels a never-attempted create or records DELETE with its timestamp and clears the appointment link before removal. It preserves uncertain-create state and serializes this change with the worker's database state transition (Sections 3.4, 3.6). ReminderControl updates reminders. Imported changes suppress the calendar echo, not reminder maintenance. | AppointmentControl; implemented by CalendarSyncControl and ReminderControl | FR-54, FR-55, FR-58, FR-80, FR-83 |
| CalendarProvider.listChanges(acc : CalendarAccount, since : DateTime) : ExternalChange[*] | Fetch incremental remote changes; the adapter manages the provider's sync token as described in Section 3.4. | CalendarSyncControl | FR-52, FR-53, FR-55, NFR-S1, NFR-IF1 |
| CalendarProvider.readEvent(acc : CalendarAccount, eventId : String) : ExternalChange | Read the latest remote state, modification time and revision for conflict comparison. ExternalChange distinguishes live, deleted and absent states; no comparable deletion time means explicit conflict resolution as in Section 3.6. An absent event satisfies DELETE without sending another delete. | CalendarSyncControl | FR-54, FR-57, FR-58, NFR-S1 |
| CalendarProvider.createEvent(acc : CalendarAccount, eventId : String, data : EventData) : ExternalChange | Use the stable provider-valid ID assigned before first send. Retry with the immutable initial payload; on an existing ID, read/return that event rather than create a duplicate or overwrite it. Persist createAttempted and the encrypted payload before sending. An uncertain result stays queued even if the local appointment is deleted; resolve it before proceeding. | CalendarSyncControl | FR-54, FR-58, NFR-S1 |
| CalendarProvider.updateEvent(acc : CalendarAccount, eventId : String, data : EventData, revision : String) : ExternalChange | Send only after conflict comparison, using If-Match with the read revision. Return the new revision; on 412 re-read and compare again. Acknowledge only the pending local version actually sent. EventData is the transport snapshot of appointment fields, including its source modification time. | CalendarSyncControl | FR-54, FR-57, FR-58, NFR-S1 |
| CalendarProvider.deleteEvent(acc : CalendarAccount, eventId : String, revision : String) | Delete with If-Match after reading/reconciling the remote state. Require a non-null ID and revision; an absent event is resolved without calling this method. Retain DELETE on transient failure and re-evaluate a 412. Remove the record after confirmed deletion/absence, unless a newer local operation remains pending. | CalendarSyncControl | FR-54, FR-57, FR-58, FR-83, NFR-S1 |
| NotificationChannel.send(device : DeviceRegistration, message : String) | Deliver through FcmChannel or WebPushChannel; report invalid destinations or transient failure to ReminderControl. | ReminderControl | FR-63, FR-66, FR-72, FR-73, FR-80, NFR-IF4 |

**Interface and storage responsibilities.** SS-1 WebClient and SS-2 MobileClient implement screen layout, the mission wizard's questions, confirmation dialogs, the FR-44 warning and chart rendering. SS-3 ClientCore provides ApiClient for all calls and LocalCache for optional mobile caching/queueing. SS-4 RestApi documents the HTTPS operations and composes the day response from PlanningService and AppointmentService, so the Daily Task List opens with one request (NFR-P1). These responsibilities realize FR-11, FR-12, FR-26, FR-36, FR-44, FR-46, FR-51, FR-60, FR-69, FR-74 and FR-76 together with the facade operations above. SS-16 Storage supplies the existing repositories, transactions, encryption and owner filtering; it offers no direct client endpoint. The weekly backup job is host infrastructure, not a SchedulerService operation. Section 6 gives the complete requirement-to-design mapping; performance, accessibility and process requirements still require implementation-time verification.

Table 4-13. Shared client and representative REST service contracts

| Service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| ApiClient.request(method : String, path : String, body : Object) : Object | Proposed SS-3 operation: send authenticated HTTPS requests to the shared backend. On screen opening, return to foreground or explicit refresh, reload the open view from committed server data; report conflicts instead of overwriting newer data. Both clients use this contract. | All web/mobile views | FR-76, NFR-P3, NFR-IF5 |
| GET /days/{date} | Representative SS-4 endpoint: compose ordered entries, tasks, appointments and daily note through PlanningService and AppointmentService, including past dates. | ApiClient, DailyPlanView | FR-36, FR-41, FR-46, FR-76, NFR-P1 |
| POST /tasks | Representative SS-4 endpoint: validate TaskData and delegate to TaskService.createTask; respond only after commit. The other client sees the new task on its next relevant refresh. | ApiClient, TaskForm | FR-18, FR-19, FR-76, NFR-R1 |

Table 4-14. Web, mobile and Storage operation contracts

| Subsystem and service (operation signature) | Description | Used by | Requirements |
|---|---|---|---|
| SS-1 WebClient: DailyPlanView.open(date : Date) | Proposed boundary operation: load the selected date through ApiClient, then display its ordered entries, appointments and daily note together. Screens call ClientCore, not backend facades directly. | Browser date navigation | FR-36, FR-41, FR-46, NFR-I2 |
| SS-2 MobileClient: CaptureView.submit(text : String) | Proposed boundary operation: submit text through ApiClient to TaskService.capture, retaining input on failure. Optional offline capture is shown as pending; optional SpeechGateway supplies recognized text to the same capture flow. | Mobile quick capture | FR-15, FR-16, NFR-U1, NFR-R4 |
| SS-16 Storage: TaskRepository.find(filter : TaskFilter) : Task[*] | Proposed internal repository operation: resolve the authenticated owner from the backend request context and apply owner-scoped task filters. Expose entity values rather than SQL or Prisma types. | TaskControl and authorized backend controls | FR-27, FR-28, NFR-L1 |
| SS-16 Storage: DailyPlanRepository.get(date : Date) : DailyPlan | Proposed internal repository operation: read the owner's dated plan and its entries. Mutations join the request's shared transaction and use the version/uniqueness rules of Sections 3.4 and 3.6. | PlanningService, DayRolloverControl | FR-36, FR-37, FR-46, NFR-R1, NFR-R2 |

Tables 4-1–4-11 define the eleven application subsystems, Table 4-13 defines SS-3 ClientCore and SS-4 RestApi examples, and Table 4-14 makes the remaining SS-1 WebClient, SS-2 MobileClient and SS-16 Storage operations explicit. UI and repository operations above supplement the existing RAD boundary classes and Section 3.4 repositories; detailed implementation interfaces are deferred to object design.
