"""Additions of 8 Dec 2026: input/output/parameters of every step, model architectures, per-class F1, scatter matrix of the
important indices, F1 by date, detailed discussion and conclusion; steps renumbered 1, 1.1, 2 … 7 (no 'L')."""
import sys, re, copy
sys.path.insert(0, '/tmp/claude-0/s/456182216175/scratchpad/rerun')
import content as C
from renum import ren, leftovers
from dx import W, T
FIG = '/tmp/claude-0/s/456182216175/scratchpad/rerun/fig/'
OLDH = {'1': '3. Step L1 ', '1.1': '4. Step L1.1 ', '2': '5. Step L2 ', '3': '6. Step L3 ', '4': '7. Step L4 ', '4.1': '8. Step L4.1 ',
        '5.1': '9. Step L5.1 ', '5.2': '10. Step L5.2 ', '5.3': '11. Step L5.3 ', '5.4': '12. Step L5.4 ', '5.5': '13. Step L5.5 ',
        '5.6': '14. Step L5.6 ', '5.7': '15. Step L5.7 ', '6': '16. Step L6 ', '7': '17. Step L7 '}
f3 = lambda v: '' if v != v else f'{v:.3f}'
f2 = lambda v: '–' if v != v else f'{v:.2f}'

def _h(r, code):
    return r.find(OLDH[code])

def _next_h1(r, h):
    E = r.els(); i = E.index(h)
    for e in E[i + 1:]:
        if e.tag == W('w:p') and r._style(e) == 'Heading1':
            return e
    raise KeyError('next heading')

def step_blocks(r):
    """before the 'Results' heading of each step: input / output / why table and the parameter table"""
    for code, d in C.STEP.items():
        if code == '5':
            continue
        h = _h(r, code); res = r.find('Results', start=h)
        els = [r.H('Input, output, parameters and choice of approach', 2),
               r.P(f'This part lists what Step {code} receives, what it passes on, why this approach was chosen and what each setting means.'),
               r.CAP('Table 1.', f'Step {code}: input, output and reason for the approach.'),
               r.TBL(['Item', 'Description'], [['Input', d['input']], ['Output (passed on)', d['output']], ['Why this approach', d['why']]],
                     widths=[1.5, 6.5], bold_first_col=True)]
        if d['params']:
            els += [r.CAP('Table 1.', f'Step {code}: parameters – value used, what each shows or controls, and why this value.'),
                    r.TBL(['Parameter', 'Value used', 'What it shows or controls', 'Why this value'], [list(p) for p in d['params']],
                          widths=[1.6, 2.1, 2.2, 2.4], bold_first_col=True)]
        r.before(res, els)

def step5_overview(r):
    h = _h(r, '5.1'); d = C.STEP['5']
    rows = [[k, C.STEP[k]['input'].split(':')[0][:90], C.STEP[k]['output'].split('. Passed')[0][:220]] for k in ['5.1', '5.2', '5.3', '5.4', '5.5', '5.6', '5.7']]
    r.before(h, [r.H('Step 5 – Leaf response, feature selection and separability (overview)', 1), r.P(d['why']),
                 r.P('Steps 5.1 and 5.7 describe all 2255 leaves and select nothing. Steps 5.2–5.6 use the 1571 training leaves only, so the test leaves of Step 7 play no part in the selection.'),
                 r.CAP('Table 1.', 'Sub-steps of Step 5 with their main output.'),
                 r.TBL(['Step', 'Leaves used', 'Main output'], rows, widths=[0.7, 2.2, 5.1], bold_first_col=True)])

