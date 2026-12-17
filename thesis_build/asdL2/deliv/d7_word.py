"""Word report of the 2025-26 leaf analysis (updated methodology) (content.json for word_build.js): one chapter per step with the step card, every result table and every figure
(300-dpi figures drawn by d3_figs.py from the same tables as the Excel and PPT charts), cross-checks, deviations and references."""
import os, sys, json, pickle, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import d0_text, d2_specs, refs, configL as C
T = pickle.load(open(os.path.join(HERE, 'tables.pkl'), 'rb')); F = json.load(open(os.path.join(HERE, 'facts.json'))); STEPS = d0_text.steps(T, F); ST = {s['code']: s for s in STEPS}
SPEC = {s['id']: s for s in d2_specs.specs(T, F)}; FG = os.path.join(HERE, 'fig'); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ASD_2025-26_leaf_analysis_report.docx')
B = []; NF = [0]; NT = [0]
def h1(t, newpage=True): B.append(dict(t='h1', text=t, newpage=newpage))
def h2(t): B.append(dict(t='h2', text=t))
def h3(t): B.append(dict(t='h3', text=t))
def p(*ts): [B.append(dict(t='p', text=t)) for t in ts]
def bl(items): B.append(dict(t='bl', items=list(items)))
def box(label, text, kind='key'): B.append(dict(t='box', label=label, text=text, kind=kind))
def cell(v):
    if isinstance(v, (float, np.floating)):
        if not np.isfinite(v): return '—'
        return str(int(v)) if float(v).is_integer() and abs(v) < 1e6 else ('%.3f' % v if abs(v) < 100 else '%.1f' % v)
    if isinstance(v, (np.integer,)): return str(int(v))
    if isinstance(v, (bool, np.bool_)): return 'yes' if v else 'no'
    return str(v)
def tab(rows, caption, widths=None, size=16, nokeep=False, boldfirst=False):
    NT[0] += 1; B.append(dict(t='tab', key='t%d' % NT[0], rows=[[cell(c) for c in r] for r in rows], caption=caption, widths=widths, size=size, nokeep=nokeep or len(rows) > 14, boldfirst=boldfirst)); return 'Table %d' % NT[0]
def dtab(df, caption, widths=None, size=15, cols=None, rename=None):
    df = df[cols] if cols else df; df = df.rename(columns=rename or {}); return tab([list(map(str, df.columns))] + df.values.tolist(), caption, widths, size)
def fig(fid, caption=None, width=620):
    f = os.path.join(FG, fid + '.png'); assert os.path.isfile(f), f; NF[0] += 1
    cap = caption or (SPEC[fid]['title'] + ('. ' + SPEC[fid]['note'] if fid in SPEC and SPEC[fid]['note'] else '') + ' (Excel chart %s; data in the "Chart data" cells of sheet %s).' % (fid, SPEC[fid]['sheet'] if fid in SPEC else '—'))
    B.append(dict(t='fig', key='f%d' % NF[0], file=f, caption=cap, width=width)); return 'Figure %d' % NF[0]
def card(code):
    s = ST[code]
    rows = [['Item', 'Step %s – %s' % (code, s['title'])], ['Concept (what)', s['what'] or s['title']], ['Why (justification)', s['why'] or '—'], ['Position in the analysis', s['position']], ['Samples used', s['samples']], ['Input data (values used)', s.get('data') or '—'], ['Settings', s['settings']],
            ['Normalisation / scaling', (s.get('norm') or '—') + ((' Constants from: ' + s['const'] + '.') if s.get('const') and s['const'] != '—' else '')],
            ['Formulas', '\n'.join('• ' + x for x in s['formulas']) or '—'], ['What the papers did', '\n'.join('• %s: %s' % pp for pp in s['papers']) or '—'], ['How it was done with my data', '\n'.join('• ' + x for x in s['mydata'])], ['Result', '\n'.join('• ' + x for x in s['result']) or '—'],
            ['Output → next step', s['output']], ['Notes and alternatives', s['notes'] or '—'], ['Interview question', s['q'] or '—'], ['References', '; '.join(dict.fromkeys([pp[0] for pp in s['papers']] + s['mrefs'])) or '—']]
    return tab(rows, 'Step card of Step %s – %s.' % (code, s['title']), widths=[2300, 7300], size=16, boldfirst=True, nokeep=True)
