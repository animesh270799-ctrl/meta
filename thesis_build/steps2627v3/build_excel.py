"""Excel tracker of the 2026-27 methodology (version 3): every step and sub-step, objective by objective, with status columns to fill in."""
import json, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'meth2627v3', 'steps_v3.json')))
S, TAB, REFS = D['steps'], D['tables'], D['refs']
SUP = str.maketrans('0123456789−-+', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻⁺'); SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
def clean(t):
    t = t.replace('~~', '').replace('**', '')
    t = re.sub(r'\^\{([^}]*)\}', lambda m: m.group(1).translate(SUP) if re.fullmatch(r'[0-9−\-+]+', m.group(1)) else '^' + m.group(1), t)
    t = re.sub(r'_\{([^}]*)\}', lambda m: m.group(1).translate(SUB) if m.group(1).isdigit() else '_' + m.group(1), t)
    return t
F = 'Arial'; HF = PatternFill('solid', start_color='1F4E79'); EDIT = PatternFill('solid', start_color='FFF2CC'); GRP = PatternFill('solid', start_color='DDEBF7')
thin = Side(style='thin', color='BFBFBF'); BOR = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='top')
def header(ws, row, cols, widths):
    for j, (c, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(row=row, column=j, value=c); x.font = Font(name=F, bold=True, color='FFFFFF', size=10); x.fill = HF; x.alignment = Alignment(wrap_text=True, vertical='center'); x.border = BOR
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(row=row + 1, column=1)
def put(ws, r, vals, edit_cols=()):
    for j, v in enumerate(vals, 1):
        x = ws.cell(row=r, column=j, value=v); x.font = Font(name=F, size=9); x.alignment = WRAP; x.border = BOR
        if j in edit_cols: x.fill = EDIT

wb = Workbook()
# ---- Read_me
ws = wb.active; ws.title = 'Read_me'
lines = [('White rust of Indian mustard, season 2026-27 – steps and sub-steps of the analysis (methodology version 3)', True),
         ('Use: follow the steps in the order of the sheet Sub_steps; after each sub-step set its Status and the date. The step concept, justification and paper comparison are in the full methodology (same codes); the Word file "steps and sub-steps" has the same content as this workbook.', False),
         ('Cells to fill in (yellow): Sub_steps columns J (Status), K (Date done), L (Notes). Status values: To do, Doing, Done (drop-down list). Everything else is filled and calculated.', False),
         ('Example of a filled row: A3-4 | Status = Done | Date done = 11 Jan 2027 | Notes = "DI computed for 192 subplots; 3 missing leaves written as missing".', False),
         ('Sheets: Sub_steps (one row per sub-step), Step_cards (one row per step with input, settings, checks, output, references and progress), Progress (by chapter and objective), Timelines (field and glasshouse), Designs (levels, treatments, pot plan, flag code, z-score example), References.', False),
         ('Levels of analysis: canopy level = UAV subplots in the field (Parts B–D, Objectives 1–3, Part S); leaf level = ASD single leaves (Part L); plant level = glasshouse plants (Part N); link of levels = Part K and Step N17.', False),
         ('Rule: the z-score is done once, at the beginning (Step D3; leaves at the end of Step L4; plants in Step N12); no later step scales the data again. The 15 test plots (pots, leaves) are used once, at the end.', False)]
for i, (t, b) in enumerate(lines, 1):
    c = ws.cell(row=i * 2 - 1, column=1, value=t); c.font = Font(name=F, bold=b, size=12 if b else 10); c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.row_dimensions[i * 2 - 1].height = 18 if b else 44
ws.column_dimensions['A'].width = 140
# ---- Sub_steps
ss = wb.create_sheet('Sub_steps')
cols = ['No.', 'Chapter', 'Objective', 'Level of analysis', 'Step', 'Step title', 'Sub-step', 'What to do', 'Output of the step → next', 'Status', 'Date done', 'Notes']
header(ss, 1, cols, [5, 22, 16, 14, 7, 28, 8, 70, 30, 9, 11, 26])
r = 2; n = 0; first = {}
for st in S:
    for i, d in enumerate(st['do'], 1):
        n += 1; first.setdefault(st['code'], r)
        put(ss, r, [n, st['group'], st['objective'], st['level'], st['code'], clean(st['title']), '%s-%d' % (st['code'], i), clean(d), clean(st['out']) if i == len(st['do']) else '', 'To do', None, None], edit_cols=(10, 11, 12))
        ss.cell(row=r, column=11).number_format = 'd mmm yyyy'
        r += 1
LAST = r - 1
dv = DataValidation(type='list', formula1='"To do,Doing,Done"', allow_blank=True); ss.add_data_validation(dv); dv.add('J2:J%d' % LAST)
ss.conditional_formatting.add('J2:J%d' % LAST, CellIsRule(operator='equal', formula=['"Done"'], fill=PatternFill('solid', start_color='C6EFCE')))
ss.conditional_formatting.add('J2:J%d' % LAST, CellIsRule(operator='equal', formula=['"Doing"'], fill=PatternFill('solid', start_color='FFEB9C')))
ss.auto_filter.ref = 'A1:L%d' % LAST
# ---- Step_cards
sc = wb.create_sheet('Step_cards')
cols = ['Step', 'Title', 'Chapter', 'Objective', 'Level', 'Previous step', 'Next step', 'Purpose', 'Input (samples used)', 'Settings', 'Check before the next step', 'Output → next step', 'References', 'Sub-steps', 'Done', '% done']
header(sc, 1, cols, [7, 28, 20, 14, 13, 8, 8, 55, 32, 40, 40, 30, 40, 9, 7, 8])
for k, st in enumerate(S, 2):
    put(sc, k, [st['code'], clean(st['title']), st['group'], st['objective'], st['level'], st['prev'], st['next'], clean(st['what']), clean(st['data']),
                clean('; '.join(st['settings'])), clean('\n'.join('☐ ' + c for c in st['check'])), clean(st['out']), '; '.join(st['refs']),
                '=COUNTIF(Sub_steps!$E$2:$E$%d,A%d)' % (LAST, k), '=COUNTIFS(Sub_steps!$E$2:$E$%d,A%d,Sub_steps!$J$2:$J$%d,"Done")' % (LAST, k, LAST), '=IF(N%d=0,0,O%d/N%d)' % (k, k, k)])
    sc.cell(row=k, column=16).number_format = '0%'
SCL = len(S) + 1
sc.auto_filter.ref = 'A1:P%d' % SCL
# ---- Progress
pg = wb.create_sheet('Progress')
header(pg, 1, ['Chapter', 'Level of analysis', 'Steps', 'Sub-steps', 'Done', 'Doing', '% done'], [52, 30, 8, 10, 8, 8, 9])
for k, g in enumerate(D['groups'], 2):
    put(pg, k, [g['name'], g['level'], '=COUNTIF(Step_cards!$C$2:$C$%d,A%d)' % (SCL, k), '=COUNTIF(Sub_steps!$B$2:$B$%d,A%d)' % (LAST, k),
                '=COUNTIFS(Sub_steps!$B$2:$B$%d,A%d,Sub_steps!$J$2:$J$%d,"Done")' % (LAST, k, LAST), '=COUNTIFS(Sub_steps!$B$2:$B$%d,A%d,Sub_steps!$J$2:$J$%d,"Doing")' % (LAST, k, LAST), '=IF(D%d=0,0,E%d/D%d)' % (k, k, k)])
    pg.cell(row=k, column=7).number_format = '0%'
tk = len(D['groups']) + 2
put(pg, tk, ['All chapters', '', '=SUM(C2:C%d)' % (tk - 1), '=SUM(D2:D%d)' % (tk - 1), '=SUM(E2:E%d)' % (tk - 1), '=SUM(F2:F%d)' % (tk - 1), '=IF(D%d=0,0,E%d/D%d)' % (tk, tk, tk)])
pg.cell(row=tk, column=7).number_format = '0%'
for j in range(1, 8): pg.cell(row=tk, column=j).font = Font(name=F, bold=True, size=9)
r0 = tk + 3
header_row = r0
for j, (c, w) in enumerate(zip(['Objective', 'Sub-steps', 'Done', '% done'], [52, 30, 8, 10]), 1):
    x = pg.cell(row=r0, column=j, value=c); x.font = Font(name=F, bold=True, color='FFFFFF', size=10); x.fill = HF; x.border = BOR
objs = sorted(set(st['objective'] for st in S), key=lambda o: (not o.startswith('Data'), o))
for k, o in enumerate(objs, r0 + 1):
    put(pg, k, [o, '=COUNTIF(Sub_steps!$C$2:$C$%d,A%d)' % (LAST, k), '=COUNTIFS(Sub_steps!$C$2:$C$%d,A%d,Sub_steps!$J$2:$J$%d,"Done")' % (LAST, k, LAST), '=IF(B%d=0,0,C%d/B%d)' % (k, k, k)])
    pg.cell(row=k, column=4).number_format = '0%'
# ---- Timelines and designs (copied tables)
def table_sheet(name, keys):
    w = wb.create_sheet(name); r = 1
    for key in keys:
        t = TAB[key]; c = w.cell(row=r, column=1, value=clean(t['caption'])); c.font = Font(name=F, bold=True, size=10); r += 1
        for i, row in enumerate(t['rows']):
            for j, v in enumerate(row, 1):
                x = w.cell(row=r, column=j, value=clean(v)); x.alignment = WRAP; x.border = BOR
                x.font = Font(name=F, size=9, bold=(i == 0), color='FFFFFF' if i == 0 else '000000')
                if i == 0: x.fill = HF
            r += 1
        r += 2
    for j in range(1, 13): w.column_dimensions[get_column_letter(j)].width = 18 if j > 1 else 26
    return w
table_sheet('Timelines', ['tl_field', 'tl_field_bio', 'tl_glass', 'tl_glass_bio'])
table_sheet('Designs', ['levels', 'treat', 'potplan', 'flagcode', 'presymlabels', 'zex', 'zuse', 'blex', 'normsum'])
rf = wb.create_sheet('References'); rf.column_dimensions['A'].width = 6; rf.column_dimensions['B'].width = 150
header(rf, 1, ['No.', 'Reference'], [6, 150])
for i, t in enumerate(REFS, 2): put(rf, i, [i - 1, clean(t)])
OUT = '/home/user/meta/thesis_build/outputs/White_rust_2026-27_v3_steps_and_substeps.xlsx'
wb.save(OUT); print('saved', OUT, 'sub-steps', LAST - 1, 'steps', len(S))
