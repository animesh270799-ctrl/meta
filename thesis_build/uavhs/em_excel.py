"""Excel of the SMACC endmembers of every plot (Headwall HS image of 24 Feb 2026).

Input : ENVI spectral library of 48 plots x 30 SMACC endmembers (original reflectance,
        offset 0.1794 removed) + the 'positive' library (original + 0.1794) for a check.
Output: one sheet per plot with Keep switches (1/0), a chart of the 30 endmember spectra,
        a chart of the average of the kept endmembers (updates when an endmember is
        switched off), the data; a sheet with the kept-endmember average of all plots;
        a plot-information sheet (block, treatment, DI linked to the user's DI sheet, field
        layout); and the user's DI workbook (sheets Plot_DI and 240226) copied unchanged.

Run   : python3 -I em_excel.py DATA_DIR OUT.xlsx PLOT_DI.xlsx
        DATA_DIR holds orig.sli/.hdr + pos.sli/.hdr (first SMACC run), or lib.sli/.hdr
        (SMACC run on 240226_corrected_bg0 = image + 0.17925, background 0; notebook smacc_30_endmembers_per_plot).
"""
import re
import sys
from copy import copy

import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.chart import Reference, ScatterChart, Series
from openpyxl.chart.layout import Layout, ManualLayout
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

DATA, OUT, DI_XLSX = sys.argv[1], sys.argv[2], sys.argv[3]
N_EM, N_PLOT, OFFSET = 30, 48, 0.1794


def read_lib(stem):
    h = open(f'{DATA}/{stem}.hdr', encoding='utf-8').read()
    ns = int(re.search(r'samples\s*=\s*(\d+)', h).group(1))
    nl = int(re.search(r'lines\s*=\s*(\d+)', h).group(1))
    assert re.search(r'data type\s*=\s*4', h) and re.search(r'byte order\s*=\s*0', h)
    names = [n.strip() for n in re.search(r'spectra names = \{(.*?)\}', h, re.S).group(1).split(',')]
    wl = np.array([float(v) for v in re.search(r'wavelength = \{(.*?)\}', h, re.S).group(1).replace('\n', ' ').split(',')])
    x = np.fromfile(f'{DATA}/{stem}.sli', '<f4').reshape(nl, ns)
    return names, wl, x


import os
BG0 = not os.path.exists(f'{DATA}/orig.sli')       # new run: one library lib.sli (image 240226_corrected_bg0)
if BG0:
    names, wl, R = read_lib('lib')
else:
    names, wl, R = read_lib('orig')
    names_p, wl_p, Rp = read_lib('pos')
    assert names == names_p and np.allclose(wl, wl_p)
    assert np.abs((Rp - R) - OFFSET).max() < 1e-6, 'positive library is not original + 0.1794'
assert len(names) == N_PLOT * N_EM and R.shape[1] == len(wl) == 483
for k, n in enumerate(names):          # order: Plot1 EM1..EM30, Plot2 EM1.., ...
    p, e = divmod(k, N_EM)
    assert n.startswith(f'Plot{p + 1} EM{e + 1} ('), n
pix = [re.search(r'\((.*?)\)', n).group(1) for n in names]

# rows of the data block: one row per band, an empty row at each water-absorption gap
gap_after = set(np.where(np.diff(wl) > 10)[0])          # 898.6|916.2, 1329.4|1461.4, 1779.5|1971.5
rows = []                                                  # (band index or None)
for i in range(len(wl)):
    rows.append(i)
    if i in gap_after:
        rows.append(None)
status = lambda p: 'healthy' if p <= 12 else 'diseased'   # 2025-26 plan: plots 1-12 fungicide-sprayed

# ---------------- field layout (user's layout image; same plan as acm/layout.json and asd26 meta.csv) ----------------
GRID = [[48, 41, 40, 33, 32, 25, 24, 17, 16, 9, 8, 1],          # top row = facing-field side
        [47, 42, 39, 34, 31, 26, 23, 18, 15, 10, 7, 2],
        [46, 43, 38, 35, 30, 27, 22, 19, 14, 11, 6, 3],
        [45, 44, 37, 36, 29, 28, 21, 20, 13, 12, 5, 4]]
