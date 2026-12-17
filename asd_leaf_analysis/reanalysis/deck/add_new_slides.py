"""Second pass on the 53-slide re-analysis deck (8 Dec 2026):
- 2 scatter-matrix slides (six most important indices, native XY charts) after the Step 5.4 results;
- per-class F1 (Tasks A and B), F1 by measurement date (A and B) and a short Discussion after the low-severity check;
- 'Main findings' becomes 'Conclusions';
- step codes L1 … L7 → 1 … 7 in every slide, chart and note; slide references and slide numbers updated.
Usage: RERUN=<rerun dir> python3 add_new_slides.py deck53.pptx deck60.pptx"""
import copy
import os
import re
import sys

import numpy as np
import pandas as pd
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_AXIS_CROSSES, XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

RERUN = os.environ['RERUN']
sys.path.insert(0, RERUN)
import content as C          # noqa: E402
from renum import ren        # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
NEW = os.path.join(RERUN, 'out', 'new')
prs = Presentation(SRC)
SL = list(prs.slides)
assert len(SL) == 53, len(SL)
TPL = SL[51]                                  # low-severity slide: title (2), conclusion box (5) and text (6), number (25)
NAVY, DARK, GRID = '1F3864', '1A1A1A', 'D9D9D9'
GC = ['1a9641', '74c476', 'd4a106', 'f4845f', 'd7301f', '7f0000']
COLA = {'healthy': '1a9641', 'diseased': 'd7301f'}
MC = {'SVM': '1f77b4', 'RF': '2ca02c', 'k-NN': 'ff7f0e', 'PLS-DA': '9467bd', 'DNN-F1': '8c564b', 'DT-EDNet': 'd62728',
      'EfficientNet-B0': 'e377c2', 'ResNet18': '7f7f7f', 'ConvNeXt V2-Atto': '17becf'}
CHOSEN = {'A': 'DNN-F1', 'B': 'ResNet18'}
GRADES = [0, 1, 3, 5, 7, 9]


# ---------------------------------------------------------------- basic helpers
def shp(slide, sid):
    return next(sh for sh in slide.shapes if sh.shape_id == sid)


def next_id(slide):
    return max(int(x) for x in slide.shapes._spTree.xpath('.//p:cNvPr/@id')) + 1


def set_runs(p, *texts):
    runs = p.runs
    for r, t in zip(runs, texts):
        r.text = t
    for r in runs[len(texts):]:
        r._r.getparent().remove(r._r)


def new_slide(title, concl):
    sl = prs.slides.add_slide(TPL.slide_layout)
    for ph in list(sl.placeholders):
        ph._element.getparent().remove(ph._element)
    for sid in (2, 25, 5, 6):
        el = copy.deepcopy(shp(TPL, sid)._element)
        el.find('.//' + qn('p:cNvPr')).set('id', str(next_id(sl)))
        sl.shapes._spTree.append(el)
    set_runs(sl.shapes[0].text_frame.paragraphs[0], title)
    set_runs(sl.shapes[3].text_frame.paragraphs[0], 'Conclusion: ', concl)
    return sl


def textbox(sl, x, y, w, h, paras, size=11, anchor=None):
    """paras: list of paragraphs; a paragraph is a str or a list of (text, bold, colour)"""
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    if anchor:
        tf.vertical_anchor = anchor
    for k, item in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        parts = item if isinstance(item, list) else [(item, False, DARK)]
        for text, bold, col in parts:
            r = p.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.name = 'Calibri'
            r.font.color.rgb = RGBColor.from_string(col)
        p.space_after = Pt(3)
    return tb


# ---------------------------------------------------------------- table (clones the deck's table style, slide 49)
_tpl = shp(SL[48], 86)._element
_tr = _tpl.xpath('.//a:tr')
TC_HEAD, TC_BODY = _tr[0].xpath('a:tc')[0], [_tr[1].xpath('a:tc')[0], _tr[2].xpath('a:tc')[0]]


def _cell(tpl, value, sz, bold=False, align=None, fill=None):
    tc = copy.deepcopy(tpl)
    p = tc.find('.//' + qn('a:p'))
    rs = p.findall(qn('a:r'))
    r0 = rs[0]
    for r in rs[1:]:
        p.remove(r)
    r0.find(qn('a:t')).text = value
    rpr = r0.find(qn('a:rPr'))
    rpr.set('sz', str(sz))
    if bold:
        rpr.set('b', '1')
    elif 'b' in rpr.attrib and tpl is not TC_HEAD:
        del rpr.attrib['b']
    end = p.find(qn('a:endParaRPr'))
    if end is not None:
        end.set('sz', str(sz))
    ppr = p.find(qn('a:pPr'))
    if ppr is None:
        ppr = etree.SubElement(p, qn('a:pPr'))
        p.insert(0, ppr)
    if align:
        ppr.set('algn', align)
    elif 'algn' in ppr.attrib and tpl is not TC_HEAD:
        del ppr.attrib['algn']
    if fill:
        for c in tc.find(qn('a:tcPr')).xpath('a:solidFill/a:srgbClr'):
            c.set('val', fill)
    return tc


