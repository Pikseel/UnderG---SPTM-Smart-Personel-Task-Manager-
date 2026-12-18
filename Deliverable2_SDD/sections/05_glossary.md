<!--
OWNER: Abdullah Sağlam
STATUS: complete; final design decisions applied (18 Dec); team sign-off pending
-->

# Glossary of Terms

The domain definitions below retain the meaning of the RAD glossary (Section 4). Technical definitions explain the design in this SDD; an implementation mechanism does not change the customer's domain terminology.

Table 5-1. Domain and design terms in alphabetical order

| Term | Definition |
|---|---|
| A/B/C priority class | The daily importance class a user gives a task on a Daily Task List: A = must do today, B = should do, C = nice to do. Corresponds to the priority attribute of the problem statement. |
| Adapter | A class that translates a common interface into a provider-specific API, such as GoogleCalendarAdapter implementing CalendarProvider. |
| Appointment | An event with a start and end time, such as a meeting or lecture. A task has a due date but no fixed time slot. |
| Archive | Remove a task or goal from active lists while keeping it for records and reports. Archiving differs from permanent deletion. |
| CalendarProvider | The design interface used by CalendarSyncControl to list, push and delete provider events. The similarly named RAD enumeration denotes provider choices; ProviderType distinguishes these choices in service signatures. |
| Carried over | A task that was not completed on its day and was moved automatically to the next day. |
| Closed layer | A layer whose calls to another layer go only to the immediately lower layer. Calls between subsystems within a layer follow the dependencies in Figure 3.2-1. |
| Context | A GTD tag describing where or with what a task can be done, such as @home, @work or @phone. |
| Covey quadrant | One of four cells of Covey's Time Management Matrix: Q1 urgent and important, Q2 not urgent but important, Q3 urgent but not important, Q4 neither. |
| Daily note | Free text the user writes about a date. |
| Daily Task List | The ordered list of tasks planned for one date. |
| DailyTaskEntry | The association between a DailyPlan and a Task. It stores that date's priority class, rank and carried-over flag; these values do not belong to the Task itself. Past views read current task details; the entry is not an immutable task snapshot. |
| Day rollover | The backend operation that carries eligible unfinished, unarchived tasks and separately queried due deferrals into the next day, reactivating due deferrals and preserving existing priorities. DayRolloverControl processes missed dates in order, using one transaction per day and duplicate protection. |
| Design goal | An architectural objective DG-1–DG-8 derived from RAD requirements, such as reliability, consistency or low-cost deployment. |
| Docker container | An isolated execution environment created from an image. The deployment runs the backend and PostgreSQL in separate containers with database data in a persistent volume. |
| Estimated effort | The total work a task needs, expressed in hours to the user. It is not work per day; the database stores minutes. |
| External calendar | A Google Calendar, Outlook calendar or device calendar connected to the system. |
| Facade | The public entry class of an application subsystem, such as PlanningService. Other subsystems call the facade instead of its internal controls or entities. |
| Goal | A long-term objective under a mission, such as running a half marathon. Explicit completion records completedOn; reopening an unarchived goal clears it. Derived progress is independent; archiving preserves the completion date. |
| Habit | A repeated behaviour the user wants to build, such as swimming, or quit, such as consuming sugary drinks. |
| Habit tracker | A monthly grid of habits as rows and days as columns. |
| Idempotence | The property that repeating an operation has no additional effect. Rollover uses rolledOver and unique daily entries to achieve this property. |
| Inbox | The GTD collection point for quickly captured items that are not yet classified. |
| Layer | A group of subsystems with the same architectural level: Interface, Application logic or Storage in SPTM. |
| Listener / observer | An interface through which an object announces a change without knowing the concrete receivers. TaskListener and AppointmentListener prevent cyclic dependencies. |
| Local cache | A temporary copy of server data on the mobile client, displayed quickly and refreshed from the server; it is not the authoritative data source. |
| Master Task List | All tasks that are neither completed nor archived, regardless of date. |
| Mission statement | The user's written personal mission, the compass for choosing tasks. |
| Next Action | The GTD term for the next physical step that moves a task forward. |
| OAuth authorization | Permission granted to access an external account with limited scopes. Calendar authorization is separate from identifying the Owner at sign-in. |
| Offline queue | An ordered list of mobile changes awaiting transmission to the server. An entry is shown as pending until the server commits it. |
| OpenID Connect | The identity protocol used by Google Sign-In. The backend verifies the Google ID token before issuing an SPTM session token. |
| Optimistic locking | Rejecting a change if the supplied updatedAt version differs from the stored version, so an older client copy cannot overwrite a newer change silently. |
| ORM | Object-Relational Mapping: the mechanism translating application data operations into relational database queries. Prisma is encapsulated by Storage repositories. |
| Owner | The sole human user allowed by the single-user deployment. AuthGuard validates the session, and repositories filter by the Owner's identifier. |
| Polling | Periodically requesting changes from another service. CalendarSyncControl polls external calendars every 5 minutes and when the user refreshes the calendar; the same pass retries pending external changes and deletions. |
| Push notification | A message delivered through a notification service to a registered mobile device or browser, rather than requiring the planning screen to be open. Delivery depends on device permissions and availability. |
| Rank | A task's number inside its daily priority class, such as A1 or A2. |
| Repository | The Storage interface for reading and writing a group of entities. It hides database queries, owner filtering and protected-column encryption from application controls. |
| REST endpoint | An HTTPS API operation identified by a method and path, such as GET /days/{date}; RestApi validates it and delegates to facades. |
| Role | A life role such as student, teacher or athlete. It is a planning concept, not an access-control role. |
| Session token | An SPTM-signed JWT issued after sign-in and checked by AuthGuard on protected API calls. It expires after 24 hours and is distinct from Google ID and calendar OAuth tokens. |
| Single source of truth | The authoritative copy of planning data in the server database. Both clients refresh from it; caches and pending offline changes do not replace it. |
| Sub-mission | A focus area under the main mission, such as Health. |
| Subsystem | A cohesive group of responsibilities and classes with a defined interface, identified as SS-1–SS-16 in Table 3.2-1. |
| Suggestion | A system proposal the user must accept before it changes anything. |
| Synchronization record | A SyncRecord holding a stable external ID, acknowledged revision, local modification time, retry state and pending operation. An optional appointment link lets DELETE survive local removal. createAttempted and an encrypted initial payload distinguish never-sent creates from uncertain sends; Section 3.6 defines conditional writes and conflict resolution. |
| Transaction | A group of database operations committed together or rolled back together, preventing partially saved changes. External API calls are performed outside database transactions. |
| Vision Board | The screen showing vision, mission, values, roles and goals together. |
| Weekly compass | Covey's weekly plan: for each role, the key tasks of the week. |
| Weekly review | Weekly reflection on the past week followed by planning the next week. |
