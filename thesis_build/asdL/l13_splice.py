"""Splice (detector-join) correction of the ASD leaf spectra and its effect on the Part L results.
ASD FieldSpec: VNIR silicon array 350-1000 nm, SWIR1 InGaAs 1001-1800 nm, SWIR2 1801-2500 nm. A radiometric step at a join is measured as the
excess jump: (R[J+1] - R[J]) - local slope, local slope = mean of the 1-nm differences just below and just above the join (Hueni and Bialek, 2017).
Method 1 (additive offset): the SWIR segment above each join is shifted by the excess jump of that spectrum (offset approach; cf. prospectr spliceCorrection, which fits the edge bands linearly).
Method 2 (parabolic, Beal and Eamon; the ASD ViewSpec Pro splice correction, SWIR1 as the stable reference): the VNIR end is multiplied by a factor that rises
quadratically from 1 at 750 nm to the value that removes the 1000-nm step (the VNIR detector causes the step); the 1800-nm join is shifted additively.
Writes out/L13_splice_*.csv and the method-2 (parabolic, ASD ViewSpec Pro type, SWIR1 as reference) corrected spectra to out_splice/ for re-running L3-L9."""
import os, shutil, json, numpy as np, pandas as pd
import configL as C
O = C.OUT; X = np.load(os.path.join(O, 'L1_X.npy')); wl = np.load(os.path.join(O, 'L1_wl.npy')); M = pd.read_csv(os.path.join(O, 'L2_meta.csv'))
def excess(Xm, J):
    i = int(np.where(wl == J)[0][0]); step = Xm[:, i + 1] - Xm[:, i]; slope = 0.5 * ((Xm[:, i] - Xm[:, i - 1]) + (Xm[:, i + 2] - Xm[:, i + 1])); return step - slope, i
def additive(Xm):
    Y = Xm.copy()
    for J in (1000, 1800):
        e, i = excess(Y, J); Y[:, i + 1:] -= e[:, None]
    return Y
def parabolic(Xm, base=750):
    Y = Xm.copy(); e, i = excess(Y, 1000); target = Y[:, i] + e                     # value the VNIR end must reach so that the jump equals the local slope
    k = target / Y[:, i]; seg = (wl >= base) & (wl <= 1000); t = ((wl[seg] - base) / (1000 - base)) ** 2
    Y[:, seg] *= 1 + (k[:, None] - 1) * t[None, :]
    e2, i2 = excess(Y, 1800); Y[:, i2 + 1:] -= e2[:, None]; return Y
A, P = additive(X), parabolic(X); rows = []
for nm, Y in (('before (uncorrected)', X), ('method 1: additive (SWIR shifted)', A), ('method 2: parabolic VNIR end', P)):
    for J in (1000, 1800):
        e, _ = excess(Y, J); rows.append(dict(spectra=nm, join='%d/%d nm' % (J, J + 1), median_excess=float(np.median(e)), q25=float(np.percentile(e, 25)), q75=float(np.percentile(e, 75)), max_abs=float(np.abs(e).max())))
S = pd.DataFrame(rows); S.to_csv(os.path.join(O, 'L13_splice_steps.csv'), index=False)
j = (wl >= 985) & (wl <= 1015); pd.DataFrame({'Wavelength (nm)': wl[j], 'Before': X[:, j].mean(0), 'Additive': A[:, j].mean(0), 'Parabolic': P[:, j].mean(0)}).to_csv(os.path.join(O, 'L13_splice_mean.csv'), index=False)
SO = os.path.join(C.BASE, 'out_splice'); os.makedirs(SO, exist_ok=True)
np.save(os.path.join(SO, 'L1_X.npy'), P); np.save(os.path.join(SO, 'L1_wl.npy'), wl)
for f in os.listdir(O):
    if f.startswith(('L1_', 'L2_')) and f.endswith(('.csv', '.json')): shutil.copy(os.path.join(O, f), SO)
print(S.round(5).to_string(index=False))
