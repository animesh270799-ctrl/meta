"""Update the 2025-26 steps workbook for the re-analysis (Tasks A and B only).

Usage: python3 wb_build.py SRC_steps.xlsx FINAL_report.docx OUT.xlsx
- deletes L8 and L8_Predictions;
- rebuilds L5.4, L5.5, L5.6, L5.7, L6, L7, L7_Predictions, L7_Formulas and L5_features from the re-analysis results;
- adds L5.7_Projections and L6_OOF;
- rebuilds README, Steps, Data_flow, Checks, Findings, Deviations and References from the final report;
- copies the final report's step-card text into the cards of L1-L5.3.
"""
import os, sys, re
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
RERUN = os.path.join(HERE, '..', 'rerun')
sys.path.insert(0, HERE); sys.path.insert(0, RERUN)
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter as CL
from xlw import *
from xlw import _axes
from rep_text import ReportText
_cwd = os.getcwd(); os.chdir(RERUN)
import res, common
os.chdir(_cwd)

SRC, REP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
wb = openpyxl.load_workbook(SRC)
RT = ReportText(REP)
CARDS = RT.cards()
G = [0, 1, 3, 5, 7, 9]
LEAF = res.LEAF; FEAT = res.FEAT; D = res.D
TR = LEAF.split.eq('TRAIN').values; TE = ~TR
E = res.ev()
NAME = {'PLS': 'PLS-DA'}
nm = lambda m: NAME.get(m, m)
CHECKS = []                     # (step, label, value formula, expected) for the Checks sheet
LT = "Leaf_table!$%s$5:$%s$2259"
COLS_LT = {'leaf_id': 'A', 'date': 'B', 'plot': 'D', 'block': 'E', 'variety': 'F', 'stage': 'J', 'leaf': 'L', 'grade': 'N',
           'unsprayed': 'P', 'split': 'Q', 'nn_part': 'R', 'inner_fold': 'S'}


def LTc(k): c = COLS_LT[k]; return LT % (c, c)


def fl(x):
    try:
        if x is None: return None
        x = float(x)
        return None if np.isnan(x) else x
    except (TypeError, ValueError):
        return x


def new_sheet(name, after=None):
    if name in wb.sheetnames:
        idx = wb.sheetnames.index(name); wb.remove(wb[name])
    else:
        idx = wb.sheetnames.index(after) + 1
    return wb.create_sheet(name, idx)


OUTFILES = {
    'L5.4': 'Earlier analysis files asdL2/out/L5_4_filter.csv and L5_4_relieff.csv (filter and ReliefF weights); VI = top 10% of the ReliefF ranking (rerun/res.py). Sheet: L5.4.',
    'L5.5': 'rerun/vif.py → vif3.pkl (rounds, DSF, final VIF). Sheets: L5.5, L5_features.',
    'L5.6': 'rerun/jmA.py → jmA.pkl (Task A); rerun/jm.py → jm3.pkl (Task B). Sheet: L5.6.',
    'L5.7': 'rerun/sep.py → out/sep.pkl and out/sep_date.pkl; figures by figsep.py. Sheets: L5.7, L5.7_Projections.',
    'L6': 'rerun/ml.py → out/ml_*.pkl; nets.py → out/nn_*.pkl and models/nn_*.pt; stab.py → out/stab_*.pkl; final_ml.py → models/ml_*.joblib. Sheets: L6, L6_OOF.',
    'L7': 'rerun/evalm2.py → out/eval2.pkl (metrics, confusion matrices, strata). Sheets: L7, L7_Predictions, L7_Formulas.'}


def card_rows(code):
    title, rows = CARDS[code]
    out = []
    for lab, txt in rows:
        lab2 = 'Notes / alternatives' if lab.startswith('Notes') else lab
        out.append((lab2, txt))
        if lab.startswith('Output →'):
            out.append(('Output files and sheets', OUTFILES.get(code, '')))
    return title, out


def start(ws, code, short):
    sw = SW(ws)
    title, rows = card_rows(code)
    sw.title(f'Step {code} – {short}', 'Re-analysis of the 2025-26 ASD leaf data: Tasks A (healthy vs diseased) and B (six grades) only.')
    sw.card(title, rows)
    return sw


def find_rows(ws, caption_prefix):
    """(header row, first data row, last data row) of an old captioned table."""
    for r in range(1, ws.max_row + 1):
        v = ws.cell(r, 1).value
        if isinstance(v, str) and v.startswith(caption_prefix):
            h = r + 1; r1 = h
            while ws.cell(r1 + 1, 1).value not in (None, ''): r1 += 1
            return h, h + 1, r1
    raise KeyError(caption_prefix)


def old_rows(ws, caption_prefix, ncol):
    h, r0, r1 = find_rows(ws, caption_prefix)
    def cv_(v):
        if isinstance(v, str) and re.match(r'^-?\d+(\.\d+)?([eE][-+]?\d+)?$', v.strip()):
            return int(v) if re.match(r'^-?\d+$', v.strip()) else float(v)
        return v
    return [ws.cell(h, c).value for c in range(1, ncol + 1)], [[cv_(ws.cell(r, c).value) for c in range(1, ncol + 1)] for r in range(r0, r1 + 1)]


def fig(sw, cid, caption, make, hdr, rows, fmts=None, nrows=20, col=None):
    """Chart data at column `col` (default P) of the figure rows; make(c0, r0, r1) returns [(chart, width_cm)]."""
    old = sw.dc
    if col: sw.dc = col
    top = sw.r + 1; r0 = top + 1; r1 = r0 + len(rows) - 1
    charts = make(sw.dc, r0, r1)
    pos = sw.figure(cid, caption, charts, (hdr, rows, fmts), rows=nrows)
    sw.dc = old
    return pos


def chk(sw, step, label, formula, col=1):
    """Check row on the step sheet (formula returns PASS/FAIL) + one row in the Checks sheet."""
    ref = sw.check(label, formula, col)
    CHECKS.append((step, label, f"=IF('{sw.ws.title}'!{ref}=\"PASS\",0,1)", 0))
    return ref


# =============================================================================================== L5.4
old54 = wb['L5.4']
fh, frows = old_rows(old54, 'Table L5.4.2', 5)
rh, rrows = old_rows(old54, 'Table L5.4.3', 4)
frows = [r for r in frows if r[0] in ('A', 'B')]; rrows = [r for r in rrows if r[0] in ('A', 'B')]
ws = new_sheet('L5.4'); sw = start(ws, 'L5.4', 'Redundancy filter and ReliefF ranking (indices + continuum-removal parameters)')
kept = {t: [r[2] for r in frows if r[0] == t] for t in 'AB'}
relw = {t: {r[1]: r[2] for r in rrows if r[0] == t} for t in 'AB'}
for t in 'AB':
    top3 = [k for k, _ in sorted(relw[t].items(), key=lambda z: -z[1])[:3]]
    assert top3 == res.VI[t], (t, top3, res.VI[t])
cnt = [[t, 75, len(kept[t]), sum(f.startswith('CR_') for f in kept[t]), 3, sum(f.startswith('CR_') for f in res.VI[t])] for t in 'AB']
sw.table('Table L5.4.1 – Features in the pool, kept after the |r| > 0.9 filter and in the VI (top 10% of the ReliefF ranking)',
         ['Task', 'Pool', 'Kept after |r| > 0.9 filter', 'Continuum-removal parameters kept', 'ReliefF top 10% (VI)', 'Continuum-removal parameters in VI'], cnt)
sw.note('Top 10% rule (Lv et al., 2023): 10% of the 29 (A) or 31 (B) kept features = 2.9 or 3.1, rounded to the nearest whole number = 3 features per task.')
tf = sw.table('Table L5.4.2 – Greedy filter per task: kept features in order of relevance (A: single-feature JM; B: |r| with the grade) and the features each one removed',
              ['task', 'rank', 'feature', 'relevance', 'removed_as_redundant'], frows, [None, '0', None, '0.0000', None])
tr_ = sw.table('Table L5.4.3 – ReliefF weights of the kept features (k = 10 neighbours, min–max scaling inside the algorithm) and r with the grade',
               ['task', 'feature', 'weight', 'r_with_grade'], rrows, [None, None, '0.000000', '0.000'])
tv = sw.table('Table L5.4.4 – Leaf VI: top 10% of the ReliefF ranking (three features per task)', ['Rank', 'Task A', 'Task B'],
              [[k + 1, res.VI['A'][k], res.VI['B'][k]] for k in range(3)])
# redundancy matrices among the kept features (training leaves)
L4 = D['l4'].copy()
for c in ('NDSI_best', 'RSI_best', 'WRI'): L4[c] = FEAT[c].values
mx = {}
for t in 'AB':
    X = L4.loc[TR, kept[t]].astype(float)
    pr = X.corr(method='pearson').abs().values; sp = X.corr(method='spearman').abs().values
    M = np.maximum(pr, sp); np.fill_diagonal(M, np.nan); mx[t] = np.nanmax(M)
    Mw = [[None if i == j else float(M[i, j]) for j in range(len(kept[t]))] for i in range(len(kept[t]))]
    tm = sw.matrix(f'Table L5.4.{5 if t == "A" else 6} – Task {t}: max(|Pearson r|, |Spearman ρ|) between the {len(kept[t])} kept features (training leaves; all must be ≤ 0.9)',
                   kept[t], kept[t], Mw, fmt='0.00', scale='high_red', corner='feature')
    sw.ws.cell(tm['h'], 1).value = 'feature'
    mx[t + 'rng'] = f'{CL(tm["c0"] + 1)}{tm["r0"]}:{CL(tm["c1"])}{tm["r1"]}'
sw.caption('Formula checks (Step L5.4)')
fr0, fr1 = tf['r0'], tf['r1']
chk(sw, 'L5.4', 'Task A: features kept by the filter (COUNTIF on Table L5.4.2) = 29', f'=IF(COUNTIF($A${fr0}:$A${fr1},"A")=29,"PASS","FAIL")')
chk(sw, 'L5.4', 'Task B: features kept by the filter (COUNTIF on Table L5.4.2) = 31', f'=IF(COUNTIF($A${fr0}:$A${fr1},"B")=31,"PASS","FAIL")')
ra = [i for i, r in enumerate(rrows) if r[0] == 'A']; rb = [i for i, r in enumerate(rrows) if r[0] == 'B']
for t, ii, col in (('A', ra, 'B'), ('B', rb, 'C')):
    a, b = tr_['r0'] + ii[0], tr_['r0'] + ii[-1]
    for k in range(3):
        f = f'=IF(INDEX($B${a}:$B${b},MATCH(LARGE($C${a}:$C${b},{k + 1}),$C${a}:$C${b},0))={col}{tv["r0"] + k},"PASS","FAIL")'
        chk(sw, 'L5.4', f'Task {t}: VI rank {k + 1} = feature with the {k + 1}. largest ReliefF weight (LARGE + INDEX/MATCH)', f)
for t in 'AB':
    chk(sw, 'L5.4', f'Task {t}: largest max(|r|, |ρ|) between kept features ≤ 0.9 (MAX of Table L5.4.{5 if t == "A" else 6})',
        f'=IF(MAX({mx[t + "rng"]})<=0.9,"PASS","FAIL")')
