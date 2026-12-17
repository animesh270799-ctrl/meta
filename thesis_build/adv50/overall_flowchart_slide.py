"""Add a detailed overall methodological flowchart slide (native shapes, editable) to the
2026-27 advisory-committee deck, right after the existing 'Overall methodology' slide.

python3 overall_flowchart_slide.py IN.pptx OUT_DECK.pptx OUT_ONE_SLIDE.pptx
"""
import sys, copy
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC, OUT, ONE = sys.argv[1], sys.argv[2], sys.argv[3]
FONT = "Times New Roman"
NAVY = "1F3864"
# (fill, line/text) pairs used in the deck
BLUE, YEL, GRN, PUR, TEAL, GREY = ("E3EDF7", "1F4E79"), ("FFF4D9", "8A6100"), ("E8F3E9", "2E7D32"), ("EFE7F6", "5B2C83"), ("E2F1F1", "1D6B6B"), ("F5F7FB", "1F3864")
ARROW = "595959"

prs = Presentation(SRC)
ref = prs.slides[18]                                    # existing 'Overall methodology' (slide 19)
assert ref.placeholders[103].text_frame.text.strip() == "Overall methodology", ref.placeholders[103].text_frame.text
s = prs.slides.add_slide(prs.slide_layouts[3])          # CONTENT layout, as slide 19
s.placeholders[103].text_frame.text = "Overall methodological flowchart (season 2026-27)"
for sp in ref.shapes._spTree.iterchildren():            # same slide-number placeholder as slide 19
    if sp.tag == qn("p:sp") and "Slide Number" in (sp.find(".//" + qn("p:cNvPr")).get("name") or ""):
        s.shapes._spTree.append(copy.deepcopy(sp))


def rgb(h): return RGBColor.from_string(h)


def run(p, text, size, bold=False, color=NAVY, italic=False):
    r = p.add_run(); r.text = text
    f = r.font; f.name = FONT; f.size = Pt(size); f.bold = bold; f.italic = italic; f.color.rgb = rgb(color)
    return r


def bullet(p, char="▪"):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", "120650"); pPr.set("indent", "-120650")
    bf = etree.SubElement(pPr, qn("a:buFont")); bf.set("typeface", "Arial")
    bc = etree.SubElement(pPr, qn("a:buChar")); bc.set("char", char)


def box(x, y, w, h, col, head=None, lines=(), hsize=12, bsize=11, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        shape=MSO_SHAPE.RECTANGLE, bullets=False, name=None, solid=False, lw=1.0):
    fill, line = col
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: sh.name = name
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(line if solid else fill)
    sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for side in ("left", "right"): setattr(tf, "margin_" + side, Inches(0.06))
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    first = True
    txtcol = "FFFFFF" if solid else line
    if head:
        p = tf.paragraphs[0]; p.alignment = align; run(p, head, hsize, True, txtcol); first = False
    for ln in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
        p.alignment = align
        if bullets:
            bullet(p); p.space_before = Pt(2)
        if isinstance(ln, tuple):                       # (bold lead, rest)
            run(p, ln[0], bsize, True, txtcol); run(p, ln[1], bsize, False, "262626" if not solid else "FFFFFF")
        else:
            run(p, ln, bsize, False, "262626" if not solid else "FFFFFF")
    return sh


