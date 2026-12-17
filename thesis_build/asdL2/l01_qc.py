"""STEP L1/L1.1 (v2) - leaf table and data checks. Read the four ASD exports (one column = one leaf spectrum, 350-2500 nm, 7 header rows),
join the plot plan, keep L3/L5/LL, remove exact duplicates, parabolic splice correction of the detector joins (Beal and Eamon; Hueni and Bialek 2017), range check."""
import os, json, openpyxl, numpy as np, pandas as pd
import configL as C
meta, spec, wl = [], [], None
for date, fn in C.RAW_FILES.items():
    rows = list(openpyxl.load_workbook(C.UP + fn, read_only=True).worksheets[0].iter_rows(values_only=True))
    hdr, body = rows[:7], rows[7:]; w = np.array([r[0] for r in body], float); wl = w if wl is None else wl; assert np.array_equal(w, wl)
    for j in range(1, len(hdr[0])):
        name = hdr[0][j]
        if not (isinstance(name, str) and name.lower().endswith('.sco')): continue
        meta.append(dict(date=date, file_col=name, plot=int(hdr[1][j]), variety=str(hdr[2][j]).strip(), stage=str(hdr[3][j]).strip(), status=str(hdr[4][j]).strip(), leaf=str(hdr[5][j]).strip(), score=hdr[6][j]))
        spec.append([r[j] for r in body])
M = pd.DataFrame(meta); X = np.array(spec, float); chk = []; flow = [('Spectra read from the four files', len(M))]
chk.append(('L1.1', 'Spectra read', '4 files; 350-2500 nm; 2151 bands', '%d spectra; %d bands; %g-%g nm' % (len(M), X.shape[1], wl[0], wl[-1]), len(M) > 0 and X.shape[1] == 2151))
chk.append(('L1.2', 'Missing values', '0', str(int(np.isnan(X).sum())), not np.isnan(X).any()))
M['block'] = M['plot'].map(C.BLOCK); M['timing'] = M['plot'].map(lambda p: C.LAYOUT[p][:2]); bad = M['plot'].map(lambda p: C.LAYOUT[p][2:]) != M.variety
chk.append(('L1.3', 'Variety agrees with the plot plan', 'all leaves', '%d disagreements' % bad.sum(), not bad.any()))
drop = ~M.leaf.isin(C.LEAVES); flow.append(('Leaf position other than L3, L5, LL removed', int(drop.sum())))
chk.append(('L1.4', 'Leaf positions', 'L3, L5, LL only', 'removed %d (%s)' % (drop.sum(), M.loc[drop, 'leaf'].value_counts().to_dict()), True))
M, X = M[~drop].reset_index(drop=True), X[~drop.values]
_, inv = np.unique(X.round(6), axis=0, return_inverse=True); dup = pd.Series(inv.ravel()).duplicated().values
flow.append(('Exact duplicate spectra removed', int(dup.sum())))
M.loc[dup, ['date', 'plot', 'leaf', 'file_col']].to_csv(os.path.join(C.OUT, 'L1_duplicates_removed.csv'), index=False)
chk.append(('L1.5', 'Exact duplicate spectra', 'none', '%d removed (dates %s; plots %s)' % (dup.sum(), sorted(M.loc[dup, 'date'].unique()), sorted(M.loc[dup, 'plot'].unique().tolist())), True))
M, X = M[~dup].reset_index(drop=True), X[~dup]
# ---- Step L1.1 detector joins: excess step before and after the parabolic splice correction (Beal and Eamon, equations as in Hueni and Bialek 2017)
def excess(X, j):
    i = int(np.where(wl == j)[0][0]); return (X[:, i + 1] - X[:, i]) - 0.5 * ((X[:, i] - X[:, i - 1]) + (X[:, i + 2] - X[:, i + 1]))
e0_1000, e0_1800 = excess(X, 1000), excess(X, 1800)
i1000, i1001, i1800, i1801 = [int(np.where(wl == w)[0][0]) for w in (1000, 1001, 1800, 1801)]
L1000, L1001, L1800, L1801 = X[:, i1000].copy(), X[:, i1001].copy(), X[:, i1800].copy(), X[:, i1801].copy()
v = (wl >= 725) & (wl <= 1000); s2 = (wl >= 1801) & (wl <= 1950)
cV = (wl[v][None, :] - 725) ** 2 * ((L1001 - L1000) / (L1000 * (1000 - 725) ** 2))[:, None] + 1          # VNIR end scaled to SWIR1 (factor 1 at 725 nm, R1001/R1000 at 1000 nm)
cS = (wl[s2][None, :] - 1950) ** 2 * ((L1800 - L1801) / (L1801 * (1800 - 1950) ** 2))[:, None] + 1      # SWIR2 start scaled to SWIR1 (factor 1 at 1950 nm)
X[:, v] = X[:, v] * cV; X[:, s2] = X[:, s2] * cS
e1_1000, e1_1800 = excess(X, 1000), excess(X, 1800)
SP = pd.DataFrame(dict(date=M.date, plot=M['plot'], leaf=M.leaf, step_raw_1000=X[:, i1001] * 0 + (L1001 - L1000), excess_before_1000=e0_1000, excess_after_1000=e1_1000,
                       step_raw_1800=L1801 - L1800, excess_before_1800=e0_1800, excess_after_1800=e1_1800, factor_at_1000=L1001 / L1000, factor_at_1801=cS[:, 0]))