def table(sl, x, y, widths, rows, sz=1000, hsz=1000, name='table', fills=None, bold_rows=()):
    gf = copy.deepcopy(_tpl)
    nv = gf.find('.//' + qn('p:cNvPr'))
    nv.set('id', str(next_id(sl)))
    nv.set('name', name)
    gf.find('.//' + qn('a:off')).set('x', str(Inches(x)))
    gf.find('.//' + qn('a:off')).set('y', str(Inches(y)))
    gf.find('.//' + qn('a:ext')).set('cx', str(Inches(sum(widths))))
    gf.find('.//' + qn('a:ext')).set('cy', str(Inches(0.3 * len(rows))))
    tbl = gf.find('.//' + qn('a:tbl'))
    grid = tbl.find(qn('a:tblGrid'))
    for g in list(grid):
        grid.remove(g)
    for tr in tbl.findall(qn('a:tr')):
        tbl.remove(tr)
    for w in widths:
        etree.SubElement(grid, qn('a:gridCol')).set('w', str(Inches(w)))
    for i, row in enumerate(rows):
        tr = etree.SubElement(tbl, qn('a:tr'))
        tr.set('h', str(Inches(0.28)))
        for j, val in enumerate(row):
            if i == 0:
                tr.append(_cell(TC_HEAD, val, hsz, bold=True, align='ctr'))
            else:
                f = fills[i - 1][j] if fills else None
                tr.append(_cell(TC_BODY[(i - 1) % 2], val, sz, bold=(j == 0 and i in bold_rows) or (i in bold_rows),
                                align=('l' if j == 0 else 'ctr'), fill=f))
    sl.shapes._spTree.append(gf)
    return gf


def heat(v):
    """F1 0 … 1 → light red – yellow – light green (blended with white for readable text)"""
    if v != v:
        return 'F2F2F2'
    stops = [(0.0, (215, 48, 39)), (0.5, (254, 224, 139)), (1.0, (26, 152, 80))]
    v = min(max(v, 0), 1)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if v <= b:
            t = (v - a) / (b - a)
            c = [ca[k] + t * (cb[k] - ca[k]) for k in range(3)]
            break
    c = [int(round(0.55 * x + 0.45 * 255)) for x in c]
    return '%02X%02X%02X' % tuple(c)


# ---------------------------------------------------------------- chart helpers
def base_chart(ch, title=None, size=9):
    ch.font.name = 'Calibri'
    ch.font.size = Pt(size)
    ch.font.color.rgb = RGBColor.from_string('404040')
    if title:
        ch.has_title = True
        tf = ch.chart_title.text_frame
        tf.text = title
        r = tf.paragraphs[0].runs[0]
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = RGBColor.from_string(NAVY)
    else:
        ch.has_title = False
    rc = ch._chartSpace.find(qn('c:roundedCorners'))
    if rc is None:
        rc = etree.SubElement(ch._chartSpace, qn('c:roundedCorners'))
        ch._chartSpace.insert(0, rc)
    rc.set('val', '0')


def axis(ax, title=None, lo=None, hi=None, unit=None, fmt=None, grid=True, labels=True, size=9):
    if title:
        ax.has_title = True
        ax.axis_title.text_frame.text = title
        r = ax.axis_title.text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(size)
        r.font.bold = False
    if lo is not None:
        ax.minimum_scale = lo
    if hi is not None:
        ax.maximum_scale = hi
    if unit:
        ax.major_unit = unit
    if fmt:
        ax.tick_labels.number_format = fmt
        ax.tick_labels.number_format_is_linked = False
    ax.has_major_gridlines = grid
    if grid:
        ax.major_gridlines.format.line.color.rgb = RGBColor.from_string(GRID)
        ax.major_gridlines.format.line.width = Pt(0.5)
    ax.format.line.color.rgb = RGBColor.from_string('A6A6A6')
    ax.tick_labels.font.size = Pt(size - 1)
    if not labels:
        ax.tick_label_position = XL_TICK_LABEL_POSITION.NONE
        ax.major_tick_mark = XL_TICK_MARK.NONE


def alpha(ser_marker_fill_el, a):
    for c in ser_marker_fill_el.xpath('.//a:srgbClr'):
        for old in c.findall(qn('a:alpha')):
            c.remove(old)
        etree.SubElement(c, qn('a:alpha')).set('val', str(int(a * 1000)))


def manual_layout(ch, x, y, w, h):
    pa = ch._chartSpace.find('.//' + qn('c:plotArea'))
    lay = pa.find(qn('c:layout'))
    if lay is None:
        lay = etree.SubElement(pa, qn('c:layout'))
        pa.insert(0, lay)
    for c in list(lay):
        lay.remove(c)
    ml = etree.SubElement(lay, qn('c:manualLayout'))
    for tag, val in (('layoutTarget', 'inner'), ('xMode', 'edge'), ('yMode', 'edge'), ('x', x), ('y', y), ('w', w), ('h', h)):
        etree.SubElement(ml, qn('c:' + tag)).set('val', str(val))


def nice(lo, hi, n=4):
    span = (hi - lo) or abs(hi) or 1
    raw = span / n
    mag = 10 ** np.floor(np.log10(raw))
    step = min([1, 2, 2.5, 5, 10], key=lambda s: abs(s * mag - raw)) * mag
    a, b = np.floor(lo / step) * step, np.ceil(hi / step) * step
    dec = int(max(0, -np.floor(np.log10(step)) + (1 if (step / mag) == 2.5 else 0)))
    return float(a), float(b), float(step), ('0' if dec == 0 else '0.' + '0' * dec)


