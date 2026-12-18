<!--
OWNER: Yusuf Eren Nalbant
STATUS: complete (16 Dec)
-->

## Hardware/software mapping

SPTM runs on four kinds of nodes: the user's PC with a web browser, the user's Android phone, one cloud server operated by the team, and the external services of Google (and optionally Microsoft). Figure 3.3-1 shows the nodes, the artifacts deployed on them and the communication paths with their protocols.

![Figure 3.3-1. UML deployment diagram of SPTM](uml/sdd_deployment.png)

**User's PC.** The web client is a static JavaScript bundle (`sptm-web`) built from the React code. It is downloaded from the server over HTTPS and runs in the browser, so nothing has to be installed (NFR-PK1). Desktop use is covered by this client; there is no native desktop application (NFR-I2).

**Android phone.** The mobile client is an Android package (`sptm-mobile.apk`) built with React Native and Expo. It is installed directly on the phone for the demonstration (NFR-PK2). The app keeps a local cache of recently loaded data and the offline queue (Section 3.4) in its private storage on the phone.

**Cloud server.** One Linux virtual machine runs Docker Engine with two containers that are started together from one Docker Compose file:

- the **backend container** (Node.js 22 LTS) runs a single Node.js process with the Express application `sptm-backend`. This process contains the REST API, all application subsystems SS-5 … SS-15 and the repositories of the Storage subsystem with the Prisma Client. The same process serves the files of `sptm-web`, so only one public HTTPS port (443) is open;
- the **database container** (PostgreSQL 16) holds the `sptm` database. Its port is reachable only from the backend container through the internal Docker network and is not published to the Internet. The data is kept in a Docker volume, so it survives a restart or an update of the container. The weekly backup (Section 3.4) is created from this container.

**External services.** Google Identity (Google Sign-In) identifies the owner, the Google Calendar API provides the external calendar, and Firebase Cloud Messaging (FCM) delivers notifications. Microsoft Graph is used only if Outlook support (FR-53) is implemented, which is why it is drawn with a dashed path. Each external service is reached from exactly one subsystem (Section 3.1).

Table 3.3-1 assigns every subsystem of Table 3.2-1 to a node and a process.

Table 3.3-1. Mapping of subsystems to nodes and processes

| Subsystem | Node | Execution environment / process | Artifact |
|---|---|---|---|
| SS-1 WebClient | User's PC | Web browser (JavaScript) | sptm-web |
| SS-2 MobileClient | Android phone | React Native / Expo app process | sptm-mobile.apk |
| SS-3 ClientCore | User's PC and Android phone | Bundled into both client artifacts; runs in the client process | sptm-web, sptm-mobile.apk |
| SS-4 RestApi | Cloud server | Backend container, Node.js process (Express) | sptm-backend |
| SS-5 MissionManagement … SS-14 AccountSettings | Cloud server | Backend container, same Node.js process | sptm-backend |
| SS-15 Scheduler | Cloud server | Backend container, same Node.js process (timer, one tick per minute) | sptm-backend |
| SS-16 Storage | Cloud server | Repositories and Prisma Client in the Node.js process; PostgreSQL server process in the database container | sptm-backend, sptm database |

All backend subsystems run in **one process**. Calls between subsystems are therefore ordinary method calls on the facades, not network calls, which keeps the backend simple to build, test and deploy (DG-7, DG-8). The Scheduler runs inside this process, so exactly one instance of it exists and every time trigger (day rollover, reminders, calendar polling) fires once, also when no client is open (NFR-R2).

**Communication paths.**

- *Client to server:* HTTPS with a REST interface and JSON bodies (NFR-IF5, NFR-L2). Every request carries the session token of the owner (Section 3.5).
- *Client to Google Identity:* the client signs in with Google (OpenID Connect over HTTPS) and sends the Google ID token to the backend, which verifies it with Google's public keys. When a calendar is connected, the client obtains an authorization code from Google's consent screen and passes it to `CalendarService.connectAccount()`; the backend exchanges it for tokens (OAuth 2.0).
- *Server to Google Calendar API:* HTTPS/REST with OAuth 2.0 access tokens, only the calendar scopes that are needed (NFR-IF1, NFR-L3).
- *Server to FCM and FCM to the clients:* the Notification subsystem sends messages to FCM over HTTPS (FCM HTTP v1 API). FCM delivers them as push notifications to the phone and, through the Web Push standard, as browser notifications (NFR-IF4). Both NotificationChannel implementations of Figure 3.2-4 (FcmChannel, WebPushChannel) therefore use FCM, and no further push service is needed.
- *Backend container to database container:* PostgreSQL protocol over the internal Docker network.

**Off-the-shelf components.** Table 3.3-2 lists the off-the-shelf components, why each was chosen and its licence. All libraries have permissive licences that are compatible with an academic project (NFR-L4), and none of the services costs money at the scale of one user (DG-8).

