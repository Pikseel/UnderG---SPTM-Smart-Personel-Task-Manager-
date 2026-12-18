<!--
OWNER: Yunus Emre Manav
STATUS: complete (16 Dec); decision 2 of 18 Dec applied (19 Dec)
-->

## Boundary conditions

This section describes how SPTM starts, stops and reacts to errors. Figure 3.7-1 shows the life cycle of the server.

![Figure 3.7-1. State diagram – life cycle of the server](uml/sdd_state_server.png)

**Start-up of the server.** Docker Compose starts the database container and the backend container. The backend then performs these steps:

1. It checks that all required environment variables are present (Section 3.5). If one is missing, it stops with an error message instead of running without encryption or authentication.
2. It connects to the database. If the database is not ready yet, it tries again for up to one minute, then stops and is restarted by Docker.
3. It applies outstanding migrations (Section 3.4). If a migration fails, the backend stops, so that it never works with an unknown schema. The administrator corrects the migration or restores the last backup.
4. It calls `SchedulerService.start()`, which first applies all missed rollovers in date order (NFR-R2) and then starts the one-minute timer. If the rollover fails, the start-up continues and the rollover is repeated at the next tick.
5. It opens the HTTPS port. Requests are accepted only now, so a client normally does not see a day whose rollover is missing.

Reminders that became due while the server was down are handled by the first tick according to Table 3.7-1.

**Start-up of the clients.** Both clients open the Today screen. If there is no valid session token, the sign-in screen is shown first.

- *Web client:* loads the plan of the day from the server with one request.
- *Mobile client:* shows the cached plan immediately, sends the offline queue in order (NFR-R4) and then loads the current plan. The queue is sent first so that the loaded plan already contains the offline changes.

**Shutdown of the server.** A planned shutdown, for example for an update, starts when Docker sends the termination signal:

1. `SchedulerService.stop()` ends the timer, and no new connections are accepted.
2. Running requests and a running tick are completed. The grace period of the container is set to 30 seconds; after that, Docker ends the process and PostgreSQL rolls back open transactions.
3. The database connections are closed and the process ends.

Calendar changes and deletes that were not sent yet stay stored in their SyncRecord with the pending operation PUSH or DELETE and are sent at the first poll after the next start (FR-58).

**Shutdown of the clients.** A client can be closed at any time. Every change shown as saved is already stored on the server (NFR-R1) or, for offline work on the phone, shown as waiting in the offline queue. Only input that was not submitted can be lost; the web client warns the user before a page with unsaved input is closed.

**Error behaviour.** Three rules apply to all errors: a failed operation leaves no partial change in the database, the user is never told that a change is saved when it is not, and the failure of an external service does not stop the planning functions. Table 3.7-1 lists the individual cases.

Table 3.7-1. Error conditions and behaviour

| Error | Detected by | Behaviour |
|---|---|---|
| No network, or the server cannot be reached | ApiClient (time-out) | Web: error message, the input stays in the form. Mobile: the change is stored in the offline queue and the screen shows that it is not synchronized yet (NFR-R4). |
| Answer lost after the change was stored | ApiClient (time-out) | The client sends the request again; identifiers and `updatedAt` prevent a double effect (Section 3.6). |
| Invalid or corrupt input | RestApi | Status 400 with the fields concerned; no facade is called and nothing is stored. |
| Session token expired | AuthGuard | Status 401; the client signs in again. Form input and the offline queue are kept. |
| Change based on an old version | Storage (`updatedAt` check) | Status 409; the client reloads the object and informs the user. |
| Database not reachable during operation | Storage | The transaction is rolled back and the request is answered with status 503. The backend keeps running and reconnects; ticks are repeated every minute. |
| Error during the rollover | DayRolloverControl | Rollback of the day concerned; days already processed stay valid. Repeated at the next tick (NFR-R2). |
| External calendar unreachable or request limit reached | CalendarProvider adapter | The SyncRecord keeps its pending operation (PUSH or DELETE) and `retryCount` is increased; the user sees "will sync later". The operation is retried at every poll until it succeeds (FR-58). Local changes remain saved while delivery waits; newer conflicting remote changes follow the resolution and notification rules of Section 3.6. Uncertain creates retain their identity and encrypted initial payload across restart. |
| Calendar access expired or revoked | CalendarProvider adapter | An expired access token is renewed with the refresh token. If the refresh token is revoked, polling of this account stops and the user is asked to connect it again; appointments are kept. |
| Notification service fails | NotificationChannel | The reminder is tried again at the next ticks, for at most 30 minutes after its time; older reminders are marked as sent without being sent. A device token reported as invalid is deleted from DeviceRegistration. |
| Encrypted value cannot be decrypted | Storage | The text is shown as unavailable and the error is logged; the damaged value is not overwritten. The other data stays usable. |
| Unexpected program error | RestApi, Docker | The request is answered with status 500 and rolled back. If the process crashes, Docker restarts it and the normal start-up follows. |
| Loss of the server or its disk | Administrator | Set-up of a new server from the repository and restoration of the last weekly backup; changes since that backup are lost (NFR-R3). |
