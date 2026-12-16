#!/usr/bin/env python3
"""Validate SDD document coverage against the RAD; optionally check built files.

Usage: python build/validate.py [--artifacts]
Only the Python standard library is required. This checks documentation, not
application behaviour or the completion of human review.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def document_xml(path):
    with ZipFile(path) as archive:
        require(archive.testzip() is None, f"Invalid ZIP member: {path}")
        return ET.fromstring(archive.read("word/document.xml"))


def word_rows(document):
    return [
        ["".join(t.text or "" for t in cell.findall(".//w:t", NS))
         for cell in row.findall("w:tc", NS)]
        for row in document.findall(".//w:tr", NS)
    ]


def exact_rows(text, pattern, expected, label):
    actual = re.findall(pattern, text, re.MULTILINE)
    require(Counter(actual) == Counter(expected),
            f"{label}: missing={sorted(set(expected) - set(actual))}; "
            f"unexpected={sorted(set(actual) - set(expected))}; "
            f"duplicates={[key for key, count in Counter(actual).items() if count > 1]}")
    print(f"PASS {label}: {len(actual)} unique rows")


def validate_sources():
    rad_rows = word_rows(document_xml(ROOT.parent / "Deliverable1_RAD/RAD_SPTM.docx"))
    fr = {row[0] for row in rad_rows if row and re.fullmatch(r"FR-\d+", row[0])}
    nfr = {row[0] for row in rad_rows if row and re.fullmatch(r"NFR-[A-Z]+\d+", row[0])}
    must = {row[0] for row in rad_rows
            if row and re.fullmatch(r"FR-\d+", row[0]) and row[-1] == "Must"}
    require((len(fr), len(nfr), len(must)) == (83, 33, 52),
            "RAD baseline changed; reassess the documented coverage totals")
    sections = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / "sections").glob("*.md")}
    trace = sections["06_traceability.md"]
    services = sections["04_subsystem_services.md"]
    exact_rows(trace, r"^\| (FR-\d+) \|", fr, "Functional requirements")
    exact_rows(trace, r"^\| (NFR-[A-Z]+\d+) \|", nfr, "Non-functional requirements")
    exact_rows(trace, r"^\| (DG-\d+) ", {f"DG-{i}" for i in range(1, 9)}, "Design goals")
    exact_rows(trace, r"^\| (SS-\d+) [A-Z]", {f"SS-{i}" for i in range(1, 17)}, "Subsystems")
    # Assignment page 2 requires both subsystem and class links for every FR/NFR.
    known_classes = set()
    for folder in (ROOT.parent / "Deliverable1_RAD/uml", ROOT / "uml"):
        for path in folder.glob("*.puml"):
            known_classes.update(re.findall(r"\b(?:class|interface)\s+(\w+)", path.read_text(encoding="utf-8")))
    for row in rad_rows:
        if row and row[0] in ("Boundary", "Control"):
            known_classes.update(re.findall(r"\b[A-Z]\w+\b", " ".join(row[1:])))
    persistence = sections["03_4_persistent_data.md"]
    known_classes.update(re.findall(r"\b[A-Z]\w*Repository\b", persistence))
    known_classes.update({"ApiClient", "LocalCache", "AuthGuard"})  # Table 3.2-1 classes.
    subsystem_names = dict(re.findall(r"^\| (SS-\d+) \| (\w+) \|", sections["03_2_subsystem_decomposition.md"], re.MULTILINE))
    for line in trace.splitlines():
        if not re.match(r"^\| (?:FR-\d+|NFR-[A-Z]+\d+) \|", line):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        mapping = " ".join(cells[2:4]) if cells[0].startswith("FR-") else cells[2]
        require(re.search(r"\bSS-\d+\b", mapping), f"Requirement has no explicit subsystem: {cells[0]}")
        require(set(re.findall(r"\b\w+\b", mapping)) & known_classes,
                f"Requirement has no named model class/interface: {cells[0]}")
    for subsystem, name in subsystem_names.items():
        require(re.search(rf"\b{re.escape(subsystem)} {re.escape(name)}\b", trace),
                f"Subsystem naming inconsistent: {subsystem} {name}")
        require(re.search(rf"\b{re.escape(subsystem)}\b", services),
                f"Subsystem absent from service contracts: {subsystem}")
    print(f"PASS Assignment traceability: {len(fr) + len(nfr)} requirements link subsystems and named model classes")
    coverage = {item for line in services.splitlines() if line.startswith("|")
                for item in re.findall(r"FR-\d+", line.split("|")[-2])}
    require(must <= coverage, f"Must requirements without a service row: {sorted(must - coverage)}")
    print(f"PASS Must functional requirements with service rows: {len(must)}")
    require(fr <= set(re.findall(r"FR-\d+", services)), "Service text omits a functional requirement")

    compact = re.sub(r"\s+", "", services)
    signature_count = 0
    for path in (ROOT / "uml").glob("sdd_class_*.puml"):
        contract = False
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.match(r"\s*(class|interface) ", line):
                contract = bool(re.search(r"\b(?:\w*Service|TaskListener|AppointmentListener|CalendarProvider|NotificationChannel|ClockGateway)\b", line))
            if line.strip() == "}":
                contract = False
            if contract and line.strip().startswith("+") and "(" in line:
                signature = line.strip()[1:]
                require(re.sub(r"\s+", "", signature) in compact,
                        f"Original operation missing or changed: {path.name}: {signature}")
                signature_count += 1
    require(signature_count > 40, "Facade/interface signature parser found too few operations")
    print(f"PASS Original facade/interface operations preserved: {signature_count}")

    for name, text in sections.items():
        require("TODO" not in text, f"Unfinished block: {name}")
        width = None
        for line in text.splitlines():
            if line.startswith("|"):
                cells = len(line.split("|"))
                if width is None:
                    width = cells
                require(cells == width, f"Inconsistent table row: {name}: {line}")
            else:
                width = None
        for image in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
            require((ROOT / image).is_file(), f"Missing referenced image: {image}")
    glossary = sections["05_glossary.md"]
    terms = [line.split("|")[1].strip() for line in glossary.splitlines() if line.startswith("|")][2:]
    require(terms == sorted(set(terms), key=str.casefold), "Glossary is duplicated or unsorted")
    rad_terms = set()
    rad = document_xml(ROOT.parent / "Deliverable1_RAD/RAD_SPTM.docx")
    for table in rad.findall(".//w:tbl", NS):
        rows = word_rows(table)
        if any(row and row[0] == "A/B/C priority class" for row in rows):
            rad_terms.update(row[0] for row in rows[1:])
    require(rad_terms and rad_terms <= set(terms), f"RAD glossary terms omitted: {rad_terms - set(terms)}")
    print(f"PASS Glossary: {len(terms)} alphabetical terms, all {len(rad_terms)} RAD terms retained")

    survey = sections["02_current_architecture.md"]
    links = re.findall(r"\[[^\]]+\]\((https?://[^\s)]+)\)", survey)
    definitions = re.findall(r"^- \[(\d+)\]", survey, re.MULTILINE)
    used = set(re.findall(r"\[(\d+)\]", survey.split("**Sources for this survey")[0]))
    require(set(definitions) == used and len(definitions) == len(set(definitions)),
            "Survey source labels are unused, undefined or duplicated")
    require(len(links) == len(definitions) == 12, "Survey source/link count changed")
    print("PASS Markdown tables, referenced figures and 12 survey source labels")
    return fr, nfr, links


def validate_artifacts(fr, nfr, links):
    path = ROOT / "SDD_SPTM.docx"
    document = document_xml(path)
    paragraphs = ["".join(t.text or "" for t in p.findall(".//w:t", NS))
                  for p in document.findall(".//w:p", NS)]
    text = "\n".join(paragraphs)
    for token in ("TODO", "Error!", "Bookmark not defined", "missing image:", "<PROJECT NAME>"):
        require(token not in text, f"Unresolved output placeholder: {token}")
    rows = word_rows(document)
    for expected, label in ((fr, "FR"), (nfr, "NFR")):
        actual = [row[0] for row in rows if row and row[0] in expected]
        require(Counter(actual) == Counter(expected), f"Built {label} traceability rows differ from Markdown")
    for number, title in (("2", "Current software architecture"), ("4", "Subsystem services"),
                          ("5", "Glossary of Terms"), ("6", "Traceability")):
        require(any(re.fullmatch(re.escape(number + title) + r"\d+", p) for p in paragraphs),
                f"Missing updated contents entry: {number} {title}")
    with ZipFile(path) as archive:
        relationships = ET.fromstring(archive.read("word/_rels/document.xml.rels"))
        actual_links = {r.attrib["Target"] for r in relationships
                        if r.attrib.get("Type", "").endswith("/hyperlink")
                        and r.attrib.get("TargetMode") == "External"}
        require(set(links) <= actual_links, "A survey source lost its external hyperlink")
        require(len([p for p in archive.namelist() if p.startswith("word/media/")]) >= 10,
                "A diagram is missing from the built document")
    pdf = path.with_suffix(".pdf")
    require(pdf.is_file(), "PDF output missing")
    with pdf.open("rb") as stream:
        require(stream.read(5) == b"%PDF-", "PDF output has no valid header")
    manifest_path = ROOT / "SDD_SPTM.build.json"
    require(manifest_path.is_file(), "Build manifest missing; rebuild with build/build.py")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(manifest.get("version") == 1, "Unsupported build manifest version")
    input_paths = {ROOT / "build/build.py", ROOT / "template/SDD_Template.docx"}
    for pattern in ("sections/*.md", "uml/*.puml", "uml/*.iuml", "uml/*.png"):
        input_paths.update(ROOT.glob(pattern))
    expected_inputs = {p.relative_to(ROOT).as_posix() for p in input_paths}
    require(set(manifest.get("inputs", {})) == expected_inputs, "Build input set changed; rebuild")
    for source in input_paths:
        content = source.read_bytes()
        if source.suffix in {".md", ".py", ".puml", ".iuml"}:
            content = content.replace(b"\r\n", b"\n")
        require(hashlib.sha256(content).hexdigest() == manifest["inputs"][source.relative_to(ROOT).as_posix()],
                f"Build input content changed: {source.relative_to(ROOT)}; rebuild")
    for output in (path, pdf):
        require(hashlib.sha256(output.read_bytes()).hexdigest() == manifest.get("outputs", {}).get(output.name),
                f"Built output does not match manifest: {output.name}; rebuild")
    print(f"PASS Content-based build freshness: {len(input_paths)} inputs and both outputs")
    print("PASS Built DOCX rows, updated contents, 12 external source links, diagrams and current PDF")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", action="store_true")
    args = parser.parse_args()
    try:
        fr, nfr, links = validate_sources()
        if args.artifacts:
            validate_artifacts(fr, nfr, links)
    except (ValueError, OSError) as error:
        parser.exit(1, f"FAIL {error}\n")
    print("Document checks passed. Runtime acceptance and team sign-off are separate.")


if __name__ == "__main__":
    main()
