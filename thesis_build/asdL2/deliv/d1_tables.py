"""Collect every step output of Part L into tidy tables (one source for the Excel workbook, the PPT charts and the Word figures).
Writes deliv/tables.pkl (dict of DataFrames) and deliv/facts.json (numbers quoted in the text)."""
import os, sys, ast, json, glob, pickle, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import configL as C
O = C.OUT; T = {}; F = {}
rd = lambda f, **k: pd.read_csv(os.path.join(O, f), **k)
M = rd('L2_meta.csv'); GR = C.GRADES; DATES = sorted(M.date.unique()); DLAB = {d: pd.Timestamp(d).strftime('%d %b') for d in DATES}
S = np.load(os.path.join(O, 'L3_spectra.npz')); SEL = json.load(open(os.path.join(O, 'L5_selection.json')))
# ---------------- L1
T['l1_flow'] = rd('L1_flow.csv').rename(columns={'step': 'Stage', 'n': 'Spectra'})
ck = rd('L1_checks.csv'); ck['result'] = ck['result'].str.replace(r'np\.int64\((\d+)\)', r'\1', regex=True); ck['pass'] = ck['pass'].map({True: 'PASS', False: 'CHECK'})
T['l1_checks'] = ck.rename(columns={'code': 'Code', 'check': 'Check', 'expected': 'Expected', 'result': 'Result', 'pass': 'Status'})
def ctab(col, order=None, lab=None):
    t = pd.crosstab(M.grade, M[col]).reindex(index=GR, fill_value=0); t = t[order] if order else t
    if lab: t.columns = [lab(c) for c in t.columns]
    t.index = ['Grade %d' % g for g in GR]; t.index.name = 'Grade'; return t.reset_index()
T['l1_grade_date'] = ctab('date', DATES, lambda d: DLAB[d] + ' 2026'); T['l1_grade_leaf'] = ctab('leaf', C.LEAVES); T['l1_grade_stage'] = ctab('stage', ['Vegetative', 'Flowering', 'Pod formation'])
T['l1_grade_variety'] = ctab('variety', ['V1', 'V2', 'V3']); T['l1_grade_sowing'] = ctab('timing', ['D1', 'D2', 'D3', 'D4'], lambda t: '%s (%s)' % (t, pd.Timestamp(C.SOWING[t]).strftime('%d %b')))
dd = rd('L1_duplicates_removed.csv'); T['l1_dups'] = dd
leaf = M[['date', 'file_col', 'plot', 'block', 'variety', 'timing', 'sowing', 'DAS', 'stage', 'stage_code', 'leaf', 'score', 'grade', 'diseased', 'unsprayed', 'split', 'nn_part', 'inner_fold']].copy()
leaf.insert(0, 'leaf_id', np.arange(len(leaf))); T['leaf_table'] = leaf
fl = rd('L1_flow.csv'); F['n_read'], F['n_L4'], F['n_dup'], F['n_range'], F['n_final'] = [int(x) for x in fl.n.values]
F['grade_counts'] = {int(g): int((M.grade == g).sum()) for g in GR}
# ---------------- L1.1 splice correction (raw spectrum rebuilt exactly from the corrected one and the recorded raw steps)
SPL = rd('L1_splice_per_leaf.csv'); assert len(SPL) == len(M) and (SPL.date.values == M.date.values).all() and (SPL['plot'].values == M['plot'].values).all() and (SPL.leaf.values == M.leaf.values).all()
Xc = np.load(os.path.join(O, 'L1_X.npy')); wl = np.load(os.path.join(O, 'L1_wl.npy')); ix = lambda w: int(np.where(wl == w)[0][0])
L1001 = Xc[:, ix(1001)]; L1000 = L1001 - SPL.step_raw_1000.values; L1800 = Xc[:, ix(1800)]; L1801 = L1800 + SPL.step_raw_1800.values
v = (wl >= 725) & (wl <= 1000); s2 = (wl >= 1801) & (wl <= 1950)
cV = (wl[v][None, :] - 725) ** 2 * ((L1001 - L1000) / (L1000 * 275 ** 2))[:, None] + 1; cS = (wl[s2][None, :] - 1950) ** 2 * ((L1800 - L1801) / (L1801 * 150 ** 2))[:, None] + 1
Xr = Xc.copy(); Xr[:, v] = Xc[:, v] / cV; Xr[:, s2] = Xc[:, s2] / cS
assert np.allclose(Xr[:, ix(1000)], L1000, atol=1e-9) and np.allclose(Xc[:, ix(1000)], L1001, atol=1e-9)
def excess(A, j): i = ix(j); return (A[:, i + 1] - A[:, i]) - 0.5 * ((A[:, i] - A[:, i - 1]) + (A[:, i + 2] - A[:, i + 1]))
assert np.allclose(excess(Xr, 1000), SPL.excess_before_1000, atol=1e-9) and np.allclose(excess(Xc, 1000), SPL.excess_after_1000, atol=1e-9)
F['splice'] = {k: float(v_) for k, v_ in rd('L1_splice_summary.csv', index_col=0).loc['all'].items()}; F['splice_thr'] = C.SPLICE_THR
ss = rd('L1_splice_summary.csv'); ss['date'] = ss.date.map(lambda d: DLAB[d] + ' 2026' if d in DLAB else 'All leaves'); T['l11_summary'] = ss.rename(columns={'date': 'Date', 'excess_before_1000': 'Excess step 1000/1001 nm, before', 'excess_after_1000': 'Excess step 1000/1001 nm, after', 'excess_before_1800': 'Excess step 1800/1801 nm, before', 'excess_after_1800': 'Excess step 1800/1801 nm, after'})
pl_ = pd.concat([leaf[['leaf_id', 'date', 'plot', 'leaf', 'grade']], SPL[['step_raw_1000', 'excess_before_1000', 'excess_after_1000', 'factor_at_1000', 'step_raw_1800', 'excess_before_1800', 'excess_after_1800', 'factor_at_1801']]], axis=1); T['l11_per_leaf'] = pl_
T['l11_by_grade'] = pd.DataFrame([dict(Grade='Grade %d' % g, Leaves=int((M.grade == g).sum()), **{'Median excess 1000 nm, before': SPL.excess_before_1000[M.grade.values == g].median(), 'Median excess 1000 nm, after': SPL.excess_after_1000[M.grade.values == g].median(),
                                     'Median excess 1800 nm, before': SPL.excess_before_1800[M.grade.values == g].median(), 'Median excess 1800 nm, after': SPL.excess_after_1800[M.grade.values == g].median()}) for g in GR])
