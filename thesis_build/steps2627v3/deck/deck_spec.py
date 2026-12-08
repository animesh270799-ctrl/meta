"""Slide plan of the detailed methodology deck 2026-27 (version 3): data collection → methodology, objective by objective, references with every step.
No demo figures and no dummy numbers. Writes spec.json for deck.js."""
import json, os, re, math
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'meth2627v3')
D = json.load(open(os.path.join(SRC, 'steps_v3.json')))
ST = {r['code']: r for r in D['steps']}; TAB = D['tables']
exec(open(os.path.join(HERE, 'methods.py')).read())
SUP = str.maketrans('0123456789−-+', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻⁺'); SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')


def clean(t):
    t = t.replace('~~', '')
    t = re.sub(r'\^\{([^}]*)\}', lambda m: m.group(1).translate(SUP) if re.fullmatch(r'[0-9−\-+]+', m.group(1)) else '^' + m.group(1), t)
    t = re.sub(r'_\{([^}]*)\}', lambda m: m.group(1).translate(SUB) if m.group(1).isdigit() else m.group(1), t)
    return t


def fig(name):
    p = os.path.join(SRC, 'fig', name); w, h = Image.open(p).size
    return dict(path=os.path.abspath(p), w=w, h=h)


SL = []; SEC = ['']
def sec(name, sub, codes=None):
    SEC[0] = name; SL.append(dict(type='section', sec=name, title=name, sub=sub, items=codes or []))
def bul(title, items, refs='', fig_=None, panel=None, tag='', figpos='right'):
    SL.append(dict(type='bul', sec=SEC[0], title=title, tag=tag, items=[clean(i) for i in items], refs=refs, fig=fig(fig_) if fig_ else None, panel=panel, figpos=figpos))
def tab(title, key=None, rows=None, colW=None, fs=12, refs='', note='', tag='', keep=None):
    r = rows if rows is not None else TAB[key]['rows']
    if keep: r = [[row[j] for j in keep] for row in r]
    r = [[clean(str(c)) for c in row] for row in r]
    n = len(r[0]); colW = colW or [round(12.43 / n, 2)] * n
    SL.append(dict(type='tab', sec=SEC[0], title=title, tag=tag, rows=r, colW=colW, fs=fs, refs=refs, note=clean(note)))
def figs(title, f, caption='', refs='', side=None, tag='', fw=None):
    SL.append(dict(type='fig', sec=SEC[0], title=title, tag=tag, fig=fig(f), caption=clean(caption), refs=refs, side=side, fw=fw))


def out_short(o):
    o = clean(o).split(' → ')[0].strip().rstrip('.')
    return o


def steps(title, codes, tag=''):
    """step tables: Step | Method | Output | References, paginated by estimated height."""
    CW = [2.0, 5.45, 2.55, 2.43]; CPL = [w * 13.5 for w in CW]   # characters per line at 13 pt Times
    def est(cells):
        return max(math.ceil(len(c) / cpl) for c, cpl in zip(cells, CPL)) * 0.205 + 0.08
    items = []
    for c in codes:
        r = ST[c]
        cells = ['%s – %s' % (c, clean(r['title'])), clean(M[c]), out_short(r['out']), '; '.join(r['refs'][:3])]
        items.append((cells, est(cells)))
    total = sum(e for _, e in items); npg = max(1, math.ceil(total / 5.3))
    target = total / npg; pages, rows, h = [], [], 0
    for cells, e in items:
        if rows and (h + e > 5.45 or (h >= target and len(pages) < npg - 1)):
            pages.append(rows); rows, h = [], 0
        rows.append(cells); h += e
    if rows: pages.append(rows)
    if len(pages) > 1 and len(pages[-1]) == 1:
        if sum(est(c) for c in pages[-2] + pages[-1]) <= 5.9: pages[-2] += pages.pop()
    for i, p in enumerate(pages):
        SL.append(dict(type='steps', sec=SEC[0], title=title + ((' (%d/%d)' % (i + 1, len(pages))) if len(pages) > 1 else ''), tag=tag, rows=p, colW=CW))


def codes_of(prefix):
    return [r['code'] for r in D['steps'] if r['code'] == prefix or r['code'].startswith(prefix)]