def line_fmt(ser, color, width=1.5, dash=None, marker=None, msize=6):
    ser.format.line.color.rgb = RGBColor.from_string(color)
    ser.format.line.width = Pt(width)
    if dash:
        ser.format.line.dash_style = dash
    ser.smooth = False
    if marker:
        ser.marker.style = marker
        ser.marker.size = msize
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = RGBColor.from_string(color)
        ser.marker.format.line.color.rgb = RGBColor.from_string(color)
    else:
        ser.marker.style = XL_MARKER_STYLE.NONE


def legend(ch, pos=XL_LEGEND_POSITION.BOTTOM, size=8):
    ch.has_legend = True
    ch.legend.position = pos
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(size)


# ================================================================= 1. scatter-matrix slides
TOP = {t: pd.read_csv(f'{NEW}/top_indices_{t}.csv') for t in 'AB'}
SC = {t: pd.read_csv(f'{NEW}/scatter_{t}.csv') for t in 'AB'}
SHORT = {'WRI': 'White Rust Index NDSI(780, 830)', 'HI': 'healthy index (R534 − R698)/(R534 + R698) − 0.5 R704',
         'REP': 'red-edge position (nm), maximum of the first derivative', 'RR': 'reciprocal reflectance 1/R700',
         'NWI-2': 'water index (R970 − R850)/(R970 + R850)', 'DWSI-2': 'disease water stress index R1660/R550',
         'RSI_best': 'best ratio index of Step 5.3', 'RVSI': 'red-edge vegetation stress index (R712 + R752)/2 − R732',
         'ARI': 'anthocyanin reflectance index 1/R550 − 1/R700', 'PSSRb': 'pigment-specific simple ratio R800/R635'}


def check_short():
    for f, d in SHORT.items():
        full = C.IDX_DESC.get(f, '')
        assert full, f
    return True


check_short()
GX, GY, GW, GH = 0.40, 1.00, 8.00, 5.10        # grid area
CW, CH = GW / 6, GH / 6


def scatter_slide(t):
    idx = TOP[t].feature.tolist()
    s = SC[t]
    if t == 'A':
        groups = [('diseased (grade > 0)', s['class'] == 'diseased', COLA['diseased']), ('healthy (grade 0)', s['class'] == 'healthy', COLA['healthy'])]
        concl = ('Healthy leaves sit at the high end of WRI, HI and REP; diseased leaves spread towards lower values and overlap '
                 'the healthy cloud – no single pair separates the classes, so a multivariate model is needed.')
        title = 'Step 5.4 results: the six most important indices by class – Task A'
    else:
        groups = [(f'grade {g}', s.grade == g, GC[k]) for k, g in reversed(list(enumerate(GRADES)))]
        concl = ('Grades form a gradient along REP, RVSI, RR and PSSRb, but neighbouring grades overlap (JM 0.43–0.89); '
                 'the two ARI branches are the 13 March leaves (upper) and the three earlier dates.')
        title = 'Step 5.4 results: the six most important indices by grade – Task B'
    sl = new_slide(title, concl)
    rng = {f: nice(s[f].min(), s[f].max(), 3) for f in idx}
    for i in range(6):
        # diagonal: the index name
        bx = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(GX + i * CW + 0.08), Inches(GY + i * CH + 0.18), Inches(CW - 0.16), Inches(CH - 0.36))
        bx.fill.solid()
        bx.fill.fore_color.rgb = RGBColor.from_string('EAF1F8')
        bx.line.color.rgb = RGBColor.from_string(NAVY)
        bx.line.width = Pt(0.75)
        tf = bx.text_frame
        tf.text = idx[i]
        r = tf.paragraphs[0].runs[0]
        r.font.size, r.font.bold, r.font.name = Pt(12), True, 'Calibri'
        r.font.color.rgb = RGBColor.from_string(NAVY)
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bx.name = f'name {idx[i]}'
        for j in range(i):
            cd = XyChartData()
            for name, mk, col in groups:
                se = cd.add_series(name)
                for a, b in zip(s.loc[mk, idx[j]].values, s.loc[mk, idx[i]].values):
                    se.add_data_point(float(a), float(b))
            gf = sl.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(GX + j * CW), Inches(GY + i * CH), Inches(CW), Inches(CH), cd)
            gf.name = f'{idx[i]} vs {idx[j]}'
            ch = gf.chart
            base_chart(ch, None, size=6)
            ch.has_legend = False
            for ser, (name, mk, col) in zip(ch.plots[0].series, groups):
                ser.marker.style = XL_MARKER_STYLE.CIRCLE
                ser.marker.size = 2
                ser.marker.format.fill.solid()
                ser.marker.format.fill.fore_color.rgb = RGBColor.from_string(col)
                alpha(ser.marker.format.fill._xPr, 45)
                ser.marker.format.line.fill.background()
                ser.format.line.fill.background()
            lo, hi, st, fm = rng[idx[j]]
            axis(ch.category_axis, None, lo, hi, st, fm, grid=False, labels=(i == 5), size=6)
            lo, hi, st, fm = rng[idx[i]]
            axis(ch.value_axis, None, lo, hi, st, fm, grid=False, labels=(j == 0), size=6)
            ch.category_axis.crosses = XL_AXIS_CROSSES.MINIMUM
            ch.value_axis.crosses = XL_AXIS_CROSSES.MINIMUM
            manual_layout(ch, 0.24, 0.04, 0.72, 0.72)
    # right panel: legend, indices, how to read
    paras = [[('Points = all 2255 leaves', True, NAVY)]]
    for name, mk, col in reversed(groups):
        paras.append([('●  ', True, col), (f'{name} ({int(mk.sum())} leaves)', False, DARK)])
    textbox(sl, 8.65, 1.00, 4.25, 2.0 if t == 'B' else 0.9, paras, size=11)
    paras = [[('The six indices (ReliefF rank, weight, r with grade)', True, NAVY)]]
    for _, x in TOP[t].iterrows():
        paras.append([(f"{int(x['rank'])}. {x.feature}: ", True, DARK), (f"{SHORT[x.feature]}; {x.weight:.3f}; r\u00a0" + f'{x.r_with_grade:+.2f}'.replace('-', '−'), False, DARK)])
    textbox(sl, 8.65, 3.05 if t == 'B' else 2.0, 4.25, 2.6, paras, size=10)
    textbox(sl, 8.65, 5.35, 4.25, 0.75, [[('Read: ', True, NAVY), ('each small chart = one pair of indices (x below, y left); healthy points drawn last. As Mahlein et al. (2010).', False, DARK)]], size=9.5)
    return sl


