"""Converts outputs/report.html (limited tag set produced by build_report.py) into a styled .docx with python-docx."""
import os, re, html
from html.parser import HTMLParser
from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
NAVY = RGBColor(0x13, 0x29, 0x4B); BLUE = RGBColor(0x25, 0x7D, 0xE0); GREY = RGBColor(0x5F, 0x63, 0x68)

def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexcol); tcPr.append(s)
def borders(table):
    tbl = table._tbl; tblPr = tbl.tblPr; b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), "4"); x.set(qn("w:color"), "D0D4DA"); b.append(x)
    tblPr.append(b)

class P(HTMLParser):
    def __init__(s, doc):
        super().__init__(convert_charrefs=True); s.d = doc; s.para = None; s.fmt = []; s.cls = []
        s.table = None; s.row = None; s.cell = None; s.cells = []; s.list = None; s.li_n = 0; s.in_th = False; s.tclass = ""; s.widths = []
    def newp(s, style=None):
        tgt = s.cell if s.cell is not None else s.d
        if s.cell is not None and len(s.cell.paragraphs) == 1 and not s.cell.paragraphs[0].text and not s.cell.paragraphs[0].runs:
            s.para = s.cell.paragraphs[0]
        else:
            s.para = tgt.add_paragraph(style=style) if style else tgt.add_paragraph()
        return s.para
    def handle_starttag(s, t, a):
        a = dict(a); c = a.get("class", "")
        if t == "div" and "pb" in c: s.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE); return
        if t in ("h1", "h2", "h3"):
            s.newp(); s.hd = t; s.fmt.append(t); return
        if t == "p":
            s.newp(); s.fmt.append("p." + c);
            if "img" in c: s.para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            return
        if t == "div" and c in ("box",): s.newp(); s.fmt.append("box"); return
        if t == "div": return
        if t in ("ol", "ul"): s.list = t; s.li_n = 0; return
        if t == "li":
            s.li_n += 1; s.newp("List Number" if s.list == "ol" else "List Bullet"); return
        if t == "br":
            if s.para is not None: s.para.add_run().add_break()
            return
        if t in ("b", "strong"): s.fmt.append("b"); return
        if t == "i": s.fmt.append("i"); return
        if t == "table":
            s.rows = []; s.tclass = c; s.widths = []; return
        if t == "tr": s.rows.append([]); return
        if t in ("td", "th"):
            s.rows[-1].append({"th": t == "th", "parts": [], "cls": c, "w": a.get("width")}); s.in_cell = True; return
        if t == "img":
            path = os.path.join(OUT, a["src"].replace("/", os.sep)); w = int(a.get("width", 600))
            if s.para is None: s.newp()
            s.para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            s.para.add_run().add_picture(path, width=Inches(min(w, 640) / 640 * 6.6)); return
    def handle_endtag(s, t):
        if t in ("h1", "h2", "h3", "p") or (t == "div" and s.fmt and s.fmt[-1] == "box"):
            if s.fmt: s.fmt.pop()
            s.para = None; return
        if t in ("b", "strong", "i") and s.fmt: s.fmt.pop(); return
        if t == "li": s.para = None; return
        if t in ("ol", "ul"): s.list = None; return
        if t in ("td", "th"): s.in_cell = False; return
        if t == "table": s.flush_table(); return
    def handle_data(s, data):
        if getattr(s, "rows", None) is not None and getattr(s, "in_cell", False):
            s.rows[-1][-1]["parts"].append((data, "b" in s.fmt, "i" in s.fmt)); return
        if not data.strip() and s.para is None: return
        if s.para is None: s.newp()
        r = s.para.add_run(data)
        top = [f for f in s.fmt if f in ("h1", "h2", "h3") or f.startswith("p.") or f == "box"]
        kind = top[-1] if top else ""
        r.bold = "b" in s.fmt or None; r.italic = "i" in s.fmt or None
        if kind == "h1": r.font.size = Pt(20); r.bold = True; r.font.color.rgb = NAVY
        elif kind == "h2": r.font.size = Pt(14); r.bold = True; r.font.color.rgb = NAVY; s.para.paragraph_format.space_before = Pt(12)
        elif kind == "h3": r.font.size = Pt(11.5); r.bold = True; r.font.color.rgb = NAVY
        elif kind == "p.t": r.font.size = Pt(26); r.bold = True; r.font.color.rgb = NAVY
        elif kind == "p.s": r.font.size = Pt(13); r.font.color.rgb = BLUE
        elif kind in ("p.m", "p.small"): r.font.size = Pt(9 if kind == "p.small" else 10.5); r.font.color.rgb = GREY
        elif kind == "p.ih": r.bold = True; r.font.color.rgb = NAVY; r.font.size = Pt(11)
        elif kind == "box": r.font.size = Pt(10)
        if kind == "box": shade_para(s.para)
    def flush_table(s):
        rows = [r for r in s.rows if r]; s.rows = None
        if not rows: return
        n = max(len(r) for r in rows)
        tb = s.d.add_table(rows=len(rows), cols=n); borders(tb); tb.alignment = WD_TABLE_ALIGNMENT.CENTER; tb.autofit = False
        total = Cm(18.0)
        ws = [float(c["w"].rstrip("%")) if c.get("w") else None for c in rows[0]] + [None] * n
        if all(w for w in ws[:n]): widths = [int(total * w / sum(ws[:n])) for w in ws[:n]]
        else: widths = [int(total / n)] * n
        kpi = "kpi" in s.tclass
        for i, r in enumerate(rows):
            for j, c in enumerate(r):
                cell = tb.cell(i, j); cell.width = widths[j]
                p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
                if kpi: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for k, (txt, b, it) in enumerate(c["parts"]):
                    run = p.add_run(txt); run.font.size = Pt(9 if not kpi else 9); run.bold = b or c["th"] or None; run.italic = it or None
                    if c["th"]: run.font.color.rgb = RGBColor(255, 255, 255)
                    if "k" == c["cls"]: run.bold = True; run.font.color.rgb = NAVY
                if kpi and c["parts"]:
                    p.runs[0].font.size = Pt(15); p.runs[0].bold = True; p.runs[0].font.color.rgb = NAVY
                    for rr in p.runs[1:]: rr.font.size = Pt(7.5); rr.font.color.rgb = GREY
                if c["th"]: shade(cell, "13294B")
                elif c["cls"] == "k": shade(cell, "EEF3FB")
                elif kpi: shade(cell, "F5F6F8")
        s.d.add_paragraph().paragraph_format.space_after = Pt(2)

def shade_para(p):
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:shd")) is None:
        sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "EEF3FB"); pPr.append(sh)

src = open(os.path.join(OUT, "report.html"), encoding="utf-8").read()
body = re.search(r"<body>(.*)</body>", src, re.S).group(1)
# KPI cells hold two divs (value / label): separate them with a space
body = body.replace('</div><div class="l">', ' </div><div class="l">')
doc = Document()
sec = doc.sections[0]; sec.page_height = Cm(29.7); sec.page_width = Cm(21.0)
sec.left_margin = sec.right_margin = Cm(1.6); sec.top_margin = sec.bottom_margin = Cm(1.6)
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5); st.paragraph_format.space_after = Pt(4)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
# cover spacing
for _ in range(6): doc.add_paragraph()
P(doc).feed(body)
# footer page number
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run(); f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); it = OxmlElement("w:instrText"); it.text = "PAGE"; f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
r._r.append(f1); r._r.append(it); r._r.append(f2); r.font.size = Pt(8); r.font.color.rgb = GREY
dst = os.path.join(OUT, "CP_CRM_Analysis_Report.docx"); doc.save(dst); print("wrote", dst)