# ------------------------------------------------------------------ introduction
SL.append(dict(type='title', sec='Introduction', title='AI-based Multimodal UAV Sensing of White Rust in Indian Mustard',
               sub=['Complete methodology, season 2026-27 (version 3): from data collection to analysis, objective by objective, with references',
                    'Animesh Panda · Ph.D. (Agricultural Physics) · ICAR-Indian Agricultural Research Institute, New Delhi']))
SEC[0] = 'Introduction'
bul('Outline', ['**Objectives and levels of analysis** – canopy (UAV), leaf (ASD) and plant (glasshouse)',
                '**Part A – Data collection** – field design, inoculation, healthy plots, sensors and timelines, scoring, ASD, labels, farmers\' fields',
                '**Parts B–D – Preparation** – UAV processing, features, split, validation and the single z-score',
                '**Objectives 1–3** – characterisation, detection and severity by data fusion, pre-symptomatic prediction',
                '**Part S** – staghead severity · **Part L** – leaf level · **Part K** – leaf–canopy link · **Part N** – glasshouse, plant level',
                '**Expected outcomes and work plan**'], tag='Introduction')
tab('Objectives, questions and outputs', 'objectives', colW=[2.6, 3.6, 3.1, 3.13], fs=14, tag='Introduction',
    refs='Ma et al. (2026); Feng et al. (2022); Maimaitijiang et al. (2020); Tian et al. (2021)')
tab('Three levels of analysis', 'levels', colW=[1.7, 3.2, 2.7, 2.6, 2.23], fs=14, tag='Introduction',
    refs='Bohnenkamp et al. (2019); Baranowski et al. (2015); Ma et al. (2026)')
figs('Overall workflow', 'g01_workflow.png', 'Part A and Parts B–D are done once; the three objectives are answered at canopy, leaf and plant level.', tag='Introduction')
bul('Rules that hold in every step', ['**One sample** = one subplot on one date (canopy), one leaf on one date (leaf) or one plant on one date (plant); all samples of a plot (pot) stay on one side of the split.',
     '**Test plots fixed before the first flight** and used once, at the end of each objective (15 of 48 plots).',
     '**Everything that learns** – feature selection, tuning, early stopping, z-score constants – uses the training plots only.',
     '**z-score once, at the beginning** (Step D3): after feature extraction and the split, before any selection; no later step scales again.',
     '**Features are selected for each camera separately**; cameras are joined only for the fused sensor sets.',
     '**Every best sensor model is compared with a calendar and crop baseline**, because severity also rises with time and differs by variety and sowing date.'],
    refs='Ma et al. (2026); Roberts et al. (2017); Hastie et al. (2009); Mustafa et al. (2023); Meyer et al. (2018)', tag='Introduction')

# ------------------------------------------------------------------ Part A
sec('Part A – Field experiment and data collection', 'Field (NePPA), farmers\' fields and glasshouse summary', codes_of('A'))
bul('Field experiment: design and layout', ['**12 treatments** = 4 sowing dates (19 Nov, 26 Nov, 3 Dec, 10 Dec 2026) × 3 varieties (PM 26, Pusa Vijay, PM 37).',
     '**36 inoculated plots** (R3, R2, R1) and **12 healthy plots** in a separate block, 10 m apart; plots 5 m × 3 m, each with 4 subplots (2.5 m × 1.5 m).',
     '**Inoculation** 30 Dec 2026; crop age 41, 34, 27 and 20 days for D1–D4.',
     '**Fixed 7:3 split** by whole plots (colours in the layout).'],
    refs='Mishra et al. (2009); Guo et al. (2021); Liu et al. (2024); Chattopadhyay et al. (2011)', fig_='g02_layout.png', tag='Part A')
steps('Part A – design, inoculation and healthy plots', ['A1', 'A1.1', 'A1.2'], tag='Part A')
tab('Is 30 December 2026 a suitable inoculation date?', 'inocevid', colW=[2.4, 5.4, 4.63], fs=12, tag='Part A',
    refs='Chattopadhyay et al. (2011); Verma et al. (2023); Chatterjee et al. (2022); Pandey et al. (2013); Chou et al. (2000)')
