"""Independent cross-check of the v2 leaf analysis: key results recomputed by a different route from the saved step outputs.
Writes out/V_checks.csv (check, value, expected, tolerance, PASS/FAIL). Run after the pipeline (and again after L7/L8)."""
import os, json, numpy as np, pandas as pd
from scipy.spatial import ConvexHull
from scipy.stats import spearmanr
from scipy.signal import savgol_filter
import configL as C
O = C.OUT; M = pd.read_csv(os.path.join(O, 'L2_meta.csv')); IDX = pd.read_csv(os.path.join(O, 'L4_indices.csv')); ALL = pd.read_csv(os.path.join(O, 'L5_all_features.csv'))
SEL = json.load(open(os.path.join(O, 'L5_selection.json'))); X = np.load(os.path.join(O, 'L1_X.npy')); wl = np.load(os.path.join(O, 'L1_wl.npy'))
tr = (M.split == 'TRAIN').values; RES = []
def chk(name, value, expected, tol, kind='abs'):
    ok = (abs(value - expected) <= tol) if kind == 'abs' else (value <= expected + tol)
    RES.append(dict(check=name, value=float(value), expected=float(expected), tolerance=tol, result='PASS' if ok else 'FAIL')); return ok
# ---- L1 / L1.1
chk('L1 leaves after checks', len(M), 2255, 0)
chk('L1 grades only 0,1,3,5,7,9 (count of other grades)', (~M.grade.isin(C.GRADES)).sum(), 0, 0)
chk('L1 healthy-block leaves with grade > 0', ((M.block == 'C') & (M.grade > 0)).sum(), 0, 0)
i = lambda w: int(np.where(wl == w)[0][0])
chk('L1.1 corrected R1000 equals R1001 (max |difference|, all leaves)', np.abs(X[:, i(1000)] - X[:, i(1001)]).max(), 0, 1e-12)
e = (X[:, i(1001)] - X[:, i(1000)]) - 0.5 * ((X[:, i(1000)] - X[:, i(999)]) + (X[:, i(1002)] - X[:, i(1001)]))
chk('L1.1 median residual excess step at 1000 nm within threshold (|median|)', abs(np.median(e)), C.SPLICE_THR, 0, 'le')
# ---- L3 / L4 red edge recomputed from L1_X with an independent smoothing call
FD = savgol_filter(X, 11, 2, deriv=1, axis=1); k = (wl >= 680) & (wl <= 760)
chk('L4 REP recomputed from the corrected spectra (leaves differing)', (wl[k][FD[:, k].argmax(1)] != IDX.REP.values).sum(), 0, 0)
chk('L4 Dr recomputed (max |difference|)', np.abs(FD[:, k].max(1) - IDX.Dr.values).max(), 0, 1e-9)
chk('L4 SDr recomputed (max |difference|)', np.abs(FD[:, k].sum(1) - IDX.SDr.values).max(), 0, 1e-8)
# ---- L4.1 continuum removal with scipy ConvexHull (independent hull algorithm) for 40 random leaves × 7 regions
R = savgol_filter(X, 11, 2, axis=1); keep = (wl >= 400) & (wl <= 2400); w1 = wl[keep]; R1 = R[:, keep]
rng = np.random.default_rng(7); leaves = rng.choice(len(M), 40, replace=False); dm, dl, da = [], [], []
for li in leaves:
    for a, b in C.CR_REGIONS:
        s = (w1 >= a) & (w1 <= b); x, y = w1[s].astype(float), R1[li, s]
        pts = np.c_[np.r_[x, x[0], x[-1]], np.r_[y, -1.0, -1.0]]               # add two low points so the hull's upper chain spans the region
        hv = ConvexHull(pts).vertices; hv = hv[hv < len(x)]; hv = np.sort(hv)
        up = [j for j in hv if y[j] >= np.interp(x[j], x[[0, -1]], y[[0, -1]]) - 1e-12] or [0, len(x) - 1]
        up = sorted(set(up) | {0, len(x) - 1}); rc = np.interp(x, x[up], y[up]); bd = 1 - y / rc
        dm.append(abs(bd.max() - IDX.loc[li, 'CR_MBD_%d_%d' % (a, b)])); dl.append(abs(x[bd.argmax()] - IDX.loc[li, 'CR_lam_%d_%d' % (a, b)])); da.append(abs(bd.sum() - IDX.loc[li, 'CR_A_%d_%d' % (a, b)]))
chk('L4.1 MBD by scipy ConvexHull vs pipeline (max |difference|, 40 leaves × 7 regions)', max(dm), 0, 1e-6)
chk('L4.1 λMBD by scipy ConvexHull vs pipeline (max |difference| nm)', max(dl), 0, 0)
chk('L4.1 area by scipy ConvexHull vs pipeline (max |difference|)', max(da), 0, 1e-4)
# ---- L5.3 WRI formula
w = SEL['wri']; r_ = lambda c: R1[:, int(c - 400)]; wri = (r_(w['l1']) - r_(w['l2'])) / (r_(w['l1']) + r_(w['l2']))
chk('L5.3 WRI recomputed at 1 nm (max |difference|; pipeline used float32-stored spectra)', np.abs(wri - ALL.WRI.values).max(), 0, 1e-6)
# ---- L5.4 redundancy: kept features of each task pairwise |Pearson| and |Spearman| ≤ 0.9 on the training leaves
for t in 'ABC':
    K = SEL['kept_after_filter'][t]; A = ALL[K].values[tr]; P = np.abs(np.corrcoef(A.T)); Sp = np.abs(spearmanr(A).correlation); np.fill_diagonal(P, 0); np.fill_diagonal(Sp, 0)
    chk('L5.4 task %s: largest |r| or |ρ| between kept features ≤ 0.9' % t, max(P.max(), Sp.max()), 0.9, 0, 'le')
    chk('L5.4 task %s: VI ⊂ kept features (missing)' % t, len(set(SEL['VI'][t]) - set(K)), 0, 0)
