<!--
OWNER: Mehmet Akif Çavuş
STATUS: complete (13 Dec)
-->

## Subsystem decomposition

The subsystems were identified by grouping the analysis objects of the RAD (Table 19 of the RAD) by the use cases they realize. Objects that take part in the same use cases and share the same entity objects were placed in the same subsystem, which keeps cohesion high. Coupling was reduced with three rules:

1. **Facade per subsystem.** Every application subsystem offers its services through one facade class (e.g., TaskService). Other subsystems and the REST API call only the facade, never the internal control or entity classes [3].
2. **No cyclic dependencies.** Where two subsystems must react to each other, the lower one defines a listener interface and the higher one implements it (Observer pattern). For example, AppointmentManagement notifies CalendarSyncControl through AppointmentListener without knowing CalendarIntegration.
3. **External services behind interfaces.** Calendar providers are reached through the CalendarProvider interface with one adapter per provider (Adapter pattern), and notification channels through the NotificationChannel interface (DG-5, NFR-S1).

Table 3.2-1 lists the subsystems and their responsibilities. Figure 3.2-1 shows the subsystems in their layers and the dependencies between them.

Table 3.2-1. Subsystems and responsibilities

| ID | Subsystem | Layer | Responsibility | Main classes |
|---|---|---|---|---|
| SS-1 | WebClient | Interface | Screens for desktop browsers (Today, Inbox, Vision Board, Calendar, Habits, Review, Reports, Settings). | Boundary objects of RAD Table 19 |
| SS-2 | MobileClient | Interface | The same screens for Android phones; device notifications and optional voice capture. | Boundary objects, SpeechGateway |
| SS-3 | ClientCore | Interface | Shared data models, REST API client, session handling, local cache and offline queue. | ApiClient, LocalCache |
| SS-4 | RestApi | Interface | HTTPS endpoints; authentication check, input validation, mapping of requests to facades. | Route handlers, AuthGuard |
| SS-5 | MissionManagement | Application | Vision, values, mission with versions and sub-missions, roles, goals and goal progress. | MissionService, MissionControl |
| SS-6 | TaskManagement | Application | Inbox capture and processing, tasks with subtasks, checklist, contexts, notes, time entries; status and quadrant. | TaskService, InboxControl, TaskControl |
| SS-7 | DailyPlanning | Application | Daily Task Lists, A/B/C priority and rank, day rollover, daily notes, past days. | PlanningService, PrioritizationControl, DayRolloverControl |
| SS-8 | AppointmentManagement | Application | Appointments, recurrence, appointment notes and follow-up tasks. | AppointmentService, AppointmentControl |
| SS-9 | CalendarIntegration | Application | Connecting calendar accounts and two-way synchronization with external calendars. | CalendarService, CalendarSyncControl, CalendarProvider |
| SS-10 | HabitTracking | Application | Habits, daily checks, monthly grid and completion rates. | HabitService, HabitControl |
| SS-11 | WeeklyReview | Application | Weekly plan per role, weekly summary and retrospective. | ReviewService, WeeklyReviewControl |
| SS-12 | Notification | Application | Scheduling and sending reminders to registered devices. | NotificationService, ReminderControl, NotificationChannel |
| SS-13 | Insight | Application | Reports and optional suggestions (priority classes, next-week adjustments). | InsightService, ReportControl, SuggestionControl |
| SS-14 | AccountSettings | Application | Owner sign-in, settings, data export and deletion. | AccountService |
| SS-15 | Scheduler | Application | Time-based triggers: day change, due reminders, calendar polling (the Timer actor of the RAD). | SchedulerService, ClockGateway |
| SS-16 | Storage | Storage | Persistent storage of all entity objects through repositories; transactions. | Repositories, ORM (see Section 3.4) |

![Figure 3.2-1. Subsystems, layers and dependencies](uml/sdd_subsystems.png)

The application subsystems are shown in more detail as UML class diagrams. Each package corresponds to one subsystem and contains its facade, its control objects and the entity objects it owns. Only the operations of the facades are shown; the complete interfaces are listed in Section 4.

**Planning core (Figure 3.2-2).** MissionManagement, TaskManagement and DailyPlanning hold the central rules of SPTM. A Task always belongs to one Mission (FR-19), so TaskControl validates the mission through MissionService. The daily priority is stored on DailyTaskEntry, not on Task, because it is decided again every day (RAD, MTG-3). DayRolloverControl checks task status, archive state and deferral dates, reactivates due deferrals through TaskService in the shared transaction, and creates missing daily entries (Section 3.6). MissionService exposes explicit completeGoal and reopenGoal operations; reading progress never changes Goal.completedOn. These rules can be tested without the user interface (DG-7).

![Figure 3.2-2. Class diagram – planning core subsystems](uml/sdd_class_planning.png)

**Appointments and calendar integration (Figure 3.2-3).** AppointmentManagement does not depend on any calendar provider. When an appointment changes, AppointmentControl notifies its listeners; CalendarSyncControl implements AppointmentListener and pushes the change through the CalendarProvider interface. Changes from the external calendar are fetched by polling and applied through AppointmentService. SyncRecord retains the stable external ID, acknowledged revision, local modification time and pending operation for conflict detection and retries. Provider reads precede conditional updates/deletes; a failed revision check triggers a fresh comparison instead of overwriting a remote edit. The optional appointment link permits deletion to survive local row removal. Never-attempted creates can be cancelled locally; an uncertain create retains its ID and encrypted initial payload until its outcome is settled. Sections 3.4 and 3.6 specify these cases and conflict resolution (FR-54, FR-57, FR-58).

![Figure 3.2-3. Class diagram – appointment and calendar integration subsystems](uml/sdd_class_calendar.png)

**Supporting subsystems (Figure 3.2-4).** HabitTracking, WeeklyReview and Insight are independent of each other except that the weekly review asks Insight for suggestions. Notification sends messages through the NotificationChannel interface, with one implementation for Firebase Cloud Messaging (Android) and one for Web Push (browser). The Scheduler is the only place where time triggers start; ClockGateway checks every minute whether the date has changed or reminders are due.

![Figure 3.2-4. Class diagram – supporting subsystems](uml/sdd_class_support.png)