tab('Sensors on the UAV and on the ground', rows=[['Sensor', 'Platform', 'Range and resolution', 'What it records', 'Steps'],
     ['Headwall Co-Aligned HP (hyperspectral)', 'UAV', '400–2500 nm, 483 usable bands, about 2.2 cm', 'pigments, structure, water (all analyses)', 'B1–B13, C1–C3'],
     ['Headwall Nano-Hyperspec', 'UAV (back-up); glasshouse line scan', '400–1000 nm', 'VNIR back-up record; plant images in the glasshouse', 'A2, N4'],
     ['MicaSense RedEdge-MX (multispectral)', 'UAV; glasshouse stand', '475, 560, 668, 717, 840 nm, about 2 cm', 'bands, indices, texture', 'C4, N4'],
     ['DJI Phantom RGB camera', 'UAV', 'about 0.8 cm', 'colour, texture, crop height', 'C4'],
     ['FLIR Vue Pro R (thermal)', 'UAV; glasshouse stand', '7.5–13.5 µm, about 3.9 cm', 'canopy temperature, CTD, CTR, NRCT', 'C5, N4'],
     ['ASD FieldSpec spectroradiometer', 'ground (leaf clip, contact probe)', '350–2500 nm', 'leaf spectra of graded leaves', 'A4, Part L, N6'],
     ['Digital camera (RGB)', 'ground', '—', 'photographs of scored subplots and plants', 'A3, N4'],
     ['Plant canopy analyser (LAI-2200C)', 'ground', '1 above + 4 below-canopy readings', 'leaf area index', 'A7'],
     ['IRGA (LI-6400)', 'ground', 'leaf L3', 'photosynthesis, transpiration, stomatal conductance', 'A7, N7']],
    colW=[3.0, 2.3, 2.7, 3.0, 1.43], fs=12, tag='Part A', refs='Ma et al. (2026); Feng et al. (2022); Liu et al. (2024); Calderón et al. (2014); Welles and Norman (1991)')
tab('Timeline of data collection – field (NePPA)', 'tl_field', colW=[1.5, 0.95, 1.0, 1.0, 0.95, 1.15, 0.95, 1.1, 1.05, 1.0, 0.75, 1.03], fs=9, tag='Part A',
    note='Baseline DAI −1; pre-symptomatic 2, 5, 8 DAI; post-symptomatic 12–75 DAI weekly; physiology 8, 19, 40 and 61 DAI.', refs='Ma et al. (2026); Liu et al. (2024); Stewart-Oaten et al. (1986)')
tab('Biophysico-chemical parameters and methods (8, 19, 40, 61 DAI)', 'physio', colW=[3.6, 5.2, 3.63], fs=12, tag='Part A',
    refs='Mishra et al. (2009); Calderón et al. (2013); Yu et al. (2025); Welles and Norman (1991)')
steps('Part A – flights, baseline, scoring and confirmation', ['A2', 'A2.1', 'A3', 'A3.1'], tag='Part A')
tab('Leaf grading key and disease index classes', rows=[['Grade / DI class', 'Leaf area with pustules (leaf grade)', 'Subplot DI (%) for the DI class', 'Class name'],
     ['0', '0', 'DI = 0', 'healthy'], ['1', '1–5%', '0 < DI ≤ 5', 'very low'], ['3', '6–10%', '5 < DI ≤ 10', 'low'], ['5', '11–25%', '10 < DI ≤ 25', 'moderate'],
     ['7', '26–50%', '25 < DI ≤ 50', 'high'], ['9', '> 50%', 'DI > 50', 'very high']], colW=[2.4, 3.6, 3.6, 2.83], fs=14, tag='Part A',
    note='Subplot DI = Σ(grade × number of leaves) / (9 × leaves examined) × 100, from 15 leaves (L3, L5, LL of 5 plants); both leaf surfaces checked.',
    refs='Conn et al. (1990); Mishra et al. (2009); Liu et al. (2024); Bock et al. (2010)')
