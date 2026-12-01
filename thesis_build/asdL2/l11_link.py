"""STEPS K1, K3, K4, K6, K7 (v2): leaf-canopy check with the UAV hyperspectral plot spectra of 24 Feb 2026 (K2 and K5 not applicable).
K1 plot-mean leaf spectrum and plot DI; K3 leaf spectra resampled to the Headwall bands (Gaussian response); K4 band-wise agreement, difference from the healthy
block C at both scales, r with plot DI; K6 leaf indices on UAV spectra (threshold on the 33 training plots, test on the 15 test plots); K7 best ML leaf model of
Tasks A and C refitted on resampled training leaves with the features the UAV bands allow, frozen, applied once to the 15 test plots."""
import os, re, json, numpy as np, pandas as pd
from scipy.signal import savgol_filter
from sklearn.base import clone
import joblib
import configL as C
O = C.OUT; M = pd.read_csv(os.path.join(O, 'L2_meta.csv')); S = np.load(os.path.join(O, 'L3_spectra.npz')); SEL = json.load(open(os.path.join(O, 'L5_selection.json')))
BEST = json.load(open(os.path.join(O, 'L7_best.json'))); X = np.load(os.path.join(O, 'L1_X.npy')); wl = np.load(os.path.join(O, 'L1_wl.npy'))
w1, R1 = S['w1'], S['R1'].astype(float)
L = open(C.UAV_PLOT).read().splitlines(); nc = sum(l.startswith('Column') for l in L); A = np.array([[float(x) for x in l.split()] for l in L[nc + 1:] if l.strip()])
wu, U = A[:, 0], A[:, 1:].T; assert U.shape[0] == 48
gaps = [(wu[i], wu[i + 1]) for i in range(len(wu) - 1) if wu[i + 1] - wu[i] > 8]
# ---- K1
d24 = (M.date == '2026-02-24').values; plots = np.arange(1, 49); test = np.isin(plots, C.TEST_PLOTS); healthy = plots <= 12
nleaf = np.array([(d24 & (M['plot'].values == p)).sum() for p in plots])
LEAF = np.stack([R1[d24 & (M['plot'].values == p)].mean(0) for p in plots])
DI = np.array([M.loc[d24 & (M['plot'].values == p), 'grade'].sum() / (9 * nleaf[i]) * 100 for i, p in enumerate(plots)])
MG = np.array([M.loc[d24 & (M['plot'].values == p), 'grade'].mean() for p in plots])
# ---- K3 resampling to the Headwall band centres (FWHM = band spacing; header has no FWHM)
inr = (wu >= C.WMIN + 10) & (wu <= C.WMAX - 10); wb = wu[inr]; sp = np.gradient(wu)[inr]; fw = np.where(sp > 8, np.median(sp), sp)
W = np.exp(-4 * np.log(2) * ((w1[None, :] - wb[:, None]) / fw[:, None]) ** 2); W /= W.sum(1, keepdims=True)
LR = LEAF @ W.T; UR = U[:, inr]
# ---- K4
rb = np.array([np.corrcoef(LR[:, j], UR[:, j])[0, 1] for j in range(len(wb))])
rL = np.array([np.corrcoef(LR[:, j], DI)[0, 1] for j in range(len(wb))]); rU = np.array([np.corrcoef(UR[:, j], DI)[0, 1] for j in range(len(wb))])
band = pd.DataFrame(dict(wavelength=wb, FWHM=fw, r_leaf_vs_UAV=rb, r_leaf_vs_DI=rL, r_UAV_vs_DI=rU, leaf_mean_blockC=LR[healthy].mean(0), leaf_mean_unsprayed=LR[~healthy].mean(0),
                         UAV_mean_blockC=UR[healthy].mean(0), UAV_mean_unsprayed=UR[~healthy].mean(0)))