def arrow(x1, y1, x2, y2, head=True, color=ARROW, w=1.5):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    if head:
        ln = c.line._get_or_add_ln()
        t = etree.SubElement(ln, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return c


def label(x, y, w, h, text, size=10, color=ARROW, bold=True):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; run(p, text, size, bold, color)
    return tb


# ---------------- lane labels (left strip)
X0, XR = 1.32, 12.98                                    # content left / right edge
LANES = [("Data", 1.02, 0.80), ("Processing", 1.98, 0.84), ("Analysis", 3.02, 3.04), ("Outputs", 6.24, 0.62)]
for t, y, h in LANES:
    box(0.35, y, 0.88, h, GREY, t, hsize=11, solid=True, name="Lane " + t)

# ---------------- row 1: data collection
DW, DG = (XR - X0 - 4 * 0.12) / 5, 0.12
data = [("Field experiment", "3 varieties × 4 sowing dates; 48 plots (12 healthy + 36 inoculated) → 192 subplots"),
        ("UAV, 4 cameras", "hyperspectral, multispectral, RGB, thermal; 14 dates (baseline + 3 pre- + 10 post-symptomatic)"),
        ("Ground truth", "leaf grades 0–9, 15 leaves per subplot → subplot DI (%) and DI class"),
        ("Support data", "ASD leaf spectra; physiology (10 parameters, 4 dates); IARI station weather"),
        ("Other sites", "net house (48 pots); farmers' fields, Bharatpur (independent test)")]
for i, (h, t) in enumerate(data):
    box(X0 + i * (DW + DG), 1.02, DW, 0.80, GREY, h, [t], hsize=12, bsize=10.5, name="Data " + h)
arrow((X0 + XR) / 2, 1.82, (X0 + XR) / 2, 1.98)

# ---------------- row 2: processing chain
PG = 0.32; PW = (XR - X0 - 3 * PG) / 4
proc = [(BLUE, "UAV image processing", "calibration → mosaics → co-registration → crop mask (NDVI + SAM) → subplot mean"),
        (BLUE, "Features of the 4 cameras", "HS 1056 · MS 58 · RGB 33 · TIR 18: bands, red edge, CR, indices, texture, temperature"),
        (YEL, "Split 7:3 by whole plots", "33 training / 15 test plots (fixed before the first flight); GroupKFold(3) inside training"),
        (YEL, "z-score once", "mean and SD of the training plots, applied to all plots; never scaled again")]
for i, (col, h, t) in enumerate(proc):
    x = X0 + i * (PW + PG)
    box(x, 1.98, PW, 0.84, col, h, [t], hsize=12, bsize=10.5, name="Proc " + h)
    if i < 3:
        arrow(x + PW + 0.02, 2.40, x + PW + PG - 0.02, 2.40)

# ---------------- row 3: three objectives + other levels (right column)
AY, AH = 3.02, 3.04
OG = 0.30; RW = 2.30; OW = (XR - X0 - RW - 0.25 - 2 * OG) / 3
HH = 0.40                                               # objective header height
objs = [(GRN, "Objective 1 – Characterisation", [
            ("Response: ", "mean spectra, r with DI, continuum removal, strata (variety, sowing date, stage)"),
            ("HS optimal bands: ", "R² maps → SHAP → CARS"),
            ("Indices + White Rust Index: ", "|r| > 0.9 filter → ReliefF"),
            ("Texture: ", "PCA → GLCM → mRMR → TTFI"),
            ("VIF < 10 → ", "DSF of each camera and task"),
            ("Physiological basis: ", "plant parameters vs DI and DSF")]),
        (BLUE, "Objective 2 – Detection and severity", [
            ("Tasks: ", "A healthy vs diseased · B DI class · C DI (%)"),
            ("15 sensor sets: ", "4 single, 6 pairs, 4 triplets, all four"),
            ("Fusion: ", "feature, intermediate and decision level"),
            ("ML: ", "SVM/SVR, RF, k-NN, PLS; SFFS + grid search"),
            ("DL: ", "DNN-F1, DNN-F2, DT-EDNet"),
            ("Test once: ", "best model (chosen on training plots) on 15 test plots; macro-F1, R²")]),
        (PUR, "Objective 3 – Pre-symptomatic", [
            ("Latent period: ", "2, 5, 8 DAI; infection confirmed by microscopy or PCR"),
            ("Baseline correction: ", "healthy baseline or own baseline (DAI −1)"),
            ("Selection + fusion: ", "per camera → 15 sensor sets; VIF < 10; SFFS ≤ 10"),
            ("ML: ", "SVM, RF, k-NN, PLS-DA"),
            ("Test per date: ", "sensitivity, specificity, AUC"),
            ("Output: ", "earliest day of detection")])]
cx = []
for i, (col, h, lines) in enumerate(objs):
    x = X0 + i * (OW + OG); cx.append(x + OW / 2)
    box(x, AY, OW, HH, col, h, hsize=12.5, solid=True, name="Obj%d head" % (i + 1))
    box(x, AY + HH, OW, AH - HH, col, None, lines, bsize=11, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
        bullets=True, name="Obj%d body" % (i + 1))
# DSF arrow Objective 1 -> 2
xa = X0 + OW
arrow(xa + 0.02, AY + 1.75, xa + OG - 0.02, AY + 1.75, color=GRN[1], w=2)
label(xa - 0.05, AY + 1.47, OG + 0.10, 0.25, "DSF", 10, GRN[1])
# right column: the same pipeline at other levels
RX = XR - RW
box(RX, AY, RW, HH, TEAL, "Other levels and links", hsize=12, solid=True, name="Other head")
others = [(PUR, "ASD leaf level", "same Objectives 1–3 with graded leaves; split by plot as UAV"),
          (TEAL, "Net house, plant level", "same objectives with 48 pots; split by pots"),
          (GRN, "Staghead severity", "plot level: inflorescence features → severity maps"),
          (YEL, "Epidemiology", "station weather vs disease progress")]
oh = (AH - HH - 3 * 0.08) / 4
for i, (col, h, t) in enumerate(others):
    box(RX, AY + HH + 0.0 + i * (oh + 0.08), RW, oh, col, h, [t], hsize=11.5, bsize=10, name="Other " + h)
# processing -> objectives and other levels (bracket from the z-score box)
yb, xz = 2.92, X0 + 3 * (PW + PG) + PW / 2
arrow(xz, 2.82, xz, yb, head=False)
arrow(cx[0], yb, RX + RW / 2, yb, head=False)
for c in cx + [RX + RW / 2]:
    arrow(c, yb, c, AY)

# ---------------- row 4: outputs
for c in cx:
    arrow(c, AY + AH, c, 6.24)
arrow(RX + RW / 2, AY + AH, RX + RW / 2, 6.24)
box(X0, 6.24, XR - X0, 0.62, GRN, None, [
    ("Outputs: ", "sensitive ranges, White Rust Index and DSF of each camera · best sensor / fusion and model for detection "
                 "and severity · DI and severity maps · earliest pre-symptomatic detection day · frozen models tested in farmers' fields")],
    bsize=11.5, align=PP_ALIGN.LEFT, name="Outputs")

ns = s.notes_slide                                      # notes: copy slide 19's notes body placeholder, then set the text
if ns.notes_text_frame is None:
    body = [sp for sp in ref.notes_slide.shapes if sp.is_placeholder and sp.placeholder_format.type == 2][0]
    ns.shapes._spTree.append(copy.deepcopy(body._element))
ns.notes_text_frame.text = (
    "OVERALL METHODOLOGICAL FLOWCHART\n"
    "PURPOSE – The complete 2026-27 methodology on one slide, from data collection to the outputs; every box is explained "
    "on its own slide (with references).\n"
    "DATA – Field experiment (3 varieties × 4 sowing dates; 12 healthy + 36 inoculated plots; 192 subplots), UAV images of four "
    "cameras on 14 dates, leaf grades → subplot DI, ASD leaf spectra, physiology, station weather, net house and farmers' fields.\n"
    "PROCESSING – Calibration → mosaics → co-registration → crop mask (NDVI > 0.6 and SAM) → mean of the crop pixels per subplot; "
    "features of the four cameras; split 7:3 by whole plots (33 training / 15 test); one z-score with training-plot constants.\n"
    "ANALYSIS – Objective 1 describes the response and selects the disease-specific feature set (DSF) of each camera; the DSF "
    "goes to Objective 2 (15 sensor sets, three fusion levels, ML and DL models, Tasks A, B, C, single test on 15 plots). "
    "Objective 3 detects infected subplots in the latent period (2, 5, 8 DAI) after baseline correction. The same pipeline runs "
    "at leaf level (ASD) and plant level (net house); staghead severity and epidemiology are linked analyses.\n"
    "OUTPUTS – Sensitive ranges, White Rust Index and DSF; best sensor/fusion and model; maps; earliest detection day; "
    "frozen models tested in farmers' fields.")

# notes refer to slides by number ("study described on slide 20", "slides 27–30"): add 1 to every
# reference to slide 20 or later, because the new slide is inserted as slide 20
import re
REF = re.compile(r"([Ss]lides? )(\d+(?:(?:–|, )\d+)*)")
def shift(m):
    return m.group(1) + re.sub(r"\d+", lambda d: str(int(d.group()) + 1) if int(d.group()) >= 20 else d.group(), m.group(2))
nref = 0
for sl in list(prs.slides)[:-1]:
    if not sl.has_notes_slide:
        continue
    for t in sl.notes_slide._element.iter(qn("a:t")):
        if t.text and REF.search(t.text):
            new_t = REF.sub(shift, t.text)
            nref += sum(1 for m in REF.finditer(t.text) for d in re.findall(r"\d+", m.group(2)) if int(d) >= 20)
            t.text = new_t
print("slide numbers shifted in notes:", nref)

# move the new slide right after slide 19
lst = prs.slides._sldIdLst; new = lst[-1]; lst.remove(new); lst.insert(19, new)
prs.save(OUT)

# one-slide copy
one = Presentation(OUT)
lst = one.slides._sldIdLst
for i, sid in reversed(list(enumerate(list(lst)))):
    if i != 19:
        one.part.drop_rel(sid.get(qn("r:id"))); lst.remove(sid)
one.save(ONE)
print("saved", OUT, ONE)
