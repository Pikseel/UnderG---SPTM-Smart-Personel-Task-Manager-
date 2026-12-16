#!/usr/bin/env python3
"""Build the SDD (docx + pdf) from sections/*.md and uml/*.puml.

Usage (from Deliverable2_SDD/): python build/build.py [--final] [--no-uml] [--word]

Needs: python-docx, and either LibreOffice (soffice) with pdfplumber,
or Microsoft Word on Windows with pywin32. PlantUML is required to render UML
(`plantuml` on PATH, or PLANTUML_JAR=/path/to/plantuml.jar).
--final  refuses to build while a section still contains a TODO block.
--no-uml skips rendering and uses the PNGs already in uml/.
--word   uses Word to update the contents and export PDF; automatic on Windows
         when soffice is not on PATH. Word runs hidden and closes after export.
"""
import copy, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

import docx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = os.path.join(ROOT, "sections")
UML = os.path.join(ROOT, "uml")
TEMPLATE = os.path.join(ROOT, "template", "SDD_Template.docx")
OUT_DOCX = os.path.join(ROOT, "SDD_SPTM.docx")
OUT_PDF = os.path.join(ROOT, "SDD_SPTM.pdf")
OUT_MANIFEST = os.path.join(ROOT, "SDD_SPTM.build.json")

COVER = {
    "project": "Smart Personal Task Manager (SPTM)",
    "issue": "Issue 1.0",
    "date": "20 December 2026",
    "team": [
        "Team UnderG",
        "Mehmet Akif Çavuş",
        "Yusuf Eren Nalbant",
        "Yunus Emre Manav",
        "Abdullah Sağlam",
    ],
}


def run(cmd, **kw):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True, **kw)


def render_uml():
    jar = os.environ.get("PLANTUML_JAR")
    if shutil.which("plantuml"):
        base = ["plantuml"]
    elif jar and os.path.exists(jar):
        base = ["java", "-jar", jar]
    else:
        sys.exit("PlantUML not found: install it or set PLANTUML_JAR (or use --no-uml).")
    files = sorted(f for f in glob.glob(os.path.join(UML, "*.puml")))
    run(base + ["-tpng", "-charset", "UTF-8", "-Sdpi=150"] + files, cwd=UML)


def collect_markdown(final):
    parts = []
    for path in sorted(glob.glob(os.path.join(SECTIONS, "*.md"))):
        text = open(path, encoding="utf-8").read()
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()
        if final and "TODO" in text:
            sys.exit(f"--final: {os.path.basename(path)} still contains a TODO block")
        parts.append(text)
    return "\n\n".join(parts) + "\n"


INLINE = re.compile(r"(\[[^\]]+\]\(https?://[^\s)]+\)|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def add_inline(p, text, size=None, italic=False):
    from docx.shared import Pt
    for part in INLINE.split(text):
        if not part:
            continue
        link = re.fullmatch(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", part)
        if link:
            from docx.opc.constants import RELATIONSHIP_TYPE as RT
            from docx.oxml import OxmlElement
            from docx.oxml.ns import qn
            hyperlink = OxmlElement("w:hyperlink")
            hyperlink.set(qn("r:id"), p.part.relate_to(link.group(2), RT.HYPERLINK, is_external=True))
            run = OxmlElement("w:r")
            props = OxmlElement("w:rPr")
            style = OxmlElement("w:rStyle"); style.set(qn("w:val"), "Hyperlink")
            props.append(style)
            if size:
                font_size = OxmlElement("w:sz"); font_size.set(qn("w:val"), str(size * 2))
                props.append(font_size)
            run.append(props)
            label = OxmlElement("w:t"); label.text = link.group(1)
            run.append(label); hyperlink.append(run); p._p.append(hyperlink)
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1]); r.font.name = "Courier New"
        elif part.startswith("*"):
            r = p.add_run(part[1:-1]); r.italic = True
        else:
            r = p.add_run(part)
        if italic:
            r.italic = True
        if size:
            r.font.size = Pt(size)


