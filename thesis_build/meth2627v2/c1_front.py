from c_lib import *


def add():
    B.append(dict(t='title', title='AI-based multimodal UAV sensing of white rust in Indian mustard: complete research methodology, season 2026-27',
                  subtitle='Version 2 (corrected). Step-by-step protocol for the UAV cameras (Part I) and the ASD leaf spectra (Part II), and the link between leaf and canopy (Part III), with the research papers behind every step. Grouped 7:3 split by whole plots. No results.',
                  lines=['Animesh Panda · Ph.D. (Agricultural Physics) · ICAR-Indian Agricultural Research Institute, New Delhi',
                         'For the Advisory Committee, 2026-27. Leaf scoring on 5 plants per subplot; ASD leaf spectra on the centre plant of each subplot.',
                         'Every step: what is done, why at this position, research papers – what they did, how my step follows them, with my data (exact settings), checks, output → next step.',
                         'Version 2 corrects the earlier version: Mayee and Datar (1986) grading key, crop-mask subplot spectra (the UAV processing actually performed), calendar and crop baseline, plain DNN-F2, ViewSpec splice correction of the ASD spectra, RBI_R formula; approved deviations from the papers are listed in Section 1.11.']))
    B.append(dict(t='toc'))

    h1('How to use this document')
    nl('**Follow the parts in order:** A (field and data collection) → **Part I, UAV:** B (image processing) → C (features) → D (split and normalisation) → Objectives 1, 2 and 3 → **Part II, ASD:** Part L (leaf spectra) → **Part III:** Part K (link of leaf and canopy). Stagheads are analysed separately at plot level in Part S. The net-house pot study (RGB, multispectral and thermal images of each pot and ASD leaf spectra) follows the same three objectives in Part N. The master checklist (Chapter 1) lists every step.',
       '**Each step has one card** with the same rows: concept (what); why (justification); position in the analysis (previous and next step); samples used; settings; what the papers did; how I follow the papers; how to do it with my data (numbered actions); checks to tick; output → next step; notes and alternatives; interview question → answer; references.',
       '**Tick every box** under "Check before the next step" before moving on.',
       '**Nothing is decided after seeing the test plots.** The 15 test plots are fixed before the first flight and used once, at the end of each objective.',
       '**Worked examples** (marked "illustrative") show how a calculation is done; the document contains no simulated results.')
    rows = [['Abbreviation', 'Meaning', 'Abbreviation', 'Meaning'],
            ['ASD', 'ASD FieldSpec field spectroradiometer', 'OW', 'optimal wavelengths (SHAP-CARS)'], ['BBCH', 'growth-stage scale', 'PCA', 'principal component analysis'],
            ['CARS', 'competitive adaptive reweighted sampling', 'PLS-DA / PLSR', 'partial least squares discriminant analysis / regression'], ['DAI', 'days after inoculation', 'ReliefF', 'Relief-F feature weighting'],
            ['DI', 'disease index (%)', 'RSI', 'ratio spectral index'], ['DSF', 'disease-specific feature set', 'ROI', 'region of interest'],
            ['FD', 'first derivative', 'SFFS', 'sequential floating forward selection'], ['GLCM', 'grey-level co-occurrence matrix', 'SHAP', 'Shapley additive explanations'],
            ['HS, MS, RGB, TIR', 'hyperspectral, multispectral, red–green–blue, thermal cameras', 'SVM / SVR', 'support vector machine / regression'],
            ['k-NN', 'k-nearest neighbours', 'TTFI', 'Tri-band Texture Fusion Index'], ['mRMR', 'minimum redundancy maximum relevance', 'VI', 'selected vegetation indices'],
            ['NDSI', 'normalised difference spectral index', 'VIF', 'variance inflation factor'], ['NDVI', 'normalised difference vegetation index', 'WRI', 'White Rust Index'],
            ['MX', 'MicaSense RedEdge-MX multispectral camera', 'OSAVI', 'optimised soil-adjusted vegetation index']]
    tab('abbr', rows=rows, caption='Abbreviations.', widths=[1500, 3300, 1500, 3300], size=16)

    h1('1. Objectives, design and data')
    h2('1.1 Background and objectives')
    p('White rust, caused by the oomycete ~~Albugo candida~~, produces white pustules on leaves and stagheads on inflorescences of Indian mustard (~~Brassica juncea~~) and causes large yield losses in India (Saharan et al., 2014). '
      'Infected leaves lose pigments and water and change their biochemistry (Mishra et al., 2009), and the disease develops under cool, humid weather (Chattopadhyay et al., 2011). '
      'These changes alter canopy reflectance, temperature and texture, which UAV cameras can record (Mahlein, 2016). '
      'The methodology follows the disease studies that used the same cameras or the same analysis steps, above all the DT-EDNet study of rice blast (Ma et al., 2026).')
    rows = [['Objective', 'Question', 'Data', 'Main outputs'],
            ['1. Characterise white rust through multimodal UAV sensing', 'How does each camera (and the leaf spectrum) see white rust, which features carry the disease signal, and how do weather and plot microclimate relate to disease progress?', 'post-symptomatic (1920 subplot-dates per camera), pre-symptomatic (576) and baseline (192) samples; 7488 ASD leaf spectra; physiology; weather and in-canopy microclimate', 'response curves, optimal wavelengths, White Rust Index, selected indices and texture, disease-specific feature set (DSF), physiological basis'],
            ['2. Detect and discriminate severity through AI-based multimodal data fusion', 'Which camera or camera combination detects white rust and grades its severity best?', 'post-symptomatic samples, 15 sensor sets', 'accuracy on the 15 test plots of every sensor set and model; gain over the calendar and crop baseline; maps; Bharatpur test'],
            ['3. Predict white rust at the pre-symptomatic stage', 'Can subplots that will develop white rust be separated from healthy subplots before pustules appear?', '576 pre-symptomatic samples (2, 5, 8 DAI)', 'pre-symptomatic models, earliest detection day, risk maps']]
    tab('objectives', rows=rows, caption='Objectives, questions, data and outputs.', widths=[2300, 2600, 2300, 2400], size=16)
    h2('1.2 Overall workflow')
    myfig('workflow', 'g01_workflow.png', 'Overall workflow: Part A (field and data collection) and Parts B–D are done once; Part I (UAV) runs Objectives 1–3; Part II (ASD, Part L) analyses the leaf spectra of the centre plant of every subplot; Part III (Part K) links leaf and canopy.')
    h2('1.3 Data of the 2026-27 season')
    rows = [['Data', 'Unit of one sample', 'Dates', 'Samples', 'Training plots (33)', 'Test plots (15)'],
            ['UAV images, 4 cameras (HS, MS, RGB, TIR)', 'one subplot on one date', '10 post-symptomatic dates', '48 plots × 4 subplots × 10 = 1920 per camera', '1320', '600'],
            ['', '', '3 pre-symptomatic dates', '48 × 4 × 3 = 576 per camera', '396', '180'],
            ['', '', 'baseline date (29 Dec 2026, DAI −1)', '48 × 4 = 192 per camera (no task label)', '132', '60'],
            ['ASD leaf spectrum + leaf grade', 'one leaf on one date', '13 dates + baseline', '48 × 4 subplots × 1 centre plant × 3 leaves = 576 per date; 7488 in all (+ 576 baseline leaves)', '5148', '2340'],
            ['Disease index (DI)', 'one subplot on one date', '13 dates', 'from the 15 graded leaves of 5 plants per subplot (2880 grades per date)', '–', '–'],
            ['Biochemical and biophysical parameters', 'one designated subplot per plot', '4 dates', '48 per parameter and date', '–', '–'],
            ['Calendar and crop covariates (DAI, variety, sowing date, growth stage; leaf position for ASD)', 'one subplot (leaf) on one date', '13 dates', 'one row per sample', '–', '–'],
            ['Daily weather record (station; date-level analysis, Activity 1.9)', 'one day', 'whole season', '≈ 120 days', '–', '–'],
            ['UAV canopy variables (canopy cover, plant height, baseline CTD)', 'one subplot on one date', 'baseline + 13 dates', 'from the UAV data (no extra field work)', '–', '–'],
            ['Fungicide spray and inoculation log', 'one event', 'whole season', '≈ 12 sprays, 1 inoculation', '–', '–'],
            ['Bharatpur independent test', 'one quadrat on one date', '2–3 dates', '≥ 300 quadrat-dates', 'not used for training', 'all']]
    tab('datasets', rows=rows, caption='Data collected in 2026-27 and their division between the 33 training plots and the 15 test plots.', widths=[2200, 1500, 1500, 2300, 1100, 1000], size=15)
    h2('1.4 Data sets needed for the whole analysis')
    p('The analysis needs the following data sets. Each must carry the plot, subplot and date codes so that every table can be joined.')
    rows = [['No.', 'Data set', 'Content and format', 'When', 'Amount', 'Used in'],
            ['1', 'Field plan', 'plot number, block, replication, sowing date, variety, plot and subplot corners (GPS); Excel + shapefile', 'before sowing', '48 plots, 192 subplots', 'A1, B7, D1'],
            ['2', 'Inoculation record', 'date and time, 3-day forecast, suspension count and zoospore release, method, weather of the day, mock spray of the healthy block', '30 Dec 2026', '1 sheet', 'A1, A1.1, A6'],
            ['2a', 'Fungicide spray log (healthy block)', 'date, product (Ridomil MZ 72 WP 0.25% or mancozeb 0.2%), volume, weather, days to the next flight; mock water spray of the inoculated block', 'from 29 Dec 2026, every 7 days', '≈ 12 entries', 'A1.2, 1.8.0'],
            ['2b', 'Baseline data (DAI −1)', 'all four cameras, leaf scoring (all 0 expected) and ASD of the centre plants on 29 Dec 2026, before the first spray', '29 Dec 2026', '1 date', 'A2.1, 1.8.0, 3.2'],
            ['3', 'UAV hyperspectral images', 'raw VNIR and SWIR cubes (613 bands), GNSS/IMU files, dark and white calibration files', '14 dates (baseline + 13)', 'whole field per date', 'B1–B13, C1–C3'],
            ['4', 'UAV multispectral images', '5-band frames and downwelling-light-sensor files', '14 dates (baseline + 13)', 'whole field per date', 'B1, B2, B5, B6, B10, B13, C4'],
            ['5', 'UAV RGB images', 'RAW/JPG frames', '14 dates (baseline + 13)', 'whole field per date', 'B2, B5, B6, B10, B13, C4'],
            ['6', 'UAV thermal images', 'radiometric frames', '14 dates (baseline + 13)', 'whole field per date', 'B1, B2, B5, B6, B10, B13, C5'],
            ['7', 'Calibration and flight data', 'panel certificates; panel images before and after each flight; GCP coordinates (RTK); flight log (time, sky, wind, air temperature, RH, height)', 'every flight', '14 sets', 'B1, B2, C5'],
            ['8', 'Leaf scoring sheets', 'date, plot, subplot, plant (centre or corner 1–4), leaf position (L3, L5, LL), grade 0–9; staghead racemes', '14 dates', '2880 grades per date (40 320)', 'A3, A5, Part L'],
            ['9', 'ASD leaf spectra', '.asd files of the centre plant (2 readings per leaf) and ASCII export; white-reference log', '14 dates', '1152 readings per date (16 128)', 'A4, Part L'],
            ['10', 'Growth stage', 'BBCH stage of every plot', '13 dates', '624 records', 'A6, 1.1.3, 2.10'],
            ['10a', 'Staghead counts', 'staghead incidence (all plants of the net plot area) and severity (racemes with staghead on the 20 tagged plants) per plot; final count one week before maturity', 'every date from flowering', '48 plots per date', 'S1–S7'],
            ['10b', 'Confirmation leaves', 'microscope and moist-box result (and optional PCR) of 6 untagged leaves per plot from the 12 healthy and 12 R1 inoculated plots', '2, 5 and 8 DAI', '24 plots × 3 days', 'A3.1, A5, 1.8.0, 3.1, L9'],
            ['11', 'Weather', 'daily Tmax, Tmin, RH I, RH II, rainfall, fog, sunshine (and hourly RH and leaf wetness if recorded) from the IARI observatory, 19 Nov 2026 – 31 Mar 2027 (date-level analysis; not a model input)', 'daily', '≈ 130 days', 'A6, 1.1.3, 1.9.2–1.9.3'],
            ['12', 'Biochemical and biophysical parameters', '10 parameters of the designated subplot; LI-6400 files', '4 dates', '48 per parameter and date', 'A7, 1.7'],
            ['13', 'Bharatpur test data', 'images of the 4 cameras, quadrat positions (RTK), scoring sheets (5 plants per quadrat), covariates, local weather', '2–3 dates', '≥ 300 quadrat-dates', 'A8, 2.11'],
            ['14', 'Net-house pot data', 'pot plan, inoculation and tent logger record; RGB, MX and thermal images of each pot (1.0 m above the canopy); ASD readings of 6 leaves per pot; 0–9 leaf grades (Mayee and Datar, 1986); physiology on 4 dates', '10 dates (−1 to 46 DAI)', '48 pots (96 plants)', 'A9, N1–N17'],
            ['15', 'Tables made during the analysis', 'crop-mask subplot means of each camera; feature tables; leaf table; split file (test plots); inner folds and validation plots', 'after Parts B–D', '–', 'all later steps']]
    tab('datasets_needed', rows=rows, caption='Data sets needed for the whole analysis.', widths=[500, 1800, 3500, 1300, 1400, 1100], size=15)
    h2('1.5 Rules that hold in every step')
    nl('One sample is one subplot on one date (UAV) or one leaf on one date (ASD). All samples of a plot stay together in the training part or in the test part.',
       'The 15 test plots are fixed before the first flight (Step D1) and are used once, at the end.',
       'Every step that learns from the labels (feature selection for the models, tuning, early stopping, scaling constants) uses the 33 training plots only: GroupKFold(3) by plot for machine learning, 11 of the 33 training plots for the early stopping of the networks.',
       'In Objective 1 (and Part L), descriptive steps use all samples, while every feature-selection step uses the training plots only; the selected features are used unchanged by the models (Ma et al., 2026).',
       'Features are selected for each camera separately (Activity 1.6); cameras are joined only for the fused sensor sets of Objective 2 (Mustafa et al., 2023).',
       'All cameras are measured on the same subplot ROIs; each UAV sample is the mean of the crop-mask (mustard) pixels of its subplot ROI (Step B13).',
       'Normalisation is done once (Step D3): physical calibration, normalised features by formula, and one z-score with training-plot constants that every later step reads; no step rescales the data again.',
       'A baseline flight on 29 December 2026 (DAI −1), before any spray or inoculation, gives every plot its own reference (Step A2.1).',
       'Every best sensor model is compared with the calendar and crop baseline on the inoculated subplots, because severity also rises with time and depends on variety and crop age (Step 2.9); weather is not a model input within one season.')
    h2('1.6 Main disease papers used')
    rows = [['Paper', 'Disease, crop, data', 'Steps of this document that follow it'],
            ['Ma et al. (2026)', 'rice blast; UAV hyperspectral; DT-EDNet', 'D1, 1.2–1.6, 2.6–2.8, 2.11, L5, L6'],
            ['Guo et al. (2021)', 'wheat yellow rust; UAV hyperspectral', 'A3, B1, B2, B5, B10, B13, C3, 1.1, 1.5'],
            ['Feng et al. (2022)', 'wheat powdery mildew; hyperspectral + thermal + RGB fusion', 'A2, B4, C5, C6, 2.2, 2.8'],
            ['Liu et al. (2024); Liu et al. (2026a)', 'wheat powdery mildew; UAV multispectral + thermal; ground-to-UAV index', 'A3, C4, C5, 1.3, 1.6.2, 1.6.6, 2.10, L9'],
            ['Mustafa et al. (2023)', 'wheat Fusarium head blight; hyperspectral + fluorescence + phenotyping images', '1.6 (selection within each sensor, VIF), 2.2, 2.3'],
            ['Maimaitijiang et al. (2020)', 'soybean yield (method support); UAV RGB + multispectral + thermal', '2.1 (single cameras and all combinations), 2.5 (DNN-F1, DNN-F2), C5'],
            ['Calderón et al. (2014)', 'opium poppy downy mildew; UAV thermal + multispectral', 'A4, C5, D2'],
            ['Tian et al. (2021)', 'rice leaf blast, asymptomatic to mild; ASD leaf-clip spectra', 'A4, A5, D2, 1.2, 1.6.5, 1.6.6, 2.3, 2.4, 3.1, 3.3, L10'],
            ['Lv et al. (2023)', 'southern corn leaf blight; leaf-clip spectra', 'D1, 1.4, 1.6, 2.3, L3, L5'],
            ['Mandal et al. (2023)', 'rice blast (IARI; 0–9 scale); handheld ASD canopy spectra', 'A3, B3, B4, D1, 1.1.1, 1.2.1, 1.3.1, 2.7, L3–L7'],
            ['Mahlein et al. (2013)', 'sugar-beet diseases; disease-specific indices, ReliefF', '1.3.2, 1.4.2, L5'],
            ['Zhang et al. (2014a)', 'wheat powdery mildew; weather with and without remote sensing', 'A6, 2.9, 3.5, L8'],
            ['Zarco-Tejada et al. (2018); Zhu et al. (2017)', 'Xylella in olive; tobacco virus; pre-symptomatic detection', 'A7, 1.8, 3.1–3.6'],
            ['Chattopadhyay et al. (2011)', 'white rust of Indian mustard; weather', 'A6, A8'],
            ['Mishra et al. (2009)', 'white rust of Indian mustard; pathological and biochemical changes', 'A1, A3, A7, A9, 1.7'],
            ['Mayee and Datar (1986)', '0–9 rating scale for foliar diseases (per cent leaf area infected)', 'A3, A9, Part L (grading key and DI classes)']]
    tab('papers_main', rows=rows, caption='Main disease papers and the steps that follow them.', widths=[2500, 3700, 3400], size=16)
    h2('1.7 Recent disease studies (2021–2026) behind the methodology')
    p('Most steps follow studies published in the last five years. The table lists them with what each contributes; older papers are used mainly for the original definitions of methods and indices.')
    rows = [['Study', 'Disease, crop and data', 'What it contributes', 'Steps'],
            ['Ma et al. (2026)', 'rice blast; UAV hyperspectral; DT-EDNet', '7:3 split; effective ranges; SHAP-CARS; Relief indices; mRMR texture; TTFI; network comparison and ablation', 'D1, 1.2–1.5, 2.6, 2.8'],
            ['Liu et al. (2026a)', 'wheat powdery mildew; leaf and canopy spectrometers, UAV', 'disease-specific index carried from ground to UAV', '1.3.2, L9'],
            ['Selvaprakash et al. (2026)', 'rice blast (IARI); 800 handheld-spectroradiometer leaf spectra, 350–2500 nm', 'Savitzky–Golay, SNV and MSC; random-forest top 10 bands → exhaustive search → RBI; PCA', 'A4, L3, L5'],
            ['Yuan et al. (2025)', 'rice bacterial blight; UAV + satellite', 'mRMR; RF, SVM, k-NN; UAV-to-satellite transfer', '1.5.1, 2.4, 2.11'],
            ['Yu et al. (2025)', 'rice sheath blight; spectral + physiological signatures', 'physiology analysed with spectra; multimodal network', 'A7, 2.5'],
            ['Bijlwan et al. (2025)', 'crop disease severity; weather variables', '70:30 split; tuning by 3-fold cross-validation (2:1 fit : validation)', 'D1, D2'],
            ['Deng et al. (2024)', 'wheat stripe rust; UAV RGB + multispectral + indices', 'one encoder per modality; three modalities beat one or two; DI estimated from fused data', '2.5, 2.8'],
            ['Liu et al. (2024)', 'wheat powdery mildew; UAV multispectral + thermal', 'multi-features, thermal features, results by stage', 'A2, C4, C5, 2.10'],
            ['Zhang et al. (2024)', 'tomato bacterial leaf spot; hyperspectral imaging', 'water and red-edge bands before symptoms', '1.8.1, 3.5, L10'],
            ['Cross et al. (2024)', 'wheat stripe rust; leaf and canopy reflectance (400–2500 nm)', 'random forest for 10 leaf and 5 canopy classes; neighbouring classes confused; 20% hold-out repeated 200 times', 'D1, L5.1'],
            ['Abdulridha et al. (2023)', 'wheat stem rust; drone hyperspectral, 960 plots', 'four severity classes and mild vs healthy; QDA, random forest, decision tree, SVM (random forest best); 70:30', '2.1, 2.4'],
            ['Blasch et al. (2023)', 'wheat yellow and stem rust; UAV + satellite', 'varieties of different resistance; growth stages; calibration', 'A1, B1, 1.1.3, 2.10'],
            ['Nguyen et al. (2023)', 'wheat yellow rust; multispectral UAV', 'red-edge and NIR bands; MS indices and texture; early detection by date', 'A2, C4, 3.4'],
            ['Mandal et al. (2023)', 'rice blast (IARI); handheld ASD canopy spectra', 'smoothing and water-band removal; band-pair R² maps; blast indices; JM distance; R², RMSE, RPD', 'A3, B3, B4, 1.2.1, 1.3.1, 2.7, L3–L7'],
            ['Lv et al. (2023)', 'southern corn leaf blight; leaf-clip spectra', 'ReliefF, VIF, SFFS; inner cross-validation', 'D2, 1.4, 1.6.5, 2.3'],
            ['Terentev et al. (2023)', 'wheat leaf rust; hyperspectral snapshot camera + VIS-NIR spectrometry', 'SVM detection 97–100% from the fourth day after inoculation; key wavebands', '1.8, L10'],
            ['Mustafa et al. (2023)', 'wheat Fusarium head blight; hyperspectral, fluorescence and phenotyping images', 'Boruta selection within each sensor; VIF < 10; ML-SFFS fusion; feature stability', '1.6.1, 1.6.5, 1.6.6, 2.2, 2.3'],
            ['Poblete et al. (2023)', 'vascular pathogens of tree crops; satellite vs airborne', 'transfer of detection to other sensors', '2.11, L9'],
            ['Chen et al. (2023)', 'tobacco viruses; ASD FieldSpec 4 leaves', 'grades 0, 1, 3, 5, 7, 9; Savitzky–Golay (5, 2); grid search in the training set', 'A3, A4, B4, 2.4, L1, L3'],
            ['Zhang et al. (2022)', 'rice leaf blast; hyperspectral imaging of leaves', 'leaf grades at several growth stages; SVM', 'A3, 1.1.3, L6'],
            ['Mandal et al. (2022)', 'rice blast (IARI); 0–9 scale', 'sensitive regions; red-edge amplitude', 'A4, C1'],
            ['Chatterjee et al. (2022)', 'white rust of Indian mustard', 'biochemical changes in infected plants', 'A7'],
            ['Feng et al. (2022); Ruan et al. (2022)', 'wheat powdery mildew; wheat stripe rust', 'fusion of hyperspectral, thermal and RGB; remote sensing + weather', 'A2, 2.2, 2.8, 2.9'],
            ['Shafiee et al. (2021)', 'wheat yield (method support); UAV multispectral', 'sequential forward selection with SVR; z-score; grid search', 'D3, 2.3'],
            ['Tian et al. (2021); Guo et al. (2021); Yu et al. (2021); Bohnenkamp et al. (2021); Kundu et al. (2021)', 'rice leaf blast; wheat yellow rust; pine wilt; wheat foliar diseases; potato late blight', 'SFFS and early stages; PCA texture and NDVI mask; red-edge parameters; spectral library; DWSI', 'many steps']]
    tab('recent', rows=rows, caption='Recent disease studies (2021–2026) and the steps that follow them.', widths=[2300, 2700, 3400, 1200], size=15)
    h2('1.8 Master checklist')
    p('Tick each step when every box of its "Check before the next step" row is ticked.')
    B.append(dict(t='placeholder', name='master'))
    h2('1.9 Expected outcomes')
    rows = [['Objective', 'Expected outcome'],
            ['1', 'Sensitive spectral ranges, signatures and indices for the characterisation of white rust of mustard under glasshouse and field conditions, across crop stages and severity levels, for large-scale application.'],
            ['2', 'The best suitable sensor or fusion of sensors for detection and monitoring of white rust throughout the crop growth stages.'],
            ['3', 'Early, pre-symptomatic detection so that appropriate preventive measures can be taken in time.']]
    tab('outcomes', rows=rows, caption='Expected outcomes.', widths=[1200, 8400], size=17)
    h2('1.10 What is corrected in this version')
    rows = [['Item', 'Earlier version', 'Version 2 (corrected)', 'Reference'],
            ['Leaf grading key', 'class limits 1–5, 6–10 … % with Conn et al. (1990) diagrams', '0–9 scale of Mayee and Datar (1986): 0, ≤ 1, 1–10, 11–25, 26–50, > 50% leaf area; DI classes use the same limits', 'Mayee and Datar (1986)'],
            ['UAV subplot spectrum', 'mean of all ROI pixels (soil and shadow included)', 'mean of the crop-mask pixels (NDVI > 0.6 × SAM mustard class, eroded) in each subplot ROI – the processing chain performed in ENVI and ArcMap', 'Ma et al. (2026); Kruse et al. (1993); Rouse et al. (1974)'],
            ['UAV processing steps', 'B1–B6 in general terms', 'B1–B13 exactly as performed (ENVI and ArcMap): 613 → 483 bands, Savitzky–Golay (5, 2), UTM 43N, clipping, plot boundaries, ROIs, SAM, NDVI, crop mask, crop polygons, SMACC, crop-mask means', 'see the steps'],
            ['Covariate baseline', 'weather and calendar covariates on all plots', 'calendar and crop baseline (DAI, variety, sowing date, growth stage; leaf position for ASD) on the inoculated subplots only, plus metrics within each date and a leave-one-date-out test', 'Zhang et al. (2014a); Meyer et al. (2018); Roberts et al. (2017)'],
            ['DNN-F2', 'camera branches with a squeeze-and-excitation layer', 'plain DNN-F2: one sub-network per camera, joined by concatenation', 'Maimaitijiang et al. (2020)'],
            ['ASD detector joins', 'files assumed splice-corrected', 'ViewSpec Pro splice correction at export (parabolic, SWIR1 reference) and a residual-step check of every spectrum', 'Beal and Eamon; Hueni and Bialek (2017)'],
            ['ASD outlier screening', 'Isolation Forest within date × grade', 'not used (severe but valid leaves would be flagged); data checks only', '—'],
            ['RBI_R', 'listed as the ratio R1068/R1560', '(R1068 − R1560)/(R1068 + R1560)', 'Selvaprakash et al. (2026)'],
            ['Network validation', '11 validation plots (ratio not referenced)', '22 fitting : 11 validation plots = 2:1, i.e. a 50:25:25 split of fit : validation : test', 'Hastie et al. (2009); Bijlwan et al. (2025)'],
            ['Normalisation', 'thermal normalisation and z-scoring described in several steps', 'one scheme done once (Step D3): physical → formula features → one z-score with training-plot constants; summary table D6', 'Hastie et al. (2009); Bijlwan et al. (2025); Feng et al. (2022)'],
            ['Baseline flight', 'none', '29 December 2026 (DAI −1) before spray and inoculation; balance test, ANCOVA with the baseline, spray-effect check (Steps A2.1, 1.8.0)', 'Stewart-Oaten et al. (1986); Vickers and Altman (2001)'],
            ['Inoculation and healthy plots', 'date and suspension only', 'inoculation date checked against white rust studies (A1.1); fungicide programme, mock sprays and hygiene for the healthy block (A1.2)', 'Chattopadhyay et al. (2011); Pandey et al. (2013); Ram and Awasthi (2018)'],
            ['Weather and microclimate', 'favourable days described only', 'date-level, sowing-date-level (incl. favourable days from sowing) and plot-level analysis of disease progress (Activity 1.9); plot level from UAV canopy variables because only station weather is available (A6.1)', 'Chattopadhyay et al. (2011); Singh et al. (2024); Verma et al. (2023)'],
            ['Validation', 'described in several steps', 'one table of all validation types with their training and checking data (D7)', 'Hastie et al. (2009); Roberts et al. (2017)'],
            ['Redundancy filter between features', '|r| ≥ 0.95 (no reference)', 'Pearson or Spearman |r| > 0.9 marks a redundant pair; one feature per cluster kept (Steps 1.4.1, 1.5.1, 1.6.2–1.6.4, L5.4)', 'Nitu et al. (2025)'],
            ['Staghead', 'not analysed separately', 'Part S: plot-level staghead incidence and severity from flowering, inflorescence features (staghead pixel fraction, RGB colour and texture), models, calendar and crop baseline, weather', 'Ram and Awasthi (2018); Chattopadhyay et al. (2011); Huang et al. (2020)'],
            ['Pot study', 'glasshouse pots with droplet inoculation and ASD leaf spectra only (Step A9)', 'Part N: net-house pots (36 inoculated, 12 mock; 2 plants each) sprayed like the field and kept under polythene; RGB, MX and thermal images of each pot from 1.0 m above the canopy, ASD leaf spectra, crop mask (OSAVI + Otsu, small holes filled), crop-mask averages, the three objectives and physiology estimation (N1–N17)', 'Veys et al. (2019); Mahlein et al. (2019); Baranowski et al. (2015); Mishra et al. (2009); Maimaitijiang et al. (2017)'],
            ['Pre-symptomatic labels', 'later-infected = inoculated subplot with DI > 0 on any later date', 'four groups (healthy; later-infected with first pustules on 12 or 19 DAI; late-infected left out; never infected for the spray check), both leaf surfaces checked, and confirmation leaves checked by microscope and moist box on 2, 5 and 8 DAI (A3, A3.1, A5)', 'Tian et al. (2021); Lv et al. (2023); Bohnenkamp et al. (2021); Zhang et al. (2024); Chou et al. (2000)'],
            ['Model-level fusion', 'not used', 'Step 2.5.1: one model per camera combined by majority voting, soft voting and stacking; compared with feature-level and intermediate fusion', 'Feng et al. (2020); Fei et al. (2023); Ouhami et al. (2021)'],
            ['Continuum removal', 'not used', 'continuum-removed spectra and absorption-feature parameters (band depth, position, area) for the UAV hyperspectral camera (C1.1, 1.1.4) and the ASD leaves (L4, L5.1); parameters join the index group', 'Shukla et al. (2023); Kokaly and Clark (1999)'],
            ['Crop masks of the other cameras', 'mask applied to co-registered layers (one line)', 'hyperspectral crop mask of each date turned into polygons, projected to UTM 43N and laid over the co-registered MS, RGB and thermal images at native resolution with an inner buffer (0.71 × camera pixel + co-registration RMSE, at least 2.2 cm; thermal 3.9 cm); no resampling; agreement check against camera-native masks (B6, B10.1, B11)', 'Fei et al. (2023); Maimaitijiang et al. (2020); Zhang et al. (2019a); Leinonen and Jones (2004); Aasen et al. (2018)'],
            ['Pixel size of the cameras', 'all cameras resampled to the 2.2-cm hyperspectral grid', 'co-registration only; features at each camera\'s native resolution (HS 2.2, MS about 2, RGB 0.8, thermal 3.9 cm), because fusion is at subplot level; 2.2-cm copies only for display maps (B6, C3–C5)', 'Fei et al. (2023); Maimaitijiang et al. (2020); Zhang et al. (2020b); Yue et al. (2019)'],
            ['Leaf–canopy link', 'one step (L9)', 'Part K with seven steps (matching, label agreement, band resampling, band-wise agreement, feature overlap, index transfer, frozen-model transfer)', 'Bohnenkamp et al. (2019); Zheng et al. (2018); Lv et al. (2023)']]
    tab('corrected', rows=rows, caption='Corrections made in version 2.', widths=[1500, 2500, 3900, 1700], size=15)
    h2('1.11 Deviations from the reference papers (approved)')
    p('Where a step cannot follow its reference paper exactly, the reason is stated here and in the step. Each deviation was approved before it was written into the methodology.')
    rows = [['Step', 'Reference paper did', 'This methodology does', 'Why', 'Support'],
            ['D1', 'Ma et al. (2026): stratified 7:3 split of samples', '7:3 split of whole plots (33 training, 15 test)', 'samples of one plot share variety, sowing date, microclimate and inoculum; a sample split leaks plot information', 'Roberts et al. (2017)'],
            ['D2', 'Ma et al. (2026): 10% of the training set for network validation', '11 of the 33 training plots (2:1)', '10% of 33 plots = 3 plots, too few to represent healthy and inoculated plots and the treatments', 'Hastie et al. (2009); Bijlwan et al. (2025)'],
            ['1.2.1, L5.2', 'Ma et al. (2026): bands of pairs with R² > 0.5', 'R² > 0.5; if no pair reaches 0.5, the top 5% of pairs (95th percentile)', 'leaf-level R² can stay below 0.5, which would leave no band', 'Tian et al. (2021) (top 5% of features)'],
            ['L5.3', 'Mahlein et al. (2013): 6-nm bands, ReliefF top 25% of bands and normalised differences', '5-nm bands; the 200 best NDSI pairs of the R² map (bands ≥ 50 nm apart); λ3 every 10 nm', 'the R² map already ranks every leaf band pair; 5-nm bands reduce the strong redundancy of 1-nm ASD bands', 'Ma et al. (2026) (R² maps); Thenkabail et al. (2004) (band redundancy)'],
            ['2.9, L8 (3.5)', 'Zhang et al. (2014a): meteorological factors as the baseline', 'calendar and crop covariates on inoculated subplots, no weather inputs; in Step 3.5 the healthy plots stay in because all inoculated pre-symptomatic samples are one class', 'in one season and site weather is identical for all subplots on a date and only codes the date', 'Meyer et al. (2018); Roberts et al. (2017)']]
    tab('deviations', rows=rows, caption='Approved deviations from the reference papers.', widths=[900, 2200, 2400, 2500, 1600], size=15)
    h2('1.12 Answers to the design questions of the 2026-27 season')
    p('The questions raised while planning 2026-27 and the answers built into the steps. Each answer is detailed, with its references, in the step named in the third column.')
    rows = [['Question', 'Answer', 'Step', 'Key references'],
            ['Is 30 December 2026 a good inoculation date?', 'Yes, if the 3-day forecast is favourable: it is just before the natural onset (2nd week of January); the weather then usually meets the leaf-infection limits (morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C, > 10 h leaf wetness in 3 days); all sowings have true leaves; the 9–12-day latent period puts the first pustules after the 8-DAI flight. Inoculate in the evening; if dry or warm, delay 2–3 days and shift all flights by the same days.', 'A1.1', 'Chattopadhyay et al. (2011); Verma et al. (2023); Pandey et al. (2013); Chatterjee et al. (2022)'],
            ['When to spray metalaxyl and how to keep the healthy plots healthy?', 'Ridomil MZ 72 WP 0.25% on 29 December after the baseline flight, then every 7 days alternating with mancozeb 0.2%; spray on the day after a flight (≥ 5 days before the next); mock water spray on the inoculated block; crucifer-free 10 m buffer; healthy block first each day; score the healthy plots on every date and label from the score.', 'A1.2', 'Ram and Awasthi (2018); Chattopadhyay et al. (2011)'],
            ['Why a baseline flight at DAI −1 if healthy plots exist?', 'Healthy plots control for the date, the baseline controls for differences between plots; together a before–after × control–treatment comparison analysed with the baseline as covariate (ANCOVA). DAI 0 is not possible because the fungicide must precede inoculation by one day. The baseline also gives the healthy reference spectrum of Step 3.2.', 'A2.1, 1.8.0, 3.2', 'Stewart-Oaten et al. (1986); Vickers and Altman (2001); Lv et al. (2023)'],
            ['Which micrometeorological variables vary from plot to plot?', 'Only station weather is available (no in-canopy sensors). Plot-level differences are represented by UAV canopy variables measured in every plot: canopy cover, plant height (crop height model) and the baseline CTD.', 'A6.1, 1.9.4', 'Huber and Gillespie (1992); Gleason et al. (2008); Fei et al. (2023)'],
            ['Can station weather give favourable days for each plot? Can it be counted from sowing?', 'Not per plot: it is the same for all plots on a date. Counted from sowing it gives one value per sowing date; because all plots were inoculated on one day it equals a sowing-date constant plus a common date term, so it describes the sowings but adds nothing beyond sowing date and DAI; favourable days within each crop stage are the informative version.', '1.9.3', 'Chattopadhyay et al. (2011); Singh et al. (2024)'],
            ['How can 7-day station summaries be used if they are the same for all plots?', 'At the date level: related to the rate of disease increase between scoring dates (apparent infection rate of each treatment group), for the 7 days before each scoring date and the infection window 10–16 days before it (latent period); not to cumulative DI.', '1.9.1–1.9.2', 'Chattopadhyay et al. (2011); Verma et al. (2023); Pandey et al. (2013)'],
            ['How is the accurate hyperspectral crop mask used for the RGB, multispectral and thermal images?', 'Same date only, after co-registration (RMSE < 1 HS pixel): the mask becomes crop polygons (no pixel size), projected to UTM 43N, shrunk by an inner buffer (0.71 × camera pixel + RMSE; thermal one pixel, 3.9 cm) and laid over each camera at its native resolution; zonal statistics of each camera\'s own pixels; agreement checked against ExG–Otsu (RGB) and NDVI (MS) masks.', 'B6, B10, B10.1, B11', 'Fei et al. (2023); Maimaitijiang et al. (2020); Zhang et al. (2019a); Congalton (1991)'],
            ['Why combine first-derivative bands with reflectance?', 'The derivative removes brightness and background offsets and sharpens the red edge, reflectance keeps absolute pigment and water levels; adding derivatives improved disease classification by about 1–2%.', 'C1', 'Lv et al. (2023); Demetriades-Shah et al. (1990)'],
            ['Is continuum removal included?', 'Yes: whole-spectrum hull for the continuum-removed spectra and sensitive regions; feature-wise hulls for band depth, position and area, for the UAV hyperspectral camera and the ASD leaves.', 'C1.1, 1.1.4, L4, L5.1', 'Shukla et al. (2023); Kokaly and Clark (1999)'],
            ['Which validation is used for which model?', 'Grouped 7:3 hold-out (test once); GroupKFold(3) for ML tuning and SFFS; MCCV for PLS components; 22 : 11 validation plots for the networks; plot bootstrap for intervals; leave-one-date-out for the baseline; frozen-model tests at Bharatpur and across scales.', 'D7', 'Hastie et al. (2009); Meyer et al. (2018); Roberts et al. (2017)'],
            ['Where is the data normalised and scaled?', 'Once (Step D3): physical calibration → normalised features by formula → one z-score with training-plot constants that every later step reads.', 'D3, D6', 'Hastie et al. (2009); Bijlwan et al. (2025)']]
    tab('answers', rows=rows, caption='Answers to the design questions of 2026-27.', widths=[2000, 4300, 1100, 2200], size=14)
