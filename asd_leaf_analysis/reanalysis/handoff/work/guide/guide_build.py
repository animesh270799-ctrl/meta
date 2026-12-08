"""Slide guide (Word) for the 60-slide re-analysis deck: every slide in order, with a thumbnail,
the on-slide conclusion, the explanation from the speaker notes and, at the first slide of each step,
the step card of the workbook (concept, why, position, output, alternatives, interview question).

Usage: python3 guide_build.py DECK.pptx OUT.docx [WORKBOOK.xlsx]
"""
import os, re, sys, glob, subprocess, tempfile, shutil
from pptx import Presentation
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DECK, OUT = sys.argv[1], sys.argv[2]
WB = sys.argv[3] if len(sys.argv) > 3 else None
SOFFICE = os.environ.get('SOFFICE_PY', '/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/docx/scripts/office/soffice.py')
NAVY = RGBColor(0x1F, 0x38, 0x64); GREY = RGBColor(0x40, 0x40, 0x40)
FONT = 'Times New Roman'

# ------------------------------------------------------------------ read the deck
prs = Presentation(DECK)
slides = []
for i, s in enumerate(prs.slides, 1):
    texts = [(sh.top, sh.name, sh.text_frame.text.strip()) for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
    title = next((t for top, n, t in sorted(texts) if not n.startswith('Slide Number') and not t.startswith('Conclusion:')), '')
    concl = next((t for _, n, t in texts if t.startswith('Conclusion:')), '')
    notes = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ''
    slides.append(dict(n=i, title=title.split('\n')[0].strip(), concl=re.sub(r'^Conclusion:\s*', '', concl).strip(), notes=notes))
slides[0]['title'] = 'Title slide – ' + slides[0]['title']

# ------------------------------------------------------------------ thumbnails
tmp = tempfile.mkdtemp()
shutil.copy(DECK, os.path.join(tmp, 'deck.pptx'))
subprocess.run([sys.executable, SOFFICE, '--headless', '--convert-to', 'pdf', '--outdir', tmp, os.path.join(tmp, 'deck.pptx')], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=85', '-r', '110', os.path.join(tmp, 'deck.pdf'), os.path.join(tmp, 's')], check=True)
thumbs = sorted(glob.glob(os.path.join(tmp, 's-*.jpg')))
assert len(thumbs) == len(slides), (len(thumbs), len(slides))


# ------------------------------------------------------------------ document helpers
doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = sec.bottom_margin = Cm(1.8)
st = doc.styles['Normal']; st.font.name = FONT; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.05
for name, size, before, after in (('Title', 22, 0, 6), ('Heading 1', 15, 12, 6), ('Heading 2', 12.5, 10, 4)):
    h = doc.styles[name]; h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = NAVY
    rpr = h.element.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
    if rf is None: rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): rf.set(qn(a), FONT)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(after); h.paragraph_format.keep_with_next = True


def para(text='', bold_lead=None, size=None, italic=False, color=None, align=None, after=None, style=None):
    p = doc.add_paragraph(style=style)
    if bold_lead:
        r = p.add_run(bold_lead); r.bold = True; r.font.color.rgb = NAVY
        if size: r.font.size = Pt(size)
    r = p.add_run(text); r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcol); tcPr.append(sh)


def borders(table, color='A6A6A6'):
    tbl = table._tbl; tblPr = tbl.tblPr; b = OxmlElement('w:tblBorders')
    for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        x = OxmlElement(f'w:{e}'); x.set(qn('w:val'), 'single'); x.set(qn('w:sz'), '4'); x.set(qn('w:color'), color); b.append(x)
    tblPr.append(b)


def cell_text(cell, text, bold=False, size=10, color=None):
    cell.text = ''; p = cell.paragraphs[0]; r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(0)
    return p


def simple_table(header, rows, widths):
    t = doc.add_table(rows=1 + len(rows), cols=len(header)); borders(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        c = t.cell(0, j); cell_text(c, h, bold=True, size=10, color=RGBColor(0xFF, 0xFF, 0xFF)); shade(c, '1F3864')
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row): cell_text(t.cell(i, j), str(v), size=9.5)
    for j, w in enumerate(widths):
        for row in t.rows: row.cells[j].width = Cm(w)
    rpr = t.rows[0]._tr.get_or_add_trPr(); h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); rpr.append(h)
    return t


