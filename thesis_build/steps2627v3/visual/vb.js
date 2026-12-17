// Visual deck, block B: Parts B–D and Objective 1.
const V = require('./vh.js');
const { pres, C, F, sec, T, BL, slide, N, D, A, Ln, HV, VH, lab, chip, circle, rect, hflow, vflow, funnel } = V;
module.exports = function () {
  let s;
  // ================================================================ Part B
  sec('Parts B–D – Preparation');
  s = slide('Part B – UAV image processing chain', 'Part B', 'Ma et al. (2026); Guo et al. (2021); Kruse et al. (1993); Aasen et al. (2018)',
    'Every flight date is processed the same way, ending with one value per feature for each subplot: the mean of its crop pixels.');
  hflow(s, [['B1', 'radiometric calibration (panels; thermal → °C)'], ['B2', 'orthomosaics and georeferencing (RTK GCPs)'], ['B3', 'HS bands 613 → 483'], ['B4', 'Savitzky–Golay (5, 2)'], ['B5', 'UTM 43N, clip to field'], ['B6', 'co-registration to HS (no resampling)'], ['B7', 'plot and subplot ROIs']], 0.45, 1.7, 12.43, 1.55, 0.22, { fs: 12 });
  VH(s, 12.3, 3.27, 12.3, 3.6, C.grey); Ln(s, 12.3, 3.6, 1.0, 3.6, C.grey); A(s, 1.0, 3.6, 1.0, 3.88, C.grey);
  hflow(s, [['B8', 'training ROIs: soil, shadow, grass, mustard + flowers', C.blue, C.lblue], ['B9', 'SAM (0.3 rad) + NDVI (R898, R684)', C.blue, C.lblue], ['B10', 'crop mask: NDVI > 0.6 AND SAM mustard; erode 1 px', C.blue, C.lblue], ['B10.1', 'mask → MS, RGB, thermal (native pixels, inner buffer)', C.blue, C.lblue], ['B11', 'crop polygons', C.blue, C.lblue], ['B12', 'SMACC endmembers (check only)', C.grey, C.lgrey], ['B13', 'subplot value = mean of crop-mask pixels', C.g, C.lt]], 0.45, 3.9, 12.43, 1.55, 0.22, { fs: 12 });
  T(s, 'Software: Agisoft Metashape (mosaics), ENVI (calibration, SAM, mask, SMACC), ArcMap (projection, zonal statistics); repeated for the baseline and 13 dates.', 0.45, 5.65, 12.43, 0.6, { fontSize: 13, italic: true, color: C.grey, align: 'center' });

  s = slide('Crop mask: which pixels are averaged', 'Part B', 'Kruse et al. (1993); Rouse et al. (1974); Leinonen and Jones (2004); Zhang et al. (2019a)',
    'Only mustard pixels (flowers kept) are averaged, and the same crop polygons are used for every camera at its own pixel size.');
  s.addShape(pres.shapes.OVAL, { x: 0.6, y: 1.85, w: 3.0, h: 2.6, fill: { color: C.lblue, transparency: 30 }, line: { color: C.blue, width: 1.5 } });
  s.addShape(pres.shapes.OVAL, { x: 2.3, y: 1.85, w: 3.0, h: 2.6, fill: { color: C.lt, transparency: 30 }, line: { color: C.g, width: 1.5 } });
  T(s, 'SAM mustard class (0.3 rad)', 0.7, 2.6, 1.6, 1.0, { fontSize: 13, bold: true, color: C.blue, align: 'center', valign: 'middle' });
  T(s, 'NDVI > 0.6', 3.6, 2.6, 1.6, 1.0, { fontSize: 13, bold: true, color: C.g, align: 'center', valign: 'middle' });
  T(s, 'crop', 2.4, 2.75, 1.1, 0.7, { fontSize: 15, bold: true, color: C.dk, align: 'center', valign: 'middle' });
  lab(s, 0.6, 4.5, 4.7, 0.4, 'crop mask = both conditions; eroded by 1 pixel', { fontSize: 12 });
  A(s, 5.4, 3.15, 5.85, 3.15);
  vflow(s, [['Crop polygons (B11)', 'vector, no pixel size; projected to UTM 43N'], ['Inner buffer', '0.71 × camera pixel + co-registration RMSE (≥ 2.2 cm)'], ['Zonal statistics', 'mean of each camera\'s own pixels inside the polygons of a subplot']], 5.9, 1.65, 3.3, 4.6, 0.25, { fs: 12 });
  A(s, 9.22, 3.95, 9.6, 3.95);
  [['Hyperspectral', '2.2 cm'], ['Multispectral', '≈ 2 cm, buffer 2.2 cm'], ['RGB', '0.8 cm, buffer 2.2 cm'], ['Thermal', '3.9 cm, buffer one pixel']].forEach((r, i) => N(s, 9.62, 1.65 + i * 1.18, 3.26, 1.0, r[0], r[1], C.blue, C.lblue, { fs: 12 }));
  T(s, 'Flowers stay in the spectrum; growth stage enters the calendar and crop baseline.', 0.6, 5.1, 4.7, 0.7, { fontSize: 12, italic: true, color: C.grey, align: 'center' });

  // ================================================================ Part C
  s = slide('Part C – Feature families of the four cameras', 'Part C', 'Ma et al. (2026); Shukla et al. (2023); Liu et al. (2024); Feng et al. (2022)',
    'Indices, red-edge and continuum-removal parameters are computed on reflectance first; all features are then z-scored once (Step D3).');
  const CAM = [['Hyperspectral (≈ 1055)', C.g, C.lt, [['Bands', 'reflectance 483 + first derivative 483'], ['Red edge', 'REP, Dr, SDr'], ['Continuum removal', '12 parameters (depth, position, area)'], ['Indices', '48 published + NDSI, RSI, WRI'], ['Texture', 'GLCM of 3 principal components (24)']]],
    ['Multispectral (67)', C.blue, C.lblue, [['Bands', '5 (475–840 nm)'], ['Indices', '12 + best two-band ND'], ['Texture', 'GLCM of 5 bands (40)']]],
    ['RGB (33)', C.gold, C.lgold, [['Colour', '6 colour indices + hue, saturation, value'], ['Texture', 'GLCM of R, G, B (24)']]],
    ['Thermal (18)', C.red, C.lred, [['Statistics', 'mean, median, SD, percentiles, MTD'], ['Normalised', 'CTD, CTR, NRCT, difference from healthy'], ['Texture', 'GLCM (8)']]]];
  CAM.forEach((c, i) => {
    const x = 0.45 + i * 3.15; chip(s, x, 1.6, 2.95, 0.5, c[0], c[1], { fs: 14 });
    c[3].forEach((g, j) => { N(s, x, 2.25 + j * 0.84, 2.95, 0.74, g[0], g[1], c[1], c[2], { fs: 12 }); });
  });

  // ================================================================ Part D
  s = slide('Part D – The 7:3 split by whole plots and the inner folds', 'Part D', 'Ma et al. (2026); Bijlwan et al. (2025); Hastie et al. (2009); Roberts et al. (2017)',
    'A plot is never on both sides: test plots are fixed first, then tuning happens only inside the 33 training plots.');
  N(s, 0.45, 2.9, 1.9, 1.2, '48 plots', '12 healthy + 36 inoculated', C.g, C.lt, { fs: 13 });
  A(s, 2.37, 3.2, 2.85, 2.25); A(s, 2.37, 3.8, 2.85, 4.75);
  N(s, 2.87, 1.65, 2.6, 1.2, '15 test plots', '4 healthy + 11 inoculated; used once', C.red, C.lred, { fs: 13 });
  N(s, 2.87, 4.15, 2.6, 1.2, '33 training plots', '8 healthy + 25 inoculated', C.g, C.lt, { fs: 13 });
  A(s, 5.49, 4.45, 5.95, 3.45); A(s, 5.49, 5.05, 5.95, 5.55);
  N(s, 5.97, 2.9, 2.9, 1.15, 'Networks', '22 fitting plots + 11 validation plots (early stopping)', C.purple, C.lpurple, { fs: 12 });
  N(s, 5.97, 4.95, 2.9, 1.15, 'Machine learning', 'GroupKFold(3) by plot: 3 rounds of 22 fit + 11 score', C.blue, C.lblue, { fs: 12 });
  T(s, 'GroupKFold(3) rounds', 9.2, 1.65, 3.68, 0.35, { fontSize: 13, bold: true, color: C.blue });
  [[1, 'fold 1 scores'], [2, 'fold 2 scores'], [3, 'fold 3 scores']].forEach((r, i) => {
    const y = 2.1 + i * 0.75;
    for (let k = 0; k < 3; k++) chip(s, 9.2 + k * 1.23, y, 1.15, 0.55, k === i ? 'score' : 'fit', k === i ? C.gold : C.blue, { fs: 12 });
  });
  T(s, 'fold 1: plots 6, 10, 15, 19, 22, 26, 30, 34, 39, 42, 47 · fold 2: 3, 9, 12, 17, 21, 24, 29, 33, 38, 41, 45 · fold 3: 2, 7, 11, 16, 20, 23, 28, 32, 36, 40, 43', 9.2, 4.4, 3.68, 1.5, { fontSize: 11, italic: true, color: C.grey });

  s = slide('Part D – z-score of every feature, once, at the beginning', 'Part D', 'Feng et al. (2020); Huang et al. (2020); Shafiee et al. (2021); Bijlwan et al. (2025); Nguyen et al. (2021); Nguyen et al. (2023); Hastie et al. (2009)',
    'The mean and SD are learned from the training plots only, applied to every plot, stored, and read by every later step – nothing is scaled again.');
  hflow(s, [['Layer 1 – physical', 'reflectance, °C, white reference, splice correction', C.grey, C.lgrey], ['Layer 2 – formulas', 'indices, derivative, red edge, continuum removal, CTD (on reflectance)', C.grey, C.lgrey], ['Split (D1)', '33 training / 15 test plots', C.g, C.lt], ['Fit on training', 'mean and SD of every feature (33 plots)', C.gold, C.lgold], ['Apply to all', 'z = (x − mean) / SD for training, validation, test', C.gold, C.lgold]], 0.45, 1.6, 12.43, 1.35, 0.25, { fs: 12 });
  A(s, 11.6, 2.97, 6.9, 3.5, C.gold);
  N(s, 4.9, 3.5, 3.6, 0.9, 'Stored z-score table + constants', 'one table per camera (leaves: end of L4; plants: N12)', C.gold, C.lgold, { fs: 12 });
  const CONS = [['Selection', 'SHAP–CARS (PLS scale off), |r| filter, ReliefF, mRMR, VIF, JM'], ['Fusion', 'join the z-score columns of the cameras'], ['ML models', 'SFFS, SVM, RF, k-NN, PLS – no scaler'], ['Networks', 'DNN-F1, DNN-F2, pseudo-images'], ['New data', 'test plots, farmers\' fields: same constants']];
  CONS.forEach((c, i) => { const x = 0.45 + i * 2.53; N(s, x, 5.0, 2.33, 1.3, c[0], c[1], C.g, C.lt, { fs: 12 }); A(s, 6.7, 4.42, x + 1.16, 4.98); });

  s = slide('Part D – Nested validation design', 'Part D', 'Hastie et al. (2009); Roberts et al. (2017); Meyer et al. (2018); Efron and Tibshirani (1993)',
    'Everything that learns stays inside the training plots; the test plots, dates and farmers\' fields check the frozen models from outside.');
  rect(s, 0.45, 1.6, 8.6, 4.75, 'F7FAF5', C.g, { lw: 1.5 }); T(s, 'Outer: grouped 7:3 hold-out (48 plots)', 0.55, 1.62, 6, 0.35, { fontSize: 13, bold: true, color: C.g });
  rect(s, 0.7, 2.05, 5.6, 4.1, 'FFFFFF', C.blue, { lw: 1.25 }); T(s, 'Inside the 33 training plots', 0.8, 2.08, 5, 0.35, { fontSize: 13, bold: true, color: C.blue });
  N(s, 0.9, 2.5, 2.55, 1.6, 'GroupKFold(3)', 'SFFS, grid search, CARS subset, baseline M0', C.blue, C.lblue, { fs: 12 });
  N(s, 3.6, 2.5, 2.55, 1.6, '22 : 11 plots', 'early stopping of all networks', C.purple, C.lpurple, { fs: 12 });
  N(s, 0.9, 4.3, 2.55, 1.6, 'MCCV 50 × 80:20', 'number of PLS components in CARS', C.blue, C.lblue, { fs: 12 });
  N(s, 3.6, 4.3, 2.55, 1.6, '100 repeated folds', 'stability of the SFFS subset', C.blue, C.lblue, { fs: 12 });
  N(s, 6.55, 2.05, 2.3, 4.1, '15 test plots', ['used once', 'metrics of every model', '2000 bootstrap resamples of plots → 95% intervals'], C.red, C.lred, { fs: 12 });
  [['Leave-one-date-out', 'calendar baseline vs sensor model'], ['Within-date metrics', 'ranking of subplots on one date'], ['Farmers\' fields', 'frozen models, another site'], ['Leaf → canopy', 'frozen leaf model on UAV spectra (K7)']].forEach((r, i) => { N(s, 9.35, 1.6 + i * 1.2, 3.53, 1.05, r[0], r[1], C.gold, C.lgold, { fs: 12 }); });

  s = slide('Part D – Leakage rules: what may flow from training to test', 'Part D', 'Ma et al. (2026); Mandal et al. (2023); Roberts et al. (2017)',
    'Information flows only one way – from the training plots to the frozen model – and the test plots are opened once.');
  N(s, 0.45, 2.1, 3.2, 3.6, '33 training plots', ['feature selection (Objective 1)', 'z-score constants (D3)', 'healthy references (3.2, C5)', 'tuning and early stopping', 'model weights'], C.g, C.lt, { fs: 13 });
  A(s, 3.7, 3.9, 5.1, 3.9, C.g, 2.5);
  N(s, 5.15, 2.9, 2.8, 2.0, 'Frozen model', 'features, constants, settings and weights fixed', C.gold, C.lgold, { fs: 13 });
  A(s, 8.0, 3.9, 9.4, 3.9, C.g, 2.5);
  N(s, 9.45, 2.1, 3.43, 3.6, '15 test plots', ['predicted once', 'never used for any constant or choice', 'samples of one plot always together'], C.red, C.lred, { fs: 13 });
  Ln(s, 9.4, 5.95, 3.7, 5.95, C.red, 2); T(s, '✗  no information from the test plots back to training', 4.2, 5.95, 5.0, 0.4, { fontSize: 13, bold: true, color: C.red, align: 'center' });

  // ================================================================ Objective 1
  sec('Objective 1 – Characterisation');
  s = slide('Objective 1 – roadmap', 'Objective 1', 'Ma et al. (2026); Mustafa et al. (2023); Tian et al. (2021); Mishra et al. (2009)',
    'Describe on all plots, select on the training plots, then explain the selected features through physiology, early stages and weather.');
  const RM = [['Describe', '1.1 response curves, correlation, strata, continuum-removed spectra', 'all 48 plots', C.grey, C.lgrey], ['Select', '1.2 optimal wavelengths · 1.3 indices and WRI · 1.4 index selection · 1.5 texture and TTFI · 1.6 per camera → DSF', '33 training plots', C.g, C.lt],
    ['Explain', '1.7 plant parameters vs DI and DSF', 'all plots', C.blue, C.lblue], ['Early stage', '1.8 baseline analysis, pre-symptomatic curves, selection, earliest features', 'pre-symptomatic samples', C.purple, C.lpurple], ['Epidemic', '1.9 station weather vs disease progress', 'treatment groups', C.gold, C.lgold]];
  RM.forEach((r, i) => { const x = 0.45 + i * 2.53; circle(s, x + 0.82, 1.6, 0.7, String(i + 1), r[3], { fs: 18 }); N(s, x, 2.45, 2.33, 0.55, null, '**' + r[0] + '**', r[3], r[4], { fs: 15 }); N(s, x, 3.1, 2.33, 2.0, null, r[1], r[3], 'FFFFFF', { fs: 12 }); chip(s, x, 5.25, 2.33, 0.45, r[2], r[3], { fs: 11 }); if (i < 4) A(s, x + 2.35, 2.72, x + 2.51, 2.72); });
  lab(s, 0.45, 5.85, 12.43, 0.4, 'output used by Objectives 2 and 3: the disease-specific feature set (DSF) of each camera and task', { fontSize: 13 });

  s = slide('Optimal wavelengths: from 966 bands to 10–15', 'Objective 1', 'Ma et al. (2026); Tian et al. (2021); Mandal et al. (2023); Thenkabail et al. (2004)',
    'Each stage removes bands that carry no extra disease information; CARS picks the final optimal wavelengths (OW) on the training plots.');
  funnel(s, [['966 candidate bands', 'reflectance 483 + first derivative 483 (z-scored)'], ['Effective ranges', 'bands of pairs with R² > 0.5 in the NDSI and RSI maps (else top 5%)'], ['SHAP top 40%', 'random forest (500 trees), mean |SHAP| per band'], ['CARS', '50 iterations; PLS components by MCCV; lowest GroupKFold(3) RMSE'], ['OW: 10–15 bands', 'used unchanged by the models', C.lgold, C.gold]], 0.45, 1.65, 7.6, 3.6, 4.7, 0.13);
  N(s, 8.4, 1.65, 4.48, 1.4, 'NDSI and RSI maps', 'NDSI = (Rλ1 − Rλ2) / (Rλ1 + Rλ2); RSI = Rλ1 / Rλ2; R² with DI for every band pair', C.blue, C.lblue, { fs: 12 });
  N(s, 8.4, 3.2, 4.48, 1.35, 'Why SHAP before CARS', 'removes bands with no model contribution, so CARS starts from fewer collinear bands', C.blue, C.lblue, { fs: 12 });
  N(s, 8.4, 4.7, 4.48, 1.6, 'Stability', 'CARS can swap neighbouring bands; repeat runs and report how often each band is chosen', C.gold, C.lgold, { fs: 12 });

  s = slide('Spectral indices and the White Rust Index', 'Objective 1', 'Mahlein et al. (2013); Ma et al. (2026); Mandal et al. (2023); Zheng et al. (2018)',
    'The White Rust Index follows the disease-index form of Mahlein et al. (2013) and is chosen by two scores on the training plots.');
  N(s, 0.45, 1.65, 3.8, 1.25, 'Best NDSI', '(Rλ1 − Rλ2) / (Rλ1 + Rλ2), highest R² with DI', C.blue, C.lblue, { fs: 13 });
  N(s, 0.45, 3.05, 3.8, 1.25, 'Best RSI', 'Rλ1 / Rλ2, highest R² with DI', C.blue, C.lblue, { fs: 13 });
  N(s, 0.45, 4.45, 3.8, 1.25, 'MS two-band index', 'best normalised difference of the 5 multispectral bands', C.blue, C.lblue, { fs: 13 });
  T(s, 'White Rust Index (WRI)', 4.7, 1.6, 8.0, 0.4, { fontSize: 15, bold: true, color: C.g });
  chip(s, 4.7, 2.1, 1.4, 0.7, 'WRI', C.g, { fs: 20 }); lab(s, 6.1, 2.1, 0.5, 0.7, '=', { fontSize: 22, italic: false, color: C.dk });
  chip(s, 6.6, 2.1, 2.6, 0.7, 'NDSI(λ1, λ2)', C.blue, { fs: 16 }); lab(s, 9.2, 2.1, 0.5, 0.7, '+', { fontSize: 22, italic: false, color: C.dk });
  chip(s, 9.7, 2.1, 0.9, 0.7, 'w', C.gold, { fs: 18 }); lab(s, 10.6, 2.1, 0.5, 0.7, '×', { fontSize: 22, italic: false, color: C.dk }); chip(s, 11.1, 2.1, 1.3, 0.7, 'Rλ3', C.purple, { fs: 18 });
  hflow(s, [['Search grid', 'λ1, λ2 ≥ 50 nm apart (6-nm steps in effective ranges); λ3 all bands; w ∈ {−1, −0.5, 0, 0.5, 1}', C.grey, C.lgrey], ['Two scores', '|r| with DI and balanced accuracy of healthy vs diseased', C.gold, C.lgold], ['Choose', 'best formula; repeated with SWIR bands; top 10 tabulated', C.g, C.lt]], 4.7, 3.2, 8.18, 1.6, 0.3, { fs: 12 });
  T(s, 'Indices are always computed on reflectance (a ratio of z-scores has no physical meaning).', 4.7, 5.1, 8.18, 0.5, { fontSize: 13, italic: true, color: C.grey });

  s = slide('Redundancy filter: greedy |r| > 0.9 loop', 'Objective 1', 'Lin et al. (2024); Nitu et al. (2025); Ruan et al. (2022); Anderegg et al. (2019)',
    'Starting from the most relevant feature, every near-copy (|r| > 0.9) is removed, so ReliefF and mRMR rank only distinct features.');
  N(s, 0.45, 2.6, 2.4, 1.3, 'Candidates', '66 index-group features (incl. 12 continuum-removal parameters)', C.g, C.lt, { fs: 12 });
  A(s, 2.87, 3.25, 3.25, 3.25);
  N(s, 3.27, 2.6, 2.4, 1.3, 'Rank by relevance', '|r| with DI (Tasks B, C); JM distance (Task A)', C.blue, C.lblue, { fs: 12 });
  A(s, 5.69, 3.25, 6.05, 3.25);
  N(s, 6.07, 2.6, 2.2, 1.3, 'Keep the top', 'move it to the kept list', C.g, C.lt, { fs: 12 });
  A(s, 8.29, 3.25, 8.65, 3.25);
  N(s, 8.67, 2.6, 2.35, 1.3, 'Remove near-copies', 'Pearson or Spearman |r| > 0.9 with it', C.red, C.lred, { fs: 12 });
  A(s, 11.04, 3.25, 11.35, 3.25);
  D(s, 11.37, 2.5, 1.51, 1.5, 'any left?', C.gold, C.lgold, 12);
  VH(s, 12.12, 2.5, 12.12, 2.15, C.gold); Ln(s, 12.12, 2.15, 4.47, 2.15, C.gold); A(s, 4.47, 2.15, 4.47, 2.58, C.gold); lab(s, 7.2, 1.85, 1.2, 0.3, 'yes – repeat', { fontSize: 11 });
  A(s, 12.12, 4.02, 12.12, 4.6); lab(s, 12.15, 4.1, 0.6, 0.3, 'no', { fontSize: 11 });
  N(s, 9.2, 4.62, 3.68, 1.3, 'Non-redundant set', '→ ReliefF / RReliefF top 5 = VI (indices); → mRMR top 6 (texture)', C.g, C.lt, { fs: 12 });
  N(s, 0.45, 4.62, 8.4, 1.3, 'Why 0.9', 'no universal limit; > 0.9 = strong redundancy (Nitu 2025); r > 0.9 removed in a crop disease study (Lin 2024); |R| > 0.9 (Ruan 2022); 0.9 for change parameters (Anderegg 2019)', C.gold, C.lgold, { fs: 12 });

  s = slide('Texture: mRMR and the Tri-band Texture Fusion Index', 'Objective 1', 'Ma et al. (2026); Guo et al. (2021); Yuan et al. (2025); Haralick et al. (1973)',
    'Texture follows the canopy pattern of pustules; mRMR keeps six relevant and non-redundant texture features, fused into three TTFIs.');
  hflow(s, [['HS cube', 'PCA → 3 principal components', C.grey, C.lgrey], ['GLCM', '8 measures × 3 PCs = 24 features', C.blue, C.lblue], ['|r| > 0.9 filter', 'near-copies removed', C.red, C.lred], ['mRMR', 'max relevance to DI, min redundancy → top 6 (TF1–TF6)', C.g, C.lt]], 0.45, 1.7, 12.43, 1.4, 0.3, { fs: 12 });
  A(s, 11.3, 3.12, 11.3, 3.5);
  [['TTFI1', '(TF1 + TF2) / TF3'], ['TTFI2', 'TF1 × TF2 / TF3'], ['TTFI3', 'TF1 × (TF1 + TF2) / (TF2 + TF3)']].forEach((t, i) => { chip(s, 4.4 + i * 2.85, 3.55, 2.65, 0.5, t[0], C.gold, { fs: 14 }); N(s, 4.4 + i * 2.85, 4.1, 2.65, 0.9, null, t[1], C.gold, C.lgold, { fs: 13 }); });
  T(s, 'The same chain gives TTFI-MS (GLCM of the 5 multispectral bands) and TTFI-RGB (GLCM of R, G, B).', 0.45, 5.3, 12.43, 0.6, { fontSize: 13, italic: true, color: C.grey, align: 'center' });
  N(s, 0.45, 3.55, 3.6, 1.45, 'GLCM measures', 'mean, variance, homogeneity, contrast, dissimilarity, entropy, second moment, correlation', C.blue, 'FFFFFF', { fs: 11 });

  s = slide('Feature selection of each camera → disease-specific feature set', 'Objective 1', 'Ma et al. (2026); Mustafa et al. (2023); Lv et al. (2023); Tian et al. (2021)',
    'Each camera gets its own DSF before any fusion, so the few thermal and RGB features are not swamped by about 1000 hyperspectral features.');
  const LN = [['Hyperspectral', C.g, C.lt, ['bands → OW (SHAP-CARS)', 'indices → VI (filter, ReliefF)', 'texture → TF + TTFI (filter, mRMR)']], ['Multispectral', C.blue, C.lblue, ['spectral group → filter, ReliefF', 'texture → filter, mRMR, TTFI-MS']], ['RGB', C.gold, C.lgold, ['colour group → filter, ReliefF', 'texture → filter, mRMR, TTFI-RGB']], ['Thermal', C.red, C.lred, ['statistics + texture → filter, ReliefF', 'CTD, CTR, NRCT, Δ healthy always kept']]];
  LN.forEach((l, i) => {
    const y = 1.6 + i * 1.1; chip(s, 0.45, y, 1.9, 0.95, l[0], l[1], { fs: 14 });
    l[3].forEach((t, j) => N(s, 2.55 + j * 2.45, y, 2.3, 0.95, null, t, l[1], l[2], { fs: 11 }));
    A(s, 9.95, y + 0.47, 10.25, y + 0.47);
    N(s, 10.27, y, 1.3, 0.95, 'VIF < 10', 'pooled', C.grey, C.lgrey, { fs: 11 });
    A(s, 11.59, y + 0.47, 11.85, y + 0.47); chip(s, 11.87, y + 0.12, 1.01, 0.7, 'DSF', l[1], { fs: 14 });
  });
  T(s, 'Run once for each task (A, B, C) on the 33 training plots; the DSFs are joined only for the fused sensor sets of Objective 2.', 0.45, 5.98, 12.43, 0.4, { fontSize: 12, italic: true, color: C.grey, align: 'center' });

  s = slide('Physiological basis of the camera responses', 'Objective 1', 'Mishra et al. (2009); Calderón et al. (2013); Zarco-Tejada et al. (2018); Yu et al. (2025)',
    'Plant parameters explain why a camera feature responds: pigments for visible and red edge, water for SWIR and temperature, structure for texture.');
  N(s, 4.9, 1.6, 3.5, 1.05, 'White rust (DI)', 'leaf and subplot severity', C.red, C.lred, { fs: 14 });
  N(s, 0.6, 4.6, 4.1, 1.6, 'Plant parameters (11)', 'chlorophyll a, b, carotenoids, anthocyanin, protein, RWC, MSI, photosynthesis, transpiration, stomatal conductance, LAI', C.teal, C.lteal, { fs: 12 });
  N(s, 8.6, 4.6, 4.28, 1.6, 'Camera features (DSF)', 'OW, VI, TTFI of each camera; CTD, CTR, NRCT', C.blue, C.lblue, { fs: 12 });
  A(s, 5.6, 2.67, 3.2, 4.58); A(s, 7.7, 2.67, 10.4, 4.58); A(s, 4.72, 5.4, 8.58, 5.4);
  lab(s, 2.3, 3.2, 2.4, 0.6, '1.7.1 effect of infection (t-test, ANOVA by date)', { fontSize: 12 });
  lab(s, 8.8, 3.2, 2.6, 0.6, 'Objective 1 selection (DI → features)', { fontSize: 12 });
  lab(s, 5.0, 5.45, 3.3, 0.6, '1.7.2 correlation of parameters with features', { fontSize: 12 });

  s = slide('Pre-symptomatic stage: before–after × control–treatment', 'Objective 1', 'Stewart-Oaten et al. (1986); Vickers and Altman (2001); Lv et al. (2023); Tian et al. (2021)',
    'The baseline day removes each plot\'s own starting level and the healthy plots remove the date effect; what remains is the infection effect.');
  const gx = 2.2, gy = 2.0;
  chip(s, gx, gy - 0.5, 3.0, 0.42, 'Before: baseline DAI −1', C.grey, { fs: 13 }); chip(s, gx + 3.1, gy - 0.5, 3.0, 0.42, 'After: 2, 5, 8 DAI', C.purple, { fs: 13 });
  chip(s, 0.45, gy, 1.65, 1.4, 'Healthy plots', C.blue, { fs: 13 }); chip(s, 0.45, gy + 1.5, 1.65, 1.4, 'Later-infected', C.red, { fs: 13 });
  N(s, gx, gy, 3.0, 1.4, null, 'healthy, before', C.blue, C.lblue, { fs: 13 }); N(s, gx + 3.1, gy, 3.0, 1.4, null, 'healthy, after = date effect', C.blue, C.lblue, { fs: 13 });
  N(s, gx, gy + 1.5, 3.0, 1.4, null, 'inoculated, before = plot level', C.red, C.lred, { fs: 13 }); N(s, gx + 3.1, gy + 1.5, 3.0, 1.4, null, 'inoculated, after = plot + date + infection', C.red, C.lred, { fs: 13 });
  N(s, 8.7, 1.5, 4.18, 1.55, 'Balance test (DAI −1)', 'healthy vs inoculated before treatment (t-test, 90% CI)', C.grey, C.lgrey, { fs: 12 });
  N(s, 8.7, 3.2, 4.18, 1.6, 'ANCOVA (2, 5, 8 DAI)', 'x(date) = β0 + β1·group + β2·x(DAI −1) + variety + sowing date; β1 = infection effect', C.purple, C.lpurple, { fs: 12 });
  N(s, 8.7, 4.95, 4.18, 1.35, 'Earliest response', 'first date with a significant β1 per feature and camera', C.g, C.lt, { fs: 12 });

  s = slide('Station weather and disease progress: two levels', 'Objective 1', 'Chattopadhyay et al. (2011); Singh et al. (2024); Verma et al. (2023); Pandey et al. (2013)',
    'Station weather is the same for every plot on a date, so it explains why disease rose faster in some weeks or sowings – never plot-to-plot differences.');
  N(s, 0.45, 1.65, 2.6, 1.3, 'IARI station (daily)', 'Tmax, Tmin, RH I, RH II, rainfall, fog, sunshine – no microclimate data', C.grey, C.lgrey, { fs: 12 });
  A(s, 3.07, 2.05, 3.6, 2.05); A(s, 3.07, 2.65, 3.6, 4.35);
  N(s, 3.62, 1.55, 4.0, 1.3, 'Date level (1.9.2)', '7-day summaries before each scoring date, and the infection window 10–16 days before (latent period)', C.blue, C.lblue, { fs: 12 });
  N(s, 3.62, 3.75, 4.0, 1.3, 'Sowing-date level (1.9.3)', 'favourable days from sowing and within each crop stage of each sowing', C.gold, C.lgold, { fs: 12 });
  A(s, 7.64, 2.2, 8.15, 2.2); A(s, 7.64, 4.4, 8.15, 4.4);
  N(s, 8.17, 1.55, 4.71, 1.3, 'vs rate of disease increase', 'apparent infection rate of each treatment group; mixed model, one weather variable at a time', C.blue, 'FFFFFF', { fs: 12 });
  N(s, 8.17, 3.75, 4.71, 1.3, 'vs AUDPC and highest DI', 'of the 12 treatment groups; later sowings expected to be more severe', C.gold, 'FFFFFF', { fs: 12 });
  N(s, 0.45, 5.35, 12.43, 0.85, 'Disease progress (1.9.1)', 'AUDPC (trapezoid rule) · apparent infection rate r = [logit(x2) − logit(x1)] / (t2 − t1) · highest DI · crop age at first appearance', C.g, C.lt, { fs: 12 });
};
