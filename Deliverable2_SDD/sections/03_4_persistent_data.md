<!--
OWNER: Yusuf Eren Nalbant
STATUS: to do
-->

## Persistent data management

> **TODO (Yusuf)** – what is stored, where and how.
>
> - **Persistent objects**: list which entity objects of the RAD object model are persistent (almost all) and which are not (e.g. Suggestion may be temporary; the local cache on the phone).
> - **Database choice and rationale**: PostgreSQL (relational data with many associations, transactions for the day rollover NFR-R1/NFR-R2, free licence). Mention why not a document store such as Firestore.
> - **Data schema**: a UML class diagram or table list of the main tables derived from the RAD domain model (`uml/sdd_data_schema.puml`, Figure 3.4-1). Show key mappings: DailyTaskEntry as a table with (dailyPlanId, taskId, priorityClass, rank, carriedOver); sub-missions/subtasks as self-references; RecurrenceRule; SyncRecord (externalEventId, lastSyncedAt). Every table has an `ownerId`.
> - **Encapsulation**: only the Storage subsystem (SS-16) talks to the database, through repository classes (e.g. TaskRepository) and the Prisma ORM.
> - **Other storage**: encrypted fields (calendar tokens, mission and note texts – NFR-L2, NFR-L5), weekly backup (NFR-R3), offline queue on the mobile client (NFR-R4), data export format for FR-77.