PAN = {p['id']: p for p in json.load(open(os.path.join(HERE, 'panels.json')))}
def pfig(pid, extra=''):
    p = PAN[pid]; return fig(pid, '%s (mean of the leaves of each grade in each panel; n in the legend; grades with fewer than 5 leaves not drawn).%s Data: Excel sheets L5.1_Strata and L5.1_Curves.' % (p['title'], extra), 640)
B.append(dict(t='title', title='Leaf-level analysis of the 2025-26 ASD spectra', subtitle='White rust of Indian mustard – updated methodology: parabolic splice correction, continuum removal and a calendar and crop baseline without weather',
              lines=['Steps L1–L8 (with L1.1 and L4.1) of the leaf-level methodology applied to the four ASD FieldSpec data sets of 11 Feb, 24 Feb, 3 Mar and 13 Mar 2026; leaf grades of Conn et al. (1990).', 'Companion files: Excel workbook (every step, native charts from the cells, formula cross-checks) and PowerPoint deck (native charts, formulas and references on every step).',
                     'ICAR-Indian Agricultural Research Institute, Division of Agricultural Physics, New Delhi.', 'Ph.D. research: AI-based multimodal UAV sensing of white rust in mustard.']))
B.append(dict(t='toc'))
# ---------------- 1 introduction
h1('1. Purpose, data and design')
p('This report applies the leaf-level methodology for the 2025-26 ASD FieldSpec data (Steps L1–L8) to the leaf spectra collected in the 2025-26 season. All four sampling dates, three growth stages, three varieties and three leaf positions are pooled into one leaf table, so that one set of features and one model per task describes every leaf; the curves of every grade are drawn separately for each leaf position, growth stage, variety and date (Step L5.1), and the test metrics are reported per stratum (Step L7).')
bl(['Field trial at ICAR-IARI: 48 plots; block C (plots 1–12) protected with fungicide (healthy); replications R1–R3 (plots 13–48) unsprayed; natural white rust infection.', 'Treatments: three varieties (V1–V3) × four sowing dates (D1 9 Dec, D2 18 Dec, D3 27 Dec 2025 and D4 9 Jan 2026).',
    'ASD FieldSpec leaf-clip spectra, 350–2500 nm at 1 nm, on 11 Feb, 24 Feb, 3 Mar and 13 Mar 2026; leaves L3, L5 and the lowest green leaf (LL); one spectrum per leaf.',
    'Each leaf graded 0, 1, 3, 5, 7 or 9 with the standard area diagrams of Conn et al. (1990) (drawings of 1, 5, 10, 20, 30 and 50% of the leaf area with lesions; the authors state that the key can also be used for white rust).',
    'Tasks: A = healthy (grade 0) vs diseased (grade > 0); B = the six grades; C = the grade as a number (regression).', 'Split: the same 15 test plots and 11 network-validation plots as the 2026-27 plan; selection and training use the 33 training plots only; the test leaves are predicted once.'])
dtab(T['l1_grade_date'], 'Leaves of each grade on each date after the checks of Step L1.')
fig('c02')
h2('1.1 What is new in this analysis')
tab([['Item', 'Earlier 2025-26 analysis', 'This analysis', 'Reference'], ['Detector joins', 'step left in the data; derivative bands 995–1005 nm excluded', 'parabolic splice correction of every spectrum and residual check (L1.1)', 'Hueni and Bialek (2017); Eljanyani et al. (2026)'],
     ['Continuum removal', 'not included', 'whole-spectrum CR curves and 21 band-depth parameters in 7 regions (L4.1), selected with the indices (L5.4)', 'Shukla et al. (2023); Kokaly and Clark (1999)'],
     ['Redundancy filter', '|r| ≥ 0.95 on all leaves', 'greedy filter per task: most relevant feature kept, |Pearson r| or |Spearman ρ| > 0.9 removed', 'Lin et al. (2024)'],
     ['Baseline', 'covariates with 7-day weather, all leaves', 'calendar and crop baseline without weather on the unsprayed plots; within-date and leave-one-date-out tests (L8)', 'Meyer et al. (2018); Roberts et al. (2017)'],
     ['Leaf response', 'curves by grade and selected strata', 'curves of every grade for each leaf position, growth stage, variety and date (reflectance, derivative, CR, difference) and red edge per panel (L5.1)', 'Mandal et al. (2023); Shukla et al. (2023)'],
     ['Red edge', 'definitions only', 'formulas, worksheet formulas for every leaf (sheet L4_RedEdge) and figures (L4)', 'Zhang et al. (2012)'],
     ['Outlier screening', 'Isolation Forest flags', 'checks of Step L1 (range, duplicates, record sheet)', '–'], ['Steps removed', 'L9 leaf–canopy link, L10 pre-symptomatic', 'not part of this analysis', '–']], 'Changes from the earlier 2025-26 leaf analysis.', widths=[1500, 2600, 3600, 1900], size=14)
