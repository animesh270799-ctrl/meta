// Slides 21–50: methodology, UAV analysis (Objectives 1–3), epidemiology, ASD and glasshouse in short, outcomes.
const H = require('./h.js');
const { pres, C, F, section, slide, T, BL, N, D, A, Ln, HV, VH, chip, circle, rect, hflow, vflow, tb, IMG, sec } = H;
const CC = { HS: C.g, MS: C.blue, RGB: C.gold, TIR: C.red };

function methodology() {
  section('Methodology', 'Overall flowchart, UAV image processing, features, data split and the single z-score');
  let s = slide('Overall methodology', 'Ma et al. (2026); Mustafa et al. (2023); Hastie et al. (2009)', 'Parts A–D are done once; the three objectives then run on the prepared tables at canopy level, with the leaf and plant analyses alongside.', 'Flow');
  N(s, 0.45, 1.45, 12.43, 0.75, 'Data collection (2026-27)', 'UAV images (4 cameras, 14 dates) · leaf scores → DI · ASD leaves · physiology · station weather · farmers\' fields · glasshouse', C.navy, 'F5F7FB');
  hflow(s, [['Image processing', 'calibration → crop mask → subplot means', C.blue, C.lblue], ['Features', 'bands, red edge, continuum removal, indices, texture, thermal', C.blue, C.lblue], ['Split + z-score', '7:3 by plots; z-score once (training plots)', C.gold, C.lgold]], 0.45, 2.5, 12.43, 1.0, 0.4);
  hflow(s, [['Objective 1', 'characterisation; DSF of each camera', C.g, C.lt], ['Objective 2', 'detection and severity by fusion', C.g, C.lt], ['Objective 3', 'pre-symptomatic prediction', C.g, C.lt]], 0.45, 3.8, 12.43, 1.0, 0.4);
  hflow(s, [['Epidemiology', 'station weather vs disease progress', C.gold, C.lgold], ['ASD (leaf level)', 'same three objectives with leaves', C.purple, C.lpurple], ['Glasshouse (plant level)', 'same three objectives with plants', C.teal, C.lteal]], 0.45, 5.1, 12.43, 1.0, 0.4);
  [2.53, 6.67, 10.8].forEach(x => A(s, x, 2.22, x, 2.48)); A(s, 10.8, 3.52, 10.8, 3.78); Ln(s, 10.8, 3.65, 2.53, 3.65); A(s, 2.53, 3.65, 2.53, 3.78); A(s, 6.67, 3.65, 6.67, 3.78);

  s = slide('UAV image processing (canopy level)', 'Ma et al. (2026); Guo et al. (2021); Kruse et al. (1993); Aasen et al. (2018)', 'one value per feature for every subplot and date: the mean of its crop pixels (mustard, flowers kept).');
  hflow(s, [['1 Calibration', 'panels → reflectance; thermal → °C'], ['2 Mosaics', 'structure from motion; RTK GCPs'], ['3 HS bands', '613 → 483; Savitzky–Golay (5, 2)'], ['4 Projection', 'UTM 43N; clip to field'], ['5 Co-registration', 'MS, RGB, TIR to HS; no resampling']], 0.45, 1.5, 12.43, 1.5, 0.28);
  VH(s, 12.2, 3.02, 12.2, 3.3, C.grey); Ln(s, 12.2, 3.3, 1.2, 3.3, C.grey); A(s, 1.2, 3.3, 1.2, 3.55, C.grey);
  hflow(s, [['6 ROIs', '48 plots, 192 subplots, inner buffer', C.blue, C.lblue], ['7 SAM + NDVI', 'spectral angle 0.3 rad; NDVI (R898, R684)', C.blue, C.lblue], ['8 Crop mask', 'NDVI > 0.6 AND SAM mustard; erode 1 px', C.blue, C.lblue], ['9 Mask transfer', 'polygons on MS, RGB, TIR (inner buffer)', C.blue, C.lblue], ['10 Subplot value', 'mean of crop-mask pixels', C.g, C.lt]], 0.45, 3.58, 12.43, 1.5, 0.28);
  T(s, 'Software: Agisoft Metashape (mosaics), ENVI (calibration, SAM, mask), ArcMap (projection, zonal statistics); the same chain for the baseline and all 13 dates.', 0.45, 5.35, 12.43, 0.7, { fontSize: 14, italic: true, color: C.grey, align: 'center' });

  s = slide('Features of the four cameras', 'Ma et al. (2026); Shukla et al. (2023); Liu et al. (2024); Feng et al. (2022)', 'indices, red-edge and continuum-removal parameters are computed on reflectance first; all features are then z-scored once.');
  [['Hyperspectral (≈ 1055)', C.g, C.lt, ['reflectance 483 + first derivative 483', 'red edge: REP, Dr, SDr', 'continuum removal: 12 parameters', '48 indices + NDSI, RSI, WRI', 'texture: GLCM of 3 PCs (24)']], ['Multispectral (67)', C.blue, C.lblue, ['5 bands', '12 indices + best two-band ND', 'texture: GLCM of 5 bands (40)']], ['RGB (33)', C.gold, C.lgold, ['6 colour indices + hue, saturation, value', 'texture: GLCM of R, G, B (24)']], ['Thermal (18)', C.red, C.lred, ['mean, median, SD, percentiles, MTD', 'CTD, CTR, NRCT, Δ healthy', 'texture: GLCM (8)']]].forEach((c, i) => {
    const x = 0.45 + i * 3.15; chip(s, x, 1.5, 2.95, 0.5, c[0], c[1], { fs: 15 }); c[3].forEach((g, j) => N(s, x, 2.15 + j * 0.84, 2.95, 0.74, null, g, c[1], c[2], { fs: 13 }));
  });

  s = slide('Data split: 7:3 by whole plots and inner validation', 'Ma et al. (2026); Bijlwan et al. (2025); Hastie et al. (2009); Roberts et al. (2017)', 'a plot is never on both sides; tuning happens only inside the 33 training plots; the 15 test plots are predicted once.');
  N(s, 0.45, 2.7, 2.0, 1.3, '48 plots', '12 healthy + 36 inoculated', C.navy, 'F5F7FB');
  A(s, 2.47, 3.0, 2.95, 2.15); A(s, 2.47, 3.7, 2.95, 4.55);
  N(s, 2.97, 1.5, 2.9, 1.35, '15 test plots', '1, 4, 5, 8; 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48', C.red, C.lred, { fs: 13 });
  N(s, 2.97, 3.95, 2.9, 1.35, '33 training plots', '8 healthy + 25 inoculated', C.g, C.lt);
  A(s, 5.89, 4.3, 6.35, 3.25); A(s, 5.89, 4.95, 6.35, 5.4);
  N(s, 6.37, 2.65, 3.0, 1.2, 'Networks', '22 fit + 11 validation plots (early stopping)', C.purple, C.lpurple);
  N(s, 6.37, 4.8, 3.0, 1.25, 'Machine learning', 'GroupKFold(3) by plot: 22 fit + 11 score', C.blue, C.lblue);
  T(s, 'GroupKFold(3)', 9.75, 1.5, 3.1, 0.35, { bold: true, color: C.blue, fontSize: 15 });
  [0, 1, 2].forEach(i => { for (let k = 0; k < 3; k++) chip(s, 9.75 + k * 1.05, 1.95 + i * 0.75, 0.98, 0.55, k === i ? 'score' : 'fit', k === i ? C.gold : C.blue, { fs: 13 }); });
  T(s, 'Every camera, sensor set, model and the ASD leaves use the same test plots, folds and validation plots.', 9.75, 4.4, 3.13, 1.6, { fontSize: 14, italic: true, color: C.grey });

  s = slide('Normalisation: z-score of every feature once, at the beginning', 'Feng et al. (2020); Huang et al. (2020); Shafiee et al. (2021); Bijlwan et al. (2025); Nguyen et al. (2023); Hastie et al. (2009)', 'mean and SD learned on the training plots, applied to all plots, stored and read by every later step – nothing is scaled again.');
  hflow(s, [['Physical', 'reflectance, °C, white reference', C.grey, C.lgrey], ['Formulas', 'indices, derivative, continuum removal, CTD (on reflectance)', C.grey, C.lgrey], ['Split', '33 training / 15 test plots', C.g, C.lt], ['Fit on training', 'mean and SD of each feature', C.gold, C.lgold], ['Apply to all', 'z = (x − mean) / SD', C.gold, C.lgold]], 0.45, 1.5, 12.43, 1.4, 0.25);
  A(s, 11.6, 2.92, 6.67, 3.4, C.gold);
  N(s, 4.67, 3.42, 4.0, 0.85, 'Stored z-score table + constants', 'one per camera', C.gold, C.lgold);
  [['Selection', 'CARS, filters, ReliefF, mRMR, VIF'], ['Fusion', 'joined z-scores of cameras'], ['ML models', 'SFFS, SVM, RF, k-NN, PLS'], ['Networks', 'DNN-F1, DNN-F2, DT-EDNet'], ['New data', 'test plots, farmers\' fields']].forEach((c, i) => { const x = 0.45 + i * 2.53; N(s, x, 4.95, 2.33, 1.25, c[0], c[1], C.g, C.lt, { fs: 13 }); A(s, 6.67, 4.29, x + 1.16, 4.93); });
}

