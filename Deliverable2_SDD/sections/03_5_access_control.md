<!--
OWNER: Yunus Emre Manav
STATUS: to do
-->

## Access control and security

> **TODO (Yunus)** – the user model as an access matrix, and the security mechanisms.
>
> - **Actors**: Owner (the single user), Scheduler (internal system actor), External Calendar Service, unauthenticated visitor. There are no other roles (OI-1, RBAC out of scope).
> - **Access matrix** (Table 3.5-1): rows = actors, columns = the main objects (Mission, Task, DailyPlan, Appointment, CalendarAccount, Habit, WeeklyReview, Reminder, Settings, User data export) and the allowed operations in each cell (e.g. Owner: create/read/update/delete; Scheduler: rollover() on DailyPlan, dispatchDue() on Reminder; visitor: none).
> - **Authentication**: Google Sign-In (OAuth 2.0 / OpenID Connect) on web and mobile; the backend verifies the Google ID token and issues its own session token (JWT) with an expiry; every REST call is checked by the AuthGuard of RestApi (SS-4).
> - **Authorization**: every query is filtered by the owner's id, so one owner can never read another's data.
> - **Encryption and keys**: HTTPS everywhere (NFR-L2); calendar refresh tokens and mission/note texts encrypted at rest (NFR-L5); where the encryption key and the JWT secret are kept (environment variables on the server, not in the repository).
> - **Privacy**: minimum OAuth scopes (NFR-L3), export and deletion of all data (FR-77, FR-81, NFR-L1 KVKK/GDPR).
