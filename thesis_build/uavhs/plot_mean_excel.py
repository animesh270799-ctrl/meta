"""Excel: plot-level mean spectrum of all pixels (24 Feb 2026 image) with disease severity and plot information.

Inputs : plot_avg_mean.csv, plot_avg_sd.csv, plot_avg_pixels.csv (notebook plot_avg_all_pixels.ipynb)
         + the user's 24_02_26_Plot_DI.xlsx (sheets Plot_DI, 240226; copied unchanged, DI linked by formulas)
Run    : python3 -I plot_mean_excel.py MEAN.csv SD.csv PIXELS.csv PLOT_DI.xlsx OUT.xlsx
"""
import csv
import sys
from copy import copy

import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference, ScatterChart, Series
from openpyxl.chart.data_source import StrRef
from openpyxl.chart.series import SeriesLabel
from openpyxl.comments import Comment
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.utils.indexed_list import IndexedList
from openpyxl.worksheet.datavalidation import DataValidation

MEAN_CSV, SD_CSV, PIX_CSV, DI_XLSX, OUT = sys.argv[1:6]
N = 48


def read_tab(path):
    r = list(csv.reader(open(path, encoding='utf-8')))
    assert r[0][1:] == [f'Plot {p}' for p in range(1, N + 1)], r[0][:3]
    a = np.array([[float(v) for v in x] for x in r[1:]])
    return a[:, 0], a[:, 1:]


wl, MEAN = read_tab(MEAN_CSV)
wl2, SD = read_tab(SD_CSV)
assert np.array_equal(wl, wl2) and len(wl) == 483
PIX = {int(r[0]): [int(v) for v in r[1:]] for r in list(csv.reader(open(PIX_CSV, encoding='utf-8')))[1:] if r}
assert sorted(PIX) == list(range(1, N + 1))

TRT = {48: 'D3V3', 41: 'D1V1', 40: 'D2V3', 33: 'D4V3', 32: 'D3V2', 25: 'D1V3', 24: 'D1V1', 17: 'D3V2', 16: 'D2V3', 9: 'D2V1', 8: 'D2V3', 1: 'D4V2',
       47: 'D4V1', 42: 'D1V2', 39: 'D2V2', 34: 'D1V1', 31: 'D2V1', 26: 'D4V2', 23: 'D1V3', 18: 'D4V2', 15: 'D3V1', 10: 'D3V3', 7: 'D1V1', 2: 'D2V2',
       46: 'D4V3', 43: 'D2V1', 38: 'D1V3', 35: 'D2V2', 30: 'D1V2', 27: 'D2V3', 22: 'D2V1', 19: 'D2V2', 14: 'D4V1', 11: 'D3V2', 6: 'D4V3', 3: 'D1V3',
       45: 'D4V2', 44: 'D3V2', 37: 'D3V1', 36: 'D3V1', 29: 'D3V3', 28: 'D4V1', 21: 'D3V3', 20: 'D4V3', 13: 'D1V2', 12: 'D4V1', 5: 'D1V2', 4: 'D3V1'}
GRID = [[48, 41, 40, 33, 32, 25, 24, 17, 16, 9, 8, 1],
        [47, 42, 39, 34, 31, 26, 23, 18, 15, 10, 7, 2],
        [46, 43, 38, 35, 30, 27, 22, 19, 14, 11, 6, 3],
        [45, 44, 37, 36, 29, 28, 21, 20, 13, 12, 5, 4]]
block = lambda p: 'Healthy' if p <= 12 else 'R3' if p <= 24 else 'R2' if p <= 36 else 'R1'
SOW = {'D1': '9 Dec 2025', 'D2': '18 Dec 2025', 'D3': '27 Dec 2025', 'D4': '9 Jan 2026'}
LEVELS = ['Healthy', 'Very low', 'Low', 'Moderate', 'High', 'Very high']
LEV_COL = {'Healthy': '1B7837', 'Very low': '7FBC41', 'Low': 'B8B800', 'Moderate': 'F1A340', 'High': 'E08214', 'Very high': 'B2182B'}

wdi = load_workbook(DI_XLSX)
wdv = load_workbook(DI_XLSX, data_only=True)
assert wdi.sheetnames == ['Plot_DI', '240226']
DIR = lambda p: 6 + p
for p in range(1, N + 1):
    assert wdi['Plot_DI'].cell(DIR(p), 1).value == p
LEV_NOW = {p: wdv['Plot_DI'].cell(DIR(p), 12).value for p in range(1, N + 1)}   # for static chart colours
assert set(LEV_NOW.values()) <= set(LEVELS)

