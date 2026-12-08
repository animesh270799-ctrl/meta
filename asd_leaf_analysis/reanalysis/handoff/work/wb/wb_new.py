"""Sheets added to the steps workbook on 8 Dec 2026 (called by wb_build.py before it saves):
- Step details: input, output, reason and every parameter of each step;
- Step 5.4 Scatter A / B: the six most important indices of every leaf + 15 native scatter charts each;
- Step 6 Architectures: structure of every model and how it was adapted, network training;
- Step 7 Per-class F1: F1, precision and recall of each class for every model + charts;
- Step 7 F1 by date: F1 of every model on each date, linear trends by formula (SLOPE, INTERCEPT, RSQ) + charts with the F1 = 0.8 line;
- Discussion: discussion and conclusion of the report.
Sheet names of the old steps are renamed afterwards at XML level (wb_rename.py)."""
import os
import numpy as np
import pandas as pd
from openpyxl.chart import BarChart, LineChart, Reference, ScatterChart, Series
from openpyxl.chart.layout import Layout, ManualLayout
from openpyxl.chart.legend import LegendEntry
from openpyxl.chart.marker import Marker
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter as CL
from xlw import (A_HC, A_WRAP, BRD, F_B, F_BB, F_CAP, F_H, F_N, F_T, FILL_H, FILL_HL, FILL_L, GC, MC, SW, num)
import content as C

NEW = C.NEW
CHOSEN = {'A': 'DNN-F1', 'B': 'ResNet18'}
COLA = {'healthy': '1A9641', 'diseased': 'D7301F'}
GR = [0, 1, 3, 5, 7, 9]
F1SCALE = dict(start_type='num', start_value=0, start_color='F8696B', mid_type='num', mid_value=0.5, mid_color='FFEB84',
               end_type='num', end_value=1, end_color='63BE7B')


def _sheet(wb, name, title, sub):
    ws = wb.create_sheet(name)
    sw = SW(ws)
    sw.title(title, sub)
    return ws, sw


def _clean(ch):
    ch.roundedCorners = False
    if ch.legend is not None:
        ch.legend.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    return ch


def _nice(lo, hi, n=4):
    span = (hi - lo) or abs(hi) or 1
    raw = span / n
    mag = 10 ** np.floor(np.log10(raw))
    step = min([1, 2, 2.5, 5, 10], key=lambda s: abs(s * mag - raw)) * mag
    return float(np.floor(lo / step) * step), float(np.ceil(hi / step) * step), float(step)