def step_of(title):
    m = re.match(r'^Steps? (\d+(?:\.\d+)?(?:–\d+(?:\.\d+)?)?)\b', title)
    return m.group(1) if m else ''


def step_codes(s):
    """step codes a slide belongs to (the step cards are shown at the first slide of each step)"""
    if s['n'] == 3:
        return ['1', '1.1']                                   # data and design: leaf table and detector joins
    c = step_of(s['title'])
    if '–' in c:
        a, b = c.split('–'); return [a, b]
    return [c] if c else []


# ------------------------------------------------------------------ step cards from the workbook
CARD_FIELDS = [('Concept (what)', 'Concept'), ('Why (justification)', 'Why'), ('Position in the analysis', 'Position'), ('Samples used', 'Samples used'),
               ('How it was done with my data', 'How it was done with my data'), ('Result', 'Result'),
               ('Output → next step', 'Output → next step'), ('Notes / alternatives', 'Notes and alternatives'), ('Interview question', 'Interview question')]
CARDS = {}
if WB:
    import openpyxl
    _wb = openpyxl.load_workbook(WB, read_only=True)
    for _sn in _wb.sheetnames:
        _m = re.match(r'^Step (\d+(?:\.\d+)?)$', _sn)
        if not _m: continue
        _rows = list(_wb[_sn].iter_rows(min_row=1, max_row=30, max_col=2, values_only=True))
        _d = {r[0]: str(r[1]).strip() for r in _rows if r[0] and r[1]}
        CARDS[_m.group(1)] = dict(title=str(_rows[0][0]), **{k: _d.get(k, '') for k, _ in CARD_FIELDS})


LAB = re.compile(r'^([A-Z][A-Z0-9 ,/&()\'\-–]{2,60}?(?: \([A-Za-z0-9 .\-–]{1,30}\))?)\s+–\s+(.*)$', re.S)


def cap(lab):
    m = re.match(r'^(.*?)( \(.*\))?$', lab)
    return m.group(1).capitalize() + (m.group(2) or '')          # text in brackets kept as written (ResNet18, SHAP)


def note_blocks(notes):
    """Split the speaker notes into (LABEL, text) blocks at the upper-case labels."""
    out = []
    for line in [x.strip() for x in notes.split('\n') if x.strip()]:        # every line that starts with a label opens a block
        m = LAB.match(line)
        if m: out.append((cap(m.group(1).strip()), m.group(2).strip()))
        elif out: out[-1] = (out[-1][0], out[-1][1] + '\n' + line)
        else: out.append(('', line))
    return out


# ------------------------------------------------------------------ front matter
doc.add_paragraph('Slide guide', style='Title')
para('Leaf-level re-analysis of the 2025-26 ASD spectra – white rust of Indian mustard (Tasks A and B)', size=14, color=NAVY, after=2)
para(f'How to explain each of the {len(slides)} slides of the presentation, in order', size=12, italic=True, color=GREY, after=10)

doc.add_heading('1. How to use this guide', level=1)
for t in ('Each slide has its own section: a small picture of the slide, its conclusion line (the message the audience should remember) and the explanation.',
          'The explanation follows the labels of the speaker notes: Purpose (why the slide is there), Method or Chart / Table (what is shown and how it was made), '
          'Interpretation (what it means), References (the papers behind the step) and Output (what goes to the next step).',
          'Numbers are the results of this re-analysis (2255 leaves; 1571 training leaves of 33 plots and 684 test leaves of 15 plots). '
          'The test leaves are used only once, in step 7.',
          'At the first slide of each step a step card (from the Excel workbook) repeats the concept, the reason, the position in the analysis, the output, the alternatives and a likely interview question with its answer.',
          'Steps are numbered 1, 1.1, 2, 3, 4, 4.1, 5.1 … 5.7, 6 and 7, as in the Word report and the Excel workbook.',
          'Task A = healthy (grade 0) vs diseased (grade > 0) leaf. Task B = the six leaf grades 0, 1, 3, 5, 7 and 9.',
          'Explain from left to right and top to bottom: title → chart or table → conclusion line.'):
    para('• ' + t, after=2)