iex = int(np.argmin(np.abs(SPL.excess_before_1000.values - SPL.excess_before_1000.median()) + 10 * (M.grade.values != 5))); F['l11_leaf'] = dict(leaf_id=iex, date=M.date[iex], plot=int(M['plot'][iex]), leaf=M.leaf[iex], grade=int(M.grade[iex]))
j = (wl >= 960) & (wl <= 1040); T['l11_mean'] = pd.DataFrame({'Wavelength (nm)': wl[j], 'Before correction (mean of all leaves)': Xr[:, j].mean(0), 'After correction (mean of all leaves)': Xc[:, j].mean(0)})
j = (wl >= 1760) & (wl <= 1840); T['l11_mean18'] = pd.DataFrame({'Wavelength (nm)': wl[j], 'Before correction (mean of all leaves)': Xr[:, j].mean(0), 'After correction (mean of all leaves)': Xc[:, j].mean(0)})
j = (wl >= 940) & (wl <= 1060); T['l11_leaf'] = pd.DataFrame({'Wavelength (nm)': wl[j], 'Before correction': Xr[iex, j], 'After correction': Xc[iex, j]})
cf = np.ones((len(wl),)); cf[v] = cV[iex]; cf[s2] = cS[iex]; j = (wl >= 700) & (wl <= 2000); T['l11_factor'] = pd.DataFrame({'Wavelength (nm)': wl[j][::5], 'Correction factor c(λ)': cf[j][::5]})
T['l11_demo_v'] = pd.DataFrame({'wl': wl[(wl >= 720) & (wl <= 1005)], 'raw': Xr[iex, (wl >= 720) & (wl <= 1005)], 'corrected': Xc[iex, (wl >= 720) & (wl <= 1005)]})
T['l11_demo_s'] = pd.DataFrame({'wl': wl[(wl >= 1795) & (wl <= 1955)], 'raw': Xr[iex, (wl >= 1795) & (wl <= 1955)], 'corrected': Xc[iex, (wl >= 1795) & (wl <= 1955)]})
bins = np.arange(-0.005, 0.0021, 0.0005); h0, _ = np.histogram(SPL.excess_before_1000.clip(bins[0], bins[-1] - 1e-9), bins); h1, _ = np.histogram(SPL.excess_after_1000.clip(bins[0], bins[-1] - 1e-9), bins)
T['l11_hist'] = pd.DataFrame({'Excess step (bin centre)': ['%.4f' % ((a + b) / 2) for a, b in zip(bins[:-1], bins[1:])], 'Before correction': h0, 'After correction': h1})
# ---------------- L2
sc = rd('L2_split_counts.csv'); T['l2_counts'] = sc
pl = M.groupby('plot').agg(block=('block', 'first'), variety=('variety', 'first'), sowing=('timing', 'first'), split=('split', 'first'), network_part=('nn_part', 'first'),
                          inner_fold=('inner_fold', 'first'), leaves=('grade', 'size'), mean_grade=('grade', 'mean'), diseased_leaves=('diseased', 'sum')).reset_index()
