<!--
OWNER: Yunus Emre Manav
STATUS: to do
-->

## Boundary conditions

> **TODO (Yunus)** – start-up, shutdown and error behaviour. (New administration use cases would belong to the RAD, not here.)
>
> - **Start-up**: server start (connect to the database, run migrations, start the Scheduler, apply missed rollovers in date order – NFR-R2); client start (restore the session, load today's plan, send the offline queue).
> - **Shutdown**: stop accepting requests, let running transactions finish, stop the Scheduler; on the client, nothing is lost because confirmed changes are already on the server (NFR-R1).
> - **Error behaviour** (a table is fine): network lost on the client, server unreachable, database error during rollover (transaction rollback, retry at the next tick), external calendar unreachable (keep change, retry – FR-58), notification service failure, expired Google token (ask the user to reconnect), corrupt input (validation error in RestApi).
> - Optionally one small UML state or activity diagram for the server life cycle (Figure 3.7-1).
