<!--
OWNER: Mehmet Akif Çavuş
STATUS: draft v1 (13 Dec)
-->

# Proposed software architecture

## Overview

SPTM uses a **three-layer client/server architecture** (Figure 3.1-1).

- **Interface layer.** The Web Client (React) serves desktop use and the Mobile Client (React Native) serves Android phones. Both use a shared Client Core with the data models, the API client and a small local cache. The clients talk to the backend only through the REST API over HTTPS (NFR-IF5).
- **Application logic layer.** The backend (Node.js, Express) contains one subsystem per functional area of the RAD (modules A–G). Each subsystem is reached through a facade class. The control objects of the analysis model (e.g., DayRolloverControl, CalendarSyncControl) live inside the subsystem that owns their use cases.
- **Storage layer.** The Storage subsystem encapsulates the PostgreSQL database behind repository classes. No other subsystem accesses the database directly.

Three external services are used: Google Calendar (Outlook optional) for appointments, Firebase Cloud Messaging and Web Push for notifications, and Google Sign-In for identifying the owner. Each of them is reached from exactly one subsystem.

![Figure 3.1-1. Three-layer architecture of SPTM](uml/sdd_overview.png)

The layers are *closed*: a layer only uses the layer directly below it. Time-based behaviour (day rollover, reminders, calendar polling) is started by the Scheduler subsystem inside the backend, so it runs even when no client is open (NFR-R2).

Table 3.1-1 gives the bird's-eye assignment of functionality to subsystems. The details are in Section 3.2.

Table 3.1-1. Assignment of functionality to subsystems

| RAD module | Use cases | Subsystem(s) |
|---|---|---|
| A – Vision, Mission and Goals | UC-1 … UC-4 | MissionManagement |
| B – Inbox and Task Management | UC-5 … UC-8 | TaskManagement |
| C – Daily Planning | UC-9 … UC-12 | DailyPlanning |
| D – Appointments and Calendar | UC-13 … UC-15 | AppointmentManagement, CalendarIntegration |
| E – Habit Tracking | UC-16, UC-17 | HabitTracking |
| F – Weekly Planning and Review | UC-18, UC-19 | WeeklyReview, Insight (suggestions) |
| G – Notifications, Reports, Settings, Sync | UC-20 … UC-22 | Notification, Insight, AccountSettings, Scheduler |
| All (user interface) | all | WebClient, MobileClient, ClientCore, RestApi |