steps('Part A – ASD leaves, labels, covariates and plant parameters', ['A4', 'A5', 'A6', 'A7'], tag='Part A')
tab('Pre-symptomatic labels: two groups only', 'presymlabels', colW=[2.2, 6.6, 3.63], fs=13, tag='Part A',
    note='No spray-effect check: the pre-symptomatic detection and characterisation are kept simple.', refs='Tian et al. (2021); Lv et al. (2023); Bohnenkamp et al. (2021)')
figs('Farmers\' fields: GPS and coloured flags (independent test)', 'g20_flags_ma.png', 'Method of Ma et al. (2026) (schematic supplied by the student); here six DI classes use five flag colours.',
     side=dict(rows=[[clean(c) for c in r] for r in TAB['flagcode']['rows']], colW=[0.95, 1.05, 0.95, 1.18]), refs='Ma et al. (2026); Yuan et al. (2025); Liu et al. (2026a)', tag='Part A', fw=8.1)
steps('Part A – farmers\' fields and glasshouse summary', ['A8', 'A9'], tag='Part A')

# ------------------------------------------------------------------ Part B
sec('Part B – UAV image processing (canopy level)', 'Steps B1–B13 as performed in ENVI and ArcMap', codes_of('B'))
figs('UAV processing chain', 'g06_processing.png', 'From raw images to the mean spectrum of the crop pixels of every subplot.', refs='Ma et al. (2026); Guo et al. (2021); Kruse et al. (1993); Aasen et al. (2018)', tag='Part B')
steps('Part B – UAV image processing', codes_of('B'), tag='Part B')
figs('Crop mask carried to the other cameras (native resolution)', 'g15_mask_transfer.png', 'Hyperspectral crop polygons laid over the multispectral, RGB and thermal grids with an inner buffer; no resampling.', refs='Leinonen and Jones (2004); Zhang et al. (2019a); Maimaitijiang et al. (2020)', tag='Part B')

# ------------------------------------------------------------------ Part C
sec('Part C – Features of the four cameras', 'Spectral, red-edge, continuum-removal, index, texture and thermal features', codes_of('C'))
tab('Feature groups before selection', 'featgroups', colW=[2.4, 8.0, 2.03], fs=13, tag='Part C', refs='Ma et al. (2026); Liu et al. (2024); Feng et al. (2022); Shukla et al. (2023)')
steps('Part C – features', codes_of('C'), tag='Part C')

# ------------------------------------------------------------------ Part D
sec('Part D – Split, validation and the single z-score', 'Rules used by every objective and level', codes_of('D'))
figs('7:3 split by whole plots', 'g05_split.png', '33 training plots (22 fit + 11 validation plots for the networks) and 15 test plots; leaves and subplots follow their plot.', refs='Ma et al. (2026); Mandal et al. (2023); Bijlwan et al. (2025); Hastie et al. (2009)', tag='Part D')
steps('Part D – split, validation, z-score, class balance, leakage', codes_of('D'), tag='Part D')
bul('z-score of every feature – once, at the beginning (Step D3)', ['**When:** after calibration, feature extraction (indices, derivative, continuum removal on reflectance) and the split; before any feature selection.',
     '**How:** z = (x − mean of the 33 training plots) / SD of the 33 training plots, for every feature of every camera; the same constants are applied to validation and test plots; constants stored.',
     '**Then:** every selection (SHAP–CARS, |r| filter, ReliefF, mRMR, VIF, JM), fusion (joining z-scores), SFFS, ML model and network reads these z-scores – no scaler inside any later step.',
     '**Separate tables, same rule:** leaves (end of L4), pre-symptomatic samples (Step 3.2), glasshouse plants (N12); farmers\' fields use the frozen IARI constants.',
     '**Not changed by the z-score:** random forest, correlation filters, VIF, mRMR, JM distance.'],
    refs='Feng et al. (2020); Huang et al. (2020); Shafiee et al. (2021); Bijlwan et al. (2025); Nguyen et al. (2021); Nguyen et al. (2023); Yu et al. (2025); Patil and Kumar (2022); Hastie et al. (2009)', tag='Part D',
    panel=['What the papers did', 'Feng 2020: StandardScaler fitted on the training set before fusing spectra of different sensors. Huang 2020: features standardised before fusion. Shafiee 2021: z-score before SFS + SVR. Bijlwan 2025: centred and scaled after the 70:30 split. Nguyen 2021, 2023: scaling before selection and models. Yu 2025; Patil and Kumar 2022: min–max once before the model.'])