sw.r += 1
# figures
for t, cid in (('A', 'c28a'), ('B', 'c28b')):
    it = sorted(relw[t].items(), key=lambda z: -z[1])[:10]
    def mk(c0, r0, r1, t=t, it=it):
        return [(bar(ws, f'ReliefF weights, task {t} (top 10; gold = top 10% = VI)', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)],
                     horizontal=True, point_colors=[GOLD if k < 3 else BLUE for k in range(len(it))], fmt='0.0000', w=16, h=9), 16)]
    fig(sw, cid, f'ReliefF weights, task {t} (top 10 of the {len(kept[t])} features kept by the filter; gold bars = top 10% = VI)', mk,
        ['feature', 'ReliefF weight'], [[a, b] for a, b in it], [None, '0.000000'])
def mk(c0, r0, r1):
    return [(bar(ws, 'Features kept and in the VI', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + k, r0, c0 + k, r1) for k in range(1, 5)],
                 names=['kept after filter', 'continuum-removal kept', 'VI (top 10%)', 'continuum-removal in VI'],
                 colors=[BLUE, GREY, GOLD, '8A6100'], fmt='0', w=16, h=9, legend=True), 16)]
fig(sw, 'c28d', 'Features kept by the redundancy filter (of 75), continuum-removal parameters kept, the VI and the continuum-removal parameters in it', mk,
    ['Task', 'kept after filter', 'continuum-removal kept', 'VI (top 10%)', 'continuum-removal in VI'], [[r[0], r[2], r[3], r[4], r[5]] for r in cnt])

# =============================================================================================== L5.5
V = res.V
ws = new_sheet('L5.5'); sw = start(ws, 'L5.5', 'Variance inflation factor and the leaf DSF')
OW = [c for c in FEAT.columns if c.startswith('FD')]
sw.table('Table L5.5.1 – Leaf DSF of each task (pool = 38 optimal wavelengths + 3 VI of the task)', ['Task', 'Pool', 'Rounds', 'DSF size', 'DSF features'],
         [[t, V[t]['pool'], len(V[t]['rounds']), len(V[t]['dsf']), ', '.join(V[t]['dsf'])] for t in 'AB'])
rows = []
for t in 'AB':
    for k, (f, v) in enumerate(V[t]['rounds'], 1): rows.append([t, k, f, v, 'removed' if v > 10 else 'largest VIF left (< 10): stop'])
sw.table('Table L5.5.2 – Removal order: the feature with the largest VIF in every round (removed while > 10)', ['Task', 'Round', 'Feature', 'VIF', 'Action'], rows,
         [None, '0', None, '0.00', None])
vt = {}
for t in 'AB':
    rr = [[f, V[t]['vif'][f], 'OW' if f in OW else 'VI'] for f in V[t]['dsf']]
    vt[t] = sw.table(f'Table L5.5.{3 if t == "A" else 4} – Task {t}: VIF of the {len(rr)} final DSF features (all < 10)', ['Feature', 'VIF', 'Type'], rr, [None, '0.00', None])
pool = sw.table('Table L5.5.5 – Allowed features: the 38 optimal wavelengths (L5.2) and the VI of each task (L5.4)', ['Feature', 'Type'],
                [[f, 'OW'] for f in OW] + [[f, f'VI {t}'] for t in 'AB' for f in res.VI[t]])
sw.caption('Formula checks (Step L5.5)')
pr_ = f'$A${pool["r0"]}:$A${pool["r1"]}'
for t, n in (('A', 16), ('B', 15)):
    a, b = vt[t]['r0'], vt[t]['r1']
    chk(sw, 'L5.5', f'Task {t}: DSF size (COUNTA) = {n}', f'=IF(COUNTA($A${a}:$A${b})={n},"PASS","FAIL")')
    chk(sw, 'L5.5', f'Task {t}: largest VIF of the DSF < 10 (MAX)', f'=IF(MAX($B${a}:$B${b})<10,"PASS","FAIL")')
    chk(sw, 'L5.5', f'Task {t}: every DSF feature is an optimal wavelength or a VI (COUNTIF in Table L5.5.5)',
        f'=IF(SUMPRODUCT(--(COUNTIF({pr_},$A${a}:$A${b})=0))=0,"PASS","FAIL")')
sw.r += 1
for t, cid in (('A', 'c29a'), ('B', 'c29')):
    rr = [[f, V[t]['vif'][f]] for f in V[t]['dsf']]
    def mk(c0, r0, r1, t=t):
        return [(bar(ws, f'VIF of the task-{t} DSF (all < 10)', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)], horizontal=True, fmt='0.00', w=16, h=10), 16)]
    fig(sw, cid, f'VIF of the {len(rr)} features of the task-{t} DSF (all < 10)', mk, ['feature', 'VIF'], rr, [None, '0.00'], nrows=22)

# =============================================================================================== L5.6
ws = new_sheet('L5.6'); sw = start(ws, 'L5.6', 'Separability of the classes (Jeffries–Matusita distance)')
JA = res.JMA
ta = sw.table('Table L5.6.1 – Task A: JM and Bhattacharyya distance B (DSF-A, training leaves); the last column recomputes JM = 2(1 − e^−B)',
              ['Classes', 'JM', 'Bhattacharyya B', 'JM by formula', '|difference|'],
              [[k, v['JM'], v['B'], None, None] for k, v in JA.items()], [None, '0.000', '0.000', '0.000', '0.0E+00'])
for r in range(ta['r0'], ta['r1'] + 1):
    ws.cell(r, 4).value = f'=2*(1-EXP(-C{r}))'; ws.cell(r, 4).number_format = '0.000'
    ws.cell(r, 5).value = f'=ABS(D{r}-B{r})'; ws.cell(r, 5).number_format = '0.0E+00'
# Task B: Bhattacharyya of every pair recomputed from the training leaves (same formula as jm.py)
cols = res.DSF['B']; X = FEAT.loc[TR, cols].values.astype(float); X = (X - X.mean(0)) / X.std(0, ddof=1); g = LEAF.grade.values[TR]
def bh(A, B):
    m = A.mean(0) - B.mean(0); S1 = np.cov(A, rowvar=False); S2 = np.cov(B, rowvar=False); S = (S1 + S2) / 2
    return m @ np.linalg.solve(S, m) / 8 + 0.5 * (np.linalg.slogdet(S)[1] - 0.5 * (np.linalg.slogdet(S1)[1] + np.linalg.slogdet(S2)[1]))
JM = res.JM
tm = sw.matrix('Table L5.6.2 – Task B: JM matrix of the grades (DSF-B, training leaves; 0 = identical, 2 = fully separable; colour scale)',
               [f'Grade {a}' for a in G], [f'Grade {b}' for b in G], JM.tolist(), fmt='0.000', scale='low_good', corner='Grade')
pairs = []
for i in range(6):
    for j in range(i + 1, 6):
        b_ = bh(X[g == G[i]], X[g == G[j]]); pairs.append([G[i], G[j], JM[i, j], b_, None, None])
        assert abs(2 * (1 - np.exp(-b_)) - JM[i, j]) < 1e-9
tp = sw.table('Table L5.6.3 – Task B: JM and Bhattacharyya distance of the 15 grade pairs; JM recomputed from B with a formula',
              ['Grade a', 'Grade b', 'JM', 'Bhattacharyya B', 'JM by formula', '|difference|'], pairs, ['0', '0', '0.000', '0.000', '0.000', '0.0E+00'])
for r in range(tp['r0'], tp['r1'] + 1):
    ws.cell(r, 5).value = f'=2*(1-EXP(-D{r}))'; ws.cell(r, 5).number_format = '0.000'
    ws.cell(r, 6).value = f'=ABS(E{r}-C{r})'; ws.cell(r, 6).number_format = '0.0E+00'
sw.caption('Formula checks (Step L5.6)')
mrng = f'B{tm["r0"]}:G{tm["r1"]}'
chk(sw, 'L5.6', 'Task B JM matrix within 0–2 (MIN ≥ 0 and MAX ≤ 2)', f'=IF(AND(MIN({mrng})>=0,MAX({mrng})<=2),"PASS","FAIL")')
chk(sw, 'L5.6', 'Task A: JM = 2(1 − EXP(−B)) for every class pair (max |difference| < 1e-9)', f'=IF(MAX(E{ta["r0"]}:E{ta["r1"]})<0.000000001,"PASS","FAIL")')
chk(sw, 'L5.6', 'Task B: JM = 2(1 − EXP(−B)) for the 15 grade pairs (max |difference| < 1e-9)', f'=IF(MAX(F{tp["r0"]}:F{tp["r1"]})<0.000000001,"PASS","FAIL")')
sw.r += 1
def mk(c0, r0, r1):
    return [(bar(ws, 'Task A: JM distance (max 2)', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)], fmt='0.000', ymin=0, ymax=2, w=16, h=8), 16)]
fig(sw, 'c30a', 'Task A: Jeffries–Matusita distance of healthy vs diseased and of grade 0 vs each grade (max 2)', mk, ['classes', 'JM'], [[k, v['JM']] for k, v in JA.items()], [None, '0.000'])
def mk(c0, r0, r1):
    return [(bar(ws, 'Task B: JM distance between grade pairs (max 2)', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)], fmt='0.00', ymin=0, ymax=2, w=18, h=8), 18)]
fig(sw, 'c30', 'Jeffries–Matusita distance between grade pairs (max 2), task-B DSF', mk, ['pair', 'JM'], [[f'{a} vs {b}', j] for a, b, j, *_ in pairs], [None, '0.000'])

# =============================================================================================== L5.7 and L5.7_Projections
S = res.SEP; SD = res.SEPD
r5 = D['r5']; R5 = r5.iloc[:, 2:].values.astype(float); wl = np.array(r5.columns[2:], float)
dates = sorted(LEAF.date.astype(str).unique()); dlab = {d: pd.Timestamp(d).strftime('%d %b') for d in dates}
gr = np.asarray(LEAF.grade.values, int); dt = np.array(LEAF.date.astype(str).tolist())
rng_ = np.random.RandomState(7)
wsP = new_sheet('L5.7_Projections', after='L5_features')
swP = SW(wsP); swP.title('Projections of every leaf (Step L5.7): PCA scores, t-SNE and UMAP',
                         'Block 1 (columns A–L): leaves sorted by grade; block 2 (columns N–Y): sorted by date. Within a group the order is random, so the 8 interleaved chunks of every group in charts c20, c41a and c41b are random subsets.')
hdrP = ['leaf_id', 'grade', 'date', 'PC1', 'PC2', 'PC3', 'PC4', 'PC5', 'tSNE1', 'tSNE2', 'UMAP1', 'UMAP2']
blocks = {}
for bi, (key, levels, vals) in enumerate((('grade', G, gr), ('date', dates, dt))):
    order = np.concatenate([rng_.permutation(np.where(vals == lv)[0]) for lv in levels])
    rows = [[int(LEAF.leaf_id.values[i]), int(gr[i]), dt[i]] + [float(x) for x in S['S'][i, :5]] + [float(x) for x in S['ts'][i]] + [float(x) for x in S['um'][i]] for i in order]
    t_ = swP.table(f'Leaves sorted by {key}', hdrP, rows, [None, '0', None] + ['0.000'] * 9, col=1 + 13 * bi, row=4, advance=False, wrap=False)
    rr = {}; r = t_['r0']
    for lv in levels:
        n = int((vals == lv).sum()); rr[lv] = (r, r + n - 1); r += n
    blocks[key] = (1 + 13 * bi, rr)
for c in range(1, 26): wsP.column_dimensions[CL(c)].width = 11