gap_after = set(np.where(np.diff(wl) > 10)[0])
rows = []
for i in range(len(wl)):
    rows.append(i)
    if i in gap_after:
        rows.append(None)

F = 'Arial'
f_title = Font(name=F, size=14, bold=True, color='1B3A1C')
f_note = Font(name=F, size=10, color='333333')
f_hdr = Font(name=F, size=10, bold=True, color='FFFFFF')
f_bold = Font(name=F, size=10, bold=True)
f_in = Font(name=F, size=12, bold=True, color='0000FF')
fill_hdr = PatternFill('solid', fgColor='2C5F2D')
fill_in = PatternFill('solid', fgColor='FFFF00')
fill_lt = PatternFill('solid', fgColor='F2F2F2')
thin = Side(style='thin', color='BFBFBF')
box = Border(left=thin, right=thin, top=thin, bottom=thin)
center = Alignment(horizontal='center', vertical='center', wrap_text=True)


def hdr(ws, r, c, t, fill=fill_hdr):
    x = ws.cell(r, c, t)
    x.font, x.fill, x.alignment, x.border = f_hdr, fill, center, box
    return x


def series(ws, xcol, ycol, r1, r2, title_ref, color, width_pt=1.0, dash=None):
    s = Series(Reference(ws, min_col=ycol, min_row=r1, max_row=r2),
               Reference(ws, min_col=xcol, min_row=r1, max_row=r2), title_from_data=False)
    s.tx = SeriesLabel(strRef=StrRef(title_ref))
    s.marker.symbol = 'none'
    s.smooth = False
    s.graphicalProperties.line.solidFill = color
    s.graphicalProperties.line.width = int(width_pt * 12700)
    if dash:
        s.graphicalProperties.line.dashStyle = dash
    return s


def spec_chart(title, legend=True):
    ch = ScatterChart()
    ch.style = 13
    ch.title = title
    ch.x_axis.title = 'Wavelength (nm)'
    ch.y_axis.title = 'Reflectance (+0.17925 offset)'
    ch.x_axis.scaling.min, ch.x_axis.scaling.max = 400, 2400
    ch.x_axis.majorUnit = 200
    ch.y_axis.scaling.min = 0
    ch.x_axis.delete = ch.y_axis.delete = False
    ch.x_axis.majorGridlines = None
    ch.x_axis.tickLblPos = ch.y_axis.tickLblPos = 'low'
    ch.x_axis.number_format = '0'
    ch.y_axis.number_format = '0.0'
    ch.display_blanks = 'gap'
    ch.roundedCorners = False
    if legend:
        ch.legend.position = 'r'
        ch.legend.overlay = False
    else:
        ch.legend = None
    for t in (ch.title, ch.x_axis.title, ch.y_axis.title):
        t.overlay = False
    ch.width, ch.height = 30, 12.5
    return ch


wb = Workbook()
wb._fonts = IndexedList([Font(name=F, size=10, family=2)])

