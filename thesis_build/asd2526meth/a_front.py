from c_lib import *


def add():
    B.append(dict(t='title', title='Leaf-level methodology for the 2025-26 ASD FieldSpec data: white rust of Indian mustard',
                  subtitle='Part L of the updated 2026-27 methodology applied to the 2025-26 leaf spectra (four dates, natural infection), with the leaf–canopy check for 24 February 2026. Methodology only – no results.'))
    B.append(dict(t='toc'))

    h1('How to use this document')
    nl('**Follow the steps in order** (master checklist, Section 1.6): L1 leaf table and checks → L1.1 detector join → L2 split → L3 pre-processing → L4 indices and red-edge parameters → L4.1 continuum removal → L5.1–L5.7 leaf response and feature selection → L6 models → L7 test metrics → L8 calendar and crop baseline → L9 (not applicable) → K1–K7 leaf–canopy check for 24 February 2026.',
       '**Each step has one card** with the same rows: concept (what); why (justification); position in the analysis (previous and next step); samples used; settings; what the papers did; how I follow the papers; how to do it with my data (numbered actions); checks to tick; output → next step; notes and alternatives; interview question → answer; references.',
       '**Tick every box** under "Check before the next step" before moving on.',
       '**The 15 test plots are fixed before any step** and their leaves are used once, at the end (Steps L7, L8, K6, K7).',
       '**The figures are schematic** (synthetic curves) and show how each result is drawn; the document contains no results of the 2025-26 data.')
    rows = [['Abbreviation', 'Meaning', 'Abbreviation', 'Meaning'],
            ['ASD', 'ASD FieldSpec spectroradiometer', 'MBD', 'maximum band depth'], ['BD', 'band depth (1 − CR)', 'NDSI / RSI', 'normalised difference / ratio spectral index'],
            ['CR', 'continuum-removed reflectance', 'OW', 'optimal wavelengths (SHAP-CARS)'], ['DAS', 'days after sowing', 'PCA', 'principal component analysis'],
            ['DI', 'disease index (%)', 'REP', 'red-edge position'], ['D_{r} / SD_{r}', 'red-edge amplitude / red-edge area', 'SFFS', 'sequential floating forward selection'],
            ['DSF', 'disease-specific feature set', 'SG', 'Savitzky–Golay filter'], ['FD', 'first derivative', 'VIF', 'variance inflation factor'],
            ['JM', 'Jeffries–Matusita distance', 'WRI', 'White Rust Index'], ['LL', 'lowest green leaf', 'L3, L5', '3rd and 5th fully expanded leaf from the top']]
    tab('abbr', rows=rows, caption='Abbreviations.', widths=[1500, 3300, 1500, 3300], size=16)

    h1('1. Purpose, data and design')
    p('This document gives the methodology for the leaf-level analysis of the ASD FieldSpec spectra collected in the 2025-26 season. It follows Part L of the updated 2026-27 methodology (same split by plots, same pre-processing, indices, continuum removal, feature selection, models, metrics and calendar and crop baseline without weather) and states, step by step, how each step is carried out with the 2025-26 data. '
      'All dates, growth stages, varieties and leaf positions are pooled into one leaf table, so that one set of features and one model per task describes every leaf; the strata are shown separately in the leaf response (Step L5.1) and in the test metrics (Step L7).')
    h2('1.1 The 2025-26 data')
    rows = [['Item', '2025-26 data'],
            ['Field trial', 'ICAR-IARI, New Delhi; 48 plots; block C (plots 1–12) protected with fungicide (healthy); replications R1 (plots 37–48), R2 (25–36) and R3 (13–24) unsprayed; natural white rust infection'],
            ['Treatments', '3 varieties (V1, V2, V3) × 4 sowing dates (D1 9 Dec 2025, D2 18 Dec 2025, D3 27 Dec 2025, D4 9 Jan 2026) = 12 treatments, each in block C and in R1–R3'],
            ['Leaf spectra', 'ASD FieldSpec with the leaf clip (own light source), 350–2500 nm at 1 nm; 11 Feb, 24 Feb, 3 Mar and 13 Mar 2026; leaves L3, L5 and LL of the sampled plants; one spectrum per leaf in the export files (instrument average)'],
            ['Files', 'four export files (one per date): one column per leaf, header rows with plot, variety, growth stage, status, leaf position and grade'],
            ['Leaf grade', '0, 1, 3, 5, 7, 9 on the 0–9 leaf-area scale (Mayee and Datar, 1986)'],
            ['Growth stage', 'vegetative, flowering or pod formation (recorded with each leaf)'],
            ['Covariates', 'date, days after sowing (DAS = sampling date − sowing date), variety, sowing date, growth stage, leaf position; weather recorded but not used in any model (Step L8)'],
            ['UAV data', 'Headwall hyperspectral image of 24 Feb 2026: crop-mask mean spectrum of each of the 48 plots (483 bands) for the leaf–canopy check (K steps)']]
    tab('data2526', rows=rows, caption='The 2025-26 data used by this methodology.', widths=[1800, 7800], size=16)
    rows = [['Task', 'Label', 'Models'], ['A', 'healthy (grade 0) vs diseased (grade > 0)', 'classifiers'], ['B', 'the six grades (0, 1, 3, 5, 7, 9)', 'classifiers (ordered classes)'], ['C', 'grade as a number', 'regressors']]
    tab('tasks', rows=rows, caption='The three tasks at leaf level.', widths=[900, 5600, 3100], size=16)
    h2('1.2 Differences between the 2025-26 data and the 2026-27 plan')
    rows = [['Item', '2026-27 plan', '2025-26 data', 'How the methodology handles it'],
            ['Infection', 'inoculated on 30 Dec 2026 (known DAI)', 'natural infection (no inoculation date)', 'DAS instead of DAI in the baseline (L8); no pre-symptomatic leaves (L9 not applicable)'],
            ['Dates', 'baseline + 13 dates', '4 dates', 'date is a stratum in L5.1 and L7 and the block of the leave-one-date-out test (L8)'],
            ['Readings per leaf', '2 readings averaged', 'one spectrum per leaf (instrument average)', 'no averaging (L1)'],
            ['Healthy plots', 'one healthy plot per treatment', 'block C (12 plots) protected with fungicide', 'same test plots; the baseline uses the 36 unsprayed plots only (L8)'],
            ['Detector join', 'parabolic correction at export + check', 'export files checked again', '990–1010 nm removed from every spectrum; two spectral segments (L1.1, L3)'],
            ['UAV link', 'subplots on 13 dates', 'plot means on 24 Feb 2026 only', 'K1, K3, K4, K6 and K7; K2 and K5 not applicable']]
    tab('diff', rows=rows, caption='Differences between the 2025-26 data and the 2026-27 plan.', widths=[1500, 2300, 2400, 3400], size=15)
    h2('1.3 Changes from the earlier 2025-26 leaf methodology')
    rows = [['Item', 'Earlier 2025-26 report', 'This methodology', 'Reference'],
            ['Detector join (1000 nm)', 'step left in the data; first-derivative bands 995–1005 nm left out of band selection', '990–1010 nm removed from every spectrum; smoothing, derivative and continuum removal per segment', 'Eljanyani et al. (2026); Hueni and Bialek (2017)'],
            ['5-nm bands', '401 reflectance + 401 derivative bands', '396 + 396 (centres 990–1010 nm removed)', 'Mandal et al. (2023)'],
            ['Continuum removal', 'not included', 'whole-spectrum CR curves and 21 band-depth parameters in 7 absorption regions', 'Shukla et al. (2023); Kokaly and Clark (1999)'],
            ['Redundancy filter of indices', '|r| ≥ 0.95', 'greedy filter: keep the most relevant index, remove indices with |r| > 0.9 to it', 'Lin et al. (2024)'],
            ['Baseline model', 'covariates including 7-day weather and favourable days, all leaves', 'calendar and crop baseline without weather (DAS, variety, sowing date, growth stage, leaf position), unsprayed plots only, within-date and leave-one-date-out tests', 'Meyer et al. (2018); Roberts et al. (2017)'],
            ['Leaf response', 'curves by grade and selected strata', 'curves of every grade for each variety, growth stage, date and leaf position (reflectance, derivative, continuum-removed, difference from grade 0, correlation)', 'Mandal et al. (2023); Shukla et al. (2023)'],
            ['Red-edge parameters', 'definitions in a table', 'formulas, worksheet formulas and a schematic figure (Step L4)', 'Zhang et al. (2012); Mandal et al. (2022)'],
            ['Leaf–canopy link', 'one step (24 Feb)', 'K1, K3, K4, K6 and K7 of Part K', 'Bohnenkamp et al. (2019)'],
            ['Outlier screening', 'Isolation Forest flags', 'checks of Step L1 (range, duplicates, record sheet)', '–'],
            ['Grading key citation', 'Conn et al. (1990)', 'Mayee and Datar (1986), as in the updated methodology', 'Mayee and Datar (1986)']]
    tab('changes', rows=rows, caption='Changes from the earlier 2025-26 leaf methodology.', widths=[1700, 2500, 3300, 2100], size=15)
    myfig('chain', 'm01_chain.png', 'Order of the steps of the 2025-26 leaf methodology.')
    h2('1.4 One normalisation scheme')
    rows = [['Layer', 'Where', 'What is normalised', 'How'],
            ['1 Physical', 'export, L1.1', 'radiance to reflectance; detector join', 'white reference of the instrument; 990–1010 nm removed'],
            ['2 Formula features', 'L3, L4, L4.1', 'first derivative, indices, red-edge and continuum-removal parameters', 'formulas on the smoothed, unscaled reflectance'],
            ['3 Scaling', 'L3 (once)', 'every feature that enters selection, PCA or models', 'z-score with the mean and SD of the training leaves; the same constants for the test leaves']]
    tab('norm', rows=rows, caption='Normalisation is done once, in this order; band-pair searches, indices, the WRI search and continuum removal use the unscaled reflectance.', widths=[1500, 1600, 3300, 3200], size=15)
    h2('1.5 Validation used in this methodology')
    rows = [['Validation', 'Fitted on', 'Checked on', 'Used in', 'Reference'],
            ['Grouped hold-out by plot', '33 training plots', '15 test plots (once)', 'L7, L8, K6, K7', 'Roberts et al. (2017)'],
            ['GroupKFold(3) by plot', '2 folds of the training plots', '3rd fold', 'SFFS and grid search (L6), CARS subsets (L5.2), M0–M2 tuning (L8)', 'Roberts et al. (2017)'],
            ['Monte Carlo cross-validation by plot', 'random 2/3 of training plots', 'remaining 1/3', 'PLS components in CARS (L5.2)', 'Ma et al. (2026)'],
            ['22 : 11 plot division', '22 training plots', '11 validation plots', 'early stopping of the networks (L6)', 'Ma et al. (2026)'],
            ['Repeated GroupKFold(3)', 'training plots', 'held-out folds', 'SFFS stability (L6)', 'Roberts et al. (2017)'],
            ['Plot bootstrap (2000)', '–', 'test plots resampled', '95% intervals of all test metrics and ΔS, ΔC', 'Roberts et al. (2017)'],
            ['Within-date and leave-one-date-out', 'other dates', 'one date', 'calendar and crop check (L8)', 'Meyer et al. (2018)']]
    tab('valid', rows=rows, caption='Validation types and their data.', widths=[2200, 1800, 1700, 2300, 1600], size=15)
    h2('1.6 Master checklist')
    B.append(dict(t='placeholder'))