SP.to_csv(os.path.join(C.OUT, 'L1_splice_per_leaf.csv'), index=False)
SS = SP.groupby('date')[['excess_before_1000', 'excess_after_1000', 'excess_before_1800', 'excess_after_1800']].median()
SS.loc['all'] = SP[['excess_before_1000', 'excess_after_1000', 'excess_before_1800', 'excess_after_1800']].median(); SS.to_csv(os.path.join(C.OUT, 'L1_splice_summary.csv'))
remove_1000 = abs(SS.loc['all', 'excess_after_1000']) > C.SPLICE_THR; remove_1800 = abs(SS.loc['all', 'excess_after_1800']) > C.SPLICE_THR
chk.append(('L1.6', 'Detector joins: parabolic splice correction (VNIR 725-1000 nm and SWIR2 1801-1950 nm scaled to SWIR1)', 'median excess step after correction <= %.0e' % C.SPLICE_THR,
            'median excess step 1000/1001 nm: %.4f before, %.5f after; 1800/1801 nm: %.4f before, %.5f after -> %s' % (SS.loc['all', 'excess_before_1000'], SS.loc['all', 'excess_after_1000'],
            SS.loc['all', 'excess_before_1800'], SS.loc['all', 'excess_after_1800'], 'no band removed' if not (remove_1000 or remove_1800) else 'join band removed (fallback)'), not (remove_1000 or remove_1800)))
assert not (remove_1000 or remove_1800), 'residual step remains after the parabolic correction - apply the 990-1010 nm fallback'
M['grade'] = M.score.astype(int); assert set(M.grade) <= set(C.GRADES)
chk.append(('L1.7', 'Grades', '0, 1, 3, 5, 7, 9', str(sorted(M.grade.unique())), set(M.grade) <= set(C.GRADES)))
chk.append(('L1.8', 'Plots on every date', '48', str(M.groupby('date')['plot'].nunique().to_dict()), (M.groupby('date')['plot'].nunique() == 48).all()))
sel = (wl >= 400) & (wl <= 2400); faulty = (X[:, sel].min(1) < 0) | (X[:, sel].max(1) > 1)
chk.append(('L1.9', 'Reflectance range 400-2400 nm', 'all values between 0 and 1', '%d spectra outside 0-1 removed' % faulty.sum(), True))
flow.append(('Spectra with reflectance outside 0-1 removed', int(faulty.sum())))
M, X = M[~faulty].reset_index(drop=True), X[~faulty]
M['diseased'] = (M.grade > 0).astype(int); M['unsprayed'] = (M.block != 'C').astype(int); M['sowing'] = M.timing.map(C.SOWING)
M['DAS'] = (pd.to_datetime(M.date) - pd.to_datetime(M.sowing)).dt.days; M['stage_code'] = M.stage.map(C.STAGE_CODE); assert M.stage_code.notna().all()
chk.append(('L1.10', 'Readings per leaf', '2 readings averaged (methodology)', 'one spectrum per leaf in the files (instrument average) - averaging not applicable', True))
chk.append(('L1.11', 'Healthy-block leaves with grade > 0', 'expected few', str(int(((M.block == 'C') & (M.grade > 0)).sum())), True))
flow.append(('Leaves in the final leaf table', len(M)))
np.save(os.path.join(C.OUT, 'L1_X.npy'), X); np.save(os.path.join(C.OUT, 'L1_wl.npy'), wl); M.to_csv(os.path.join(C.OUT, 'L1_meta.csv'), index=False)
pd.DataFrame(chk, columns=['code', 'check', 'expected', 'result', 'pass']).to_csv(os.path.join(C.OUT, 'L1_checks.csv'), index=False)
pd.DataFrame(flow, columns=['step', 'n']).to_csv(os.path.join(C.OUT, 'L1_flow.csv'), index=False)
for c in chk: print('CHECK', c)
print(M.groupby(['date', 'leaf']).size().unstack(fill_value=0)); print(M.grade.value_counts().sort_index().to_dict())
