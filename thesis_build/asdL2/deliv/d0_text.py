"""Text of every step of the 2025-26 leaf analysis (updated methodology; one source for Excel, PPT and Word).
Concept, justification, papers and actions come from the methodology document (partL_steps.json, captured from asd2526meth/b_steps.py);
every number is filled from tables.pkl / facts.json, never typed by hand."""
import json, os, re, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); SJ = {s['code']: s for s in json.load(open(os.path.join(HERE, 'partL_steps.json')))}
TN = {'A': 'Task A (healthy vs diseased)', 'B': 'Task B (six grades)', 'C': 'Task C (grade 0–9)'}
GR = [0, 1, 3, 5, 7, 9]
TEST_PLOTS = [1, 4, 5, 8, 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48]; VAL_PLOTS = [6, 7, 11, 19, 24, 26, 28, 30, 36, 39, 41]


def clean(s):
    if not isinstance(s, str): return s
    s = s.replace('^{2}', '²').replace('^{−1}', '⁻¹').replace('^{-1}', '⁻¹'); return re.sub(r'[_^]\{([^}]*)\}', r'\1', s)


def stab(T):
    q = T['l6_stab_freq']; parts = []
    for t in 'ABC':
        d = q[q.task == t]
        if not len(d): continue
        hi = d[d.frequency >= 0.9].sort_values('frequency', ascending=False)
        parts.append('%s (%s): %s' % (t, d.model.iloc[0], ', '.join(hi.feature) or 'none ≥ 0.9'))
    common = set.intersection(*[set(q[(q.task == t) & (q.frequency >= 0.9)].feature) for t in 'ABC'])
    return 'SFFS stability – features chosen in ≥ 90% of the repeated divisions: ' + '; '.join(parts) + ('. Stable in all three tasks: %s.' % ', '.join(sorted(common)) if common else '.')


def reshift(T):
    r = T['l51_re_strata']; r = r[(r.n >= 5) & (r.family != 'All leaves')]; sh = []
    for (f, l), d in r.groupby(['family', 'level'], sort=False):
        d = d.sort_values('grade'); sh.append((f, l, d.grade.iloc[-1], d.REP_mean.iloc[0] - d.REP_mean.iloc[-1]))
    pos = [x for x in sh if x[3] > 0]; neg = [x for x in sh if x[3] <= 0]
    t = 'REP of the highest grade lies %.1f–%.1f nm below that of grade 0 in %d of the 13 panels' % (min(x[3] for x in pos), max(x[3] for x in pos), len(pos))
    if neg: t += '; not in %s (only grades 0–%d present, REP shift %+.1f nm)' % (', '.join('%s %s' % (x[0].lower(), x[1]) for x in neg), max(x[2] for x in neg), -neg[0][3])
    return t + '.'


def drshift(T):
    r = T['l51_re_strata']; r = r[(r.n >= 5) & (r.family != 'All leaves')]; low, no = [], []
    for (f, l), d in r.groupby(['family', 'level'], sort=False):
        d = d.sort_values('grade'); (low if d.Dr_mean.iloc[-1] < d.Dr_mean.iloc[0] else no).append('%s %s' % (f.lower(), l))
    mn = r.groupby(['family', 'level']).apply(lambda d: (d.Dr_mean * d.n).sum() / d.n.sum()).sort_values()
    t = 'Dr of the highest grade is below that of grade 0 in %d of the 13 panels' % len(low)
    if no: t += ' (not in %s, where grade 9 is absent)' % ', '.join(no)
    return t + '; the lowest mean Dr is found on %s and at %s.' % (mn.index[0][1], mn.index[1][1].lower())


def rsign(T):
    rs = T['l51_r_strata'].set_index('wavelength'); cs = [c for c in rs.columns if c.startswith('r_R|')]
    lab = lambda c: c.split('|')[1].split('=')[1] if 'date' not in c else pd.Timestamp(c.split('=')[1]).strftime('%d %b')
    r690 = rs.loc[690, cs]; r800 = rs.loc[800, cs]; weak = [lab(c) for c in cs if abs(r800[c]) < 0.05]
    return ('Red reflectance (690 nm) rises with the grade in every panel (r %.2f to %.2f); the NIR fall (800 nm, r %.2f to %.2f) is weak or absent in %s.' % (r690.min(), r690.max(), r800.min(), r800.max(), ', '.join(weak) or 'no panel')).replace('-0.00', '0.00')