ws = new_sheet('L5.7'); sw = start(ws, 'L5.7', 'Spectral separability: PCA, t-SNE, UMAP, cosine similarity and SAM')
ev = S['ev']
tvar = sw.table('Table L5.7.1 – Variance explained by every principal component (401 components of the z-scored 5-nm reflectance, all 2255 leaves)',
                ['PC', 'explained (%)', 'cumulative (%)'], [[f'PC{k + 1}', float(ev[k]), float(ev[:k + 1].sum())] for k in range(len(ev))], [None, '0.0000', '0.00'])
Sg = pd.DataFrame(S['S'][:, :3], columns=['PC1', 'PC2', 'PC3']); Sg['grade'] = gr
sw.table('Table L5.7.2 – Mean PC scores of each grade', ['grade', 'PC1', 'PC2', 'PC3'], [[g_] + Sg[Sg.grade == g_][['PC1', 'PC2', 'PC3']].mean().tolist() for g_ in G],
         ['0', '0.00', '0.00', '0.00'])
tcg = sw.matrix('Table L5.7.3 – Mean cosine similarity between the leaves of two grades (1 = identical shape; colour scale)', [f'Grade {a}' for a in G], [f'Grade {b}' for b in G],
                S['mc'].tolist(), fmt='0.0000', scale='blue', corner='Grade')
tsg = sw.matrix('Table L5.7.4 – Mean spectral angle SAM (radians) between the leaves of two grades (0 = identical shape; colour scale)', [f'Grade {a}' for a in G], [f'Grade {b}' for b in G],
                S['ms'].tolist(), fmt='0.0000', scale='high_red', corner='Grade')
sw.matrix('Table L5.7.5 – Mean cosine similarity between the leaves of two sampling dates', SD['dates'], SD['dates'], np.asarray(SD['cos'], float).tolist(), fmt='0.0000', scale='blue', corner='Date')
sw.matrix('Table L5.7.6 – Mean SAM (radians) between the leaves of two sampling dates', SD['dates'], SD['dates'], np.asarray(SD['sam'], float).tolist(), fmt='0.0000', scale='high_red', corner='Date')
COS = S['COS'].astype(float); SAM = S['SAM'].astype(float)
same_d = dt[:, None] == dt[None, :]; same_g = gr[:, None] == gr[None, :]; off = ~np.eye(len(gr), dtype=bool)
wsum = [['within a date', SAM[same_d & off].mean()], ['between dates', SAM[~same_d].mean()], ['within a grade', SAM[same_g & off].mean()], ['between grades', SAM[~same_g].mean()]]
sw.table('Table L5.7.7 – Mean SAM (radians) of all leaf pairs within and between dates and grades', ['Pairs', 'mean SAM'], wsum, [None, '0.0000'])
# formula check: cosine and SAM of two leaves from Data_R5
i1 = int(np.where(gr == 0)[0][0]); i2 = int(np.where(gr == 9)[0][0])
a_, b_ = R5[i1], R5[i2]; cpy = float(a_ @ b_ / np.sqrt((a_ @ a_) * (b_ @ b_))); spy = float(np.arccos(cpy))
ra_, rb_ = i1 + 3, i2 + 3                       # Data_R5 data start in row 3, same order as Leaf_table
sw.caption(f'Formula check: cosine similarity and SAM of leaf {int(LEAF.leaf_id.values[i1])} (grade 0, Data_R5 row {ra_}) and leaf {int(LEAF.leaf_id.values[i2])} (grade 9, row {rb_})')
rA = f'Data_R5!$C${ra_}:$OM${ra_}'; rB = f'Data_R5!$C${rb_}:$OM${rb_}'
tchk = sw.table(None, ['Quantity', 'Excel formula', 'Python', '|difference|'],
                [['cosine similarity', f'=SUMPRODUCT({rA},{rB})/SQRT(SUMSQ({rA})*SUMSQ({rB}))', cpy, None], ['SAM (radians)', None, spy, None]],
                [None, '0.000000000000', '0.000000000000', '0.0E+00'])
r0_ = tchk['r0']; ws.cell(r0_ + 1, 2).value = f'=ACOS(B{r0_})'; ws.cell(r0_ + 1, 2).number_format = '0.000000000000'
for r in (r0_, r0_ + 1): ws.cell(r, 4).value = f'=ABS(B{r}-C{r})'; ws.cell(r, 4).number_format = '0.0E+00'
sw.caption('Formula checks (Step L5.7)')
chk(sw, 'L5.7', 'Variance of all 401 components sums to 100% (SUM)', f'=IF(ABS(SUM(B{tvar["r0"]}:B{tvar["r1"]})-100)<0.000001,"PASS","FAIL")')
chk(sw, 'L5.7', 'Cosine and SAM of two leaves by SUMPRODUCT/SQRT/ACOS = Python (|difference| < 1e-9)', f'=IF(MAX(D{r0_}:D{r0_ + 1})<0.000000001,"PASS","FAIL")')
sw.r += 1
k20 = 20
def mk(c0, r0, r1):
    return [(bar(ws, 'PCA: variance explained (first 20 components)', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)], fmt='0.0', w=16, h=8), 16)]
fig(sw, 'c18', 'PCA: variance explained by each of the first 20 components (all 401 in Table L5.7.1)', mk, ['PC', 'explained (%)'], [[f'PC{k + 1}', float(ev[k])] for k in range(k20)], [None, '0.00'])
def mk(c0, r0, r1):
    ch = scatter('PCA loadings of PC1–PC3', [(ref(ws, c0, r0, c0, r1), ref(ws, c0 + k, r0, c0 + k, r1), f'PC{k}', c) for k, c in ((1, '2C5F8A'), (2, 'D7301F'), (3, '1A9641'))],
                 xt='Wavelength (nm)', yt='Loading', lines=True, w=18, h=9, xmin=400, xmax=2400)
    return [(ch, 18)]
fig(sw, 'c19', 'PCA loadings of PC1–PC3 (401 bands)', mk, ['wavelength', 'PC1', 'PC2', 'PC3'], [[float(wl[k])] + [float(x) for x in S['load'][:, k]] for k in range(len(wl))], ['0', '0.0000', '0.0000', '0.0000'])
# c20: PC1–PC2 by grade with 95% ellipses
col0, rr = blocks['grade']
ell = []
for g_ in G:
    m = gr == g_; P = S['S'][m, :2]; mu = P.mean(0); C = np.cov(P, rowvar=False); w_, v_ = np.linalg.eigh(C)
    th = np.linspace(0, 2 * np.pi, 61); circ = np.stack([np.cos(th), np.sin(th)]); pts = mu[:, None] + v_ @ (np.sqrt(w_ * 5.991)[:, None] * circ)
    ell.append(pts)
def chunk_series(wsD, c0, rr, xcol, ycol, levels, colors, names, n=8):
    ser = []; hide = []
    for k in range(n):
        for li, lv in enumerate(levels):
            a, b = rr[lv]; L = b - a + 1; s0 = a + (L * k) // n; s1 = a + (L * (k + 1)) // n - 1
            if s1 < s0: continue
            if k > 0: hide.append(len(ser))
            ser.append((ref(wsD, c0 + xcol, s0, c0 + xcol, s1), ref(wsD, c0 + ycol, s0, c0 + ycol, s1), names[li], colors[li]))
    return ser, hide
def mk(c0, r0, r1):
    ser, hide = chunk_series(wsP, col0, rr, 3, 4, G, GC, [f'grade {g_}' for g_ in G])
    for k, g_ in enumerate(G):
        ser.append((ref(ws, c0 + 2 * k, r0, c0 + 2 * k, r1), ref(ws, c0 + 2 * k + 1, r0, c0 + 2 * k + 1, r1), f'95% ellipse grade {g_}', GC[k]))
    ch = scatter('PC1–PC2 scores by grade (95% ellipses)', ser, xt='PC1', yt='PC2', w=18, h=11, msize=3, hide_legend_idx=hide + list(range(len(ser) - 6, len(ser))))
    for k, s_ in enumerate(ch.series[-6:]):
        s_.marker = Marker(symbol='none'); s_.smooth = False
        s_.graphicalProperties = GraphicalProperties(ln=LineProperties(solidFill=GC[k], w=19050))
    return [(ch, 18)]
fig(sw, 'c20', 'PCA scores (PC1–PC2) of the 2255 leaves by grade with 95% ellipses (points: sheet L5.7_Projections; ellipse points here)', mk,
    sum([[f'ellipse g{g_} PC1', f'ellipse g{g_} PC2'] for g_ in G], []), [sum([[float(ell[k][0, i]), float(ell[k][1, i])] for k in range(6)], []) for i in range(61)],
    ['0.00'] * 12, nrows=24)
# c41a / c41b: PCA, t-SNE, UMAP by grade and by date (3 charts each)
for cid, key, levels, colors, names in (('c41a', 'grade', G, GC, [f'grade {g_}' for g_ in G]), ('c41b', 'date', dates, DCOL, [dlab[d] for d in dates])):
    col0, rr = blocks[key]; charts = []
    for (xc, yc, lab) in ((3, 4, 'PCA (PC1–PC2)'), (8, 9, 't-SNE'), (10, 11, 'UMAP')):
        ser, hide = chunk_series(wsP, col0, rr, xc, yc, levels, colors, names)
        charts.append((scatter(f'{lab} by {key}', ser, xt=lab.split(' ')[0] + ' 1', yt=lab.split(' ')[0] + ' 2', w=12, h=10, msize=2, legend='b', hide_legend_idx=hide), 15))
    sw.figure(cid, f'PCA, t-SNE and UMAP projections of all 2255 leaf spectra coloured by {key} (each {key} drawn in 8 interleaved chunks so no group hides another)', charts,
              data=f'sheet L5.7_Projections ({"columns A–L" if key == "grade" else "columns N–Y"})', rows=22)
def mk(c0, r0, r1):
    return [(bar(ws, 'SAM within each grade and to grade 0', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1), ref(ws, c0 + 2, r0, c0 + 2, r1)],
                 names=['within the grade', 'to grade 0'], colors=[BLUE, GOLD], fmt='0.000', w=16, h=8, legend=True), 16)]
fig(sw, 'c42', 'Mean SAM (radians) within each grade and between each grade and grade 0', mk, ['grade', 'SAM within grade', 'SAM to grade 0'],
    [[f'grade {g_}', float(S['ms'][k, k]), float(S['ms'][0, k])] for k, g_ in enumerate(G)], [None, '0.0000', '0.0000'])
# block-mean heat maps of the 2255 × 2255 cosine and SAM matrices
order = np.concatenate([np.where((gr == g_) & (dt == d))[0] for g_ in G for d in dates])
blks = []; labs = []
for g_ in G:
    for d in dates:
        ii = np.where((gr == g_) & (dt == d))[0]
        if len(ii) == 0: continue
        nb = max(1, int(round(75 * len(ii) / len(gr)))); parts = np.array_split(ii, nb)
        for k, p in enumerate(parts): blks.append(p); labs.append(f'G{g_} {dlab[d]}' + (f' {k + 1}' if nb > 1 else ''))
for name, MAT, fmt, scale in (('cosine similarity', COS, '0.000', 'blue'), ('SAM (radians)', SAM, '0.000', 'high_red')):
    BM = [[float(MAT[np.ix_(a, b)].mean()) for b in blks] for a in blks]
    sw.matrix(f'Heat map – block means of the 2255 × 2255 {name} matrix ({len(blks)} × {len(blks)} blocks of about 30 leaves; leaves ordered by grade, then date; colour scale)',
              labs, labs, BM, fmt=fmt, scale=scale, corner='block')
    sw.r += 1