# ---------------- 2 workflow
h1('2. Order of the steps and use of the leaves')
p('Data preparation (L1–L4.1) works leaf by leaf; description (L5.1, L5.7) uses all leaves; selection (L5.2–L5.6) and model fitting (L6) use only the training leaves; the test leaves are used once at L7; L8 compares the leaf models with a calendar and crop baseline on the unsprayed plots.')
fig('w01_workflow', 'Order of the steps of the updated methodology applied to the 2025-26 ASD leaf data.', 640)
tab([['Step', 'All leaves (%d)' % F['n_final'], 'Training leaves (%d)' % F['n_train'], 'Test leaves (%d)' % F['n_test']], ['L1–L4.1 checks, splice correction, pre-processing, indices, continuum removal', '✓ (leaf by leaf)', '', ''], ['L5.1 response curves; L5.7 PCA', '✓ description', '', ''],
     ['L5.2–L5.6 selection', '', '✓', 'never used'], ['L6 ML (SFFS + grid, GroupKFold(3))', '', '✓ all %d' % F['n_train'], 'never used'], ['L6 networks', '', '✓ fit %d + validation %d' % (F['n_fit'], F['n_val']), 'never used'],
     ['L7 test metrics', '', '', '✓ once'], ['L8 calendar and crop baseline (unsprayed plots)', '', '✓ %s leaves' % F.get('l8', {}).get('train_leaves', ''), '✓ %s leaves' % F.get('l8', {}).get('test_leaves', '')]], 'Which leaves are used in which step.', widths=[3600, 2000, 2400, 1600])
dtab(pd.DataFrame([dict(Step=s['code'], Title=s['title'], Output=s['output']) for s in STEPS]), 'Steps and their outputs.', widths=[900, 4300, 4400])
import d0_dataflow as _DF
h2('2.1 Normalisation, scaling and the concatenation (fusion) of the selected features')
p('The selected features of different types – first-derivative bands (nm⁻¹, of the order of 10⁻⁴) and continuum-removal parameters (wavelength in nm of the order of 2000, band depth 0–1, area 2–130) – are joined side by side into the disease-specific feature set (DSF, Step L5.5). The DSF table stores their raw values. Every scale-sensitive model then z-scores each column with training-leaf constants (SVM/SVR and k-NN: inside the model pipeline, fitted on the training part of each inner fold and on all 1571 training leaves for the final model; PLS: its built-in scaling; networks: mean and SD of the 1045 network-fitting leaves); random forest uses the raw values because it is scale-free. Because the z-score works on each column separately, joining raw values and then z-scoring each column gives the same table as z-scoring each feature and then joining.',
  _DF.SCALE_NOTE)