sc_A, sc_B = scatter_slide('A'), scatter_slide('B')

# ================================================================= 2. per-class F1 slides
PC = {t: C.per_class(t) for t in 'AB'}
NC = {t: pd.read_csv(f'{NEW}/per_class_n_{t}.csv') for t in 'AB'}


def f3(v):
    return '–' if v != v else f'{v:.3f}'


def perclass_slide(t):
    T = PC[t]
    cls = [c for c in T.columns if c.startswith('F1 ')]
    n = NC[t]['test leaves'].tolist()
    ch_name = CHOSEN[t]
    if t == 'A':
        h, d = T['F1 healthy'], T['F1 diseased']
        c = T[T.chosen].iloc[0]
        concl = (f'Every model finds diseased leaves better (F1 {d.min():.2f}–{d.max():.2f}) than healthy ones ({h.min():.2f}–{h.max():.2f}); '
                 f'{ch_name}: {c["F1 healthy"]:.2f} healthy, {c["F1 diseased"]:.2f} diseased. Macro-F1 counts both classes equally.')
        title = 'Step 7 results: Task A – F1 of each class'
    else:
        g0, g1 = T['F1 grade 0'], T['F1 grade 1']
        rest = T[['F1 grade 3', 'F1 grade 5', 'F1 grade 7', 'F1 grade 9']].values
        concl = (f'Grade 0 is found best (F1 {g0.min():.2f}–{g0.max():.2f}), grade 1 moderately ({g1.min():.2f}–{g1.max():.2f}), '
                 f'grades 3–9 poorly ({rest.min():.2f}–{rest.max():.2f}); no model is best for every grade.')
        title = 'Step 7 results: Task B – F1 of each grade'
    sl = new_slide(title, concl)
    head = ['Model'] + ([f'{c[3:]} (n {k})' for c, k in zip(cls, n)] if t == 'A' else [c[3:] for c in cls]) + ['macro-F1']
    rows = [head]
    fills = []
    for _, x in T.iterrows():
        rows.append([x.model + (' ★' if x.chosen else '')] + [f3(x[c]) for c in cls] + [f3(x['macro-F1'])])
        fills.append([None] + [heat(x[c]) for c in cls] + [heat(x['macro-F1'])])
    bold = [k + 1 for k, ch in enumerate(T.chosen) if ch]
    if t == 'A':
        widths = [2.0, 1.35, 1.35, 1.2]
        table(sl, 0.40, 1.10, widths, rows, sz=1100, hsz=1000, name='per-class F1', fills=fills, bold_rows=bold)
        note_y = 4.25
        # clustered bar chart
        cd = CategoryChartData()
        cd.categories = [m for m in T.model]
        for c in cls:
            cd.add_series(c[3:], [round(float(v), 3) for v in T[c]])
        gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.55), Inches(1.0), Inches(6.35), Inches(5.1), cd)
        ch = gf.chart
        base_chart(ch, 'F1 of each class, every model (test leaves)')
        for ser, c in zip(ch.plots[0].series, cls):
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = RGBColor.from_string(COLA[c[3:]])
        ch.plots[0].gap_width = 60
        ch.plots[0].overlap = -10
        axis(ch.value_axis, 'F1', 0, 1, 0.2, '0.0')
        ch.category_axis.tick_labels.font.size = Pt(8)
        ch.category_axis.format.line.color.rgb = RGBColor.from_string('A6A6A6')
        legend(ch, XL_LEGEND_POSITION.TOP, 9)
    else:
        widths = [1.85] + [0.82] * 6 + [0.85]
        table(sl, 0.40, 1.10, widths, rows, sz=1000, hsz=900, name='per-class F1', fills=fills, bold_rows=bold)
        note_y = 4.25
        cd = CategoryChartData()
        cd.categories = [str(g) for g in GRADES]
        for _, x in T.iterrows():
            cd.add_series(x.model, [round(float(x[c]), 3) for c in cls])
        gf = sl.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(8.05), Inches(1.0), Inches(4.85), Inches(5.1), cd)
        ch = gf.chart
        base_chart(ch, 'F1 by grade, every model')
        for ser, (_, x) in zip(ch.plots[0].series, T.iterrows()):
            line_fmt(ser, MC[x.model], 3.0 if x.chosen else 1.0, marker=XL_MARKER_STYLE.CIRCLE, msize=7 if x.chosen else 4)
        axis(ch.value_axis, 'F1', 0, 1, 0.2, '0.0')
        axis(ch.category_axis, 'grade', grid=False)
        legend(ch, XL_LEGEND_POSITION.BOTTOM, 7)
    textbox(sl, 0.40, note_y, sum(widths), 1.8,
            [[('★ ', True, NAVY), (f'= chosen before the test (best inner score: {ch_name}). ', False, DARK),
              ('Colour: ', True, NAVY), ('green = high F1, red = low F1.', False, DARK)],
             *([[('Test leaves: ', True, NAVY), (', '.join(f'{c[3:]} {k}' for c, k in zip(cls, n)) + '.', False, DARK)]] if t == 'B' else []),
             [('F1 of a class ', True, NAVY), ('= 2·precision·recall / (precision + recall): it is low when a model misses the class (recall) or '
                                              'wrongly assigns other leaves to it (precision). Macro-F1 = mean of the class F1 values.', False, DARK)]],
            size=10.5)
    return sl