# ======================= Read me =======================
w0 = wb.active
w0.title = 'Read me'
w0.sheet_view.showGridLines = False
w0.column_dimensions['A'].width = 3
w0.column_dimensions['B'].width = 120
txt = [
    ('Plot-level mean spectrum of all pixels, disease severity and plot information – Headwall image of 24 Feb 2026', f_title),
    ('', None),
    ('Sheets', f_bold),
    ('Plot info – block, treatment, sowing date, variety, leaves scored, plot DI (%), DI range and severity level (linked to your sheet Plot_DI), pixels used; summary by severity level; field layout coloured by DI; bar chart of plot DI.', f_note),
    ('Mean spectra – mean reflectance of every plot (one column per plot) and one chart of the 48 spectra coloured by severity level.', f_note),
    ('Severity class mean – average spectrum of the plots in each severity level present (Healthy, High, Very high) and its chart.', f_note),
    ('One plot – type a plot number (1–48) in the yellow cell C3: chart of its mean spectrum ± 1 SD and its information.', f_note),
    ('SD spectra – standard deviation of the pixels of every plot in every band.', f_note),
    ('Plot_DI and 240226 – your file 24_02_26_Plot_DI.xlsx copied unchanged (leaf scores and DI formulas). A corrected leaf score updates the DI and level everywhere.', f_note),
    ('', None),
    ('How the plot spectrum was made', f_bold),
    ('Image 240226_corrected_bg0 (483 bands, 399.4–2397.6 nm); plot polygons 48_plot_roi_new.xml (ROI #k = Plot k). Every pixel whose centre lies inside the polygon is used, '
     'except background pixels (value 0 = outside the crop ROI mask). Plot spectrum = mean of these pixels in each band; SD = standard deviation (n − 1). No endmembers are used.', f_note),
    ('Reflectance includes the +0.17925 offset of 240226_corrected_bg0, kept on purpose so that all reflectance values are positive (decision of 16 Dec 2026). The same constant is added to every band and every pixel, so the spectral shape and the SD do not change.', f_note),
    ('Polygons of plots 1, 45 and 48 run slightly past the image edge; only the pixels inside the image are used (see Plot info).', f_note),
    ('Empty rows in the data mark the water-absorption gaps (898.6–916.2, 1329.4–1461.4, 1779.5–1971.5 nm), so chart lines break there.', f_note),
    ('Chart colours in "Mean spectra" follow the severity level at the time the file was made; the class-mean sheet recalculates by itself.', f_note),
    ('', None),
    ('Field layout and disease index', f_bold),
    ('Healthy block = plots 1–12 (fungicide-sprayed); R3 = 13–24, R2 = 25–36, R1 = 37–48. Treatment DxVy = sowing date D1–D4 (9 Dec, 18 Dec, 27 Dec 2025, 9 Jan 2026) × variety V1–V3.', f_note),
    ('DI = Σ(x × f) / (9 × Σf) × 100, x = leaf rating 0, 1, 3, 5, 7, 9, f = leaves at that rating (Liu et al., 2024, Computers and Electronics in Agriculture 225, 109285, '
     'https://doi.org/10.1016/j.compag.2024.109285). Rating key: Bisht, K.S., Rana, M., Upadhyay, P., Awasthi, R.P. (2018). Plant Pathology Journal 17(1), 11–18, '
     'https://doi.org/10.3923/ppj.2018.11.18 (your sheet cites Bisht et al., 2015).', f_note),
    ('Please check: the Plot_DI title says leaves were scored on 26-02-2026; the image is of 24-02-2026.', f_note),
]
for i, (t, f) in enumerate(txt, start=1):
    c = w0.cell(i, 2, t)
    if f:
        c.font = f
    c.alignment = Alignment(wrap_text=True, vertical='top')

# ======================= Plot info =======================
wi = wb.create_sheet('Plot info')
wi['A1'] = 'Plot information and disease severity – 48 plots, 24 Feb 2026'
wi['A1'].font = f_title
wi['A2'] = 'DI, leaves scored, DI range and severity level are linked to sheet Plot_DI. Click a plot number to see its spectrum in "One plot".'
wi['A2'].font = f_note
heads = ['Plot', 'Block', 'Treatment', 'Sowing date', 'Variety', 'Leaves scored', 'Plot DI (%)', 'DI range (%)', 'Severity level',
         'Pixels in polygon', 'Background left out', 'Outside image', 'Pixels used']
I0 = 4                                        # first data row (plot 1)
for c, t in enumerate(heads, start=1):
    hdr(wi, I0 - 1, c, t)
    wi.column_dimensions[L(c)].width = 12
wi.row_dimensions[I0 - 1].height = 30
for p in range(1, N + 1):
    r = I0 + p - 1
    d = TRT[p][:2]
    vals = [p, block(p), TRT[p], f'{d} – {SOW[d]}', TRT[p][2:], f'=Plot_DI!H{DIR(p)}', f'=Plot_DI!J{DIR(p)}',
            f'=Plot_DI!K{DIR(p)}', f'=Plot_DI!L{DIR(p)}'] + PIX[p]
    for c, v in enumerate(vals, start=1):
        x = wi.cell(r, c, v)
        x.alignment = center
        x.border = box
    wi.cell(r, 7).number_format = '0.0'
    for c in (10, 11, 12, 13):
        wi.cell(r, c).number_format = '#,##0'
wi.column_dimensions['D'].width = 16
IL = I0 + N - 1                                # 51

# summary by severity level
S0c = 15                                       # column O
wi.cell(I0 - 1, S0c - 0, None)
for c, t in enumerate(['Severity level', 'DI range (%)', 'Plots', 'Mean DI (%)'], start=S0c):
    hdr(wi, I0 - 1, c, t)
    wi.column_dimensions[L(c)].width = 13