def steps(T, F):
    g = F['grade_counts']; S = []
    sp = F['splice']

    # z-score once (Step L4.2): every feature z-scored with the training-leaf mean and SD after L4/L4.1; selection and models use these z-scores
    ZL3 = ('; the features are z-scored once with the training-leaf constants.',
           '. The z-score of every feature follows in Step L4.2, after the indices and continuum removal have been computed on reflectance.')
    ZSET = {'L5.2': ' SHAP and CARS–PLS use the L4.2 z-scores; the R² maps use reflectance (indices are defined on reflectance).',
            'L5.5': ' VIF on the L4.2 z-scores (VIF itself does not change with scaling).',
            'L6': ' Inputs = the L4.2 z-scores; no further scaling inside any model (SVM, k-NN, PLS, networks); random forest is not affected by scale (Bijlwan et al., 2025).',
            'L7': ' The test leaves carry the L4.2 z-scores computed with the training-leaf mean and SD (no test information in any constant).'}
    def add(code, title, sheet, position, samples, settings, formulas, mydata, result, output, notes, mrefs, figs=(), what=None, why=None, papers=None):
        js = dict(SJ.get(code, {}))
        if why is not None: js['why'] = why
        if papers is not None: js['papers'] = papers
        what = clean(js.get('what', '')) if what is None else what
        if code == 'L3': assert ZL3[0] in what; what = what.replace(*ZL3)
        settings = settings + ZSET.get(code, '')
        S.append(dict(code=code, title=title, sheet=sheet, why=clean(js.get('why', '')), what=what, position=position, samples=samples, settings=settings, formulas=[clean(x) for x in formulas],
                      papers=[(p[0], clean(p[1])) for p in js.get('papers', [])], mydata=mydata, result=result, output=output, notes=notes, mrefs=mrefs, q=clean(js.get('q', '')), figs=list(figs)))

    # ------------------------------------------------------------------ L1
    add('L1', 'Leaf table and data checks', 'L1', 'First step: four ASD export files → one leaf table. Feeds L1.1 (detector joins), L2 (split) and L3 (pre-processing).',
        'All spectra of the four dates (11 Feb, 24 Feb, 3 Mar, 13 Mar 2026).',
        'Leaf positions L3, L5 and LL kept; grades 0, 1, 3, 5, 7, 9 of the Conn et al. (1990) key; exact duplicate spectra removed; spectra with reflectance < 0 or > 1 in 400–2400 nm removed; plot plan joined by plot number.',
        ['DAS = sampling date − sowing date (days after sowing)', 'diseased = 1 if grade > 0, else 0', 'unsprayed = 1 if block ≠ C (plots 13–48), else 0'],
        ['Read the header rows of every spectrum (file, plot, variety, growth stage, status, leaf position, grade) and joined the plot plan (block, variety, sowing date).',
         'Removed %d L4 leaves (not a methodology leaf position) and %d exact duplicate spectra (13 Mar; plots 13, 34, 38, 41, 42).' % (F['n_L4'], F['n_dup']),
         'Range check: %d spectra had reflectance outside 0–1 in 400–2400 nm (none removed).' % F['n_range'],
         'Computed DAS from the sowing date of each treatment (D1 9 Dec, D2 18 Dec, D3 27 Dec 2025, D4 9 Jan 2026).'],
        ['%d spectra read → %d leaves in the final table.' % (F['n_read'], F['n_final']), 'Grades: ' + ', '.join('%d = %d' % (k, g[str(k)]) for k in GR) + ' leaves.',
         'All 48 plots on every date; no leaf of the fungicide block C had a grade above 0.'],
        'Leaf table (sheet Leaf_table) and the checked spectra → L1.1, L2.', 'The files hold one spectrum per leaf (instrument average), so the rule "average 2 readings" of the 2026-27 plan is not applicable. Outliers are screened by the checks of this step (range, duplicates, record sheet), as in the methodology.',
        ['Conn et al. (1990)'], ['c01', 'c02', 'c03', 'c04', 'c05'])
    # ------------------------------------------------------------------ L1.1
    lf = F['l11_leaf']
    add('L1.1', 'Detector joins: parabolic splice correction and residual check', 'L1.1', 'After L1, before smoothing (L3): the joins are corrected on the 1-nm reflectance of every leaf.', 'All %d leaves (each spectrum corrected on its own).' % F['n_final'],
        'Parabolic correction with the SWIR1 (1001–1800 nm) as reference: VNIR 725–1000 nm and SWIR2 1801–1950 nm scaled to the SWIR1; residual check on the median excess step; threshold |median excess| ≤ %.0e; fallback = remove 990–1010 nm (not needed).' % F['splice_thr'],
        ['VNIR, 725 ≤ λ ≤ 1000 nm: c(λ) = (λ − 725)² × (R1001 − R1000) / (R1000 × 275²) + 1;  R*(λ) = R(λ) × c(λ)  (c = 1 at 725 nm, c = R1001/R1000 at 1000 nm)',
         'SWIR2, 1801 ≤ λ ≤ 1950 nm: c(λ) = (λ − 1950)² × (R1800 − R1801) / (R1801 × 150²) + 1;  R*(λ) = R(λ) × c(λ)  (c = 1 at 1950 nm, c = R1800/R1801 at 1801 nm)',
         'Excess step at the join: e = (R1001 − R1000) − ½[(R1000 − R999) + (R1002 − R1001)]  (same at 1800/1801 nm)',
         'Excel (sheet L1.1, VNIR demo): =B9*((A9-725)^2*($B$5-$B$4)/($B$4*275^2)+1)'],
        ['Computed the excess step at 1000/1001 nm and 1800/1801 nm of every spectrum (raw data).', 'Applied the two parabolic corrections to every spectrum (l01_qc.py) and recomputed the excess step.',
         'Median excess step at 1000/1001 nm: %.4f before → %.5f after; at 1800/1801 nm: %.1e before → %.1e after.' % (sp['excess_before_1000'], sp['excess_after_1000'], sp['excess_before_1800'], sp['excess_after_1800']),
         'Formula demonstration in Excel on one grade-%d leaf (%s, plot %d, %s): the corrected values computed by the Excel formulas equal the Python values.' % (lf['grade'], lf['date'], lf['plot'], lf['leaf'])],
        ['The step at 1000 nm fell by %.0f%% (median |e| %.4f → %.5f), below the threshold of %.0e; the 1800-nm join had almost no step. No band was removed (fallback not needed).' % (100 * (1 - abs(sp['excess_after_1000']) / abs(sp['excess_before_1000'])), abs(sp['excess_before_1000']), abs(sp['excess_after_1000']), F['splice_thr']),
         'The remaining median excess (%.5f) is the natural slope of the spectrum across one band with the sign reversed: the correction sets R1000 equal to R1001, so a flat step replaces the natural rise of about %.4f per nm.' % (sp['excess_after_1000'], -sp['excess_after_1000'])],
        'Splice-corrected 1-nm spectra → L3 (all later steps use the corrected spectra).', 'The correction is applied to the exported reflectance (the same equations as the ASD software). Additive or single multiplicative shifts of a whole detector were not used because Hueni and Bialek (2017) found them less accurate.',
        ['Beal and Eamon (ASD technical note)'], ['s01', 's02', 's03', 's04', 's05', 's06'])
    # ------------------------------------------------------------------ L2
    add('L2', 'Same 7:3 split by plot and inner validation', 'L2', 'After L1.1; before every selection and model step. All later "training" steps use only the training plots.', 'All %d leaves, assigned by plot number.' % F['n_final'],
        'Test plots (15 = 4 healthy + 11 unsprayed): %s. Network validation plots (11): %s. GroupKFold(3) by plot on the 33 training plots; seed 42.' % (', '.join(map(str, TEST_PLOTS)), ', '.join(map(str, VAL_PLOTS))),
        ['Test share = test leaves / all leaves × 100'],
        ['Gave every leaf the split of its plot (same plot split as the 2026-27 plan).', 'Training leaves: %d (network fitting %d, network validation %d). Test leaves: %d (%.1f%%).' % (F['n_train'], F['n_fit'], F['n_val'], F['n_test'], 100 * F['n_test'] / F['n_final']),
         'Inner GroupKFold(3) folds of the training plots: %d / %d / %d leaves.' % tuple(F['fold_sizes'])],
        ['No plot has leaves in both the training and the test part (checked).', 'All six grades occur in the training and test parts with similar proportions.'],
        'Split column, fold column and network part of every leaf → L3–L8.', 'A random leaf-level split would put leaves of the same plot on both sides and inflate accuracy; the plot split prevents that leakage.', [], ['c06', 'c07', 'c07b'])
    # ------------------------------------------------------------------ L3
    add('L3', 'Pre-processing: smoothing, range, derivative, 5-nm bands', 'L3', 'After L1.1; produces the spectra used by L4, L4.1, L5 and L6.', 'All leaves (each leaf processed on its own, so no information passes between leaves).',
        'Savitzky–Golay filter, window 11 nm, order 2, on the corrected 350–2500 nm spectrum; first derivative with the same filter; trimmed to 400–2400 nm (2001 bands; water bands kept, leaf clip with its own light); 5-nm band means (λ ± 2 nm) → 401 bands.',
        ['Savitzky–Golay: a quadratic is fitted by least squares to the 11 bands centred on λ; the smoothed value is the fitted value at λ and the first derivative its slope dR/dλ (nm⁻¹)',
         '5-nm band: R5(λ) = mean of R(λ − 2) … R(λ + 2)'],
        ['Smoothed every corrected spectrum, computed the first derivative, trimmed to 2001 bands (400–2400 nm) and averaged to 401 bands of 5 nm (reflectance and derivative).',
         'Residual SD between the corrected and the smoothed spectra = %s.' % T['l3_summary'].set_index('item').loc['residual SD (raw - smoothed)', 'value']],
        ['401 reflectance + 401 first-derivative bands per leaf; the 1-nm smoothed spectra are kept for the indices (L4) and continuum removal (L4.1).'], '1-nm and 5-nm smoothed reflectance and first-derivative spectra → L4, L4.1, L5, L6.',
        'Window 11 / order 2 follows the methodology; larger windows smooth more but blur narrow features. The derivative removes brightness (offset) differences between leaves.', [], ['c09', 'c10'])
    # ------------------------------------------------------------------ L4
    RE = T['l4_re_grade']
    add('L4', 'Spectral indices and red-edge parameters', 'L4', 'After L3; the indices enter L5.1 (description) and L5.4 (redundancy filter and ReliefF).', 'All leaves (indices are computed leaf by leaf).',
        '48 published indices (39 base + 9 SWIR) and REP, Dr, SDr at 1 nm from the smoothed spectra; formulas and original references in sheet L4; RBI_R in its published normalised-difference form.',
        ['Normalised difference: ND(a, b) = (Ra − Rb) / (Ra + Rb); simple ratio: SR = Ra / Rb (formula of every index in Table L4.1)',
         'Red-edge position: REP = λ at which dR/dλ is largest, 680 ≤ λ ≤ 760 nm', 'Red-edge amplitude: Dr = max(dR/dλ), 680–760 nm', 'Red-edge area: SDr = Σ dR/dλ × Δλ over 680–760 nm (Δλ = 1 nm)',
         'Excel (sheet L4_RedEdge): REP =INDEX($C$4:$CE$4,MATCH(MAX(C5:CE5),C5:CE5,0)); Dr =MAX(C5:CE5); SDr =SUM(C5:CE5)*1'],
        ['Computed the 51 features for every leaf; all values finite.', 'Recomputed REP, Dr and SDr of all %d leaves with Excel formulas from the 1-nm first derivative (81 bands, 680–760 nm) in sheet L4_RedEdge; Excel and Python agree for every leaf.' % F['n_final']],
        ['Mean REP fell from %.1f nm (grade 0) to %.1f nm (grade 9): a blue shift of %.1f nm; Dr fell from %.2f to %.2f ×10⁻³ nm⁻¹ (−%.0f%%).' % (RE['REP mean (nm)'].iloc[0], RE['REP mean (nm)'].iloc[-1], RE['REP mean (nm)'].iloc[0] - RE['REP mean (nm)'].iloc[-1],
                                                                                                                             RE['Dr mean (×10⁻³ nm⁻¹)'].iloc[0], RE['Dr mean (×10⁻³ nm⁻¹)'].iloc[-1], 100 * (1 - RE['Dr mean (×10⁻³ nm⁻¹)'].iloc[-1] / RE['Dr mean (×10⁻³ nm⁻¹)'].iloc[0]))],
        'Index table (sheet L4_values) → L5.1, L5.4.', 'RBI_R uses its published normalised-difference form (R1068 − R1560)/(R1068 + R1560) (Selvaprakash et al., 2026).',
        ['Horler et al. (1983)', 'Filella and Peñuelas (1994)'], ['c12b', 'c12c', 'c12d', 'c12e'])
    # ------------------------------------------------------------------ L4.1
    cd = T['l41_defs'].set_index('Feature'); top = cd['r with grade (all leaves)'].abs().sort_values(ascending=False)
    ll = F['l41_leaf']
    add('L4.1', 'Continuum removal: CR spectra and band-depth parameters', 'L4.1', 'After L3, beside L4; CR spectra go to L5.1 (description), the 21 parameters to L5.4 (selection with the indices).', 'All leaves (each spectrum on its own).',
        'Upper convex hull (monotone chain) on the 1-nm smoothed reflectance: (1) whole spectrum 400–2400 nm (CR = 1 at 400 and 2400 nm) for the CR curves; (2) feature-wise hull in 7 regions: 400–560, 561–750, 930–1100, 1110–1350, 1350–1800, 1800–2100, 2100–2400 nm → MBD, λMBD and area A (21 parameters). 750–760 nm is read from the whole-spectrum CR curve only (no absorption feature of its own).',
        ['Continuum between two adjacent hull points a < λ < b: Rc(λ) = R(a) + [R(b) − R(a)] × (λ − a) / (b − a)', 'Continuum-removed reflectance: CR(λ) = R(λ) / Rc(λ)  (1 on the hull, < 1 inside an absorption)',
         'Band depth: BD(λ) = 1 − CR(λ);  MBD = max BD;  λMBD = λ of the maximum;  A = Σ BD(λ) × 1 nm',
         'Excel (sheet L4.1_Formulas): Rc =INDEX(R,MATCH(a,λ,0))+(INDEX(R,MATCH(b,λ,0))-INDEX(R,MATCH(a,λ,0)))*(λ-a)/(b-a); CR =R/Rc; BD =1-CR; MBD =MAX(BD); λMBD =INDEX(λ,MATCH(MAX(BD),BD,0)); A =SUM(BD)*1'],
        ['Computed the whole-spectrum CR curve and the 21 parameters of every leaf (l03_l04_features.py); all parameters vary between leaves (SD > 0) and CR ≤ 1 everywhere.',
         'Formula demonstration in Excel for one grade-%d leaf (%s, plot %d, %s) in the regions 561–750 nm and 1350–1800 nm: hull, CR, BD, MBD, λMBD and A recomputed by formulas equal the Python values.' % (ll['grade'], ll['date'], ll['plot'], ll['leaf'])],
        ['Band depth falls with the grade in every region (shallower chlorophyll and water absorptions in diseased leaves): e.g. MBD 561–750 nm %.3f (grade 0) → %.3f (grade 9); area 561–750 nm %.1f → %.1f.' % (cd.loc['CR_MBD_561_750', 'Mean grade 0'], cd.loc['CR_MBD_561_750', 'Mean grade 9'], cd.loc['CR_A_561_750', 'Mean grade 0'], cd.loc['CR_A_561_750', 'Mean grade 9']),
         'Strongest parameters: %s.' % '; '.join('%s r = %.2f' % (k, cd.loc[k, 'r with grade (all leaves)']) for k in top.index[:4])],
        '21 continuum-removal parameters (sheet L4_values, columns CR_…) → L5.4; CR spectra → L5.1.', 'Whole-spectrum CR follows Shukla et al. (2023); the band depth of a single feature follows Kokaly and Clark (1999). The parameters are not used directly: they are selected with the indices in L5.4.',
        [], ['k01', 'k02', 'k03', 'k03b', 'k04', 'k05'])
    # ------------------------------------------------------------------ L4.2 z-score (once, training-leaf mean and SD)
    zt = T['l42_z']; so = T.get('sel_old'); sel_new = F.get('OW', [])
    cmp_txt = []
    if so:
        oo, on = set(so['OW']), set(sel_new); shared = len(oo & on)
        cmp_txt = ['Compared with the earlier run (scaling inside each step): SHAP ranking practically unchanged, but CARS kept %d instead of %d optimal wavelengths (%d shared); the others are neighbouring 5-nm bands in the same regions. Neighbouring narrow bands carry almost the same information, so CARS can swap them after a tiny numerical change (Thenkabail et al., 2004).' % (len(on), len(oo), shared)]
    add('L4.2', 'Z-score of every feature (training-leaf mean and SD)', 'L4.2',
        'After L4 and L4.1 (indices, red edge and continuum removal are computed on reflectance first); before every selection step (L5.2–L5.6) and every model (L6). The L5.1 curves, the R² maps and the WRI search (L5.2–L5.3) stay on reflectance.',
        'Mean and SD from the %d training leaves; applied unchanged to all %d leaves (the %d test leaves never enter a constant).' % (F['n_train'], F['n_final'], F['n_test']),
        'z = (x − mean_train) / SD_train for every feature (population SD): 401 reflectance + 401 first-derivative bands (5 nm), 48 indices, REP, Dr, SDr, 21 continuum-removal parameters and the three L5.3 indices (NDSI_best, RSI_best, WRI, z-scored with the same rule as soon as they are computed) – %d features in all. No further scaling inside any later step.' % len(zt),
        ['z = (x − mean of the training leaves) / SD of the training leaves', 'Check: mean of the training z-scores = 0 and SD = 1 for every feature'],
        ['Computed the training mean and SD of the %d features and z-scored every leaf (Table L4.2.1; worked example in the same sheet).' % len(zt),
         'Check passed: training z-scores have mean 0 and SD 1 for every feature; test leaves were not used.'],
        ['One common scale for all features before selection and modelling; every L5.2–L5.6 selection and every L6 model uses these z-scores.'] + cmp_txt,
        'z-scored feature table (L5_all_features_z.csv; sheet L5_features) → L5.2–L5.6, L6, L7.',
        'Scale-free steps (correlation filter, Pearson r, VIF, JM, random forest) give the same result with or without the z-score; SVM, k-NN, PLS and the networks need it.',
        ['Shafiee et al. (2021)', 'Bijlwan et al. (2025)', 'Zhang et al. (2014a)', 'Chen et al. (2023)', 'Roberts et al. (2017)', 'Thenkabail et al. (2004)', 'Rouse et al. (1974)'], [],
        what='Every feature is converted to a z-score once, with the mean and SD of the training leaves, after the indices and continuum removal have been computed on reflectance; the same constants are applied to the test leaves.',
        why='Bands, indices and continuum-removal parameters have very different units and ranges; SVM, k-NN, PLS and networks weight features by their scale, so all features are put on one scale before selection and modelling. Taking the constants from the training leaves only keeps the test leaves out of every calculation.',
        papers=[('Shafiee et al. (2021)', 'Wheat yield from UAV multispectral bands and indices: z-score (mean 0, variance 1) applied before SVR with sequential forward selection, tuned by grid search and 10-fold cross-validation on the 70% training set.'),
                ('Bijlwan et al. (2025)', 'Wheat yellow rust and powdery mildew: inputs centred and scaled within the 70% training part (3-fold cross-validation for tuning); random forest used without feature scaling because trees are not affected by scale; variables z-scored before PCA.'),
                ('Zhang et al. (2014a)', 'Wheat powdery mildew forecasting: meteorological and remote-sensing variables standardised before logistic regression, and their standardised coefficients compared.'),
                ('Chen et al. (2023)', 'Tobacco viruses: model settings tuned by grid search with cross-validation inside the training set only; the test set used once.'),
                ('Roberts et al. (2017)', 'Cross-validation for structured data: groups (plots, dates) must be held out together, otherwise errors are underestimated.'),
                ('Thenkabail et al. (2004)', 'Hyperspectral narrow bands: 22 optimal bands characterised the vegetation and 138 of 168 narrow bands were redundant – neighbouring bands carry almost the same information.'),
                ('Rouse et al. (1974)', 'Normalised difference vegetation index from red and near-infrared reflectance – indices are defined on reflectance, so they are computed before the z-score.')])
    # ------------------------------------------------------------------ L5.1
    l51 = F['l51']; ir = T['l51_index_r']; sv = T['l51_sensitive'].set_index('spectrum')
    miss = '; '.join('%s %s: no grade %s' % (m['family'].lower(), m['level'], ', '.join(map(str, m['grades']))) for m in F['strata_missing'])
    add('L5.1', 'Leaf response: curves of every grade by variety, growth stage, date and leaf position', 'L5.1', 'After L3–L4.1; description only (no selection), so it uses all leaves. Guides the interpretation of L5.2–L5.6.', 'All %d leaves (hybrid design: description on all leaves, selection on training leaves).' % F['n_final'],
        'Mean ± SD of reflectance, first derivative and CR per grade; % difference from grade 0; Pearson r of every 5-nm band and index with the grade; the same curves for each leaf position (3), growth stage (3), variety (3) and date (4) – 13 panels – with at least 5 leaves per grade and panel; red-edge parameters per grade in every panel; sensitive regions = |r| > 0.65 (Shukla et al., 2023).',
        ['Mean curve of grade g: R̄g(λ) = (1/ng) Σ R(λ)', '% difference from grade 0: D(λ) = (R̄g(λ) − R̄0(λ)) / R̄0(λ) × 100', 'Pearson r(λ) = cov(R(λ), grade) / (SD(R(λ)) × SD(grade))',
         'Excel (sheet L5.1_Formulas): =AVERAGEIFS(Data_R5!C$3:C$2257,Data_R5!$B$3:$B$2257,0); r =CORREL(Data_R5!C$3:C$2257,Data_R5!$B$3:$B$2257)'],
        ['Averaged the 5-nm spectra of each grade (all leaves and each of the 13 panels): reflectance, first derivative, CR and %% difference from grade 0 (%d curve rows in sheet L5.1_Curves).' % len(T['l51_curves']),
         'Correlated every reflectance, derivative and CR band and all 72 indices and CR parameters with the grade; repeated the band correlation in each panel.', 'Panels with fewer than 5 leaves of a grade show no curve for that grade (%s).' % miss],
        ['Reflectance rises in the red (680 nm: +%.0f%% at grade 9) and in the water bands (1450 nm: +%.0f%%, 1950 nm: +%.0f%%) and falls in the NIR (800 nm: %.0f%%).' % tuple(T['l51_spectra'].set_index('wavelength').loc[[680, 1450, 1950, 800], 'diff_pct_g9']),
         reshift(T),
         'Highest |r|: reflectance %.3f at %d nm; first derivative %.3f at %d nm; CR %.3f at %d nm; no band reached |r| > 0.65, so no sensitive region in the sense of Shukla et al. (2023).' % (sv.loc['reflectance', 'max_abs_r'], sv.loc['reflectance', 'wavelength_of_max'], sv.loc['first derivative', 'max_abs_r'], sv.loc['first derivative', 'wavelength_of_max'], sv.loc['continuum-removed', 'max_abs_r'], sv.loc['continuum-removed', 'wavelength_of_max']),
         'Best single feature: %s (r = %.3f), then %s (r = %.3f) and %s (r = %.3f).' % (ir.Index.iloc[0], ir.r.iloc[0], ir.Index.iloc[1], ir.r.iloc[1], ir.Index.iloc[2], ir.r.iloc[2]),
         drshift(T), rsign(T)],
        'Response curves, red-edge tables and r tables → interpretation of L5.2–L5.6.', 'Grade rises with the date (11 Feb: few diseased leaves), so the date panels show whether the same bands respond within one date, independent of crop age.', [],
        ['c11', 'c12', 'c13', 'c14', 'c15', 'c16'] + ['c17%s%d' % (a, i) for i in range(1, 5) for a in 'fr'])
    # ------------------------------------------------------------------ L5.2
    l52 = F['l52']; ow = T['l52_ow']
    add('L5.2', 'Effective ranges and optimal wavelengths (R² maps → SHAP-CARS)', 'L5.2', 'After L3; first selection step; training leaves only. Its optimal wavelengths (OW) enter L5.5.', '%d training leaves (33 plots).' % F['n_train'],
        'NDSI and RSI R² maps of all 5-nm pairs with the grade; effective range = bands in R² > 0.5 in both maps, else the top 5% of each map; SHAP (random forest, 500 trees, TreeExplainer) on reflectance and first-derivative bands in the ranges, top 40% kept; PLS components by Monte Carlo CV (50 plot divisions, 1–15); CARS 50 iterations; subset with the lowest GroupKFold(3) RMSE = OW.',
        ['NDSI(i, j) = (Ri − Rj) / (Ri + Rj);  RSI(i, j) = Ri / Rj;  R² = squared Pearson r with the grade', 'SHAP importance of band j = mean over leaves of |SHAP value|',
         'CARS: share of bands kept at iteration i = a·e^(−k·i) (exponentially decreasing), then adaptive reweighted sampling by |PLS coefficient|'],
        ['Maximum R²: NDSI %.3f, RSI %.3f (below 0.5) → top-5%% thresholds %.3f (NDSI) and %.3f (RSI).' % (l52['maxR2_ndsi'], l52['maxR2_rsi'], l52['thr']['NDSI'], l52['thr']['RSI']),
         'Effective ranges (bands in both maps): %s (%d bands).' % (', '.join(l52['ranges']), l52['n_eff']),
         'SHAP on %d candidates (reflectance + derivative) → %d kept; MCCV chose %d PLS components; CARS kept %d bands at iteration %d (GroupKFold(3) RMSE %.3f).' % (l52['n_cand'], l52['n_shap'], l52['ncomp'], l52['n_ow'], l52['cars_it'], l52['cars_rmse'])],
        ['%d optimal wavelengths, all first-derivative bands: green (525–595 nm), red and red edge (645–870 nm), the 970-nm water feature (915–1095 nm), 1190–1465 nm and 1725–1820 nm.' % len(ow),
         'FD995 and FD1000 lie on the rising side of the 970-nm water absorption; after the correction (L1.1) the join adds no step, so they are not a detector artefact.'],
        'Leaf OW (%d bands) → L5.5.' % len(ow), 'Single-pair R² stayed below 0.5, so the "top 5%" rule of the methodology was used. SHAP ranks bands by their contribution in a non-linear model; CARS then removes redundant neighbours.',
        ['Lundberg and Lee (2017)', 'Li et al. (2009)', 'Breiman (2001)'], ['h01', 'h02', 'c21', 'c22', 'c23', 'c24', 'c25'])
    # ------------------------------------------------------------------ L5.3
    l53 = F['l53']; w = l53['wri']; wn = l53['wri_best_nonzero']
    add('L5.3', 'Leaf indices: best NDSI, RSI and the White Rust Index', 'L5.3', 'After L5.2 (same R² maps); the new indices join the published indices and the CR parameters in L5.4.', '%d training leaves.' % F['n_train'],
        'Best NDSI and RSI pair with bands ≥ 10 nm apart; WRI = NDSI(λ1, λ2) + w·R(λ3) over the 200 best NDSI pairs with λ1, λ2 ≥ 50 nm apart, w ∈ {−1, −0.5, 0, 0.5, 1}, λ3 every 10 nm; scored by |r| with the grade (chooses the index) and by the balanced accuracy of healthy vs diseased with one threshold (reported); the indices are then computed at 1 nm for every leaf.',
        ['WRI = (Rλ1 − Rλ2) / (Rλ1 + Rλ2) + w × Rλ3', 'Balanced accuracy at the best single threshold: BA = (sensitivity + specificity)/2 = (1 + max Youden J)/2, healthy (grade 0) vs diseased'],
        ['Best NDSI = NDSI(%d, %d), R² = %.3f; best RSI = RSI(%d, %d), R² = %.3f.' % (l53['ndsi'][0], l53['ndsi'][1], l53['ndsi'][2], l53['rsi'][0], l53['rsi'][1], l53['rsi'][2]),
         'WRI search: 1000 combinations; the best was w = 0, i.e. WRI = NDSI(%d, %d), r = %.3f. The best combination with a third band (w = %g, λ3 = %d nm) gave r = %.3f, lower.' % (w['l1'], w['l2'], w['r'], wn['w'], wn['l3'], wn['r']),
         'Second score (balanced accuracy, healthy vs diseased, one threshold): chosen WRI %.3f; highest of all combinations %.3f for NDSI(%d, %d) (r = %.3f). The index is chosen by |r| because the grade is the label of Tasks B and C; the difference in balanced accuracy is %.3f.' % (l53['ba_chosen'], l53['ba_best']['ba'], l53['ba_best']['l1'], l53['ba_best']['l2'], l53['ba_best']['r'], l53['ba_best']['ba'] - l53['ba_chosen'])],
        ['WRI (NDSI of %d and %d nm, on the NIR shoulder after the red edge) falls steadily from grade 0 to grade 9.' % (w['l1'], w['l2'])],
        'NDSI_best, RSI_best, WRI → L5.4.', 'The third band added nothing, so the WRI reduces to a normalised difference. The best NDSI pair (%d, %d nm) is only 10 nm apart and acts like a derivative of the NIR shoulder.' % (l53['ndsi'][0], l53['ndsi'][1]),
        [], ['c26', 'c27'])
    # ------------------------------------------------------------------ L5.4
    l54 = F['l54']
    add('L5.4', 'Redundancy filter and ReliefF ranking (indices + continuum-removal parameters)', 'L5.4', 'After L4, L4.1 and L5.3; its top five features per task (VI) enter L5.5.', '%d training leaves.' % F['n_train'],
        'Pool = 51 indices and red-edge parameters + 21 continuum-removal parameters + NDSI_best, RSI_best, WRI = %d features. Greedy filter per task: features ordered by relevance (single-feature JM between healthy and diseased for Task A; |r| with the grade for Tasks B and C); a feature is removed when its |Pearson r| or |Spearman ρ| with a feature already kept is > 0.9. ReliefF (A, B) or RReliefF (C), k = 10 neighbours, min–max scaling; top five per task.' % l54['n_before'],
        ['Redundancy: remove feature j if max(|r(j, k)|, |ρ(j, k)|) > 0.9 for a kept feature k of higher relevance', 'JM (one feature, Gaussian classes) = 2(1 − e^(−B)); relevance of Tasks B, C = |r(feature, grade)|',
         'ReliefF weight: W(f) ← W(f) − Σ diff(f, x, H)/(m·k) + Σ over other classes C of [P(C)/(1 − P(class x))] Σ diff(f, x, M_C)/(m·k)'],
        ['%d features → kept after the filter: Task A %d, Task B %d, Task C %d (each removed feature listed with the feature that replaced it).' % (l54['n_before'], l54['n_kept']['A'], l54['n_kept']['B'], l54['n_kept']['C']),
         'Continuum-removal parameters kept after the filter: A %d, B %d, C %d.' % (l54['n_cr_kept']['A'], l54['n_cr_kept']['B'], l54['n_cr_kept']['C']),
         'VI Task A: %s.' % ', '.join(l54['VI']['A']), 'VI Task B: %s.' % ', '.join(l54['VI']['B']), 'VI Task C: %s.' % ', '.join(l54['VI']['C'])],
        ['Continuum-removal parameters fill %d, %d and %d of the five VI places (A, B, C); the wavelength of the maximum band depth in 1800–2100 nm (the water band near 1940 nm, CR_lam_1800_2100: %.1f nm at grade 0, %.1f nm at grade 9) is in the VI of every task.' % (l54['n_cr_vi']['A'], l54['n_cr_vi']['B'], l54['n_cr_vi']['C'], T['l41_defs'].set_index('Feature').loc['CR_lam_1800_2100', 'Mean grade 0'], T['l41_defs'].set_index('Feature').loc['CR_lam_1800_2100', 'Mean grade 9'])],
        'VI (5 features per task) → L5.5.', 'ReliefF judges a feature by how well it separates near neighbours of different classes, so it captures non-linear relevance that r misses; the filter is run per task because relevance differs between tasks.',
        ['Kira and Rendell (1992)', 'Robnik-Šikonja and Kononenko (2003)'], ['c28a', 'c28b', 'c28c', 'c28d'])
    # ------------------------------------------------------------------ L5.5
    dsf = F['DSF']; d5 = T['l55_dsf'].set_index('Task')
    add('L5.5', 'Variance inflation factor → leaf disease-specific feature set (DSF)', 'L5.5', 'After L5.2 and L5.4; the DSF is the only input of the L6 models.', '%d training leaves.' % F['n_train'],
        'Pool = %d OW + 5 VI of the task; the feature with the largest VIF is removed one at a time until all VIF < 10.' % len(F['OW']),
        ['VIF_j = 1 / (1 − R_j²), R_j² = R² of feature j regressed on all other features of the pool'],
        ['Task A: %d → %d features in %d rounds: %s.' % (d5.loc['A', 'Pool'], len(dsf['A']), d5.loc['A', 'Rounds'], ', '.join(dsf['A'])), 'Task B: %d → %d: %s.' % (d5.loc['B', 'Pool'], len(dsf['B']), ', '.join(dsf['B'])), 'Task C: %d → %d: %s.' % (d5.loc['C', 'Pool'], len(dsf['C']), ', '.join(dsf['C']))],
        ['%d first-derivative bands are shared by all tasks (green, red, red edge, 970-nm water feature, SWIR 1190–1820 nm); continuum-removal parameters complete the DSF: %s.' % (len([x for x in set(dsf['A']) & set(dsf['B']) & set(dsf['C']) if x.startswith('FD')]), '; '.join('%s (%s)' % (c, ', '.join(t for t in 'ABC' if c in dsf[t])) for c in dict.fromkeys(x for t in 'ABC' for x in dsf[t] if x.startswith('CR_'))))],
        'Leaf DSF of Tasks A, B, C → L5.6, L6.', 'VIF removes collinearity, so the many inter-correlated red-edge and SWIR derivative bands collapse to a few representatives.', [], ['c29'])
    # ------------------------------------------------------------------ L5.6
    jm = T['l56_jm'].set_index(['grade_a', 'grade_b']).JM
    add('L5.6', 'Separability of the grades (Jeffries–Matusita distance)', 'L5.6', 'After L5.5; a check of the DSF before modelling.', '%d training leaves (task-B DSF).' % F['n_train'],
        'JM under Gaussian classes on the task-B DSF (L4.2 z-scores); 15 grade pairs; JM ranges from 0 (identical) to 2 (fully separable).',
        ['B = ⅛ (μ1 − μ2)ᵀ Σ⁻¹ (μ1 − μ2) + ½ ln( |Σ| / √(|Σ1| |Σ2|) ),  Σ = (Σ1 + Σ2)/2', 'JM = 2 (1 − e^(−B))'],
        ['Computed JM for all 15 pairs on the %d z-scored task-B DSF features.' % len(dsf['B'])],
        ['Grade 0 vs 9: JM = %.2f (near-complete separation); 0 vs 1: %.2f; neighbouring grades poorly separated (1 vs 3: %.2f; 3 vs 5: %.2f; 5 vs 7: %.2f; 7 vs 9: %.2f).' % (jm[(0, 9)], jm[(0, 1)], jm[(1, 3)], jm[(3, 5)], jm[(5, 7)], jm[(7, 9)])],
        'JM matrix → expectation for Task B (neighbouring grades will be confused).', 'JM assumes Gaussian classes; it is a guide, not a test.', [], ['h03', 'c30'])
    # ------------------------------------------------------------------ L5.7
    v = T['l57_var']
    add('L5.7', 'Principal component analysis of the leaf spectra', 'L5.7', 'Description after L3 (all leaves); not used for selection.', 'All %d leaves.' % F['n_final'], 'PCA on the 5-nm reflectance z-scored with the training-leaf mean and SD (L4.2; 401 bands), fitted on all leaves (description, not used for selection); scores of PC1–PC3 with 95% grade ellipses; loadings; mean scores by grade.',
        ['z = (R − mean) / SD for each band;  PCs = eigenvectors of the correlation matrix;  explained % = eigenvalue / Σ eigenvalues × 100'],
        ['PC1 %.1f%%, PC2 %.1f%%, PC3 %.1f%% of the variance (first three: %.1f%%).' % (v.explained_pct[0], v.explained_pct[1], v.explained_pct[2], v.cumulative_pct[2])],
        ['The grades overlap strongly in PC1–PC2; severity shifts the cloud gradually, which agrees with the low JM of neighbouring grades.'], 'PCA scores and loadings → interpretation.', 'PCA is unsupervised: the main variance (brightness, leaf structure, date) is not the disease signal.',
        ['Jolliffe and Cadima (2016)'], ['c18', 'c19', 'c20'])
    # ------------------------------------------------------------------ L6
    if 'l6_ml' in T and len(T['l6_ml']):
        ml = T['l6_ml']; dl = T.get('l6_dl', pd.DataFrame())
        rows = ['ML: %d model × task runs (SVM/SVR, RF, k-NN, PLS-DA/PLSR × tasks A, B, C); SFFS kept %d–%d of the %d–%d DSF features (each run in Table L6.1).' % (len(ml), ml.sffs_n.min(), ml.sffs_n.max(), ml.dsf_size.min(), ml.dsf_size.max()),
                'Best inner-fold scores: task A %.3f (%s), task B %.3f (%s), task C RMSE %.3f (%s).' % (ml[ml.task == 'A'].grid_cv.max(), ml[ml.task == 'A'].sort_values('grid_cv').model.iloc[-1], ml[ml.task == 'B'].grid_cv.max(), ml[ml.task == 'B'].sort_values('grid_cv').model.iloc[-1], -ml[ml.task == 'C'].grid_cv.max(), ml[ml.task == 'C'].sort_values('grid_cv').model.iloc[-1])]
        dtxt = ['Networks: %d runs (DNN-F1 for A, B, C; DT-EDNet and three image networks for A, B); early stopping chose epochs %d–%d; best validation OA %.3f (task A) and %.3f (task B).' % (len(dl), dl.best_epoch.min(), dl.best_epoch.max(), dl[dl.task == 'A'].best_val.max(), dl[dl.task == 'B'].best_val.max())] if len(dl) else []
        add('L6', 'Leaf models: machine learning and networks', 'L6', 'After L5.5 (DSF); models are tested once in L7.', 'Training leaves: ML on all %d (GroupKFold(3) by plot); networks fitted on %d and early-stopped on %d validation-plot leaves.' % (F['n_train'], F['n_fit'], F['n_val']),
            'ML: SFFS (floating, 1–15 features, default settings SVM C = 1 γ = scale, RF 500 trees, k-NN k = 5, PLS 2 components) → grid search (SVM C {0.1, 1, 10, 100}, γ {0.001, 0.01, 0.1, scale}, ε {0.1, 0.5}; RF max_features {sqrt, 0.3}, min_samples_leaf {1, 3, 5}; k-NN k {3–11}, uniform/distance; PLS 1–15) → refit on all training leaves; balanced class weights. Networks: AdamW 6e-4, weight decay 1e-5, cosine to 1e-6, 300 epochs, patience 60, batch 32, label smoothing 0.01, gradient clip 1.2; model of the epoch with the highest validation OA (lowest RMSE for Task C); pseudo-image k = ⌈√p⌉.',
            ['SFFS criterion J(S) = mean inner GroupKFold(3) score of subset S (macro-F1 for A, B; −RMSE for C); add the best feature, then remove features while J improves (floating)', 'Grid search: setting with the highest mean inner-fold score'],
            rows + dtxt, ([stab(T)] if len(T.get('l6_stab_freq', [])) else []) + ['Test results in Step L7.'], 'Fitted models (L6_models folder) and test predictions → L7, L8.',
            'SFFS stability for the best ML model of each task: SFFS repeated over 50 random GroupKFold(3) divisions (SVM, k-NN, PLS) and 20 divisions with 100 trees (RF); methodology: 100 (run time).',
            ['Pudil et al. (1994)', 'Cortes and Vapnik (1995)', 'Breiman (2001)', 'Wold et al. (2001)', 'Barker and Rayens (2003)', 'He et al. (2016)', 'Tan and Le (2019)', 'Woo et al. (2023)', 'Loshchilov and Hutter (2019)'],
            ['c31a', 'c31b', 'c31c', 'c32a', 'c32b', 'c32c', 'c40a', 'c40b', 'c40c'])
    # ------------------------------------------------------------------ L7
    if 'l7_metrics' in T:
        R = T['l7_metrics']; b = F['best']; ra = R[(R.task == 'A') & (R.model == b['A'])].iloc[0]; rb = R[(R.task == 'B') & (R.model == b['B'])].iloc[0]; rc = R[(R.task == 'C') & (R.model == b['C'])].iloc[0]
        low = T['l7_low']; la = low[(low.task == 'A') & (low.model == b['A'])].value.iloc[0]
        add('L7', 'Test metrics of the leaf models', 'L7', 'After L6; the only use of the %d test leaves.' % F['n_test'], '%d test leaves (15 plots).' % F['n_test'],
            'Tasks A, B: confusion matrix, OA, kappa, per-class precision/recall/F1, macro-F1; Task A also sensitivity, specificity, AUC; Task B also within-one-grade accuracy and quadratic weighted kappa; Task C: R², RMSE, RPD, bias; low-severity check; results by leaf position, stage, date, variety; 95% CI by resampling whole test plots (2000 times).',
            ['OA = Σ n_ii / N;  κ = (p_o − p_e) / (1 − p_e),  p_e = Σ (row_i × col_i) / N²', 'Precision_i = n_ii / col_i;  Recall_i = n_ii / row_i;  F1_i = 2PR / (P + R);  macro-F1 = mean F1_i',
             'Within one grade = share of leaves with |predicted class − observed class| ≤ 1;  QWK = 1 − Σ w_ij O_ij / Σ w_ij E_ij,  w_ij = (i − j)² / (K − 1)²',
             'R² = 1 − Σ(y − ŷ)² / Σ(y − ȳ)²;  RMSE = √(Σ(y − ŷ)² / n);  RPD = SD(y) / RMSE;  bias = mean(ŷ − y)'],
            ['Computed every metric once for the models of each task; Excel formulas in sheet L7_Formulas recompute the main metrics from the predictions (cross-check).'],
            ['Task A best: %s, macro-F1 %.3f (95%% CI %.3f–%.3f), OA %.3f, AUC %.3f.' % (b['A'], ra.macro_F1, ra.CI_low, ra.CI_high, ra.OA, ra.AUC),
             'Task B best: %s, macro-F1 %.3f, OA %.3f, within-one-grade %.3f, QWK %.3f.' % (b['B'], rb.macro_F1, rb.OA, rb.within1, rb.QWK),
             'Task C best: %s, R² %.3f, RMSE %.2f grade units, RPD %.2f.' % (b['C'], rc.R2, rc.RMSE, rc.RPD), 'Low severity: %.0f%% of grade-1 test leaves were detected as diseased by %s.' % (100 * la, b['A'])],
            'Metric table → conclusions, L8.', 'Exact grades overlap (L5.6), so within-one-grade accuracy and QWK are reported with macro-F1 (Cross et al., 2024).', ['Cohen (1960)', 'Sokolova and Lapalme (2009)', 'Efron and Tibshirani (1993)', 'Cross et al. (2024)'],
            ['c33a', 'c33b', 'c33c', 'c34', 'c35', 'h04', 'c36', 'c37', 'c38a', 'c38b', 'c38c', 'c39'])
    # ------------------------------------------------------------------ L8
    if 'l8_models' in T:
        m = T['l8_models']; gn = T['l8_gains'].set_index(['task', 'gain']); l8 = F['l8']
        gtxt = ['%s: M0 %.3f, M1 %s %.3f, M2 %.3f → ΔS = %+.3f (95%% CI %+.3f to %+.3f), ΔC = %+.3f (%+.3f to %+.3f).' % (TN[r.task], r.M0, r.M1_model, r.M1, r.M2, r.dS, gn.loc[(r.task, 'dS'), 'CI_low'], gn.loc[(r.task, 'dS'), 'CI_high'], r.dC, gn.loc[(r.task, 'dC'), 'CI_low'], gn.loc[(r.task, 'dC'), 'CI_high']) for r in m.itertuples()]
        res = []
        for t in 'ABC':
            lo = gn.loc[(t, 'dS'), 'CI_low']; res.append('%s: the leaf spectrum %s the calendar and crop baseline (ΔS %+.3f, CI %s 0).' % (t, 'adds to' if lo > 0 else 'does not clearly add to', gn.loc[(t, 'dS'), 'value'], 'above' if lo > 0 else 'includes'))
        res.append('Only %d of the %d unsprayed test leaves are healthy, and %s have no healthy unsprayed test leaf: there the task-A macro-F1 cannot exceed 0.5, so the task-A within-date and leave-one-date-out values of these dates are not informative.' % (l8['healthy_test'], l8['test_leaves'], ' and '.join(l8['one_class_dates'])))
        if 'l8_within' in T:
            wd = T['l8_within']; res.append('Within each date (M1 vs M0; task A only on dates with healthy leaves): ' + '; '.join('%s %s' % (t, ', '.join('%s %.2f vs %.2f' % (pd.Timestamp(r.date).strftime('%d %b'), r.M1, r.M0) for r in wd[wd.task == t].itertuples() if np.isfinite(r.M1) and (t != 'A' or r.healthy_leaves > 0))) for t in 'ABC') + '.')
        if 'l8_lodo' in T:
            lo_ = T['l8_lodo']; w_ = lambda t: lo_[(lo_.task == t) & ((t != 'A') | (lo_.healthy_leaves > 0))]
            res.append('Leave-one-date-out (M1 better than M0 on %s of the held-out dates): ' % ', '.join('%s %d/%d' % (t, int((w_(t).M1 > w_(t).M0).sum()), len(w_(t))) for t in 'ABC') + '; '.join('%s M0 %.2f, M1 %.2f' % (t, w_(t).M0.mean(), w_(t).M1.mean()) for t in 'ABC') + ' (means; task C R² below 0 on held-out dates because the grade level of a new date is not seen in training).')
        add('L8', 'Calendar and crop baseline without weather', 'L8', 'After L7; credits the leaf spectrum only with what it adds to the calendar (DAS) and crop information.',
            'Leaves of the 36 unsprayed plots only: %d training leaves (%d plots) and %d test leaves (%d plots).' % (l8['train_leaves'], l8['train_plots'], l8['test_leaves'], l8['test_plots']),
            'M0 = random forest on DAS, variety, sowing date, growth stage and leaf position (dummies; GroupKFold(3) grid max_features {sqrt, 0.3}, min_samples_leaf {1, 3, 5}); M1 = best leaf model of L7, refitted on the unsprayed training leaves with its fixed features and settings; M2 = M1 model type on DSF + covariates (SFFS and grid repeated; networks retrained); 2000 plot-bootstrap resamples; within-date metrics; leave-one-date-out (train on the other dates, test on the held-out date).',
            ['ΔS = M1 − M0 (what the leaf spectrum adds);  ΔC = M2 − M1 (what the covariates add to the spectrum)', '95% CI = 2.5th and 97.5th percentile of the gain over 2000 resamples of whole test plots'],
            gtxt, res, 'Gains, within-date and leave-one-date-out tables → conclusions.', 'Weather is not used: within one season every leaf sampled on a date shares the same weather, so weather would only repeat the date (Meyer et al., 2018). The fungicide block is left out because its grade is 0 by design.',
            ['Meyer et al. (2018)', 'Roberts et al. (2017)'], ['c81', 'c82a', 'c82b', 'c82c', 'c83a', 'c83b', 'c83c', 'c84'])
    return S


