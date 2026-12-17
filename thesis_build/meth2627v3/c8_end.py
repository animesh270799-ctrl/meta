from c_lib import *
import re

SRC = open('/home/user/meta/thesis_build/method3/mf3_end.py').read()
NS = {}


def grab(start, end):
    i = SRC.index(start); j = SRC.index(end, i)
    exec(SRC[i:j], NS)


grab("H = [['Group'", "\nP('R_{λ}")
grab("ms = [['Feature'", "\nTAB('msidx'")
grab("rgb = [['Feature'", "\nTAB('rgbfeat'")
grab("tir = ", "\nTAB('tirfeat'")
NS['tir'] = [['Feature', 'Definition', 'Reference'],
             ['Canopy temperature statistics (6)', 'mean, median, standard deviation, 10th and 90th percentile of the ROI pixel temperatures; maximum temperature difference MTD = highest − lowest temperature', 'Liu et al. 2024; Oerke et al. 2006'],
             ['Canopy temperature difference (CTD)', 'CT_{i} − AT, with AT the air temperature at the flight', 'Feng et al. 2022; Calderón et al. 2014'],
             ['Canopy temperature ratio (CTR)', 'CT_{i} / AT', 'Feng et al. 2022'],
             ['Normalised relative canopy temperature (NRCT)', '(CT_{i} − CT_{min}) / (CT_{max} − CT_{min}), with the lowest and highest canopy temperature of the field on that date', 'Elsayed et al. 2017; Feng et al. 2022; Maimaitijiang et al. 2020'],
             ['Difference from healthy plots (ΔT)', 'CT_{i} − mean CT of the healthy training plots of the same date and variety', 'Oerke et al. 2006'],
             ['Thermal texture (8)', 'GLCM of the temperature image (64 levels over one common range; distance 1; mean of 0°, 45°, 90° and 135°): mean, variance, homogeneity, contrast, dissimilarity, entropy, second moment, correlation', 'Haralick et al. 1973; Feng et al. 2022']]