band['leaf_diff_pct_from_C'] = (band.leaf_mean_unsprayed - band.leaf_mean_blockC) / band.leaf_mean_blockC * 100
band['UAV_diff_pct_from_C'] = (band.UAV_mean_unsprayed - band.UAV_mean_blockC) / band.UAV_mean_blockC * 100
band.to_csv(os.path.join(O, 'K4_bandwise.csv'), index=False)
# ---- feature computation shared by K6 and K7 (same formulas as L3/L4/L4.1)
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'l03_l04_features.py')).read()
IDX_CODE = SRC[SRC.index('r = lambda w:'):SRC.index("assert F.shape[1] == 51")]
HULL_CODE = SRC[SRC.index('def upper_hull'):SRC.index('CR1 = np.empty_like(R1)')]
NSH = {'np': np}; exec(HULL_CODE, NSH); upper_hull = NSH['upper_hull']
def features(Rs):
    """Rs: spectra on 400-2400 nm at 1 nm (already smoothed) -> table of R/FD 5-nm bands, 48 indices, REP/Dr/SDr, CR parameters, NDSI_best, RSI_best, WRI"""
    FDs = np.gradient(Rs, axis=1); ns = {'np': np, 'pd': pd, 'R1': Rs, 'FD1': FDs}; exec(IDX_CODE, ns); F = ns['F']
    w5 = np.arange(400, 2401, 5); idx = [np.where((w1 >= w - 2) & (w1 <= w + 2))[0] for w in w5]
    for w, i in zip(w5, idx): F['R%d' % w] = Rs[:, i].mean(1); F['FD%d' % w] = FDs[:, i].mean(1)
    for a, b in C.CR_REGIONS:
        s_ = (w1 >= a) & (w1 <= b); xr = w1[s_]; bd = np.stack([1 - r[s_] / upper_hull(xr, r[s_]) for r in Rs]); k = bd.argmax(1)
        F['CR_MBD_%d_%d' % (a, b)] = bd.max(1); F['CR_lam_%d_%d' % (a, b)] = xr[k]; F['CR_A_%d_%d' % (a, b)] = bd.sum(1)
    gi = lambda lam: Rs[:, int(lam - 400)]; na, nb = SEL['ndsi'][:2]; ra, rb_ = SEL['rsi'][:2]; wr = SEL['wri']
    F['NDSI_best'] = (gi(na) - gi(nb)) / (gi(na) + gi(nb)); F['RSI_best'] = gi(ra) / gi(rb_)
    F['WRI'] = (gi(wr['l1']) - gi(wr['l2'])) / (gi(wr['l1']) + gi(wr['l2'])) + wr['w'] * gi(wr['l3']); return F
BANDS_OF = {}
for line in IDX_CODE.split(';'):
    m = re.search(r"I\['([^']+)'\]\s*=\s*(.*)", line)
    if m: BANDS_OF[m.group(1)] = [int(x) for x in re.findall(r'(?<![\d.])(\d{3,4})(?![\d.])', m.group(2)) if 400 <= int(x) <= 2400]
BANDS_OF.update({'REP': [680, 760], 'Dr': [680, 760], 'SDr': [680, 760], 'NDSI_best': SEL['ndsi'][:2], 'RSI_best': SEL['rsi'][:2], 'WRI': [SEL['wri']['l1'], SEL['wri']['l2']] + ([SEL['wri']['l3']] if SEL['wri']['w'] else [])})
def in_gap(w, pad=7): return any(a - pad <= w <= b + pad for a, b in gaps)
def usable(name):
    m = re.match(r'(R|FD)(\d+)$', name)
    if m: return not in_gap(int(m.group(2)))
    m = re.match(r'CR_\w+?_(\d+)_(\d+)$', name)
    if m: a, b = int(m.group(1)), int(m.group(2)); return not any(a <= gb + 7 and b >= ga - 7 for ga, gb in gaps)
    return all(not in_gap(w) for w in BANDS_OF.get(name, [99999]))
def to_1nm(spec, w):
    """camera-band spectra -> 1-nm grid 400-2400 (linear) -> Savitzky-Golay (11, 2) as in L3"""
    S1 = np.stack([np.interp(w1, w, s) for s in spec]); return savgol_filter(S1, C.SG_W, C.SG_O, axis=1)