for k, lev in enumerate(LEVELS):
    r = I0 + k
    rng_txt = ['0', '1–5', '6–10', '11–25', '26–50', '>50'][k]
    wi.cell(r, S0c, lev)
    wi.cell(r, S0c + 1, rng_txt)
    wi.cell(r, S0c + 2, f'=COUNTIF($I${I0}:$I${IL},{L(S0c)}{r})')
    wi.cell(r, S0c + 3, f'=IF({L(S0c + 2)}{r}=0,"–",AVERAGEIF($I${I0}:$I${IL},{L(S0c)}{r},$G${I0}:$G${IL}))').number_format = '0.0'
    for c in range(S0c, S0c + 4):
        wi.cell(r, c).alignment = center
        wi.cell(r, c).border = box
    wi.cell(r, S0c).fill = PatternFill('solid', fgColor=LEV_COL[lev])
    wi.cell(r, S0c).font = Font(name=F, size=10, bold=True, color='FFFFFF')
r = I0 + len(LEVELS)
wi.cell(r, S0c, 'Total').font = f_bold
wi.cell(r, S0c + 2, f'=SUM({L(S0c + 2)}{I0}:{L(S0c + 2)}{r - 1})').font = f_bold
for c in range(S0c, S0c + 4):
    wi.cell(r, c).alignment = center
    wi.cell(r, c).border = box

# field layout: plot number row + DI row (colour scale), channels after field rows 1 and 3
G0 = I0 + len(LEVELS) + 3                      # title row of the layout
wi.cell(G0, S0c, 'Field layout (top = facing field side): plot number above, DI (%) below, colour = DI').font = f_bold
for j, t in enumerate(['R1', 'R2', 'R3', 'Healthy (sprayed)']):
    x = wi.cell(G0 + 1, S0c + 3 * j, t)
    wi.merge_cells(start_row=G0 + 1, start_column=S0c + 3 * j, end_row=G0 + 1, end_column=S0c + 3 * j + 2)
    x.font, x.alignment = f_bold, center
r = G0 + 2
di_cells = []
for i, grow in enumerate(GRID):
    for j, p in enumerate(grow):
        a = wi.cell(r, S0c + j, f'{p} ({TRT[p]})')
        a.font = Font(name=F, size=8, bold=True)
        a.alignment, a.border, a.fill = center, box, fill_lt
        b = wi.cell(r + 1, S0c + j, f'=G{I0 + p - 1}')
        b.number_format = '0.0'
        b.alignment, b.border = center, box
        di_cells.append(b.coordinate)
    r += 2
    if i in (0, 2):
        wi.cell(r, S0c, 'channel').font = Font(name=F, size=8, italic=True, color='808080')
        r += 1
for j in range(12):
    wi.column_dimensions[L(S0c + j)].width = max(wi.column_dimensions[L(S0c + j)].width or 0, 11)
wi.conditional_formatting.add(f'{L(S0c)}{G0 + 2}:{L(S0c + 11)}{r}',
                              ColorScaleRule(start_type='num', start_value=0, start_color='1A9850',
                                             mid_type='num', mid_value=25, mid_color='FEE08B',
                                             end_type='num', end_value=50, end_color='D73027'))
# keep the colour scale off the plot-number rows: they are text, so the rule ignores them

bc = BarChart()
bc.type = 'col'
bc.title = 'Plot DI (%) – 24 Feb 2026 image date'
bc.y_axis.title = 'DI (%)'
bc.x_axis.title = 'Plot'
bc.add_data(Reference(wi, min_col=7, min_row=I0 - 1, max_row=IL), titles_from_data=True)
bc.set_categories(Reference(wi, min_col=1, min_row=I0, max_row=IL))
bc.legend = None
bc.gapWidth = 40
bc.series[0].graphicalProperties.solidFill = 'C51B7D'
bc.series[0].graphicalProperties.line.noFill = True
bc.y_axis.scaling.min = 0
bc.x_axis.delete = bc.y_axis.delete = False
bc.roundedCorners = False
bc.title.overlay = False
bc.x_axis.title.overlay = bc.y_axis.title.overlay = False
bc.width, bc.height = 30, 9
wi.add_chart(bc, f'A{IL + 3}')
wi.freeze_panes = f'B{I0}'

# ======================= data sheets (Mean spectra / SD spectra) =======================
D_LEV, D_DI, D_H, D0 = 27, 28, 29, 30         # level row, DI row, header row, first data row
DL = D0 + len(rows) - 1