def _para(ws, r, text, bold=False, width_cols=12, font=None):
    c = ws.cell(r, 1, text)
    c.font = font or (F_BB if bold else F_B)
    c.alignment = A_WRAP
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=width_cols)
    ws.row_dimensions[r].height = max(15, 13.5 * (len(text) // 170 + 1))
    return r + 1


# ------------------------------------------------------------------------------------------------ Step details
def step_details(wb, cards):
    ws, sw = _sheet(wb, 'Step details', 'Input, output, reason and parameters of every step',
                    'For each step: what goes in, what comes out, why this approach was chosen, and every parameter with its value, what it shows and why this value.')
    ws.column_dimensions['A'].width = 26
    for col, w in zip('BCD', (34, 48, 48)):
        ws.column_dimensions[col].width = w
    r = 4
    for code, d in C.STEP.items():
        key = 'L' + code
        title = cards[key][0] if key in cards else ('Step 5 – Leaf response, feature selection and separability (overview)' if code == '5' else f'Step {code}')
        c = ws.cell(r, 1, title)
        c.font = Font(name='Arial', size=12, bold=True, color='FFFFFF')
        for k in range(1, 5):
            ws.cell(r, k).fill = FILL_H
        r += 1
        for lab, k in (('Input', 'input'), ('Output (passed on)', 'output'), ('Why this approach', 'why')):
            a = ws.cell(r, 1, lab); a.font = F_BB; a.fill = FILL_L; a.border = BRD; a.alignment = A_WRAP
            b = ws.cell(r, 2, d[k]); b.font = F_B; b.alignment = A_WRAP; b.border = BRD
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
            ws.row_dimensions[r].height = max(15, 13.5 * (len(d[k]) // 120 + 1))
            r += 1
        if d.get('params'):
            for j, h in enumerate(['Parameter', 'Value used', 'What it shows or controls', 'Why this value']):
                x = ws.cell(r, 1 + j, h); x.font = F_H; x.fill = FILL_H; x.alignment = A_HC; x.border = BRD
            r += 1
            for p in d['params']:
                for j, v in enumerate(p):
                    x = ws.cell(r, 1 + j, v); x.font = F_BB if j == 0 else F_B; x.alignment = A_WRAP; x.border = BRD
                ws.row_dimensions[r].height = max(15, 13.5 * (max(len(str(v)) for v in p) // 45 + 1))
                r += 1
        r += 1
    return ws


# ------------------------------------------------------------------------------------------------ Architectures
def architectures(wb):
    ws, sw = _sheet(wb, 'Step 6 Architectures', 'Step 6 – Model architectures and how they were adapted to this data set',
                    'All nine models receive the same disease-specific feature set (DSF, Step 5.5): 16 features for Task A and 15 for Task B.')
    r = 4
    for t in C.ARCH_TEXT:
        r = _para(ws, r, t, width_cols=7)
    r += 1
    sw.r = r
    widths = [16, 30, 40, 24, 34, 18, 22]
    for k, w in enumerate(widths):
        ws.column_dimensions[CL(1 + k)].width = w
    sw.table('Table – architecture of every model, its input and what was changed for the leaf data (A = Task A, B = Task B)', C.ARCH_HEAD, C.ARCH, bold_first=True)
    for rr in range(sw.r - len(C.ARCH) - 2, sw.r):
        ws.row_dimensions[rr].height = 66
    hd, rows = C.arch_training()
    sw.table('Table – training of the networks (early stopping after 60 epochs without improvement)', hd, rows, fmts=[None, None, '0', '0', '0.000', '0.0'])
    return ws


# ------------------------------------------------------------------------------------------------ Scatter matrices
def scatter_sheet(wb, t):
    top = pd.read_csv(f'{NEW}/top_indices_{t}.csv')
    s = pd.read_csv(f'{NEW}/scatter_{t}.csv')
    idx = top.feature.tolist()
    if t == 'A':
        order = ['diseased', 'healthy']                 # healthy last = drawn on top
        s['k'] = s['class'].map({c: i for i, c in enumerate(order)})
        groups = [(c, COLA[c]) for c in order]
        label = lambda v: v
    else:
        order = GR[::-1]
        s['k'] = s.grade.map({g: i for i, g in enumerate(order)})
        groups = [(g, GC[GR.index(g)]) for g in order]
        label = lambda v: f'grade {v}'
    s = s.sort_values(['k', 'leaf_id']).reset_index(drop=True)
    ws, sw = _sheet(wb, f'Step 5.4 Scatter {t}', f'Step 5.4 – the six most important indices of Task {t}, every leaf (scatter matrix)',
                    'Six indices with the largest ReliefF weight among the indices kept by the |r| > 0.9 filter (continuum-removal parameters left out). '
                    'Each chart = one pair of indices; data of all 2255 leaves in the table on the right (edit them to change the charts). As Mahlein et al. (2010).')
    # top-indices table
    sw.r = 4
    rows = [[int(x['rank']), x.feature, C.IDX_DESC.get(x.feature, ''), x.weight, x.r_with_grade] for _, x in top.iterrows()]
    sw.table('Table – the six indices (rank by ReliefF weight)', ['Rank', 'Index', 'Formula / meaning', 'ReliefF weight', 'r with grade'], rows,
             fmts=['0', None, None, '0.0000', '0.00'], wrap=False)
    grid_top = sw.r + 1
    ws.cell(grid_top - 1, 1, 'Scatter matrix (row index on the y axis, column index on the x axis)').font = F_CAP
    # data table to the right
    dc = 24
    hdr = ['leaf_id', 'split', 'class', 'grade'] + idx
    ws.cell(4, dc, 'Chart data – one row per leaf, sorted by class (diseased first, healthy last for Task A; grade 9 … grade 0 for Task B).').font = F_N
    for j, h in enumerate(hdr):
        c = ws.cell(5, dc + j, h); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC; c.border = BRD
    vals = s[hdr].values
    for i, row in enumerate(vals):
        for j, v in enumerate(row):
            ws.cell(6 + i, dc + j, num(v))
    for j in range(len(hdr)):
        ws.column_dimensions[CL(dc + j)].width = 11
    # row blocks of every group
    blocks = []
    r = 6
    for g, col in groups:
        n = int((s.k == order.index(g)).sum())
        blocks.append((g, col, r, r + n - 1))
        r += n
    rngs = {f: _nice(s[f].min(), s[f].max(), 3) for f in idx}
    CW, RH = 4, 11                  # columns and rows per grid cell
    for i in range(6):
        # diagonal: name of the index
        c = ws.cell(grid_top + i * RH + RH // 2, 1 + i * CW + 1, idx[i])
        c.font = Font(name='Arial', size=12, bold=True, color='1F3864')
        c.alignment = Alignment(horizontal='center')
        for j in range(i):
            ch = ScatterChart()
            ch.style = 13
            ch.scatterStyle = 'lineMarker'
            ch.width, ch.height = 6.9, 5.4
            for g, col, r0, r1 in blocks:
                xr = Reference(ws, min_col=dc + 4 + j, min_row=r0, max_row=r1)
                yr = Reference(ws, min_col=dc + 4 + i, min_row=r0, max_row=r1)
                se = Series(yr, xr, title=label(g))
                se.marker = Marker(symbol='circle', size=2)
                se.marker.graphicalProperties = GraphicalProperties(solidFill=col)
                se.marker.graphicalProperties.line.solidFill = col
                se.graphicalProperties.line.noFill = True
                ch.series.append(se)
            lo, hi, st = rngs[idx[j]]
            ch.x_axis.scaling.min, ch.x_axis.scaling.max, ch.x_axis.majorUnit = lo, hi, st
            lo, hi, st = rngs[idx[i]]
            ch.y_axis.scaling.min, ch.y_axis.scaling.max, ch.y_axis.majorUnit = lo, hi, st
            ch.x_axis.title = idx[j] if i == 5 else None
            ch.y_axis.title = idx[i] if j == 0 else None
            ch.x_axis.crosses = 'min'
            ch.y_axis.crosses = 'min'
            ch.x_axis.majorGridlines = None
            ch.y_axis.majorGridlines = None
            ch.legend = None if not (i == 1 and j == 0) else ch.legend
            if ch.legend is not None:
                ch.legend.position = 'r'
            _clean(ch)
            ws.add_chart(ch, f'{CL(1 + j * CW)}{grid_top + i * RH}')
    leg = ', '.join(f'{label(g)} ({r1 - r0 + 1} leaves)' for g, _, r0, r1 in blocks[::-1])
    ws.cell(grid_top + 6 * RH + 1, 1, f'Legend: {leg}. The legend is shown on the first chart only.').font = F_N
    for k in range(1, 22):
        if ws.column_dimensions[CL(k)].width in (None, 0):
            ws.column_dimensions[CL(k)].width = 8.43
    ws.column_dimensions['A'].width = 9
    return ws


# ------------------------------------------------------------------------------------------------ Per-class F1
def per_class(wb):
    ws, sw = _sheet(wb, 'Step 7 Per-class F1', 'Step 7 – F1, precision and recall of each class for every model (684 test leaves)',
                    'With imbalanced classes one overall number can hide a class the model misses. F1 = 2·precision·recall / (precision + recall); '
                    'macro-F1 = mean of the class F1 values (every class counts equally). Bold yellow row = model chosen before the test.')
    for t in 'AB':
        T = C.per_class(t)
        n = pd.read_csv(f'{NEW}/per_class_n_{t}.csv')
        cls = [c[3:] for c in T.columns if c.startswith('F1 ')]
        sw.caption(f'Task {t} – test leaves per class: ' + ', '.join(f'{c} {k}' for c, k in zip(n['class'], n['test leaves'])))
        hdr = ['Model', 'Family', 'Chosen'] + [f'F1 {c}' for c in cls] + ['macro-F1'] + [f'{m} {c}' for c in cls for m in ('precision', 'recall')]
        rows = [[x.model, x.family, 'yes' if x.chosen else ''] + [x[f'F1 {c}'] for c in cls] + [x['macro-F1']] +
                [x[f'{m} {c}'] for c in cls for m in ('precision', 'recall')] for _, x in T.iterrows()]
        hl = [k for k, ch in enumerate(T.chosen) if ch]
        pos = sw.table(None, hdr, rows, fmts=[None, None, None] + ['0.000'] * (len(hdr) - 3), hl=hl, bold_first=True, wrap=False)
        f1rng = f'{CL(4)}{pos["r0"]}:{CL(4 + len(cls))}{pos["r1"]}'
        ws.conditional_formatting.add(f1rng, ColorScaleRule(**F1SCALE))
        # check: macro-F1 = mean of the class F1 values (formula)
        cc = pos['c1'] + 2
        ws.cell(pos['h'], cc, 'check: mean of class F1').font = F_H
        ws.cell(pos['h'], cc).fill = FILL_H
        for rr in range(pos['r0'], pos['r1'] + 1):
            c = ws.cell(rr, cc, f'=AVERAGE({CL(4)}{rr}:{CL(3 + len(cls))}{rr})'); c.number_format = '0.000'; c.border = BRD
            d = ws.cell(rr, cc + 1, f'=IF(ABS({CL(cc)}{rr}-{CL(4 + len(cls))}{rr})<0.0005,"PASS","FAIL")'); d.border = BRD
        ws.cell(pos['h'], cc + 1, 'agrees').font = F_H
        ws.cell(pos['h'], cc + 1).fill = FILL_H
        # chart
        if t == 'A':
            ch = BarChart(); ch.type = 'col'; ch.style = 10; ch.gapWidth = 60
            for k, c in enumerate(cls):
                se = Series(Reference(ws, min_col=4 + k, min_row=pos['h'], max_row=pos['r1']), title_from_data=True)
                se.graphicalProperties.solidFill = COLA[c]; se.graphicalProperties.line.solidFill = COLA[c]
                ch.series.append(se)
            ch.set_categories(Reference(ws, min_col=1, min_row=pos['r0'], max_row=pos['r1']))
            ch.title = 'Task A: F1 of each class, every model'
        else:
            ch = LineChart(); ch.style = 12
            for k, (_, x) in enumerate(T.iterrows()):
                rr = pos['r0'] + k
                se = Series(Reference(ws, min_col=4, max_col=3 + len(cls), min_row=rr, max_row=rr), title=x.model)
                col = MC.get(x.model, '404040')
                se.graphicalProperties.line.solidFill = col
                se.graphicalProperties.line.width = 38100 if x.chosen else 12700
                se.marker = Marker(symbol='circle', size=7 if x.chosen else 4)
                se.marker.graphicalProperties = GraphicalProperties(solidFill=col)
                se.marker.graphicalProperties.line.solidFill = col
                se.smooth = False
                ch.series.append(se)
            ch.set_categories(Reference(ws, min_col=4, max_col=3 + len(cls), min_row=pos['h'], max_row=pos['h']))
            ch.title = 'Task B: F1 by grade, every model (thick = chosen)'
        ch.y_axis.title = 'F1'; ch.y_axis.scaling.min = 0; ch.y_axis.scaling.max = 1; ch.y_axis.majorUnit = 0.2; ch.y_axis.number_format = '0.0'
        ch.width, ch.height = 22, 10
        ch.legend.position = 'b'
        _clean(ch)
        sw.r += 1
        ws.add_chart(ch, f'A{sw.r}')
        sw.r += 22
    ws.column_dimensions['A'].width = 20
    for k in range(2, 30):
        ws.column_dimensions[CL(k)].width = 12
    return ws


# ------------------------------------------------------------------------------------------------ F1 by date
def by_date(wb):
    ws, sw = _sheet(wb, 'Step 7 F1 by date', 'Step 7 – F1 of every model on each measurement date and its linear trend (as Tomaszewski et al., 2023)',
                    'Test leaves of each date scored separately; macro-F1 uses only the classes present on the date. Trend = least-squares line of F1 on days after '
                    '11 Feb 2026, computed here by formula (SLOPE, INTERCEPT, RSQ); day F1 = 0.8 = (0.8 − intercept) / slope. Dashed red line in the charts = F1 0.8.')
    for t in 'AB':
        D = C.by_date(t)
        dates = sorted(D.date.unique())
        models = list(dict.fromkeys(D.model))
        cls = [c for c in D.columns if c.startswith('F1 ')]
        ch_name = CHOSEN[t]
        # wide table: dates × macro-F1 of every model
        sw.caption(f'Task {t} – macro-F1 of every model by date')
        hdr = ['Date', 'Days after 11 Feb', 'Test leaves'] + models + ['F1 = 0.8 line']
        rows = []
        for d in dates:
            x = D[D.date == d]
            rows.append([d, int(x.days_after_first.iloc[0]), int(x.n.iloc[0])] + [float(x[x.model == m].macro_F1.iloc[0]) for m in models] + [0.8])
        pa = sw.table(None, hdr, rows, fmts=[None, '0', '0'] + ['0.000'] * (len(models) + 1), wrap=False)
        # chosen model: F1 of each class by date
        sw.caption(f'Task {t} – {ch_name} (chosen): F1 of each class by date (empty = class absent on the date)')
        c = D[D.model == ch_name]
        hdr2 = ['Date', 'Days after 11 Feb', 'macro-F1'] + [k[3:] for k in cls] + [f'n {k[3:]}' for k in cls]
        rows2 = []
        for d in dates:
            x = c[c.date == d].iloc[0]
            rows2.append([d, int(x.days_after_first), float(x.macro_F1)] + [(None if x[k] != x[k] else float(x[k])) for k in cls] + [int(x['n ' + k[3:]]) for k in cls])
        pb = sw.table(None, hdr2, rows2, fmts=[None, '0', '0.000'] + ['0.000'] * len(cls) + ['0'] * len(cls), wrap=False)
        # trend by formula
        sw.caption(f'Task {t} – linear trend of F1 over days after 11 Feb ({ch_name}; formulas)')
        hdr3 = ['Measure', 'First date used', 'Slope per day', 'Intercept', 'R²', 'Day F1 = 0.8', 'Trend start x', 'Trend start F1', 'Trend end x', 'Trend end F1']
        r3 = sw.r
        for j, h in enumerate(hdr3):
            x = ws.cell(r3, 1 + j, h); x.font = F_H; x.fill = FILL_H; x.alignment = A_HC; x.border = BRD
        r3 += 1
        trend_rows = []
        for k, meas in enumerate(['macro-F1'] + [q[3:] for q in cls]):
            col = 3 + k
            vals = [rr[2 + k] for rr in rows2]
            first = next((i for i, v in enumerate(vals) if v is not None), None)
            if first is None or len(vals) - first < 3:
                continue
            y0, y1 = pb['r0'] + first, pb['r1']
            Y = f'{CL(col)}{y0}:{CL(col)}{y1}'
            X = f'B{y0}:B{y1}'
            cells = [meas, dates[first], f'=SLOPE({Y},{X})', f'=INTERCEPT({Y},{X})', f'=RSQ({Y},{X})',
                     f'=IF(C{r3}>0,(0.8-D{r3})/C{r3},"–")', f'=B{y0}', f'=D{r3}+C{r3}*G{r3}', f'=B{y1}', f'=MIN(1,D{r3}+C{r3}*I{r3})']
            for j, v in enumerate(cells):
                x = ws.cell(r3, 1 + j, v); x.border = BRD; x.font = F_BB if j == 0 else F_B
                if j >= 2:
                    x.number_format = '0.0000' if j in (2, 3) else '0.00'
            trend_rows.append((meas, r3))
            r3 += 1
        r3 += 1
        ws.cell(r3, 1, 'Trend line points (two per measure, from the trend formulas above)').font = F_N
        r3 += 1
        for j, h in enumerate(['Measure', 'x (days)', 'F1 on the trend']):
            x = ws.cell(r3, 1 + j, h); x.font = F_H; x.fill = FILL_H; x.alignment = A_HC; x.border = BRD
        r3 += 1
        points = []
        for meas, rr in trend_rows:
            for xc, yc in (('G', 'H'), ('I', 'J')):
                ws.cell(r3, 1, meas).border = BRD
                a_ = ws.cell(r3, 2, f'={xc}{rr}'); a_.border = BRD; a_.number_format = '0.0'
                b_ = ws.cell(r3, 3, f'={yc}{rr}'); b_.border = BRD; b_.number_format = '0.000'
                r3 += 1
            points.append((meas, r3 - 2, r3 - 1))
        sw.r = r3 + 1
        # charts: left = macro-F1 of every model; right = chosen model per class + trends + 0.8 line
        top = sw.r
        ch = ScatterChart(); ch.style = 13; ch.scatterStyle = 'lineMarker'; ch.width, ch.height = 16, 10
        xr = Reference(ws, min_col=2, min_row=pa['r0'], max_row=pa['r1'])
        for k, m in enumerate(models):
            se = Series(Reference(ws, min_col=4 + k, min_row=pa['r0'], max_row=pa['r1']), xr, title=m + (' (chosen)' if m == ch_name else ''))
            col = MC.get(m, '404040')
            se.graphicalProperties.line.solidFill = col
            se.graphicalProperties.line.width = 38100 if m == ch_name else 12700
            se.marker = Marker(symbol='circle', size=7 if m == ch_name else 4)
            se.marker.graphicalProperties = GraphicalProperties(solidFill=col); se.marker.graphicalProperties.line.solidFill = col
            se.smooth = False
            ch.series.append(se)
        se = Series(Reference(ws, min_col=4 + len(models), min_row=pa['r0'], max_row=pa['r1']), xr, title='F1 = 0.8')
        se.graphicalProperties.line.solidFill = 'C0392B'; se.graphicalProperties.line.dashStyle = 'dash'; se.marker = Marker(symbol='none'); se.smooth = False
        ch.series.append(se)
        ch.title = f'Task {t}: macro-F1 of every model by date'
        ch.x_axis.title = 'days after 11 Feb 2026'; ch.y_axis.title = 'macro-F1'
        ch.x_axis.scaling.min, ch.x_axis.scaling.max, ch.x_axis.majorUnit = 0, 30, 5
        ch.y_axis.scaling.min, ch.y_axis.scaling.max, ch.y_axis.majorUnit = 0, 1, 0.2
        ch.legend.position = 'b'
        _clean(ch)
        ws.add_chart(ch, f'A{top}')
        ch2 = ScatterChart(); ch2.style = 13; ch2.scatterStyle = 'lineMarker'; ch2.width, ch2.height = 16, 10
        colors = [COLA['healthy'], COLA['diseased']] if t == 'A' else GC
        xr2 = Reference(ws, min_col=2, min_row=pb['r0'], max_row=pb['r1'])
        for k, q in enumerate(cls):
            se = Series(Reference(ws, min_col=4 + k, min_row=pb['r0'], max_row=pb['r1']), xr2, title=q[3:])
            se.graphicalProperties.line.solidFill = colors[k]; se.graphicalProperties.line.width = 25400
            se.marker = Marker(symbol='square', size=6)
            se.marker.graphicalProperties = GraphicalProperties(solidFill=colors[k]); se.marker.graphicalProperties.line.solidFill = colors[k]
            se.smooth = False
            ch2.series.append(se)
        hide = []
        for meas, p0, p1 in points:
            if meas == 'macro-F1':
                continue
            k = [q[3:] for q in cls].index(meas)
            se = Series(Reference(ws, min_col=3, min_row=p0, max_row=p1), Reference(ws, min_col=2, min_row=p0, max_row=p1), title=f'trend {meas}')
            se.graphicalProperties.line.solidFill = colors[k]
            se.graphicalProperties.line.dashStyle = 'sysDot'
            se.graphicalProperties.line.width = 15875
            se.marker = Marker(symbol='none')
            se.smooth = False
            ch2.series.append(se)
            hide.append(len(ch2.series) - 1)
        se = Series(Reference(ws, min_col=4 + len(models), min_row=pa['r0'], max_row=pa['r1']), xr, title='F1 = 0.8')
        se.graphicalProperties.line.solidFill = 'C0392B'; se.graphicalProperties.line.dashStyle = 'dash'; se.marker = Marker(symbol='none'); se.smooth = False
        ch2.series.append(se)
        ch2.title = f'Task {t}: {ch_name} – F1 of each class (dotted = linear trend)'
        ch2.x_axis.title = 'days after 11 Feb 2026'; ch2.y_axis.title = 'F1'
        ch2.x_axis.scaling.min, ch2.x_axis.scaling.max, ch2.x_axis.majorUnit = 0, 30, 5
        ch2.y_axis.scaling.min, ch2.y_axis.scaling.max, ch2.y_axis.majorUnit = 0, 1, 0.2
        ch2.legend.position = 'b'
        _clean(ch2)
        ch2.legend.legendEntry = [LegendEntry(idx=i, delete=True) for i in hide]
        ws.add_chart(ch2, f'K{top}')
        sw.r = top + 22
    # full long table
    sw.caption('All values: F1 of every class, macro-F1 and leaves per class, every model and date (both tasks)')
    for t in 'AB':
        D = C.by_date(t)
        sw.table(f'Task {t}', list(D.columns), D.values.tolist(), fmts=[None, '0', '0.0', '0', None, None, '0.000', '0'] + ['0.000' if 'F1' in c else '0' for c in D.columns[8:]], wrap=False)
    ws.column_dimensions['A'].width = 14
    for k in range(2, 30):
        ws.column_dimensions[CL(k)].width = 12
    return ws


# ------------------------------------------------------------------------------------------------ Discussion and conclusion
def discussion(wb):
    ws, sw = _sheet(wb, 'Discussion', 'Discussion and conclusion (Tasks A and B)', 'Same text as the Discussion and Conclusion chapters of the detailed Word report.')
    ws.column_dimensions['A'].width = 14
    r = 4
    ws.cell(r, 1, 'Discussion').font = F_T
    r += 1
    for title, paras in C.DISCUSSION:
        ws.cell(r, 1, title).font = F_CAP
        r += 1
        for p in paras:
            r = _para(ws, r, p)
        r += 1
    ws.cell(r, 1, 'Conclusion').font = F_T
    r += 1
    for k, p in enumerate(C.CONCLUSION, 1):
        r = _para(ws, r, f'{k}. {p}')
    r += 1
    ws.cell(r, 1, 'Short version (slides)').font = F_CAP
    r += 1
    for h, b in C.DISCUSSION_SHORT:
        r = _para(ws, r, f'{h}: {b}')
    for p in C.CONCLUSION_SHORT:
        r = _para(ws, r, '• ' + p)
    return ws


# ------------------------------------------------------------------------------------------------ entry point
NEW_AFTER = [('Step details', 'Steps'), ('Step 5.4 Scatter A', 'L5.4'), ('Step 5.4 Scatter B', 'Step 5.4 Scatter A'),
             ('Step 6 Architectures', 'L6'), ('Step 7 Per-class F1', 'L7'), ('Step 7 F1 by date', 'Step 7 Per-class F1'), ('Discussion', 'Findings')]
DESC = {'Step details': 'Input, output, reason and every parameter (value, what it shows, why) of each step',
        'Step 5.4 Scatter A': 'Six most important indices of every leaf, Task A: data + 15 native scatter charts',
        'Step 5.4 Scatter B': 'Six most important indices of every leaf, Task B: data + 15 native scatter charts',
        'Step 6 Architectures': 'Structure of every model, what was changed for the leaf data, network training',
        'Step 7 Per-class F1': 'F1, precision and recall of each class for every model (Tasks A and B) + charts',
        'Step 7 F1 by date': 'F1 of every model on each date, linear trend by formula, charts with the F1 = 0.8 line',
        'Discussion': 'Discussion and conclusion of the analysis'}


def add(wb, order, cards):
    import re
    ws = wb['L1']                                   # quality-check codes L1.1 … L1.11 → 1 … 11 (not step numbers)
    for a_, b_ in ws.iter_rows(min_col=1, max_col=2):
        if a_.value == 'Code' and b_.value == 'Check':
            a_.value = 'No.'
        elif isinstance(a_.value, str) and re.fullmatch(r'L1\.(\d+)', a_.value):
            a_.value = int(a_.value.split('.')[1])
    step_details(wb, cards)
    scatter_sheet(wb, 'A')
    scatter_sheet(wb, 'B')
    architectures(wb)
    per_class(wb)
    by_date(wb)
    discussion(wb)
    order = list(order)
    for name, after in NEW_AFTER:
        order.insert(order.index(after) + 1, name)
    # README: list of the new sheets with links
    ws = wb['README']
    r = ws.max_row + 2
    ws.cell(r, 1, 'Sheets added on 8 Dec 2026').font = F_CAP
    r += 1
    for name, _ in NEW_AFTER:
        c = ws.cell(r, 1, name); c.font = Font(name='Arial', size=10, color='0563C1', underline='single'); c.hyperlink = f"#'{name}'!A1"
        ws.cell(r, 2, DESC[name]).font = F_B
        r += 1
    return order
