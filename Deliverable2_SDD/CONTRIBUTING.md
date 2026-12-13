# Contributing to the SDD (Deliverable 2)

Everyone edits **only their own files** in `sections/` (the owner is written at the top of each file). Akif builds the final document.

## Writing your section

- Write plain Markdown. The build supports: `#` / `##` / `###` headings, paragraphs, `-` bullets, `1.` numbered lists, pipe tables, `**bold**`, `*italic*`, `` `code` ``, and images `![Figure 3.3-1. Caption](uml/file.png)`.
- **Do not number headings by hand** – the template numbers them (write `## Hardware/software mapping`, not `## 3.3 Hardware/...`).
- Keep the heading text exactly as it is in your file; the table of contents depends on it.
- Replace the yellow `> **TODO** ...` block with your text. The final build refuses to run while a TODO block is left.
- Number tables and figures by section: `Table 3.4-1. ...` on its own line directly above the table, figures as `![Figure 3.4-1. ...](uml/...)`.

## Names and IDs (do not invent new ones)

- Subsystems: use the names and IDs of Table 3.2-1 (`SS-1 WebClient` … `SS-16 Storage`) exactly.
- Classes: use the class names of the RAD and of Figures 3.2-2 … 3.2-4 (e.g. `DailyTaskEntry`, `TaskService`, `CalendarSyncControl`).
- Requirements: `FR-n`, `NFR-x` from the RAD; design goals `DG-1` … `DG-8` (Section 1.2).
- Stack: React (web), React Native/Expo (mobile), Node.js + Express (backend), PostgreSQL + Prisma (database), Google Sign-In, Firebase Cloud Messaging / Web Push, Docker on one cloud server. Ask the team before adding anything else.

## Diagrams

- PlantUML sources go in `uml/` with a `sdd_` prefix and `!include style.iuml` on the second line.
- UML-compliant notation: deployment nodes with `<<device>>` / `<<executionEnvironment>>`, sequence diagrams with activation bars, replies (dashed) and `create` messages, multiplicities on associations.
- AI-generated diagrams must be reviewed and corrected by the owner before pushing (RAD NFR-I3).
- Commit both the `.puml` and the rendered `.png`.

## Traceability

Each owner sends Abdullah the requirement rows for Section 6 (requirement → subsystem → classes) for the parts they designed.

## Building (Akif)

```bash
cd Deliverable2_SDD
python3 build/build.py          # renders uml/*.puml, builds SDD_SPTM.docx and SDD_SPTM.pdf
python3 build/build.py --final  # same, but fails if a TODO block is left
```

Requires LibreOffice, Python packages `python-docx`, `pdfplumber`, `Pillow`, and PlantUML (`plantuml` on PATH or `PLANTUML_JAR`).