tab('Which values every step reads after the single z-score', 'zuse', colW=[2.0, 3.9, 4.2, 2.33], fs=12, tag='Part D', refs='Feng et al. (2020); Hastie et al. (2009); Robnik-Šikonja and Kononenko (2003)')
tab('Normalisation layers – each done once', 'normsum', colW=[1.6, 1.7, 2.0, 3.0, 2.0, 2.13], fs=11, tag='Part D', refs='Feng et al. (2022); Lv et al. (2023); Bijlwan et al. (2025)')
tab('Types of validation used for every model', 'valtypes', colW=[2.0, 2.0, 2.0, 3.0, 1.6, 1.83], fs=10, tag='Part D', refs='Hastie et al. (2009); Roberts et al. (2017); Meyer et al. (2018)')

# ------------------------------------------------------------------ Objective 1
sec('Objective 1 – Characterisation of white rust (canopy level)', 'Response analysis, optimal wavelengths, indices, texture, per-camera selection, physiology, pre-symptomatic stage, weather', codes_of('1.'))
figs('Feature selection of each camera', 'g10_selection_chain.png', 'One method per feature type inside each camera, then VIF < 10 → disease-specific feature set (DSF) of the camera; all inputs are z-scores.', refs='Ma et al. (2026); Mustafa et al. (2023); Nitu et al. (2025); Lin et al. (2024)', tag='Objective 1')
steps('Objective 1 – response analysis and optimal wavelengths', codes_of('1.1') + codes_of('1.2'), tag='Objective 1')
steps('Objective 1 – indices, index selection and texture', codes_of('1.3') + codes_of('1.4') + codes_of('1.5'), tag='Objective 1')
bul('Redundancy threshold: |r| > 0.9', ['**Rule:** two features are redundant when their Pearson or Spearman |r| > 0.9; starting from the most relevant feature (|r| with DI, or JM distance for Task A), every feature above the limit is removed.',
     '**Why 0.9 and not 0.95:** no universal limit exists; > 0.9 is "strong redundancy" (Nitu et al., 2025); Lin et al. (2024) removed features with r > 0.9; Ruan et al. (2022) |R| > 0.9; Anderegg et al. (2019) used 0.9 (and 0.95 only for key time-points).',
     '**Used in:** Steps 1.4.1, 1.5.1, 1.6.2–1.6.4, L5.4, N13 and S4; continuum-removal parameters are part of the index group.'],
    refs='Nitu et al. (2025); Lin et al. (2024); Ruan et al. (2022); Anderegg et al. (2019)', tag='Objective 1')
steps('Objective 1 – feature selection of each camera', codes_of('1.6'), tag='Objective 1')
steps('Objective 1 – physiology and pre-symptomatic characterisation', codes_of('1.7') + codes_of('1.8'), tag='Objective 1')
tab('Station weather and disease progress (no microclimate data)', 'wxlevels', colW=[1.4, 4.1, 1.6, 1.6, 2.6, 1.13], fs=12, tag='Objective 1',
    refs='Chattopadhyay et al. (2011); Singh et al. (2024); Verma et al. (2023); Mehta (2019)')
steps('Objective 1 – station weather and disease progress', codes_of('1.9'), tag='Objective 1')

# ------------------------------------------------------------------ Objective 2
sec('Objective 2 – Detection and severity through AI-based data fusion (canopy level)', 'Tasks A (healthy vs diseased), B (DI class) and C (DI %); 15 sensor sets', codes_of('2.'))
tab('15 sensor sets', rows=[['Single camera', 'Two cameras', 'Three cameras', 'All four'],
     ['S1 hyperspectral (HS)', 'S5 HS + MS · S6 HS + RGB · S7 HS + TIR', 'S11 HS + MS + RGB', 'S15 HS + MS + RGB + TIR'],
     ['S2 multispectral (MS)', 'S8 MS + RGB · S9 MS + TIR', 'S12 HS + MS + TIR', ''], ['S3 RGB', 'S10 RGB + TIR', 'S13 HS + RGB + TIR', ''], ['S4 thermal (TIR)', '', 'S14 MS + RGB + TIR', '']],
    colW=[2.8, 4.2, 3.0, 2.43], fs=14, tag='Objective 2', note='Every set is run for Tasks A, B and C with the same training and test plots.', refs='Maimaitijiang et al. (2020); Feng et al. (2022); Mahlein et al. (2019)')
