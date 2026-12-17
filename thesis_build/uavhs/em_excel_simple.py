"""Simple endmember Excel: one sheet per plot, 30 SMACC endmember columns + average, one chart.

Remove an endmember = select its column (click the column letter) and press the Delete key.
The chart line disappears and the average (AVERAGE ignores empty cells) is recomputed.

Run: python3 -I em_excel_simple.py LIB_DIR OUT.xlsx PLOT_DI.xlsx
     LIB_DIR holds lib.sli/.hdr (All_plots_SMACC30_240226_bg0); PLOT_DI = user's 24_02_26_Plot_DI.xlsx (values read).
"""
import re
import sys

import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.chart import Reference, ScatterChart, Series
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.utils.indexed_list import IndexedList

LIB, OUT, DI_XLSX = sys.argv[1:4]
N_EM, N_PLOT = 30, 48

h = open(f'{LIB}/lib.hdr', encoding='utf-8').read()
nl = int(re.search(r'lines\s*=\s*(\d+)', h).group(1))
ns = int(re.search(r'samples\s*=\s*(\d+)', h).group(1))
names = [n.strip() for n in re.search(r'spectra names = \{(.*?)\}', h, re.S).group(1).split(',')]
wl = np.array([float(v) for v in re.search(r'wavelength = \{(.*?)\}', h, re.S).group(1).replace('\n', ' ').split(',')])
R = np.fromfile(f'{LIB}/lib.sli', '<f4').reshape(nl, ns)
assert R.shape == (N_PLOT * N_EM, len(wl)) and len(names) == nl
for k, n in enumerate(names):
    assert n.startswith(f'Plot{k // N_EM + 1} EM{k % N_EM + 1} ('), n
pix = [re.search(r'\((.*?)\)', n).group(1) for n in names]

TRT = {48: 'D3V3', 41: 'D1V1', 40: 'D2V3', 33: 'D4V3', 32: 'D3V2', 25: 'D1V3', 24: 'D1V1', 17: 'D3V2', 16: 'D2V3', 9: 'D2V1', 8: 'D2V3', 1: 'D4V2',
       47: 'D4V1', 42: 'D1V2', 39: 'D2V2', 34: 'D1V1', 31: 'D2V1', 26: 'D4V2', 23: 'D1V3', 18: 'D4V2', 15: 'D3V1', 10: 'D3V3', 7: 'D1V1', 2: 'D2V2',
       46: 'D4V3', 43: 'D2V1', 38: 'D1V3', 35: 'D2V2', 30: 'D1V2', 27: 'D2V3', 22: 'D2V1', 19: 'D2V2', 14: 'D4V1', 11: 'D3V2', 6: 'D4V3', 3: 'D1V3',
       45: 'D4V2', 44: 'D3V2', 37: 'D3V1', 36: 'D3V1', 29: 'D3V3', 28: 'D4V1', 21: 'D3V3', 20: 'D4V3', 13: 'D1V2', 12: 'D4V1', 5: 'D1V2', 4: 'D3V1'}
block = lambda p: 'Healthy' if p <= 12 else 'R3' if p <= 24 else 'R2' if p <= 36 else 'R1'
di = load_workbook(DI_XLSX, data_only=True)['Plot_DI']
DI = {}
for p in range(1, N_PLOT + 1):
    assert di.cell(6 + p, 1).value == p
    DI[p] = (float(di.cell(6 + p, 10).value), di.cell(6 + p, 12).value)

# rows: one per band, an empty row at each water-absorption gap (chart lines break there)
gap_after = set(np.where(np.diff(wl) > 10)[0])
rows = []
for i in range(len(wl)):
    rows.append(i)
    if i in gap_after:
        rows.append(None)