TRT = {48: 'D3V3', 41: 'D1V1', 40: 'D2V3', 33: 'D4V3', 32: 'D3V2', 25: 'D1V3', 24: 'D1V1', 17: 'D3V2', 16: 'D2V3', 9: 'D2V1', 8: 'D2V3', 1: 'D4V2',
       47: 'D4V1', 42: 'D1V2', 39: 'D2V2', 34: 'D1V1', 31: 'D2V1', 26: 'D4V2', 23: 'D1V3', 18: 'D4V2', 15: 'D3V1', 10: 'D3V3', 7: 'D1V1', 2: 'D2V2',
       46: 'D4V3', 43: 'D2V1', 38: 'D1V3', 35: 'D2V2', 30: 'D1V2', 27: 'D2V3', 22: 'D2V1', 19: 'D2V2', 14: 'D4V1', 11: 'D3V2', 6: 'D4V3', 3: 'D1V3',
       45: 'D4V2', 44: 'D3V2', 37: 'D3V1', 36: 'D3V1', 29: 'D3V3', 28: 'D4V1', 21: 'D3V3', 20: 'D4V3', 13: 'D1V2', 12: 'D4V1', 5: 'D1V2', 4: 'D3V1'}
block = lambda p: 'Healthy' if p <= 12 else 'R3' if p <= 24 else 'R2' if p <= 36 else 'R1'
BLOCK_FILL = {'R1': 'E7E6E6', 'R2': 'FFF2CC', 'R3': 'E2EFDA', 'Healthy': 'F8CBAD'}   # colours of the layout image
SOW = {'D1': '9 Dec 2025', 'D2': '18 Dec 2025', 'D3': '27 Dec 2025', 'D4': '9 Jan 2026'}
assert sorted(TRT) == list(range(1, N_PLOT + 1)) and sorted(sum(GRID, [])) == list(range(1, N_PLOT + 1))
for b_ in ('Healthy', 'R1', 'R2', 'R3'):
    assert sorted(TRT[p] for p in TRT if block(p) == b_) == sorted(f'D{d}V{v}' for d in range(1, 5) for v in range(1, 4)), b_
