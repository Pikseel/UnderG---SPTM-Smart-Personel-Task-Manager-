<!--
OWNER: Yunus Emre Manav
STATUS: complete (16 Dec)
-->

## Access control and security

SPTM has one human user, the **Owner**, and no roles; role-based access control is out of scope (OI-1). Access control therefore answers two questions: is the caller the Owner, and which operations may the system itself start without the Owner? This section realizes DG-6.

**Actors.**

- **Owner:** the signed-in user. The Owner works with all objects, but only through the facades behind the REST API.
- **Scheduler:** the internal actor for time-based work (SS-15, the Timer actor of the RAD). It runs inside the backend, cannot be called from outside and may only use the three operations shown in the matrix.
- **External Calendar Service:** has no access to SPTM. The backend polls it and applies the changes it finds, so it needs no credentials for SPTM.
- **Visitor:** anyone who is not signed in. A visitor can only load the static files of the web client and call `AccountService.signIn()`.

**Access matrix.** Tables 3.5-1 and 3.5-2 show the operations each actor may perform on the main objects. A dash means that access is denied, which is the default for everything that is not listed.

Table 3.5-1. Access matrix, part 1: planning objects

| Actor | Mission | Task | DailyPlan | Appointment | Habit |
|---|---|---|---|---|---|
| Owner | create, read, update; delete sub-missions | create, read, update, complete, archive, delete | read, addTask(), prioritize(), saveDailyNote() | create, read, update, delete | create, read, update, delete, toggleCheck() |
| Scheduler | – | rollover(): read status, reactivate deferred tasks | rollover() | pollChanges(): create, update, delete imported changes | dispatchDue(): read checks of the day |
| External Calendar Service | – | – | – | – (changes are fetched by pollChanges()) | – |
| Visitor | – | – | – | – | – |

Table 3.5-2. Access matrix, part 2: review, integration and account objects

| Actor | WeeklyReview | CalendarAccount | Reminder | Settings | User data export |
|---|---|---|---|---|---|
| Owner | create, read, update | connectAccount(), read (never the tokens), disconnectAccount() | – (created from tasks, appointments, habits and settings) | read, update | exportData(), deleteAllData() |
| Scheduler | – | pollChanges(): read, update the sync state | dispatchDue() | read | – |
| External Calendar Service | – | – | – | – | – |
| Visitor | – | – | – | – | – |

**Authentication.** SPTM stores no passwords. The Owner signs in with Google Sign-In (OpenID Connect) on the web and on the phone:

1. The client receives a Google ID token and sends it to the backend, which calls `AccountService.signIn()`.
2. The backend checks the signature with Google's public keys, the issuer, the expiry and that the token was issued for SPTM (audience).
3. The first Google account that signs in is registered as the Owner, and its Google subject identifier is stored in `User.googleSubject`. Every other Google account is rejected from then on. The team therefore signs in with the Owner's account directly after the deployment.
4. The backend issues its own session token, a signed JWT that contains the owner's id and expires after 24 hours. A new one is obtained by signing in with Google again, which usually needs no input while the Google session is active.

AuthGuard (SS-4) checks the signature and the expiry of the session token on every REST call except sign-in. A missing, invalid or expired token is answered with status 401 before any facade is called. The web client keeps the token in a cookie that scripts cannot read (`HttpOnly`, `Secure`, `SameSite=Strict`), which protects it against script injection and cross-site requests. The mobile client keeps it in the encrypted secure storage of the phone and sends it in the `Authorization` header.

The token is not stored on the server (Section 3.4), so a single token cannot be revoked before it expires. The short lifetime limits this risk, and changing the JWT secret ends all sessions at once, for example after a phone is lost.

**Authorization.** The owner's id is taken from the verified session token, never from the request body or the URL. The repositories of Storage (SS-16) add it to every query (Section 3.4). A request for an object of a different owner finds no row and is answered with status 404, which does not reveal that the object exists. The Scheduler has no session; it uses the id of the registered Owner, so its queries are filtered in the same way.

**Input validation.** RestApi checks the type, length and allowed values of every field before it calls a facade and answers invalid input with status 400. Prisma sends values as query parameters, which prevents SQL injection. React shows user texts and imported calendar texts as plain text, not as HTML.

**Encryption and keys.** All traffic between the clients and the server, and from the server to the external services, uses HTTPS (NFR-L2). The calendar refresh tokens, the vision and mission statements, the notes and the retrospective answers are encrypted at rest with AES-256-GCM (NFR-L5, Section 3.4). Each value gets its own random initialization vector, and the authentication tag of GCM reveals a manipulated value. Table 3.5-3 shows where the secrets are kept.

Table 3.5-3. Secrets and where they are kept

| Secret | Used for | Kept in |
|---|---|---|
| Data encryption key | Encrypted columns of the database | Environment variable of the backend container |
| JWT secret | Signing the session tokens | Environment variable of the backend container |
| Google OAuth client secret, FCM service account | Calls to the Google APIs | Environment variables of the backend container |
| Database password | Connection from the backend to PostgreSQL | Environment variables of both containers |
| Calendar refresh tokens | Access to the connected calendars | Database, encrypted; never sent to a client |

The environment variables are read from a file on the server that only the administrator account can read. The repository contains only a template without values. Without the data encryption key the encrypted columns cannot be recovered, so a copy of the key is kept outside the server, separately from the backups.

**Privacy (NFR-L1, KVKK/GDPR).**

- *Minimum scopes (NFR-L3).* Sign-in requests only the identity of the user (`openid`, `email`, `profile`). The permission for calendar events is requested later and only if the Owner connects a calendar.
- *Minimum disclosure.* Data is used only to provide the service. Push notifications pass through Google's servers, so they contain the title and the time of an item, but never notes or mission texts. Log files contain no personal texts and no tokens.
- *Export and deletion.* The Owner can download all data with `exportData()` (FR-77) and remove it with `deleteAllData()` after a confirmation (FR-81). A session token that is still valid after the deletion gives access to nothing, because all rows of the owner are gone. Backups are removed after four weeks at the latest (Section 3.4).