def data_sheet(name, A, title):
    ws = wb.create_sheet(name)
    ws['A1'] = title
    ws['A1'].font = f_title
    ws.cell(D_LEV, 1, 'Severity level').font = f_bold
    ws.cell(D_DI, 1, 'Plot DI (%)').font = f_bold
    hdr(ws, D_H, 1, 'Wavelength (nm)')
    for p in range(1, N + 1):
        c = 1 + p
        ws.cell(D_LEV, c, f"='Plot info'!I{I0 + p - 1}").alignment = center
        x = ws.cell(D_DI, c, f"='Plot info'!G{I0 + p - 1}")
        x.number_format, x.alignment = '0.0', center
        hdr(ws, D_H, c, f'Plot {p}', PatternFill('solid', fgColor=LEV_COL[LEV_NOW[p]]))
        ws.column_dimensions[L(c)].width = 9
    for k, b in enumerate(rows):
        if b is None:
            continue
        ws.cell(D0 + k, 1, round(float(wl[b]), 3)).number_format = '0.0'
        for p in range(1, N + 1):
            ws.cell(D0 + k, 1 + p, round(float(A[b, p - 1]), 6)).number_format = '0.0000'
    ws.column_dimensions['A'].width = 16
    return ws


wm = data_sheet('Mean spectra', MEAN, 'Mean reflectance of all pixels of each plot (header colour = severity level)')
ch = spec_chart('Plot mean spectra – 48 plots, coloured by severity level')
for p in range(1, N + 1):
    ch.series.append(series(wm, 1, 1 + p, D0, DL, f"'Mean spectra'!${L(1 + p)}${D_H}", LEV_COL[LEV_NOW[p]], 1.0))
ch.legend = None
wm.add_chart(ch, 'A3')
wm['T3'] = 'Colours'
wm['T3'].font = f_bold
for k, lev in enumerate(l for l in LEVELS if l in LEV_NOW.values()):
    x = wm.cell(4 + k, 20, f'{lev} ({sum(v == lev for v in LEV_NOW.values())} plots)')
    x.font = Font(name=F, size=10, bold=True, color=LEV_COL[lev])

ws_sd = data_sheet('SD spectra', SD, 'Standard deviation of the pixels of each plot (n − 1)')

# ======================= Severity class mean =======================
CLASS = [l for l in LEVELS if l in LEV_NOW.values()]      # levels that have plots now
wc = wb.create_sheet('Severity class mean')
wc['A1'] = 'Average spectrum of the plots in each severity level (mean of plot means)'
wc['A1'].font = f_title
wc.cell(D_DI, 1, 'Plots in class').font = f_bold
hdr(wc, D_H, 1, 'Wavelength (nm)')
for k, lev in enumerate(CLASS):
    c = 2 + k
    x = wc.cell(D_DI, c, f"=COUNTIF('Mean spectra'!$B${D_LEV}:${L(1 + N)}${D_LEV},\"{lev}\")")
    x.alignment = center
    hdr(wc, D_H, c, lev, PatternFill('solid', fgColor=LEV_COL[lev]))
    wc.column_dimensions[L(c)].width = 12
for k, b in enumerate(rows):
    if b is None:
        continue
    r = D0 + k
    wc.cell(r, 1, round(float(wl[b]), 3)).number_format = '0.0'
    for j, lev in enumerate(CLASS):
        x = wc.cell(r, 2 + j, f"=IFERROR(AVERAGEIF('Mean spectra'!$B${D_LEV}:${L(1 + N)}${D_LEV},\"{lev}\",'Mean spectra'!$B{r}:${L(1 + N)}{r}),NA())")
        x.number_format = '0.0000'
wc.column_dimensions['A'].width = 16
chc = spec_chart('Mean spectrum by severity level')
for j, lev in enumerate(CLASS):
    chc.series.append(series(wc, 1, 2 + j, D0, DL, f"'Severity class mean'!${L(2 + j)}${D_H}", LEV_COL[lev], 2.0))
wc.add_chart(chc, 'A3')
wc['A2'] = 'Levels shown: ' + ', '.join(CLASS) + ' (the levels that have plots in your Plot_DI). If a corrected DI moves a plot to another level, rebuild this sheet.'
wc['A2'].font = f_note

# ======================= One plot =======================
wo = wb.create_sheet('One plot', 2)
wo['A1'] = 'Mean spectrum ± 1 SD of one plot'
wo['A1'].font = f_title
wo['A3'] = 'Type a plot number (1–48):'
wo['A3'].font = f_bold
wo['C3'] = 13
wo['C3'].font, wo['C3'].fill, wo['C3'].alignment, wo['C3'].border = f_in, fill_in, center, box
dv = DataValidation(type='whole', operator='between', formula1='1', formula2='48', showErrorMessage=True,
                    errorTitle='Plot number', error='Type a whole number from 1 to 48.')