# =============================================================================================== L5_features (union of DSF-A and DSF-B)
ws = new_sheet('L5_features')
U = list(dict.fromkeys(res.DSF['A'] + res.DSF['B']))
ws.cell(1, 1, 'Features of the DSF of each task for every leaf (union of DSF-A and DSF-B; raw values as used before model scaling; row order = Leaf_table). '
              'Row 2: task membership (A, B or A+B).').font = F_N
memb = ['', '', '', '', '', ''] + ['A+B' if (f in res.DSF['A'] and f in res.DSF['B']) else ('A' if f in res.DSF['A'] else 'B') for f in U]
hdr = ['leaf_id', 'plot', 'date', 'leaf', 'grade', 'split'] + U
for j, v in enumerate(memb): ws.cell(2, j + 1, v or None).font = F_N
for j, v in enumerate(hdr):
    c = ws.cell(3, j + 1, v); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC
for i in range(len(LEAF)):
    row = [int(FEAT.leaf_id.values[i]), int(FEAT['plot'].values[i]), str(FEAT.date.values[i]), str(FEAT.leaf.values[i]), int(FEAT.grade.values[i]), str(FEAT.split.values[i])] + \
          [float(FEAT[f].values[i]) for f in U]
    for j, v in enumerate(row): ws.cell(i + 4, j + 1, v)
ws.freeze_panes = 'G4'

# =============================================================================================== L6 and L6_OOF
ML, NN = res.ML, res.NN
ws = new_sheet('L6'); sw = start(ws, 'L6', 'Leaf models: machine learning and networks with class-imbalance handling')
imb = RT.table_after('How the unequal class sizes are handled')
sw.table('Table L6.1 – How the unequal class sizes are handled in each model (from the methodology report)', imb[0], imb[1:])
sw.caption('Table L6.2 – Leaves and class weights per class, recomputed with COUNTIFS on Leaf_table: w_c = N / (K · n_c); training leaves (split = TRAIN) for SVM and RF, network-fitting leaves (nn_part = fit) for the networks')
hdr = ['Task', 'Class', 'n (training)', 'w (training) = N/(K·n)', 'n·w', 'n (network fitting)', 'w (fitting)', 'n·w (fitting)', 'Python w (training)', 'Python w (fitting)', '|difference|']
h = sw.r
for j, x in enumerate(hdr):
    c = ws.cell(h, 1 + j, x); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC; c.border = BRD
r = h + 1; wrows = {}
for t, classes in (('A', [('healthy (grade 0)', '0'), ('diseased (grade > 0)', '">0"')]), ('B', [(f'grade {g_}', str(g_)) for g_ in G])):
    nt, wt = res.class_w(t, 'train'); nf, wf = res.class_w(t, 'fit'); K = len(classes); r_a = r
    for k, (lab, crit_) in enumerate(classes):
        vals = [t, lab,
                f'=COUNTIFS({LTc("split")},"TRAIN",{LTc("grade")},{crit_})', None, None,
                f'=COUNTIFS({LTc("nn_part")},"fit",{LTc("grade")},{crit_})', None, None, float(wt[k]), float(wf[k]), None]
        for j, v in enumerate(vals):
            c = ws.cell(r, 1 + j, v); c.font = F_B; c.border = BRD
        r += 1
    r_b = r - 1
    for rr_ in range(r_a, r_b + 1):
        ws.cell(rr_, 4).value = f'=SUM($C${r_a}:$C${r_b})/({K}*C{rr_})'; ws.cell(rr_, 5).value = f'=C{rr_}*D{rr_}'
        ws.cell(rr_, 7).value = f'=SUM($F${r_a}:$F${r_b})/({K}*F{rr_})'; ws.cell(rr_, 8).value = f'=F{rr_}*G{rr_}'
        ws.cell(rr_, 11).value = f'=MAX(ABS(D{rr_}-I{rr_}),ABS(G{rr_}-J{rr_}))'
        for cc, fm in ((4, '0.000'), (5, '0.0'), (7, '0.000'), (8, '0.0'), (9, '0.000'), (10, '0.000'), (11, '0.0E+00')): ws.cell(rr_, cc).number_format = fm
    wrows[t] = (r_a, r_b)
sw.r = r + 1
sw.caption('Formula checks (class weights)')
for t in 'AB':
    a, b = wrows[t]
    chk(sw, 'L6', f'Task {t}: Σ n·w = N (training and network fitting)', f'=IF(AND(ABS(SUM(E{a}:E{b})-SUM(C{a}:C{b}))<0.000001,ABS(SUM(H{a}:H{b})-SUM(F{a}:F{b}))<0.000001),"PASS","FAIL")')
    chk(sw, 'L6', f'Task {t}: class weights by formula = Python (max |difference| < 1e-6)', f'=IF(MAX(K{a}:K{b})<0.000001,"PASS","FAIL")')
chk(sw, 'L6', 'Training leaves (COUNTIFS) = 1571 and network-fitting leaves = 1045', f'=IF(AND(SUM(C{wrows["A"][0]}:C{wrows["A"][1]})=1571,SUM(F{wrows["A"][0]}:F{wrows["A"][1]})=1045),"PASS","FAIL")')
sw.r += 1
GRID = {'SVM': 'C {0.1, 1, 10, 100} × γ {0.001, 0.01, 0.1, scale}', 'RF': 'max_features {sqrt, 0.3} × min_samples_leaf {1, 3, 5}',
        'k-NN': 'k {3, 5, 7, 9, 11} × weights {uniform, distance}', 'PLS': '1–15 components'}
pf = lambda p: ', '.join(f'{k} = {v}' for k, v in p.items())
rows = []
for t in 'AB':
    for m in ML:
        o = res.mlres(t, m)
        if o: rows.append([t, nm(m), len(o['dsf']), len(o['sub']), ', '.join(o['sub']), o['sffs_cv'], GRID[m], pf(o['grid_best']), o['grid_cv']])
sw.table('Table L6.3 – ML models: SFFS features, pooled out-of-fold macro-F1 (GroupKFold(3)) and best grid setting', ['Task', 'Model', 'DSF', 'SFFS n', 'SFFS features', 'SFFS score',
         'Grid', 'Best setting', 'Grid score (inner)'], rows, [None, None, '0', '0', None, '0.0000', None, None, '0.0000'])
rows = []
for t in 'AB':
    for m in NN:
        o = res.nnres(t, m)
        if o:
            h_ = np.array(o['hist'], dtype=float); oa = h_[h_[:, 0] == o['best_epoch'], 2][0]
            rows.append([t, m, o['k'], o['epochs_run'], o['best_epoch'], o['best_val'], oa, o['seconds']])
sw.table('Table L6.4 – Networks: epochs run, best epoch, best validation macro-F1 and validation OA at that epoch (526 validation leaves)',
         ['Task', 'Network', 'k (pseudo-image)', 'Epochs run', 'Best epoch', 'Best validation macro-F1', 'Validation OA', 'Seconds'], rows,
         [None, None, '0', '0', '0', '0.0000', '0.0000', '0'])
st = {t: res.stab(t) for t in 'AB'}
feats = sorted(set(sum([list(st[t]['freq']) for t in 'AB' if st[t]], [])), key=lambda f: -max(st[t]['freq'].get(f, 0) if st[t] else 0 for t in 'AB'))
hdr = ['Feature'] + [f'Task {t} ({st[t]["model"]}, {st[t]["N"]} divisions)' for t in 'AB' if st[t]]
rows = [[f] + [(st[t]['freq'][f] if f in st[t]['freq'] else None) for t in 'AB' if st[t]] for f in feats]
sw.table('Table L6.5 – SFFS stability of the best ML model of each task: selection frequency of every DSF feature over repeated random GroupKFold(3) divisions of the training plots (— = not in the DSF of the task)',
         hdr, rows, [None] + ['0.00'] * (len(hdr) - 1))
# figures
for t, cid in (('A', 'c31a'), ('B', 'c31b')):
    data = []
    for k in range(1, 16):
        row = [k]
        for m in ML:
            o = res.mlres(t, m); row.append(o['path'][k][0] if (o and k in o['path']) else None)
        data.append(row)
    def mk(c0, r0, r1, t=t):
        ser = [(ref(ws, c0, r0, c0, r1), ref(ws, c0 + 1 + i, r0, c0 + 1 + i, r1), nm(m), MC[m]) for i, m in enumerate(ML)]
        ch = scatter(f'SFFS path, Task {t}', ser, xt='Number of features', yt='pooled out-of-fold macro-F1', lines=True, w=18, h=9, xmin=1, xmax=15)
        return [(ch, 18)]
    fig(sw, cid, f'SFFS path, Task {t}: pooled out-of-fold macro-F1 by number of features', mk, ['features'] + [nm(m) for m in ML], data, ['0'] + ['0.0000'] * 4)
for t, cid in (('A', 'c32a'), ('B', 'c32b')):
    H = {m: np.array(res.nnres(t, m)['hist'], dtype=float) for m in NN if res.nnres(t, m)}
    ne = int(max(h_[:, 0].max() for h_ in H.values()))
    data = [[e] + [(float(H[m][e - 1, 1]) if e <= len(H[m]) else None) for m in H] for e in range(1, ne + 1)]
    def mk(c0, r0, r1, t=t, H=H):
        ser = [(ref(ws, c0, r0, c0, r1), ref(ws, c0 + 1 + i, r0, c0 + 1 + i, r1), m, MC[m]) for i, m in enumerate(H)]
        return [(scatter(f'Network validation macro-F1 by epoch, Task {t}', ser, xt='Epoch', yt='Validation macro-F1', lines=True, w=18, h=9), 18)]
    fig(sw, cid, f'Network validation macro-F1 by epoch, Task {t} (526 validation leaves)', mk, ['epoch'] + list(H), data, ['0'] + ['0.0000'] * len(H))
for t, cid in (('A', 'c40a'), ('B', 'c40b')):
    s_ = st[t]
    if not s_: continue
    it = sorted(s_['freq'].items(), key=lambda z: -z[1])
    def mk(c0, r0, r1, t=t, it=it, s_=s_):
        return [(bar(ws, f'SFFS stability, Task {t} ({s_["model"]})', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)], horizontal=True,
                     point_colors=[NAVY if b >= 0.9 else GREY for _, b in it], fmt='0.00', ymin=0, ymax=1, w=16, h=10), 16)]
    fig(sw, cid, f'SFFS stability, Task {t} ({s_["model"]}): selection frequency over {s_["N"]} random GroupKFold(3) divisions (navy = ≥ 0.9)', mk,
        ['feature', 'frequency'], [[a, b] for a, b in it], [None, '0.00'], nrows=22)
# full SFFS paths and grid results
rows = []
for t in 'AB':
    for m in ML:
        o = res.mlres(t, m)
        if not o: continue
        for k in sorted(o['path']): rows.append([t, nm(m), k, o['path'][k][0], ', '.join(o['path'][k][1]), 'kept' if k == len(o['sub']) else ''])
sw.table('Table L6.6 – Full SFFS paths: best subset of each size and its pooled out-of-fold macro-F1', ['Task', 'Model', 'Size', 'Score', 'Subset', 'Kept'], rows, [None, None, '0', '0.0000', None, None])
rows = []
for t in 'AB':
    for m in ML:
        o = res.mlres(t, m)
        if not o: continue
        for sc, p in o['grid']: rows.append([t, nm(m), pf(p), sc, 'best' if p == o['grid_best'] else ''])