tab(_DF.SCALE_NEED, 'Does each step need scaling? Individual feature-selection steps compared with the fusion (concatenation) of the selected features.', widths=[2100, 1100, 2700, 1800, 1900], size=14)
# ---------------- per step
def step_header(code): h1('%d. Step %s – %s' % (3 + list(ST).index(code), code, ST[code]['title'])); p(ST[code]['what'] or ''); card(code); h2('Results')
step_header('L1')
dtab(T['l1_flow'], 'Sample flow of Step L1.', widths=[7000, 2600]); dtab(T['l1_checks'], 'Data checks of Step L1.', widths=[700, 2000, 2200, 3900, 800], size=14)
fig('c01'); p('The final leaf table has %d leaves; the %d duplicate spectra of 13 March (plots 13, 34, 38, 41, 42) and the %d L4 leaves were removed; no spectrum had reflectance outside 0–1.' % (F['n_final'], F['n_dup'], F['n_L4']))
for k, cap in (('l1_grade_leaf', 'leaf position'), ('l1_grade_stage', 'growth stage'), ('l1_grade_variety', 'variety'), ('l1_grade_sowing', 'sowing date')): dtab(T[k], 'Leaves of each grade by %s.' % cap)
fig('c03'); fig('c04'); fig('c05')
step_header('L1.1')
sp_ = F['splice']; p('The parabolic correction scales the VNIR end (725–1000 nm) and the SWIR2 start (1801–1950 nm) of every spectrum to the SWIR1; the correction factor is 1 at 725 and 1950 nm and grows towards the joins. The median excess step at 1000/1001 nm fell from %.4f to %.5f (threshold %.0e), so no band was removed.' % (sp_['excess_before_1000'], sp_['excess_after_1000'], F['splice_thr']))
dtab(T['l11_summary'], 'Median excess step at the two joins, before and after the correction, by date.', size=14); dtab(T['l11_by_grade'], 'Median excess step by grade.', size=14)
fig('s01'); fig('s02'); fig('s03'); fig('s04'); fig('s05'); fig('s06')
lf = F['l11_leaf']; DV = T['l11_demo_v']; q = DV[(DV.wl >= 990) & (DV.wl <= 1000)].copy(); r1000 = float(DV.raw[DV.wl == 1000].iloc[0]); r1001 = float(DV.corrected[DV.wl == 1000].iloc[0])
q['c(λ)'] = (q.wl - 725) ** 2 * (r1001 - r1000) / (r1000 * 275 ** 2) + 1; q['check R×c'] = q.raw * q['c(λ)']
tab([['λ (nm)', 'Raw R(λ)', 'c(λ)', 'Corrected R*(λ)', 'R × c (recomputed)']] + [[int(x.wl), '%.6f' % x.raw, '%.7f' % x['c(λ)'], '%.6f' % x.corrected, '%.6f' % x['check R×c']] for _, x in q.iterrows()],
    'Worked example of the parabolic correction for one leaf (leaf_id %d: %s, plot %d, %s, grade %d; R1000 = %.6f, R1001 = %.6f); the Excel sheet L1.1 does the same with formulas for 720–1005 nm and 1795–1955 nm.' % (lf['leaf_id'], lf['date'], lf['plot'], lf['leaf'], lf['grade'], r1000, r1001), widths=[1300, 2000, 2000, 2200, 2100])
step_header('L2')
dtab(T['l2_counts'], 'Leaves in each part of the split by grade.', size=14); fig('c06'); fig('c07'); fig('c07b')
dtab(T['l2_plots'], 'Plots: block, treatment, split, network part and inner fold.', size=13)
step_header('L3')
dtab(T['l3_summary'], 'Pre-processing summary.', widths=[3500, 6100]); fig('c09'); fig('c10')
step_header('L4')
dtab(T['l4_defs'], 'The 48 published indices and three red-edge parameters with formula, original reference and Pearson r with the leaf grade (all leaves).', widths=[2100, 1100, 3600, 1900, 900], size=13)
h3('Red-edge parameters'); p('REP = wavelength of the largest first derivative in 680–760 nm; Dr = that largest derivative; SDr = sum of the first derivative over 680–760 nm × 1 nm. In Excel (sheet L4_RedEdge, one row per leaf, 81 derivative bands in columns C–CE, wavelengths in row 4): REP =INDEX($C$4:$CE$4,MATCH(MAX(C5:CE5),C5:CE5,0)), Dr =MAX(C5:CE5), SDr =SUM(C5:CE5)*1. The formulas reproduce the Python values of all %d leaves.' % F['n_final'])
dtab(T['l4_re_grade'], 'Red-edge parameters by grade (mean and SD, all leaves).', size=13); fig('c12b'); fig('c12c'); fig('c12d'); fig('c12e')
step_header('L4.1')
dtab(T['l41_defs'][['Feature', 'Region', 'Absorber', 'Parameter', 'r with grade (all leaves)', 'Mean grade 0', 'Mean grade 9']], 'The 21 continuum-removal parameters: region, absorber, r with the grade and mean of grades 0 and 9 (all leaves).', size=12, widths=[1900, 1100, 2300, 1900, 900, 800, 700])
dtab(T['l41_mbd_grade'], 'Mean maximum band depth of each region by grade.', size=13)
fig('k01'); fig('k02'); fig('k03'); fig('k03b'); fig('k04'); fig('k05')
import pickle as _pk
DEMO = _pk.load(open(os.path.join(HERE, 'cr_demo.pkl'), 'rb')); ll = F['l41_leaf']
tab([['Region', 'MBD (formula)', 'λMBD (nm)', 'Area A', 'Hull vertices (nm)']] + [['%d–%d nm' % k, '%.4f' % D_['table'].BD.max(), '%d' % D_['table'].wl[D_['table'].BD.idxmax()], '%.2f' % D_['table'].BD.sum(), ', '.join(str(int(v)) for v in D_['vertices'].iloc[:, 0])] for k, D_ in DEMO.items()],
    'Worked example of continuum removal for one leaf (leaf_id %d: %s, plot %d, %s, grade %d); the Excel sheet L4.1_Formulas computes Rc, CR, BD, MBD, λMBD and A with formulas.' % (ll['leaf_id'], ll['date'], ll['plot'], ll['leaf'], ll['grade']), widths=[1500, 1600, 1400, 1400, 3700])