for j in range(12):                                      # columns 1-3 R1, 4-6 R2, 7-9 R3, 10-12 healthy
    assert {block(GRID[i][j]) for i in range(4)} == {['R1', 'R2', 'R3', 'Healthy'][j // 3]}

# ---------------- user's DI workbook ----------------
wdi = load_workbook(DI_XLSX)
assert wdi.sheetnames == ['Plot_DI', '240226'], wdi.sheetnames
DIR = lambda p: 6 + p                                   # row of plot p in Plot_DI (A7 = plot 1 ... A54 = plot 48)
for p in range(1, N_PLOT + 1):
    assert wdi['Plot_DI'].cell(DIR(p), 1).value == p

# ---------------- styles ----------------
F = 'Arial'
f_title = Font(name=F, size=14, bold=True, color='1B3A1C')
f_note = Font(name=F, size=10, color='333333')
f_hdr = Font(name=F, size=10, bold=True, color='FFFFFF')
f_body = Font(name=F, size=10)
f_in = Font(name=F, size=10, bold=True, color='0000FF')      # input cells (blue)
f_bold = Font(name=F, size=10, bold=True)
fill_hdr = PatternFill('solid', fgColor='2C5F2D')
fill_in = PatternFill('solid', fgColor='FFF2CC')
fill_off = PatternFill('solid', fgColor='F4CCCC')
fill_avg = PatternFill('solid', fgColor='E2EFDA')
fill_help = PatternFill('solid', fgColor='EDEDED')
thin = Side(style='thin', color='BFBFBF')
box = Border(left=thin, right=thin, top=thin, bottom=thin)
center = Alignment(horizontal='center', vertical='center', wrap_text=True)
wrap = Alignment(wrap_text=True, vertical='top')

C_EM, C_AVG, C_ALL, C_HI = '9FB3C8', '1B5E20', '7F7F7F', 'D55E00'   # context grey-blue, avg green, all-30 grey, highlight
C_H, C_D = '1B7837', 'C51B7D'                                       # healthy / diseased (summary chart)


def hdr(ws, r, c, v, w=None):
    x = ws.cell(r, c, v)
    x.font, x.fill, x.alignment, x.border = f_hdr, fill_hdr, center, box
    return x


def line_series(ws, xcol, ycol, r1, r2, title_ref=None, title=None, color='000000', width_pt=1.0, dash=None):
    s = Series(Reference(ws, min_col=ycol, min_row=r1, max_row=r2), Reference(ws, min_col=xcol, min_row=r1, max_row=r2),
               title=title)
    if title_ref is not None:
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


def printable(ws, area, landscape=True):
    """one printed page per sheet: print area, landscape, fit to one page"""
    from openpyxl.worksheet.properties import PageSetupProperties
    ws.print_area = area
    ws.page_setup.orientation = 'landscape' if landscape else 'portrait'
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 1
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


def new_chart(title, ytitle='Reflectance', legend=True):
    ch = ScatterChart()
    ch.title = title
    ch.style = 13
    ch.scatterStyle = 'line'
    ch.roundedCorners = False
    ch.display_blanks = 'gap'
    ch.x_axis.title = 'Wavelength (nm)'
    ch.y_axis.title = ytitle
    ch.x_axis.scaling.min, ch.x_axis.scaling.max = 350, 2450
    ch.x_axis.majorUnit = 200
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.x_axis.majorGridlines = None
    ch.y_axis.number_format = '0.00'
    ch.x_axis.number_format = '0'
    ch.x_axis.tickLblPos = 'low'        # wavelength labels at the bottom edge (values go below 0)
    ch.y_axis.tickLblPos = 'low'
    ch.title.overlay = False
    ch.x_axis.title.overlay = False
    ch.y_axis.title.overlay = False
    if legend:
        ch.legend.position = 'b'
        ch.legend.overlay = False
    else:
        ch.legend = None
    return ch


wb = Workbook()
from openpyxl.utils.indexed_list import IndexedList
wb._fonts = IndexedList([Font(name=F, size=10, family=2)])     # default cell font = Arial 10
# ======================= Read me =======================
ws0 = wb.active
ws0.title = 'Read me'
ws0.sheet_view.showGridLines = False
ws0.column_dimensions['A'].width = 4
ws0.column_dimensions['B'].width = 120
SRC_BG0 = [
    ('Input: All_plots_SMACC30_240226_bg0.sli/.hdr (ENVI spectral library, 1440 spectra = 48 plots × 30 endmembers, 483 bands, 399.4–2397.6 nm) from the notebook smacc_30_endmembers_per_plot.ipynb: SMACC run on every plot of the image 240226_corrected_bg0 with the ROI file 48_plot_roi_new.xml (ROI #k = Plot k; background pixels left out). Names give the pixel of each endmember (s = sample, l = line, ENVI 1-based).', f_note),
    ('Reflectance = image 240226_corrected_bg0 = subset_200526 + 0.17925 on the field pixels (all values are positive; lowest value 0.186 at 450 nm). Subtract 0.17925 to get the reflectance before the offset; the spectral shapes and your choice of endmembers do not change.', f_note),
    ('Polygons of plots 1, 45 and 48 run slightly past the image edge; only the pixels inside the image were used.', f_note),
]
txt = [
    ('SMACC endmembers of the 48 plots – Headwall hyperspectral image of 24 Feb 2026', f_title),
    ('', None),
    ('What is in this file', f_bold),
    ('• One sheet per plot (Plot 1 … Plot 48): the 30 SMACC endmember spectra of that plot, a chart of all 30 spectra in one graph, and the average spectrum of the endmembers you keep.', f_note),
    ('• Sheet "All plots average": the average of the kept endmembers of every plot (one column per plot) and one chart of all 48 averages. It updates when you change any plot sheet.', f_note),
    ('• Sheet "Plot info": block, treatment, sowing date, variety, leaves scored, plot DI, DI range and severity level of every plot (linked to sheet Plot_DI), endmembers kept, and the field layout with the DI of each plot. Click a plot number to open its sheet.', f_note),
    ('• Sheets "Plot_DI" and "240226": your file 24_02_26_Plot_DI.xlsx copied unchanged (leaf scores and DI formulas). If you correct a leaf score in 240226, the DI and the severity level update in Plot info, in the plot sheets and in All plots average.', f_note),
    ('', None),
    ('How to remove an endmember', f_bold),
    ('1. Open a plot sheet. In the table on the left, column C "Keep", type 0 for an endmember you want to remove (the cell turns red). Type 1 to bring it back.', f_note),
    ('2. The removed spectrum disappears from the endmember chart, and the average column and the average chart are recomputed from the endmembers that are left.', f_note),
    ('3. To see one endmember clearly, type its number (1–30) in cell B38 "Highlight endmember no."; it is drawn as a thick orange line (also when it is removed). In Excel, resting the mouse on a line shows its name (EM1 … EM30).', f_note),
    ('4. Hints in the table: mean red (660–690 nm) and NIR (780–880 nm) reflectance and NIR − red of each endmember. A green-vegetation spectrum has high NIR and a large NIR − red; shadow is low in all bands; soil has a small NIR − red.', f_note),
    ('5. Only the blue numbers on yellow cells are inputs (Keep and Highlight). Do not type in the data or helper columns. (In your sheets Plot_DI and 240226 the leaf scores and the blue DI limits are the inputs, as in your file.)', f_note),
    ('', None),
    ('Formulas', f_bold),
    ('Average of kept endmembers (for each band) = Σ(reflectance × Keep) / number kept;  Average of all 30 = mean of the 30 endmembers (unchanged, for comparison).', f_note),
    ('Chart helper columns (grey) = the reflectance when Keep = 1, otherwise NA() (Excel shows N/A with a # sign), so a removed endmember is not drawn. N/A in those columns is intended.', f_note),
    ('', None),
    ('Data source and checks', f_bold),
] + (SRC_BG0 if BG0 else [
    ('Input: All_plots_SMACC30_240226_positive_original_reflectance.sli/.hdr (ENVI spectral library, 1440 spectra = 48 plots × 30 endmembers, 483 bands, 399.4–2397.6 nm). Names give the pixel of each endmember (s = sample, l = line).', f_note),
    ('Values are the ORIGINAL reflectance (SMACC offset 0.1794 removed). The "positive" library (All_plots_SMACC30_240226_positive.sli) was checked: it equals original + 0.1794 for all 695 520 values, so the spectral shapes and your choice of endmembers are the same in both; add 0.1794 to any value to get the positive library.', f_note),
    ('Note: many endmembers are negative in the visible region (median −0.13 at 670 nm), while the plot-mean reflectance of the same image is positive (≈ 0.02 at 670 nm). SMACC picks the most extreme pixels, so negative or very dark endmembers are likely noise or shadow pixels – check them first.', f_note),
]) + [
    ('Empty rows in the data tables mark the removed water-absorption regions (898.6–916.2, 1329.4–1461.4 and 1779.5–1971.5 nm), so the chart lines break there.', f_note),
    ('Field layout (your layout image; it matches the plot plan used in the earlier 2025-26 files): Healthy block = plots 1–12 (fungicide-sprayed); R3 = plots 13–24, R2 = 25–36, R1 = 37–48 (unsprayed). Treatment DxVy = sowing date D1–D4 (9 Dec, 18 Dec, 27 Dec 2025, 9 Jan 2026) × variety V1–V3; each block has all 12 treatments once.', f_note),
    ('Disease index (your Plot_DI sheet): DI = Σ(x × f) / (9 × Σf) × 100, x = leaf rating 0, 1, 3, 5, 7, 9, f = number of leaves at that rating (Liu et al., 2024, Computers and Electronics in Agriculture 225, 109285, https://doi.org/10.1016/j.compag.2024.109285). Leaf rating key: Bisht, K.S., Rana, M., Upadhyay, P., Awasthi, R.P. (2018). Disease assessment key for white rust disease caused by Albugo candida, in rapeseed-mustard. Plant Pathology Journal 17(1), 11–18, https://doi.org/10.3923/ppj.2018.11.18 (your sheet says Bisht et al., 2015; the published key is 2018).', f_note),
    ('Please check: the title of Plot_DI says the leaves were scored on 26-02-2026, while the file and the sheet are named 24-02-26 (the image date).', f_note),
    ('Method: SMACC = sequential maximum angle convex cone (Gruninger, J., Ratkowski, A.J., Hoke, M.L. (2004). The sequential maximum angle convex cone (SMACC) endmember model. Proceedings of SPIE 5425, 1–14. https://doi.org/10.1117/12.543794).', f_note),
]
printable(ws0, f'A1:B{len(txt)}', landscape=False)
for i, (t, f) in enumerate(txt, start=1):
    c = ws0.cell(i, 2, t)
    if f is not None:
        c.font = f
    c.alignment = Alignment(wrap_text=True, vertical='top')

# ======================= plot sheets =======================
R_CT = 5                       # first endmember row of the control table
R_KEEPLINK, R_H, R0 = 48, 49, 50    # data block: keep row, header row, first data row
RL = R0 + len(rows) - 1
C_WL, C_EM1 = 1, 2
C_AVGK, C_AVGA = C_EM1 + N_EM, C_EM1 + N_EM + 1          # AF, AG
C_H1 = C_AVGA + 2                                         # helper EM1 shown (AI)
C_HI_COL = C_H1 + N_EM                                    # highlighted EM
band_rows = {b: R0 + k for k, b in enumerate(rows) if b is not None}
red_rows = [band_rows[i] for i in range(len(wl)) if 660 <= wl[i] <= 690]
nir_rows = [band_rows[i] for i in range(len(wl)) if 780 <= wl[i] <= 880]
assert red_rows == list(range(red_rows[0], red_rows[-1] + 1)) and nir_rows == list(range(nir_rows[0], nir_rows[-1] + 1))

dv_keep = None
plot_sheets = []
for p in range(1, N_PLOT + 1):
    ws = wb.create_sheet(f'Plot {p}')
    plot_sheets.append(ws.title)
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 90
    X = R[(p - 1) * N_EM: p * N_EM]
    ws['A1'] = f'Plot {p} – {block(p)}, {TRT[p]} ({status(p)}) – 30 SMACC endmembers, Headwall hyperspectral image of 24 Feb 2026'
    ws['A1'].font = f_title
    ws['A2'] = 'Type 0 in column C to remove an endmember, 1 to keep it. The endmember chart, the average column and the average chart update at once. ' + ('Reflectance = image 240226_corrected_bg0 (= corrected reflectance + 0.17925).' if BG0 else 'Reflectance = original (offset 0.1794 removed).')
    ws['A2'].font = f_note
    for c, t in enumerate(['Endmember', 'Pixel (sample, line)', 'Keep (1 = keep, 0 = remove)', 'Red 660–690 nm', 'NIR 780–880 nm', 'NIR − red'], start=1):
        hdr(ws, 4, c, t)
    ws.row_dimensions[4].height = 30
    for e in range(N_EM):
        r = R_CT + e
        col = L(C_EM1 + e)
        ws.cell(r, 1, f'EM{e + 1}').font = f_bold
        ws.cell(r, 2, pix[(p - 1) * N_EM + e]).font = f_body
        k = ws.cell(r, 3, 1)
        k.font, k.fill, k.alignment = f_in, fill_in, Alignment(horizontal='center')
        ws.cell(r, 4, f'=AVERAGE({col}{red_rows[0]}:{col}{red_rows[-1]})')
        ws.cell(r, 5, f'=AVERAGE({col}{nir_rows[0]}:{col}{nir_rows[-1]})')
        ws.cell(r, 6, f'=E{r}-D{r}')
        for c in range(1, 7):
            ws.cell(r, c).border = box
            if c >= 4:
                ws.cell(r, c).number_format = '0.000'
                ws.cell(r, c).font = f_body
    last = R_CT + N_EM - 1                                   # row 34
    ws.cell(last + 2, 1, 'Endmembers kept').font = f_bold
    ws.cell(last + 2, 3, f'=SUM(C{R_CT}:C{last})').font = f_bold
    ws.cell(last + 2, 3).alignment = Alignment(horizontal='center')
    ws.cell(last + 3, 1, 'Endmembers removed').font = f_bold
    ws.cell(last + 3, 3, f'={N_EM}-C{last + 2}').font = f_bold
    ws.cell(last + 3, 3).alignment = Alignment(horizontal='center')
    ws.cell(last + 4, 1, 'Highlight endmember no.').font = f_bold
    hi = ws.cell(last + 4, 2, 1)                              # B38
    hi.font, hi.fill, hi.alignment = f_in, fill_in, Alignment(horizontal='center')
    assert hi.coordinate == 'B38'
    ws.cell(last + 4, 3, '← type 1–30').font = f_note
    ws.cell(last + 6, 1, 'Chart lines: grey-blue = the endmembers kept; orange = the highlighted endmember; dark green = average of the kept endmembers.').font = f_note
    # plot information (rows 42-45): DI linked to the user's Plot_DI sheet
    info = [('Block', block(p), None), ('Treatment', f'{TRT[p]} (sown {SOW[TRT[p][:2]]}, variety {TRT[p][2:]})', None),
            ('Plot DI (%)', f'=Plot_DI!J{DIR(p)}', '0.0'), ('Severity level', f'=Plot_DI!L{DIR(p)}', None)]
    for i, (lab, val, fmt) in enumerate(info):
        r = last + 8 + i                                      # 42 ... 45
        ws.cell(r, 1, lab).font = f_bold
        v = ws.cell(r, 2, val)
        v.font = Font(name=F, size=10, bold=True, color='008000' if str(val).startswith('=') else '000000')
        v.alignment = Alignment(horizontal='left')
        if fmt:
            v.number_format = fmt
    assert ws.cell(last + 11, 1).value == 'Severity level' and last + 11 == 45

    dvk = DataValidation(type='list', formula1='"1,0"', allow_blank=False, showErrorMessage=True,
                         errorTitle='Keep', error='Type 1 (keep) or 0 (remove).')
    dvh = DataValidation(type='whole', operator='between', formula1='1', formula2=str(N_EM), showErrorMessage=True,
                         errorTitle='Highlight', error='Type an endmember number from 1 to 30.')
    ws.add_data_validation(dvk)
    ws.add_data_validation(dvh)
    dvk.add(f'C{R_CT}:C{last}')
    dvh.add('B38')
    ws.conditional_formatting.add(f'A{R_CT}:F{last}', FormulaRule(formula=[f'$C{R_CT}=0'], fill=fill_off, font=Font(name=F, color='9C0006', strike=True)))

    # ---- data block ----
    ws.cell(R_KEEPLINK - 1, 1, 'DATA – reflectance of the 30 endmembers (columns B–AE), average of the kept endmembers (AF), average of all 30 (AG); grey columns = chart helpers (do not edit)').font = f_bold
    ws.cell(R_KEEPLINK, 1, 'Keep →').font = f_bold
    hdr(ws, R_H, C_WL, 'Wavelength (nm)')
    for e in range(N_EM):
        c = C_EM1 + e
        ws.cell(R_KEEPLINK, c, f'=$C${R_CT + e}').alignment = Alignment(horizontal='center')
        hdr(ws, R_H, c, f'EM{e + 1}')
        ch_ = ws.cell(R_H, C_H1 + e, f'EM{e + 1}')
        ch_.font, ch_.fill, ch_.alignment, ch_.border = f_bold, fill_help, center, box
    hdr(ws, R_H, C_AVGK, 'Average of kept endmembers')
    hdr(ws, R_H, C_AVGA, 'Average of all 30')
    c = ws.cell(R_H, C_HI_COL, '=\"Highlighted EM\"&B38')
    c.font, c.fill, c.alignment, c.border = f_bold, fill_help, center, box
    ws.cell(R_KEEPLINK, C_H1, 'Chart helpers: reflectance if Keep = 1, else NA() (not drawn)').font = f_note
    ws.row_dimensions[R_H].height = 42
    em1, emN = L(C_EM1), L(C_EM1 + N_EM - 1)
    kept = f'$C${last + 2}'
    for k, b in enumerate(rows):
        r = R0 + k
        if b is None:
            continue
        ws.cell(r, C_WL, round(float(wl[b]), 3)).number_format = '0.0'
        for e in range(N_EM):
            v = ws.cell(r, C_EM1 + e, round(float(X[e, b]), 6))
            v.number_format = '0.0000'
            col = L(C_EM1 + e)
            h = ws.cell(r, C_H1 + e, f'=IF({col}${R_KEEPLINK}=1,{col}{r},NA())')
            h.number_format = '0.0000'
        a = ws.cell(r, C_AVGK, f'=IF({kept}=0,NA(),SUMPRODUCT({em1}{r}:{emN}{r},{em1}${R_KEEPLINK}:{emN}${R_KEEPLINK})/{kept})')
        a.number_format, a.fill, a.font = '0.0000', fill_avg, f_bold
        g = ws.cell(r, C_AVGA, f'=AVERAGE({em1}{r}:{emN}{r})')
        g.number_format = '0.0000'
        hcell = ws.cell(r, C_HI_COL, f'=INDEX({em1}{r}:{emN}{r},1,$B$38)')
        hcell.number_format = '0.0000'
    ws.conditional_formatting.add(f'{em1}{R_KEEPLINK}:{emN}{R_H}', FormulaRule(formula=[f'{em1}${R_KEEPLINK}=0'], fill=fill_off, font=Font(name=F, color='9C0006', bold=True)))
    ws.column_dimensions['A'].width = 24
    ws.column_dimensions['B'].width = 17
    ws.column_dimensions['C'].width = 13
    for c in range(4, C_HI_COL + 1):
        if c >= 7:
            ws.column_dimensions[L(c)].width = 9.5
    for c in (4, 5, 6):
        ws.column_dimensions[L(c)].width = 10
    ws.column_dimensions[L(C_AVGK)].width = 13
    ws.column_dimensions[L(C_AVGA)].width = 11
    ws.freeze_panes = None

    # ---- chart 1: 30 endmembers ----
    ch = new_chart(f'Plot {p} ({block(p)}, {TRT[p]}): 30 SMACC endmembers (removed ones not drawn)', legend=False)
    for e in range(N_EM):
        ch.series.append(line_series(ws, C_WL, C_H1 + e, R0, RL, title_ref=f"'{ws.title}'!${L(C_H1 + e)}${R_H}",
                                     color=C_EM, width_pt=0.75))
    ch.series.append(line_series(ws, C_WL, C_AVGK, R0, RL, title_ref=f"'{ws.title}'!${L(C_AVGK)}${R_H}", color=C_AVG, width_pt=2.25))
    ch.series.append(line_series(ws, C_WL, C_HI_COL, R0, RL, title_ref=f"'{ws.title}'!${L(C_HI_COL)}${R_H}", color=C_HI, width_pt=2.0))
    ch.width, ch.height = 24, 10.5
    ws.add_chart(ch, 'H3')
    # ---- chart 2: average of the kept endmembers ----
    ch2 = new_chart(f'Plot {p} ({block(p)}, {TRT[p]}): average spectrum of the kept endmembers', legend=True)
    ch2.series.append(line_series(ws, C_WL, C_AVGK, R0, RL, title_ref=f"'{ws.title}'!${L(C_AVGK)}${R_H}", color=C_AVG, width_pt=2.25))
    ch2.series.append(line_series(ws, C_WL, C_AVGA, R0, RL, title_ref=f"'{ws.title}'!${L(C_AVGA)}${R_H}", color=C_ALL, width_pt=1.25, dash='dash'))
    ch2.width, ch2.height = 24, 10.5
    ws.add_chart(ch2, 'H25')
    printable(ws, 'A1:U46')

# ======================= All plots average =======================
wa = wb.create_sheet('All plots average', 1)
wa.sheet_view.showGridLines = False
wa['A1'] = 'Average spectrum of the kept endmembers of every plot – Headwall hyperspectral image of 24 Feb 2026'
wa['A1'].font = f_title
wa['A2'] = 'Linked to the plot sheets: when you remove an endmember in a plot sheet, that plot\'s column and line change here. Green = healthy block (plots 1–12); magenta = unsprayed plots R1–R3 (13–48). DI and severity level are linked to sheet Plot_DI.'
wa['A2'].font = f_note
S_BLK, S_TRT, S_DI, S_LEV, S_KEPT, S_H, S0 = 30, 31, 32, 33, 34, 35, 36
SL = S0 + len(rows) - 1
for r_, t_ in ((S_BLK, 'Block'), (S_TRT, 'Treatment'), (S_DI, 'Plot DI (%)'), (S_LEV, 'Severity level'), (S_KEPT, 'Endmembers kept')):
    wa.cell(r_, 1, t_).font = f_bold
hdr(wa, S_H, 1, 'Wavelength (nm)')
mid = Alignment(horizontal='center')
for p in range(1, N_PLOT + 1):
    c = 1 + p
    x = wa.cell(S_BLK, c, block(p))
    x.alignment, x.font, x.fill = mid, Font(name=F, size=10, bold=True, color=C_H if p <= 12 else C_D), PatternFill('solid', fgColor=BLOCK_FILL[block(p)])
    wa.cell(S_TRT, c, TRT[p]).alignment = mid
    x = wa.cell(S_DI, c, f'=Plot_DI!J{DIR(p)}')
    x.alignment, x.number_format, x.font = mid, '0.0', Font(name=F, size=10, color='008000')
    x = wa.cell(S_LEV, c, f'=Plot_DI!L{DIR(p)}')
    x.alignment, x.font = Alignment(horizontal='center', wrap_text=True), Font(name=F, size=10, color='008000')
    wa.cell(S_KEPT, c, f"='Plot {p}'!$C$36").alignment = mid
    hdr(wa, S_H, c, f'Plot {p}')
    wa.column_dimensions[L(c)].width = 9.5
wa.column_dimensions['A'].width = 16
for k, b in enumerate(rows):
    r = S0 + k
    if b is None:
        continue
    wa.cell(r, 1, round(float(wl[b]), 3)).number_format = '0.0'
    src = R0 + k
    for p in range(1, N_PLOT + 1):
        x = wa.cell(r, 1 + p, f"='Plot {p}'!${L(C_AVGK)}${src}")
        x.number_format = '0.0000'
cha = new_chart('Average spectrum of the kept endmembers, 48 plots (green = healthy block, magenta = R1–R3)', legend=False)
for p in range(1, N_PLOT + 1):
    cha.series.append(line_series(wa, 1, 1 + p, S0, SL, title_ref=f"'All plots average'!${L(1 + p)}${S_H}",
                                  color=C_H if p <= 12 else C_D, width_pt=1.0))
cha.width, cha.height = 30, 12.5
wa.add_chart(cha, 'A4')
printable(wa, f'A1:{L(1 + N_PLOT)}{S_KEPT}')

# ======================= Plot info (treatment, DI, field layout) =======================
wi = wb.create_sheet('Plot info', 1)
wi.sheet_view.showGridLines = False
wi['A1'] = 'Plot information – block, treatment and disease index (DI) of the 48 plots'
wi['A1'].font = f_title
wi['A2'] = 'Block and treatment from your field layout; leaves scored, DI, DI range and severity level are linked to sheet Plot_DI (green). Click a plot number to open its sheet.'
wi['A2'].font = f_note
heads = ['Plot', 'Block', 'Treatment', 'Sowing date (D)', 'Variety (V)', 'Leaves scored', 'Plot DI (%)', 'DI range (%)', 'Severity level', 'Endmembers kept']
for c, t in enumerate(heads, start=1):
    hdr(wi, 4, c, t)
wi.row_dimensions[4].height = 30
f_link = Font(name=F, size=10, color='008000')
for p in range(1, N_PLOT + 1):
    r = 4 + p
    d, v = TRT[p][:2], TRT[p][2:]
    x = wi.cell(r, 1, p)
    x.hyperlink = f"#'Plot {p}'!A1"
    x.font = Font(name=F, size=10, color='0563C1', underline='single')
    wi.cell(r, 2, block(p)).fill = PatternFill('solid', fgColor=BLOCK_FILL[block(p)])
    wi.cell(r, 3, TRT[p])
    wi.cell(r, 4, f'{d} – {SOW[d]}')
    wi.cell(r, 5, v)
    wi.cell(r, 6, f'=Plot_DI!H{DIR(p)}').font = f_link
    x = wi.cell(r, 7, f'=Plot_DI!J{DIR(p)}')
    x.font, x.number_format = Font(name=F, size=10, color='008000', bold=True), '0.0'
    wi.cell(r, 8, f'=Plot_DI!K{DIR(p)}').font = f_link
    wi.cell(r, 9, f'=Plot_DI!L{DIR(p)}').font = f_link
    wi.cell(r, 10, f"='Plot {p}'!$C$36")
    for c in range(1, 11):
        wi.cell(r, c).border = box
        if c != 1:
            wi.cell(r, c).alignment = Alignment(horizontal='center')
    wi.cell(r, 1).alignment = Alignment(horizontal='center')
for c, w in zip('ABCDEFGHIJ', (7, 10, 11, 18, 10, 10, 10, 11, 15, 12)):
    wi.column_dimensions[c].width = w
nr = 4 + N_PLOT + 2
notes = ['Treatment DxVy: D = sowing date (D1 9 Dec, D2 18 Dec, D3 27 Dec 2025, D4 9 Jan 2026); V = variety (V1, V2, V3). Healthy = fungicide-sprayed block (plots 1–12); R1–R3 = unsprayed replications.',
         'DI = Σ(x × f) / (9 × Σf) × 100 (Liu et al., 2024); leaf rating 0–9 (Bisht et al., 2018). Severity level: DI 0 Healthy; ≤ 5 Very low; ≤ 10 Low; ≤ 25 Moderate; ≤ 50 High; > 50 Very high (limits in Plot_DI, cells N7:N11).']
for k, t in enumerate(notes):
    wi.cell(nr + k, 1, t).font = f_note

# field layout grid (as in the layout image) with the DI of each plot
G0C, G0R = 12, 4                                          # column L, row 4
wi.cell(G0R, G0C, 'Field layout (as in your layout image; top = facing-field side): treatment (plot) and plot DI %').font = f_bold
grid_rows = [G0R + 2, None, G0R + 4, G0R + 5, None, G0R + 7]    # None = channel
gi = 0
for k, rr in enumerate(grid_rows):
    r = G0R + 2 + k
    if rr is None:
        wi.merge_cells(start_row=r, start_column=G0C, end_row=r, end_column=G0C + 11)
        x = wi.cell(r, G0C, 'CHANNEL')
        x.font, x.alignment, x.fill = f_bold, center, PatternFill('solid', fgColor='D9D9D9')
        wi.row_dimensions[r].height = 16
        continue
    for j, p in enumerate(GRID[gi]):
        x = wi.cell(r, G0C + j, f'="{TRT[p]} ({p})"&CHAR(10)&"DI "&TEXT(Plot_DI!J{DIR(p)},"0.0")')
        x.font, x.alignment, x.border = Font(name=F, size=9, bold=True), center, box
        x.fill = PatternFill('solid', fgColor=BLOCK_FILL[block(p)])
    wi.row_dimensions[r].height = 32
    gi += 1
assert gi == 4
lab_r = G0R + 2 + len(grid_rows)
for j, t in enumerate(['R1', 'R2', 'R3', 'HEALTHY']):
    wi.merge_cells(start_row=lab_r, start_column=G0C + 3 * j, end_row=lab_r, end_column=G0C + 3 * j + 2)
    x = wi.cell(lab_r, G0C + 3 * j, t)
    x.font, x.alignment, x.fill = Font(name=F, size=10, bold=True, color='FFFFFF'), center, PatternFill('solid', fgColor='1F4E79')
for j in range(12):
    wi.column_dimensions[L(G0C + j)].width = 10
wi.column_dimensions['K'].width = 3
printable(wi, f'A1:{L(G0C + 11)}{nr + len(notes) - 1}')


# ======================= user's DI workbook, copied unchanged =======================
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


copy_sheet(wdi['Plot_DI'], 3)
copy_sheet(wdi['240226'], 4)
assert wb.sheetnames[:5] == ['Read me', 'Plot info', 'All plots average', 'Plot_DI', '240226'], wb.sheetnames[:6]

wb.save(OUT)
print('saved', OUT, 'rows', len(rows), 'data rows', R0, RL, 'sheets', len(wb.sheetnames))