def scatter(r):
    h = _h(r, '5.5')
    els = [r.H('Important indices by class (scatter matrix)', 2),
           r.P('To see how the classes spread over the most important indices, the six indices with the largest ReliefF weight in each task were plotted pair by pair for all 2255 leaves, as Mahlein et al. (2010) did for sugar-beet diseases. Continuum-removal parameters were left out because they are wavelengths or areas, not indices. Healthy (grade 0) points are drawn last so that they stay visible.'),
           r.CAP('Table 1.', 'The six most important indices of each task (largest ReliefF weight among the indices kept by the |r| > 0.9 filter).')]
    rows = []
    import pandas as pd
    for t in 'AB':
        s = pd.read_csv(f'{C.NEW}/top_indices_{t}.csv')
        for _, x in s.iterrows():
            rows.append([t, int(x['rank']), x.feature, C.IDX_DESC.get(x.feature, ''), f"{x.weight:.4f}", f"{x.r_with_grade:.2f}"])
    els.append(r.TBL(['Task', 'Rank', 'Index', 'Formula / meaning', 'ReliefF weight', 'r with grade'], rows, widths=[0.6, 0.6, 1.1, 3.6, 1.1, 1.0]))
    els += [r.FIG(FIG + 'N_scatter_A.png', 'Scatter matrix, Task A'), r.CAP('Figure 1.', 'Task A: scatter matrix of the six most important indices, healthy (green) and diseased (red) leaves.', fig=True),
            r.P('Healthy leaves lie at one end of each index (high WRI, HI and REP) and diseased leaves spread from there towards lower values. The classes overlap at the healthy end, where most grade-1 leaves lie; no single pair separates them completely, which is why a multivariate model is needed.'),
            r.FIG(FIG + 'N_scatter_B.png', 'Scatter matrix, Task B'), r.CAP('Figure 1.', 'Task B: scatter matrix of the six most important indices, coloured by grade.', fig=True),
            r.P('The grades form a gradient along REP, RVSI, RR and PSSRb (grade 0 at one end, grade 9 at the other), but neighbouring grades overlap strongly, in line with the small JM distances between neighbouring grades (Step 5.6). The two branches visible in ARI (against REP, RR and PSSRb) follow the measurement date: the upper branch is the 13 March leaves (628 of 648), the lower one the three earlier dates.')]
    r.before(h, els)

def architecture(r):
    h = _h(r, '6'); res = r.find('Results', start=h)
    els = [r.H('Model architectures and how they were adapted to this data set', 2)]
    els += [r.P(t) for t in C.ARCH_TEXT]
    els += [r.CAP('Table 1.', 'Architecture of every model, the input it receives and what was changed for the leaf data (A = Task A, B = Task B).'),
            r.TBL(C.ARCH_HEAD, C.ARCH, widths=[1.1, 1.6, 2.4, 1.3, 1.8, 1.0, 1.0], bold_first_col=True)]
    hd, rows = C.arch_training()
    els += [r.CAP('Table 1.', 'Training of the networks: epochs run (early stopping after 60 epochs without improvement), best epoch and its validation macro-F1.'),
            r.TBL(hd, rows, widths=[0.6, 1.8, 1.0, 1.0, 1.4, 1.6])]
    r.before(res, els)

