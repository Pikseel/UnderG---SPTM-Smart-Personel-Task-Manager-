<!--
OWNER: Abdullah Sağlam (consolidates; every owner sends their rows)
STATUS: complete; final design decisions applied (18 Dec); final integration and team sign-off pending
-->

# Traceability

This section traces the 83 functional and 33 non-functional requirements of the RAD to the proposed design, and all eight design goals to the sections that address them. Requirement identifiers and priorities retain the RAD baseline. Modules A–G are the RAD functional groups; late-numbered FR-78–FR-83 remain with their original modules. A mapping records design responsibility, not a claim that software is implemented or acceptance tests have passed.

Table 6-1 uses subsystem identifiers from Table 3.2-1; their exact names are repeated in Table 6-4. Boundary classes come from RAD Table 19, application classes from Figures 3.2-2–3.2-4 and repositories from Section 3.4. All user operations additionally pass through SS-3 ClientCore (ApiClient), SS-4 RestApi (route handlers, AuthGuard) and, for persistent changes, SS-16 Storage repositories. These common dependencies are not repeated in every row. Section 4 supplies the complete operation contracts, including explicit facade extensions.

**Functional requirements.**

Table 6-1. Functional requirements to subsystems and classes, grouped by RAD module

| Requirement | Module | Subsystems | Responsible classes | Design sections |
|---|---|---|---|---|
| FR-1 | A | SS-5 | MissionService, MissionControl, Vision | 3.2, 3.4, 4 |
| FR-2 | A | SS-5 | MissionService, MissionControl, Value, Vision | 3.2, 4 |
| FR-3 | A | SS-1, SS-2, SS-5 | MissionWizard, MissionService, MissionControl | 3.2, 4 |
| FR-4 | A | SS-5 | MissionService, MissionControl, Mission | 3.2, 4 |
| FR-5 | A | SS-5, SS-16 | MissionService, MissionVersion, MissionRepository | 3.2, 3.4, 4 |
| FR-6 | A | SS-5 | MissionService, MissionVersion | 3.2, 4 |
| FR-7 | A | SS-5 | MissionService, MissionControl, Mission | 3.2, 4 |
| FR-8 | A | SS-5 | MissionService, MissionControl, Role | 3.2, 4 |
| FR-9 | A | SS-5 | MissionService, MissionControl, Goal, Mission, Role | 3.2, 4 |
| FR-10 | A | SS-5 | MissionService, Goal | 3.2, 3.4, 4 |
| FR-11 | A | SS-1, SS-2, SS-5 | VisionBoardView, MissionService, Vision, Value, Mission, Role, Goal | 3.2, 4 |
| FR-12 | A | SS-1, SS-2, SS-5, SS-6, SS-7 | TaskForm, TaskListView, DailyPlanView, MissionService, Mission | 3.2, 4 |
| FR-13 | A | SS-5, SS-6, SS-13 | MissionService, MissionControl, TaskService, Goal, Mission, ReportControl | 3.2, 3.4, 4 |
| FR-14 | A | SS-5 | MissionService.completeGoal, MissionService.reopenGoal, MissionControl, Goal | 3.2, 3.4, 4 |
| FR-82 | A | SS-5, SS-16 | MissionService.completeGoal, MissionService.reopenGoal, Goal.completedOn, Goal.archivedOn, MissionRepository | 3.2, 3.4, 4 |
| FR-15 | B | SS-1, SS-2, SS-6 | CaptureView, TaskService, InboxControl, InboxItem | 3.2, 4 |
| FR-16 | B | SS-2, SS-6 | CaptureView, SpeechGateway, TaskService, InboxItem | 3.2, 4 |
| FR-17 | B | SS-4, SS-6, SS-7, SS-8, SS-16 | Route handlers, TaskService, InboxControl, InboxItem, PlanningService, AppointmentService, repositories | 3.2, 3.4, 4 |
| FR-18 | B | SS-6 | TaskService, TaskControl, Task | 3.2, 4 |
| FR-19 | B | SS-5, SS-6 | MissionService, TaskService, TaskControl, Task, Mission | 3.2, 3.4, 4 |
| FR-20 | B | SS-5, SS-6 | MissionService, TaskControl, Task, Goal, Mission | 3.2, 3.4, 4 |
| FR-21 | B | SS-6 | TaskService, TaskControl, Task | 3.2, 3.4, 4 |
| FR-22 | B | SS-6 | TaskService, TaskControl, ChecklistItem | 3.2, 4 |
| FR-23 | B | SS-3, SS-6 | ApiClient, TaskService, TaskControl, TaskListener, Task | 3.2, 3.3, 3.6, 4 |
| FR-24 | B | SS-6 | TaskService, TaskControl, Context, Task | 3.2, 4 |
| FR-79 | B | SS-6 | TaskService, TaskControl, Task | 3.2, 3.4, 4 |
| FR-25 | B | SS-6 | TaskService, TaskControl, Task | 3.2, 4 |
| FR-26 | B | SS-1, SS-2, SS-6 | TaskListView, QuadrantView, TaskService, Task | 3.2, 4 |
| FR-27 | B | SS-6 | TaskService, TaskControl, Task, Context | 3.2, 4 |
| FR-28 | B | SS-6 | TaskService, TaskControl, Task | 3.2, 3.4, 4 |
| FR-29 | B | SS-6 | TaskService, TaskControl, Task, TaskListener | 3.2, 4 |
| FR-30 | B | SS-6, SS-7 | TaskService, TaskControl, Task, DailyPlan, DailyTaskEntry | 3.2, 3.4, 3.6, 4 |
| FR-31 | B | SS-6, SS-7 | TaskService, TaskControl, Task, DayRolloverControl | 3.2, 3.6, 4 |
| FR-32 | B | SS-6 | TaskService, TaskControl, TaskNote | 3.2, 3.4, 4 |
| FR-33 | B | SS-6 | TaskService, TaskControl, TimeEntry | 3.2, 3.4, 4 |
| FR-34 | B | SS-6 | TaskService, TaskControl, Task | 3.2, 3.4, 4 |
| FR-78 | B | SS-6, SS-16 | TaskService, TaskControl, Task, TaskRepository | 3.2, 3.4, 4 |
| FR-35 | B | SS-1, SS-2, SS-6, SS-16 | TaskForm, TaskService, TaskControl, Task, TaskRepository | 3.2, 3.4, 4 |
| FR-36 | C | SS-1, SS-2, SS-4, SS-7, SS-8 | DailyPlanView, CalendarView, route handlers, PlanningService, AppointmentService | 3.2, 3.3, 4 |
| FR-37 | C | SS-15, SS-7, SS-6, SS-16 | SchedulerService, ClockGateway, PlanningService, DayRolloverControl, TaskService, DailyPlan, DailyTaskEntry, DailyPlanRepository | 3.4, 3.6, 3.7, 4 |
| FR-38 | C | SS-6, SS-7 | TaskService, PlanningService, DailyPlan, DailyTaskEntry | 3.2, 3.6, 4 |
| FR-39 | C | SS-7 | PlanningService, PrioritizationControl, DailyTaskEntry | 3.2, 4 |
| FR-40 | C | SS-7 | PlanningService, PrioritizationControl, DailyTaskEntry | 3.2, 4 |
| FR-41 | C | SS-7 | PlanningService, PrioritizationControl, DailyPlan, DailyTaskEntry | 3.2, 4 |
| FR-42 | C | SS-1, SS-2, SS-7, SS-13 | DailyPlanView, PlanningService, PrioritizationControl, SuggestionControl, Suggestion | 3.2, 4 |
| FR-43 | C | SS-7, SS-13 | InsightService, SuggestionControl, Suggestion, DailyTaskEntry, Task | 3.2, 4 |
| FR-44 | C | SS-1, SS-2, SS-6, SS-7 | DailyPlanView, PlanningService, TaskService, DailyTaskEntry, Task | 4 |
| FR-45 | C | SS-7 | PlanningService, DailyPlan, DailyNote | 3.2, 3.4, 4 |
| FR-46 | C | SS-7, SS-8 | PlanningService, AppointmentService, DailyPlan, DailyTaskEntry, DailyNote, Appointment | 3.2, 3.4, 4 |
| FR-47 | D | SS-8 | AppointmentService, AppointmentControl, Appointment, Mission | 3.2, 4 |
| FR-83 | D | SS-1, SS-2, SS-8, SS-9, SS-12 | AppointmentForm, AppointmentService, AppointmentListener, CalendarSyncControl, ReminderControl | 3.2, 4 |
| FR-48 | D | SS-8 | AppointmentService, AppointmentControl, RecurrenceRule, Appointment | 3.2, 4 |
| FR-49 | D | SS-8 | AppointmentService, AppointmentControl, AppointmentNote | 3.2, 3.4, 4 |
| FR-50 | D | SS-1, SS-2, SS-6, SS-8 | AppointmentForm, TaskService, TaskControl, Task, Appointment, AppointmentNote | 3.2, 4 |
| FR-51 | D | SS-1, SS-2, SS-8 | CalendarView, AppointmentService, Appointment | 3.2, 4 |
| FR-52 | D | SS-9, SS-8 | CalendarService, CalendarSyncControl, CalendarProvider, GoogleCalendarAdapter, CalendarAccount, AppointmentService | 3.2, 3.3, 3.5, 4 |
| FR-53 | D | SS-9, SS-8 | CalendarService, CalendarProvider, OutlookCalendarAdapter, AppointmentService; conditional device adapter behind CalendarProvider | 3.2, 3.3, 4 |
| FR-54 | D | SS-8, SS-9, SS-16 | AppointmentListener, CalendarSyncControl, CalendarProvider, SyncRecord.pendingOperation, SyncRecord.createAttempted, nullable appointmentId and stable externalEventId | 3.2, 3.4, 3.6, 4 |
| FR-55 | D | SS-15, SS-9, SS-8 | ClockGateway, CalendarService, CalendarSyncControl, CalendarProvider, AppointmentService | 3.2, 3.6, 4 |
| FR-56 | D | SS-8, SS-9 | AppointmentService, Appointment, CalendarAccount, CalendarView | 3.2, 4 |
| FR-57 | D | SS-9, SS-8 | CalendarSyncControl, CalendarProvider.readEvent, CalendarProvider.updateEvent, CalendarProvider.deleteEvent, SyncRecord.externalRevision, SyncRecord.pendingModifiedAt, AppointmentService | 3.4, 3.6, 3.7, 4 |
| FR-58 | D | SS-9, SS-8, SS-16 | CalendarSyncControl, CalendarProvider, SyncRecord.pendingOperation, SyncRecord.retryCount, SyncRecord.createAttempted, SyncRecord.createPayloadEnc, AppointmentListener, CalendarAccountRepository | 3.4, 3.6, 3.7, 4 |
| FR-59 | E | SS-10 | HabitService, HabitControl, Habit | 3.2, 4 |
| FR-60 | E | SS-1, SS-2, SS-10 | HabitTrackerView, HabitService, HabitControl, Habit, HabitCheck | 3.2, 4 |
| FR-61 | E | SS-10 | HabitService, HabitControl, HabitCheck | 3.2, 4 |
| FR-62 | E | SS-10 | HabitService, HabitControl, HabitCheck | 3.2, 3.4, 4 |
| FR-63 | E | SS-15, SS-12, SS-10 | ClockGateway, NotificationService, ReminderControl, NotificationChannel, Reminder, HabitCheck | 3.6, 3.7, 4 |
| FR-64 | F | SS-11, SS-5 | ReviewService, WeeklyReviewControl, WeeklyPlan, KeyTask, Role | 3.2, 3.4, 4 |
| FR-65 | F | SS-11, SS-7 | ReviewService, WeeklyReviewControl, PlanningService, KeyTask, DailyTaskEntry | 3.2, 3.4, 4 |
| FR-66 | F | SS-15, SS-12, SS-14 | ClockGateway, NotificationService, ReminderControl, NotificationChannel, Reminder, Settings | 3.6, 3.7, 4 |
| FR-67 | F | SS-11, SS-6, SS-7, SS-10 | ReviewService, WeeklyReviewControl, Task, DailyTaskEntry, HabitCheck, TimeEntry | 3.2, 3.4, 4 |
| FR-68 | F | SS-11 | ReviewService, WeeklyReviewControl, WeeklyReview | 3.2, 3.4, 4 |
| FR-69 | F | SS-1, SS-2, SS-5 | WeeklyReviewView, MissionService, Mission | 4 |
| FR-70 | F | SS-11, SS-13 | ReviewService, InsightService, SuggestionControl, Suggestion | 3.2, 4 |
| FR-71 | F | SS-11 | ReviewService, WeeklyReviewControl, WeeklyPlan, WeeklyReview | 3.2, 3.4, 4 |
| FR-72 | G | SS-15, SS-12, SS-14 | ClockGateway, NotificationService, ReminderControl, NotificationChannel, Reminder, Settings | 3.6, 3.7, 4 |
| FR-73 | G | SS-15, SS-12, SS-6 | ClockGateway, NotificationService, ReminderControl, NotificationChannel, Reminder, TaskListener | 3.6, 3.7, 4 |
| FR-80 | G | SS-15, SS-12, SS-8 | ClockGateway, NotificationService, ReminderControl, NotificationChannel, Reminder, AppointmentListener | 3.6, 3.7, 4 |
| FR-74 | G | SS-1, SS-2, SS-13 | ReportView, InsightService, ReportControl, Task, Goal, TimeEntry | 3.2, 3.4, 4 |
| FR-75 | G | SS-14, SS-12 | AccountService, Settings, NotificationService, ReminderControl | 3.2, 4 |
| FR-76 | G | SS-1, SS-2, SS-3, SS-4, SS-16 | Boundary views, ApiClient, AuthGuard, route handlers, repositories | 3.3, 3.6, 4 |
| FR-77 | G | SS-14, SS-16 | AccountService, User, repositories | 3.4, 3.5, 4 |
| FR-81 | G | SS-14, SS-16 | AccountService, User, repositories | 3.4, 3.5, 4 |