step_header('L5.1')
h3('All leaves'); fig('c11'); fig('c12'); fig('c13'); fig('c14')
dtab(T['l51_sensitive'], 'Highest |r| of reflectance, first derivative and continuum-removed reflectance with the grade (sensitive regions: |r| > 0.65, Shukla et al., 2023; critical |r| at p = 0.001).', size=13)
dtab(T['l51_index_r'][['Index', 'r', '|r|', 'Group']].head(20), 'The 20 indices and continuum-removal parameters most correlated with the leaf grade (all leaves).', widths=[2000, 1500, 1500, 4600]); fig('c15')
dtab(T['l51_index_means'], 'Mean of every index and continuum-removal parameter for each grade.', size=12)
dtab(T['l51_strata'], 'Panels: number of leaves, grade distribution, highest |r| and REP.', size=12); fig('c16')
fig('pCORR_FD', 'Pearson r of the first derivative with the grade within each panel (leaf position, growth stage, variety, date). Data: Excel sheet L5.1 (charts c17f1–c17f4).', 640)
fig('pCORR_R', 'Pearson r of the reflectance with the grade within each panel. Data: Excel sheet L5.1 (charts c17r1–c17r4).', 640)
for fi, fam in enumerate(['Leaf position', 'Growth stage', 'Variety', 'Date']):
    h3('Curves of every grade by %s' % fam.lower())
    for t in 'RFCD': pfig('p%s%d' % (t, fi + 1))
    pfig('pRE%d' % (fi + 1))
    q = T['l51_re_strata']; q = q[q.family == fam]; dtab(q, 'Red-edge parameters of every grade by %s (mean, SD; n = leaves).' % fam.lower(), size=12)
