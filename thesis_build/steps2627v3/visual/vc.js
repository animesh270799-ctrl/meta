// Visual deck, block C: Objectives 2 and 3, Parts S, L, K, N and closing.
const V = require('./vh.js');
const { pres, C, F, sec, T, BL, slide, N, D, A, Ln, HV, VH, lab, chip, circle, rect, hflow, vflow, funnel } = V;
module.exports = function () {
  let s;
  // ================================================================ Objective 2
  sec('Objective 2 – Detection and severity by data fusion');
  s = slide('Objective 2 – the 15 sensor sets', 'Objective 2', 'Maimaitijiang et al. (2020); Feng et al. (2022); Mahlein et al. (2019); Deng et al. (2024)',
    'Every camera alone and every combination is tested for Tasks A, B and C on the same plots, so the value of each camera and of fusion is measured directly.');
  const CC = { HS: C.g, MS: C.blue, RGB: C.gold, TIR: C.red };
  const ROWS = [['Single camera', [['S1', ['HS']], ['S2', ['MS']], ['S3', ['RGB']], ['S4', ['TIR']]]],
    ['Two cameras', [['S5', ['HS', 'MS']], ['S6', ['HS', 'RGB']], ['S7', ['HS', 'TIR']], ['S8', ['MS', 'RGB']], ['S9', ['MS', 'TIR']], ['S10', ['RGB', 'TIR']]]],
    ['Three cameras', [['S11', ['HS', 'MS', 'RGB']], ['S12', ['HS', 'MS', 'TIR']], ['S13', ['HS', 'RGB', 'TIR']], ['S14', ['MS', 'RGB', 'TIR']]]],
    ['All four', [['S15', ['HS', 'MS', 'RGB', 'TIR']]]]];
  ROWS.forEach((r, i) => {
    const y = 1.65 + i * 1.12; chip(s, 0.45, y, 2.0, 0.9, r[0], C.grey, { fs: 13 });
    r[1].forEach((st, j) => {
      const x = 2.7 + j * 1.7; s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.55, h: 0.9, fill: { color: 'FFFFFF' }, line: { color: '8A8A8A', width: 1 }, rectRadius: 0.05 });
      T(s, st[0], x, y + 0.03, 1.55, 0.35, { fontSize: 13, bold: true, align: 'center' });
      st[1].forEach((c, k) => chip(s, x + 0.08 + k * 0.36, y + 0.45, 0.33, 0.33, c === 'RGB' ? 'R' : c === 'TIR' ? 'T' : c[0], CC[c], { fs: 10 }));
    });
  });
  [['HS', 'hyperspectral'], ['MS', 'multispectral'], ['RGB', 'RGB'], ['TIR', 'thermal']].forEach((c, i) => { chip(s, 0.45 + i * 3.1, 6.05, 0.33, 0.33, c[0] === 'RGB' ? 'R' : c[0] === 'TIR' ? 'T' : c[0][0], CC[c[0]], { fs: 10 }); T(s, c[1], 0.85 + i * 3.1, 6.0, 2.5, 0.42, { fontSize: 12 }); });

  s = slide('Objective 2 – four fusion levels', 'Objective 2', 'Maimaitijiang et al. (2020); Ouhami et al. (2021); Feng et al. (2020); Samadzadegan et al. (2025)',
    'Fusion is done at subplot level: feature level (joined z-scores), intermediate level (DNN-F2) and decision level (voting, stacking); pixel-level fusion is not used.');
  const FL = [['Data level', 'raw images or bands joined', 'not used – severity is scored per subplot, pixel truth cannot be collected', C.grey, C.lgrey],
    ['Feature level', 'selected z-score features of the cameras joined in one table', 'ML models (SVM, RF, k-NN, PLS) and DNN-F1', C.g, C.lt],
    ['Intermediate level', 'each camera learns its own representation; joined inside the network', 'DNN-F2 (one sub-network per camera, concatenation)', C.blue, C.lblue],
    ['Decision level', 'one model per camera; only the predictions are joined', 'majority vote, soft vote, stacking', C.purple, C.lpurple]];
  FL.forEach((f, i) => {
    const x = 0.45 + i * 3.15; chip(s, x, 1.6, 2.95, 0.5, f[0], f[3], { fs: 15 });
    ['HS', 'MS', 'RGB', 'TIR'].forEach((c, k) => chip(s, x + 0.1 + k * 0.7, 2.3, 0.6, 0.42, c, CC[c], { fs: 10 }));
    A(s, x + 1.47, 2.75, x + 1.47, 3.05);
    N(s, x, 3.07, 2.95, 1.3, 'Where joined', f[1], f[3], f[4], { fs: 12 });
    A(s, x + 1.47, 4.4, x + 1.47, 4.7);
    N(s, x, 4.72, 2.95, 1.4, 'Used here', f[2], f[3], 'FFFFFF', { fs: 12 });
  });
  Ln(s, 0.55, 2.25, 3.3, 6.05, C.red, 2); Ln(s, 3.3, 2.25, 0.55, 6.05, C.red, 2);

  s = slide('Objective 2 – machine-learning pipeline', 'Objective 2', 'Tian et al. (2021); Lv et al. (2023); Mustafa et al. (2023); Shafiee et al. (2021)',
    'Selection and tuning use only the inner folds of the training plots; the refitted model predicts the 15 test plots once.');
  hflow(s, [['DSF of each camera', 'z-scores (Step D3)', C.gold, C.lgold], ['Join', 'cameras of the sensor set', C.g, C.lt], ['VIF < 10', 'remove new collinearity', C.g, C.lt], ['SFFS', '≤ 15 features, GroupKFold(3)', C.blue, C.lblue], ['Grid search', 'GroupKFold(3) by plot', C.blue, C.lblue], ['Refit', 'all 33 training plots', C.g, C.lt], ['Test once', '15 test plots', C.red, C.lred]], 0.45, 1.7, 12.43, 1.4, 0.22, { fs: 12 });
  [['SVM / SVR (RBF)', 'C, γ, ε grid; balanced class weights'], ['Random forest', '500 trees; max_features, min leaf'], ['k-NN', 'k = 3–11; uniform or distance weights'], ['PLS-DA / PLSR', '1–15 components; own scaling off']].forEach((m, i) => N(s, 0.45 + i * 3.15, 3.55, 2.95, 1.1, m[0], m[1], C.blue, 'FFFFFF', { fs: 12 }));
  N(s, 0.45, 4.95, 12.43, 1.2, 'SFFS (sequential floating forward selection)', 'start empty → add the feature that most improves the inner-fold score (macro-F1 or −RMSE) → after each addition try removing one feature if that improves the score → stop at 15 features → keep the best-scoring subset', C.g, C.lt, { fs: 13 });

  s = slide('Objective 2 – feature-fusion networks DNN-F1 and DNN-F2', 'Objective 2', 'Maimaitijiang et al. (2020); Deng et al. (2024); Ma et al. (2026)',
    'DNN-F1 joins all z-scored features at the input; DNN-F2 lets each camera learn its own block before joining them.');
  T(s, 'DNN-F1 (input level)', 0.45, 1.55, 5.6, 0.4, { fontSize: 15, bold: true, color: C.g });
  vflow(s, [['Input', 'joined z-scores of the sensor set', C.gold, C.lgold], ['Dense 64', 'batch normalisation, ReLU, dropout 0.3'], ['Dense 32', 'batch normalisation, ReLU, dropout 0.3'], ['Output', 'softmax (Tasks A, B) or linear (Task C)', C.red, C.lred]], 0.45, 2.05, 5.4, 4.2, 0.22, { fs: 12 });
  Ln(s, 6.35, 1.6, 6.35, 6.3, 'C9D3C2', 1);
  T(s, 'DNN-F2 (intermediate level)', 6.75, 1.55, 6.1, 0.4, { fontSize: 15, bold: true, color: C.blue });
  ['HS', 'MS', 'RGB', 'TIR'].forEach((c, k) => {
    const x = 6.75 + k * 1.55; chip(s, x, 2.05, 1.4, 0.5, c + ' z-scores', CC[c], { fs: 11 });
    A(s, x + 0.7, 2.57, x + 0.7, 2.85); N(s, x, 2.87, 1.4, 1.0, 'Dense 32', 'BN, ReLU, dropout', CC[c], 'FFFFFF', { fs: 11 });
    A(s, x + 0.7, 3.89, 9.8, 4.27);
  });
  N(s, 7.6, 4.3, 4.4, 0.6, null, '**Concatenation layer**', C.blue, C.lblue, { fs: 13 });
  A(s, 9.8, 4.92, 9.8, 5.12); N(s, 7.6, 5.14, 4.4, 0.5, null, 'Dense 32', C.blue, 'FFFFFF', { fs: 12 }); A(s, 9.8, 5.66, 9.8, 5.82); N(s, 7.6, 5.84, 4.4, 0.48, null, 'Output', C.red, C.lred, { fs: 12 });
  T(s, 'AdamW, early stopping on 11 validation plots', 6.75, 6.32, 6.1, 0.2, { fontSize: 10, italic: true, color: C.grey });

  s = slide('Objective 2 – decision-level fusion', 'Objective 2', 'Maimaitijiang et al. (2020); Ouhami et al. (2021); Feng et al. (2020); Fei et al. (2023)',
    'Each camera keeps its own model, so a missing or noisy camera affects only its own vote; stacking learns how much to trust each camera.');
  ['HS', 'MS', 'RGB', 'TIR'].forEach((c, k) => {
    const y = 1.65 + k * 1.15; chip(s, 0.45, y, 1.5, 0.9, c, CC[c], { fs: 14 }); A(s, 1.97, y + 0.45, 2.3, y + 0.45);
    N(s, 2.32, y, 2.4, 0.9, 'camera model', 'best ML of Step 2.4 on its DSF', CC[c], 'FFFFFF', { fs: 11 }); A(s, 4.74, y + 0.45, 5.15, 3.85);
  });
  N(s, 5.17, 3.2, 2.5, 1.3, 'Out-of-fold predictions', 'GroupKFold(3): no sample predicted by a model that saw its plot', C.gold, C.lgold, { fs: 12 });
  A(s, 7.69, 3.6, 8.2, 2.1); A(s, 7.69, 3.85, 8.2, 3.85); A(s, 7.69, 4.1, 8.2, 5.6);
  N(s, 8.22, 1.6, 2.6, 1.05, 'Majority vote', 'class of most cameras (Tasks A, B)', C.purple, C.lpurple, { fs: 12 });
  N(s, 8.22, 3.3, 2.6, 1.1, 'Soft vote', 'mean probability or mean DI', C.purple, C.lpurple, { fs: 12 });
  N(s, 8.22, 5.05, 2.6, 1.15, 'Stacking', 'logistic (A, B) or ridge (C) second-level model', C.purple, C.lpurple, { fs: 12 });
  [2.12, 3.85, 5.62].forEach(y => A(s, 10.84, y, 11.3, 3.85));
  N(s, 11.32, 3.1, 1.56, 1.5, 'Fused prediction', 'test once', C.red, C.lred, { fs: 12 });

  s = slide('Objective 2 – pseudo-image networks: DT-EDNet', 'Objective 2', 'Ma et al. (2026); Albattah et al. (2022); Zhang et al. (2019b)',
    'The selected features are arranged as a small image so that the network of the core paper and three CNN baselines can be compared with identical settings.');
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) { const k = r * 4 + c, col = k < 7 ? C.g : k < 11 ? C.gold : k < 14 ? C.red : 'FFFFFF'; rect(s, 0.6 + c * 0.42, 1.95 + r * 0.42, 0.4, 0.4, col, '595959'); }
  T(s, 'k × k pseudo-image of the z-scores (OW, VI, texture, other cameras; empty cells 0)', 0.45, 3.75, 2.1, 1.0, { fontSize: 10, italic: true, color: C.grey, align: 'center' });
  A(s, 2.4, 2.8, 2.75, 2.8);
  const NET = [['3 × 3 conv embedding', '128 channels'], ['Squeeze-and-excitation', 'channel weights'], ['Kernel transformer + CBAM', '1 block'], ['Token transformers', '4 blocks, 4 heads'], ['Class token', 'LayerNorm + linear head']];
  NET.forEach((n, i) => { const x = 2.77 + i * 2.05; N(s, x, 2.15, 1.85, 1.3, n[0], n[1], C.blue, C.lblue, { fs: 12 }); if (i < 4) A(s, x + 1.87, 2.8, x + 2.03, 2.8); });
  N(s, 2.77, 3.95, 4.5, 1.15, 'Comparison networks (same input and settings)', 'EfficientNet-B0 · ResNet18 · ConvNeXt V2-Atto', C.purple, C.lpurple, { fs: 12 });
  N(s, 7.5, 3.95, 5.38, 1.15, 'Training', 'AdamW 6 × 10⁻⁴, cosine to 10⁻⁶, 300 epochs, batch 32, label smoothing 0.01, early stopping (patience 60) on 11 validation plots', C.gold, C.lgold, { fs: 11 });
  N(s, 2.77, 5.3, 10.11, 0.95, 'Ablation of DT-EDNet', 'without SE · without the dual transformer group · without both; configurations OW, VI, TF, OW + VI, OW + TTFI, OW + VI + TTFI and the 15 sensor-set DSFs', C.g, C.lt, { fs: 12 });

  s = slide('Objective 2 – test metrics', 'Objective 2', 'Mandal et al. (2023); Cohen (1968); Brodersen et al. (2010); Efron and Tibshirani (1993)',
    'Each task has its own metrics, and every metric gets a 95% interval from resampling whole test plots.');
  [['Task A – healthy vs diseased', ['overall accuracy, Cohen\'s kappa', 'balanced accuracy, macro-F1', 'sensitivity, specificity, AUC'], C.g, C.lt], ['Task B – DI class', ['overall accuracy, macro-F1, per-class F1', 'within-one-class accuracy', 'quadratic weighted kappa'], C.blue, C.lblue], ['Task C – DI (%)', ['R², RMSE', 'RPD', 'observed vs predicted plot'], C.purple, C.lpurple]].forEach((t, i) => {
    const x = 0.45 + i * 4.2; chip(s, x, 1.65, 3.95, 0.55, t[0], t[2], { fs: 14 }); t[1].forEach((m, j) => N(s, x, 2.35 + j * 0.9, 3.95, 0.75, null, m, t[2], t[3], { fs: 13 }));
  });
  N(s, 0.45, 5.15, 12.43, 1.05, '95% confidence intervals', '2000 bootstrap resamples of the 15 test plots (whole plots, all their subplots and dates) for every metric and every difference between models', C.gold, C.lgold, { fs: 13 });

  s = slide('Objective 2 – calendar and crop baseline', 'Objective 2', 'Zhang et al. (2014a); Meyer et al. (2018); Roberts et al. (2017)',
    'Because severity rises with days after inoculation and differs by variety and sowing date, the cameras are credited only with what they add to these covariates.');
  N(s, 0.45, 1.75, 3.6, 1.55, 'M0 – calendar and crop', 'random forest on DAI, variety, sowing date, growth stage (no sensors, no weather)', C.grey, C.lgrey, { fs: 12 });
  N(s, 0.45, 3.45, 3.6, 1.4, 'M1 – sensors', 'best sensor model of the task (fixed features and settings)', C.blue, C.lblue, { fs: 12 });
  N(s, 0.45, 5.0, 3.6, 1.3, 'M2 – sensors + covariates', 'same model type; SFFS and tuning repeated', C.g, C.lt, { fs: 12 });
  A(s, 4.07, 2.5, 4.7, 3.3); A(s, 4.07, 4.15, 4.7, 3.6); A(s, 4.07, 4.3, 4.7, 4.9); A(s, 4.07, 5.6, 4.7, 5.1);
  N(s, 4.72, 2.75, 3.0, 1.3, 'ΔS = M1 − M0', 'what the cameras add to the calendar and crop', C.red, C.lred, { fs: 13 });
  N(s, 4.72, 4.45, 3.0, 1.3, 'ΔC = M2 − M1', 'what the covariates add to the cameras', C.red, C.lred, { fs: 13 });
  N(s, 8.1, 1.75, 4.78, 1.4, 'Same samples', 'inoculated subplots of the training and test plots; 95% intervals by plot bootstrap', C.gold, C.lgold, { fs: 12 });
  N(s, 8.1, 3.3, 4.78, 1.4, 'Within-date metrics', 'on one date DAI and stage are fixed, so only the sensors can rank the subplots', C.gold, C.lgold, { fs: 12 });
  N(s, 8.1, 4.85, 4.78, 1.4, 'Leave-one-date-out', 'refit M0 and M1 without one date; predict that date on the test plots', C.gold, C.lgold, { fs: 12 });

  s = slide('Objective 2 – comparison, interpretation and maps', 'Objective 2', 'Ma et al. (2026); Feng et al. (2022); Deng et al. (2024); Liu et al. (2024)',
    'The best camera or fusion is chosen from the test metrics, and ablation and SHAP show why it works; maps show where white rust is predicted.');
  N(s, 4.7, 3.0, 3.9, 1.3, 'Test results', 'every model × 15 sensor sets × 3 tasks', C.red, C.lred, { fs: 14 });
  [['Ranking', 'all results per task; best camera and best fusion', 0.45, 1.6], ['Fusion gain', 'fused set − best single camera in it', 9.0, 1.6], ['Drop-one-camera ablation', 'S15 without each camera in turn', 0.45, 4.85], ['SHAP of the best models', 'which features drive the predictions', 9.0, 4.85], ['Results by stratum', 'variety, sowing date, stage, date', 0.45, 3.22], ['Maps', 'predicted DI class and DI per subplot; error maps; farmers\' fields', 9.0, 3.22]].forEach(b => {
    N(s, b[2], b[3], 3.88, 1.2, b[0], b[1], C.g, C.lt, { fs: 12 }); const cx = b[2] + 1.94, cy = b[3] + 0.6; A(s, b[2] < 5 ? 4.68 : 8.62, 3.65, b[2] < 5 ? b[2] + 3.9 : b[2] - 0.02, cy);
  });

  // ================================================================ Objective 3
  sec('Objective 3 – Pre-symptomatic prediction');
  s = slide('Objective 3 – timing and labels before symptoms', 'Objective 3', 'Tian et al. (2021); Lv et al. (2023); Pandey et al. (2013); Chou et al. (2000)',
    'The label of a symptomless subplot on 2, 5 and 8 DAI comes from its later status: pustules after the latent period make it later-infected.');
  const XD = d => 1.0 + 11.4 * (d + 2) / 22;
  Ln(s, XD(-2), 3.4, XD(20), 3.4, C.dk, 2);
  for (let d = -1; d <= 19; d++) { Ln(s, XD(d), 3.33, XD(d), 3.47, C.dk, 1); if ([-1, 0, 2, 5, 8, 12, 19].includes(d)) T(s, String(d), XD(d) - 0.25, 3.5, 0.5, 0.3, { fontSize: 11, align: 'center' }); }
  T(s, 'days after inoculation (DAI)', XD(7), 3.82, 4.0, 0.3, { fontSize: 11, italic: true, color: C.grey });
  rect(s, XD(9), 2.2, XD(12) - XD(9), 1.1, 'F9E7E7', C.red, { dash: true }); T(s, 'latent period 9–12 days', XD(8.6), 1.85, 2.2, 0.32, { fontSize: 11, color: C.red });
  chip(s, XD(-1) - 0.45, 2.55, 0.9, 0.6, 'baseline', C.grey, { fs: 11 }); s.addShape(pres.shapes.STAR_5_POINT, { x: XD(0) - 0.2, y: 2.65, w: 0.4, h: 0.4, fill: { color: C.red }, line: { color: C.red } });
  [2, 5, 8].forEach(d => chip(s, XD(d) - 0.42, 2.55, 0.84, 0.6, 'flight ' + d, 'E67E22', { fs: 11 }));
  [12, 19].forEach(d => chip(s, XD(d) - 0.48, 2.55, 0.96, 0.6, 'pustules?', C.blue, { fs: 11 }));
  T(s, 'no visible symptoms – both leaf surfaces checked; confirmation leaves', XD(1.2), 1.85, 3.3, 0.32, { fontSize: 11, color: 'E67E22' });
  Ln(s, XD(12), 4.25, XD(12), 4.6, C.purple, 1.5); Ln(s, XD(12), 4.6, XD(5), 4.6, C.purple, 1.5); A(s, XD(5), 4.6, XD(5), 4.95, C.purple);
  T(s, 'label assigned backwards from the later status', XD(5.6), 4.25, 4.2, 0.32, { fontSize: 12, bold: true, color: C.purple });
  chip(s, XD(1), 5.0, 2.3, 0.55, 'later-infected (inoculated)', C.red, { fs: 12 }); chip(s, XD(1) + 2.5, 5.0, 2.3, 0.55, 'healthy (non-inoculated)', C.blue, { fs: 12 }); chip(s, XD(1) + 5.0, 5.0, 1.9, 0.55, 'others: not used', C.grey, { fs: 12 });

  s = slide('Step 3.2 – two baseline corrections, each z-scored once', 'Objective 3', 'Lv et al. (2023); Stewart-Oaten et al. (1986); Vickers and Altman (2001); Bijlwan et al. (2025)',
    'Version 1 removes date and variety effects with the healthy plots, version 2 removes plot effects with each subplot\'s own baseline; the better one is kept.');
  N(s, 0.45, 2.85, 2.3, 1.5, 'Inputs', 'unscaled features on DAI −1 and 2, 5, 8 DAI; groups of Step 3.1', C.g, C.lt, { fs: 12 });
  A(s, 2.77, 3.3, 3.2, 2.35); A(s, 2.77, 3.9, 3.2, 4.95);
  N(s, 3.22, 1.6, 4.0, 1.6, 'Version 1 – healthy baseline', 'k(λ) = healthy mean on DAI −1 / healthy mean of the date (per variety, 8 healthy training plots); R* = R × k; indices recomputed; thermal and texture aligned by difference', C.blue, C.lblue, { fs: 11 });
  N(s, 3.22, 4.2, 4.0, 1.5, 'Version 2 – own baseline', 'Δx = x(date) − x(same subplot, DAI −1); no constants from other plots', C.purple, C.lpurple, { fs: 12 });
  A(s, 7.24, 2.4, 7.7, 2.4); A(s, 7.24, 4.95, 7.7, 4.95);
  N(s, 7.72, 1.75, 2.4, 1.3, 'z-score once', 'mean, SD of the pre-symptomatic training samples', C.gold, C.lgold, { fs: 12 });
  N(s, 7.72, 4.3, 2.4, 1.3, 'z-score once', 'mean, SD of the pre-symptomatic training samples', C.gold, C.lgold, { fs: 12 });
  A(s, 10.14, 2.4, 10.55, 3.45); A(s, 10.14, 4.95, 10.55, 3.95);
  N(s, 10.57, 2.75, 2.31, 1.9, 'Selection and models', 'Steps 1.8.2, 3.3, 3.4 on both versions; the better version on the inner folds is kept', C.g, C.lt, { fs: 12 });
  T(s, 'Test samples: corrected with the training ratios and their own DAI −1 values, then z-scored with the stored constants.', 0.45, 5.9, 12.43, 0.45, { fontSize: 12, italic: true, color: C.grey, align: 'center' });

  s = slide('Objective 3 – from features to the earliest detection day', 'Objective 3', 'Tian et al. (2021); Mahlein et al. (2019); Gold et al. (2020); Zarco-Tejada et al. (2018)',
    'The earliest detection day is the first DAI on which the predicted scores of later-infected and healthy test subplots differ significantly.');
  hflow(s, [['Pre-symptomatic DSF', 'per camera (1.8.2), training samples', C.gold, C.lgold], ['15 sensor sets', 'joined; VIF < 10; SFFS ≤ 10', C.g, C.lt], ['Models', 'SVM, RF, k-NN, PLS-DA with SFFS (binary)', C.blue, C.lblue], ['Test per date', '2, 5, 8 DAI: sensitivity, specificity, AUC', C.red, C.lred], ['Earliest day', 't-test of predicted scores, p < 0.05', C.purple, C.lpurple], ['Risk maps', 'probability of later infection per subplot', C.g, C.lt]], 0.45, 1.75, 12.43, 1.75, 0.22, { fs: 12 });
  N(s, 0.45, 4.0, 6.0, 1.9, 'Calendar and crop check', 'M0 with DAI, variety, sowing date and stage on the same samples should stay near AUC 0.5 (healthy and inoculated plots share them by design); ΔS = M1 − M0 with a plot-bootstrap interval', C.gold, C.lgold, { fs: 12 });
  N(s, 6.88, 4.0, 6.0, 1.9, 'Why no deep learning here', 'at most 396 training samples are too few for DNN-F1, DNN-F2 or pseudo-image networks; classical ML models only', C.grey, C.lgrey, { fs: 12 });

  // ================================================================ Parts S, L, K, N
  sec('Parts S, L, K and N');
  s = slide('Part S – plot-level staghead severity', 'Part S', 'Ram and Awasthi (2018); Chattopadhyay et al. (2011); Moshou et al. (2005); Huang et al. (2020)',
    'Stagheads are a separate, systemic symptom: severity is counted per plot and modelled with inflorescence features, checked against leaf severity.');
  hflow(s, [['S1 Count', 'staghead severity (%) = staghead racemes / total racemes × 100, 20 tagged plants', C.teal, C.lteal], ['S2 Labels', 'one plot-date: presence and severity', C.teal, C.lteal], ['S3 Features', 'staghead pixel fraction (SAM class); RGB colour and texture; HS indices', C.blue, C.lblue], ['S4 Selection', '|r| > 0.9, ReliefF, mRMR, VIF < 10', C.g, C.lt]], 0.45, 1.7, 12.43, 1.6, 0.3, { fs: 12 });
  A(s, 11.3, 3.32, 11.3, 3.65);
  hflow(s, [['S7 Weather and maps', 'staghead-favourable days (station) vs increase; maps', C.gold, C.lgold], ['S6 Evaluation', 'test plots; calendar and crop baseline; not just leaf severity', C.red, C.lred], ['S5 Models', 'RF, SVM/SVR, k-NN, PLS with SFFS; fusion', C.blue, C.lblue]], 4.0, 3.7, 8.88, 1.6, 0.3, { fs: 12 });
  T(s, 'From flowering (BBCH 60) to one week before maturity; incidence is not recorded.', 0.45, 5.6, 12.43, 0.5, { fontSize: 13, italic: true, color: C.grey, align: 'center' });

  s = slide('Part L – leaf-level analysis with the ASD spectra', 'Part L', 'Tian et al. (2021); Mandal et al. (2023); Chen et al. (2023); Shukla et al. (2023)',
    'The leaf analysis repeats the three objectives with single graded leaves, using the same split, the same selection and one z-score at the end of L4.');
  hflow(s, [['L1 Leaf table', '2 readings averaged; checks; splice step', C.purple, C.lpurple], ['L2 Same split', 'leaves follow their plot', C.purple, C.lpurple], ['L3 Pre-processing', 'SG (11, 2), 400–2400 nm, derivative, 5-nm bands', C.purple, C.lpurple], ['L4 Features + z-score', 'indices, red edge, continuum removal; z-score once', C.gold, C.lgold], ['L5 Objective 1', 'curves, OW, WRI, VI, VIF → leaf DSF, JM, PCA', C.g, C.lt]], 0.45, 1.7, 12.43, 1.6, 0.25, { fs: 12 });
  A(s, 11.6, 3.32, 11.6, 3.65);
  hflow(s, [['L9 Pre-symptomatic leaves', 'two groups; Step 3.2 corrections', C.purple, C.lpurple], ['L8 Calendar baseline', 'with leaf position; ΔS, ΔC', C.gold, C.lgold], ['L7 Test metrics', '2340 test leaves', C.red, C.lred], ['L6 Leaf models', 'ML, DNN-F1, pseudo-image networks', C.blue, C.lblue]], 2.9, 3.7, 9.98, 1.6, 0.25, { fs: 12 });
  T(s, '7488 leaves (5148 training, 2340 test) of the centre plant of every subplot on 13 dates; grades 0–9 of each leaf.', 0.45, 5.6, 12.43, 0.5, { fontSize: 13, italic: true, color: C.grey, align: 'center' });

  s = slide('Part K – link between leaf and canopy', 'Part K', 'Bohnenkamp et al. (2019); Zheng et al. (2018); Martínez-Martínez et al. (2018); Cross et al. (2024)',
    'Leaf and canopy are compared on the same subplot and date; a leaf model is tested on canopy spectra only after resampling to the camera bands.');
  N(s, 0.45, 1.75, 2.8, 1.5, 'ASD leaf spectra', '3 leaves of the centre plant → plant mean (K1)', C.purple, C.lpurple, { fs: 12 });
  N(s, 0.45, 4.35, 2.8, 1.5, 'UAV subplot spectra', 'mean of crop pixels (B13), same date', C.blue, C.lblue, { fs: 12 });
  A(s, 3.27, 2.5, 3.75, 2.5);
  N(s, 3.77, 1.75, 2.6, 1.5, 'K3 Resample', 'to the 483 Headwall and 5 MicaSense bands (spectral response)', C.purple, 'FFFFFF', { fs: 12 });
  N(s, 3.77, 4.35, 2.6, 1.5, 'K2 Label agreement', 'centre-plant DI vs subplot DI (5 plants)', C.grey, C.lgrey, { fs: 12 });
  A(s, 3.27, 5.1, 3.75, 5.1);
  A(s, 6.39, 2.5, 6.9, 2.0); A(s, 6.39, 2.5, 6.9, 3.25); A(s, 6.39, 2.7, 6.9, 4.5); A(s, 6.39, 2.9, 6.9, 5.75);
  [['K4 Band-wise agreement', 'r of leaf vs canopy reflectance within each date; % difference; r with DI'], ['K5 Feature overlap', 'leaf vs canopy OW, indices, WRI bands (± 10 nm)'], ['K6 Leaf indices on canopy', 'leaf NDSI, RSI, WRI computed on UAV spectra vs DI'], ['K7 Frozen leaf model', 'leaf model on resampled bands applied to test-plot UAV spectra']].forEach((k, i) => N(s, 6.92, 1.55 + i * 1.22, 3.6, 1.05, k[0], k[1], C.g, C.lt, { fs: 11 }));
  [2.07, 3.29, 4.51, 5.73].forEach(y => A(s, 10.54, y, 10.95, 3.9));
  N(s, 10.97, 3.0, 1.91, 1.8, 'Robust features', 'kept, weakened or changed from leaf to canopy', C.gold, C.lgold, { fs: 12 });

  s = slide('Part N – glasshouse design', 'Part N', 'Mishra et al. (2009); Veys et al. (2019); Baranowski et al. (2015)',
    'Moisture can be maintained in the glasshouse so that the disease is induced; one plant per pot makes each sample a single plant.');
  s.addImage({ path: '/home/user/meta/thesis_build/meth2627v3/fig/g19_pot_layout.png', x: 0.45, y: 1.6, w: 8.6, h: 3.6, sizing: { type: 'contain', w: 8.6, h: 3.6 } });
  [['Treatments', 'D1–D4 at 10-day intervals × PM 26, Pusa Vijay, PM 37'], ['Pots', '36 inoculated (R1–R3) + 12 healthy, one plant each'], ['Inoculation', '4 Jan 2027 (50, 40, 30, 20 DAS): 10-µL droplets, 1.5 × 10⁵ mL⁻¹, adaxial surface'], ['Conditions', 'polythene 3 days; RH 80–90%; about 19 °C']].forEach((r, i) => N(s, 9.3, 1.6 + i * 1.18, 3.58, 1.05, r[0], r[1], C.gold, C.lgold, { fs: 11 }));
  hflow(s, [['−1', 'baseline'], ['2, 5, 8 DAI', 'pre-symptomatic'], ['12, 19, 26 DAI', 'post-symptomatic'], ['33, 40, 47 DAI', 'post-symptomatic']], 0.45, 5.35, 8.6, 0.95, 0.25, { fs: 12 });

  s = slide('Part N – glasshouse workflow (plant level)', 'Part N', 'Veys et al. (2019); Mahlein et al. (2019); Maimaitijiang et al. (2017); Zhang et al. (2024)',
    'The plant-level chain mirrors the field: calibrate, mask the plant, average its pixels, z-score once, then answer the three objectives.');
  chip(s, 0.45, 1.6, 1.6, 1.2, 'Data collection', C.gold, { fs: 13 });
  hflow(s, [['N1–N2', 'pots, layout; droplet inoculation, cover'], ['N3', 'dates and order of work'], ['N4', 'RGB, MX, thermal, HS images from 1.0 m'], ['N5', 'all leaves graded → plant DI'], ['N6', 'ASD leaves (leaf level)'], ['N7', 'physiology (4 dates)']], 2.2, 1.6, 10.68, 1.2, 0.18, { fs: 11 });
  chip(s, 0.45, 3.15, 1.6, 1.2, 'Processing', C.blue, { fs: 13 });
  hflow(s, [['N8', 'calibration (panel, dark scan)', C.blue, C.lblue], ['N9', 'co-registration with 4 markers', C.blue, C.lblue], ['N10', 'OSAVI + Otsu mask; holes filled', C.blue, C.lblue], ['N11', 'crop-mask means per plant', C.blue, C.lblue], ['N12', 'split by pot; z-score once', C.gold, C.lgold]], 2.2, 3.15, 10.68, 1.2, 0.18, { fs: 11 });
  chip(s, 0.45, 4.7, 1.6, 1.2, 'Objectives', C.g, { fs: 13 });
  hflow(s, [['N13', 'Objective 1: curves, selection'], ['N14', 'Objective 2: 15 sensor sets, fusion'], ['N15', 'Objective 3: pre-symptomatic'], ['N16', 'physiology estimation'], ['N17', 'plant vs field comparison', C.purple, C.lpurple]], 2.2, 4.7, 10.68, 1.2, 0.18, { fs: 11 });
  A(s, 7.5, 2.82, 7.5, 3.13); A(s, 7.5, 4.37, 7.5, 4.68);
  T(s, 'Test pots: 13–24 (R3) + healthy 4, 5, 8; GroupKFold(3) by pot; no deep networks (198 training plant-dates).', 0.45, 6.02, 12.43, 0.4, { fontSize: 12, italic: true, color: C.grey, align: 'center' });

  s = slide('Comparing the three levels', 'Parts K, N', 'Bohnenkamp et al. (2019); Abdulridha et al. (2019); Zhang et al. (2024); Cross et al. (2024)',
    'Features and sensors that work at leaf, plant and canopy level are robust white rust signals; differences show what field conditions change.');
  [['Leaf (ASD)', 'Part L', C.purple, C.lpurple], ['Plant (glasshouse)', 'Part N', C.gold, C.lgold], ['Canopy (UAV)', 'Parts B–D, Obj. 1–3', C.blue, C.lblue]].forEach((l, i) => { const x = 0.6 + i * 4.2; circle(s, x + 1.0, 1.6, 1.85, l[0], l[2], { fill: l[3], tc: l[2], fs: 14 }); T(s, l[1], x, 3.5, 3.85, 0.35, { fontSize: 12, italic: true, align: 'center', color: C.grey }); A(s, x + 1.92, 3.85, 6.67, 4.2); });
  [['Selected features', 'overlap within ± 10 nm (K5, N17)'], ['Best sensor and fusion', 'per task at each level'], ['Earliest detection day', 'L9 vs N15 vs 3.5'], ['Physiology vs DI', 'glasshouse vs field (1.7)']].forEach((c, i) => N(s, 0.45 + i * 3.15, 4.25, 2.95, 1.55, c[0], c[1], C.g, C.lt, { fs: 12 }));
  T(s, 'Compared, not pooled: each level is modelled on its own data (scale-dependent spectra; Bohnenkamp et al., 2019).', 0.45, 5.95, 12.43, 0.4, { fontSize: 12, italic: true, color: C.grey, align: 'center' });

  // ================================================================ closing
  sec('Outcomes and work plan');
  s = slide('Expected outcomes', 'Outcomes', 'Ma et al. (2026); Feng et al. (2022); Zarco-Tejada et al. (2018); Zheng et al. (2018)',
    'The three objectives deliver features, the best sensor or fusion, and early warning – each usable at larger scale.');
  [['1', 'Characterise', 'sensitive spectral ranges, signatures, White Rust Index and DSF of each camera, across stages and severity, in glasshouse and field', 'large-scale monitoring; satellite band simulation', C.g, C.lt],
   ['2', 'Detect and grade', 'the best sensor or sensor fusion and model for detection and severity throughout the crop stages', 'choice of sensor for field surveys', C.blue, C.lblue],
   ['3', 'Predict early', 'pre-symptomatic detection and its earliest day; risk maps', 'timely preventive sprays', C.purple, C.lpurple]].forEach((o, i) => {
    const y = 1.65 + i * 1.55; circle(s, 0.45, y + 0.15, 0.95, o[0], o[4], { fs: 22 }); chip(s, 1.6, y + 0.27, 2.0, 0.7, o[1], o[4], { fs: 15 });
    A(s, 3.62, y + 0.62, 3.95, y + 0.62); N(s, 3.97, y, 5.5, 1.25, null, o[2], o[4], o[5], { fs: 13 }); A(s, 9.49, y + 0.62, 9.85, y + 0.62); N(s, 9.87, y, 3.01, 1.25, 'Use', o[3], C.gold, C.lgold, { fs: 12 });
  });

  s = slide('Six-month analysis plan', 'Outcomes', '', 'Processing and features first, then the objectives in order; the leaf and plant analyses run beside the canopy analysis.');
  const WX = m => 3.6 + (m - 1) * 1.55;
  for (let m = 1; m <= 6; m++) { chip(s, WX(m), 1.15, 1.45, 0.4, 'Month ' + m, C.g, { fs: 12 }); Ln(s, WX(m), 1.6, WX(m), 6.35, 'D0D8CA', 0.75); }
  const GT = [['Parts A–B processing; leaf table (L1); confirmation leaves', 1, 1, C.grey], ['Parts C–D: features, split, z-score once; Activity 1.1; 1.8.0; L3–L5.1', 2, 2, C.gold], ['Activities 1.2–1.9; L5.2–L5.7; physiology', 3, 3, C.g], ['Objective 2: ML and DNN-F1, 15 sensor sets; L6', 4, 4, C.blue], ['DT-EDNet and comparison networks; baseline; maps; L7–L8; Part K', 5, 5, C.blue], ['Objective 3; L9; farmers\' field test; Part N; Part S; writing', 6, 6, C.purple], ['Glasshouse data collection (Jan–Feb 2027)', 1, 2, C.gold]];
  GT.forEach((g, i) => { const y = 1.75 + i * 0.66; T(s, g[0], 0.45, y, 3.1, 0.58, { fontSize: 11, valign: 'middle' }); chip(s, WX(g[1]) + 0.04, y + 0.06, (g[2] - g[1] + 1) * 1.55 - 0.18, 0.46, '', g[3]); });

  s = pres.addSlide({ masterName: 'TITLE', sectionTitle: 'Outcomes and work plan' });
  s.addText('Thank you', { placeholder: 'title' });
  s.addText([{ text: 'Visual guide to the methodology 2026-27 (version 3)', options: { bold: true, breakLine: true } }, { text: 'Detailed steps: full methodology, steps-and-sub-steps file, Excel tracker and the 78-slide detailed presentation', options: {} }], { placeholder: 'body' });
};