sw.table('Table L6.7 – Full grid search on the SFFS subset: every setting and its pooled out-of-fold macro-F1', ['Task', 'Model', 'Setting', 'Score', 'Best'], rows, [None, None, None, '0.0000', None])
rows = []
for t in 'AB':
    for m in NN:
        o = res.nnres(t, m)
        if not o: continue
        for e, sc, oa in o['hist']: rows.append([t, m, int(e), float(sc), (float(oa) if oa is not None else None), 'best' if e == o['best_epoch'] else ''])
sw.table('Table L6.8 – Network training history: validation macro-F1 and OA of every epoch', ['Task', 'Network', 'Epoch', 'Validation macro-F1', 'Validation OA', 'Best'], rows,
         [None, None, '0', '0.0000', '0.0000', None])

# L6_OOF: out-of-fold predictions and macro-F1 recomputed with COUNTIFS
wsO = new_sheet('L6_OOF', after='L5.7_Projections')
wsO.cell(1, 1, 'Out-of-fold predictions of the ML models on the 1571 training leaves (Step L6): each leaf predicted by the model fitted on the other two GroupKFold(3) folds, '
               'with the best grid setting on the SFFS subset. Task A: 0 = healthy, 1 = diseased; Task B: class 0–5 = grade 0, 1, 3, 5, 7, 9.').font = F_N
trl = LEAF[TR].reset_index(drop=True)
oofcols = [('leaf_id', trl.leaf_id.values), ('plot', trl['plot'].values), ('inner_fold', trl.inner_fold.values),
           ('y A', common.target('A')[TR])] + [(f'A|{nm(m)}', res.mlres('A', m)['oof']) for m in ML if res.mlres('A', m)] + \
          [('y B', common.target('B')[TR])] + [(f'B|{nm(m)}', res.mlres('B', m)['oof']) for m in ML if res.mlres('B', m)]
for j, (hname, vals) in enumerate(oofcols):
    c = wsO.cell(3, 1 + j, hname); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC
    for i, v in enumerate(vals): wsO.cell(4 + i, 1 + j, int(v))
n_tr = len(trl); R0, R1 = 4, 3 + n_tr
cidx = {h_: 1 + j for j, (h_, _) in enumerate(oofcols)}
x0 = len(oofcols) + 2
wsO.cell(3, x0, 'Macro-F1 recomputed with COUNTIFS (per class: F1 = 2·TP / (n observed + n predicted))').font = F_CAP
hdr = ['Task', 'Model'] + [f'F1 class {k}' for k in range(6)] + ['macro-F1 (formula)', 'grid score (Python)', '|difference|']
for j, x in enumerate(hdr):
    c = wsO.cell(4, x0 + j, x); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC
r = 5; oof_rows = []
for t, K in (('A', 2), ('B', 6)):
    ycol = CL(cidx[f'y {t}']); yr = f'${ycol}${R0}:${ycol}${R1}'
    for m in ML:
        o = res.mlres(t, m)
        if not o: continue
        pc = CL(cidx[f'{t}|{nm(m)}']); prr = f'${pc}${R0}:${pc}${R1}'
        wsO.cell(r, x0, t); wsO.cell(r, x0 + 1, nm(m))
        for k in range(K):
            c = wsO.cell(r, x0 + 2 + k, f'=IFERROR(2*COUNTIFS({yr},{k},{prr},{k})/(COUNTIF({yr},{k})+COUNTIF({prr},{k})),0)'); c.number_format = '0.0000'
        c = wsO.cell(r, x0 + 8, f'=AVERAGE({CL(x0 + 2)}{r}:{CL(x0 + 1 + K)}{r})'); c.number_format = '0.0000'
        wsO.cell(r, x0 + 9, float(o['grid_cv'])).number_format = '0.0000'
        c = wsO.cell(r, x0 + 10, f'=ABS({CL(x0 + 8)}{r}-{CL(x0 + 9)}{r})'); c.number_format = '0.0E+00'
        oof_rows.append(r); r += 1
for j in range(len(oofcols)): wsO.column_dimensions[CL(1 + j)].width = 10
wsO.freeze_panes = 'A4'
dcol = CL(x0 + 10)
CHECKS.append(('L6', 'Pooled out-of-fold macro-F1 by COUNTIFS (L6_OOF) = grid score of every ML model: max |difference| < 1e-9',
               f'=IF(MAX(L6_OOF!${dcol}${oof_rows[0]}:${dcol}${oof_rows[-1]})<0.000000001,0,1)', 0))
CHECKS.append(('L6', 'Out-of-fold predictions: one per training leaf', f'=COUNT(L6_OOF!$A${R0}:$A${R1})', 1571))

# =============================================================================================== L7_Predictions
wsPr = new_sheet('L7_Predictions')
wsPr.cell(1, 1, 'Test predictions of every model (one row per test leaf, 684 leaves of 15 plots). Task A: 0 = healthy, 1 = diseased (score = decision value or probability of "diseased"); '
                'Task B: class 0–5 = grade 0, 1, 3, 5, 7, 9.').font = F_N
lt = LEAF[TE].reset_index(drop=True)
pcols = [('leaf_id', lt.leaf_id.values), ('plot', lt['plot'].values), ('date', lt.date.astype(str).values), ('stage', lt.stage.astype(str).values),
         ('leaf_pos', lt.leaf.astype(str).values), ('variety', lt.variety.astype(str).values), ('block', lt.block.astype(str).values), ('grade', lt.grade.values),
         ('y A', E['A']['y'])]
for m in ML + NN:
    if m in E['A']['R']:
        pcols.append((f'A|{nm(m)}', E['A']['R'][m]['pred'])); pcols.append((f'A score|{nm(m)}', np.asarray(E['A']['R'][m]['score'], float)))
pcols.append(('y B', E['B']['y']))
for m in ML + NN:
    if m in E['B']['R']: pcols.append((f'B|{nm(m)}', E['B']['R'][m]['pred']))
for j, (hname, vals) in enumerate(pcols):
    c = wsPr.cell(2, 1 + j, hname); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC
    for i, v in enumerate(vals):
        v = v.item() if hasattr(v, 'item') else v
        wsPr.cell(3 + i, 1 + j, v)
PR = {h_: CL(1 + j) for j, (h_, _) in enumerate(pcols)}
P0, P1 = 3, 2 + len(lt)
wsPr.freeze_panes = 'I3'
for j in range(len(pcols)): wsPr.column_dimensions[CL(1 + j)].width = 11

# =============================================================================================== L7_Formulas
wsF = new_sheet('L7_Formulas')
wsF.cell(1, 1, 'Cross-check of Step L7: confusion matrices by COUNTIFS on L7_Predictions, then every metric by formula, compared with Python (|difference| < 1e-6; column T). '
               'MCC = Gorodkin R_K (multiclass); QWK with weights (i − j)²/(K − 1)²; MAE and AMAE in grade-class steps.').font = F_N
r = 3; diff_cells = []
B6 = Font(name='Arial', size=10, bold=True)
def put(r, c, v, fmt=None, bold=False, fill=None):
    x = wsF.cell(r, c, v); x.font = B6 if bold else F_B; x.border = BRD
    if fmt: x.number_format = fmt
    if fill: x.fill = fill
    return x
for t, K, labs_ in (('A', 2, ['Healthy', 'Diseased']), ('B', 6, [f'G{g_}' for g_ in G])):
    T = E[t]['table']; ycol = PR[f'y {t}']; yr = f'L7_Predictions!${ycol}${P0}:${ycol}${P1}'
    for m in ML + NN:
        if m not in E[t]['R']: continue
        pc = PR[f'{t}|{nm(m)}']; prr = f'L7_Predictions!${pc}${P0}:${pc}${P1}'
        wsF.cell(r, 1, f'{res.TASKN[t]} – {nm(m)}').font = F_CAP; r += 1
        put(r, 1, 'Observed \\ Predicted', bold=True, fill=FILL_L)
        for j in range(K): put(r, 2 + j, labs_[j], bold=True, fill=FILL_L)
        put(r, 2 + K, 'Row total', bold=True, fill=FILL_L); hr = r; r += 1
        a = r
        for i in range(K):
            put(r, 1, labs_[i], bold=True, fill=FILL_L)
            for j in range(K): put(r, 2 + j, f'=COUNTIFS({yr},{i},{prr},{j})', '0')
            put(r, 2 + K, f'=SUM({CL(2)}{r}:{CL(1 + K)}{r})', '0'); r += 1
        b = r - 1
        put(r, 1, 'Column total', bold=True, fill=FILL_L)
        for j in range(K + 1): put(r, 2 + j, f'=SUM({CL(2 + j)}{a}:{CL(2 + j)}{b})', '0')
        tot = r; r += 1
        Om = f'$B${a}:${CL(1 + K)}${b}'; RT_ = f'${CL(2 + K)}${a}:${CL(2 + K)}${b}'; CT_ = f'$B${tot}:${CL(1 + K)}${tot}'; N_ = f'${CL(2 + K)}${tot}'
        # per-class precision, recall, F1 (columns beside)
        pc0 = 3 + K + 1
        for j, x in enumerate(['Class', 'Precision', 'Recall', 'F1']): put(hr, pc0 + j, x, bold=True, fill=FILL_L)
        for i in range(K):
            rr_ = a + i; cc = CL(2 + i)
            put(rr_, pc0, labs_[i], bold=True)
            put(rr_, pc0 + 1, f'=IFERROR({cc}{rr_}/{cc}${tot},0)', '0.0000')
            put(rr_, pc0 + 2, f'=IFERROR({cc}{rr_}/${CL(2 + K)}{rr_},0)', '0.0000')
            put(rr_, pc0 + 3, f'=IFERROR(2*{cc}{rr_}/(${CL(2 + K)}{rr_}+{cc}${tot}),0)', '0.0000')
        F1r = f'${CL(pc0 + 3)}${a}:${CL(pc0 + 3)}${b}'; RECr = f'${CL(pc0 + 2)}${a}:${CL(pc0 + 2)}${b}'
        # helper matrices for Task B: |i−j|, within-one indicator, QWK weights, expected counts
        extra = {}
        if t == 'B':
            r += 1; blocks_ = [('|i − j| (class steps)', lambda i, j: abs(i - j)), ('within one class (1 = |i − j| ≤ 1)', lambda i, j: int(abs(i - j) <= 1)),
                               ('QWK weight (i − j)²/(K − 1)²', lambda i, j: (i - j) ** 2 / (K - 1) ** 2)]
            for lab, f_ in blocks_:
                put(r, 1, lab, bold=True, fill=FILL_L); r += 1; a2 = r
                for i in range(K):
                    for j in range(K): put(r, 2 + j, f_(i, j), '0.000')
                    r += 1
                extra[lab] = f'$B${a2}:${CL(1 + K)}${r - 1}'
            put(r, 1, 'Expected counts E = row total × column total / N', bold=True, fill=FILL_L); r += 1; a2 = r
            for i in range(K):
                for j in range(K): put(r, 2 + j, f'=${CL(2 + K)}${a + i}*{CL(2 + j)}${tot}/{N_}', '0.000')
                r += 1
            extra['E'] = f'$B${a2}:${CL(1 + K)}${r - 1}'
            amae_c = pc0 + 4
            put(a - 1, amae_c, 'MAE of class', bold=True, fill=FILL_L)
            for i in range(K):
                put(a + i, amae_c, f'=IFERROR(SUMPRODUCT({CL(2)}{a + i}:{CL(1 + K)}{a + i},INDEX({extra["|i − j| (class steps)"]},{i + 1},0))/${CL(2 + K)}{a + i},0)', '0.0000')
            extra['AMAEr'] = f'${CL(amae_c)}${a}:${CL(amae_c)}${b}'
        # metrics table in columns Q–T
        mr = hr; kc = 17
        for j, x in enumerate(['Metric', 'Excel formula', 'Python', '|difference|']): put(mr, kc + j, x, bold=True, fill=FILL_L)
        mr += 1
        diag = '+'.join(f'{CL(2 + i)}{a + i}' for i in range(K))
        pe = f'SUMPRODUCT({RT_},TRANSPOSE({CT_}))' if False else '+'.join(f'{CL(2 + K)}{a + i}*{CL(2 + i)}{tot}' for i in range(K))
        mets = [('OA', f'=({diag})/{N_}', 'OA'), ('balanced accuracy', f'=AVERAGE({RECr})', 'BA'), ('macro-F1', f'=AVERAGE({F1r})', 'macro_F1'),
                ('MCC', f'=(({diag})*{N_}-({pe}))/SQRT(({N_}^2-SUMSQ({CT_}))*({N_}^2-SUMSQ({RT_})))', 'MCC'),
                ('kappa', f'=(({diag})/{N_}-({pe})/{N_}^2)/(1-({pe})/{N_}^2)', 'kappa')]
        if t == 'A':
            mets += [('sensitivity', f'=C{a + 1}/D{a + 1}', 'sensitivity'), ('specificity', f'=B{a}/D{a}', 'specificity')]
        else:
            mets += [('within one grade', f'=SUMPRODUCT({Om},{extra["within one class (1 = |i − j| ≤ 1)"]})/{N_}', 'within1'),
                     ('QWK', f'=1-SUMPRODUCT({extra["QWK weight (i − j)²/(K − 1)²"]},{Om})/SUMPRODUCT({extra["QWK weight (i − j)²/(K − 1)²"]},{extra["E"]})', 'QWK'),
                     ('MAE (class steps)', f'=SUMPRODUCT({Om},{extra["|i − j| (class steps)"]})/{N_}', 'MAE'),
                     ('AMAE (class steps)', f'=AVERAGE({extra["AMAEr"]})', 'AMAE')]
        for lab, f_, key in mets:
            put(mr, kc, lab, bold=True); put(mr, kc + 1, f_, '0.000000'); put(mr, kc + 2, float(T.loc[m, key]), '0.000000')
            put(mr, kc + 3, f'=ABS({CL(kc + 1)}{mr}-{CL(kc + 2)}{mr})', '0.0E+00'); diff_cells.append(mr); mr += 1
        r = max(r, mr) + 2