function uav() {
  section('UAV analysis', 'Objective 1 – characterisation · Objective 2 – detection and severity · Objective 3 – pre-symptomatic prediction');
  // ---------- Objective 1
  let s = slide('Objective 1 – flowchart', 'Ma et al. (2026); Mustafa et al. (2023); Tian et al. (2021); Mishra et al. (2009)', 'disease-specific feature set (DSF) of each camera and task, used unchanged by Objectives 2 and 3.');
  [['Describe', 'response curves, correlation, strata, continuum-removed spectra', 'all 48 plots', C.grey, C.lgrey], ['Select', 'optimal wavelengths, indices and WRI, texture and TTFI, per camera → DSF', '33 training plots', C.g, C.lt], ['Explain', 'plant parameters vs DI and DSF', 'all plots', C.blue, C.lblue], ['Early stage', 'baseline analysis, pre-symptomatic curves and features', 'pre-symptomatic samples', C.purple, C.lpurple]].forEach((r, i) => {
    const x = 0.45 + i * 3.15; circle(s, x + 1.12, 1.45, 0.72, String(i + 1), r[3], { fs: 20 }); N(s, x, 2.3, 2.95, 0.6, null, '**' + r[0] + '**', r[3], r[4], { fs: 16 });
    N(s, x, 3.0, 2.95, 2.15, null, r[1], r[3], 'FFFFFF', { fs: 14 }); chip(s, x, 5.3, 2.95, 0.5, r[2], r[3], { fs: 13 }); if (i < 3) A(s, x + 2.97, 2.6, x + 3.13, 2.6);
  });

  s = slide('Objective 1 – response analysis', 'Ma et al. (2026); Mahlein et al. (2013); Shukla et al. (2023); Blasch et al. (2023)', 'how each camera feature changes with severity, across varieties, sowing dates, stages and days after inoculation.');
  N(s, 4.67, 3.0, 4.0, 1.3, 'DI classes 0, 1, 3, 5, 7, 9', 'all 1920 subplot-dates per camera', C.navy, 'F5F7FB', { fs: 15 });
  [['Mean spectra and features', 'mean ± SD per DI class; % difference from class 0', 0.45, 1.5], ['Correlation with DI', 'Pearson and Spearman r of every feature (all dates, per date)', 8.93, 1.5], ['Continuum removal', 'CR spectra by class; sensitive regions vs reflectance and derivative', 0.45, 4.6], ['Strata', 'by variety, sowing date, growth stage and DAI', 8.93, 4.6]].forEach(b => { N(s, b[2], b[3], 3.95, 1.5, b[0], b[1], C.g, C.lt); A(s, b[2] < 5 ? 4.42 : 8.9, b[3] + 0.75, b[2] < 5 ? 4.65 : 8.69, 3.65); });

  s = slide('Objective 1 – optimal wavelengths of the hyperspectral camera', 'Ma et al. (2026); Tian et al. (2021); Mandal et al. (2023)', '10–15 optimal wavelengths (OW) selected on the training plots.');
  const fun = [['966 bands', 'reflectance + first derivative (z-scored)'], ['Effective ranges', 'band pairs with R² > 0.5 in NDSI and RSI maps (else top 5%)'], ['SHAP top 40%', 'random forest, 500 trees'], ['CARS', '50 iterations; lowest GroupKFold(3) RMSE'], ['OW 10–15 bands', 'used unchanged by the models']];
  fun.forEach((f, i) => { const w = 7.6 - i * 0.75, x = 0.45 + (7.6 - w) / 2, y = 1.5 + i * 0.95; s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.82, fill: { color: i === 4 ? C.lgold : C.lt }, line: { color: i === 4 ? C.gold : C.g, width: 1.25 }, rectRadius: 0.05 }); T(s, [{ text: f[0], options: { bold: true, color: i === 4 ? C.gold : C.g, breakLine: true } }, { text: f[1] }], x, y, w, 0.82, { align: 'center', valign: 'middle', fontSize: 14 }); });
  N(s, 8.4, 1.5, 4.48, 1.5, 'Band-pair maps', 'NDSI = (Rλ1 − Rλ2) / (Rλ1 + Rλ2); RSI = Rλ1 / Rλ2; R² with DI', C.blue, C.lblue);
  N(s, 8.4, 3.2, 4.48, 1.3, 'SHAP before CARS', 'removes bands without model contribution', C.blue, C.lblue);
  N(s, 8.4, 4.7, 4.48, 1.45, 'Stability', 'repeat runs; how often each band is chosen', C.gold, C.lgold);

  s = slide('Objective 1 – indices, White Rust Index and redundancy filter', 'Mahlein et al. (2013); Lin et al. (2024); Nitu et al. (2025); Robnik-Šikonja and Kononenko (2003)', 'five non-redundant indices (VI) per task, including the White Rust Index if selected.');
  chip(s, 0.45, 1.5, 1.4, 0.7, 'WRI', C.g, { fs: 20 }); T(s, '=', 1.85, 1.5, 0.5, 0.7, { fontSize: 22, align: 'center', valign: 'middle' }); chip(s, 2.35, 1.5, 2.6, 0.7, 'NDSI(λ1, λ2)', C.blue, { fs: 16 }); T(s, '+', 4.95, 1.5, 0.45, 0.7, { fontSize: 22, align: 'center', valign: 'middle' }); chip(s, 5.4, 1.5, 0.8, 0.7, 'w', C.gold, { fs: 18 }); T(s, '×', 6.2, 1.5, 0.45, 0.7, { fontSize: 22, align: 'center', valign: 'middle' }); chip(s, 6.65, 1.5, 1.3, 0.7, 'Rλ3', C.purple, { fs: 18 });
  T(s, 'search λ1, λ2 ≥ 50 nm apart, λ3 all bands, w ∈ {−1 … 1}; scored by |r| with DI and balanced accuracy (form of Mahlein et al., 2013)', 8.2, 1.45, 4.68, 0.85, { fontSize: 13, italic: true });
  hflow(s, [['66 candidates', '48 published + 3 red edge + 12 continuum removal + NDSI, RSI, WRI'], ['Rank by relevance', '|r| with DI (Tasks B, C); JM distance (Task A)', C.blue, C.lblue], ['Greedy filter', 'remove features with Pearson or Spearman |r| > 0.9 to a kept one', C.red, C.lred], ['ReliefF / RReliefF', 'top 5 = VI', C.g, C.lt]], 0.45, 2.75, 12.43, 1.75, 0.28);
  N(s, 0.45, 4.85, 12.43, 1.3, 'Why |r| > 0.9', 'strong redundancy above 0.9 (Nitu et al., 2025); features with r > 0.9 to a better-ranked feature removed in a crop disease study (Lin et al., 2024)', C.gold, C.lgold);

  s = slide('Objective 1 – texture and the Tri-band Texture Fusion Index', 'Ma et al. (2026); Guo et al. (2021); Haralick et al. (1973)', 'six texture features (TF1–TF6) and three TTFIs per camera; the same chain for MS and RGB texture.');
  hflow(s, [['Principal components', '3 PCs of the HS cube', C.grey, C.lgrey], ['GLCM', '8 measures × 3 PCs = 24', C.blue, C.lblue], ['|r| > 0.9 filter', 'near-copies removed', C.red, C.lred], ['mRMR', 'max relevance, min redundancy → TF1–TF6', C.g, C.lt]], 0.45, 1.5, 12.43, 1.5, 0.3);
  A(s, 11.3, 3.02, 11.3, 3.4);
  [['TTFI1', '(TF1 + TF2) / TF3'], ['TTFI2', 'TF1 × TF2 / TF3'], ['TTFI3', 'TF1 × (TF1 + TF2) / (TF2 + TF3)']].forEach((t, i) => { chip(s, 0.45 + i * 4.2, 3.45, 3.95, 0.55, t[0], C.gold, { fs: 15 }); N(s, 0.45 + i * 4.2, 4.1, 3.95, 0.95, null, t[1], C.gold, C.lgold, { fs: 15 }); });
  T(s, 'GLCM measures: mean, variance, homogeneity, contrast, dissimilarity, entropy, second moment, correlation.', 0.45, 5.35, 12.43, 0.6, { fontSize: 14, italic: true, color: C.grey, align: 'center' });

  s = slide('Objective 1 – feature selection for each camera → DSF', 'Ma et al. (2026); Mustafa et al. (2023); Lv et al. (2023); Tian et al. (2021)', 'one disease-specific feature set (DSF) per camera and task; cameras are joined only in Objective 2.');
  [['Hyperspectral', C.g, C.lt, ['bands → OW (SHAP-CARS)', 'indices → VI (filter, ReliefF)', 'texture → TF + TTFI (mRMR)']], ['Multispectral', C.blue, C.lblue, ['spectral → filter, ReliefF', 'texture → mRMR, TTFI-MS']], ['RGB', C.gold, C.lgold, ['colour → filter, ReliefF', 'texture → mRMR, TTFI-RGB']], ['Thermal', C.red, C.lred, ['statistics + texture → ReliefF', 'CTD, CTR, NRCT always kept']]].forEach((l, i) => {
    const y = 1.5 + i * 1.12; chip(s, 0.45, y, 2.0, 0.95, l[0], l[1], { fs: 15 }); l[3].forEach((t, j) => N(s, 2.65 + j * 2.45, y, 2.3, 0.95, null, t, l[1], l[2], { fs: 13 }));
    A(s, 10.05, y + 0.47, 10.35, y + 0.47); N(s, 10.37, y, 1.3, 0.95, 'VIF < 10', null, C.grey, C.lgrey, { fs: 13 }); A(s, 11.69, y + 0.47, 11.9, y + 0.47); chip(s, 11.92, y + 0.12, 0.96, 0.7, 'DSF', l[1], { fs: 15 });
  });
  T(s, 'Run once per task (A, B, C) on the 33 training plots.', 0.45, 5.98, 12.43, 0.35, { fontSize: 13, italic: true, color: C.grey, align: 'center' });

  s = slide('Objective 1 – physiological basis and the pre-symptomatic stage', 'Mishra et al. (2009); Stewart-Oaten et al. (1986); Vickers and Altman (2001); Zarco-Tejada et al. (2018)', 'why the features respond (physiology) and which features respond before symptoms (baseline-adjusted effect).');
  T(s, 'Physiological basis (4 dates)', 0.45, 1.45, 6.0, 0.35, { bold: true, color: C.navy, fontSize: 15 });
  vflow(s, [['Effect of infection', 'healthy vs inoculated parameters by date (t-test, ANOVA)', C.teal, C.lteal], ['Link', 'correlation of the 11 parameters with DI and with the DSF', C.teal, C.lteal]], 0.45, 1.9, 6.0, 4.3, 0.3);
  Ln(s, 6.67, 1.5, 6.67, 6.25, 'C9D0DC', 1);
  T(s, 'Pre-symptomatic stage (2, 5, 8 DAI)', 6.9, 1.45, 6.0, 0.35, { bold: true, color: C.purple, fontSize: 15 });
  chip(s, 8.4, 1.9, 2.15, 0.42, 'before (DAI −1)', C.grey, { fs: 13 }); chip(s, 10.65, 1.9, 2.2, 0.42, 'after (2, 5, 8 DAI)', C.purple, { fs: 13 });
  chip(s, 6.9, 2.42, 1.4, 0.85, 'healthy', C.blue, { fs: 13 }); chip(s, 6.9, 3.37, 1.4, 0.85, 'later-infected', C.red, { fs: 12 });
  [['plot level', 8.4, 2.42], ['date effect', 10.65, 2.42], ['plot level', 8.4, 3.37], ['plot + date + infection', 10.65, 3.37]].forEach(c => N(s, c[1], c[2], c[1] < 10 ? 2.15 : 2.2, 0.85, null, c[0], C.purple, C.lpurple, { fs: 13 }));
  N(s, 6.9, 4.4, 5.98, 1.8, 'ANCOVA', 'x(date) = β0 + β1·group + β2·x(DAI −1) + variety + sowing date; β1 = infection effect; first significant date = earliest response', C.purple, 'FFFFFF', { fs: 13 });

  // ---------- Objective 2
  s = slide('Objective 2 – flowchart', 'Maimaitijiang et al. (2020); Ma et al. (2026); Tian et al. (2021)', 'test-plot accuracy of every camera, fusion and model; the cameras are credited only with what they add to the calendar and crop.');
  hflow(s, [['DSF of 4 cameras', 'from Objective 1 (z-scores)', C.gold, C.lgold], ['15 sensor sets', '4 single, 6 pairs, 4 triplets, all four', C.g, C.lt], ['Fusion', 'feature, intermediate and decision level', C.g, C.lt]], 0.45, 1.5, 12.43, 1.15, 0.4);
  A(s, 4.5, 2.67, 2.5, 3.0); A(s, 6.67, 2.67, 6.67, 3.0); A(s, 8.9, 2.67, 10.8, 3.0);
  N(s, 0.45, 3.02, 4.0, 1.5, 'Machine learning', 'SVM/SVR, random forest, k-NN, PLS-DA/PLSR; SFFS + grid search, GroupKFold(3)', C.blue, C.lblue, { fs: 13 });
  N(s, 4.67, 3.02, 4.0, 1.5, 'Feature-fusion networks', 'DNN-F1 (input level), DNN-F2 (one branch per camera); early stopping on 11 plots', C.purple, C.lpurple, { fs: 13 });
  N(s, 8.88, 3.02, 4.0, 1.5, 'Pseudo-image networks', 'DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto (Tasks A, B)', C.purple, C.lpurple, { fs: 13 });
  [2.45, 6.67, 10.88].forEach(x => A(s, x, 4.54, 6.67, 4.85));
  N(s, 0.45, 4.87, 12.43, 1.3, 'Test once on the 15 test plots', 'metrics with plot-bootstrap 95% intervals → ranking, fusion gain, drop-one-camera ablation, SHAP → calendar and crop baseline → maps → farmers\' field test', C.red, C.lred);

  s = slide('Objective 2 – 15 sensor sets and the fusion levels', 'Maimaitijiang et al. (2020); Ouhami et al. (2021); Feng et al. (2020)', 'fusion at subplot level only (pixel truth cannot be collected).');
  const ROWS = [['Single', ['S1 HS', 'S2 MS', 'S3 RGB', 'S4 TIR']], ['Pairs', ['S5 HS+MS', 'S6 HS+RGB', 'S7 HS+TIR', 'S8 MS+RGB', 'S9 MS+TIR', 'S10 RGB+TIR']], ['Triplets', ['S11 HS+MS+RGB', 'S12 HS+MS+TIR', 'S13 HS+RGB+TIR', 'S14 MS+RGB+TIR']], ['All four', ['S15 HS+MS+RGB+TIR']]];
  ROWS.forEach((r, i) => { const y = 1.5 + i * 0.68; chip(s, 0.45, y, 1.35, 0.55, r[0], C.grey, { fs: 13 }); r[1].forEach((t, j) => N(s, 1.95 + j * 1.85, y, 1.75, 0.55, null, t, C.navy, 'F5F7FB', { fs: 12 })); });
  [['Feature level', 'selected z-scores joined; VIF < 10', 'ML models, DNN-F1', C.g, C.lt], ['Intermediate level', 'one branch per camera, joined in the network', 'DNN-F2', C.blue, C.lblue], ['Decision level', 'one model per camera; predictions combined', 'majority vote, soft vote, stacking', C.purple, C.lpurple]].forEach((f, i) => {
    const x = 0.45 + i * 4.2; chip(s, x, 4.35, 3.95, 0.48, f[0], f[3], { fs: 15 }); N(s, x, 4.9, 3.95, 0.68, null, f[1], f[3], f[4], { fs: 13 }); N(s, x, 5.63, 3.95, 0.6, null, '**Used in:** ' + f[2], f[3], 'FFFFFF', { fs: 13 });
  });

  s = slide('Objective 2 – machine-learning models', 'Tian et al. (2021); Lv et al. (2023); Mustafa et al. (2023); Yuan et al. (2025)', 'four classical models per sensor set and task, each with its own SFFS subset, refitted on 33 plots and tested once.');
  hflow(s, [['Join DSFs', 'z-scores of the set', C.gold, C.lgold], ['VIF < 10', 'new collinearity removed'], ['SFFS', '≤ 15 features; inner folds', C.blue, C.lblue], ['Grid search', 'GroupKFold(3) by plot', C.blue, C.lblue], ['Refit + test', '33 plots → 15 test plots', C.red, C.lred]], 0.45, 1.5, 12.43, 1.3, 0.28);
  tb(s, [['Model', 'Tuning grid (GroupKFold(3))'], ['SVM / SVR (RBF)', 'C 0.1–100; γ 0.001–0.1, scale; ε 0.1, 0.5; balanced class weights'], ['Random forest', '500 trees; max_features √p, 0.3; min leaf 1, 3, 5'], ['k-NN', 'k = 3, 5, 7, 9, 11; uniform or distance weights'], ['PLS-DA / PLSR', '1–15 components (own scaling off)']], 0.45, 3.15, 12.43, [3.0, 9.43], { fs: 14, firstCol: true });
  T(s, 'SFFS: add the feature that most improves the inner-fold score, then try to remove one; keep the best subset.', 0.45, 5.6, 12.43, 0.5, { fontSize: 14, italic: true, color: C.grey, align: 'center' });

  s = slide('Objective 2 – deep-learning models', 'Maimaitijiang et al. (2020); Ma et al. (2026); Deng et al. (2024)', 'networks on the same z-scored features and plots; early stopping on the 11 validation plots; DT-EDNet ablation.');
  T(s, 'DNN-F1 (input level)', 0.45, 1.45, 3.9, 0.35, { bold: true, color: C.g, fontSize: 15 });
  vflow(s, [['Input', 'joined z-scores', C.gold, C.lgold], ['Dense 64 → 32', 'BN, ReLU, dropout 0.3'], ['Output', 'softmax or linear', C.red, C.lred]], 0.45, 1.9, 3.9, 3.0, 0.2, { fs: 13 });
  T(s, 'DNN-F2 (intermediate)', 4.65, 1.45, 3.9, 0.35, { bold: true, color: C.blue, fontSize: 15 });
  ['HS', 'MS', 'RGB', 'TIR'].forEach((c, k) => { chip(s, 4.65 + k * 0.98, 1.9, 0.9, 0.5, c, CC[c], { fs: 12 }); A(s, 5.1 + k * 0.98, 2.42, 5.1 + k * 0.98, 2.62); N(s, 4.65 + k * 0.98, 2.64, 0.9, 0.7, null, 'dense 32', CC[c], 'FFFFFF', { fs: 11 }); A(s, 5.1 + k * 0.98, 3.36, 6.55, 3.6); });
  N(s, 4.65, 3.62, 3.82, 0.55, null, '**concatenation → dense 32**', C.blue, C.lblue, { fs: 13 }); A(s, 6.55, 4.19, 6.55, 4.38); N(s, 4.65, 4.4, 3.82, 0.5, null, 'output', C.red, C.lred, { fs: 13 });
  T(s, 'DT-EDNet (pseudo-image)', 8.8, 1.45, 4.1, 0.35, { bold: true, color: C.purple, fontSize: 15 });
  vflow(s, [['k × k pseudo-image', 'z-scores of the selected features', C.gold, C.lgold], ['Conv embedding + SE', '128 channels', C.purple, C.lpurple], ['Kernel + token transformers', 'CBAM; 4 blocks, 4 heads', C.purple, C.lpurple], ['Class token → head', 'Tasks A, B', C.red, C.lred]], 8.8, 1.9, 4.08, 3.0, 0.15, { fs: 12 });
  N(s, 0.45, 5.15, 12.43, 1.05, 'Training', 'AdamW 6 × 10⁻⁴, cosine schedule, 300 epochs, batch 32, label smoothing 0.01, early stopping (patience 60); comparisons EfficientNet-B0, ResNet18, ConvNeXt V2-Atto', C.grey, C.lgrey, { fs: 13 });

  s = slide('Objective 2 – decision-level fusion', 'Maimaitijiang et al. (2020); Ouhami et al. (2021); Fei et al. (2023)', 'combining the decisions of the four camera models, compared with feature-level fusion and DNN-F2 on the same test plots.');
  ['HS', 'MS', 'RGB', 'TIR'].forEach((c, k) => { const y = 1.5 + k * 1.15; chip(s, 0.45, y, 1.5, 0.9, c, CC[c], { fs: 15 }); A(s, 1.97, y + 0.45, 2.3, y + 0.45); N(s, 2.32, y, 2.5, 0.9, 'camera model', 'best ML on its DSF', CC[c], 'FFFFFF', { fs: 13 }); A(s, 4.84, y + 0.45, 5.25, 3.75); });
  N(s, 5.27, 3.05, 2.5, 1.4, 'Out-of-fold predictions', 'GroupKFold(3) by plot', C.gold, C.lgold, { fs: 13 });
  A(s, 7.79, 3.5, 8.3, 2.0); A(s, 7.79, 3.75, 8.3, 3.75); A(s, 7.79, 4.0, 8.3, 5.5);
  N(s, 8.32, 1.5, 2.6, 1.0, 'Majority vote', 'Tasks A, B', C.purple, C.lpurple, { fs: 13 }); N(s, 8.32, 3.25, 2.6, 1.0, 'Soft vote', 'mean probability or DI', C.purple, C.lpurple, { fs: 13 }); N(s, 8.32, 5.0, 2.6, 1.0, 'Stacking', 'logistic / ridge', C.purple, C.lpurple, { fs: 13 });
  [2.0, 3.75, 5.5].forEach(y => A(s, 10.94, y, 11.35, 3.75)); N(s, 11.37, 3.05, 1.51, 1.4, 'Fused prediction', null, C.red, C.lred, { fs: 13 });

  s = slide('Objective 2 – evaluation and the calendar and crop baseline', 'Mandal et al. (2023); Cohen (1968); Zhang et al. (2014a); Meyer et al. (2018)', 'ΔS > 0 with its 95% interval above 0 (and within-date skill) shows that the cameras add information beyond time and crop.');
  tb(s, [['Task', 'Metrics on the 15 test plots'], ['A – healthy vs diseased', 'overall accuracy, kappa, balanced accuracy, macro-F1, sensitivity, specificity, AUC'], ['B – DI class', 'overall accuracy, macro-F1, within-one-class accuracy, quadratic weighted kappa'], ['C – DI (%)', 'R², RMSE, RPD']], 0.45, 1.5, 12.43, [3.0, 9.43], { fs: 14, firstCol: true });
  N(s, 0.45, 3.55, 3.9, 1.2, 'M0 – calendar and crop', 'DAI, variety, sowing date, stage', C.grey, C.lgrey, { fs: 13 }); N(s, 4.67, 3.55, 3.9, 1.2, 'M1 – sensors', 'best sensor model', C.blue, C.lblue, { fs: 13 }); N(s, 8.9, 3.55, 3.98, 1.2, 'M2 – sensors + covariates', 'same model type', C.g, C.lt, { fs: 13 });
  N(s, 2.4, 5.0, 3.9, 1.2, 'ΔS = M1 − M0', 'what the cameras add', C.red, C.lred, { fs: 14 }); N(s, 7.0, 5.0, 3.9, 1.2, 'ΔC = M2 − M1', 'what the covariates add', C.red, C.lred, { fs: 14 });
  A(s, 2.4, 4.77, 4.0, 4.98); A(s, 6.6, 4.77, 4.8, 4.98); A(s, 6.9, 4.77, 8.6, 4.98); A(s, 10.9, 4.77, 9.4, 4.98);

  s = slide('Objective 2 – comparison, maps and independent test', 'Ma et al. (2026); Feng et al. (2022); Deng et al. (2024); Liu et al. (2024)', 'best camera and fusion for each task, why they work, where white rust is predicted and whether the models transfer to farmers\' fields.');
  N(s, 4.67, 3.0, 4.0, 1.25, 'Test results', 'every model × 15 sensor sets × 3 tasks', C.red, C.lred, { fs: 14 });
  [['Ranking', 'best camera and best fusion per task', 0.45, 1.5], ['Fusion gain', 'fused set − best single camera', 8.93, 1.5], ['Ablation and SHAP', 'drop one camera; feature importance', 0.45, 4.7], ['Maps', 'predicted DI class and DI per subplot', 8.93, 4.7]].forEach(b => { N(s, b[2], b[3], 3.95, 1.4, b[0], b[1], C.g, C.lt); A(s, b[2] < 5 ? 4.65 : 8.69, 3.62, b[2] < 5 ? 4.42 : 8.91, b[3] + 0.7); });
  N(s, 4.67, 4.7, 4.0, 1.4, 'Farmers\' fields', 'frozen models on the flagged patches', C.gold, C.lgold, { fs: 14 }); A(s, 6.67, 4.27, 6.67, 4.68);

  // ---------- Objective 3 (classical ML only)
  s = slide('Objective 3 – flowchart (pre-symptomatic prediction)', 'Tian et al. (2021); Lv et al. (2023); Gold et al. (2020); Zarco-Tejada et al. (2018)', 'earliest day on which later-infected subplots can be separated from healthy ones, and risk maps for 1, 4 and 7 January.');
  hflow(s, [['Labels', 'healthy vs later-infected (2, 5, 8 DAI)', C.purple, C.lpurple], ['Baseline corrections', 'healthy baseline; own baseline; z-score once', C.gold, C.lgold], ['Selection', 'per camera, binary label, training plots', C.g, C.lt], ['Fusion', '15 sensor sets; VIF < 10; SFFS ≤ 10', C.g, C.lt]], 0.45, 1.5, 12.43, 1.5, 0.3);
  VH(s, 11.3, 3.02, 11.3, 3.2, C.grey); Ln(s, 11.3, 3.2, 1.97, 3.2, C.grey); A(s, 1.97, 3.2, 1.97, 3.4, C.grey);
  hflow(s, [['Machine learning only', 'SVM, random forest, k-NN, PLS-DA with SFFS', C.blue, C.lblue], ['Test per date', '2, 5, 8 DAI: sensitivity, specificity, AUC', C.red, C.lred], ['Earliest day', 't-test of predicted scores, p < 0.05', C.purple, C.lpurple], ['Risk maps', 'probability of later infection per subplot', C.g, C.lt]], 0.45, 3.42, 12.43, 1.5, 0.3);
  T(s, 'Deep-learning and pseudo-image networks are not used here: the pre-symptomatic data set is small (at most 396 training samples).', 0.45, 5.3, 12.43, 0.8, { fontSize: 14, bold: true, color: C.red, align: 'center' });

  s = slide('Objective 3 – baseline corrections and their single z-score', 'Lv et al. (2023); Stewart-Oaten et al. (1986); Vickers and Altman (2001)', 'two corrected versions of the pre-symptomatic features; the better version on the training folds is kept.');
  N(s, 0.45, 2.7, 2.3, 1.5, 'Inputs', 'features on DAI −1 and 2, 5, 8 DAI', C.navy, 'F5F7FB');
  A(s, 2.77, 3.1, 3.2, 2.25); A(s, 2.77, 3.8, 3.2, 4.85);
  N(s, 3.22, 1.5, 4.3, 1.6, 'Version 1 – healthy baseline', 'R* = R × (healthy mean on DAI −1 / healthy mean of the date), per variety (8 healthy training plots)', C.blue, C.lblue, { fs: 13 });
  N(s, 3.22, 4.1, 4.3, 1.5, 'Version 2 – own baseline', 'Δx = x(date) − x(same subplot, DAI −1)', C.purple, C.lpurple, { fs: 13 });
  A(s, 7.54, 2.3, 8.0, 2.3); A(s, 7.54, 4.85, 8.0, 4.85);
  N(s, 8.02, 1.7, 2.3, 1.2, 'z-score once', 'pre-symptomatic training constants', C.gold, C.lgold, { fs: 13 }); N(s, 8.02, 4.25, 2.3, 1.2, 'z-score once', 'pre-symptomatic training constants', C.gold, C.lgold, { fs: 13 });
  A(s, 10.34, 2.3, 10.75, 3.4); A(s, 10.34, 4.85, 10.75, 3.9);
  N(s, 10.77, 2.7, 2.11, 1.9, 'ML models', 'better version kept', C.g, C.lt, { fs: 14 });
}