**Non-functional requirements.**

Table 6-2 includes cross-cutting and process requirements. Each row explicitly names at least one affected subsystem and an existing class or interface, as required by the assignment. For process and deployment requirements, these are representative affected classes; the accompanying artifact and review evidence establish the process obligation, not a fictitious runtime operation. Where a requirement is conditional, the mapping identifies the extension point without claiming that the optional feature exists.

Table 6-2. Non-functional requirements to design goals, subsystems, classes and verification evidence

| Requirement | Design goals | Subsystems / classes or artifact | Design sections and verification |
|---|---|---|---|
| NFR-U1 | DG-3 | SS-1 WebClient, SS-2 MobileClient, SS-6 TaskManagement; CaptureView, TaskService | 3.2, 4: capture field on each main screen; verify capture in at most two interactions. |
| NFR-U2 | DG-3 | SS-1 WebClient, SS-2 MobileClient, SS-5 MissionManagement, SS-7 DailyPlanning; MissionWizard, DailyPlanView, MissionService, PlanningService | 2, 4: guided draft and manual first-day priorities; first-time-user evaluation remains required. |
| NFR-U3 | DG-3 | SS-14 AccountSettings, SS-13 Insight, SS-12 Notification; AccountService, Settings, SuggestionControl, ReminderControl | 1.2, 4: optional suggestions and habit reminders default off; check initial settings and feature gates. |
| NFR-U4 | DG-3 | SS-1 WebClient, SS-2 MobileClient; CaptureView, TaskForm, DailyPlanView, SettingsView | 4: client responsibility; verify text labels, screen-reader operation and text/background contrast of at least 4.5:1 during UI implementation. |
| NFR-U5 | DG-3 | SS-1 WebClient, SS-2 MobileClient, SS-3 ClientCore, SS-4 RestApi, SS-16 Storage; boundary views, ApiClient, repositories | 3.3, 4: preserve Unicode through forms, JSON and database; round-trip Turkish and English text during implementation. |
| NFR-U6 | DG-3 | SS-1 WebClient, SS-2 MobileClient, SS-3 ClientCore; boundary views, ApiClient | 3.1–3.3, 4: web and Android clients; validate desktop and phone layouts. |
| NFR-R1 | DG-1 | SS-3 ClientCore, SS-4 RestApi, SS-16 Storage; ApiClient, repositories | 3.4, 3.6, 3.7, 4: acknowledge only after commit; offline changes remain visibly pending. |
| NFR-R2 | DG-1 | SS-15 Scheduler, SS-7 DailyPlanning, SS-6 TaskManagement, SS-16 Storage; SchedulerService, ClockGateway, PlanningService, DayRolloverControl, TaskService, DailyPlanRepository | 3.4, 3.6, 3.7, 4: date-ordered catch-up and idempotent per-day transactions; test missed days and interruption. |
| NFR-R3 | DG-1, DG-8 | SS-16 Storage; UserRepository, TaskRepository, DailyPlanRepository as affected persistence classes; host backup job | 3.4, 3.7: weekly encrypted off-server dumps, four retained copies; the backup is infrastructure, not a method on these classes; deployment must provide a successful backup/restore exercise. |
| NFR-R4 | DG-1, DG-2 | SS-2 MobileClient, SS-3 ClientCore; ApiClient, LocalCache | 3.4, 3.6, 3.7, 4: optional persistent queue, ordered replay, duplicate/version checks and conflict feedback. |
| NFR-P1 | DG-4 | SS-3 ClientCore, SS-4 RestApi, SS-7 DailyPlanning, SS-8 AppointmentManagement, SS-16 Storage; ApiClient, LocalCache, PlanningService, AppointmentService, repositories | 3.3, 3.4, 4: one composed day response and indexes; benchmark 200 entries within 3 seconds on a representative phone. |
| NFR-P2 | DG-4 | SS-2 MobileClient, SS-6 TaskManagement; SpeechGateway, CaptureView, TaskService | 4: optional device speech capture; measure recognized-text display within 5 seconds after speech ends if included. |
| NFR-P3 | DG-2 | SS-3 ClientCore, SS-4 RestApi, SS-16 Storage; ApiClient, route handlers, repositories | 3.3, 3.6, 4: server source of truth; verify another client's refresh sees committed changes. |
| NFR-P4 | DG-4 | SS-15 Scheduler, SS-9 CalendarIntegration, SS-8 AppointmentManagement; ClockGateway, CalendarService, CalendarSyncControl, AppointmentService | 3.3, 3.6, 4: 5-minute polling and refresh-triggered polling. The healthy-provider design budget is at most 5 minutes of poll wait plus 1 minute of Scheduler tick delay and a few seconds of API/processing, within the 15-minute target. Verify actual end-to-end latency and outage behaviour during implementation. |
| NFR-S1 | DG-5 | SS-9 CalendarIntegration; CalendarProvider, GoogleCalendarAdapter, OutlookCalendarAdapter | 3.2, 4: provider-independent planning and common adapter contract; check a provider can be added without modifying planning modules. |
| NFR-S2 | DG-7 | SS-7 DailyPlanning, SS-16 Storage; DayRolloverControl, PrioritizationControl, repository interfaces; team repository | 3.2, 3.4, 4: injectable repositories support automated core tests. Implementation must add and run rollover/ordering tests; this design does not supply application tests. |
| NFR-S3 | DG-7 | SS-7 DailyPlanning, SS-9 CalendarIntegration as representative affected subsystems; PlanningService, DayRolloverControl, CalendarSyncControl; PlantUML sources | 3.2, 3.3, 3.4, 3.6, 3.7: applies to all UML sources in Deliverable1_RAD/uml and Deliverable2_SDD/uml; version text sources beside rendered diagrams and review changes with code. |
| NFR-I1 | DG-2, DG-8 | SS-1 WebClient, SS-2 MobileClient, SS-3 ClientCore, SS-4 RestApi, SS-16 Storage; ApiClient, repositories | 3.1, 3.3: React web, React Native/Expo Android, shared Express backend and PostgreSQL. |
| NFR-I2 | DG-8 | SS-1 WebClient; DailyPlanView, TaskListView, CalendarView | 3.3: desktop access through the browser; no separate native desktop artifact. |
| NFR-I3 | DG-7 | SS-7 DailyPlanning, SS-9 CalendarIntegration as representative affected subsystems; DayRolloverControl, CalendarSyncControl; SDD/UML artifacts and team review records | CONTRIBUTING.md and this section: applies to all AI-assisted artifacts; team review and correction are required before submission; preparation and automated checks do not complete that human review. |
| NFR-IF1 | DG-5, DG-6 | SS-9 CalendarIntegration; CalendarService, CalendarProvider, GoogleCalendarAdapter, OutlookCalendarAdapter | 3.2, 3.3, 3.5, 4: Google Calendar API with OAuth 2.0; Microsoft Graph only if Outlook is included. |
| NFR-IF2 | DG-5 | SS-2 MobileClient, SS-9 CalendarIntegration; CalendarProvider and conditional platform adapter | 4: device-calendar support is optional and outside the selected Android/cloud-calendar baseline. If selected, use Android Calendar Provider or, for an added Apple client, EventKit; adapter/platform design remains conditional. |
| NFR-IF3 | DG-3 | SS-2 MobileClient, SS-6 TaskManagement; SpeechGateway, CaptureView, TaskService | 3.2, 4: optional capture uses device speech recognition, not a new cloud speech service. |
| NFR-IF4 | DG-5 | SS-1 WebClient, SS-2 MobileClient, SS-12 Notification; NotificationService, NotificationChannel, FcmChannel, WebPushChannel, DeviceRegistration | 3.2, 3.3, 4: register mobile/browser destinations and test notification permissions and delivery on both clients. |
| NFR-IF5 | DG-6 | SS-3 ClientCore, SS-4 RestApi; ApiClient, AuthGuard, route handlers | 3.3, 3.5, 4: HTTPS/JSON interface and documented facade contracts; concrete endpoint documentation accompanies implementation. |
| NFR-PK1 | DG-3, DG-8 | SS-1 WebClient; DailyPlanView, VisionBoardView; React web artifact | 3.3: no installation; verify the latest two versions of Chrome, Firefox, Safari and Edge at release. |
| NFR-PK2 | DG-8 | SS-2 MobileClient; CaptureView, DailyPlanView; React Native/Expo Android package | 3.3: install the APK on the demonstration phone; store publication is unnecessary. |
| NFR-PK3 | DG-8 | SS-4 RestApi, SS-16 Storage; AuthGuard, TaskRepository, DailyPlanRepository; backend/web artifacts, Docker Compose and deployment instructions | 3.3, 3.4, 3.7: document build/start, migrations, configuration and restore with the implementation. The SDD document-build script is not an application deployment script. |
| NFR-L1 | DG-6 | SS-14 AccountSettings, SS-16 Storage; AccountService, User, repositories | 3.4, 3.5, 4: service-purpose data use, export, confirmed deletion and bounded backup retention; verify privacy behaviour without asserting legal certification. |
| NFR-L2 | DG-6 | SS-3 ClientCore, SS-4 RestApi, SS-16 Storage; ApiClient, AuthGuard, CalendarAccountRepository | 3.3, 3.4, 3.5, 4: HTTPS and protected calendar credentials; verify ciphertext at rest and absence of secrets in client responses. |
| NFR-L3 | DG-5, DG-6 | SS-14 AccountSettings, SS-9 CalendarIntegration; AccountService, CalendarService, CalendarProvider | 3.3, 3.5, 4: separate identity/calendar consent, minimum necessary scopes and provider terms. |
| NFR-L4 | DG-8 | SS-1 WebClient, SS-2 MobileClient, SS-4 RestApi, SS-16 Storage as representative dependency users; DailyPlanView, AuthGuard, TaskRepository; component inventory | 3.3, Table 3.3-2: review licences and provider terms for dependencies across all subsystems and the versions actually shipped. This is a dependency/release check rather than a domain operation. |
| NFR-L5 | DG-6 | SS-16 Storage; MissionRepository and note-owning repositories | 3.4, 3.5: encrypt mission statements, versions and notes with AES-256-GCM, keeping the key outside the database. |

