"""One specification per chart: the same table feeds the native Excel chart, the native PowerPoint chart and the 300-dpi Word figure.
spec = dict(id, sheet, title, kind (line | col | bar | scatter), data (DataFrame; first column = category / x), series (columns), xlab, ylab, colors, note)."""
import json, numpy as np, pandas as pd
GR = [0, 1, 3, 5, 7, 9]
GC = {0: '1A9850', 1: '66BD63', 3: 'D9A400', 5: 'F46D43', 7: 'D73027', 9: '7F0000'}
MODELS = ['SVM', 'RF', 'k-NN', 'PLS', 'DNN-F1', 'DT-EDNet', 'EfficientNet-B0', 'ResNet18', 'ConvNeXt V2-Atto']
MC = dict(zip(MODELS, ['1F77B4', '2CA02C', 'FF7F0E', '9467BD', '8C564B', 'D62728', 'E377C2', '7F7F7F', '17BECF']))
TASK = {'A': 'Task A – healthy vs diseased leaf', 'B': 'Task B – six leaf grades', 'C': 'Task C – leaf grade (0–9) regression'}
MAIN = {'A': 'macro-F1', 'B': 'macro-F1', 'C': 'R²'}; MKEY = {'A': 'macro_F1', 'B': 'macro_F1', 'C': 'R2'}
DCOL = ['1F77B4', 'FF7F0E', '2CA02C', 'D62728']; SCOL = {'Vegetative': '66BD63', 'Flowering': 'D9A400', 'Pod formation': 'B2182B'}
def S(id, sheet, title, kind, data, series, xlab, ylab, colors, note='', **kw): return dict(id=id, sheet=sheet, title=title, kind=kind, data=data.reset_index(drop=True), series=list(series), xlab=xlab, ylab=ylab, colors=list(colors), note=note, **kw)
def specs(T, F):
    L = []; ad = lambda *a, **k: L.append(S(*a, **k))
    f = T['l1_flow']; ad('c01', 'L1', 'Leaf spectra at each stage of the leaf-table check', 'bar', f, ['Spectra'], '', 'Number of spectra', ['2F5D8A'], 'Step L1 flow: read → removed → final table.', labels=True)
    g = T['l1_grade_date']; ad('c02', 'L1', 'Leaves of each grade on each date', 'col', g, g.columns[1:], 'Leaf grade (0–9 scale)', 'Number of leaves', DCOL, 'Natural infection; leaves L3, L5 and LL.')
    g = T['l1_grade_leaf']; ad('c03', 'L1', 'Leaves of each grade by leaf position', 'col', g, g.columns[1:], 'Leaf grade', 'Number of leaves', ['2166AC', '762A83', 'E08214'])
    g = T['l1_grade_stage']; ad('c04', 'L1', 'Leaves of each grade by growth stage', 'col', g, g.columns[1:], 'Leaf grade', 'Number of leaves', list(SCOL.values()))
    g = T['l1_grade_variety']; ad('c05', 'L1', 'Leaves of each grade by variety', 'col', g, g.columns[1:], 'Leaf grade', 'Number of leaves', ['2166AC', '762A83', 'E08214'])
    c = T['l2_counts'].copy(); c = c[c.part != 'All']; d = c.set_index('part')[['grade %d' % g for g in GR]].T.reset_index().rename(columns={'index': 'Grade'}); d['Grade'] = d.Grade.str.replace('grade', 'Grade')
    keep = [x for x in d.columns[1:] if any(k in x for k in ('TRAIN', 'TEST'))]; ad('c06', 'L2', 'Grade distribution of the training and test leaves', 'col', d[['Grade'] + keep], keep, 'Leaf grade', 'Number of leaves', ['2F5D8A', 'C0392B'])
    d2 = d[['Grade'] + [x for x in d.columns[1:] if 'network' in x] + [x for x in keep if 'TEST' in x]].copy(); d2.columns = ['Grade', 'Network fitting (22 plots)', 'Network validation (11 plots)', 'Test (15 plots)']
    ad('c07', 'L2', 'Network fitting, validation and test leaves by grade', 'col', d2, d2.columns[1:], 'Leaf grade', 'Number of leaves', ['2F5D8A', '7FB3D5', 'C0392B'])
    d3 = d[['Grade'] + [x for x in d.columns[1:] if 'fold' in x]].copy(); d3.columns = ['Grade', 'Fold 1', 'Fold 2', 'Fold 3']
    ad('c07b', 'L2', 'GroupKFold(3) folds of the training plots by grade', 'col', d3, d3.columns[1:], 'Leaf grade', 'Number of leaves', ['1B9E77', '7570B3', 'D95F02'])
    # ---- L1.1 splice correction
    m = T['l11_mean']; ad('s01', 'L1.1', 'Mean reflectance of all leaves around the 1000-nm join, before and after the parabolic correction', 'line', m, m.columns[1:], 'Wavelength (nm)', 'Reflectance', ['C0392B', '2F5D8A'], 'Before: the VNIR end (≤ 1000 nm) lies above the SWIR1 start (≥ 1001 nm); after: the VNIR end is scaled down to the SWIR1 (R1000 = R1001).')
    m = T['l11_mean18']; ad('s02', 'L1.1', 'Mean reflectance around the 1800-nm join, before and after the correction', 'line', m, m.columns[1:], 'Wavelength (nm)', 'Reflectance', ['C0392B', '2F5D8A'], 'The SWIR1/SWIR2 join had almost no step.')
    lf = F['l11_leaf']; m = T['l11_leaf']; ad('s03', 'L1.1', 'One grade-%d leaf (%s, plot %d, %s): reflectance 940–1060 nm before and after the correction' % (lf['grade'], lf['date'], lf['plot'], lf['leaf']), 'line', m, m.columns[1:], 'Wavelength (nm)', 'Reflectance', ['C0392B', '2F5D8A'], 'Same leaf as the formula demonstration in sheet L1.1.')
    m = T['l11_factor']; ad('s04', 'L1.1', 'Correction factor c(λ) of the same leaf (1 outside 725–1000 and 1801–1950 nm)', 'line', m, m.columns[1:], 'Wavelength (nm)', 'c(λ)', ['2F5D8A'], 'c grows parabolically towards the join: R1001/R1000 at 1000 nm, R1800/R1801 at 1801 nm.')
    m = T['l11_hist']; ad('s05', 'L1.1', 'Excess step at 1000/1001 nm of the %d leaves, before and after the correction' % F['n_final'], 'col', m, m.columns[1:], 'Excess step e (bin centre)', 'Number of leaves', ['C0392B', '2F5D8A'], 'Bins of 0.0005; threshold for band removal |median e| > 0.0005.')
    m = T['l11_summary'].copy(); m = m[['Date', 'Excess step 1000/1001 nm, before', 'Excess step 1000/1001 nm, after']].rename(columns={'Excess step 1000/1001 nm, before': 'Before correction', 'Excess step 1000/1001 nm, after': 'After correction'})
    ad('s06', 'L1.1', 'Median excess step at 1000/1001 nm by date, before and after the correction', 'col', m, ['Before correction', 'After correction'], '', 'Median excess step e', ['C0392B', '2F5D8A'], labels=True)
    e = T['l3_example']; ad('c09', 'L3', 'Corrected spectrum before and after Savitzky–Golay smoothing: one grade-0 and one grade-9 leaf', 'line', e, e.columns[1:5], 'Wavelength (nm)', 'Reflectance', ['8FD19E', '1A9850', 'F1948A', '7F0000'], 'SG window 11, order 2; 400–2400 nm kept (water bands kept).')
    ad('c10', 'L3', 'First derivative (SG 11, 2) of the same two leaves', 'line', e, e.columns[5:7], 'Wavelength (nm)', 'dR/dλ (nm⁻¹)', ['1A9850', '7F0000'])
    sp = T['l51_spectra']; w = sp[['wavelength']].rename(columns={'wavelength': 'Wavelength (nm)'})
    d = pd.concat([w, pd.DataFrame({'Grade %d' % g: sp['R_mean_g%d' % g] for g in GR})], axis=1); ad('c11', 'L5.1', 'Mean reflectance of each leaf grade (all %d leaves)' % F['n_final'], 'line', d, d.columns[1:], 'Wavelength (nm)', 'Reflectance', [GC[g] for g in GR])
    d = pd.concat([w, pd.DataFrame({'Grade %d' % g: sp['FD_mean_g%d' % g] for g in GR})], axis=1); ad('c12', 'L5.1', 'Mean first derivative of each leaf grade', 'line', d, d.columns[1:], 'Wavelength (nm)', 'dR/dλ (nm⁻¹)', [GC[g] for g in GR])
    # ---- L4 red edge
    k5 = (sp.wavelength >= 650) & (sp.wavelength <= 780); d = pd.concat([w[k5], pd.DataFrame({'Grade %d' % g: sp.loc[k5, 'FD_mean_g%d' % g] * 1000 for g in GR})], axis=1)
    ad('c12b', 'L4', 'Red edge: mean first derivative of each grade, 650–780 nm (×10⁻³ nm⁻¹)', 'line', d, d.columns[1:], 'Wavelength (nm)', 'dR/dλ (×10⁻³ nm⁻¹)', [GC[g] for g in GR], 'Mean of all leaves of each grade (5-nm bands); REP = λ of the peak in 680–760 nm, Dr = peak height, SDr = area under the curve in 680–760 nm.')
    re_ = T['l4_re_grade']; lab = re_.Grade.str.replace('Grade ', 'G')
    ad('c12c', 'L4', 'Red-edge position REP (nm) by grade', 'col', pd.DataFrame({'Grade': lab, 'REP (nm)': re_['REP mean (nm)']}), ['REP (nm)'], 'Leaf grade', 'REP (nm)', [GC[g] for g in GR], 'Mean REP of the leaves of each grade (recomputed by formulas in sheet L4_RedEdge).', labels=True, point_colors=[GC[g] for g in GR], ymin=698, ymax=711)
    ad('c12d', 'L4', 'Red-edge amplitude Dr (×10⁻³ nm⁻¹) by grade', 'col', pd.DataFrame({'Grade': lab, 'Dr (×10⁻³)': re_['Dr mean (×10⁻³ nm⁻¹)']}), ['Dr (×10⁻³)'], 'Leaf grade', 'Dr (×10⁻³ nm⁻¹)', [GC[g] for g in GR], 'Mean height of the red-edge peak of the first derivative.', labels=True, point_colors=[GC[g] for g in GR], ymin=9, ymax=13.5)
    ad('c12e', 'L4', 'Red-edge area SDr by grade', 'col', pd.DataFrame({'Grade': lab, 'SDr': re_['SDr mean']}), ['SDr'], 'Leaf grade', 'SDr (reflectance units)', [GC[g] for g in GR], 'Mean sum of the first derivative over 680–760 nm (× 1 nm).', labels=True, point_colors=[GC[g] for g in GR], ymin=0.3, ymax=0.55)
    # ---- L4.1 continuum removal
    cm = T['l41_cr_mean']; ad('k01', 'L4.1', 'Mean whole-spectrum continuum-removed reflectance CR(λ) of each grade', 'line', cm, cm.columns[1:], 'Wavelength (nm)', 'CR = R / Rc', [GC[g] for g in GR], 'Upper convex hull over 400–2400 nm; CR = 1 on the hull; absorptions at 495 nm, 680 nm, 970, 1200, 1450 and 1940 nm.')
    ll = F['l41_leaf']; lc = T['l41_leaf']; ad('k02', 'L4.1', 'One grade-%d leaf (%s, plot %d, %s): reflectance, continuum (hull) and CR' % (ll['grade'], ll['date'], ll['plot'], ll['leaf']), 'line', lc, lc.columns[1:], 'Wavelength (nm)', 'Reflectance / CR', ['2F5D8A', '999999', 'C0392B'])
    for a_, nm in ((561, '561–750 nm (chlorophyll)'), (1350, '1350–1800 nm (leaf water)')):
        rg = T['l41_region_%d' % a_]; ad('k03' if a_ == 561 else 'k03b', 'L4.1', 'Feature-wise continuum, region %s, same leaf: R, Rc and band depth' % nm, 'line', rg, rg.columns[1:], 'Wavelength (nm)', 'Reflectance / band depth', ['2F5D8A', '999999', 'C0392B'], 'Same leaf and values as the formula demonstration in sheet L4.1_Formulas.')
    mb = T['l41_mbd_grade']; ad('k04', 'L4.1', 'Maximum band depth (MBD) of each region by grade', 'col', mb, mb.columns[1:], 'Absorption region (nm)', 'Mean MBD', [GC[g] for g in GR])
    cd = T['l41_defs'].copy(); cd['|r|'] = cd['r with grade (all leaves)'].abs(); cd = cd.sort_values('|r|')
    ad('k05', 'L4.1', 'The 21 continuum-removal parameters: |r| with the leaf grade (all leaves)', 'bar', cd[['Feature', '|r|']], ['|r|'], '', '|r| with grade', ['2F5D8A'], labels=True)
    # ---- L5.1 all leaves
    d = pd.concat([w, pd.DataFrame({'Grade %d' % g: sp['diff_pct_g%d' % g] for g in GR[1:]})], axis=1); ad('c13', 'L5.1', 'Difference of each grade from grade 0 (%)', 'line', d, d.columns[1:], 'Wavelength (nm)', 'Difference from grade 0 (%)', [GC[g] for g in GR[1:]])
    d = pd.concat([w, sp[['r_R', 'r_FD', 'r_CR']].rename(columns={'r_R': 'Reflectance', 'r_FD': 'First derivative', 'r_CR': 'Continuum-removed'})], axis=1); ad('c14', 'L5.1', 'Pearson r of each 5-nm band with the leaf grade (reflectance, first derivative, CR)', 'line', d, d.columns[1:], 'Wavelength (nm)', 'Pearson r', ['2F5D8A', 'C0392B', '2CA02C'], 'No band reached |r| > 0.65 (sensitive-region rule of Shukla et al., 2023).')
    ir = T['l51_index_r'].head(15).iloc[::-1]; ad('c15', 'L5.1', 'The 15 indices and continuum-removal parameters most correlated with the leaf grade (|r|)', 'bar', ir[['Index', '|r|']], ['|r|'], '', '|r| with grade', ['2F5D8A'], labels=True)
    st = T['l51_strata']; st = st.assign(Level=st.stratum.str.replace('Leaf position', 'Leaf').str.replace('Growth stage', 'Stage') + ': ' + st.level.astype(str))
    ad('c16', 'L5.1', 'Highest |r| with the grade within each panel', 'col', st[['Level', 'max |r| R', 'max |r| FD']], ['max |r| R', 'max |r| FD'], '', 'max |r|', ['2F5D8A', 'C0392B'])
    rs = T['l51_r_strata']; FAMK = [('Leaf position', 'leaf', ['L3', 'L5', 'LL']), ('Growth stage', 'stage', ['Vegetative', 'Flowering', 'Pod formation']), ('Variety', 'variety', ['V1', 'V2', 'V3']), ('Date', 'date', ['2026-02-11', '2026-02-24', '2026-03-03', '2026-03-13'])]
    LCOL = ['2166AC', '762A83', 'E08214', '1B9E77']
    for i, (fam, key, lv) in enumerate(FAMK):
        for typ, tl in (('FD', 'first derivative'), ('R', 'reflectance')):
            d = pd.concat([rs[['wavelength']].rename(columns={'wavelength': 'Wavelength (nm)'}), pd.DataFrame({(pd.Timestamp(k).strftime('%d %b') if key == 'date' else k): rs['r_%s|%s=%s' % (typ, key, k)] for k in lv})], axis=1)
            ad('c17%s%d' % ('f' if typ == 'FD' else 'r', i + 1), 'L5.1', 'Pearson r of the %s with the grade by %s' % (tl, fam.lower()), 'line', d, d.columns[1:], 'Wavelength (nm)', 'Pearson r', LCOL[:len(lv)])
    # ---- L5.1 curves of every grade in each panel (13 panels × 4 curve types)
    cv = T['l51_curves']; FAMS = ['Leaf position', 'Growth stage', 'Variety', 'Date']
    for fi, fam in enumerate(FAMS):
        for li, lev in enumerate(F['strata_levels'][fam]):
            q = cv[(cv.family == fam) & (cv.level == lev)]; gs = sorted(q.grade.unique()); n = q.groupby('grade').n.first()
            piv = lambda col, gl, scale=1.0: pd.concat([pd.DataFrame({'Wavelength (nm)': sorted(q.wavelength.unique())})] + [pd.DataFrame({'Grade %d (n = %d)' % (g, n[g]): q[q.grade == g].sort_values('wavelength')[col].values * scale}) for g in gl], axis=1)
            tag = '%s: %s' % (fam, lev)
            d = piv('R_mean', gs); ad('vR%d%d' % (fi + 1, li + 1), 'L5.1_Strata', 'Reflectance by grade – %s' % tag, 'line', d, d.columns[1:], 'Wavelength (nm)', 'Reflectance', [GC[g] for g in gs], size=(4.6, 3.2))
            d = piv('FD_mean', gs, 1000); d = d[(d['Wavelength (nm)'] >= 500) & (d['Wavelength (nm)'] <= 800)]
            ad('vF%d%d' % (fi + 1, li + 1), 'L5.1_Strata', 'First derivative 500–800 nm (×10⁻³) by grade – %s' % tag, 'line', d, d.columns[1:], 'Wavelength (nm)', 'dR/dλ (×10⁻³ nm⁻¹)', [GC[g] for g in gs], size=(4.6, 3.2))
            d = piv('CR_mean', gs); ad('vC%d%d' % (fi + 1, li + 1), 'L5.1_Strata', 'Continuum-removed reflectance by grade – %s' % tag, 'line', d, d.columns[1:], 'Wavelength (nm)', 'CR', [GC[g] for g in gs], size=(4.6, 3.2))
            gd = [g for g in gs if g > 0]; d = piv('diff_pct_from_g0', gd); ad('vD%d%d' % (fi + 1, li + 1), 'L5.1_Strata', 'Difference from grade 0 (%%) – %s' % tag, 'line', d, d.columns[1:], 'Wavelength (nm)', 'Difference (%)', [GC[g] for g in gd], size=(4.6, 3.2))
    # ---- L5.1 red-edge parameters in each panel
    rr = T['l51_re_strata']
    for fi, fam in enumerate(FAMS):
        q = rr[(rr.family == fam) & (rr.n >= 5)]; lv = F['strata_levels'][fam]
        for par, ttl, yl, sc, ymn, ymx in (('REP', 'Red-edge position REP', 'REP (nm)', 1, 698, 714), ('Dr', 'Red-edge amplitude Dr (×10⁻³)', 'Dr (×10⁻³ nm⁻¹)', 1000, 8, 15.5)):
            d = pd.DataFrame({'Grade': ['Grade %d' % g for g in GR], **{lev: [float(q[(q.level == lev) & (q.grade == g)]['%s_mean' % par].iloc[0]) * sc if len(q[(q.level == lev) & (q.grade == g)]) else np.nan for g in GR] for lev in lv}})
            ad('re%s%d' % (par[0].lower(), fi + 1), 'L5.1_Strata', '%s by grade and %s' % (ttl, fam.lower()), 'col', d, lv, 'Leaf grade', yl, LCOL[:len(lv)], 'Mean of the leaves of each grade (n ≥ 5); full table with SD in sheet L5.1_Strata.', ymin=ymn, ymax=ymx)
    v = T['l57_var'].head(6); ad('c18', 'L5.7', 'PCA: variance explained by each component', 'col', v, ['explained_pct', 'cumulative_pct'], 'Component', 'Variance (%)', ['2F5D8A', 'C0392B'], line_series=['cumulative_pct'], labels=True)
    l = T['l57_load'].rename(columns={'wavelength': 'Wavelength (nm)'}); ad('c19', 'L5.7', 'PCA loadings of PC1–PC3', 'line', l, ['PC1', 'PC2', 'PC3'], 'Wavelength (nm)', 'Loading', ['2F5D8A', 'C0392B', '2CA02C'])
    sc = T['l57_scores']; el = T['l57_ell']; el = el[el.pair == 'PC1-PC2']; rng = np.random.default_rng(1); rows = []
    for g in GR:
        k = sc[sc.grade == g]; k = k.iloc[rng.choice(len(k), min(120, len(k)), replace=False)]
        rows += [dict(x=x, **{'Grade %d' % g: y}) for x, y in zip(k.PC1, k.PC2)]
    for g in GR:
        k = el[el.grade == g]; rows += [dict(x=x, **{'Grade %d ellipse' % g: y}) for x, y in zip(k.x, k.y)]
    d = pd.DataFrame(rows); cols = ['Grade %d' % g for g in GR] + ['Grade %d ellipse' % g for g in GR]; d = d[['x'] + cols].rename(columns={'x': 'PC1 score'})
    ad('c20', 'L5.7', 'PCA scores (PC1–PC2) of the leaves with 95% ellipses of each grade', 'scatter', d, cols, 'PC1 score', 'PC2 score', [GC[g] for g in GR] * 2, '120 random leaves per grade shown (all leaves in sheet L5.7 data); lines = 95% ellipses.', line_series=cols[6:])
    sh = T['l52_shap'].head(25).iloc[::-1]; ad('c21', 'L5.2', 'SHAP importance (mean |SHAP|) of the 25 most important candidate bands', 'bar', sh[['feature', 'mean_abs_SHAP']], ['mean_abs_SHAP'], '', 'mean |SHAP| (grade units)', ['2F5D8A'])
    m = T['l52_mccv']; ad('c22', 'L5.2', 'MCCV (50 plot divisions): RMSE of PLS models by number of components', 'line', m, ['MCCV_RMSE'], 'PLS components', 'RMSE (grade units)', ['2F5D8A'], markers=True)
    ca = T['l52_cars'][['iteration', 'n_bands', 'GKF_RMSE']]; ad('c23', 'L5.2', 'CARS: bands kept at each iteration', 'line', ca, ['n_bands'], 'CARS iteration', 'Bands kept', ['2F5D8A'], markers=True)
    ad('c24', 'L5.2', 'CARS: GroupKFold(3) RMSE of each subset (minimum = optimal wavelengths)', 'line', ca, ['GKF_RMSE'], 'CARS iteration', 'RMSE (grade units)', ['C0392B'], markers=True)
    ow = set(T['l52_ow'].Wavelength[T['l52_ow'].Type == 'First derivative']); d = pd.DataFrame({'Wavelength (nm)': sp.wavelength, 'Mean first derivative, grade 0': sp.FD_mean_g0, 'Mean first derivative, grade 9': sp.FD_mean_g9})
    d['Optimal wavelength (FD)'] = np.where(d['Wavelength (nm)'].isin(ow), sp.FD_mean_g9, np.nan)
    ad('c25', 'L5.2', 'The %d optimal wavelengths (all first-derivative bands) on the mean first-derivative spectra' % len(T['l52_ow']), 'scatter', d, d.columns[1:], 'Wavelength (nm)', 'dR/dλ (nm⁻¹)', ['1A9850', '7F0000', '000000'], 'Markers = optimal wavelengths (placed on the grade-9 curve).', line_series=list(d.columns[1:3]))
    bg = T['l53_by_grade']; ad('c26', 'L5.3', 'White Rust Index (WRI) of the training leaves by grade', 'col', bg[['Grade', 'WRI mean']].assign(Grade=bg.Grade.map(lambda g: 'Grade %d' % g)), ['WRI mean'], 'Leaf grade', 'Mean WRI', ['2F5D8A'], labels=True)
    ww = T['l53_wri_w'].copy(); ww['Weight w'] = ww.w.map(lambda x: 'w = %g' % x); ww = ww.sort_values('w')
    ad('c27', 'L5.3', 'Best WRI for each weight w (|r| with the grade)', 'col', ww[['Weight w', 'abs_r']], ['abs_r'], 'Weight of the third band', '|r| with grade', ['2F5D8A'], labels=True)
    rw = T['l54_relief_long']
    for t, col in (('A', '2F5D8A'), ('B', 'C0392B'), ('C', '2CA02C')):
        k = rw[rw.task == t].sort_values('weight', ascending=False).head(10).iloc[::-1]; nk = int((rw.task == t).sum())
        ad('c28' + t.lower(), 'L5.4', ('ReliefF' if t != 'C' else 'RReliefF') + ' weights, task %s (top 10 of the %d features kept by the filter)' % (t, nk), 'bar', k[['feature', 'weight']], ['weight'], '', 'Weight', [col], labels=True)
    ct = T['l54_counts']; d = pd.DataFrame({'Task': ['Task ' + t for t in ct.Task], 'Kept after |r| > 0.9 filter': ct['Kept after |r| > 0.9 filter'], 'Continuum-removal parameters kept': ct['Continuum-removal parameters kept'], 'Continuum-removal parameters in VI': ct['Continuum-removal parameters in VI']})
    ad('c28d', 'L5.4', 'Features kept by the redundancy filter (of %d) and continuum-removal parameters kept and in the VI' % F['l54']['n_before'], 'col', d, d.columns[1:], '', 'Number of features', ['2F5D8A', '2CA02C', 'D9A400'], labels=True)
    fv = T['l55_final']; k = fv[fv.task == 'B'].sort_values('VIF'); ad('c29', 'L5.5', 'VIF of the %d features of the task-B DSF (all < 10)' % len(k), 'bar', k[['feature', 'VIF']], ['VIF'], '', 'VIF', ['2F5D8A'], labels=True)
    jm = T['l56_jm'].copy(); jm['Pair'] = jm.grade_a.astype(str) + ' vs ' + jm.grade_b.astype(str); ad('c30', 'L5.6', 'Jeffries–Matusita distance between grade pairs (max 2)', 'col', jm[['Pair', 'JM']], ['JM'], 'Grade pair', 'JM distance', ['2F5D8A'], labels=True)
    if len(T.get('l6_paths', [])):
        P = T['l6_paths']
        for t in 'ABC':
            q = P[P.task == t].pivot(index='n_features', columns='model', values='cv_score').reset_index(); cols = [m for m in MODELS if m in q.columns]
            if t == 'C': q[cols] = -q[cols]
            ad('c31' + t.lower(), 'L6', 'SFFS path, %s: inner GroupKFold(3) score by number of features' % TASK[t].split(' – ')[0], 'line', q[['n_features'] + cols], cols, 'Number of features', 'RMSE' if t == 'C' else 'macro-F1', [MC[m] for m in cols], markers=True)
    if len(T.get('l6_hist', [])):
        H = T['l6_hist']
        for t in 'ABC':
            q = H[H.task == t].pivot(index='epoch', columns='model', values='val_score').reset_index(); cols = [m for m in MODELS if m in q.columns]
            if t == 'C': q[cols] = -q[cols]
            ad('c32' + t.lower(), 'L6', 'Network validation %s by epoch, %s' % ('RMSE' if t == 'C' else 'OA', TASK[t].split(' – ')[0]), 'line', q[['epoch'] + cols], cols, 'Epoch', 'Validation RMSE' if t == 'C' else 'Validation OA', [MC[m] for m in cols])
    if len(T.get('l7_metrics', [])):
        R = T['l7_metrics'].copy(); R = R.set_index('model').loc[[m for m in MODELS if m in set(R.model)]].reset_index() if False else R
        for t in 'ABC':
            q = R[R.task == t].copy(); q['order'] = q.model.map({m: i for i, m in enumerate(MODELS)}); q = q.sort_values('order')
            ad('c33' + t.lower(), 'L7', 'Test %s of every model, %s' % (MAIN[t], TASK[t].split(' – ')[0]), 'col', q[['model', MKEY[t]]], [MKEY[t]], '', MAIN[t] + ' (684 test leaves)', ['2F5D8A'], labels=True, point_colors=[MC[m] for m in q.model])
        q = R[R.task == 'A'].copy(); q['order'] = q.model.map({m: i for i, m in enumerate(MODELS)}); q = q.sort_values('order')
        ad('c34', 'L7', 'Task A: OA, sensitivity, specificity and AUC on the test leaves', 'col', q[['model', 'OA', 'sensitivity', 'specificity', 'AUC']], ['OA', 'sensitivity', 'specificity', 'AUC'], '', 'Value', ['2F5D8A', 'C0392B', '2CA02C', '9467BD'])
        b = F['best']['B']; r = R[(R.task == 'B') & (R.model == b)].iloc[0]; d = pd.DataFrame({'Grade': ['Grade %d' % g for g in GR], 'F1': [r['F1_g%d' % g] for g in GR], 'Recall': [r['recall_g%d' % g] for g in GR], 'Precision': [r['precision_g%d' % g] for g in GR]})
        ad('c35', 'L7', 'Task B: precision, recall and F1 of each grade (%s)' % b, 'col', d, ['Precision', 'Recall', 'F1'], 'Leaf grade', 'Value', ['7FB3D5', '2F5D8A', 'C0392B'])
        if 'l7_roc' in T:
            auc = float(R[(R.task == 'A') & (R.model == F['best']['A'])].AUC.iloc[0]); nm = '%s (AUC %.3f)' % (F['best']['A'], auc)
            ad('c36', 'L7', 'ROC curve of the best task-A model (%s)' % F['best']['A'], 'scatter', T['l7_roc'].rename(columns={'True positive rate': nm}).assign(Chance=lambda z: z['False positive rate']), [nm, 'Chance'], 'False positive rate', 'True positive rate', ['C0392B', '999999'], line_series=[nm, 'Chance'])
        P7 = T['l7_pred']; c = F['best']['C']; d = pd.DataFrame({'Observed grade': P7.grade, 'Predicted grade': P7['C|%s' % c]}).sort_values('Observed grade')
        mean = d.groupby('Observed grade')['Predicted grade'].mean(); d2 = pd.DataFrame({'Observed grade': list(d['Observed grade']) + GR, 'Leaves': list(d['Predicted grade']) + [np.nan] * 6, 'Mean of grade': [np.nan] * len(d) + [mean.get(g, np.nan) for g in GR], '1:1 line': [np.nan] * len(d) + GR})
        ad('c37', 'L7', 'Task C: predicted vs observed grade of the test leaves (%s)' % c, 'scatter', d2, ['Leaves', 'Mean of grade', '1:1 line'], 'Observed grade', 'Predicted grade', ['7FB3D5', 'C0392B', '555555'], line_series=['1:1 line'])
        stt = T['l7_strata']
        for t in 'ABC':
            q = stt[(stt.task == t) & (stt.model == F['best'][t])].copy(); q['Level'] = q.stratum.map({'leaf_pos': 'Leaf', 'stage': 'Stage', 'date': 'Date', 'variety': 'Variety'}) + ': ' + q.level.astype(str)
            ad('c38' + t.lower(), 'L7', '%s of the best model (%s) within each stratum, %s' % (MAIN[t], F['best'][t], TASK[t].split(' – ')[0]), 'col', q[['Level', 'value']], ['value'], '', MAIN[t], ['2F5D8A'], labels=True)
        lw = T['l7_low']; q = lw[lw.task == 'A'].copy(); q['order'] = q.model.map({m: i for i, m in enumerate(MODELS)}); q = q.sort_values('order')
        ad('c39', 'L7', 'Low-severity check: share of grade-1 test leaves detected as diseased (task A)', 'col', q[['model', 'value']], ['value'], '', 'Recall of grade-1 leaves', ['2F5D8A'], labels=True)
    if len(T.get('l6_stab_freq', [])):
        fq = T['l6_stab_freq']
        for t in 'ABC':
            q = fq[fq.task == t].sort_values('frequency'); ad('c40' + t.lower(), 'L6', 'SFFS stability, %s (%s): selection frequency over repeated GroupKFold(3) divisions' % (TASK[t].split(' – ')[0], q.model.iloc[0]), 'bar', q[['feature', 'frequency']], ['frequency'], '', 'Selection frequency', ['2F5D8A'], labels=True)
    if len(T.get('l8_models', [])):
        m = T['l8_models']; d = pd.DataFrame({'Task': ['Task A (macro-F1)', 'Task B (macro-F1)', 'Task C (R²)'], 'M0 calendar + crop': m.M0.values, 'M1 leaf spectrum': m.M1.values, 'M2 spectrum + calendar + crop': m.M2.values})
        ad('c81', 'L8', 'Calendar and crop baseline (unsprayed test leaves): M0, M1 and M2', 'col', d, d.columns[1:], '', 'Main metric', ['999999', '2F5D8A', 'C0392B'], 'M0 = RF on DAS, variety, sowing date, growth stage, leaf position; M1 = best leaf model; M2 = M1 type on DSF + covariates.', labels=True)
        if 'l8_within' in T:
            wd = T['l8_within']
            for t in 'ABC':
                q = wd[wd.task == t].copy(); q['Date'] = q.date.map(lambda x: pd.Timestamp(x).strftime('%d %b')); q = q.rename(columns={'M0': 'M0 calendar + crop', 'M1': 'M1 leaf spectrum'})
                ad('c82' + t.lower(), 'L8', 'Within-date %s of M0 and M1, %s (unsprayed test leaves)' % (MAIN[t], TASK[t].split(' – ')[0]), 'col', q[['Date', 'M0 calendar + crop', 'M1 leaf spectrum']], ['M0 calendar + crop', 'M1 leaf spectrum'], 'Sampling date', MAIN[t], ['999999', '2F5D8A'], labels=True)
        if 'l8_lodo' in T:
            lo = T['l8_lodo']
            for t in 'ABC':
                q = lo[lo.task == t].copy(); q['Held-out date'] = q.held_out_date.map(lambda x: pd.Timestamp(x).strftime('%d %b')); q = q.rename(columns={'M0': 'M0 calendar + crop', 'M1': 'M1 leaf spectrum'})
                ad('c83' + t.lower(), 'L8', 'Leave-one-date-out %s of M0 and M1, %s' % (MAIN[t], TASK[t].split(' – ')[0]), 'col', q[['Held-out date', 'M0 calendar + crop', 'M1 leaf spectrum']], ['M0 calendar + crop', 'M1 leaf spectrum'], 'Date held out (trained on the other three)', MAIN[t], ['999999', '2F5D8A'], labels=True)
        if 'l8_imp' in T:
            q = T['l8_imp'].pivot(index='covariate', columns='task', values='importance'); q = q.loc[q.mean(1).sort_values().index].reset_index(); q.columns = ['Covariate'] + ['Task ' + c for c in q.columns[1:]]
            ad('c84', 'L8', 'Importance of the covariates in M0 (random forest, impurity importance)', 'bar', q, q.columns[1:], '', 'Importance', ['2F5D8A', 'C0392B', '2CA02C'])
    return L
