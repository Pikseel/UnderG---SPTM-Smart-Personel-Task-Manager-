<!--
OWNER: Yusuf Eren Nalbant
STATUS: to do
-->

## Hardware/software mapping

> **TODO (Yusuf)** – how the subsystems of Section 3.2 are assigned to hardware and off-the-shelf components.
>
> - **UML deployment diagram** (`uml/sdd_deployment.puml`, Figure 3.3-1). Nodes: user's PC with a web browser (WebClient), Android phone (MobileClient app), cloud server (Docker host) with the Node.js backend container and the PostgreSQL container, plus external nodes: Google Calendar API, Google Sign-In, Firebase Cloud Messaging. Show artifacts (e.g. `sptm-web` static files, `sptm-mobile.apk`, `sptm-backend` container) and the communication paths with protocols (HTTPS/REST, HTTPS/OAuth, FCM). Use node `<<device>>` / `<<executionEnvironment>>` stereotypes.
> - **Table 3.3-1**: subsystem (SS-1 … SS-16) → node / process.
> - **Off-the-shelf components** with the reason for each (and licence, NFR-L4): React, React Native (Expo), Node.js + Express, PostgreSQL, Prisma ORM, Docker, Firebase Cloud Messaging, Google Calendar API, Google Sign-In.
> - **Issues introduced by multiple nodes**: network failure between client and server (link to 3.7), latency, keeping web and mobile consistent (DG-2), hosting choice and cost (DG-8), API rate limits of Google.
> - Use the stack decided in the kickoff document; do not introduce new technologies without telling the team.
