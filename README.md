# SPTM – Smart Personal Task Manager

CSE443 Object Oriented Analysis and Design term project, Gebze Technical University (Fall 2026).

**Team underg:** Mehmet Akif Çavuş, Yusuf Eren Nalbant, Yunus Emre Manav, Abdullah Sağlam
**Customer:** Kürşat İnce

## Deliverable 1 – Requirements Analysis Document (RAD)

| File | Content |
|---|---|
| [`Deliverable1_RAD/RAD_SPTM.pdf`](Deliverable1_RAD/RAD_SPTM.pdf) | Requirements Analysis Document (submission) |
| [`Deliverable1_RAD/RAD_SPTM.docx`](Deliverable1_RAD/RAD_SPTM.docx) | Editable source of the document (course template) |
| [`Deliverable1_RAD/uml/`](Deliverable1_RAD/uml) | UML diagrams as PlantUML sources (`.puml`) and rendered images (`.png`) |
| [`Deliverable1_RAD/mockups/`](Deliverable1_RAD/mockups) | User interface mock-ups |

### Regenerating the diagrams

```bash
cd Deliverable1_RAD/uml
java -jar plantuml.jar -tpng *.puml
```

All `.puml` files include `style.iuml` for a common look.

## Deliverable 2 – Software Design Document (SDD) – in progress, due 20 Dec 2026

| Path | Content |
|---|---|
| [`Deliverable2_SDD/sections/`](Deliverable2_SDD/sections) | One Markdown file per SDD section; the owner is written at the top of each file |
| [`Deliverable2_SDD/uml/`](Deliverable2_SDD/uml) | PlantUML sources (`sdd_*.puml`) and rendered diagrams |
| [`Deliverable2_SDD/CONTRIBUTING.md`](Deliverable2_SDD/CONTRIBUTING.md) | Division of work, writing, naming and diagram rules for the team |
| [`Deliverable2_SDD/build/build.py`](Deliverable2_SDD/build/build.py) | Builds `SDD_SPTM.docx` and `SDD_SPTM.pdf` from the sections on the course template |