wo.add_data_validation(dv)
dv.add('C3')
info = [('Block', 'B'), ('Treatment', 'C'), ('Sowing date', 'D'), ('Plot DI (%)', 'G'), ('Severity level', 'I'), ('Pixels used', 'M')]
for k, (t, col) in enumerate(info):
    wo.cell(3, 5 + 2 * k, t).font = f_bold
    x = wo.cell(3, 6 + 2 * k, f"=INDEX('Plot info'!${col}${I0}:${col}${IL},$C$3)")
    x.alignment = Alignment(horizontal='left')
    if col == 'G':
        x.number_format = '0.0'
    if col == 'M':
        x.number_format = '#,##0'
for c in range(5, 17):
    wo.column_dimensions[L(c)].width = 12
wo.column_dimensions['F'].width = 9
O_H, O0 = 29, 30
OL = O0 + len(rows) - 1
for c, t in enumerate(['Wavelength (nm)', 'Mean', 'Mean + SD', 'Mean − SD'], start=1):
    hdr(wo, O_H, c, t)
    wo.column_dimensions[L(c)].width = max(wo.column_dimensions[L(c)].width or 0, 13)
for k, b in enumerate(rows):
    if b is None:
        continue
    r = O0 + k
    wo.cell(r, 1, round(float(wl[b]), 3)).number_format = '0.0'
    m = f"INDEX('Mean spectra'!$B{r}:${L(1 + N)}{r},$C$3)"
    s = f"INDEX('SD spectra'!$B{r}:${L(1 + N)}{r},$C$3)"
    wo.cell(r, 2, f'={m}').number_format = '0.0000'
    wo.cell(r, 3, f'={m}+{s}').number_format = '0.0000'
    wo.cell(r, 4, f'={m}-{s}').number_format = '0.0000'
cho = spec_chart('Selected plot: mean spectrum ± 1 SD of its pixels')
cho.series.append(series(wo, 1, 2, O0, OL, f"'One plot'!$B${O_H}", '1B5E20', 2.25))
cho.series.append(series(wo, 1, 3, O0, OL, f"'One plot'!$C${O_H}", '7F7F7F', 1.0, 'dash'))
cho.series.append(series(wo, 1, 4, O0, OL, f"'One plot'!$D${O_H}", '7F7F7F', 1.0, 'dash'))
cho.height = 11.5
wo.add_chart(cho, 'A5')
# hyperlinks from Plot info to One plot
for p in range(1, N + 1):
    x = wi.cell(I0 + p - 1, 1)
    x.hyperlink = "#'One plot'!C3"
    x.font = Font(name=F, size=10, color='0563C1', underline='single')


# ======================= user's DI sheets (copied unchanged) =======================
def copy_sheet(src, index):
    dst = wb.create_sheet(src.title, index)
    for row in src.iter_rows():
        for c in row:
            if c.value is None and not c.has_style:
                continue
            d = dst.cell(c.row, c.column, c.value)
            if c.has_style:
                d.font, d.fill, d.border = copy(c.font), copy(c.fill), copy(c.border)
                d.alignment, d.protection, d.number_format = copy(c.alignment), copy(c.protection), c.number_format
            if c.comment is not None:
                d.comment = Comment(c.comment.text, c.comment.author, width=c.comment.width, height=c.comment.height)
    for rng in src.merged_cells.ranges:
        dst.merge_cells(str(rng))
    for k, cd in src.column_dimensions.items():
        if cd.width:
            dd = dst.column_dimensions[k]
            dd.width, dd.min, dd.max, dd.hidden = cd.width, cd.min, cd.max, cd.hidden
    for k, rd in src.row_dimensions.items():
        if rd.height:
            dst.row_dimensions[k].height = rd.height
    dst.freeze_panes = src.freeze_panes
    if src.sheet_view.zoomScale:
        dst.sheet_view.zoomScale = src.sheet_view.zoomScale
    assert not src.conditional_formatting and not src.data_validations.dataValidation and not src._charts and not src._images
    return dst


copy_sheet(wdi['Plot_DI'], len(wb.sheetnames))
copy_sheet(wdi['240226'], len(wb.sheetnames))
wb.move_sheet('Severity class mean', offset=-(wb.sheetnames.index('Severity class mean') - 3))
print(wb.sheetnames)
wb.save(OUT)
print('saved', OUT)
