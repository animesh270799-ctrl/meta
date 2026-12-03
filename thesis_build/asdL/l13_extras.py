"""Extra tables asked for: effective wavelength ranges of the NDSI map, the RSI map and both (Step L5.2); fault tests of the Isolation Forest flags (Step L1)."""
import os, json, numpy as np, pandas as pd
import configL as C
O = C.OUT; S = np.load(os.path.join(O, 'L3_spectra.npz')); w5 = S['w5']; SEL = json.load(open(os.path.join(O, 'L5_selection.json')))
N = np.load(os.path.join(O, 'L5_2_NDSI_R2.npy')); R = np.load(os.path.join(O, 'L5_2_RSI_R2.npy'))
def hits(Mx, thr): h = np.nan_to_num(Mx) >= thr; return h.any(0) | h.any(1), int(h.sum())
def ranges(b):
    if not b.any(): return '—'
    e = w5[b]; br = np.where(np.diff(e) > 5)[0]; st = [e[0]] + list(e[br + 1]); en = list(e[br]) + [e[-1]]
    return ', '.join(('%d' % a) if a == c else '%d–%d' % (a, c) for a, c in zip(st, en))
bN, nN = hits(N, SEL['thresholds']['NDSI']); bR, nR = hits(R, SEL['thresholds']['RSI']); both = bN & bR
pd.DataFrame([dict(Map='NDSI R² map', Rule='top 5%% of pairs (R² ≥ %.3f)' % SEL['thresholds']['NDSI'], Pairs_above_threshold=nN, Bands=int(bN.sum()), Ranges_nm=ranges(bN)),
              dict(Map='RSI R² map', Rule='top 5%% of pairs (R² ≥ %.3f)' % SEL['thresholds']['RSI'], Pairs_above_threshold=nR, Bands=int(bR.sum()), Ranges_nm=ranges(bR)),
              dict(Map='Effective range (in both maps)', Rule='intersection', Pairs_above_threshold=None, Bands=int(both.sum()), Ranges_nm=ranges(both)),
              dict(Map='Only in the NDSI map', Rule='not used', Pairs_above_threshold=None, Bands=int((bN & ~bR).sum()), Ranges_nm=ranges(bN & ~bR)),
              dict(Map='Only in the RSI map', Rule='not used', Pairs_above_threshold=None, Bands=int((bR & ~bN).sum()), Ranges_nm=ranges(bR & ~bN))]).to_csv(os.path.join(O, 'L13_ranges_by_map.csv'), index=False)
X = np.load(os.path.join(O, 'L1_X.npy')); wl = np.load(os.path.join(O, 'L1_wl.npy')); M = pd.read_csv(os.path.join(O, 'L2_meta.csv')); r = lambda w: X[:, int(np.where(wl == w)[0][0])]
ndvi = (r(800) - r(680)) / (r(800) + r(680)); nir = r(800); i = int(np.where(wl == 1000)[0][0]); step = (X[:, i + 1] - X[:, i]) - 0.5 * ((X[:, i] - X[:, i - 1]) + (X[:, i + 2] - X[:, i + 1]))
def maxrun(v):
    d = np.diff(v) == 0; best = cur = 0
    for x in d: cur = cur + 1 if x else 0; best = max(best, cur)
    return best
seg = (wl >= 700) & (wl <= 1000); runs = np.array([maxrun(x) for x in X[:, seg]]); f = M.IF_flag.values == 1
tests = [('Reflectance below 0 anywhere (reference/dark-current error)', X.min(1) < 0), ('Reflectance above 1 anywhere (saturation or wrong reference)', X.max(1) > 1),
         ('Flat run ≥ 5 nm in 700–1000 nm (detector saturation)', runs >= 5), ('Detector-join step larger than 0.02', np.abs(step) > 0.02),
         ('NIR (800 nm) outside 0.2–0.8 (probe not on a leaf)', (nir < 0.2) | (nir > 0.8)), ('NDVI(800, 680) below 0.3 (not a green leaf)', ndvi < 0.3)]
pd.DataFrame([dict(Test=t, Flagged_failing=int((v & f).sum()), Unflagged_failing=int((v & ~f).sum()), Fault='yes' if k < 5 else 'check grade') for k, (t, v) in enumerate(tests)]).to_csv(os.path.join(O, 'L13_if_fault_tests.csv'), index=False)
low = np.where((ndvi < 0.3) & f)[0]
M.loc[low, ['date', 'plot', 'leaf', 'grade', 'stage']].assign(NDVI=ndvi[low].round(2), R680=r(680)[low].round(3), R800=r(800)[low].round(3)).to_csv(os.path.join(O, 'L13_if_low_ndvi.csv'), index=False)
print(pd.read_csv(os.path.join(O, 'L13_ranges_by_map.csv')).to_string(index=False)); print(pd.read_csv(os.path.join(O, 'L13_if_fault_tests.csv')).to_string(index=False))
