<!--
OWNER: Mehmet Akif Çavuş
STATUS: complete (13 Dec)
-->

# Introduction

## Purpose of the system

The Smart Personal Task Manager (SPTM) is a personal planning application for a single user. It links every task and appointment to the user's personal mission, helps the user build a prioritized A/B/C list for each day, moves unfinished tasks to the next day automatically, tracks habits and supports a weekly review. The user works with SPTM on a web browser and on a mobile phone that share the same data. The requirements of the system are specified in the Requirements Analysis Document (RAD) [1].

This Software Design Document (SDD) describes how SPTM is structured at the system level: the design goals, the decomposition into subsystems, the mapping of subsystems to hardware and off-the-shelf software, the management of persistent data, access control, global control flow and boundary conditions. It is the input for the object design and implementation phases.

## Design goals

The design goals are derived from the non-functional requirements of the RAD and from the customer meeting. They are grouped with the criteria of Bruegge and Dutoit [3]. Table 1.2-1 lists them; the trade-offs between them are given after the table.

Table 1.2-1. Design goals

| ID | Design goal | Category | Derived from |
|---|---|---|---|
| DG-1 | **Reliability of planning data.** A change confirmed by the user is never lost, and the day rollover moves every unfinished task exactly once, also after days on which the application was not used. | Dependability | NFR-R1, NFR-R2, FR-37 |
| DG-2 | **Cross-device consistency.** The web client and the mobile client show the same data; the server is the single source of truth. | Dependability | FR-76, NFR-P3 |
| DG-3 | **Low-effort use.** Capturing an item takes at most two interactions; optional "smart" features are off by default so the core flow stays simple. | End user | NFR-U1, NFR-U3, NFR-U6 |
| DG-4 | **Response time.** The Daily Task List opens within 3 seconds on a typical smartphone; changes in an external calendar appear within 15 minutes. | Performance | NFR-P1, NFR-P4 |
| DG-5 | **Modifiability of external integrations.** Calendar providers and notification channels are reached through common interfaces, so a new provider is added without changing the planning subsystems. | Maintenance | NFR-S1, FR-53 |
| DG-6 | **Security and privacy.** All traffic uses HTTPS, calendar tokens and personal texts are stored encrypted, and the user can export and delete all data. | Dependability | NFR-L1, NFR-L2, NFR-L3, NFR-L5, FR-77, FR-81 |
| DG-7 | **Testability of the core logic.** Day rollover, daily ordering and progress calculation are independent of the user interface and the database, so they can be unit tested. | Maintenance | NFR-S2 |
| DG-8 | **Low cost and simple deployment.** Only free or open-source components with permissive licences are used, and the whole backend runs on one server with a documented setup. | Cost | NFR-PK3, NFR-L4 |

**Trade-offs.**

- *Functionality vs. delivery time.* The Could requirements (voice capture, Outlook and device calendars, reports, suggestions) are placed in separate subsystems or behind interfaces. They can be left out of the first release without changing the rest of the design.
- *Online-first vs. offline use (DG-2 vs. NFR-R4).* The server is the source of truth, and a change is reported as saved only after the server stores it (NFR-R1). Offline work (NFR-R4, Could) is limited to a local queue on the mobile client that is sent when the connection returns.
- *Response time vs. calendar API limits (DG-4 vs. NFR-L3).* External calendars are polled every 5 minutes, and immediately when the user refreshes the calendar, instead of continuously. In the worst case a change waits 5 minutes for the next poll and up to 1 minute for the next Scheduler tick, plus a few seconds of API and processing time, so it appears well within the 15 minutes of NFR-P4. One poll every 5 minutes is 288 requests per account and day, which stays far below the request limits of the provider.
- *Simplicity vs. multi-user support.* SPTM has a single user and no roles (OI-1). Every record is still stored with its owner's identifier, so that the data of different users cannot be mixed if more users are added later.

## Definitions, acronyms, and abbreviations

Domain terms (mission, Daily Task List, carry-over, quadrant, ...) are defined in the RAD [1] and in Section 5. Table 1.3-1 lists the technical acronyms used in this document.

Table 1.3-1. Acronyms

| Acronym | Meaning |
|---|---|
| API | Application Programming Interface |
| DG | Design Goal (Section 1.2) |
| FCM | Firebase Cloud Messaging |
| HTTPS | Hypertext Transfer Protocol Secure |
| JSON | JavaScript Object Notation |
| JWT | JSON Web Token |
| OAuth | Open Authorization standard (OAuth 2.0) |
| ORM | Object-Relational Mapping |
| RAD | Requirements Analysis Document |
| REST | Representational State Transfer |
| SDD | Software Design Document |
| SS | Subsystem identifier (Section 3.2) |
| UML | Unified Modeling Language |

## References

[1] Team UnderG, "Smart Personal Task Manager – Requirements Analysis Document", CSE443 Project Deliverable #1, 30 October 2026.

[2] CSE443 Project Deliverable #2 – Software Design, assignment description and SDD template, Gebze Technical University, 2026.

[3] B. Bruegge and A. H. Dutoit, *Object-Oriented Software Engineering Using UML, Patterns, and Java*, 3rd ed., Pearson, 2010.

[4] Google, Google Calendar API and Google Identity documentation, developers.google.com.

[5] Google, Firebase Cloud Messaging documentation, firebase.google.com/docs/cloud-messaging.

[6] PostgreSQL Global Development Group, PostgreSQL documentation, postgresql.org/docs.

## Overview

Section 2 surveys the architecture of existing personal planning tools. Section 3 documents the proposed architecture: an overview, the subsystem decomposition, the hardware/software mapping, persistent data management, access control and security, global software control and boundary conditions. Section 4 lists the services of each subsystem, Section 5 is the glossary and Section 6 traces the requirements of the RAD to subsystems and classes.