pc_A, pc_B = perclass_slide('A'), perclass_slide('B')

# ================================================================= 3. F1 by date slides
BD = {t: C.by_date(t) for t in 'AB'}
TR = {t: C.trend(t) for t in 'AB'}
DATES = sorted(BD['A'].date.unique())
XD = {d: int(BD['A'][BD['A'].date == d].days_after_first.iloc[0]) for d in DATES}
LBL = {'2026-02-11': '11 Feb', '2026-02-24': '24 Feb', '2026-03-03': '3 Mar', '2026-03-13': '13 Mar'}
XT = 'days after 11 Feb 2026 (' + ', '.join(f'{LBL[d]} = {XD[d]}' for d in DATES[1:]) + ')'


def ref_line(cd):
    s = cd.add_series('F1 = 0.8')
    s.add_data_point(0, 0.8)
    s.add_data_point(30, 0.8)


def date_slide(t):
    D = BD[t]
    order = list(dict.fromkeys(D.model))
    nn = [int(D[D.date == d].n.iloc[0]) for d in DATES]
    ch_name = CHOSEN[t]
    tr = TR[t][TR[t].chosen]
    c = D[D.model == ch_name]
    if t == 'A':
        x = tr[tr.measure == 'F1 diseased'].iloc[0]
        hv = c['F1 healthy']
        dv = c['F1 diseased'].values
        concl = (f'{ch_name}: diseased-class F1 rose from {dv[0]:.2f} (11 Feb, mostly grade 1) to {dv[1:].min():.2f}–{dv[1:].max():.2f}; '
                 f'trend {x.slope_per_day:+.3f} per day (R² {x.R2:.2f}), F1 0.8 reached about day {x.day_trend_reaches_0_8:.0f}; '
                 f'healthy F1 {hv.min():.2f}–{hv.max():.2f}, no trend.')
        title = 'Step 7 results: Task A – F1 by measurement date'
    else:
        best = D[D.model.isin(['RF', ch_name])].macro_F1
        concl = (f'Macro-F1 of the best models stays {best.min():.2f}–{best.max():.2f} on every date (no clear trend); '
                 f'grade 1 is found best early (F1 {c["F1 grade 1"].iloc[0]:.2f} on 11 Feb); few leaves per grade and date, so indicative only.')
        title = 'Step 7 results: Task B – F1 by measurement date'
    sl = new_slide(title, concl)
    # left: macro-F1 of every model
    cd = XyChartData()
    for m in order:
        s = cd.add_series(m + (' (chosen)' if m == ch_name else ''))
        for d in DATES:
            s.add_data_point(XD[d], round(float(D[(D.model == m) & (D.date == d)].macro_F1.iloc[0]), 3))
    ref_line(cd)
    gf = sl.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(0.40), Inches(1.0), Inches(6.15), Inches(5.1), cd)
    ch = gf.chart
    base_chart(ch, 'macro-F1 of every model by date (n = ' + ', '.join(map(str, nn)) + ')')
    sers = list(ch.plots[0].series)
    for ser, m in zip(sers, order):
        line_fmt(ser, MC[m], 3.0 if m == ch_name else 1.0, marker=XL_MARKER_STYLE.CIRCLE, msize=7 if m == ch_name else 4)
    line_fmt(sers[-1], 'C0392B', 1.25, dash=MSO_LINE_DASH_STYLE.DASH)
    axis(ch.category_axis, XT, 0, 30, 5, '0', grid=False, size=8)
    axis(ch.value_axis, 'macro-F1 (classes present on the date)', 0, 1, 0.2, '0.0')
    legend(ch, XL_LEGEND_POSITION.BOTTOM, 7)
    # right: F1 of each class of the chosen model, with linear trends
    cls = [k for k in D.columns if k.startswith('F1 ')]
    cols = [COLA['healthy'], COLA['diseased']] if t == 'A' else GC
    cd = XyChartData()
    trend_rows = []
    for k, col in zip(cls, cols):
        s = cd.add_series(k[3:])
        pts = [(XD[d], float(c[c.date == d][k].iloc[0])) for d in DATES if c[c.date == d][k].notna().iloc[0]]
        for a, b in pts:
            s.add_data_point(a, round(b, 3))
        trend_rows.append((k, col, pts))
    keep = []
    for k, col, pts in trend_rows:
        if len(pts) >= 3:
            xs = np.array([p[0] for p in pts])
            ys = np.array([p[1] for p in pts])
            b = np.polyfit(xs, ys, 1)
            s = cd.add_series(f'trend {k[3:]}')
            s.add_data_point(int(xs.min()), round(float(np.polyval(b, xs.min())), 3))
            x1 = float(xs.max())
            if np.polyval(b, x1) > 1 and b[0] > 0:
                x1 = (1 - b[1]) / b[0]
            s.add_data_point(round(x1, 2), round(float(min(1.0, np.polyval(b, x1))), 3))
            keep.append(col)
    ref_line(cd)
    gf = sl.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(6.75), Inches(1.0), Inches(6.15), Inches(5.1), cd)
    ch = gf.chart
    base_chart(ch, f'{ch_name} (chosen): F1 of each class, dotted = linear trend')
    sers = list(ch.plots[0].series)
    for ser, col in zip(sers[:len(cls)], cols):
        line_fmt(ser, col, 2.0, marker=XL_MARKER_STYLE.SQUARE, msize=7)
    for ser, col in zip(sers[len(cls):len(cls) + len(keep)], keep):
        line_fmt(ser, col, 1.25, dash=MSO_LINE_DASH_STYLE.ROUND_DOT)
    line_fmt(sers[-1], 'C0392B', 1.25, dash=MSO_LINE_DASH_STYLE.DASH)
    axis(ch.category_axis, XT, 0, 30, 5, '0', grid=False, size=8)
    axis(ch.value_axis, 'F1', 0, 1, 0.2, '0.0')
    legend(ch, XL_LEGEND_POSITION.BOTTOM, 7)
    # hide the trend series from the legend (keep classes and the 0.8 line)
    lg = ch._chartSpace.find('.//' + qn('c:legend'))
    for k in range(len(cls), len(cls) + len(keep)):
        le = etree.SubElement(lg, qn('c:legendEntry'))
        etree.SubElement(le, qn('c:idx')).set('val', str(k))
        etree.SubElement(le, qn('c:delete')).set('val', '1')
        lg.insert(1, le)
    return sl