def render_markdown(doc, md):
    """Small Markdown subset: #/##/### headings, paragraphs, - and 1. lists,
    pipe tables, images with caption, > blockquotes (used for TODO notes)."""
    from docx.shared import Pt, Cm, Emu
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.image.image import Image
    sec = doc.sections[0]
    text_w = sec.page_width - sec.left_margin - sec.right_margin
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1; continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            doc.add_paragraph(m.group(2).strip(), style=f"Heading {len(m.group(1))}")
            i += 1; continue
        m = re.match(r"^!\[(.*)\]\((.*)\)\s*$", line)
        if m:
            cap, path = m.group(1), os.path.join(ROOT, m.group(2))
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            if os.path.exists(path):
                img = Image.from_file(path)
                w, h = img.px_width, img.px_height
                width = text_w
                if w < 1100:                      # small diagrams: keep natural size
                    width = min(text_w, Emu(int(w * 9525 * 0.85)))
                max_h = Cm(19)
                if width * h / w > max_h:
                    width = int(max_h * w / h)
                p.add_run().add_picture(path, width=width)
            else:
                add_inline(p, f"[missing image: {m.group(2)}]", italic=True)
            c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(c, cap, size=9)
            for r in c.runs:
                r.bold = True
            i += 1; continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.match(r"^:?-{2,}:?$", x) for x in cells):
                    rows.append(cells)
                i += 1
            t = doc.add_table(rows=len(rows), cols=len(rows[0]))
            for r, cells in enumerate(rows):
                for c, val in enumerate(cells):
                    cell = t.cell(r, c)
                    add_inline(cell.paragraphs[0], val, size=9)
            continue
        if line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip()); i += 1
            for b in buf:
                if not b:
                    continue
                p = doc.add_paragraph()
                bullet = b.startswith("- ")
                add_inline(p, ("•  " + b[2:]) if bullet else b, size=9, italic=True)
                pPr = p._p.get_or_add_pPr()
                shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "FFF4CC")
                pPr.append(shd)
                p.paragraph_format.space_after = Pt(1)
                if bullet:
                    p.paragraph_format.left_indent = Cm(0.5)
            continue
        m = re.match(r"^(\s*)(-|\d+\.)\s+(.*)$", line)
        if m:
            marker = "•" if m.group(2) == "-" else m.group(2)
            p = doc.add_paragraph(style="List Paragraph")
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, marker + "\t" + m.group(3))
            i += 1; continue
        buf = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|!\[|\||>|\s*-\s|\s*\d+\.\s)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        p = doc.add_paragraph()
        add_inline(p, " ".join(buf))


def fill_cover_and_strip(master):
    paras = master.paragraphs
    for p in paras:
        if "<PROJECT NAME>" in p.text:
            for r in p.runs:
                r.text = r.text.replace("<PROJECT NAME>", COVER["project"])
            if "<PROJECT NAME>" in p.text:  # split across runs
                txt = p.text.replace("<PROJECT NAME>", COVER["project"])
                for r in p.runs[1:]:
                    r.text = ""
                p.runs[0].text = txt
        elif p.text.strip() == "<Issue Number>":
            set_text(p, COVER["issue"])
        elif p.text.strip() == "<Issue Date>":
            set_text(p, COVER["date"])
    # "Prepared by" is followed by placeholder lines "…"
    idx = next(i for i, p in enumerate(paras) if p.text.strip() == "Prepared by")
    holders = []
    j = idx + 1
    while paras[j].text.strip() == "…":
        holders.append(paras[j]); j += 1
    for k, name in enumerate(COVER["team"]):
        if k < len(holders):
            set_text(holders[k], name)
        else:
            new = copy.deepcopy(holders[-1]._p)
            holders[-1]._p.addnext(new)
            holders.append(docx.text.paragraph.Paragraph(new, holders[-1]._parent))
            set_text(holders[-1], name)
    # remove the template's example body (first Heading 1 to the end)
    body = master.element.body
    start = next(p._p for p in master.paragraphs if p.style.name == "Heading 1")
    remove = False
    for el in list(body):
        if el is start:
            remove = True
        if remove and not el.tag.endswith("sectPr"):
            body.remove(el)


def fix_headers(doc):
    for sec in doc.sections:
        for t in sec.header.tables:
            for row in t.rows:
                for c in row.cells:
                    for p in c.paragraphs:
                        for r in p.runs:
                            r.text = (r.text.replace("<PROJECT NAME>", "SPTM")
                                      .replace("<LOGO>", "Team UnderG")
                                      .replace("2025", "2026"))


def tidy_tables_and_captions(doc):
    from docx.shared import Pt, Emu
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    sec = doc.sections[0]
    width = sec.page_width - sec.left_margin - sec.right_margin
    for p in doc.paragraphs:
        tok = p.text.split()[:2]
        if len(tok) == 2 and tok[0] in ("Table", "Figure") and re.match(r"^[0-9.\-]+\.$", tok[1]):
            p.paragraph_format.keep_with_next = p.text.startswith("Table")
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9)
    for t in doc.tables:
        if t._tbl.getparent() is not doc.element.body:
            continue
        t.style = doc.styles["Table Grid"]
        t.autofit = False
        ncol = len(t.columns)
        full = [min(80, max(len(c.text) for c in col.cells)) for col in t.columns]
        minw = [min(15, max(len(w) for c in col.cells for w in (c.text.split() or [""]))) + 3
                for col in t.columns]
        extra = max(0, 88 - sum(minw))
        wts = [max(f - m, 0) for f, m in zip(full, minw)]
        lens = [m + (extra * w / sum(wts) if sum(wts) else 0) for m, w in zip(minw, wts)]
        tot = sum(lens)
        ws = [int(width * l / tot) for l in lens]
        tblPr = t._tbl.tblPr
        for e in tblPr.findall(qn("w:tblW")):
            tblPr.remove(e)
        tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(width / 635))); tw.set(qn("w:type"), "dxa")
        tblPr.append(tw)
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
        grid = t._tbl.tblGrid
        for g, w in zip(grid.findall(qn("w:gridCol")), ws):
            g.set(qn("w:w"), str(int(w / 635)))
        for i, row in enumerate(t.rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if i == 0:
                trPr.append(OxmlElement("w:tblHeader"))
            for c, w in zip(row.cells, ws):
                c.width = Emu(w)
                if i == 0:
                    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "DCE6F4")
                    c._tc.get_or_add_tcPr().append(shd)
                for p in c.paragraphs:
                    p.paragraph_format.space_after = Pt(2)
                    for r in p.runs:
                        r.font.size = Pt(9)
                        if i == 0:
                            r.bold = True