function staghead() {
  const s = slide('Staghead severity at plot level (UAV)', 'Ram and Awasthi (2018); Chattopadhyay et al. (2011); Moshou et al. (2005); Huang et al. (2020)', 'stagheads are a systemic symptom: plot-level severity is modelled from inflorescence features and checked against leaf severity.');
  hflow(s, [['Count', 'staghead severity (%) = staghead racemes / total racemes × 100 on the 20 tagged plants', C.teal, C.lteal], ['Labels', 'one plot on one date: presence and severity', C.teal, C.lteal], ['Features', 'staghead pixel fraction (SAM class); RGB colour and texture; HS indices', C.blue, C.lblue]], 0.45, 1.5, 12.43, 1.6, 0.35);
  VH(s, 10.8, 3.12, 10.8, 3.3, C.grey); Ln(s, 10.8, 3.3, 2.5, 3.3, C.grey); A(s, 2.5, 3.3, 2.5, 3.5, C.grey);
  hflow(s, [['Selection + models', '|r| > 0.9, ReliefF, VIF; RF, SVM/SVR, k-NN, PLS', C.g, C.lt], ['Evaluation', 'test plots; calendar and crop baseline; not just leaf severity', C.red, C.lred], ['Weather and maps', 'staghead-favourable days (station); severity maps', C.gold, C.lgold]], 0.45, 3.52, 12.43, 1.6, 0.35);
  T(s, 'From flowering (BBCH 60) to one week before maturity; staghead incidence is not recorded.', 0.45, 5.4, 12.43, 0.6, { fontSize: 14, italic: true, color: C.grey, align: 'center' });
}