for c, w_ in (('A', 34), ('Q', 22), ('R', 16), ('S', 16), ('T', 12)): wsF.column_dimensions[c].width = w_
CHECKS.append(('L7', 'Test leaves in the prediction sheet', f'=COUNT(L7_Predictions!$A${P0}:$A${P1})', 684))
CHECKS.append(('L7', 'Metrics by formula (L7_Formulas) vs Python: max |difference| < 1e-6 (all models, Tasks A and B)', '=IF(MAX(L7_Formulas!$T:$T)<0.000001,0,1)', 0))

# =============================================================================================== L7
ws = new_sheet('L7'); sw = start(ws, 'L7', 'Test metrics of the leaf models (684 test leaves, 15 plots, computed once)')
KA = ['inner', 'OA', 'BA', 'macro_F1', 'CI_low', 'CI_high', 'MCC', 'kappa', 'sensitivity', 'specificity', 'precision_diseased', 'precision_healthy', 'F1_healthy', 'F1_diseased', 'AUC']
KB = ['inner', 'OA', 'BA', 'macro_F1', 'CI_low', 'CI_high', 'MCC', 'kappa', 'QWK', 'within1', 'MAE', 'AMAE'] + [f'F1_g{g_}' for g_ in G]
nci = 0
for t, keys in (('A', KA), ('B', KB)):
    T = E[t]['table']; bm = E[t]['best']
    rows = [[nm(m) + (' ★' if m == bm else ''), T.loc[m, 'family']] + [fl(T.loc[m, k]) for k in keys] for m in T.index]
    sw.table(f'Table L7.{1 if t == "A" else 2} – {res.TASKN[t]}: test metrics of every model (★ = chosen by its inner score; inner = pooled out-of-fold or validation macro-F1; '
             f'CI = 95% interval of macro-F1 over 2000 resamples of whole test plots)', ['Model', 'Family'] + keys, rows, [None, None] + ['0.000'] * len(keys), hl=[list(T.index).index(bm)])
    nci += sum(1 for m in T.index if not str(m).startswith('Baseline') and T.loc[m, 'CI_low'] <= T.loc[m, 'macro_F1'] <= T.loc[m, 'CI_high'])
it_rows = []
for t in 'AB':
    for _, rw in E[t]['inner_test'].iterrows(): it_rows.append([t, nm(rw['model']), rw['family'], rw['inner_source'], rw['inner_estimate'], rw['test'], rw['test'] - rw['inner_estimate']])
sw.table('Table L7.3 – Inner (training-only) estimate and test macro-F1 of every model; the model is chosen by the inner estimate (Cawley and Talbot, 2010)',
         ['Task', 'Model', 'Family', 'Inner estimate from', 'Inner', 'Test', 'Test − inner'], it_rows, [None, None, None, None, '0.000', '0.000', '0.000'])
for t, labs_ in (('A', ['Healthy', 'Diseased']), ('B', [f'Grade {g_}' for g_ in G])):
    for m in ML + NN:
        if m not in E[t]['cm']: continue
        C = E[t]['cm'][m]
        sw.matrix(f'Confusion matrix, Task {t} – {nm(m)}{" ★" if m == E[t]["best"] else ""} (rows = observed, columns = predicted; colour scale)', labs_, labs_, C.tolist(),
                  fmt='0', scale='blue', corner='Observed \\ predicted')
rows = []
for t in 'AB':
    for m in ML + NN:
        if m not in E[t]['per_class']: continue
        pcf = E[t]['per_class'][m]
        for cl, rw in pcf.iterrows(): rows.append([t, nm(m), cl, rw['precision'], rw['recall'], rw['F1'], int(rw['n'])])
sw.table('Table L7.4 – Precision, recall and F1 of each class for every model (test leaves)', ['Task', 'Model', 'Class', 'Precision', 'Recall', 'F1', 'n'], rows,
         [None, None, None, '0.000', '0.000', '0.000', '0'])
rows = [[t, nm(rw['model']), rw['check'], int(rw['n']), rw['value']] for t in 'AB' for _, rw in E[t]['lowsev'].iterrows()]
sw.table('Table L7.5 – Low-severity check: grade-1 test leaves detected as diseased (Task A) and given grade 1 or any grade > 0 (Task B)', ['Task', 'Model', 'Check', 'Leaves', 'Share'], rows,
         [None, None, None, '0', '0.000'])
for t, k in (('A', 6), ('B', 7)):
    stt = E[t]['strata']; cols_ = list(stt.columns)
    fm_ = [('0' if c_ in ('n', 'n_healthy', 'n_diseased') else (None if c_ in ('stratum', 'level', 'grades_present') else '0.000')) for c_ in cols_]
    sw.table(f'Table L7.{k} – Task {t}: chosen model ({nm(E[t]["best"])}) by leaf position, growth stage, date, variety and spray block', cols_,
             [[fl(v) if not isinstance(v, str) else v for v in rw] for rw in stt.itertuples(index=False)], fm_)
# figures
for t, cid in (('A', 'c33a'), ('B', 'c33b')):
    T = E[t]['table']; ms_ = [m for m in T.index if not str(m).startswith('Baseline')]; bm = E[t]['best']
    data = [[nm(m) + (' ★' if m == bm else ''), T.loc[m, 'macro_F1'], T.loc[m, 'CI_high'] - T.loc[m, 'macro_F1'], T.loc[m, 'macro_F1'] - T.loc[m, 'CI_low']] for m in ms_]
    def mk(c0, r0, r1, t=t, ms_=ms_):
        ch = bar(ws, f'Test macro-F1 with 95% CI, Task {t}', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)], point_colors=[MC[m] for m in ms_], fmt='0.000',
                 ymin=0, ymax=1, w=18, h=9, err=[(rng(ws, c0 + 2, r0, r1), rng(ws, c0 + 3, r0, r1))])
        return [(ch, 18)]
    fig(sw, cid, f'Test macro-F1 of every model with 95% plot-bootstrap CI, Task {t} (★ = chosen by inner score)', mk, ['model', 'macro-F1', 'CI +', 'CI −'], data, [None] + ['0.000'] * 3)
T = E['A']['table']; ms_ = [m for m in T.index if not str(m).startswith('Baseline')]
ks = ['OA', 'BA', 'sensitivity', 'specificity', 'MCC', 'AUC']; kc = ['2C5F8A', '6A9A5B', 'D62728', '2CA02C', '9467BD', 'D4A106']
def mk(c0, r0, r1):
    return [(bar(ws, 'Task A: test metrics', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1 + i, r0, c0 + 1 + i, r1) for i in range(6)], names=ks, colors=kc, labels=False,
                 ymin=0, ymax=1, w=20, h=9, legend=True), 20)]
fig(sw, 'c34', 'Task A: OA, balanced accuracy, sensitivity, specificity, MCC and AUC on the test leaves', mk, ['model'] + ks, [[nm(m)] + [T.loc[m, k] for k in ks] for m in ms_], [None] + ['0.000'] * 6)
T = E['B']['table']; ms_ = [m for m in T.index if not str(m).startswith('Baseline')]
ks = ['OA', 'BA', 'macro_F1', 'MCC', 'QWK', 'within1']
def mk(c0, r0, r1):
    return [(bar(ws, 'Task B: test metrics', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1 + i, r0, c0 + 1 + i, r1) for i in range(6)],
                 names=['OA', 'BA', 'macro-F1', 'MCC', 'QWK', 'within one grade'], colors=kc, labels=False, ymin=0, ymax=1, w=20, h=9, legend=True), 20)]
fig(sw, 'c35b', 'Task B: OA, balanced accuracy, macro-F1, MCC, QWK and within-one-grade accuracy', mk, ['model'] + ks, [[nm(m)] + [T.loc[m, k] for k in ks] for m in ms_], [None] + ['0.000'] * 6)
bB = E['B']['best']; pcf = E['B']['per_class'][bB]
def mk(c0, r0, r1):
    return [(bar(ws, f'Task B: per-grade metrics ({nm(bB)})', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1 + i, r0, c0 + 1 + i, r1) for i in range(3)],
                 names=['precision', 'recall', 'F1'], colors=[BLUE, GOLD, '1A9641'], fmt='0.00', ymin=0, ymax=1, w=18, h=9, legend=True), 18)]
fig(sw, 'c35', f'Task B: precision, recall and F1 of each grade ({nm(bB)}, chosen model)', mk, ['grade', 'precision', 'recall', 'F1'],
    [[cl, rw['precision'], rw['recall'], rw['F1']] for cl, rw in pcf.iterrows()], [None] + ['0.000'] * 3)
roc = E['A']['roc']; rm = [m for m in ML + NN if m in roc]; nmax = max(len(roc[m][0]) for m in rm)
data = [sum([[(float(roc[m][0][i]) if i < len(roc[m][0]) else None), (float(roc[m][1][i]) if i < len(roc[m][0]) else None)] for m in rm], []) for i in range(nmax)]
def mk(c0, r0, r1):
    ser = []
    for k, m in enumerate(rm):
        n_ = len(roc[m][0]); ser.append((ref(ws, c0 + 2 * k, r0, c0 + 2 * k, r0 + n_ - 1), ref(ws, c0 + 2 * k + 1, r0, c0 + 2 * k + 1, r0 + n_ - 1), nm(m), MC[m]))
    return [(scatter('ROC curves, Task A', ser, xt='1 − specificity', yt='sensitivity', lines=True, w=16, h=11, xmin=0, xmax=1, ymin=0, ymax=1), 16)]