doc.add_heading('2. What is new in this version', level=1)
for t in ('Slides 35–36: the six most important indices (ReliefF ranking, Step 5.4) plotted against each other for every class (Task A) and grade (Task B), as a scatter matrix.',
          'Slides 55–56: F1, precision and recall of every class (Task A) and grade (Task B) for all nine models. With unequal classes the F1 of each class shows where a model fails, which overall accuracy hides.',
          'Slides 57–58: F1 by measurement date (11 Feb, 24 Feb, 3 Mar and 13 Mar 2026) with a linear trend and the F1 = 0.8 line.',
          'Slide 59: short discussion; slide 60: conclusions, each linked to its slide.',
          'Steps carry plain numbers (1, 1.1, 2 … 7) in every slide, table and chart; leaf positions L3, L5 and LL keep their names.'):
    para('• ' + t, after=2)

doc.add_heading('3. Outline of the presentation', level=1)
simple_table(['Slide', 'Title', 'Step'], [[s['n'], s['title'], step_of(s['title'])] for s in slides], [1.4, 13.6, 2.0])

doc.add_heading('4. Abbreviations', level=1)
AB = [('ASD', 'ASD FieldSpec spectroradiometer (350–2500 nm), used here with a leaf clip'), ('OA', 'overall accuracy: share of leaves classified correctly'),
      ('BA', 'balanced accuracy: mean of the recall of every class'), ('macro-F1', 'mean F1 of all classes, each class counted equally (main score)'),
      ('precision / recall / F1', 'precision: share of leaves given a class that truly belong to it; recall: share of the leaves of a class that are found; F1: harmonic mean of the two (per class)'),
      ('MCC', 'Matthews correlation coefficient (−1 to 1; 0 = chance)'), ('kappa / QWK', "Cohen's kappa; QWK = quadratic weighted kappa (near misses between grades count less)"),
      ('within one grade', 'share of leaves given the true grade or the next grade class'), ('MAE / AMAE', 'mean absolute error in grade-class steps / mean of the per-class MAE'),
      ('AUC', 'area under the ROC curve (Task A)'), ('CI', '95% confidence interval from 2000 resamples of whole test plots'),
      ('CR', 'continuum removal (band depth relative to the hull)'), ('FD', 'first derivative of reflectance (FD800 = derivative at 800 nm)'),
      ('REP / Dr / SDr', 'red-edge position / height of the derivative peak / sum of the derivative over 680–750 nm'),
      ('NDSI / RSI / WRI', 'best normalised-difference index / best ratio index / White Rust Index NDSI(780, 830) (step 5.3)'),
      ('VI', 'leaf vegetation-index set: top 10% of the ReliefF ranking (three features per task)'), ('OW', 'optimal wavelengths from SHAP-CARS (step 5.2)'),
      ('VIF', 'variance inflation factor (features removed while VIF > 10)'), ('DSF', 'disease-specific feature set: OW + VI after the VIF step'),
      ('JM', 'Jeffries–Matusita distance (0 = identical, 2 = fully separable)'), ('PCA / t-SNE / UMAP', 'principal component analysis / two non-linear projections of the spectra'),
      ('SAM', 'spectral angle mapper: angle between two spectra (0 = same shape)'), ('SFFS', 'sequential floating forward selection of features'),
      ('SVM / RF / k-NN / PLS-DA', 'support vector machine / random forest / k-nearest neighbours / partial least squares discriminant analysis'),
      ('DNN-F1, DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto', 'the five networks (a dense network and four networks for 2-D input)'),
      ('HI / RR / RVSI', 'healthy index (R534 − R698)/(R534 + R698) − 0.5 R704 / reciprocal reflectance 1/R700 / red-edge vegetation stress index (R712 + R752)/2 − R732'),
      ('ARI / PSSRb', 'anthocyanin reflectance index 1/R550 − 1/R700 / pigment-specific simple ratio R800/R635'),
      ('NWI-2 / DWSI-2', 'water index (R970 − R850)/(R970 + R850) / disease water stress index R1660/R550'),
      ('trend, R², day of F1 = 0.8', 'least-squares line of F1 against days after 11 Feb; R² = share of the variation explained; day at which the line reaches 0.8'),
      ('GroupKFold(3)', 'three folds of whole plots: leaves of one plot are never split between folds')]