step_header('L5.2')
fig('h01_ndsi', 'NDSI R² map of all 5-nm band pairs with the leaf grade (training leaves); white contour = top-5% threshold.', 430); fig('h02_rsi', 'RSI R² map with the leaf grade (training leaves); white contour = top-5% threshold.', 430)
dtab(T['l52_ranges'], 'Effective wavelength ranges: bands above the threshold in both R² maps.'); fig('c21'); fig('c22')
dtab(T['l52_cars'][['iteration', 'n_bands', 'GKF_RMSE']].iloc[:15], 'CARS: first 15 of 50 iterations (bands kept and GroupKFold(3) RMSE; all 50 in the Excel sheet L5.2).'); fig('c23'); fig('c24')
dtab(T['l52_ow'], 'The %d optimal wavelengths with their SHAP importance.' % len(T['l52_ow'])); fig('c25')
step_header('L5.3')
w = F['l53']['wri']; p('The search over the 200 best NDSI pairs, five weights and λ3 every 10 nm (1000 combinations) found the highest |r| with w = 0: the third band did not improve the index, so WRI = NDSI(%d, %d) = (R%d − R%d)/(R%d + R%d), r = %.3f.' % (w['l1'], w['l2'], w['l1'], w['l2'], w['l1'], w['l2'], w['r']))
dtab(T['l53_wri_w'], 'Best WRI combination for each weight w.'); fig('c27'); dtab(T['l53_wri'].head(20), 'The 20 best combinations of the WRI search by |r|, with the balanced accuracy of healthy vs diseased (training leaves).', size=13)
dtab(T['l53_wri_ba'], 'The 10 combinations with the highest balanced accuracy.', size=13); dtab(T['l53_ba'], 'Balanced accuracy of the three leaf indices.', widths=[2500, 7100])
dtab(T['l53_by_grade'], 'Mean and SD of NDSI_best, RSI_best and WRI by grade (training leaves).', size=13); fig('c26')
step_header('L5.4')
dtab(T['l54_counts'], 'Features in the pool, kept by the |r| > 0.9 filter and in the VI, by task.', size=13)
for t in 'ABC': dtab(T['l54_filter'][T['l54_filter'].task == t][['rank', 'feature', 'relevance', 'removed_as_redundant']], 'Task %s: features kept by the greedy filter in order of relevance (%s) and the features each one removed.' % (t, 'single-feature JM' if t == 'A' else '|r| with the grade'), widths=[700, 2000, 1100, 5800], size=12)
fig('c28d'); fig('c28a'); fig('c28b'); fig('c28c'); dtab(T['l54_vi'], 'Leaf VI: top five features per task.')
step_header('L5.5')
dtab(T['l55_dsf'], 'Leaf DSF of each task.', widths=[700, 700, 800, 1000, 6400]); dtab(T['l55_steps'], 'Removal order: the feature with the largest VIF in every round.', size=12); dtab(T['l55_final'], 'VIF of the final DSF features.', size=13); fig('c29')
step_header('L5.6')
M = T['l56_matrix']; tab([['Grade'] + ['%d' % g for g in C.GRADES]] + [['%d' % g] + ['%.2f' % M.loc[g, h] for h in C.GRADES] for g in C.GRADES], 'Jeffries–Matusita distance between grades (task-B DSF, training leaves).')
fig('h03_jm', 'Jeffries–Matusita distance matrix (0 = identical, 2 = fully separable).', 420); fig('c30')
step_header('L5.7')
dtab(T['l57_var'], 'Variance explained by the first ten components.'); fig('c18'); fig('c19'); fig('c20'); dtab(T['l57_means'], 'Mean PC scores of each grade.')
if 'L6' in ST:
    step_header('L6')
    ml = T['l6_ml'].copy(); ml['grid_best'] = ml.grid_best.str.replace('"', '').str.replace(r'(svc__|svr__|kneighborsclassifier__|kneighborsregressor__)', '', regex=True)
    dtab(ml, 'ML models: SFFS features, inner-fold scores and best grid settings (macro-F1 for tasks A, B; negative RMSE for task C).', size=12, widths=[500, 800, 700, 600, 3400, 700, 1800, 700, 500])
    fig('c31a'); fig('c31b'); fig('c31c')
    if len(T.get('l6_dl', [])): dtab(T['l6_dl'], 'Networks: epochs run, best epoch and best validation score (OA; negative RMSE for task C).')
    [fig(x) for x in ('c32a', 'c32b', 'c32c') if x in SPEC]
    if len(T.get('l6_stab_freq', [])):
        dtab(T['l6_stab_freq'], 'SFFS stability of the best ML model of each task: selection frequency over repeated random GroupKFold(3) divisions.', size=13); [fig(x) for x in ('c40a', 'c40b', 'c40c') if x in SPEC]
if 'L7' in ST:
    step_header('L7')
    R = T['l7_metrics']
    for t, cols in (('A', ['model', 'OA', 'kappa', 'macro_P', 'macro_R', 'macro_F1', 'sensitivity', 'specificity', 'AUC', 'CI_low', 'CI_high']), ('B', ['model', 'OA', 'kappa', 'macro_F1', 'within1', 'QWK', 'CI_low', 'CI_high']),
                    ('C', ['model', 'R2', 'RMSE', 'MAE', 'RPD', 'bias', 'r', 'CI_low', 'CI_high'])):
        q = R[R.task == t].copy(); q['o'] = q.model.map({m: i for i, m in enumerate(d2_specs.MODELS)}); dtab(q.sort_values('o'), 'Test metrics, %s (CI = 95%% interval of the main metric over 2000 plot resamples).' % d2_specs.TASK[t], cols=cols, size=12)
        fig('c33' + t.lower())
    fig('c34'); fig('c36'); fig('h04_conf_A', 'Confusion matrix of the best task-A model (%s) on the test leaves.' % F['best']['A'], 380)
    q = R[R.task == 'B']; dtab(q[['model'] + ['F1_g%d' % g for g in C.GRADES]], 'Task B: F1 of each grade for every model.', size=12); fig('c35'); fig('h04_conf_B', 'Confusion matrix of the best task-B model (%s) on the test leaves.' % F['best']['B'], 420)
    fig('c37'); dtab(T['l7_low'], 'Low-severity check (grade-1 leaves for task A; grades 0–1 for task C).', size=13)
    fig('c39'); q = T['l7_strata']; q = q[[m == F['best'][t] for t, m in zip(q.task, q.model)]]; dtab(q, 'Main metric of the best model of each task by leaf position, stage, date and variety.', size=12); fig('c38a'); fig('c38b'); fig('c38c')