def set_text(p, text):
    if not p.runs:
        p.add_run(text); return
    p.runs[0].text = text
    for r in p.runs[1:]:
        r.text = ""


def toc_entries(doc):
    return [p for p in doc.paragraphs if p.style.name.startswith("toc") and "\t" in p.text]


def set_toc_pages(doc, pages):
    for p in toc_entries(doc):
        num, title, _ = p.text.split("\t")
        key = num.strip()
        if key in pages:
            # replace the last run that holds the page number
            for r in reversed(p.runs):
                if r.text.strip().isdigit():
                    r.text = str(pages[key]); break


def heading_pages(pdf_path, entries):
    """entries: [(number, title)] in document order -> {number: page}."""
    import pdfplumber
    lines = []
    with pdfplumber.open(pdf_path) as pdf:
        for no, page in enumerate(pdf.pages, 1):
            if no <= 2:  # cover and table of contents
                continue
            lines += [(no, l.strip()) for l in (page.extract_text() or "").splitlines()]
    found, pos = {}, 0
    for num, title in entries:
        pat = re.compile(r"^" + re.escape(num) + r"\s+" + re.escape(title) + r"\s*$")
        for k in range(pos, len(lines)):
            if pat.match(lines[k][1]):
                found[num] = lines[k][0]; pos = k + 1; break
    return found


def to_pdf(docx_path, outdir):
    run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", outdir, docx_path],
        stdout=subprocess.DEVNULL)
    return os.path.join(outdir, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")


def to_pdf_word(docx_path, pdf_path):
    """Update the template's actual TOC fields and export with installed Word."""
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    word = document = None
    try:
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        word.AutomationSecurity = 3  # Do not run macros in the document/template.
        document = word.Documents.Open(
            os.path.abspath(docx_path), ConfirmConversions=False, ReadOnly=False,
            AddToRecentFiles=False, Visible=False, NoEncodingDialog=True,
        )
        document.Fields.Update()
        for contents in document.TablesOfContents:
            contents.Update()
        document.Repaginate()
        for contents in document.TablesOfContents:
            contents.UpdatePageNumbers()
        document.Save()
        document.ExportAsFixedFormat(os.path.abspath(pdf_path), 17, OpenAfterExport=False)
    finally:
        if document is not None:
            document.Close(SaveChanges=False)
        if word is not None:
            word.Quit()
        pythoncom.CoUninitialize()


def write_build_manifest():
    """Record content hashes; Git checkout times do not indicate stale output."""
    root = Path(ROOT)
    paths = {root / "build/build.py", Path(TEMPLATE)}
    for pattern in ("sections/*.md", "uml/*.puml", "uml/*.iuml", "uml/*.png"):
        paths.update(root.glob(pattern))
    inputs = {}
    for path in sorted(paths):
        content = path.read_bytes()
        if path.suffix in {".md", ".py", ".puml", ".iuml"}:
            content = content.replace(b"\r\n", b"\n")
        inputs[path.relative_to(root).as_posix()] = hashlib.sha256(content).hexdigest()
    outputs = {Path(path).name: hashlib.sha256(Path(path).read_bytes()).hexdigest()
               for path in (OUT_DOCX, OUT_PDF)}
    Path(OUT_MANIFEST).write_text(
        json.dumps({"version": 1, "inputs": inputs, "outputs": outputs}, indent=2) + "\n",
        encoding="utf-8",
    )


def main():
    final = "--final" in sys.argv
    use_word = "--word" in sys.argv or (os.name == "nt" and not shutil.which("soffice"))
    if "--no-uml" not in sys.argv:
        render_uml()
    with tempfile.TemporaryDirectory() as tmp:
        doc = docx.Document(TEMPLATE)
        fill_cover_and_strip(doc)
        render_markdown(doc, collect_markdown(final))
        fix_headers(doc)
        tidy_tables_and_captions(doc)
        doc.save(OUT_DOCX)

        if use_word:
            to_pdf_word(OUT_DOCX, OUT_PDF)
            write_build_manifest()
            print("built", OUT_DOCX, "and", OUT_PDF, "using Word")
            return

        # second pass: page numbers in the table of contents
        pdf = to_pdf(OUT_DOCX, tmp)
        doc = docx.Document(OUT_DOCX)
        entries = [tuple(x.strip() for x in p.text.split("\t")[:2]) for p in toc_entries(doc)]
        set_toc_pages(doc, heading_pages(pdf, entries))
        doc.save(OUT_DOCX)
        shutil.copy(to_pdf(OUT_DOCX, tmp), OUT_PDF)
    write_build_manifest()
    print("built", OUT_DOCX, "and", OUT_PDF)


if __name__ == "__main__":
    main()
