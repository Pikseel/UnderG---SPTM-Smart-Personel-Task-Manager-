<!--
OWNER: Abdullah Sağlam
STATUS: to do (start after 3.2 is pushed)
-->

# Subsystem services

> **TODO (Abdullah)** – the services of each subsystem as operations, based on the facades of Section 3.2 (Figures 3.2-2 … 3.2-4).
>
> - One table per application subsystem (SS-5 … SS-15), or one table with a subsystem column: *Service (operation signature)* | *Description* | *Used by* | *Requirements*.
> - Start from the facade operations already in the class diagrams (MissionService, TaskService, PlanningService, AppointmentService, CalendarService, HabitService, ReviewService, NotificationService, InsightService, AccountService, SchedulerService) and complete them so that every Must requirement of the RAD is covered by at least one service.
> - Also list the two listener interfaces (TaskListener, AppointmentListener) and the two provider interfaces (CalendarProvider, NotificationChannel).
> - Optional: the REST endpoints of RestApi (SS-4), e.g. `GET /days/{date}`, `POST /tasks`.
> - Sections 3.1 and 3.2 are final: use the facade operations as they are. If an operation is really missing, add it here and say in one sentence that it extends the facade shown in Section 3.2.