# ---- L5.5 VIF of the final DSF (numpy least squares) < 10
for t in 'ABC':
    D = ALL[SEL['DSF'][t]].values[tr]; D = (D - D.mean(0)) / D.std(0); v = []
    for j in range(D.shape[1]):
        o = np.delete(D, j, 1); o1 = np.c_[np.ones(len(o)), o]; beta = np.linalg.lstsq(o1, D[:, j], rcond=None)[0]; res = D[:, j] - o1 @ beta; v.append(1 / (res.var() / D[:, j].var()))
    chk('L5.5 task %s: largest VIF of the DSF < 10' % t, max(v), 10, 0, 'le')
    chk('L5.5 task %s: DSF ⊂ OW ∪ VI (features outside)' % t, len(set(SEL['DSF'][t]) - set(SEL['OW']) - set(SEL['VI'][t])), 0, 0)
# ---- L5.6 JM of grades 0 and 9 recomputed (Gaussian, task-B DSF, standardised on training leaves)
D = ALL[SEL['DSF']['B']].values[tr]; D = (D - D.mean(0)) / D.std(0); g = M.grade.values[tr]
def jm(a, b):
    A, B_ = D[g == a], D[g == b]; m1, m2 = A.mean(0), B_.mean(0); S1, S2 = np.cov(A.T), np.cov(B_.T); S = (S1 + S2) / 2; d = m1 - m2
    Bd = d @ np.linalg.solve(S, d) / 8 + 0.5 * (np.linalg.slogdet(S)[1] - 0.5 * (np.linalg.slogdet(S1)[1] + np.linalg.slogdet(S2)[1])); return 2 * (1 - np.exp(-Bd))
jt = pd.read_csv(os.path.join(O, 'L5_6_jm.csv')).set_index(['grade_a', 'grade_b']).JM
for a, b in ((0, 9), (0, 1), (3, 5)): chk('L5.6 JM grade %d vs %d recomputed (|difference|)' % (a, b), abs(jm(a, b) - jt[(a, b)]), 0, 1e-6)
# ---- L2 leakage
chk('L2 plots with leaves in both training and test', len(set(M[M.split == 'TRAIN']['plot']) & set(M[M.split == 'TEST']['plot'])), 0, 0)
chk('L2 test plots as fixed in the methodology (differences)', len(set(M[M.split == 'TEST']['plot']) ^ set(C.TEST_PLOTS)), 0, 0)
# ---- L7 metrics from the saved predictions (sklearn, independent of lmods)
if os.path.isfile(os.path.join(O, 'L7_metrics.csv')):
    from sklearn.metrics import f1_score, r2_score
    import glob
    P = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(O, 'L6_*predictions*.csv'))]).drop_duplicates(['task', 'model', 'leaf'], keep='last'); L7 = pd.read_csv(os.path.join(O, 'L7_metrics.csv'))
    dmax = 0
    for r in L7.itertuples():
        q = P[(P.task == r.task) & (P.model == r.model)]
        v = f1_score(q.y.astype(int), q.pred.astype(int), average='macro', labels=list(range(2 if r.task == 'A' else 6)), zero_division=0) if r.task != 'C' else r2_score(q.y, q.pred)
        dmax = max(dmax, abs(v - (r.macro_F1 if r.task != 'C' else r.R2)))
    chk('L7 main metric of every model recomputed with sklearn from the predictions (max |difference|)', dmax, 0, 1e-9)
    chk('L7 test leaves per model', P.groupby(['task', 'model']).size().min(), 684, 0)
if os.path.isfile(os.path.join(O, 'L8_models.csv')):
    from sklearn.metrics import f1_score, r2_score
    P8 = pd.read_csv(os.path.join(O, 'L8_predictions.csv')); L8 = pd.read_csv(os.path.join(O, 'L8_models.csv')).set_index('task'); dmax = 0
    for t in 'ABC':
        q = P8[P8.task == t]; f = (lambda p: f1_score(q.y.astype(int), q[p].astype(int), average='macro', labels=list(range(2 if t == 'A' else 6)), zero_division=0)) if t != 'C' else (lambda p: r2_score(q.y, q[p]))
        dmax = max(dmax, abs(f('M0') - L8.loc[t, 'M0']), abs(f('M1') - L8.loc[t, 'M1']), abs(f('M2') - L8.loc[t, 'M2']), abs((f('M1') - f('M0')) - L8.loc[t, 'dS']))
    chk('L8 M0, M1, M2 and ΔS recomputed with sklearn (max |difference|)', dmax, 0, 1e-9)
    chk('L8 test leaves are unsprayed only (fungicide-block leaves)', (M.block.values[P8.leaf.unique()] == 'C').sum(), 0, 0)
V = pd.DataFrame(RES); V.to_csv(os.path.join(O, 'V_checks.csv'), index=False); pd.set_option('display.width', 250, 'display.max_colwidth', 110); print(V.to_string(index=False)); print('FAIL:', (V.result == 'FAIL').sum())