fig(sw, 'c36', 'ROC curves of the task-A models (test leaves)', mk, sum([[f'{nm(m)} FPR', f'{nm(m)} TPR'] for m in rm], []), data, ['0.000'] * (2 * len(rm)), nrows=24)
for t, cid, key in (('A', 'c38a', 'BA'), ('B', 'c38b', 'macro_F1')):
    stt = E[t]['strata']
    data = [[f'{rw.stratum}: {rw.level}', fl(getattr(rw, key))] for rw in stt.itertuples()]
    def mk(c0, r0, r1, t=t, key=key):
        return [(bar(ws, f'{"Balanced accuracy" if t == "A" else "macro-F1"} by stratum, Task {t}', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1)], horizontal=True, fmt='0.00',
                     ymin=0, ymax=1, w=18, h=11), 18)]
    fig(sw, cid, f'{"Balanced accuracy" if t == "A" else "macro-F1"} of the chosen model ({nm(E[t]["best"])}) within each stratum, Task {t} (empty = not computable: one class only)', mk,
        ['stratum', key], data, [None, '0.000'], nrows=24)
ls = E['A']['lowsev']; TA = E['A']['table']
data = [[nm(rw['model']), rw['value'], TA.loc[rw['model'], 'sensitivity']] for _, rw in ls.iterrows()]
def mk(c0, r0, r1):
    return [(bar(ws, 'Grade-1 leaves detected (Task A)', ref(ws, c0, r0, c0, r1), [ref(ws, c0 + 1, r0, c0 + 1, r1), ref(ws, c0 + 2, r0, c0 + 2, r1)],
                 names=['grade-1 leaves called diseased', 'sensitivity (all diseased)'], colors=[GOLD, BLUE], fmt='0.00', ymin=0, ymax=1, w=18, h=9, legend=True), 18)]
fig(sw, 'c39', 'Low-severity check: share of grade-1 test leaves detected as diseased (task A), with the sensitivity on all diseased test leaves', mk,
    ['model', 'grade-1 recall', 'sensitivity'], data, [None, '0.000', '0.000'])
n_models = sum(1 for t in 'AB' for m in E[t]['table'].index if not str(m).startswith('Baseline'))
CHECKS.append(('L7', 'Point estimate of macro-F1 inside its plot-bootstrap 95% CI (models of Tasks A and B)', f'={nci}', n_models))

# =============================================================================================== L1-L5.3 cards: text of the final report
CARD_SHEETS = {'L1': 'L1', 'L1.1': 'L1.1', 'L2': 'L2', 'L3': 'L3', 'L4': 'L4', 'L4.1': 'L4.1', 'L5.1': 'L5.1', 'L5.2': 'L5.2', 'L5.3': 'L5.3'}
n_changed = 0
for code, sheet in CARD_SHEETS.items():
    if code not in CARDS: continue
    ws = wb[sheet]; title, rows = CARDS[code]; lab2txt = {('Notes / alternatives' if l.startswith('Notes') else l): t for l, t in rows}
    for r in range(4, 30):
        lab = ws.cell(r, 1).value
        if isinstance(lab, str):
            key = 'Notes / alternatives' if lab.startswith('Notes') else lab
            if key in lab2txt and ws.cell(r, 2).value != lab2txt[key]:
                ws.cell(r, 2).value = lab2txt[key]; n_changed += 1
print('L1–L5.3 card cells updated from the final report:', n_changed)

# =============================================================================================== text sheets
def text_sheet(name, title, sub=None):
    ws = new_sheet(name); ws.sheet_view.showGridLines = False
    ws.cell(1, 1, title).font = F_T
    if sub: ws.cell(2, 1, sub).font = F_N
    return ws


def write_table(ws, r, header, rows, widths=None, wrap=True):
    for j, x in enumerate(header):
        c = ws.cell(r, 1 + j, x); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC; c.border = BRD
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = ws.cell(r + 1 + i, 1 + j, v); c.font = F_B; c.border = BRD
            if wrap: c.alignment = A_WRAP
    if widths:
        for j, w_ in enumerate(widths): ws.column_dimensions[CL(1 + j)].width = w_
    return r + 1, r + len(rows)


ORDER = ['L1', 'L1.1', 'L2', 'L3', 'L4', 'L4.1', 'L5.1', 'L5.2', 'L5.3', 'L5.4', 'L5.5', 'L5.6', 'L5.7', 'L6', 'L7']
def cv(code, lab):
    for l, t in CARDS[code][1]:
        if l == lab or (lab.startswith('Notes') and l.startswith('Notes')): return t
    return ''
# README
old = wb['README']; keep_intro = [old.cell(r, 1).value for r in range(1, 10)]
ws = text_sheet('README', 'Leaf-level analysis of the 2025-26 ASD spectra – white rust of mustard: re-analysis of Tasks A and B')
ws.cell(2, 1, 'Methodology: leaf-level methodology for the 2025-26 ASD FieldSpec data, re-analysed for Task A (healthy vs diseased leaf) and Task B (six grades 0, 1, 3, 5, 7, 9); '
              'the grade regression (earlier Task C) and the calendar and crop baseline (earlier L8) are not part of this analysis.').font = F_N
ws.cell(4, 1, 'How to use this workbook').font = F_CAP
howto = ['Each step sheet (L1, L1.1, L2 … L7) starts with a step card: concept, justification, position, samples, input data, settings, normalisation, formulas, papers, '
         'how it was done with these data, result, output, files, notes, interview question and references.',
         'Below the card are the result tables and the figures. Every figure is a native Excel chart; its data are in the "Chart data" cells next to it (edit them to change the chart).',
         'Formula sheets and formula-check rows recompute key results from the raw cells (COUNTIFS, SUMPRODUCT, LARGE/INDEX/MATCH …); the Checks sheet collects every check (PASS = agrees).',
         'Colours: dark-blue header = table header; light-blue cell = card label; yellow row = chosen model; colour scales on matrices.',
         'Samples: training leaves (33 plots, 1571 leaves) are used for every selection and tuning step; the 684 test leaves (15 plots) only in L7.']
for k, t in enumerate(howto): c = ws.cell(5 + k, 1, '• ' + t); c.font = F_B; c.alignment = A_WRAP; ws.merge_cells(start_row=5 + k, start_column=1, end_row=5 + k, end_column=2); ws.row_dimensions[5 + k].height = 30
ws.cell(11, 1, 'Contents').font = F_CAP
DESC = {'Steps': 'Overview of all steps, samples, settings, formulas and outputs', 'Data_flow': 'Input data, normalisation / scaling, scaling constants, outputs of every step',
        'Leaf_table': 'One row per leaf: identifiers, DAS, grade, split, folds', 'Data_R5': '5-nm smoothed reflectance of every leaf (401 bands)', 'L1': 'Leaf table and checks',
        'L1.1': 'Parabolic splice correction: tables, charts and formula demo', 'L1.1_per_leaf': 'Excess step and correction factor of every leaf', 'L2': 'Split by plot and inner validation',
        'L3': 'Pre-processing', 'L4': 'Index definitions and red-edge parameters', 'L4_RedEdge': 'REP, Dr and SDr of every leaf recomputed with Excel formulas',
        'L4_values': 'Index and continuum-removal values of every leaf', 'L4.1': 'Continuum removal: definitions, results, charts',
        'L4.1_Formulas': 'Continuum, CR and band depth recomputed with formulas (one leaf)', 'L5.1': 'Leaf response curves (all leaves)',
        'L5.1_Strata': 'Curves of every grade by leaf position, growth stage, variety and date', 'L5.1_Curves': 'All panel curves (long table)',
        'L5.1_Formulas': 'Mean spectra and r recomputed with formulas', 'L5.2': 'R² maps, SHAP-CARS, optimal wavelengths', 'L5.3': 'NDSI, RSI, WRI',
        'L5.4': 'Redundancy filter and ReliefF; VI = top 10% (3 features per task); formula checks', 'L5.5': 'VIF and DSF (A 16, B 15 features); formula checks',
        'L5.6': 'Jeffries–Matusita distance: Task A classes and Task B grades', 'L5.7': 'PCA, t-SNE, UMAP, cosine similarity and SAM; block-mean heat maps',
        'L5.7_Projections': 'PCA, t-SNE and UMAP coordinates of every leaf (sorted by grade and by date)', 'L5_features': 'DSF features of every leaf (union of DSF-A and DSF-B)',
        'L6': 'Class imbalance, class weights (COUNTIFS), SFFS + grid, networks, stability', 'L6_OOF': 'Out-of-fold predictions of the ML models and macro-F1 by COUNTIFS',
        'L7': 'Test metrics, confusion matrices of all models, strata, low severity', 'L7_Predictions': 'Test predictions of every model (Tasks A and B)',
        'L7_Formulas': 'Confusion matrices and metrics recomputed with formulas', 'Checks': 'Cross-check of every step', 'Findings': 'Main findings and comparison with the literature',
        'Deviations': 'Deviations from the methodology and why', 'References': 'Full references'}
FINAL_ORDER = ['README', 'Steps', 'Data_flow', 'L1', 'L1.1', 'L2', 'L3', 'L4', 'L4_RedEdge', 'L4.1', 'L4.1_Formulas', 'L5.1', 'L5.1_Strata', 'L5.2', 'L5.3', 'L5.4', 'L5.5',
               'L5.6', 'L5.7', 'L6', 'L7', 'Checks', 'Findings', 'Deviations', 'References', 'L5.1_Formulas', 'L7_Formulas', 'Leaf_table', 'L1.1_per_leaf', 'Data_R5', 'L4_values',
               'L5.1_Curves', 'L5_features', 'L5.7_Projections', 'L6_OOF', 'L7_Predictions']
r = 12
for name in FINAL_ORDER[1:]:
    c = ws.cell(r, 1, name); c.font = Font(name='Arial', size=10, color='0563C1', underline='single'); c.hyperlink = f"#'{name}'!A1"
    ws.cell(r, 2, DESC.get(name, '')).font = F_B; r += 1
ws.column_dimensions['A'].width = 22; ws.column_dimensions['B'].width = 110
# Steps
ws = text_sheet('Steps', 'Overview of the steps of the re-analysis (Tasks A and B) of the 2025-26 ASD leaf data', 'One row per step; click a step code to open its sheet.')
hdr = ['Step', 'Title', 'Position in the analysis', 'Samples used', 'Input data (values used)', 'Settings', 'Normalisation / scaling', 'Formulas', 'Key result', 'Output → next step', 'References']
rows = [[code, CARDS[code][0].split(' – ', 1)[1]] + [cv(code, l) for l in ['Position in the analysis', 'Samples used', 'Input data (values used)', 'Settings', 'Normalisation / scaling',
                                                                                  'Formulas', 'Result', 'Output → next step', 'References']] for code in ORDER]
a, b = write_table(ws, 4, hdr, rows, [7, 26, 30, 26, 45, 50, 40, 45, 50, 35, 40])
for i, code in enumerate(ORDER):
    c = ws.cell(a + i, 1); c.hyperlink = f"#'{code}'!A1"; c.font = Font(name='Arial', size=10, color='0563C1', underline='single')
    ws.row_dimensions[a + i].height = 150