dt_A, dt_B = date_slide('A'), date_slide('B')

# ================================================================= 4. Discussion slide
disc = new_slide('Discussion', 'The leaf spectrum is a reliable detector and a coarse severity estimator; per-class F1 shows where each model fails '
                               '(healthy leaves in Task A, grades 3–9 in Task B).')
for k, (head, body) in enumerate(C.DISCUSSION_SHORT):
    col, row = k % 2, k // 2
    x, y, w, h = 0.40 + col * 6.35, 1.05 + row * 1.68, 6.15, 1.52
    card = disc.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.adjustments[0] = 0.08
    card.fill.solid()
    card.fill.fore_color.rgb = RGBColor.from_string('F7F9FC')
    card.line.color.rgb = RGBColor.from_string('BFBFBF')
    card.line.width = Pt(0.75)
    card.name = f'card {head}'
    dot = disc.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.18), Inches(y + 0.2), Inches(0.46), Inches(0.46))
    dot.fill.solid()
    dot.fill.fore_color.rgb = RGBColor.from_string(NAVY)
    dot.line.fill.background()
    tf = dot.text_frame
    tf.text = str(k + 1)
    r = tf.paragraphs[0].runs[0]
    r.font.size, r.font.bold, r.font.name = Pt(14), True, 'Calibri'
    r.font.color.rgb = RGBColor(255, 255, 255)
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for a in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'):
        setattr(tf, a, 0)
    textbox(disc, x + 0.78, y + 0.10, w - 0.95, h - 0.15, [[(head, True, NAVY)], [(body, False, DARK)]], size=15)

# ================================================================= 5. Conclusions (old slide 53)
last = SL[52]
set_runs(shp(last, 2).text_frame.paragraphs[0], 'Conclusions')
ITEMS = [('Detection: ', C.CONCLUSION_SHORT[0]),
         ('Spectral signs: ', 'red-edge blue shift of 7.6 nm, higher red reflectance and shallower absorptions.'),
         ('Grades: ', C.CONCLUSION_SHORT[2]),
         ('Time: ', C.CONCLUSION_SHORT[3]),
         ('Imbalance: ', 'handled inside each model on the training leaves; per-class F1 and macro-F1 reported; all models far above the baseline.'),
         ('Models: ', C.CONCLUSION_SHORT[5]),
         ('Next: ', 'the same steps and test plots for the 2026-27 season; link the leaf DSF bands to canopy and UAV spectra.')]
assert ITEMS[0][1].startswith('Leaf spectrum') and ITEMS[2][1].startswith('Exact') and ITEMS[3][1].startswith('Detection') and ITEMS[5][1].startswith('SVM'), ITEMS
ITEMS = [(a, b if b[:3] == 'SVM' else b[0].lower() + b[1:]) for a, b in ITEMS]
items = [a + b for a, b in ITEMS]
tb = shp(last, 3).text_frame
ps = tb.paragraphs
assert len(ps) == len(ITEMS) == 7, (len(ps), len(ITEMS))
for p, (lab, txt) in zip(ps, ITEMS):
    r0 = p.runs[0]
    set_runs(p, lab)
    r1 = copy.deepcopy(r0._r)
    r0._r.addnext(r1)
    p.runs[1].text = txt
    r0.font.bold = True
    r0.font.color.rgb = RGBColor.from_string(NAVY)
    for r in p.runs:
        r.font.size = Pt(20)
    p.space_after = Pt(10)

