<!--
OWNER: Abdullah Sağlam
STATUS: complete; sources and technical content rechecked (16 Dec); team sign-off pending
-->

# Current software architecture

SPTM does not replace an existing software system. The customer currently combines a planner application, a paper Bullet Journal and Outlook (RAD, Section 2). The following survey compares three related systems using their vendors' public documentation, accessed on 16 December 2026. It describes observable client/server behaviour; undisclosed databases, frameworks and internal notification mechanisms are not assumed.

**Todoist.** Todoist offers web, desktop and mobile clients [7]. Tasks can be changed offline and synchronize when connectivity returns, indicating local working data backed by an account-based online service [8]. Its calendar integration displays Google or Outlook events beside tasks and can synchronize scheduled tasks to a connected calendar [9]. Reminders can use desktop notifications, mobile notifications or email, with configurable times before a task is due [10].

**TickTick.** TickTick provides browser, desktop and mobile access [11]. Its vendor describes cloud databases and servers hosted on AWS, with server-side backups; these support the shared account data used across devices [12]. Calendar subscriptions bring external calendars into the application, while subscribing to TickTick from another calendar is a separate integration direction, so a subscription alone should not be treated as bidirectional editing [13]. Timed reminders appear as application or device notifications, subject to operating-system permissions, and email reminders can be enabled separately [14].

**Microsoft To Do / Outlook.** Microsoft's documented architecture provides web, Windows, macOS, Android and iOS clients using the Microsoft Tasks API [15]. Task data is stored in Exchange Online and synchronizes between devices signed into the same account [16]. Outlook Tasks and To Do expose the same server-side tasks, although the supported fields differ; this integration concerns tasks and is distinct from synchronizing calendar events [17]. Due dates, repeating tasks and reminders are available through To Do in Outlook, connecting task entry and reminder configuration to the same task data [18].

**Lessons for SPTM.** A shared backend should hold the authoritative planning data, with web and Android clients loading the same records (DG-2). A mobile cache and an explicitly pending offline queue can improve availability without presenting unsynchronized work as saved. Calendar access should use OAuth and provider adapters, with the two synchronization directions and conflict policy documented explicitly (DG-5). Reminder scheduling belongs in the backend Scheduler, with delivery through the mobile and browser notification channels even when the planning screens are closed. These choices are developed in Sections 3.1–3.7.

**Sources for this survey (continuing Section 1.4).**

- [7] Doist, [Todoist downloads](https://www.todoist.com/downloads).
- [8] Doist, [Use Todoist while offline](https://www.todoist.com/help/todoist/features/use-todoist-while-offline-4rbaZw).
- [9] Doist, [Use the Calendar integration](https://www.todoist.com/help/todoist/integrations/use-the-calendar-integration-rCqwLCt3G).
- [10] Doist, [Introduction to reminders](https://www.todoist.com/help/todoist/features/introduction-to-reminders-9PezfU).
- [11] TickTick, [Download](https://ticktick.com/download).
- [12] TickTick, [Security](https://ticktick.com/security?language=en_us).
- [13] TickTick Help, [Calendar Subscriptions](https://help.ticktick.com/articles/7055781614550253568).
- [14] TickTick Help, [Effective Reminder Feature](https://help.ticktick.com/articles/7055782395743567872).
- [15] Microsoft Support, [Set up Microsoft To Do](https://support.microsoft.com/en-us/todo/set-up-microsoft-to-do).
- [16] Microsoft Support, [Syncing your Microsoft To Do account](https://support.microsoft.com/en-us/todo/syncing-your-microsoft-to-do-account).
- [17] Microsoft Support, [Using Microsoft To Do with Outlook Tasks](https://support.microsoft.com/en-us/todo/using-microsoft-to-do-with-outlook-tasks).
- [18] Microsoft Support, [Manage tasks with To Do in Outlook](https://support.microsoft.com/en-us/outlook/calendar/manage-tasks-with-to-do-in-outlook).