# Data_flow
oldf = wb['Data_flow']; oldflow = {oldf.cell(r, 1).value: [oldf.cell(r, c).value for c in range(1, 10)] for r in range(5, 21)}
oldterms = [[oldf.cell(r, c).value for c in range(1, 5)] for r in range(25, 34)]
NEWFLOW = {'L5.4': ('training leaves (minimum and maximum, inside ReliefF)', 'asdL2/out/L5_4_filter.csv, L5_4_relieff.csv; VI in rerun/res.py', 'L5.4'),
           'L5.5': ('training leaves (z-score; VIF itself is scale-free)', 'rerun/vif3.pkl', 'L5.5, L5_features'),
           'L5.6': ('training leaves (z-score of the DSF)', 'rerun/jmA.pkl, rerun/jm3.pkl', 'L5.6'),
           'L5.7': ('all 2255 leaves (z-score of each band for PCA)', 'rerun/out/sep.pkl, sep_date.pkl', 'L5.7, L5.7_Projections'),
           'L6': ('inner-fold training part (ML); 1045 network-fitting leaves (networks)', 'rerun/out/ml_*.pkl, nn_*.pkl, stab_*.pkl; models/*.joblib, *.pt', 'L6, L6_OOF'),
           'L7': ('constants of the fitted models (training leaves only)', 'rerun/out/eval2.pkl', 'L7, L7_Predictions, L7_Formulas')}
ws = text_sheet('Data_flow', 'Data flow of the analysis: input data, normalisation / scaling, scaling constants, output files and sheets of every step',
                'Steps L1–L5.3: thesis_build/asdL2 (scripts l01–l06c, files in asdL2/out). Steps L5.4–L7 of the re-analysis: asd_leaf_analysis/reanalysis/handoff/work/rerun.')
hdr = ['Step', 'Title', 'Samples used', 'Input data (values used)', 'Normalisation / scaling', 'Scaling constants from', 'Output files', 'Sheets in this workbook', 'Output → next step']
rows = []
for code in ORDER:
    sc, files, sheets = NEWFLOW.get(code, (oldflow.get(code, [None] * 9)[5], oldflow.get(code, [None] * 9)[6], oldflow.get(code, [None] * 9)[7]))
    rows.append([code, CARDS[code][0].split(' – ', 1)[1], cv(code, 'Samples used'), cv(code, 'Input data (values used)'), cv(code, 'Normalisation / scaling'), sc, files, sheets,
                 cv(code, 'Output → next step')])
a, b = write_table(ws, 4, hdr, rows, [7, 26, 26, 50, 60, 26, 45, 26, 40])
for i in range(len(rows)): ws.row_dimensions[a + i].height = 120
r = b + 3
ws.cell(r, 1, 'Normalisation and scaling terms used in this analysis').font = F_CAP
terms = [[(x.replace('ReliefF / RReliefF', 'ReliefF') if isinstance(x, str) else x) for x in row] for row in oldterms if row[0]]
terms = [[t[0], t[1], re.sub(r',\s*L8\b[^,]*', '', t[3]) if isinstance(t[3], str) else t[3]] for t in terms] + [['class weight', 'w_c = N / (K · n_c): every class gets the same total weight in the loss (balanced weights)', 'L6 (SVM, RF, networks)'],
                                              ['random oversampling', 'leaves of the smaller classes repeated at random until every class has as many leaves as the largest (training part only, after scaling)', 'L6 (k-NN, PLS-DA)']]
write_table(ws, r + 1, ['Term', 'Definition', 'Used in steps'], terms)
r = r + 3 + len(terms)
sc5 = RT.table_after('Does each step need scaling?')
ws.cell(r, 1, 'Does each step need scaling? Individual feature-selection steps compared with the fusion (concatenation) of the selected features (methodology report)').font = F_CAP
write_table(ws, r + 1, sc5[0], sc5[1:])
# Checks
ws = text_sheet('Checks', 'Cross-check of every step (formulas compare the workbook cells with the expected values; PASS = agrees)')
hdr = ['Step', 'Check', 'Value (formula)', 'Expected', 'Status']
oldc = wb_old_checks = [[x for x in row] for row in openpyxl.load_workbook(SRC)['Checks'].iter_rows(min_row=5, max_row=30, max_col=4, values_only=True)]
keep = [row for row in oldc if row[0] in ('L1', 'L1.1', 'L2', 'L4', 'L4.1', 'L5.1', 'L5.2')]
allc = [[a_, b_, c_, float(d_) if isinstance(d_, str) and re.match(r'^-?[\d.e+-]+$', d_) else d_] for a_, b_, c_, d_ in keep] + [list(x) for x in CHECKS]
for j, x in enumerate(hdr):
    c = ws.cell(4, 1 + j, x); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC; c.border = BRD
for i, row in enumerate(allc):
    rr_ = 5 + i
    for j, v in enumerate(row):
        c = ws.cell(rr_, 1 + j, v); c.font = F_B; c.border = BRD; c.alignment = A_WRAP
    c = ws.cell(rr_, 5, f'=IF(ABS(C{rr_}-D{rr_})<0.0000011,"PASS","CHECK")'); c.font = F_BB; c.border = BRD; c.alignment = A_HC
ws.conditional_formatting.add(f'E5:E{4 + len(allc)}', CellIsRule(operator='equal', formula=['"PASS"'], fill=PatternFill('solid', fgColor=PASSF)))
ws.conditional_formatting.add(f'E5:E{4 + len(allc)}', CellIsRule(operator='equal', formula=['"CHECK"'], fill=PatternFill('solid', fgColor=FAILF)))
for c, w_ in zip('ABCDE', (8, 80, 18, 12, 10)): ws.column_dimensions[c].width = w_
r = 6 + len(allc)
ws.cell(r, 1, 'Summary of the cross-check (methodology report)').font = F_CAP
cs = RT.table_after('Cross-check summary'); a, b = write_table(ws, r + 1, cs[0], cs[1:])
r = b + 3
ws.cell(r, 1, 'Independent recomputation of key results by a different route (verify_v2.py: L1–L5.3; verify_v3.py: L5.4–L7 and the model files)').font = F_CAP
iv = RT.table_after('Independent recomputation'); write_table(ws, r + 1, iv[0], iv[1:])
CHECK_ROWS = (5, 4 + len(allc))
# Findings
ws = text_sheet('Findings', 'Main findings and comparison with the disease papers of the methodology')
ws.cell(4, 1, 'Main findings').font = F_CAP
fnd = [p for p in (RT.section('Summary of the main findings') or RT.section('20. Main findings')) if not p.startswith('Comparison')]
for k, t in enumerate(fnd):
    c = ws.cell(5 + k, 1, '• ' + t); c.font = F_B; c.alignment = A_WRAP; ws.merge_cells(start_row=5 + k, start_column=1, end_row=5 + k, end_column=4)
    ws.row_dimensions[5 + k].height = max(15, 14 * (len(t) // 150 + 1))
r = 6 + len(fnd)
ws.cell(r, 1, 'Comparison with the literature').font = F_CAP
lit = RT.table_after('compared with the disease papers'); write_table(ws, r + 1, lit[0], lit[1:], [26, 50, 50, 50])
# Deviations
ws = text_sheet('Deviations', 'Deviations from the methodology and adaptations to the 2025-26 leaf data')
dv = RT.table_after('Deviations and adaptations'); write_table(ws, 4, dv[0], dv[1:], [9, 10, 50, 60])
# References
ws = text_sheet('References', 'References (disease-sensing papers of each step and method references)')
refs = RT.section('References', stop_styles=('Heading 1',))
for k, t in enumerate(refs):
    c = ws.cell(3 + k, 1, t); c.font = F_B; c.alignment = A_WRAP
ws.column_dimensions['A'].width = 160

# =============================================================================================== explicit row heights
import math
DATA_SHEETS = {'Leaf_table', 'Data_R5', 'L4_values', 'L5.1_Curves', 'L5_features', 'L5.7_Projections', 'L6_OOF', 'L7_Predictions', 'L1.1_per_leaf'}


def fix_heights(ws):
    """Give every row that holds wrapped text an explicit height, so charts anchored below keep their place in Excel and LibreOffice."""
    widths = {}
    def cw(c):
        if c not in widths:
            d = ws.column_dimensions.get(CL(c)); widths[c] = (d.width if d is not None and d.width else 8.43)
        return widths[c]
    span = {}
    for mr in ws.merged_cells.ranges:
        span[(mr.min_row, mr.min_col)] = sum(cw(c) for c in range(mr.min_col, mr.max_col + 1))
        for r in range(mr.min_row, mr.max_row + 1):
            for c in range(mr.min_col, mr.max_col + 1):
                if (r, c) != (mr.min_row, mr.min_col): span[(r, c)] = -1
    need = {}
    for row in ws.iter_rows():
        for c in row:
            v = c.value
            if not isinstance(v, str) or v.startswith('=') or not (c.alignment is not None and c.alignment.wrap_text): continue
            w = span.get((c.row, c.column), cw(c.column))
            if w < 0: continue
            cpl = max(4.0, w * 1.15)
            lines = sum(max(1, math.ceil(len(part) / cpl)) for part in v.split('\n'))
            need[c.row] = max(need.get(c.row, 1), lines)
    for r, n in need.items():
        d = ws.row_dimensions[r]
        if d.height is None: d.height = min(409, max(15, 13.0 * n))


for ws in wb.worksheets:
    if ws.title not in DATA_SHEETS: fix_heights(ws)

# =============================================================================================== remove L8, order sheets, save
for name in ('L8', 'L8_Predictions'):
    if name in wb.sheetnames: wb.remove(wb[name])
import wb_new                                    # sheets added on 8 Dec 2026
FINAL_ORDER = wb_new.add(wb, FINAL_ORDER, CARDS)
for ws in wb.worksheets:
    if ws.title in wb_new.DESC and ws.title not in ('Step 5.4 Scatter A', 'Step 5.4 Scatter B'): fix_heights(ws)
assert sorted(wb.sheetnames) == sorted(FINAL_ORDER), set(wb.sheetnames) ^ set(FINAL_ORDER)
wb._sheets = [wb[n] for n in FINAL_ORDER]
wb.active = 0
wb.save(OUT)
print('saved', OUT, len(wb.sheetnames), 'sheets; checks', len(allc), 'rows', CHECK_ROWS)

# optional preview copy (figure regions of the rebuilt step sheets only) for a LibreOffice render check
VIZ = os.environ.get('WB_VIZ')
if VIZ:
    keep = {'L5.4': 'Figure c28a', 'L5.5': 'Figure c29a', 'L5.6': 'Figure c30a', 'L5.7': 'Figure c18', 'L6': 'Figure c31a', 'L7': 'Figure c33a'}
    for ws in wb.worksheets:
        if ws.title not in keep: ws.sheet_state = 'hidden'
    for name, a in keep.items():
        ws = wb[name]; r0 = next(r for r in range(1, ws.max_row + 1) if isinstance(ws.cell(r, 1).value, str) and ws.cell(r, 1).value.startswith(a))
        r1 = next((r - 1 for r in range(r0, ws.max_row + 1) if isinstance(ws.cell(r, 1).value, str) and ws.cell(r, 1).value.startswith(('Heat map', 'Table L6.6'))), ws.max_row)
        ws.print_area = f'A{r0}:T{r1}'; ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    wb.active = wb.sheetnames.index('L5.4'); wb.save(VIZ); print('preview', VIZ)