def per_class_and_date(r):
    h = r.find('18. Cross-check')
    els = [r.H('F1 of each class (imbalanced data)', 2),
           r.P('With unequal classes, one overall number can hide a class that a model misses. The F1 of each class – the balance of precision (how many leaves called "class c" are really class c) and recall (how many class-c leaves are found) – shows this directly. Macro-F1 is the plain mean of the class F1 values, so every class counts equally regardless of its size.')]
    for t in 'AB':
        T = C.per_class(t); cls = [c for c in T.columns if c.startswith('F1 ')]
        import pandas as pd
        n = pd.read_csv(f'{C.NEW}/per_class_n_{t}.csv')['test leaves'].tolist()
        rows = [[m + (' ★' if ch else '')] + [f3(v) for v in row] for m, ch, row in zip(T.model, T.chosen, T[cls + ['macro-F1']].values)]
        els += [r.CAP('Table 1.', f'Task {t}: F1 of each class on the 684 test leaves (★ = chosen before the test). Test leaves per class: ' + ', '.join(f'{c[3:]} {k}' for c, k in zip(cls, n)) + '.'),
                r.TBL(['Model'] + [c[3:] for c in cls] + ['macro-F1'], rows, widths=[1.8] + [1.0] * (len(cls) + 1), bold_first_col=True),
                r.FIG(FIG + f'N_perclass_{t}.png', f'Per-class F1, Task {t}', width_in=(5.0 if t == 'A' else 6.4)),
                r.CAP('Figure 1.', f'Task {t}: F1 of each class for every model (green = high, red = low).', fig=True)]
    els += [r.P('Task A: every model finds diseased leaves better (F1 0.78–0.93) than healthy leaves (0.59–0.80), because healthy leaves are fewer (170 of 684) and late-season healthy leaves look partly like diseased ones. The chosen DNN-F1 has F1 0.758 (healthy) and 0.903 (diseased); ResNet18 is highest in both (0.802, 0.927).'),
            r.P('Task B: grade 0 is found best by every model (F1 0.55–0.78), grade 1 moderately (0.32–0.47), and grades 3–9 poorly (0.04–0.39). No model is best for every grade: DNN-F1 is best for grade 0, the random forest for grades 1 and 9, EfficientNet-B0 for grades 3 and 5, DT-EDNet for grade 7. The rare grades 7 and 9 have the lowest and most variable F1, because they have the fewest leaves and overlap with their neighbours.'),
            r.H('F1 by measurement date', 2),
            r.P('Tomaszewski et al. (2023) showed how the F1 of tomato-disease detection rose in the days after inoculation and fitted a linear trend with a reference line at F1 = 0.8. The same view is given here for the four measurement dates (11 Feb, 24 Feb, 3 Mar, 13 Mar 2026): the test leaves of each date are scored separately. On 11 February the diseased test leaves were mostly grade 1 (44 of 60) and grades 7 and 9 were absent, so the macro-F1 of a date uses only the classes present on that date.')]
    for t in 'AB':
        D = C.by_date(t); dates = sorted(D.date.unique())
        P = D.pivot(index='model', columns='date', values='macro_F1')
        order = list(dict.fromkeys(D.model)); rows = [[m] + [f3(P.loc[m, d]) for d in dates] for m in order]
        els += [r.CAP('Table 1.', f'Task {t}: macro-F1 of every model on each date (test leaves of that date; n = ' + ', '.join(str(int(D[D.date == d].n.iloc[0])) for d in dates) + ').'),
                r.TBL(['Model'] + dates, rows, widths=[1.8] + [1.2] * len(dates), bold_first_col=True)]
        ch = D[D.chosen]; cls = [c for c in D.columns if c.startswith('F1 ')]
        rows = [[c[3:]] + [f2(ch[ch.date == d][c].iloc[0]) + f" (n {int(ch[ch.date == d]['n ' + c[3:]].iloc[0])})" for d in dates] for c in cls]
        els += [r.CAP('Table 1.', f'Task {t}: F1 of each class of the chosen model ({C.per_class(t)[C.per_class(t).chosen].model.iloc[0]}) on each date (n = test leaves of the class; – = class absent).'),
                r.TBL(['Class'] + dates, rows, widths=[1.4] + [1.4] * len(dates), bold_first_col=True),
                r.FIG(FIG + f'N_f1date_{t}.png', f'F1 by date, Task {t}'),
                r.CAP('Figure 1.', f'Task {t}: left – macro-F1 of every model by date; right – F1 of each class of the chosen model with its linear trend; dashed red line = F1 0.8.', fig=True)]
    tr = C.trend('A'); x = tr[(tr.chosen) & (tr.measure == 'F1 diseased')].iloc[0]
    els += [r.P(f'Task A: the diseased-class F1 of DNN-F1 rose from 0.45 (11 Feb) to 0.97 (24 Feb), 0.94 and 0.93; its linear trend rose by {x.slope_per_day:.3f} per day (R² {x.R2:.2f}) and crossed F1 = 0.8 about {x.day_trend_reaches_0_8:.0f} days after 11 February. The healthy-class F1 stayed between 0.71 and 0.90 with no trend. All models except PLS-DA gave their lowest macro-F1 on 11 February, when the disease was at its earliest stage – the pattern Tomaszewski et al. (2023) reported for the first days after inoculation.'),
            r.P('Task B: macro-F1 stayed at 0.28–0.40 on every date for the best models; there is no clear time trend. Grade 1 was found well early (F1 0.66 on 11 Feb) but not on 13 March (9 test leaves), while grades 3 and 5 improved as they became more frequent. With four dates and few leaves of some grades per date, these per-date values are indicative only.'),
            r.CAP('Table 1.', 'Linear trend of F1 over days after 11 February for the chosen models (as Tomaszewski et al., 2023); day = when the trend reaches F1 0.8.')]
    rows = []
    for t in 'AB':
        tr = C.trend(t)
        for _, x in tr[tr.chosen].iterrows():
            rows.append([t, x.model, x.measure.replace('_', '-'), f'{x.slope_per_day:+.4f}', f'{x.R2:.2f}', ('–' if x.day_trend_reaches_0_8 != x.day_trend_reaches_0_8 else f'{x.day_trend_reaches_0_8:.0f}'), f'{x.first_value:.2f} → {x.last_value:.2f}'])
    els.append(r.TBL(['Task', 'Model', 'Measure', 'Slope per day', 'R²', 'Day F1 = 0.8', 'First → last date'], rows, widths=[0.6, 1.3, 1.5, 1.1, 0.7, 1.1, 1.5]))
    r.before(h, els)