# ================================================================= order, notes, renaming, slide numbers
lst = prs.slides._sldIdLst
ids = list(lst)
old, new = ids[:53], ids[53:]
assert len(new) == 7
order = old[:34] + new[0:2] + old[34:52] + new[2:7] + [old[52]]
for el in ids:
    lst.remove(el)
for el in order:
    lst.append(el)


def remap(n):
    return n if n <= 34 else (n + 2 if n <= 52 else 60)


SLREF = re.compile(r'([Ss]lides? )(\d+(?:\s*[–-]\s*\d+)?(?:(?:, | and )\d+(?:\s*[–-]\s*\d+)?)*)')


def fix_refs(t):
    return SLREF.sub(lambda m: m.group(1) + re.sub(r'\d+', lambda k: str(remap(int(k.group(0)))), m.group(2)), t)


def a_texts(el):
    return el.iter(qn('a:t'))


# notes of the new slides
def tl(t):
    return TOP[t].feature.tolist()


def fmt_pc(t):
    T = PC[t]
    cls = [c for c in T.columns if c.startswith('F1 ')]
    return '; '.join(f"{x.model}{' (chosen)' if x.chosen else ''} " + ', '.join(f'{c[3:]} {x[c]:.2f}' for c in cls) + f", macro {x['macro-F1']:.3f}"
                     for _, x in T.iterrows())


def trend_txt(t):
    tr = TR[t][TR[t].chosen]
    out = []
    for _, x in tr.iterrows():
        d = '' if x.day_trend_reaches_0_8 != x.day_trend_reaches_0_8 else f', 0.8 at day {x.day_trend_reaches_0_8:.0f}'
        out.append(f"{x.measure.replace('_', '-')}: slope {x.slope_per_day:+.4f}/day, R² {x.R2:.2f}{d}, {x.first_value:.2f} → {x.last_value:.2f}")
    return '; '.join(out)


NOTES_NEW = {
    sc_A.slide_id: ('PURPOSE – How healthy and diseased leaves spread over the six most important indices (Task A).\n\n'
           f"CHART – 15 native scatter charts, one per pair of the six indices with the largest ReliefF weight among the indices kept by the |r| > 0.9 filter "
           f"({', '.join(tl('A'))}); continuum-removal parameters left out because they are wavelengths or areas, not indices. All 2255 leaves; "
           'healthy points drawn last so they stay visible. Same view as Mahlein et al. (2010) for sugar-beet diseases.\n\n'
           'INTERPRETATION – Healthy leaves sit at the high end of WRI, HI and REP (medians: REP 710 vs 704 nm); diseased leaves spread from there '
           'towards lower values. The classes overlap at the healthy end, where most grade-1 leaves lie; no single pair separates them, which is why '
           'a multivariate model is used.\n\nOUTPUT – Visual check of the class overlap behind the Task A errors.\n\n'
           'QUESTION – Why not choose the indices by eye from this plot? → ReliefF ranks them on the training leaves only and handles interactions; '
           'the plot is for interpretation, not selection.'),
    sc_B.slide_id: ('PURPOSE – How the six grades spread over the six most important indices (Task B).\n\n'
           f"CHART – 15 native scatter charts of {', '.join(tl('B'))} (largest ReliefF weights, Task B), all 2255 leaves coloured by grade, grade 0 drawn last.\n\n"
           'INTERPRETATION – The grades form a gradient along REP, RVSI, RR and PSSRb (grade 0 at one end, grade 9 at the other), but neighbouring '
           'grades overlap strongly – the same message as the small JM distances between neighbouring grades (Step 5.6). The two branches in ARI '
           '(against REP, RR and PSSRb) follow the date: the upper branch is the 13 March leaves (628 of 648).\n\n'
           'OUTPUT – Visual reason why exact grades are hard (Task B macro-F1 0.33).\n\n'
           'QUESTION – Does the date branch bias the model? → The split is by plot, so every date is in training and test; the date effect is '
           'learned from training plots and reported per date in Step 7.'),
    pc_A.slide_id: ('PURPOSE – F1 of each class for Task A, because the classes are imbalanced (514 diseased vs 170 healthy test leaves).\n\n'
           f'TABLE / CHART – {fmt_pc("A")}.\n\n'
           'INTERPRETATION – Every model finds diseased leaves better than healthy leaves: healthy leaves are fewer and late-season healthy leaves '
           'look partly like diseased ones. One overall accuracy would hide this; macro-F1 averages the two class F1 values so the small class counts '
           'equally (Sokolova and Lapalme, 2009).\n\nOUTPUT – Per-class performance of every Task A model.\n\n'
           'QUESTION – Why is ResNet18 higher on test but not chosen? → The model was chosen by the inner (training) score before the test; picking '
           'the test winner afterwards would overstate the result (Cawley and Talbot, 2010).'),
    pc_B.slide_id: ('PURPOSE – F1 of each grade for Task B (six imbalanced grades).\n\n'
           f'TABLE / CHART – {fmt_pc("B")}.\n\n'
           'INTERPRETATION – Grade 0 is found best by every model, grade 1 moderately, grades 3–9 poorly. No model is best for every grade '
           '(DNN-F1 grade 0; RF grades 1 and 9; EfficientNet-B0 grades 3 and 5; DT-EDNet grade 7). Grades 7 and 9 are rare and overlap with their '
           'neighbours, so their F1 is lowest and least stable.\n\nOUTPUT – Where the grade models fail.\n\n'
           'QUESTION – How could grades 3–9 improve? → More leaves of the high grades, ordinal models, and canopy/UAV features that see the whole leaf '
           'or plot instead of a clip-sized spot.'),
    dt_A.slide_id: ('PURPOSE – Does detection improve as the disease develops? (as F1 versus days after inoculation in Tomaszewski et al., 2023).\n\n'
           'CHARTS – Left: macro-F1 of every model on the test leaves of each date. Right: F1 of each class of DNN-F1 with its linear trend; dashed '
           'red line = F1 0.8. x = days after 11 Feb 2026.\n\n'
           f'TREND (DNN-F1) – {trend_txt("A")}.\n\n'
           'INTERPRETATION – On 11 Feb most diseased test leaves were grade 1 (44 of 60), so detection was weakest; from 24 Feb diseased F1 was '
           '0.93–0.97. All models except PLS-DA had their lowest macro-F1 on 11 Feb. With only four dates the trend is descriptive.\n\n'
           'OUTPUT – Early-stage limit of leaf-level detection.'),
    dt_B.slide_id: ('PURPOSE – Grade classification by date (Task B).\n\n'
           'CHARTS – Left: macro-F1 of every model by date (only grades present on the date). Right: F1 of each grade of ResNet18 with linear trends '
           '(grades with at least three dates).\n\n'
           f'TREND (ResNet18) – {trend_txt("B")}.\n\n'
           'INTERPRETATION – No clear time trend in macro-F1. Grade 1 was found well on 11 Feb but not on 13 Mar (9 test leaves); grades 3 and 5 '
           'improved as they became frequent; grades 7 and 9 were absent on 11 Feb. Few leaves per grade and date: indicative only.\n\n'
           'OUTPUT – Grade accuracy is limited on every date, not only early.'),
    disc.slide_id: ('PURPOSE – Short discussion of the results against similar studies.\n\n'
           + '\n'.join(f'{k}. {h} – {b}' for k, (h, b) in enumerate(C.DISCUSSION_SHORT, 1)) +
           '\n\nKEY MESSAGE – The leaf spectrum reliably detects white rust; severity grades are coarse because neighbouring grades overlap and a '
           'clip spectrum samples a spot while the grade describes the whole leaf.\n\n'
           'QUESTION – What will change with UAV data? → Canopy spectra and texture of whole plots, more dates, and the same split by plot, '
           'imbalance handling and test-once rule.'),
}