simple_table(['Term', 'Meaning'], AB, [4.6, 12.4])
doc.add_page_break()

# ------------------------------------------------------------------ one section per slide
doc.add_heading('5. The slides', level=1)
shown = set()
for s, th in zip(slides, thumbs):
    doc.add_heading(f'Slide {s["n"]} – {s["title"]}', level=2)
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = t.cell(0, 0), t.cell(0, 1); c0.width = Cm(10.6); c1.width = Cm(6.4)
    c0.paragraphs[0].add_run().add_picture(th, width=Cm(10.4)); c0.paragraphs[0].paragraph_format.space_after = Pt(0)
    blocks = note_blocks(s['notes'])
    purpose = next((b for l, b in blocks if l.lower() == 'purpose'), '')
    p = c1.paragraphs[0]; r = p.add_run('Message of the slide'); r.bold = True; r.font.color.rgb = NAVY; r.font.size = Pt(10.5)
    p.paragraph_format.space_after = Pt(2)
    p = c1.add_paragraph(); r = p.add_run(s['concl'] or purpose); r.font.size = Pt(10.5); p.paragraph_format.space_after = Pt(4)
    stp = step_of(s['title'])
    if stp:
        p = c1.add_paragraph(); r = p.add_run('Step: '); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = NAVY
        r = p.add_run(stp); r.font.size = Pt(10)
    for row in t.rows:
        for c in row.cells:
            tcPr = c._tc.get_or_add_tcPr(); va = OxmlElement('w:vAlign'); va.set(qn('w:val'), 'top'); tcPr.append(va)
    for lab, txt in blocks:
        lines = [x.strip() for x in txt.split('\n') if x.strip()]
        para(lines[0], bold_lead=(lab + ' – ') if lab else None, after=2)
        for x in lines[1:]: para(x, after=2)
    for code in step_codes(s):
        if code in shown or code not in CARDS: continue
        shown.add(code); cd = CARDS[code]
        para(cd['title'], bold_lead='Step card – ', size=11, after=2).paragraph_format.keep_with_next = True
        rows = [(lab, cd[k]) for k, lab in CARD_FIELDS if cd[k]]
        ct = doc.add_table(rows=len(rows), cols=2); borders(ct); ct.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, (lab, txt) in enumerate(rows):
            cell_text(ct.cell(i, 0), lab, bold=True, size=9.5, color=NAVY); shade(ct.cell(i, 0), 'DCE6F2')
            c = ct.cell(i, 1)
            if lab == 'Interview question' and '→' in txt:
                q, a = txt.split('→', 1)
                p = cell_text(c, 'Q: ' + q.strip(), bold=True, size=9.5)
                p2 = c.add_paragraph(); r = p2.add_run('A: ' + a.strip()); r.font.size = Pt(9.5); p2.paragraph_format.space_after = Pt(0)
            else:
                lines = [x.strip() for x in txt.split('\n') if x.strip()]
                cell_text(c, lines[0], size=9.5)
                for x in lines[1:]:
                    p2 = c.add_paragraph(); r = p2.add_run(x); r.font.size = Pt(9.5); p2.paragraph_format.space_after = Pt(0)
        for j, w in enumerate((3.4, 13.6)):
            for row in ct.rows: row.cells[j].width = Cm(w)
        para('', after=2)

doc.core_properties.title = 'Slide guide – ASD 2025-26 leaf re-analysis (Tasks A and B)'
doc.core_properties.author = ''
doc.save(OUT)
shutil.rmtree(tmp, ignore_errors=True)
print('saved', OUT, len(slides), 'slides;', len(shown), 'step cards:', sorted(shown, key=lambda c: [float(x) for x in c.split('.')]))
