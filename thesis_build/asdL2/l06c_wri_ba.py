"""STEP L5.3 (second score of the methodology): balanced accuracy of healthy vs diseased with one threshold for every WRI combination of the search,
on the training leaves (unscaled 5-nm reflectance, same as the |r| search). BA = (sensitivity + specificity)/2 at the best threshold = (1 + max Youden J)/2."""
import os, json, numpy as np, pandas as pd
from sklearn.metrics import roc_curve
import configL as C
M = pd.read_csv(os.path.join(C.OUT, 'L2_meta.csv')); S = np.load(os.path.join(C.OUT, 'L3_spectra.npz')); w5, R5 = S['w5'], S['R5']; tr = (M.split == 'TRAIN').values
yb = M.diseased.values[tr]; R = R5[tr]; b = lambda w: int(np.where(w5 == int(w))[0][0])
def ba(x):
    f, t, _ = roc_curve(yb, x); j1 = (t - f).max(); f, t, _ = roc_curve(yb, -x); j2 = (t - f).max(); return 0.5 * (1 + max(j1, j2))
W = pd.read_csv(os.path.join(C.OUT, 'L5_3_wri_search_all.csv')); out = []
for r in W.itertuples():
    x = (R[:, b(r.l1)] - R[:, b(r.l2)]) / (R[:, b(r.l1)] + R[:, b(r.l2)]) + (0 if r.w == 0 else r.w * R[:, b(r.l3)])
    rr = np.corrcoef(x, M.grade.values[tr])[0, 1]; assert abs(rr - r.r) < 1e-6, (r, rr)
    out.append(ba(x))
W['balanced_acc'] = out; W.to_csv(os.path.join(C.OUT, 'L5_3_wri_search_ba.csv'), index=False)
ALL = pd.read_csv(os.path.join(C.OUT, 'L5_all_features.csv'))
res = dict(best_r=W.sort_values('abs_r', ascending=False).iloc[0].to_dict(), best_ba=W.sort_values('balanced_acc', ascending=False).iloc[0].to_dict(),
           ba_of_indices={k: float(ba(ALL[k].values[tr])) for k in ('NDSI_best', 'RSI_best', 'WRI')})
json.dump(res, open(os.path.join(C.OUT, 'L5_3_wri_ba.json'), 'w'), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
