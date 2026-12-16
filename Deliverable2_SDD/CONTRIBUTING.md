# Contributing to the SDD (Deliverable 2)

Everyone edits **only their own files** in `sections/` (the owner is written at the top of each file).

## Division of work

| Owner | Sections (files) | Status / due |
|---|---|---|
| Mehmet Akif Çavuş | 1 Introduction, 3.1 Overview, 3.2 Subsystem decomposition (`01_introduction.md`, `03_1_overview.md`, `03_2_subsystem_decomposition.md`) and diagrams `sdd_overview`, `sdd_subsystems`, `sdd_class_*` | **Complete** (13 Dec) |
| Yusuf Eren Nalbant | 3.3 Hardware/software mapping, 3.4 Persistent data management (`03_3_*.md`, `03_4_*.md`) and diagrams `sdd_deployment`, `sdd_data_schema`, `sdd_data_schema_support` | **Complete** (16 Dec) |
| Yunus Emre Manav | 3.5 Access control and security, 3.6 Global software control, 3.7 Boundary conditions (`03_5_*.md`, `03_6_*.md`, `03_7_*.md`) | **Complete** (16 Dec) |
| Abdullah Sağlam | 2 Current software architecture, 4 Subsystem services, 5 Glossary, 6 Traceability (`02_*.md`, `04_*.md`, `05_*.md`, `06_*.md`) | **Complete; technical review complete** (16 Dec); team sign-off pending; due 18 Dec |
| Team (to be agreed) | Final build, consistency check and submission | 19–20 Dec |

Sections 1, 3.1 and 3.2 are final; the rest of the document builds on their names and IDs.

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

## Building (any team member)

```bash
cd Deliverable2_SDD
python3 build/build.py          # renders uml/*.puml, builds SDD_SPTM.docx and SDD_SPTM.pdf
python3 build/build.py --final  # same, but fails if a TODO block is left
```

Requires `python-docx` and either LibreOffice with `pdfplumber`, or Microsoft Word on Windows with `pywin32`. Diagram rendering requires PlantUML (`plantuml` on PATH or `PLANTUML_JAR`). The existing PNGs can be reused with `--no-uml` when diagram sources have not changed.

On Windows with Word installed, use `python build/build.py --final --no-uml --word`. Word runs hidden, updates the table of contents and exports the PDF. The Word path is selected automatically on Windows when LibreOffice (`soffice`) is not on PATH. Markdown links to public sources are preserved as clickable links in the output.

Completion records document preparation, not team approval. Review and correct the AI-assisted sections and their traceability mappings before submission (NFR-I3).

Abdullah's technical review, corrections and remaining cross-section findings are recorded in [review/abdullah_review.md](review/abdullah_review.md). Run `python build/validate.py --artifacts` after building to check the RAD requirement sets, original facade signatures, glossary, source links and generated document content.

The supplied assignment and identical course template were checked on 17 Dec; see [review/assignment_compliance.md](review/assignment_compliance.md). The assignment requires GitHub repository delivery by **20 Dec 2026, 23:59**. Local document preparation does not establish that repository submission has occurred.

Commit `SDD_SPTM.build.json` alongside the DOCX/PDF. The builder records SHA-256 hashes of the sections, diagram sources/images, template and build script, plus both outputs. `--artifacts` verifies these contents rather than file modification times, so a fresh Git checkout does not falsely mark the PDF as stale. Text hashes normalize CRLF/LF line endings.