pl['inner_fold'] = pl.inner_fold.where(pl.split == 'TRAIN', '—'); T['l2_plots'] = pl
F['n_train'], F['n_test'] = int((M.split == 'TRAIN').sum()), int((M.split == 'TEST').sum()); F['n_fit'], F['n_val'] = int((M.nn_part == 'fit').sum()), int((M.nn_part == 'validation').sum())
F['fold_sizes'] = [int((M.inner_fold == k).sum()) for k in (1, 2, 3)]
# ---------------- L3
X = Xc; w1, R1, FD1 = S['w1'], S['R1'], S['FD1']
i9 = int(np.where(M.grade.values == 9)[0][0]); i0 = int(np.where(M.grade.values == 0)[0][0]); w5i = np.arange(0, len(w1), 5)
k1 = np.searchsorted(wl, w1[w5i])
T['l3_example'] = pd.DataFrame({'Wavelength (nm)': w1[w5i], 'Before smoothing, grade-0 leaf': X[i0, k1], 'Smoothed, grade-0 leaf': R1[i0, w5i], 'Before smoothing, grade-9 leaf': X[i9, k1], 'Smoothed, grade-9 leaf': R1[i9, w5i],
                                'First derivative, grade-0 leaf': FD1[i0, w5i], 'First derivative, grade-9 leaf': FD1[i9, w5i]})
F['l3_example_leaves'] = [int(i0), int(i9)]
T['l3_summary'] = rd('L3_summary.csv')
# ---------------- L4
src = open('/home/user/meta/thesis_build/method3/mf3_end.py').read(); tree = ast.parse(src); defs = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ('H', 'H2T'): defs[node.targets[0].id] = ast.literal_eval(node.value)
rows, grp = [], ''
for r in defs['H'][1:] + defs['H2T'][1:-1]:
    grp = r[0] or grp; names = [n.strip() for n in r[1].split(';')]; forms = [f.strip() for f in r[2].split(';')]
    for n, f in zip(names, forms if len(forms) == len(names) else [r[2]] * len(names)):
        ref = r[3].replace('Ramalingam et al. 2026', 'Selvaprakash et al. 2026')
        if n.startswith('RBI_{R}'): f = '(R_{1068} − R_{1560})/(R_{1068} + R_{1560})'
        rows.append(dict(Group=grp.split(' (')[0], Index=n.replace('HI (healthy index)', 'HI').replace('Moisture stress index (MSI)', 'MSI').replace('RBI_{M}', 'RBI_M').replace('RBI_{R}', 'RBI_R').replace('D_{r}', 'Dr').replace('SD_{r}', 'SDr'),
                         Formula=f.replace('^{2}', '²').replace('_{', '').replace('}', ''), Reference=ref))