FR-77 and FR-81 retain their Could labels in the RAD baseline, but both are included in the first release by the team's 18 December decision because NFR-L1 (Must) depends on export and deletion. Their Section 4 contracts therefore form part of DG-6. Other optional feature mappings identify supported design paths, not a promise that every Could requirement will ship. Timing and recovery targets require measurement after implementation; provider outages and the notification crash window remain the documented limits of Sections 3.6 and 3.7.

**Design goals.**

Table 6-3. Design goals to architectural decisions

| Goal | Requirements driving the goal | Where it is addressed |
|---|---|---|
| DG-1 Reliability of planning data | NFR-R1, NFR-R2, FR-37 | Sections 3.4, 3.6, 3.7 and 4; SS-7 DailyPlanning, SS-15 Scheduler, SS-16 Storage; commit-before-success, unique entries, date-ordered catch-up and transactional rollover. |
| DG-2 Cross-device consistency | FR-76, NFR-P3 | Sections 2, 3.1, 3.3, 3.4, 3.6 and 4; SS-1 WebClient, SS-2 MobileClient, SS-3 ClientCore, SS-4 RestApi, SS-16 Storage; shared server data, refresh and stale-version rejection. |
| DG-3 Low-effort use | NFR-U1, NFR-U3, NFR-U6 | Sections 2, 3.2 and 4; SS-1 WebClient, SS-2 MobileClient, SS-6 TaskManagement, SS-14 AccountSettings; quick capture, device-appropriate screens and optional features disabled initially. |
| DG-4 Response time | NFR-P1, NFR-P4 | Sections 3.3, 3.4, 3.6 and 4; SS-3 ClientCore, SS-4 RestApi, SS-7 DailyPlanning, SS-8 AppointmentManagement, SS-9 CalendarIntegration, SS-15 Scheduler, SS-16 Storage; composed day response, cache, indexes and 5-minute polling with refresh-triggered synchronization. |
| DG-5 Modifiability of external integrations | NFR-S1, FR-53 | Sections 3.2, 3.3 and 4; SS-9 CalendarIntegration, SS-12 Notification; CalendarProvider and NotificationChannel adapters isolate external APIs. |
| DG-6 Security and privacy | NFR-L1, NFR-L2, NFR-L3, NFR-L5, FR-77, FR-81 | Sections 3.3–3.5 and 4; SS-3 ClientCore, SS-4 RestApi, SS-9 CalendarIntegration, SS-14 AccountSettings, SS-16 Storage; authentication, HTTPS, owner filtering, encrypted columns, scoped consent, export and deletion. |
| DG-7 Testability of the core logic | NFR-S2 | Sections 3.2, 3.4 and 4; SS-6 TaskManagement, SS-7 DailyPlanning, SS-16 Storage; separated controls, facade contracts and replaceable repositories. Unit tests are implementation deliverables. |
| DG-8 Low cost and simple deployment | NFR-PK3, NFR-L4 | Sections 1.2, 3.3, 3.4 and 3.7; SS-4 RestApi, SS-15 Scheduler, SS-16 Storage; one backend process, two containers, licence inventory and documented configuration/restore procedure. |