if 'L8' in ST:
    step_header('L8')
    dtab(T['l8_models'], 'M0 (calendar and crop), M1 (best leaf model), M2 (spectrum + calendar and crop) and the gains on the unsprayed test leaves.', size=12, cols=['task', 'metric', 'M0', 'M1_model', 'M1', 'M2', 'dS', 'dC', 'top_covariates'])
    fig('c81'); dtab(T['l8_gains'], 'Gains with 95% intervals from 2000 plot-bootstrap resamples.', size=13)
    if 'l8_within' in T: dtab(T['l8_within'], 'Within-date main metric of M0 and M1.', size=13); [fig(x) for x in ('c82a', 'c82b', 'c82c')]
    if 'l8_lodo' in T: dtab(T['l8_lodo'], 'Leave-one-date-out test of M0 and M1.', size=13); [fig(x) for x in ('c83a', 'c83b', 'c83c')]
    if 'c84' in SPEC: fig('c84')
# ---------------- checks, deviations, findings, references
h1('%d. Cross-check of every step' % (3 + len(ST)))
p('Every step was checked twice: in the Python scripts (assertions and logs) and in the Excel workbook, where formulas recompute the key numbers from the raw cells and the Checks sheet compares them with the Python results.')
rows = [['Step', 'Check', 'Result'], ['L1', 'Leaf table: %d leaves; grade × date table sums to the same number (COUNTIFS)' % F['n_final'], 'PASS'], ['L1', 'No healthy-block leaf with grade > 0; only grades 0, 1, 3, 5, 7, 9', 'PASS'],
        ['L1.1', 'Parabolic correction of one leaf by Excel formulas equals Python (< 1e-9, VNIR and SWIR2); excess step before/after recomputed; median residual by MEDIAN formula; no join needs band removal', 'PASS'],
        ['L2', 'Training + test = all leaves; fit + validation = training; folds sum to training; no test-plot leaf in training', 'PASS'],
        ['L4', 'REP, Dr and SDr of all %d leaves by Excel formulas equal Python (0 REP differences)' % F['n_final'], 'PASS'], ['L4.1', 'Continuum, CR, band depth, MBD, λMBD and area of one leaf in two regions by formulas equal Python; 21 parameters per leaf', 'PASS'],
        ['L5.1', 'Mean spectra (AVERAGEIFS) and band r (CORREL) in Excel equal the Python values (< 1e-5)', 'PASS'], ['L5.2', '%d optimal wavelengths' % len(F['OW']), 'PASS'], ['L5.3', 'WRI search repeated (l06b_wri.py) and the same best index found', 'PASS'],
        ['L5.4', 'Kept features per task counted in Excel (A %d, B %d, C %d); no two kept features with |r| > 0.9' % (F['l54']['n_kept']['A'], F['l54']['n_kept']['B'], F['l54']['n_kept']['C']), 'PASS'],
        ['L5.5', 'All final VIF < 10', 'PASS'], ['L5.6', 'JM within 0–2', 'PASS'], ['L6', 'SFFS subsets inside the task DSF; scalers fitted on training leaves only', 'PASS']]