Table 3.3-2. Off-the-shelf components

| Component | Used in | Reason for the choice | Licence / terms |
|---|---|---|---|
| React | SS-1 WebClient | Component-based UI for the many screens of the RAD; widely known by the team; large ecosystem. | MIT |
| React Native with Expo | SS-2 MobileClient | One JavaScript code base for the Android app; shares data models and the API client (ClientCore) with the web client; Expo builds an installable APK without a separate native project. | MIT |
| Node.js | Backend runtime | Same language as the clients, so models and validation can be shared; good support for timers and HTTPS calls to external APIs. | MIT |
| Express | SS-4 RestApi | Small, well-documented HTTP framework for the REST endpoints and for serving the web bundle. | MIT |
| PostgreSQL | SS-16 Storage | Relational database with transactions and foreign keys, needed for the many associations of the object model and for the day rollover (Section 3.4). | PostgreSQL Licence (BSD-like) |
| Prisma ORM | SS-16 Storage | Generated database client, one schema file and versioned migrations kept in the repository; repositories stay short. | Apache 2.0 |
| Docker Engine and Docker Compose | Cloud server | The whole backend starts with one command on any Linux server; the same setup is used on the team's computers and on the server (NFR-PK3). | Apache 2.0 |
| Google Sign-In (Google Identity) | SS-14 AccountSettings | No passwords stored by SPTM; the user already has a Google account for Google Calendar. | Free service, Google APIs Terms of Service |
| Google Calendar API | SS-9 CalendarIntegration | Required by FR-52 and NFR-IF1; supports incremental synchronization. | Free within the request quota, Google APIs Terms of Service |
| Firebase Cloud Messaging | SS-12 Notification | One service for Android push notifications and browser notifications (NFR-IF4). | Free service, Firebase terms |
| Microsoft Graph (optional) | SS-9 CalendarIntegration | Only if Outlook support (FR-53, Could) is implemented (NFR-IF1). | Free, Microsoft APIs Terms of Use |

**Issues introduced by multiple nodes.**

- *Network failure between client and server.* A change is shown as saved only after the server has confirmed it (NFR-R1). If the server cannot be reached, the web client shows an error and keeps the user's input in the form; the mobile client stores the change in its offline queue and sends it when the connection returns (NFR-R4). The detailed error behaviour is given in Section 3.7.
- *Latency.* To open the Daily Task List within 3 seconds (NFR-P1, DG-4), one request (`GET /days/{date}`) returns the whole plan of a date with its entries, tasks, appointments and daily note, instead of one request per object. The mobile client first shows the cached copy and then replaces it with the server's answer.
- *Consistency between web and mobile (DG-2, FR-76, NFR-P3).* The server is the single source of truth; the clients keep no data that the server does not have, except the offline queue. A client reloads the data of the open screen when the screen is opened, when the app returns to the foreground and when the user refreshes. Every changed row carries an `updatedAt` time stamp; if a client sends a change based on an older version, the server rejects it and the client reloads, so an older copy never overwrites a newer one.
- *Time zones.* The server, the phone and the PC can have different clocks and time zones. All points in time are stored in UTC, and the day rollover and the reminder times are calculated in the time zone stored for the owner (User.timeZone), not in the time zone of the server.
- *Single server.* The cloud server is a single point of failure. For a single-user application this is accepted to keep cost and setup low (DG-8). Docker restarts the containers automatically after a crash or a reboot, missed rollovers are applied at start-up (NFR-R2, Section 3.7), and the weekly backup is stored outside the server (Section 3.4).
- *Limits of the Google APIs.* The Google Calendar API limits the number of requests per user and per project. SPTM polls each connected calendar every 5 minutes and when the user refreshes the calendar. In the worst case a change waits 5 minutes for the next poll and up to 1 minute for the next Scheduler tick, plus a few seconds of API and processing time, so it appears after about 6 minutes, well within the 15 minutes of NFR-P4 (Section 3.6). One poll every 5 minutes is 288 requests per account and day, far below the request limits of the provider. Each poll uses incremental synchronization (a sync token stored per calendar account), so it transfers only the events changed since the last one. If Google answers with a rate-limit error or is unreachable, the SyncRecord keeps its pending operation (PUSH or DELETE) and the operation is retried at every poll until it succeeds (FR-58, Section 3.7). Access tokens expire after a short time and are renewed with the stored refresh token; if the refresh token is revoked, the user is asked to connect the calendar again.
- *Hosting choice and cost (DG-8).* The backend needs only a small Linux virtual machine (1–2 virtual CPUs, 2 GB memory) with Docker, a domain name and a free TLS certificate for HTTPS. The team chooses the provider (for example a student credit offer of a cloud provider); the design does not depend on a provider-specific service, so the server can be moved by copying the Compose file and restoring a backup.