def add():
    h1('13. Work plan, software and record keeping')
    rows = [['Month', 'Work', 'Deliverable'],
            ['1', 'Parts A–B for all 14 dates (baseline + 13) and cameras; crop mask and subplot spectra; leaf table and checks (L1); confirmation leaves on 2, 5 and 8 DAI (A3.1); station weather table', 'calibrated, co-registered images; subplot crop-mask spectra; checked leaf table'],
            ['2', 'Parts C–D: features, covariates, split column, folds, the single z-score at the beginning (D3, L4); Activity 1.1; Step 1.8.0; L3–L5.1', 'feature tables, z-scored tables with their constants, covariate tables; response curves (canopy and leaf)'],
            ['3', 'Activities 1.2–1.9 and L5.2–L5.7; physiology statistics; station weather and disease progress (Activity 1.9)', 'optimal wavelengths, WRI, VI, TTFI, DSF (canopy and leaf); Objective 1 draft'],
            ['4', 'Objective 2: selection on training plots, ML and DNN-F1 for 15 sensor sets; leaf models (L6)', 'test metrics of all sensor sets; leaf results'],
            ['5', 'Objective 2: DT-EDNet and comparison networks, ablation, SHAP, calendar and crop baseline, maps; L7–L8; Part K', 'network comparison; maps; leaf–canopy link'],
            ['6', 'Objective 3 and L9; farmers\' field independent test (A8, 2.11); glasshouse pot study at plant level (Part N); writing', 'earliest detection day; risk maps; independent test; thesis chapters']]
    tab('plan', rows=rows, caption='Six-month analysis plan.', widths=[900, 5200, 3500], size=16)
    rows = [['Task', 'Software'], ['Image processing, co-registration, crop polygons, zonal statistics, ROI averages', 'ENVI or Python (GDAL, rasterio); Agisoft Metashape for mosaics'],
            ['Features, selection, machine learning', 'Python: numpy, pandas, scikit-learn, shap, ReliefF, mRMR, mlxtend (SFFS)'], ['Deep learning', 'PyTorch'], ['ASD files', 'ASD ViewSpec export; Python for the leaf table']]
    tab('software', rows=rows, caption='Software.', widths=[3600, 6000], size=16)
    bl('Fix random seeds (42); store the split column, inner folds and validation plots as files and reuse them for every sensor set and model.',
       'Log every setting: bands removed, ROI files, selected features, hyper-parameters, epochs.',
       'Keep raw, intermediate and final tables separate and versioned; never overwrite the raw ASD or image files.')

    h1('14. Definitions of indices and features')
    p('R_{λ} is the reflectance at λ nm (nearest available band). The same 48 published indices and 3 red-edge parameters are used for the UAV HS data (Step C2) and the ASD leaf spectra (Step L4).')
    tab('hsidx', rows=NS['H'], caption='The 39 base hyperspectral indices with formulas and original references.', widths=[1900, 1700, 4100, 1900], size=15)
    NS['H2T'] = [[c.replace('Ramalingam et al. 2026', 'Selvaprakash et al. 2026') for c in r] for r in NS['H2T']]
    tab('hsidx2', rows=NS['H2T'], caption='The 9 SWIR disease indices, the 3 red-edge parameters and the data-driven indices.', widths=[1900, 1700, 4100, 1900], size=15)
    cr = [['Parameter', 'Definition', 'Reference'],
          ['Continuum R_{c}(λ)', 'upper convex hull of the reflectance: straight segments joining the local maxima, bending outward (exterior angle > 180°) at every vertex, never below the spectrum', 'Kokaly and Clark 1999; Shukla et al. 2023'],
          ['Whole-spectrum continuum', 'hull over the whole spectrum; first and last band on the hull (CR = 1.0); used for the CR spectrum and sensitive regions', 'Shukla et al. 2023'],
          ['Feature-wise continuum', 'hull between the two shoulders of one absorption feature; used for band depth, MBD and area', 'Kokaly and Clark 1999'],
          ['Continuum-removed reflectance CR(λ)', 'R(λ) / R_{c}(λ); 1 at the region ends, < 1 inside an absorption feature', 'Kokaly and Clark 1999'],
          ['Band depth BD(λ)', '1 − CR(λ)', 'Kokaly and Clark 1999'],
          ['Maximum band depth MBD and its wavelength λ_{MBD}', 'largest BD in the region and the wavelength where it occurs', 'Kokaly and Clark 1999'],
          ['Absorption area A', 'Σ BD(λ) × Δλ over the region', 'Kokaly and Clark 1999'],
          ['Regions, UAV hyperspectral', '400–560, 561–750, 930–1100, 1110–1330 nm (12 parameters)', 'Shukla et al. 2023'],
          ['Regions, ASD leaf spectra', '400–560, 561–750, 750–760, 930–1100, 1110–1350, 1350–1800, 1800–2100, 2100–2400 nm (24 parameters)', 'Shukla et al. 2023; Kokaly and Clark 1999']]
    tab('cridx', rows=cr, caption='Continuum-removal parameters.', widths=[2600, 4800, 2200], size=15)
    ms = [r for r in NS['ms']]; ms = [[c.replace('[[T:rgbfeat]]', 'Table below') for c in r] for r in ms]
    tab('msidx', rows=ms, caption='Multispectral features.', widths=[2200, 5000, 2400], size=15)
    tab('rgbidx', rows=NS['rgb'], caption='RGB colour indices and GLCM texture measures; P(i, j) is the normalised frequency of grey levels i and j in neighbouring pixels.', widths=[2300, 4900, 2400], size=15)
    tab('tiridx', rows=NS['tir'], caption='Thermal features.', widths=[2800, 4500, 2300], size=15)

    h1('15. Likely questions of the Advisory Committee')
    qa('Why a 7:3 split by whole plots?', 'The 7:3 proportion is that of the DT-EDNet study (Ma et al., 2026) and close to the one-third hold-out of Mandal et al. (2023). Whole plots are assigned so that subplots and leaves of one plot are never in both training and test data; the test then measures performance on new plots.')
    qa('How are the models tuned without the test plots?', 'Inside the 33 training plots: GroupKFold(3) by plot for the machine-learning models, as Tian et al. (2021) and Lv et al. (2023) used cross-validation for SFFS and the SVM, and one third of the training plots for the early stopping of the networks, as Ma et al. (2026) used a validation set.')
    qa('Why five scored plants but only one ASD plant per subplot?', 'Five plants (centre and corners) give a disease index that represents the subplot seen by the UAV, with the leaf-based formula of Mishra et al. (2009) and Liu et al. (2024). The ASD is slow, so only the centre plant is measured: 576 leaves per date, and every ASD leaf still has its own grade (Mandal et al., 2023).')
    qa('Why are features selected for each camera separately?', 'If all cameras were pooled, about 1000 hyperspectral features would compete with 18 thermal and 33 RGB features, and the small cameras would lose for numerical, not biological, reasons. Selecting within each camera gives every camera its own feature set, so single cameras can be compared and fused fairly; Mustafa et al. (2023) selected features within each sensor, applied VIF and only then fused them with SFFS, and Huang et al. (2020) screened spectral, colour and texture features separately before fusion.')
    qa('Why one feature-selection method per type of feature?', 'Bands are many and collinear (SHAP-CARS), indices must separate overlapping classes (ReliefF) and texture features are correlated (mRMR); this is the design of Ma et al. (2026).')
    qa('What is new for white rust?', 'A White Rust Index in the form of Mahlein et al. (2013); the first comparison of four UAV cameras and their 15 combinations for white rust; leaf and canopy analysed on the same subplots and dates; and a pre-symptomatic test with labels from the later status (Zhu et al., 2017).')
    qa('Why are the features of Objective 1 selected on the training plots only?', 'The selected features are the inputs of the models; if the test plots had helped to choose them, the test accuracy would be optimistic. Ma et al. (2026) also selected features on their training data only. The descriptive analyses (curves, correlations, physiology) still use all plots because nothing from them enters a model.')
    qa('Why compare with a calendar and crop baseline?', 'Severity rises with days after inoculation and differs by variety, sowing date and growth stage, so a camera model can look accurate by learning the calendar (Meyer et al., 2018). Within one season the station weather is one value per date, so it is not an input. The cameras are credited only with their gain over the calendar and crop model on the inoculated plots, within dates and on unseen dates.')
    qa('Why a baseline flight on 29 December if healthy plots exist?', 'Healthy plots control for the date but not for differences between plots; the baseline controls for plot differences. Together they give a before–after × control–treatment comparison (Stewart-Oaten et al., 1986) analysed with the baseline as covariate (Vickers and Altman, 2001). It also proves that no plot was diseased before inoculation and records both blocks before the first fungicide spray.')
    qa('Is 30 December a suitable inoculation date?', 'Yes, if the 3-day forecast is favourable: it is just before the natural onset of white rust in north India (second week of January; Verma et al., 2023), the weather usually meets the leaf-infection limits (morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C; Chattopadhyay et al., 2011), all sowings have true leaves, and the latent period of 9–12 days (Pandey et al., 2013) puts the first pustules after the 8-DAI flight.')
    qa('How are the healthy plots kept healthy?', 'Distance (10 m buffer free of crucifer weeds), weekly sprays of Ridomil MZ 0.25% alternated with mancozeb 0.2% from 29 December (Ram and Awasthi, 2018), sprays on the day after each flight, mock water sprays on the inoculated block, work in the healthy block first, and scoring of every healthy subplot on every date, because sprays alone did not keep protected plots free of white rust.')
    qa('Can station weather explain plot-to-plot severity?', 'No; it has one value per date. It is related to the rate of disease increase between dates (Step 1.9.2) and, through sowing date, to the epidemics of each sowing (Step 1.9.3). No microclimate data are collected, so plot-to-plot differences are explained by the sensors and the design (variety, sowing date), not by weather.')
    qa('Why is the z-score done only once, at the beginning?', 'Feature selection, fusion and models all need the features on one scale; one z-score with the training-plot mean and SD, done after feature extraction and the split and before any selection, gives every step the same values, as the fusion studies scaled their features once before selection and modelling (Feng et al., 2020; Huang et al., 2020; Shafiee et al., 2021; Bijlwan et al., 2025; Nguyen et al., 2021, 2023; Yu et al., 2025; Patil and Kumar, 2022). Indices are computed on reflectance first, and random forest, VIF and correlation filters are not changed by it (Step D3).')
    qa('Which level of analysis is done in each experiment?', 'Canopy level in the field (one UAV subplot on one date), leaf level with the ASD (one graded leaf on one date) and plant level in the glasshouse (one plant per pot on one date); the levels are compared in Part K and Step N17.')
    qa('Is the dataset large enough for DT-EDNet?', 'About 880 fitting and 440 validation samples per task is small for a transformer; this is why identical settings, early stopping and strong ML baselines are used, and why the pseudo-image networks are not used for the pre-symptomatic data.')
    qa('Why are flowers kept in the subplot spectrum?', 'Staghead and inflorescence infection belong to the disease; the crop mask keeps mustard pixels including flowers, growth stage is in the calendar and crop baseline, and results are reported by stage so that selected features are not flowering effects (Blasch et al., 2023; Liu et al., 2024).')
    qa('How will the results reach farmers\' fields and satellites?', 'The frozen models are tested once on flagged patches in farmers\' fields, located with GPS and coloured flags as in Ma et al. (2026); the WRI and selected bands can be simulated for satellite bands as done for yellow rust (Zheng et al., 2018) and rice bacterial leaf blight (Das et al., 2015).')