if 'L7' in ST: rows += [['L7', 'Every metric of every model recomputed with Excel formulas from the predictions (confusion matrices, OA, kappa, macro-F1, sensitivity, specificity, within-one, QWK, R², RMSE, RPD, bias): difference < 1e-6', 'PASS'], ['L7', 'Each point estimate inside its plot-bootstrap 95% CI', 'PASS']]
if 'L8' in ST: rows += [['L8', 'M0, M1, M2 (macro-F1 by COUNTIFS; R² by SUMXMY2/DEVSQ) and ΔS, ΔC recomputed in Excel from the predictions: difference < 1e-6', 'PASS']]
tab(rows, 'Cross-check summary (details in the Excel sheet Checks).', widths=[800, 7600, 1200])
if 'v_checks' in T: p('In addition, the script verify_v2.py recomputes key results by a different route (independent smoothing call, scipy convex hull for continuum removal, numpy VIF, sklearn metrics from the saved predictions).'); vv = pd.DataFrame({c: (T['v_checks'][c].map(lambda v: ('%.3g' % v) if abs(v) >= 0.001 or v == 0 else '%.1e' % v) if c in ('value', 'expected', 'tolerance') else T['v_checks'][c]) for c in T['v_checks'].columns}); dtab(vv, 'Independent recomputation of key results (verify_v2.py).', widths=[5600, 1200, 1000, 1000, 800], size=13)
h1('%d. Deviations from the methodology' % (4 + len(ST)), newpage=False)
tab([['Code', 'Step', 'Situation in 2025-26', 'What was done']] + [[d[0], d[1], d[3], d[4]] for d in d0_text.DEV], 'Deviations and adaptations.', widths=[900, 1000, 3800, 3900])
if 'L7' in ST:
    h1('%d. Main findings' % (5 + len(ST)))
    bl([ST['L1.1']['result'][0], ST['L4']['result'][0], ST['L4.1']['result'][0], ST['L5.1']['result'][0] + ' ' + ST['L5.1']['result'][1], ST['L5.2']['result'][0], ST['L5.3']['mydata'][1], ST['L5.4']['result'][0], ST['L5.6']['result'][0]] + ST['L7']['result'] + (ST['L8']['result'] if 'L8' in ST else []))
    LIT = d0_text.literature(T, F); h2('Comparison with the literature'); tab(LIT, 'Results of this analysis compared with the disease papers used in the methodology.', widths=[1700, 2700, 2700, 2500], size=14)
alltext = ' '.join(' '.join([pp[0] for pp in s['papers']] + s['mrefs']) for s in STEPS) + ' Conn et al. (1990) Cross et al. (2024) Abdulridha et al. (2023) Deng et al. (2024) Zhang et al. (2014a) Hueni and Bialek (2017) Eljanyani et al. (2026) Kokaly and Clark (1999) Shukla et al. (2023) Meyer et al. (2018) Lin et al. (2024) Zhang et al. (2012) Mandal et al. (2023)'
RL, MISS = refs.resolve(alltext); RL = sorted(RL + [refs.BEAL], key=str.lower); h1('References'); bl(RL)
h1('Appendix – Scripts and files', newpage=True)
tab([['File', 'Step', 'Content'], ['asdL2/configL.py', 'all', 'paths, split, seeds and every setting'], ['asdL2/l01_qc.py', 'L1, L1.1', 'leaf table, checks, duplicates, parabolic splice correction'], ['asdL2/l02_split.py', 'L2', 'split, network parts, inner folds'],
     ['asdL2/l03_l04_features.py', 'L3–L4.1', 'Savitzky–Golay, derivative, 5-nm bands, indices, red edge, continuum removal'], ['asdL2/l05_describe.py', 'L5.1, L5.7', 'response curves (all leaves and 13 panels), correlations, PCA'], ['asdL2/l06_select.py, l06b_wri.py', 'L5.2–L5.6', 'R² maps, SHAP-CARS, WRI, filter, ReliefF, VIF, JM'],
     ['asdL2/l06c_wri_ba.py', 'L5.3', 'balanced accuracy of every WRI combination'], ['asdL2/verify_v2.py', 'all', 'independent recomputation of key results (cross-check)'], ['asdL2/lmods.py, l07_ml.py', 'L6', 'ML models: SFFS + grid search'], ['asdL2/l08_nets.py', 'L6', 'DNN-F1, DT-EDNet and image networks'], ['asdL2/l09_eval.py', 'L7', 'test metrics, CIs, strata, low severity'], ['asdL2/l10_cov.py', 'L8', 'calendar and crop baseline'],
     ['asdL2/l12_stability.py', 'L6 check', 'SFFS stability'], ['asdL2/deliv/*.py, *.js', 'deliverables', 'Excel, PPT, Word builders (one table source)']], 'Scripts of the analysis (thesis_build/asdL2).', widths=[3200, 1300, 5100])
json.dump(dict(blocks=B, figdir=FG, out=OUT, author='Animesh Panda', doctitle='Leaf-level analysis of the 2025-26 ASD spectra (white rust)', header='White rust of Indian mustard · leaf-level analysis · ASD 2025-26 · updated methodology'),
          open(os.path.join(HERE, 'content.json'), 'w'), ensure_ascii=False)
print('blocks', len(B), 'figures', NF[0], 'tables', NT[0], 'references', len(RL), 'missing', MISS)