L4D = pd.DataFrame(rows); idx = pd.read_csv(os.path.join(O, 'L4_indices.csv')); CRC = [c for c in idx.columns if c.startswith('CR_')]
assert set(L4D.Index) == set(idx.columns) - set(CRC), set(idx.columns) ^ set(L4D.Index); assert len(L4D) == 51 and len(CRC) == 21
ir = rd('L5_1_index_r.csv', index_col=0); L4D['r with grade (all leaves)'] = L4D.Index.map(ir.r_with_grade); T['l4_defs'] = L4D
T['l4_values'] = pd.concat([leaf[['leaf_id', 'date', 'plot', 'leaf', 'grade', 'split']], idx.round(7)], axis=1)
# red-edge formula data: first derivative 680-760 nm at 1 nm of every leaf (REP, Dr, SDr recomputed in Excel)
jre = (w1 >= 680) & (w1 <= 760); FDre = FD1[:, jre].astype(float).round(10); wre = w1[jre]
rep_x = wre[FDre.argmax(1)].astype(float); assert (rep_x == idx.REP.values).all(), 'REP from the rounded derivative differs'
assert np.allclose(FDre.max(1), idx.Dr.values, atol=2e-8) and np.allclose(FDre.sum(1), idx.SDr.values, atol=2e-6)
T['l4_fdre'] = pd.DataFrame(FDre, columns=['FD%d' % w for w in wre]); F['rededge_wl'] = [int(wre[0]), int(wre[-1])]
REP = pd.concat([M[['grade']], idx[['REP', 'Dr', 'SDr']]], axis=1).groupby('grade').agg(['mean', 'std'])
T['l4_re_grade'] = pd.DataFrame({'Grade': ['Grade %d' % g for g in GR], 'Leaves': [int((M.grade == g).sum()) for g in GR], 'REP mean (nm)': REP[('REP', 'mean')].values, 'REP SD (nm)': REP[('REP', 'std')].values,
                                 'Dr mean (×10⁻³ nm⁻¹)': REP[('Dr', 'mean')].values * 1000, 'Dr SD (×10⁻³ nm⁻¹)': REP[('Dr', 'std')].values * 1000, 'SDr mean': REP[('SDr', 'mean')].values, 'SDr SD': REP[('SDr', 'std')].values})
# ---------------- L4.1 continuum removal
CZ = np.load(os.path.join(O, 'L4_continuum.npz')); CR1 = CZ['CR1']; CR5 = CZ['CR5']
names = {(400, 560): 'chlorophyll / carotenoid (blue–green)', (561, 750): 'chlorophyll (red)', (930, 1100): 'water (970 nm)', (1110, 1350): 'water (1200 nm)', (1350, 1800): 'leaf water (1450 nm)', (1800, 2100): 'water, cellulose (1940 nm)', (2100, 2400): 'cellulose, lignin, protein (2100, 2300 nm)'}
rws = []
for a_, b_ in C.CR_REGIONS:
    for par, lab, fml in (('MBD', 'maximum band depth', 'max over the region of BD(λ) = 1 − R(λ)/Rc(λ)'), ('lam', 'wavelength of the maximum band depth (nm)', 'λ where BD is largest'), ('A', 'absorption area', 'Σ BD(λ) × 1 nm over the region')):
        c = 'CR_%s_%d_%d' % (par, a_, b_); rws.append(dict(Feature=c, Region='%d–%d nm' % (a_, b_), Absorber=names[(a_, b_)], Parameter=lab, Formula=fml, Reference='Kokaly and Clark 1999; Shukla et al. 2023',
                                                         **{'r with grade (all leaves)': float(np.corrcoef(idx[c], M.grade)[0, 1])}, **{'Mean grade %d' % g: float(idx.loc[M.grade.values == g, c].mean()) for g in GR}))
T['l41_defs'] = pd.DataFrame(rws)
w5 = S['w5']; T['l41_cr_mean'] = pd.DataFrame({'Wavelength (nm)': w5, **{'Grade %d' % g: CR5[M.grade.values == g].mean(0) for g in GR}})
icr = i0; hull = R1[icr].astype(float) / CR1[icr].astype(float)
T['l41_leaf'] = pd.DataFrame({'Wavelength (nm)': w1[::5], 'Reflectance R(λ)': R1[icr, ::5], 'Continuum Rc(λ) (upper convex hull)': hull[::5], 'Continuum-removed CR(λ)': CR1[icr, ::5]})
F['l41_leaf'] = dict(leaf_id=int(icr), grade=int(M.grade[icr]), date=M.date[icr], plot=int(M['plot'][icr]), leaf=M.leaf[icr])
def uh_vertices(x, y):
    hx, hy = [], []
    for xi, yi in zip(x, y):
        while len(hx) >= 2 and (hx[-1] - hx[-2]) * (yi - hy[-2]) - (hy[-1] - hy[-2]) * (xi - hx[-2]) >= 0: hx.pop(); hy.pop()
        hx.append(xi); hy.append(yi)
    return np.array(hx), np.array(hy)
