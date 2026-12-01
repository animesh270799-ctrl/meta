from c_lib import *


def add():
    h1('8. Objective 3 – Prediction of white rust at the pre-symptomatic stage')
    p('Objective 3 uses the 576 pre-symptomatic subplot-dates (1, 4 and 7 January 2027; 2, 5 and 8 DAI): 396 from the training plots and 180 from the test plots. '
      'The question is whether subplots that will develop white rust can be separated from healthy subplots before pustules are visible. ML models, DNN-F1 and DNN-F2 are used; the pseudo-image networks are not, because about 400 training samples are too few for them.')
    P = 'Objective 3'
    step('3.1', 'Pre-symptomatic samples and labels', part=P,
         what='Each pre-symptomatic subplot gets one of the four groups of Step A5: (1) healthy, (2) later-infected (first pustules on 12 or 19 DAI), (3) late-infected (first pustules on 26 DAI or later) and (4) never infected. Groups 1 and 2 are modelled; group 3 is left out; group 4 is used only in the spray-effect check (Step 1.8.0).',
         why='Before symptoms the label cannot be seen; it comes from the later status of the same subplot (Tian et al., 2021; Lv et al., 2023). The 19-DAI limit keeps out subplots that may have been infected after the pre-symptomatic flights, and the confirmation leaves (Step A3.1) show whether the plots carried the pathogen on the flight days.',
         do=['(1) Read the DI of every subplot on all post-symptomatic dates.', '(2) Put each subplot in group 1, 2, 3 or 4 (table of Step A5).', '(3) Remove the subplots of any healthy plot that was positive in Step A3.1.', '(4) Count groups 1 and 2 in the training and test plots for each date (396 and 180 are the maximum numbers).'],
         check=['Label table per date.'],
         out='Pre-symptomatic labels → 3.2.',
         papers=[('Zhu et al. (2017)', 'Tobacco mosaic virus; inoculated and healthy leaves imaged 2, 4 and 6 days after inoculation, before visible symptoms.', 'Early-date samples of infected and healthy plants; here infection is confirmed by later symptoms.'),
                 ('Tian et al. (2021)', 'Rice leaf blast; leaves that eventually showed stable lesions were labelled infected although the spots were invisible at the asymptomatic stage; leaves clean on all days were healthy.', 'Later-infected class from the later symptoms.'),
                 ('Lv et al. (2023)', 'Southern corn leaf blight; inoculated leaves were infected samples if they finally showed stable lesions; control leaves clean on all days were healthy.', 'Same labelling rule.'),
                 ('Yu et al. (2021)', 'Pine wilt disease; early-stage trees identified by their later development.', 'Early stage defined by later status.')])
    step('3.2', 'Healthy-baseline normalisation of the pre-symptomatic data', part=P,
         data='Healthy training plots define the constants; applied to all pre-symptomatic samples (training and test).',
         what='Pre-symptomatic spectra are aligned to a healthy baseline: for each date and variety, every spectrum is multiplied by the ratio between the healthy baseline spectrum (healthy training plots on the baseline date, 29 December 2026, DAI −1) and the mean healthy spectrum of that date. Thermal features are used in their normalised forms (Step C5). The step is done before the pre-symptomatic selection of Step 1.8.2, and the normalised features are then z-scored with the pre-symptomatic training-plot constants (Step D3, layer 3).',
         why='Before symptoms the disease signal is small compared with differences between dates and varieties; once the healthy spectra of all dates coincide with the baseline, the remaining difference of the inoculated subplots is due to infection.',
         do=['Baseline: mean reflectance of the healthy training plots of each variety on the baseline date (29 December 2026, DAI −1; Step A2.1).',
             'For each pre-symptomatic date and variety: ratio(λ) = baseline(λ) / mean healthy reflectance of that date (healthy training plots).',
             'Multiply every subplot spectrum of that date and variety (healthy and inoculated, training and test) by ratio(λ); compute indices and first derivatives from the normalised spectra.',
             'Thermal: CTD, CTR, NRCT and the difference from the healthy training plots of the same date and variety (Step C5).',
             'z-score the normalised features with the mean and SD of the 396 pre-symptomatic training samples (layer 3 of Step D3); store the constants.',
             'Leaves (L10): the same normalisation with the leaves of the centre plants of the healthy training plots.'],
         check=['Normalised healthy spectra of all dates overlap the baseline.', 'All constants from healthy training plots only.'],
         out='Normalised and scaled pre-symptomatic features → 1.8.2, 3.3.',
         alt='Not used in Objectives 1–2: there, calibrated reflectance keeps the published indices standard and lets the frozen models run at Bharatpur, where no healthy plots exist.',
         papers=[('Lv et al. (2023)', 'Southern corn leaf blight; to remove differences between cultivars and measurement dates, the spectra of every date were rescaled with the ratio between the healthy mean spectrum of that date and the healthy baseline spectrum, before asymptomatic detection.', 'Same healthy-baseline spectral normalisation, here per date and variety.'),
                 ('Oerke et al. (2006)', 'Cucumber downy mildew; infected and healthy leaf areas separated in thermograms before visible symptoms, while air temperature and humidity changed leaf temperature.', 'Thermal features compared with healthy plants of the same date.'),
                 ('Calderón et al. (2014)', 'Downy mildew of opium poppy; canopy temperature normalised by air temperature and compared between asymptomatic and symptomatic plants at similar growth (NDVI) levels.', 'Comparison against healthy plants at the same date and growth stage.'),
                 ('Zarco-Tejada et al. (2018)', 'Xylella in olive; plant traits (fluorescence, crop water stress index, pigments) from airborne imagery separated infected trees before visible symptoms; trees flagged as affected developed symptoms at about twice the rate of the others.', 'Pre-visual differences judged against healthy plants; labels confirmed by later symptoms.')])
    step('3.3', 'Pre-symptomatic feature sets and fusion on the training plots', part=P,
         what='The pre-symptomatic DSFs of Step 1.8.2 (selected on the 396 training samples) are joined for the 15 sensor sets as in Step 2.2; VIF < 10 and SFFS (at most 10 features) on the training plots.',
         why='Selection must not see the test plots.',
         do=['Take the pre-symptomatic DSF of each camera from Step 1.8.2 (training plots).', 'Join camera DSFs for the 15 sensor sets; VIF < 10; SFFS (at most 10 features).'],
         check=['Pre-symptomatic DSF per sensor set.'],
         out='Inputs → 3.4.',
         papers=[('Tian et al. (2021)', 'Rice leaf blast; features sensitive on the asymptomatic days chosen by separability (top 5%), VIF < 10, then SFFS with LDA, k-NN and SVM; 2–4 features gave over 65% accuracy at the asymptomatic stage.', 'Stage-specific selection, VIF and SFFS.'),
                 ('Ma et al. (2026)', 'Rice blast; selection on training data only.', 'Training plots only.')])
    step('3.4', 'Pre-symptomatic models', part=P,
         what='SVM, random forest, k-NN and PLS-DA (each with SFFS), DNN-F1 for all 15 sensor sets and DNN-F2 for the 11 fused sets (binary task), tuned as in Steps 2.3–2.5.',
         why='Same models and folds as Objective 2, so the stages can be compared.',
         do=['GroupKFold(3) tuning for ML; 11 validation plots for DNN-F1 and DNN-F2.', 'Two input versions: the normalised features of Step 3.2, and the same features as change from each subplot\'s own baseline (Δx = x(date) − x(DAI −1), Step 1.8.0); both are compared on the training folds and the better one is kept.', 'Predict the 180 test samples once.'],
         check=['Predictions for every model × sensor set.'],
         out='Predictions → 3.5.',
         papers=[('Zhu et al. (2017)', 'Tobacco mosaic virus; BPNN, ELM and LS-SVM on SPA-selected wavelengths and GLCM texture detected infection 48 h after inoculation (up to 95% accuracy).', 'ML classifiers on selected spectral and texture features before symptoms.'),
                 ('Tian et al. (2021)', 'Rice leaf blast; LDA, k-NN and SVM with SFFS for asymptomatic detection (4-fold cross-validation repeated 100 times).', 'Same model types with SFFS.'),
                 ('Nguyen et al. (2023)', 'Spring wheat yellow rust; a 3D-CNN on multispectral UAV images reached 60% accuracy early in the season, rising to 79% later.', 'Detection accuracy reported date by date in the early stage.')])
    step('3.5', 'Evaluation, earliest detection day and calendar and crop check', part=P,
         what='Sensitivity, specificity, OA, kappa, balanced accuracy, macro-F1 and AUC on the test plots for each date; the earliest detection day is the first DAI on which predicted scores of later-infected and healthy test subplots differ significantly (t-test, p < 0.05); a calendar and crop model is fitted as a check.',
         why='Tells how early and with which camera white rust can be predicted, and confirms that the prediction is not a calendar or variety effect.',
         do=['Metrics per date (2, 5, 8 DAI) and pooled.', 't-test of predicted scores per date → earliest detection day per sensor set.',
             'Calendar and crop check: M0 with DAI, variety, sowing date and growth stage (no weather) on the same samples. Here healthy plots must stay in, because the inoculated pre-symptomatic samples are all one class (later-infected); healthy and inoculated plots share the same varieties, sowing dates and dates by design, so M0 should stay near AUC 0.5, and ΔS = M1 − M0 is reported with a plot-bootstrap 95% interval.'],
         check=['Metrics and earliest day per sensor set; M0 AUC reported.'],
         out='Earliest detection day → conclusions, 3.6.',
         papers=[('Mahlein et al. (2019)', 'Fusarium head blight; SVM accuracy of each sensor 3 days after inoculation (thermal 78%, fluorescence 56%, hyperspectral 78%) and over time compared.', 'Accuracy and earliest detection day per sensor.'),
                 ('Gold et al. (2020)', 'Potato late and early blight; PLS-DA accuracy and kappa (100 permutations) for each day of disease development; above 80% two to four days before symptoms.', 'Accuracy by date before symptoms.'),
                 ('Meyer et al. (2018)', 'Spatio-temporal machine learning; models that learn only time or place look accurate under random validation.', 'M0 checks that the pre-symptomatic signal is not a calendar effect.'),
                 ('Zhang et al. (2024)', 'Tomato bacterial leaf spot; seven models compared at four disease stages; accuracy rose from the pre-symptomatic to the symptomatic stages, and indices as inputs beat raw spectra by 26–37%.', 'Accuracy compared between dates and stages.')])
    step('3.6', 'Risk maps and independent testing', part=P,
         what='Probability of later infection is mapped per subplot for each pre-symptomatic date; if an early flight is made at Bharatpur, the frozen models are tested there.',
         why='Risk maps show where preventive sprays would be needed.',
         do=['Map predicted probability on the field layout.', 'Bharatpur: apply frozen models only if a pre-symptomatic flight and later surveys exist (healthy-baseline step 3.2 is not possible there without healthy plots; only the calibrated-reflectance models are applied).'],
         check=['Risk maps for 1, 4 and 7 January.'],
         out='Risk maps → conclusions.',
         papers=[('Zarco-Tejada et al. (2018)', 'Xylella; maps of pre-visual infection over orchards from airborne imagery.', 'Maps of infection before symptoms.'),
                 ('Nguyen et al. (2023)', 'Spring wheat yellow rust; plots of the field identified as healthy, mild or severe from multispectral UAV images early in the season, giving growers a prevention period (3–7% of yield).', 'Plot-level predictions on the field layout before damage.')])