F = 'Arial'
f_title = Font(name=F, size=14, bold=True, color='1B3A1C')
f_big = Font(name=F, size=12, bold=True, color='C00000')
f_note = Font(name=F, size=11, color='333333')
f_hdr = Font(name=F, size=10, bold=True, color='FFFFFF')
f_bold = Font(name=F, size=11, bold=True)
fill_hdr = PatternFill('solid', fgColor='2C5F2D')
fill_avg = PatternFill('solid', fgColor='E2EFDA')
fill_avg_h = PatternFill('solid', fgColor='1B5E20')
thin = Side(style='thin', color='BFBFBF')
box = Border(left=thin, right=thin, top=thin, bottom=thin)
center = Alignment(horizontal='center', vertical='center', wrap_text=True)

PAL = ['1F77B4', 'FF7F0E', '2CA02C', 'D62728', '9467BD', '8C564B', 'E377C2', '7F7F7F', 'BCBD22', '17BECF']
DASH = [None, 'dash', 'sysDot']                 # 10 colours x 3 line styles = 30 different lines


def series(ws, xcol, ycol, r1, r2, title_ref, color, width_pt, dash=None):
    s = Series(Reference(ws, min_col=ycol, min_row=r1, max_row=r2),
               Reference(ws, min_col=xcol, min_row=r1, max_row=r2), title_from_data=False)
    from openpyxl.chart.series import SeriesLabel
    from openpyxl.chart.data_source import StrRef
    s.tx = SeriesLabel(strRef=StrRef(title_ref))
    s.marker.symbol = 'none'
    s.smooth = False
    s.graphicalProperties.line.solidFill = color
    s.graphicalProperties.line.width = int(width_pt * 12700)
    if dash:
        s.graphicalProperties.line.dashStyle = dash
    return s


def chart(title, ytitle='Reflectance'):
    ch = ScatterChart()
    ch.style = 13
    ch.title = title
    ch.x_axis.title = 'Wavelength (nm)'
    ch.y_axis.title = ytitle
    ch.x_axis.scaling.min, ch.x_axis.scaling.max = 400, 2400
    ch.x_axis.majorUnit = 200
    ch.y_axis.scaling.min = 0
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.x_axis.majorGridlines = None
    ch.x_axis.tickLblPos = 'low'
    ch.y_axis.tickLblPos = 'low'
    ch.x_axis.number_format = '0'
    ch.y_axis.number_format = '0.0'
    ch.display_blanks = 'gap'
    ch.roundedCorners = False
    ch.legend.position = 'r'
    ch.legend.overlay = False
    for t in (ch.title, ch.x_axis.title, ch.y_axis.title):
        t.overlay = False
    return ch


wb = Workbook()
wb._fonts = IndexedList([Font(name=F, size=10, family=2)])

# ---------------- How to use ----------------
w0 = wb.active
w0.title = 'How to use'
w0.sheet_view.showGridLines = False
w0.column_dimensions['A'].width = 3
w0.column_dimensions['B'].width = 115
txt = [
    ('SMACC endmembers of the 48 plots – Headwall image of 24 Feb 2026 (240226_corrected_bg0)', f_title),
    ('', None),
    ('HOW TO REMOVE AN ENDMEMBER', f_big),
    ('1. Open a plot sheet (Plot 1 … Plot 48). Each endmember is one column: EM1 = column C, EM2 = column D … EM30 = column AF.', f_note),
    ('2. Click the column letter at the top of the sheet (for example F for EM4). The whole column turns grey.', f_note),
    ('3. Press the Delete key on the keyboard.', f_note),
    ('   Done: the line disappears from the chart, the average (column B) is recalculated, and "Endmembers kept" goes down by 1.', f_note),
    ('To remove several: hold Ctrl, click each column letter, then press Delete.', f_note),
    ('Do NOT right-click → Delete (that shifts the columns and breaks the chart). Use only the Delete key.', f_bold),
    ('Made a mistake? Press Ctrl+Z straight away. Keep an untouched copy of this file to start again.', f_note),
    ('', None),
    ('Which line is which?', f_bold),
    ('Rest the mouse on a line in the chart – Excel shows its name (EM1 … EM30). The legend on the right lists them too (10 colours × 3 line styles).', f_note),
    ('The thick black line is the average of the endmembers you keep.', f_note),
    ('', None),
    ('Other sheets', f_bold),
    ('All plots average: the average of the kept endmembers of every plot (one column per plot) and one chart (green = healthy plots 1–12, pink = diseased plots 13–48). It updates by itself.', f_note),
    ('Plot info: block, treatment, DI (%) and severity level (values from your 24_02_26_Plot_DI.xlsx) and the number of endmembers kept in each plot.', f_note),
    ('', None),
    ('Data', f_bold),
    ('All_plots_SMACC30_240226_bg0.sli (1440 spectra = 48 plots × 30 SMACC endmembers, 483 bands). Reflectance = image 240226_corrected_bg0 = corrected reflectance + 0.17925. '
     'Empty rows = water-absorption gaps (898.6–916.2, 1329.4–1461.4, 1779.5–1971.5 nm). Pixel = sample, line in ENVI (1-based).', f_note),
    ('Average of kept endmembers = AVERAGE of the endmember cells left in that row (Excel ignores empty cells).', f_note),
    ('SMACC: Gruninger, J., Ratkowski, A.J., Hoke, M.L. (2004). The sequential maximum angle convex cone (SMACC) endmember model. Proc. SPIE 5425, 1–14. https://doi.org/10.1117/12.543794', f_note),
]
for i, (t, f) in enumerate(txt, start=1):
    c = w0.cell(i, 2, t)
    if f:
        c.font = f
    c.alignment = Alignment(wrap_text=True, vertical='top')