function rest() {
  sec('Epidemiology, ASD and glasshouse');
  let s = slide('Epidemiology: station weather and disease progress', 'Chattopadhyay et al. (2011); Singh et al. (2024); Verma et al. (2023); Pandey et al. (2013)', 'weather explains why disease rose faster in some weeks or sowings; it is the same for every plot on a date, so it is not a plot-level model input.');
  N(s, 0.45, 1.5, 3.0, 1.6, 'IARI station (daily)', 'Tmax, Tmin, RH I, RH II, rainfall, fog, sunshine (no microclimate)', C.grey, C.lgrey, { fs: 13 });
  N(s, 0.45, 3.4, 3.0, 2.75, 'Disease progress', 'AUDPC (trapezoid rule) · apparent infection rate r = [logit(x2) − logit(x1)] / (t2 − t1) · highest DI · crop age at first appearance', C.g, C.lt, { fs: 13 });
  A(s, 3.47, 2.2, 3.95, 2.2); A(s, 3.47, 4.7, 3.95, 4.7);
  N(s, 3.97, 1.5, 4.4, 1.6, 'Date level', '7-day summaries before each scoring date and the infection window 10–16 days before (latent period)', C.blue, C.lblue, { fs: 13 });
  N(s, 3.97, 3.4, 4.4, 1.6, 'Sowing-date level', 'favourable days from sowing and within each crop stage', C.gold, C.lgold, { fs: 13 });
  A(s, 8.39, 2.3, 8.85, 2.3); A(s, 8.39, 4.2, 8.85, 4.2);
  N(s, 8.87, 1.5, 4.01, 1.6, 'vs rate of increase', 'of each treatment group; mixed model, one weather variable at a time', C.blue, 'FFFFFF', { fs: 13 });
  N(s, 8.87, 3.4, 4.01, 1.6, 'vs AUDPC and highest DI', 'of the 12 treatment groups', C.gold, 'FFFFFF', { fs: 13 });
  T(s, 'Favourable limits (Chattopadhyay et al., 2011): leaf infection Tmax 16–24 °C, morning RH > 97%, afternoon RH > 40%; staghead Tmax 20–29 °C, Tmin > 12 °C.', 3.97, 5.25, 8.91, 0.9, { fontSize: 13, italic: true, color: C.grey });

  s = slide('ASD leaf analysis (leaf level, in short)', 'Tian et al. (2021); Mandal et al. (2023); Chen et al. (2023); Shukla et al. (2023)', '7488 leaves (5148 training, 2340 test): leaf features, leaf models and pre-symptomatic leaves, compared with the canopy.');
  hflow(s, [['Leaf table', '2 readings per leaf; checks; splice step', C.purple, C.lpurple], ['Pre-processing', 'SG (11, 2); 400–2400 nm; derivative', C.purple, C.lpurple], ['Features + z-score', 'indices, red edge, continuum removal; z-score once', C.gold, C.lgold], ['Objective 1', 'OW, WRI, VI, VIF → leaf DSF', C.g, C.lt]], 0.45, 1.5, 12.43, 1.5, 0.3);
  VH(s, 11.3, 3.02, 11.3, 3.2, C.grey); Ln(s, 11.3, 3.2, 1.97, 3.2, C.grey); A(s, 1.97, 3.2, 1.97, 3.4, C.grey);
  hflow(s, [['Leaf models', 'ML, DNN-F1, networks; test leaves once', C.blue, C.lblue], ['Calendar baseline', 'with leaf position', C.gold, C.lgold], ['Pre-symptomatic leaves', 'two groups; ML only', C.purple, C.lpurple], ['Leaf–canopy link', 'resample to camera bands; feature overlap; frozen leaf model on UAV spectra', C.purple, C.lpurple]], 0.45, 3.42, 12.43, 1.6, 0.3);
  T(s, 'Same split by plot, same tasks (grade 0 vs > 0; grade; grade as number) and the same selection steps as the UAV data.', 0.45, 5.35, 12.43, 0.7, { fontSize: 14, italic: true, color: C.grey, align: 'center' });

  s = slide('Glasshouse analysis (plant level, in short)', 'Veys et al. (2019); Mahlein et al. (2019); Maimaitijiang et al. (2017)', 'plant-level sensor responses under controlled infection, compared with the field (canopy) and leaf results.');
  chip(s, 0.45, 1.5, 1.7, 1.1, 'Data', C.gold, { fs: 15 });
  hflow(s, [['Images', 'RGB, MS, thermal, HS from 1.0 m'], ['Grading', 'all green leaves → plant DI'], ['ASD', 'L3, L5, LL (leaf level)'], ['Physiology', '8, 19, 33, 47 DAI']], 2.3, 1.5, 10.58, 1.1, 0.22, { fs: 13 });
  chip(s, 0.45, 2.95, 1.7, 1.1, 'Processing', C.blue, { fs: 15 });
  hflow(s, [['Calibration', 'panel, dark scan', C.blue, C.lblue], ['Crop mask', 'OSAVI + Otsu; holes filled', C.blue, C.lblue], ['Plant features', 'crop-mask means', C.blue, C.lblue], ['Split + z-score', 'test pots 13–24 + 4, 5, 8', C.gold, C.lgold]], 2.3, 2.95, 10.58, 1.1, 0.22, { fs: 13 });
  chip(s, 0.45, 4.4, 1.7, 1.1, 'Objectives', C.g, { fs: 15 });
  hflow(s, [['Objective 1', 'curves, selection'], ['Objective 2', '15 sensor sets, ML, fusion'], ['Objective 3', 'pre-symptomatic, ML only'], ['Comparison', 'plant vs field', C.purple, C.lpurple]], 2.3, 4.4, 10.58, 1.1, 0.22, { fs: 13 });
  T(s, 'No deep networks on the plants (198 training plant-dates are too few).', 0.45, 5.75, 12.43, 0.4, { fontSize: 14, italic: true, color: C.grey, align: 'center' });

  sec('Outcomes');
  s = slide('Expected outcomes', 'Ma et al. (2026); Feng et al. (2022); Zarco-Tejada et al. (2018)', 'a tested protocol for UAV-based detection, severity assessment and early warning of white rust in Indian mustard.', 'Overall');
  [['1', 'Characterise', 'sensitive spectral ranges, signatures, White Rust Index and DSF of each camera across stages and severity, in glasshouse and field', C.g, C.lt], ['2', 'Detect and grade', 'best sensor or sensor fusion and model for detection and severity throughout the crop stages', C.blue, C.lblue], ['3', 'Predict early', 'pre-symptomatic detection, its earliest day and risk maps for timely preventive sprays', C.purple, C.lpurple]].forEach((o, i) => {
    const y = 1.5 + i * 1.55; circle(s, 0.45, y + 0.15, 0.95, o[0], o[3], { fs: 22 }); chip(s, 1.6, y + 0.27, 2.3, 0.7, o[1], o[3], { fs: 16 }); A(s, 3.92, y + 0.62, 4.3, y + 0.62); N(s, 4.32, y, 8.56, 1.25, null, o[2], o[3], o[4], { fs: 15 });
  });

  s = slide('Work plan', '', 'processing and features first, then the objectives in order; leaf, plant and epidemiology analyses run alongside.', 'Plan');
  const WX = m => 3.75 + (m - 1) * 1.52;
  for (let m = 1; m <= 6; m++) { chip(s, WX(m), 1.15, 1.42, 0.42, 'Month ' + m, C.navy, { fs: 13 }); Ln(s, WX(m), 1.6, WX(m), 6.3, 'D0D6E2', 0.75); }
  [['Image processing; leaf table; confirmation leaves', 1, 1, C.grey], ['Features, split, z-score; response analysis; baseline analysis', 2, 2, C.gold], ['Objective 1 selection; physiology; epidemiology', 3, 3, C.g], ['Objective 2: ML and DNN-F1 for 15 sensor sets; leaf models', 4, 4, C.blue], ['DT-EDNet and comparisons; baseline; maps; leaf–canopy link', 5, 5, C.blue], ['Objective 3; farmers\' field test; glasshouse analysis; writing', 6, 6, C.purple], ['Glasshouse data collection (Jan–Feb 2027)', 1, 2, C.gold]].forEach((g, i) => { const y = 1.75 + i * 0.64; T(s, g[0], 0.45, y, 3.25, 0.56, { fontSize: 12, valign: 'middle' }); chip(s, WX(g[1]) + 0.04, y + 0.06, (g[2] - g[1] + 1) * 1.52 - 0.16, 0.44, '', g[3]); });

  s = pres.addSlide({ masterName: 'TITLE', sectionTitle: 'Outcomes' });
  s.addText('Thank you', { placeholder: 'title' });
  s.addText([{ text: 'Suggestions of the Advisory Committee are welcome', options: { bold: true } }], { placeholder: 'body' });
}
module.exports = { methodology, uav, staghead, rest };