def discussion_conclusion(r):
    h = r.find('References')
    els = [r.H('Discussion', 1)]
    for title, paras in C.DISCUSSION:
        els.append(r.H(title, 2)); els += [r.P(p) for p in paras]
    els += [r.H('Conclusion', 1), r.P('The main conclusions of the 2025-26 leaf analysis (Tasks A and B) are:')]
    els += [r.P(f'{k}. {t}') for k, t in enumerate(C.CONCLUSION, 1)]
    els += [r.P('In short: the leaf spectrum is a reliable detector of white rust and a useful but coarse estimator of its severity. The same split by plot, imbalance handling, per-class F1 and test-once rule will be kept for the UAV analysis of 2026-27, where spatial information should let the image networks add value.')]
    r.before(h, els)

def headings(r):
    """'3. Step L1 – …' → 'Step 1 – …'; other numbered chapters without the number"""
    for p in r.b.iter(W('w:p')):
        st = r._style(p)
        if st not in ('Heading1', 'Heading2'):
            continue
        t = T(p); n = re.sub(r'^\d+\.\s+', '', t)
        n = {'Purpose, data and design': 'Introduction – purpose, data and design', 'Main findings': 'Summary of the main findings'}.get(n, n)
        if n != t:
            r.set_text(p, n)

def rename_all(r):
    """step codes in every text run of the document; paragraphs whose code spans runs are rebuilt"""
    nrun = npar = 0
    # tables whose first column holds step codes ("Step") or check codes ("Code" + "Check"): bare numbers
    for tb in r.b.iter(W('w:tbl')):
        rows = [x for x in tb if x.tag == W('w:tr')]
        cells = [[c for c in x if c.tag == W('w:tc')] for x in rows]
        if not cells or not cells[0]:
            continue
        h0 = T(cells[0][0]).strip(); h1 = T(cells[0][1]).strip() if len(cells[0]) > 1 else ''
        if h0 == 'Step' or (h0 == 'Code' and h1 == 'Check'):
            if h0 == 'Code':
                r.set_text(cells[0][0].find(W('w:p')), 'No.')
            for c in cells[1:]:
                v = T(c[0]).strip()
                m = re.fullmatch(r'L((?:10|[1-9])(?:\.\d{1,2})?)', v)
                if m:
                    num = m.group(1)
                    if h0 == 'Code':
                        num = num.split('.', 1)[1]          # L1.7 = check 7 of step 1
                    r.set_text(c[0].find(W('w:p')), num); nrun += 1
    for t in r.b.iter(W('w:t')):
        if t.text and 'L' in t.text:
            new = ren(t.text)
            if new != t.text:
                t.text = new; nrun += 1
    left = []
    for p in r.b.iter(W('w:p')):
        tx = T(p); lo = [x for x in leftovers(tx) if x not in ('L3', 'L5')]
        if lo:
            new = ren(tx)
            if not [x for x in leftovers(new) if x not in ('L3', 'L5')]:
                r.set_text(p, new); npar += 1
            else:
                left.append(tx[:120])
    return nrun, npar, left

def run(r):
    step_blocks(r); step5_overview(r); scatter(r); architecture(r); per_class_and_date(r); discussion_conclusion(r)
    headings(r)
    return rename_all(r)