DEMO = {}
for a_, b_ in ((561, 750), (1350, 1800)):
    ss_ = (w1 >= a_) & (w1 <= b_); xr = w1[ss_].astype(float); yr = R1[icr, ss_].astype(float); hx, hy = uh_vertices(xr, yr); rc = np.interp(xr, hx, hy); bd = 1 - yr / rc
    seg = np.searchsorted(hx, xr, side='right') - 1; seg = np.clip(seg, 0, len(hx) - 2)
    DEMO[(a_, b_)] = dict(table=pd.DataFrame({'wl': xr, 'R': yr, 'a': hx[seg], 'b': hx[seg + 1], 'Rc': rc, 'BD': bd}), vertices=pd.DataFrame({'Hull vertex λ (nm)': hx, 'R at vertex': hy}),
                          py=dict(MBD=float(idx.loc[icr, 'CR_MBD_%d_%d' % (a_, b_)]), lam=float(idx.loc[icr, 'CR_lam_%d_%d' % (a_, b_)]), A=float(idx.loc[icr, 'CR_A_%d_%d' % (a_, b_)])))
    assert abs(bd.max() - DEMO[(a_, b_)]['py']['MBD']) < 1e-5 and xr[bd.argmax()] == DEMO[(a_, b_)]['py']['lam'] and abs(bd.sum() - DEMO[(a_, b_)]['py']['A']) < 1e-3
    T['l41_region_%d' % a_] = pd.DataFrame({'Wavelength (nm)': xr, 'Reflectance R(λ)': yr, 'Continuum Rc(λ)': rc, 'Band depth BD(λ) = 1 − R/Rc': bd})
pickle.dump(DEMO, open(os.path.join(HERE, 'cr_demo.pkl'), 'wb'))
mb = pd.DataFrame([dict(Region='%d–%d' % (a_, b_), **{'Grade %d' % g: float(idx.loc[M.grade.values == g, 'CR_MBD_%d_%d' % (a_, b_)].mean()) for g in GR}) for a_, b_ in C.CR_REGIONS]); T['l41_mbd_grade'] = mb
# ---------------- L5.1
sp = rd('L5_1_spectra_by_grade.csv'); T['l51_spectra'] = sp
T['l51_index_r'] = ir.reset_index().rename(columns={'index': 'Index', 'r_with_grade': 'r', 'abs_r': '|r|'}).merge(pd.concat([L4D[['Index', 'Group', 'Reference']], pd.DataFrame({'Index': CRC, 'Group': 'Continuum removal', 'Reference': 'Kokaly and Clark 1999; Shukla et al. 2023'})]), on='Index', how='left'); assert T['l51_index_r'].Group.notna().all()
im = rd('L5_1_index_means_by_grade.csv', index_col=0); T['l51_index_means'] = im.reset_index().rename(columns={'index': 'Index'})
re_ = pd.concat([M[['grade']], idx[['REP', 'Dr', 'SDr']]], axis=1).groupby('grade').agg(['mean', 'std'])
T['l51_rededge'] = pd.DataFrame({'Grade': ['Grade %d' % g for g in GR], 'REP mean (nm)': re_[('REP', 'mean')].values, 'REP SD (nm)': re_[('REP', 'std')].values,
                                 'Dr mean (×10⁻³ nm⁻¹)': re_[('Dr', 'mean')].values * 1000, 'Dr SD (×10⁻³ nm⁻¹)': re_[('Dr', 'std')].values * 1000, 'SDr mean': re_[('SDr', 'mean')].values, 'Leaves': [int((M.grade == g).sum()) for g in GR]})