NOTES_CONCL = ('PURPOSE – Conclusions of the 2025-26 leaf analysis (Tasks A and B), each linked to its slide.\n\n'
               + '\n'.join(f'– {it}' for it in items) +
               '\n\nSLIDES – Detection slides 51, 54 and 55; spectral signs slides 14, 19 and 24; grades slides 52, 56 and 40; time slides 57–58; '
               'imbalance slides 45 and 55–56; models slides 50–52; discussion slide 59.\n\n'
               'CONCLUSION – A leaf-clip spectrum detects white rust reliably; exact grades remain difficult because neighbouring grades overlap '
               'spectrally (JM 0.43–0.89) and the sampling date shapes the spectrum more than the grade.')

NOTE_TPL = [copy.deepcopy(sp) for sp in SL[0].notes_slide.shapes._spTree.xpath('p:sp')]
for k, sl in enumerate(prs.slides, 1):
    is_new = sl.slide_id in NOTES_NEW
    # slide text: step codes and slide references (old slides only; new slides are written with final numbers)
    for t in a_texts(sl.shapes._spTree):
        if t.text:
            t.text = ren(t.text) if is_new else fix_refs(ren(t.text))
    for gf in sl.shapes:
        if gf.has_chart:
            for t in a_texts(gf.chart._chartSpace):
                if t.text:
                    t.text = ren(t.text)
            for v in gf.chart._chartSpace.iter(qn('c:v')):
                if v.text and 'L' in v.text:
                    v.text = ren(v.text)
    for gf in sl.shapes:                         # a 'Step' column holding a bare L3 / L5 (slide 5)
        if gf.has_table and gf.table.cell(0, 0).text.strip() == 'Step':
            for r in list(gf.table.rows)[1:]:
                c = r.cells[0]
                if c.text.strip() in ('L3', 'L5', 'step 3', 'step 5'):
                    c.text_frame.paragraphs[0].runs[0].text = 'Step ' + c.text.strip()[-1]
                    for extra in c.text_frame.paragraphs[0].runs[1:]:
                        extra._r.getparent().remove(extra._r)
    for t in sl.shapes._spTree.xpath('.//a:fld[@type="slidenum"]/a:t'):
        t.text = str(k)
    ns = sl.notes_slide
    if ns.notes_text_frame is None:
        tree = ns.shapes._spTree
        for sp in tree.xpath('p:sp'):
            tree.remove(sp)
        for sp in NOTE_TPL:
            tree.append(copy.deepcopy(sp))
    if is_new:
        ns.notes_text_frame.text = NOTES_NEW[sl.slide_id]
    elif k == 60:
        ns.notes_text_frame.text = NOTES_CONCL
    else:
        ns.notes_text_frame.text = fix_refs(ren(ns.notes_text_frame.text))

prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