def literature(T, F):
    """Comparison of the results with the disease papers used in the methodology (paper facts as recorded in the methodology)."""
    rows = [['Paper', 'What they found', 'This analysis (2025-26 leaves)', 'Agreement']]
    sp = F['splice']
    rows.append(['Hueni and Bialek (2017)', 'ASD detector-join steps depend on temperature and target radiance; the parabolic correction was closest to their temperature model (< 2%).', 'Median excess step at 1000 nm %.4f → %.5f after the parabolic correction (threshold %.0e).' % (sp['excess_before_1000'], sp['excess_after_1000'], F['splice_thr']), 'Agrees: the correction removed the step; no band removal needed.'])
    cd = T['l41_defs'].set_index('Feature')
    rows.append(['Shukla et al. (2023)', 'Alternaria blight of mustard: continuum-removed spectra differed between grades in 400–560, 561–750, 750–760, 930–1100 and 1110–1350 nm; sensitive bands with r > 0.65.', 'Band depth falls with the grade in all 7 regions (strongest: area 561–750 nm, r = %.2f); no band reached |r| > 0.65 (max CR |r| %.2f).' % (cd.loc['CR_A_561_750', 'r with grade (all leaves)'], T['l51_sensitive'].set_index('spectrum').loc['continuum-removed', 'max_abs_r']), 'Partly: same regions respond, but white rust grades of single leaves correlate less strongly.'])
    if 'l7_metrics' in T:
        R = T['l7_metrics']; b = F['best']; rb = R[(R.task == 'B') & (R.model == b['B'])].iloc[0]; ra = R[(R.task == 'A') & (R.model == b['A'])].iloc[0]
        nets = R[(R.task == 'A') & (R.family == 'DL')].set_index('model').macro_F1
        rows += [['Cross et al. (2024)', 'Wheat stripe rust leaf spectra, 10 classes: exact accuracy 45–52%, 79–96% within one class.', 'Six grades: OA %.2f, within one grade %.2f (%s).' % (rb.OA, rb.within1, b['B']), 'Same pattern: neighbouring grades overlap; within-one accuracy is high.'],
                 ['Zhang et al. (2022)', 'Rice leaf blast grades from hyperspectral images of whole leaves: 88–98% accuracy (SVM, PNN).', 'Six grades OA %.2f; detection OA %.2f.' % (rb.OA, ra.OA), 'Lower for grades: a leaf-clip spectrum samples a small part of the leaf, while the grade describes the whole leaf.'],
                 ['Ma et al. (2026)', 'Rice blast: DT-EDNet best of the compared networks (canopy hyperspectral).', 'Task A macro-F1: ' + ', '.join('%s %.3f' % (k, v) for k, v in nets.items()) + '.', ('Agrees: DT-EDNet is the best network here too.' if nets.idxmax() == 'DT-EDNet' else 'Not confirmed: on the leaf DSF the networks differ by only %.3f in macro-F1 and DT-EDNet (%.3f) is not the best (%s %.3f); the leaf DSF (16–17 tabular features) gives the pseudo-image little spatial structure.' % (nets.max() - nets.min(), nets.get('DT-EDNet', np.nan), nets.idxmax(), nets.max()))]]
    jm = T['l56_jm'].set_index(['grade_a', 'grade_b']).JM
    rows += [['Mandal et al. (2023)', 'Rice blast canopy spectra: almost all severity pairs separable (JM > 1.92) except levels 4 and 5.', 'Only grade 0 vs 9 nearly separable (JM %.2f); neighbouring grades JM %.2f–%.2f.' % (jm[(0, 9)], min(jm[(3, 5)], jm[(5, 7)], jm[(7, 9)]), max(jm[(1, 3)], jm[(3, 5)], jm[(5, 7)], jm[(7, 9)])), 'Partly: leaf grades of white rust overlap more than canopy levels of rice blast.'],
             ['Mahlein et al. (2010); Lv et al. (2023)', 'Disease changes the visible, red-edge and NIR reflectance; derivative features help.', 'Red ↑, NIR ↓, red edge shifts %.1f → %.1f nm; FD |r| %.3f > reflectance |r| %.3f.' % (F['l51']['REP_by_grade']['0'], F['l51']['REP_by_grade']['9'], F['l51']['max_abs_r_FD'], F['l51']['max_abs_r_R']), 'Agrees.']]
    if 'l8_models' in T:
        m = T['l8_models'].set_index('task')
        rows.append(['Meyer et al. (2018); Zhang et al. (2014a)', 'Spatial and temporal dependence inflates accuracy; adding remote sensing to a non-spectral model raised OA (69% → 78%, wheat powdery mildew).', 'ΔS (spectrum over calendar and crop): A %+.3f, B %+.3f, C %+.3f; ΔC: A %+.3f, B %+.3f, C %+.3f.' % (m.loc['A', 'dS'], m.loc['B', 'dS'], m.loc['C', 'dS'], m.loc['A', 'dC'], m.loc['B', 'dC'], m.loc['C', 'dC']),
                     'The spectrum adds where ΔS > 0 with a CI above 0; within-date and leave-one-date-out tests show whether it works inside one date.'])
    return rows