FU = features(to_1nm(U, wu))
# ---- K6 leaf indices on the UAV spectra
cand = ['WRI', 'NDSI_best', 'RSI_best'] + [v for t in 'ABC' for v in SEL['VI'][t]]; cand = list(dict.fromkeys(cand)); y = (DI > 0).astype(int); rows = []
FLp = features(LEAF)
for f in cand:
    ok = usable(f); v = FU[f].values
    if not ok or np.nanstd(v) == 0: rows.append(dict(feature=f, usable_on_UAV=bool(ok and np.nanstd(v) > 0))); continue
    sgn = 1 if np.corrcoef(v[~test], y[~test])[0, 1] > 0 else -1; best = (-1, None)
    for t in np.unique(v[~test]):
        pr = (sgn * v[~test] >= sgn * t).astype(int); j = pr[y[~test] == 1].mean() + 1 - pr[y[~test] == 0].mean() - 1
        if j > best[0]: best = (j, t)
    pt = (sgn * v[test] >= sgn * best[1]).astype(int); sens = pt[y[test] == 1].mean(); spec = 1 - pt[y[test] == 0].mean()
    rows.append(dict(feature=f, usable_on_UAV=True, r_UAV_vs_DI_train33=np.corrcoef(v[~test], DI[~test])[0, 1], r_UAV_vs_DI_test15=np.corrcoef(v[test], DI[test])[0, 1],
                     r_leaf_vs_DI_all48=np.corrcoef(FLp[f].values, DI)[0, 1], r_leaf_vs_UAV_index=np.corrcoef(FLp[f].values, v)[0, 1], direction=('higher = diseased' if sgn > 0 else 'lower = diseased'),
                     threshold_train=best[1], test_sensitivity=sens, test_specificity=spec, test_balanced_acc=(sens + spec) / 2))
K6 = pd.DataFrame(rows); K6.to_csv(os.path.join(O, 'K6_transfer.csv'), index=False)
# ---- K7 frozen leaf model (best ML model of Tasks A and C)
trm = (M.split == 'TRAIN').values; RtrS = (R1[trm] @ W.T); FT = features(to_1nm(RtrS, wb)); yA = M.diseased.values[trm]; yC = M.grade.values[trm].astype(float); k7 = []
for task in ('A', 'C'):
    name = BEST['best_ml'][task]; J = joblib.load(os.path.join(O, 'L6_models', '%s_%s.joblib' % (task, name.replace('-', ''))))
    feats = [f for f in J['features'] if usable(f)]; dropped = [f for f in J['features'] if f not in feats]
    est = clone(J['model']).fit(FT[feats].values, yA if task == 'A' else yC); pu = est.predict(FU[feats].values[test])
    if task == 'A':
        yt = y[test]; sens = float(pu[yt == 1].mean()) if (yt == 1).any() else np.nan; spec = float(1 - pu[yt == 0].mean()) if (yt == 0).any() else np.nan
        k7.append(dict(task='A', model=name, features_used=' '.join(feats), features_dropped=' '.join(dropped), test_plots=int(test.sum()), OA=float((pu == yt).mean()), sensitivity=sens, specificity=spec, balanced_acc=np.nanmean([sens, spec])))
    else:
        pu = np.clip(pu, 0, 9); yt = MG[test]; ss = ((pu - yt) ** 2).sum(); st = ((yt - yt.mean()) ** 2).sum()
        k7.append(dict(task='C', model=name, features_used=' '.join(feats), features_dropped=' '.join(dropped), test_plots=int(test.sum()), R2=float(1 - ss / st), RMSE=float(np.sqrt(((pu - yt) ** 2).mean())), r=float(np.corrcoef(pu, yt)[0, 1])))
    for p_, v_ in zip(plots[test], pu): k7.append(dict(task=task + '_pred', model=name, plot=int(p_), prediction=float(v_), observed=(float(y[plots == p_][0]) if task == 'A' else float(MG[plots == p_][0]))))
pd.DataFrame(k7).to_csv(os.path.join(O, 'K7_frozen_model.csv'), index=False)
pl = pd.DataFrame(dict(plot=plots, block=[C.BLOCK(p) for p in plots], split=np.where(test, 'TEST', 'TRAIN'), n_leaves=nleaf, DI=DI, mean_grade=MG)); pl.to_csv(os.path.join(O, 'K1_plots.csv'), index=False)
json.dump(dict(uav_bands=int(len(wu)), uav_gaps=[[float(a), float(b)] for a, b in gaps], bands_compared=int(len(wb)), median_r_leaf_vs_UAV=float(np.median(rb)),
               r_by_region={k: float(np.median(rb[(wb >= a) & (wb < b)])) for k, (a, b) in {'VIS 400-700': (400, 700), 'red edge 700-750': (700, 750), 'NIR 750-1300': (750, 1300), 'SWIR 1300-2400': (1300, 2400)}.items()},
               block_C_plots=int(healthy.sum()), plots_DI_gt_0=int((DI > 0).sum())), open(os.path.join(O, 'K_summary.json'), 'w'), indent=1)
pd.set_option('display.width', 250); print(K6.round(3).to_string(index=False)); print(pd.DataFrame([r for r in k7 if r['task'] in ('A', 'C')]).round(3).to_string(index=False)); print(json.load(open(os.path.join(O, 'K_summary.json'))))