F['rededge'] = dict(rep=[float(x) for x in re_[('REP', 'mean')].values], dr=[float(x) * 1000 for x in re_[('Dr', 'mean')].values], r_rep=float(ir.loc['REP', 'r_with_grade']), r_dr=float(ir.loc['Dr', 'r_with_grade']), r_sdr=float(ir.loc['SDr', 'r_with_grade']))
T['l51_strata'] = rd('L5_1_strata.csv'); rs = rd('L5_1_r_by_stratum.csv'); T['l51_r_strata'] = rs
cv = rd('L5_1_curves_by_stratum.csv'); T['l51_curves'] = cv; T['l51_re_strata'] = rd('L5_1_rededge_by_stratum.csv'); T['l51_sensitive'] = rd('L5_1_sensitive_regions.csv')
F['strata_levels'] = {f: list(dict.fromkeys(cv[cv.family == f].level)) for f in ('Leaf position', 'Growth stage', 'Variety', 'Date')}
F['strata_missing'] = [dict(family=f, level=l, grades=sorted(set(GR) - set(cv[(cv.family == f) & (cv.level == l)].grade))) for f, ls in F['strata_levels'].items() for l in ls if set(GR) - set(cv[(cv.family == f) & (cv.level == l)].grade)]
F['l51'] = json.load(open(os.path.join(O, 'L5_1_summary.json')))
# ---------------- L5.7 PCA
T['l42_z'] = rd('L4_2_zscore_constants.csv')          # L4.2 z-score constants (training-leaf mean and SD of every feature)
_M2 = rd('L2_meta.csv'); _A = rd('L5_all_features.csv'); _Z = rd('L5_all_features_z.csv'); _sel = json.load(open(os.path.join(O, 'L5_selection.json')))
_lf = int(_M2.index[(_M2.split == 'TEST') & (_M2.grade == 5)][0]); _zc = T['l42_z'].set_index('feature')
T['l42_example'] = pd.DataFrame([dict(Feature=f, x=float(_A.loc[_lf, f]), mean_train=float(_zc.loc[f, 'mean_train']), SD_train=float(_zc.loc[f, 'sd_train']), z_Python=float(_Z.loc[_lf, f])) for f in _sel['DSF']['A']])
T['l42_leaf'] = dict(leaf_id=_lf, date=str(_M2.loc[_lf, 'date']), plot=int(_M2.loc[_lf, 'plot']), leaf=str(_M2.loc[_lf, 'leaf']), grade=int(_M2.loc[_lf, 'grade']))
_old = os.path.join(O, '..', 'out_pre_zscore', 'L5_selection.json'); T['sel_old'] = json.load(open(_old)) if os.path.isfile(_old) else None          # run before the one-step z-score (for the comparison in L4.2)
T['l57_var'] = rd('L5_7_pca_variance.csv'); T['l57_load'] = rd('L5_7_pca_loadings.csv'); T['l57_scores'] = rd('L5_7_pca_scores.csv'); T['l57_ell'] = rd('L5_7_pca_ellipses.csv')
T['l57_means'] = rd('L5_7_pca_grade_means.csv', index_col=0).reset_index().rename(columns={'index': 'grade'})
# ---------------- L5.2
w5 = S['w5']; N = np.load(os.path.join(O, 'L5_2_NDSI_R2.npy')); Rs = np.load(os.path.join(O, 'L5_2_RSI_R2.npy'))
sub = np.arange(0, len(w5), 4)                                                                     # 20-nm grid for the editable Excel heat table
for nm, A in (('l52_ndsi20', N), ('l52_rsi20', Rs)):
    B = A[np.ix_(sub, sub)]; T[nm] = pd.DataFrame(B, index=w5[sub], columns=w5[sub])
e = np.array(SEL['effective_bands']); br = np.where(np.diff(e) > 5)[0]; st = [e[0]] + list(e[br + 1]); en = list(e[br]) + [e[-1]]
T['l52_ranges'] = pd.DataFrame(dict(Range=['%d–%d nm' % (a, b) for a, b in zip(st, en)], Start=st, End=en, Bands=[int(((e >= a) & (e <= b)).sum()) for a, b in zip(st, en)]))
T['l52_shap'] = rd('L5_2_shap.csv'); T['l52_mccv'] = rd('L5_2_mccv.csv'); T['l52_cars'] = rd('L5_2_cars.csv')
ow = SEL['OW']; T['l52_ow'] = pd.DataFrame(dict(Feature=ow, Type=['First derivative' if o.startswith('FD') else 'Reflectance' for o in ow], Wavelength=[int(o.lstrip('FDR')) for o in ow])).sort_values('Wavelength')
sh = T['l52_shap'].set_index('feature').mean_abs_SHAP; T['l52_ow']['mean |SHAP|'] = T['l52_ow'].Feature.map(sh)
F['l52'] = dict(maxR2_ndsi=SEL['map_max_R2']['NDSI'], maxR2_rsi=SEL['map_max_R2']['RSI'], thr=SEL['thresholds'], n_eff=len(e), ranges=list(T['l52_ranges'].Range), n_cand=SEL['n_candidates'],
                n_shap=SEL['n_shap_kept'], ncomp=SEL['pls_components'], n_ow=len(ow), cars_it=SEL['cars_best_iteration'], cars_rmse=SEL['cars_best_rmse'])