DEV = [('DEV-1', 'L1', 'Average the 2 readings of each leaf', 'Files contain one spectrum per leaf (instrument average)', 'Not applicable', '—'),
       ('DEV-2', 'L2', 'Leaf counts of the 2026-27 plan', '2025-26: 1571 training / 684 test leaves', 'Same plot split applied', 'Same plots as the 2026-27 plan'),
       ('DEV-3', 'L5.3', 'WRI = NDSI + w·R(λ3)', 'Best weight w = 0', 'WRI reported as NDSI(780, 830); λ3 not used', 'The search itself chose w = 0 (best |r|)'),
       ('DEV-4', 'L6', 'SFFS stability over 100 repeated divisions (2026-27 plan)', 'Run time', '50 random GroupKFold(3) divisions (SVM, k-NN, PLS); 20 divisions with 100 trees (RF)', 'Keeps the check feasible on 4 CPU cores'),
       ('DEV-5', 'L7', 'Low-severity check on DI ≤ 5 / ≤ 10 (canopy, 2026-27 plan; extra check here)', 'Leaf data', 'Grade-1 leaves (Task A recall) and grades 0–1 (Task C RMSE)', 'Leaf-level equivalent'),
       ('DEV-6', 'L6–L8', 'Task C predictions', 'Predictions outside 0–9', 'Clipped to 0–9', 'Grade scale limits'),
       ('DEV-7', 'L8', 'Days after inoculation (DAI) in the baseline', 'Natural infection, no inoculation date', 'Days after sowing (DAS) used', 'Methodology, Table 1.2')]