tab('Fusion levels', 'fusionlevels', colW=[1.8, 3.3, 3.0, 1.2, 3.13], fs=12, tag='Objective 2', refs='Maimaitijiang et al. (2020); Ouhami et al. (2021); Feng et al. (2020)')
steps('Objective 2 – fusion, selection and models', ['2.1', '2.2', '2.3', '2.4'], tag='Objective 2')
tab('Machine-learning models and tuning grids', 'mlgrid', colW=[2.4, 6.4, 3.63], fs=13, tag='Objective 2', refs='Tian et al. (2021); Lv et al. (2023); Yuan et al. (2025)')
steps('Objective 2 – networks and decision-level fusion', ['2.5', '2.5.1', '2.6'], tag='Objective 2')
tab('Network settings: DT-EDNet study and this study', 'dlset', colW=[2.6, 4.9, 4.93], fs=12, tag='Objective 2', refs='Ma et al. (2026)')
steps('Objective 2 – metrics, comparison, baseline, maps, farmers\' fields', ['2.7', '2.8', '2.9', '2.10', '2.11'], tag='Objective 2')

# ------------------------------------------------------------------ Objective 3
sec('Objective 3 – Pre-symptomatic prediction (canopy level)', 'Healthy vs later-infected subplots on 2, 5 and 8 DAI', codes_of('3.'))
steps('Objective 3 – labels and baseline corrections', ['3.1', '3.2'], tag='Objective 3')
bul('Step 3.2 – baseline corrections and their single z-score', ['**Part 1 – inputs:** unscaled features of every subplot on DAI −1 and on 2, 5, 8 DAI; groups of Step 3.1.',
     '**Part 2 – version 1 (healthy baseline):** ratio k(λ) = healthy baseline mean (DAI −1) / healthy mean of the date, per variety, from the 8 healthy training plots; corrected R* = R × k; indices, derivative and continuum removal recomputed from R*; thermal and texture aligned by difference.',
     '**Part 3 – version 2 (own baseline):** Δx = x(date) − x(same subplot, DAI −1).',
     '**Part 4 – z-score once per version:** mean and SD of the pre-symptomatic training samples; applied to the test samples.',
     '**Part 5 – use:** pre-symptomatic selection (1.8.2) and models (3.3–3.4) on both versions; the better version is kept on the training folds.'],
    refs='Lv et al. (2023); Stewart-Oaten et al. (1986); Vickers and Altman (2001); Bijlwan et al. (2025)', tag='Objective 3')
steps('Objective 3 – features, models, evaluation and risk maps', ['3.3', '3.4', '3.5', '3.6'], tag='Objective 3')

# ------------------------------------------------------------------ Part S
sec('Part S – Plot-level staghead severity', 'Staghead severity only (racemes with staghead / total racemes)', codes_of('S'))
steps('Part S – staghead severity', codes_of('S'), tag='Part S')

# ------------------------------------------------------------------ Part L
sec('Part L – ASD leaf spectra (leaf level)', 'The three objectives with single graded leaves of the centre plant', codes_of('L'))
figs('Steps of the leaf-level analysis', 'g14_leaf_chain.png', 'Leaf table → checks → split → pre-processing → indices and single z-score → Objective 1 → models → metrics → baseline → pre-symptomatic leaves.', refs='Tian et al. (2021); Mandal et al. (2023); Chen et al. (2023); Shukla et al. (2023)', tag='Part L')
steps('Part L – leaf-level analysis', codes_of('L'), tag='Part L')

# ------------------------------------------------------------------ Part K
sec('Part K – Link of leaf and canopy', 'ASD leaf spectra and UAV subplot spectra of the same subplot and date', codes_of('K'))
steps('Part K – leaf–canopy link', codes_of('K'), tag='Part K')