# ---------------- L5.3
WBA = rd('L5_3_wri_search_ba.csv'); T['l53_wri'] = WBA.sort_values('abs_r', ascending=False).head(50); T['l53_wri_ba'] = WBA.sort_values('balanced_acc', ascending=False).head(10); BAJ = json.load(open(os.path.join(O, 'L5_3_wri_ba.json'))); T['l53_wri_w'] = rd('L5_3_wri_best_by_w.csv'); wri = dict(SEL['wri']); wri['l3'] = None if wri['w'] == 0 else wri['l3']
ALL = rd('L5_all_features.csv'); tr = (M.split == 'TRAIN').values
T['l53_by_grade'] = pd.DataFrame([dict(Grade=g, **{f + ' mean': ALL.loc[(M.grade == g).values & tr, f].mean() for f in ('NDSI_best', 'RSI_best', 'WRI')}, **{f + ' SD': ALL.loc[(M.grade == g).values & tr, f].std() for f in ('NDSI_best', 'RSI_best', 'WRI')}) for g in GR])
wnz = T['l53_wri_w'][T['l53_wri_w'].w != 0].iloc[0]
F['l53'] = dict(ndsi=SEL['ndsi'], rsi=SEL['rsi'], wri=wri, wri_best_nonzero=dict(l1=int(wnz.l1), l2=int(wnz.l2), w=float(wnz.w), l3=int(wnz.l3), r=float(wnz.r)), ba=BAJ['ba_of_indices'], ba_best=dict(l1=int(BAJ['best_ba']['l1']), l2=int(BAJ['best_ba']['l2']), w=float(BAJ['best_ba']['w']), ba=float(BAJ['best_ba']['balanced_acc']), r=float(BAJ['best_ba']['r'])), ba_chosen=float(BAJ['best_r']['balanced_acc']))
T['l53_ba'] = pd.DataFrame([dict(Index=k, **{'Balanced accuracy, healthy vs diseased (training leaves, best threshold)': v}) for k, v in BAJ['ba_of_indices'].items()])
# ---------------- L5.4
fl4 = rd('L5_4_filter.csv'); fl4['removed_as_redundant'] = fl4.removed_as_redundant.fillna('—'); T['l54_filter'] = fl4
rl = rd('L5_4_relieff.csv'); T['l54_relief_long'] = rl
T['l54_relief'] = rl.pivot_table(index='feature', columns='task', values='weight').rename(columns=lambda t: 'weight_' + t).reset_index()
T['l54_vi'] = pd.DataFrame({'Rank': range(1, 6), **{'Task %s' % t: SEL['VI'][t] for t in 'ABC'}})
n_pool = 51 + 21 + 3
F['l54'] = dict(n_before=n_pool, n_kept={t: len(v) for t, v in SEL['kept_after_filter'].items()}, VI=SEL['VI'], n_cr_kept={t: sum(1 for x in v if x.startswith('CR_')) for t, v in SEL['kept_after_filter'].items()},
                n_cr_vi={t: sum(1 for x in v if x.startswith('CR_')) for t, v in SEL['VI'].items()})
T['l54_counts'] = pd.DataFrame([dict(Task=t, Pool=n_pool, **{'Kept after |r| > 0.9 filter': len(SEL['kept_after_filter'][t]), 'Continuum-removal parameters kept': F['l54']['n_cr_kept'][t], 'ReliefF top 5 (VI)': 5, 'Continuum-removal parameters in VI': F['l54']['n_cr_vi'][t]}) for t in 'ABC'])
# ---------------- L5.5
vr = rd('L5_5_vif_rounds.csv'); T['l55_rounds'] = vr
last = vr.groupby('task')['round'].max(); T['l55_final'] = pd.concat([vr[(vr.task == t) & (vr['round'] == last[t])] for t in 'ABC'])
T['l55_steps'] = vr.loc[vr.groupby(['task', 'round']).VIF.idxmax()].rename(columns={'feature': 'largest-VIF feature', 'VIF': 'largest VIF'})
T['l55_dsf'] = pd.DataFrame([dict(Task=t, Pool=len(set(SEL['OW']) | set(SEL['VI'][t])), Rounds=int(last[t]), DSF_size=len(SEL['DSF'][t]), DSF=', '.join(SEL['DSF'][t])) for t in 'ABC'])
# ---------------- L5.6
jm = rd('L5_6_jm.csv'); T['l56_jm'] = jm; Mx = pd.DataFrame(np.nan, index=GR, columns=GR)
for _, r in jm.iterrows(): Mx.loc[r.grade_a, r.grade_b] = r.JM; Mx.loc[r.grade_b, r.grade_a] = r.JM
for g in GR: Mx.loc[g, g] = 0.0
T['l56_matrix'] = Mx
# ---------------- L6 / L7 / L8
def cat(pat): fs = sorted(glob.glob(os.path.join(O, pat))); return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True) if fs else pd.DataFrame()
T['l6_ml'] = cat('L6_ml_summary_*.csv'); T['l6_paths'] = cat('L6_sffs_paths_*.csv'); T['l6_dl'] = cat('L6_dl_summary*.csv'); T['l6_hist'] = cat('L6_dl_history*.csv')
for nm, f in (('l6_stab_runs', 'L6_stability_runs.csv'), ('l6_stab_freq', 'L6_stability_frequency.csv'), ('l7_metrics', 'L7_metrics.csv'), ('l7_conf', 'L7_confusion.csv'), ('l7_strata', 'L7_strata.csv'),
              ('l7_low', 'L7_low_severity.csv'), ('l8_models', 'L8_models.csv'), ('l8_gains', 'L8_gains.csv'), ('l8_pred', 'L8_predictions.csv'), ('l8_imp', 'L8_importance.csv'),
              ('l8_lodo', 'L8_leave_one_date_out.csv'), ('l8_within', 'L8_within_date.csv'), ('l8_cov', 'L8_covariates.csv')):
    if os.path.isfile(os.path.join(O, f)): T[nm] = rd(f)