**Subsystem coverage.**

Table 6-4. Requirement coverage of all subsystems in Table 3.2-1

| Subsystem | Example requirements explicitly mapped above |
|---|---|
| SS-1 WebClient | FR-11, FR-26, FR-36, FR-76; NFR-U6, NFR-I2, NFR-PK1 |
| SS-2 MobileClient | FR-15, FR-16, FR-60, FR-76; NFR-U6, NFR-PK2 |
| SS-3 ClientCore | FR-23, FR-76; NFR-R1, NFR-R4, NFR-P3 |
| SS-4 RestApi | FR-17, FR-36, FR-76; NFR-IF5, NFR-L2 |
| SS-5 MissionManagement | FR-1–FR-14, FR-82 |
| SS-6 TaskManagement | FR-15–FR-35, FR-78, FR-79 |
| SS-7 DailyPlanning | FR-36–FR-46, FR-65; NFR-R2 |
| SS-8 AppointmentManagement | FR-47–FR-51, FR-83 |
| SS-9 CalendarIntegration | FR-52–FR-58; NFR-S1, NFR-IF1 |
| SS-10 HabitTracking | FR-59–FR-63 |
| SS-11 WeeklyReview | FR-64–FR-68, FR-70, FR-71 |
| SS-12 Notification | FR-63, FR-66, FR-72, FR-73, FR-80; NFR-IF4 |
| SS-13 Insight | FR-13, FR-43, FR-70, FR-74 |
| SS-14 AccountSettings | FR-75, FR-77, FR-81; NFR-L1 |
| SS-15 Scheduler | FR-37, FR-55, FR-63, FR-66, FR-72, FR-73, FR-80; NFR-R2, NFR-P4 |
| SS-16 Storage | FR-5, FR-17, FR-37, FR-76, FR-77, FR-81; NFR-R1, NFR-R3, NFR-L5 |

**Consolidation and review.** Tables 6-1–6-3 incorporate the supplied traceability rows for Yunus's Sections 3.5–3.7 and the team's final design decisions of 18 December. Every FR appears once in Table 6-1, every NFR once in Table 6-2, every DG once in Table 6-3 and every SS once in Table 6-4. Section 4 provides a service mapping for all 52 Must functional requirements.

The design uses 5-minute polling, revision-checked calendar writes, durable pending deletion and uncertain-create state, explicit goal completion/reopening, and Goal.completedOn separate from Goal.archivedOn. Rollover queries due deferrals independently of previous-day entries; historical browsing retains per-date membership/priorities without promising immutable task snapshots. The service and traceability contracts above reflect these decisions. Final integration checks that the data schema and control-flow sections use the same contracts. Design coverage does not establish runtime test results; implementation acceptance and team sign-off remain separate checks (NFR-I3).