# ------------------------------------------------------------------ Part N
sec('Part N – Glasshouse pot study (plant level)', 'Division of Plant Pathology, IARI: moisture maintained to induce the disease', codes_of('N'))
figs('Glasshouse design: 48 pots, one plant per pot', 'g19_pot_layout.png', 'Healthy pots 1–12 in the isolation compartment; inoculated pots 13–24 (R3), 25–36 (R2), 37–48 (R1); code DxVy = sowing date x, variety y.',
     refs='Mishra et al. (2009); Veys et al. (2019); Baranowski et al. (2015)', tag='Part N')
bul('Glasshouse: treatments, inoculation and conditions', ['**Treatments:** D1–D4 sown at 10-day intervals (15 Nov, 25 Nov, 5 Dec, 15 Dec 2026) × V1 PM 26, V2 Pusa Vijay, V3 PM 37 = 12 treatments.',
     '**Pots:** 48 = 36 inoculated (12 treatments × 3 replications) + 12 healthy (one per treatment, separate compartment); one plant per pot.',
     '**Inoculation:** 4 Jan 2027 (50, 40, 30, 20 DAS); 10-µL droplets of 1.5 × 10⁵ zoosporangia mL⁻¹ on the adaxial leaf surface; healthy plants with water droplets.',
     '**Conditions:** polythene cover for 3 days; RH 80–90%, about 19 °C; logger every 30 min.',
     '**Data:** −1, 2, 5, 8 DAI, then every 7 days to 47 DAI (same intervals as the UAV); visual severity on every date.'],
    refs='Mishra et al. (2009); Dev et al. (2019); Pandey et al. (2013)', fig_='g16_pot_setup.png', tag='Part N', figpos='bottom')
tab('Timeline of data collection – glasshouse', 'tl_glass', colW=[1.8, 1.3, 1.35, 1.35, 1.1, 1.4, 1.45, 1.0, 1.68], fs=11, tag='Part N',
    note='Physiology (IRGA, RWC, MSI, chlorophyll a, b, carotenoids, anthocyanin, protein) on 8, 19, 33 and 47 DAI.', refs='Mahlein et al. (2019); Veys et al. (2019)')
figs('Steps of the glasshouse study', 'g18_pot_chain.png', 'Data collection (N1–N7), image processing and plant features (N8–N12), the three objectives at plant level (N13–N17).', refs='Veys et al. (2019); Mahlein et al. (2019); Maimaitijiang et al. (2017)', tag='Part N')
steps('Part N – glasshouse pot study', codes_of('N'), tag='Part N')
tab('Glasshouse samples per data set', 'potsamples', colW=[3.8, 3.2, 1.9, 1.8, 1.73], fs=13, tag='Part N', refs='Bijlwan et al. (2025); Ma et al. (2026)')

# ------------------------------------------------------------------ closing
sec('Expected outcomes and work plan', 'What each objective delivers and when')
tab('Expected outcomes', 'outcomes', colW=[1.6, 10.83], fs=18, tag='Outcomes', refs='Objectives of the study; Ma et al. (2026); Zarco-Tejada et al. (2018)')
tab('Six-month analysis plan', 'plan', colW=[1.0, 7.0, 4.43], fs=15, tag='Outcomes')
ch = TAB['corrected']['rows']
tab('Changes in version 3 of the methodology', rows=[['Item', 'Now (version 3)', 'Reference']] + [[r[0], r[2], r[3]] for r in ch[1:8]], colW=[2.2, 7.4, 2.83], fs=13, tag='Outcomes')
tab('Changes in version 3 of the methodology (continued)', rows=[['Item', 'Now (version 3)', 'Reference']] + [[r[0], r[2], r[3]] for r in ch[8:15]], colW=[2.2, 7.4, 2.83], fs=13, tag='Outcomes')
SL.append(dict(type='title', sec='Expected outcomes and work plan', title='Thank you', sub=['Methodology version 3 · steps and sub-steps in the companion Word file and Excel tracker']))
json.dump(SL, open(os.path.join(HERE, 'spec.json'), 'w'), ensure_ascii=False)
print('slides', len(SL))