if os.path.isfile(os.path.join(O, 'L7_best.json')):
    B = json.load(open(os.path.join(O, 'L7_best.json'))); F['best'] = B['best']; F['best_ml'] = B['best_ml']
    P = pd.concat([cat('L6_ml_predictions_*.csv'), cat('L6_dl_predictions*.csv')], ignore_index=True).drop_duplicates(['task', 'model', 'leaf'], keep='last')
    te = M[M.split == 'TEST'][['plot', 'date', 'stage', 'leaf', 'variety', 'grade']].rename(columns={'leaf': 'leaf_pos'}); te.insert(0, 'leaf_id', te.index)
    for t in 'ABC':
        for m in P[P.task == t].model.unique():
            d = P[(P.task == t) & (P.model == m)].set_index('leaf'); te['%s|%s' % (t, m)] = te.leaf_id.map(d.pred)
            if t == 'A': te['A score|%s' % m] = te.leaf_id.map(d.score)
    te['A observed'] = (te.grade > 0).astype(int); te['B observed class'] = te.grade.map({g: i for i, g in enumerate(GR)}); T['l7_pred'] = te
    from sklearn.metrics import roc_curve
    d = P[(P.task == 'A') & (P.model == B['best']['A'])].sort_values('leaf'); fpr, tpr, thr = roc_curve(d.y, d.score); keep = np.unique(np.linspace(0, len(fpr) - 1, min(len(fpr), 120)).astype(int))
    T['l7_roc'] = pd.DataFrame({'False positive rate': fpr[keep], 'True positive rate': tpr[keep]})
if 'l8_models' in T:
    U = M.block.values != 'C'; F['l8'] = dict(train_leaves=int(((M.split == 'TRAIN') & U).sum()), test_leaves=int(((M.split == 'TEST') & U).sum()), train_plots=int(M[(M.split == 'TRAIN') & U]['plot'].nunique()), test_plots=int(M[(M.split == 'TEST') & U]['plot'].nunique()))
    assert F['l8']['train_leaves'] == int(T['l8_models'].train_leaves.iloc[0]) and F['l8']['test_leaves'] == int(T['l8_models'].test_leaves.iloc[0])
    lp = T['l8_pred'].copy(); lp.insert(1, 'plot', M['plot'].values[lp.leaf]); lp.insert(2, 'date', M.date.values[lp.leaf]); T['l8_pred'] = lp
    te8 = M[(M.split == 'TEST') & U]; cnt = te8.groupby('date').agg(healthy_leaves=('grade', lambda g: int((g == 0).sum())), diseased_leaves=('grade', lambda g: int((g > 0).sum())))
    if 'l8_within' in T: T['l8_within'] = T['l8_within'].merge(cnt, left_on='date', right_index=True, how='left')
    if 'l8_lodo' in T: T['l8_lodo'] = T['l8_lodo'].merge(cnt, left_on='held_out_date', right_index=True, how='left')
    F['l8']['one_class_dates'] = [pd.Timestamp(d).strftime('%d %b') for d, r in cnt.iterrows() if r.healthy_leaves == 0]; F['l8']['healthy_test'] = int((te8.grade == 0).sum())
if os.path.isfile(os.path.join(O, 'V_checks.csv')): T['v_checks'] = rd('V_checks.csv')
F['DSF'] = SEL['DSF']; F['OW'] = SEL['OW']
pickle.dump(T, open(os.path.join(HERE, 'tables.pkl'), 'wb')); json.dump(F, open(os.path.join(HERE, 'facts.json'), 'w'), indent=1, default=float)
print('tables', len(T)); print({k: (v.shape if hasattr(v, 'shape') else None) for k, v in T.items()})