# ---------------- plot sheets ----------------
R_PIX, R_H, R0 = 29, 30, 31          # pixel row, header row, first data row
RL = R0 + len(rows) - 1
C_WL, C_AVG, C_EM1 = 1, 2, 3
C_EML = C_EM1 + N_EM - 1
for p in range(1, N_PLOT + 1):
    ws = wb.create_sheet(f'Plot {p}')
    ws.sheet_view.showGridLines = True
    X = R[(p - 1) * N_EM: p * N_EM]
    d, lev = DI[p]
    ws['A1'] = f'Plot {p} – {block(p)}, {TRT[p]} – DI {d:.1f} % ({lev}) – 30 SMACC endmembers'
    ws['A1'].font = f_title
    ws['A2'] = 'To remove an endmember: click its column letter (EM1 = C … EM30 = AF) and press the Delete key. Undo: Ctrl+Z.'
    ws['A2'].font = f_big
    ws['A27'] = 'Endmembers kept:'
    ws['A27'].font = f_bold
    ws['B27'] = f'=COUNT({L(C_EM1)}{R0}:{L(C_EML)}{R0})'
    ws['B27'].font = Font(name=F, size=12, bold=True, color='1B5E20')
    ws['B27'].alignment = center
    ws.cell(R_PIX, 1, 'Pixel (sample, line)').font = f_bold
    for c, t in [(C_WL, 'Wavelength (nm)'), (C_AVG, 'Average of kept EMs')] + [(C_EM1 + e, f'EM{e + 1}') for e in range(N_EM)]:
        cell = ws.cell(R_H, c, t)
        cell.font = f_hdr
        cell.fill = fill_avg_h if c == C_AVG else fill_hdr
        cell.alignment = center
        cell.border = box
    for e in range(N_EM):
        cc = ws.cell(R_PIX, C_EM1 + e, pix[(p - 1) * N_EM + e])
        cc.font = Font(name=F, size=8, color='595959')
        cc.alignment = center
    for k, b in enumerate(rows):
        r = R0 + k
        if b is None:
            continue
        ws.cell(r, C_WL, round(float(wl[b]), 3)).number_format = '0.0'
        a = ws.cell(r, C_AVG, f'=IFERROR(AVERAGE({L(C_EM1)}{r}:{L(C_EML)}{r}),NA())')
        a.number_format = '0.0000'
        a.fill = fill_avg
        for e in range(N_EM):
            ws.cell(r, C_EM1 + e, round(float(X[e, b]), 6)).number_format = '0.0000'
    ws.column_dimensions['A'].width = 17
    ws.column_dimensions['B'].width = 12
    for e in range(N_EM):
        ws.column_dimensions[L(C_EM1 + e)].width = 10.5
    ws.row_dimensions[R_H].height = 30

    ch = chart(f'Plot {p} ({block(p)}, {TRT[p]}): SMACC endmembers and average of kept')
    for e in range(N_EM):
        col = C_EM1 + e
        ch.series.append(series(ws, C_WL, col, R0, RL, f"'Plot {p}'!${L(col)}${R_H}", PAL[e % 10], 1.0, DASH[e // 10]))
    ch.series.append(series(ws, C_WL, C_AVG, R0, RL, f"'Plot {p}'!${L(C_AVG)}${R_H}", '000000', 3.0))
    ch.width, ch.height = 30, 12.5
    ws.add_chart(ch, 'A3')

# ---------------- All plots average ----------------
wa = wb.create_sheet('All plots average', 1)
wa['A1'] = 'Average of the kept endmembers of every plot (updates when you delete endmembers in a plot sheet)'
wa['A1'].font = f_title
S_KEPT, S_H, S0 = 28, 29, 30
SL = S0 + len(rows) - 1
wa.cell(S_KEPT, 1, 'Endmembers kept').font = f_bold
hc = wa.cell(S_H, 1, 'Wavelength (nm)')
hc.font, hc.fill, hc.alignment = f_hdr, fill_hdr, center
for p in range(1, N_PLOT + 1):
    c = 1 + p
    wa.cell(S_KEPT, c, f"='Plot {p}'!B27").alignment = center
    hh = wa.cell(S_H, c, f'Plot {p}')
    hh.font, hh.fill, hh.alignment = f_hdr, (PatternFill('solid', fgColor='1B7837') if p <= 12 else PatternFill('solid', fgColor='C51B7D')), center
    wa.column_dimensions[L(c)].width = 9
    for k, b in enumerate(rows):
        if b is not None:
            wa.cell(S0 + k, c, f"='Plot {p}'!B{R0 + k}").number_format = '0.0000'
for k, b in enumerate(rows):
    if b is not None:
        wa.cell(S0 + k, 1, round(float(wl[b]), 3)).number_format = '0.0'
wa.column_dimensions['A'].width = 17
cha = chart('Average of kept endmembers – 48 plots (green = healthy 1–12, pink = diseased 13–48)')
for p in range(1, N_PLOT + 1):
    cha.series.append(series(wa, 1, 1 + p, S0, SL, f"'All plots average'!${L(1 + p)}${S_H}",
                             '1B7837' if p <= 12 else 'C51B7D', 1.0))
cha.legend = None
cha.width, cha.height = 30, 12.5
wa.add_chart(cha, 'A3')

# ---------------- Plot info ----------------
wi = wb.create_sheet('Plot info', 1)
wi['A1'] = 'Plot information (DI from your 24_02_26_Plot_DI.xlsx; endmembers kept updates by itself)'
wi['A1'].font = f_title
heads = ['Plot (click to open)', 'Block', 'Treatment', 'Plot DI (%)', 'Severity level', 'Endmembers kept']
for c, t in enumerate(heads, start=1):
    cell = wi.cell(3, c, t)
    cell.font, cell.fill, cell.alignment, cell.border = f_hdr, fill_hdr, center, box
    wi.column_dimensions[L(c)].width = 16
wi.row_dimensions[3].height = 30
for p in range(1, N_PLOT + 1):
    r = 3 + p
    d, lev = DI[p]
    vals = [p, block(p), TRT[p], round(d, 2), lev, f"='Plot {p}'!B27"]
    for c, v in enumerate(vals, start=1):
        cell = wi.cell(r, c, v)
        cell.alignment = center
        cell.border = box
    wi.cell(r, 1).hyperlink = f"#'Plot {p}'!A1"
    wi.cell(r, 1).font = Font(name=F, size=10, color='0563C1', underline='single')
    wi.cell(r, 4).number_format = '0.0'
wi.freeze_panes = 'A4'

assert wb.sheetnames[:3] == ['How to use', 'Plot info', 'All plots average']
wb.save(OUT)
print('saved', OUT, 'data rows', R0, RL)
