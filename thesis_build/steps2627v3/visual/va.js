// Visual deck, block A: introduction and data collection.
const V = require('./vh.js');
const { pres, C, F, sec, T, BL, slide, N, D, A, Ln, HV, VH, lab, chip, circle, rect, hflow, vflow, tb } = V;
module.exports = function () {
  let s;
  // ---------------------------------------------------------------- title
  sec('Introduction');
  s = pres.addSlide({ masterName: 'TITLE', sectionTitle: 'Introduction' });
  s.addText('AI-based Multimodal UAV Sensing of White Rust in Indian Mustard', { placeholder: 'title' });
  s.addText([{ text: 'Visual guide to the complete methodology, season 2026-27 (version 3)', options: { bold: true, breakLine: true } }, { text: 'flow charts and diagrams of every part – from data collection to the three objectives', options: { breakLine: true } }, { text: ' ', options: { breakLine: true } },
    { text: 'Animesh Panda · Ph.D. (Agricultural Physics) · ICAR-Indian Agricultural Research Institute, New Delhi', options: {} }], { placeholder: 'body' });

  // ---------------------------------------------------------------- problem → approach
  s = slide('From the problem to the approach', 'Introduction', 'Saharan et al. (2014); Mishra et al. (2009); Bock et al. (2010); Mahlein (2016)',
    'Each camera records a different change of the infected plant, so cameras combined with AI can assess white rust faster, objectively and earlier than visual scoring.');
  hflow(s, [['White rust', '~~Albugo candida~~: white pustules on leaves, stagheads; large yield losses in India'.replace(/~~/g, ''), C.red, C.lred],
    ['Present assessment', 'visual scoring: slow, subjective, only after pustules appear', C.red, C.lred],
    ['Plant changes', 'pigments, water, leaf structure, transpiration change in infected tissue', C.gold, C.lgold],
    ['Multimodal sensing + AI', 'UAV hyperspectral, multispectral, RGB, thermal + ASD leaf spectra; machine and deep learning', C.blue, C.lblue],
    ['Three objectives', 'characterise · detect and grade severity · predict before symptoms', C.g, C.lt]], 0.45, 1.75, 12.43, 2.0, 0.32, { fs: 14 });
  [['fast', 'whole field in one flight'], ['objective', 'the same measurement on every date'], ['early', 'changes before visible pustules']].forEach((r, i) => {
    const x = 2.1 + i * 3.25; circle(s, x, 4.35, 0.9, String(i + 1), C.g, { fs: 18 });
    N(s, x + 1.0, 4.35, 2.05, 0.9, r[0], r[1], C.g, C.lt, { fs: 13 });
  });
  lab(s, 0.45, 5.55, 12.43, 0.6, 'What the approach must give: fast, objective and early assessment of white rust in mustard fields', { fontSize: 15 });

  // ---------------------------------------------------------------- plant response → camera → feature
  s = slide('Plant response → camera → feature', 'Introduction', 'Mahlein (2016); Feng et al. (2022); Liu et al. (2024); Calderón et al. (2013); Mishra et al. (2009)',
    'The four cameras are complementary: each sees one effect of infection, which is why they are selected separately and then fused.');
  [['Plant response', 0.45, 3.6, C.red], ['Camera that records it', 4.6, 3.9, C.blue], ['Features used (Part C)', 9.05, 3.83, C.g]].forEach(r => chip(s, r[1], 1.6, r[2], 0.42, r[0], r[3], { fs: 14 }));
  [['Pigment loss, chlorosis', 'hyperspectral and multispectral (visible, red edge)', 'reflectance, red-edge parameters, chlorophyll indices, continuum removal'],
   ['Pustules, uneven canopy', 'RGB, multispectral and hyperspectral images', 'colour indices, GLCM texture, Tri-band Texture Fusion Index'],
   ['Water loss, tissue damage', 'hyperspectral NIR–SWIR; ASD leaf spectra', 'NIR and SWIR bands, water indices'],
   ['Reduced transpiration', 'thermal camera', 'canopy temperature, CTD, CTR, NRCT']].forEach((r, i) => {
    const y = 2.2 + i * 1.03;
    N(s, 0.45, y, 3.6, 0.82, null, r[0], C.red, C.lred, { fs: 14 }); A(s, 4.08, y + 0.41, 4.57, y + 0.41);
    N(s, 4.6, y, 3.9, 0.82, null, r[1], C.blue, C.lblue, { fs: 14 }); A(s, 8.53, y + 0.41, 9.02, y + 0.41);
    N(s, 9.05, y, 3.83, 0.82, null, r[2], C.g, C.lt, { fs: 14 });
  });

  // ---------------------------------------------------------------- objectives pipeline
  s = slide('Three objectives and how they connect', 'Introduction', 'Ma et al. (2026); Maimaitijiang et al. (2020); Tian et al. (2021); Zarco-Tejada et al. (2018)',
    'Objective 1 chooses the features (DSF of each camera); Objectives 2 and 3 use them unchanged, so selection never sees the test plots.');
  const OB = [['1', 'Characterise', 'Which features of each camera follow white rust?', 'response curves, optimal wavelengths, White Rust Index, DSF of each camera, physiology, weather', C.g, C.lt],
    ['2', 'Detect and grade', 'Which camera or fusion and which model detects and grades severity best?', '15 sensor sets × ML and networks; gain over the calendar and crop baseline; maps', C.blue, C.lblue],
    ['3', 'Predict early', 'Can later-infected subplots be found on 2, 5, 8 DAI?', 'pre-symptomatic models, earliest detection day, risk maps', C.purple, C.lpurple]];
  OB.forEach((o, i) => {
    const x = 0.6 + i * 4.2;
    circle(s, x + 1.55, 1.6, 0.75, o[0], o[4], { fs: 22 });
    N(s, x, 2.45, 3.85, 0.55, null, '**' + o[1] + '**', o[4], o[5], { fs: 16 });
    N(s, x, 3.1, 3.85, 1.2, 'Question', o[2], o[4], 'FFFFFF', { fs: 13 });
    N(s, x, 4.4, 3.85, 1.7, 'Outputs', o[3], o[4], o[5], { fs: 13 });
  });
  A(s, 4.47, 2.72, 4.78, 2.72); A(s, 8.67, 2.72, 8.98, 2.72);
  lab(s, 3.9, 2.2, 1.6, 0.3, 'DSF', { fontSize: 11 }); lab(s, 8.1, 2.2, 1.6, 0.3, 'DSF + models', { fontSize: 11 });

  // ---------------------------------------------------------------- levels of analysis
  s = slide('Three levels of analysis', 'Introduction', 'Bohnenkamp et al. (2019); Baranowski et al. (2015); Ma et al. (2026); Martínez-Martínez et al. (2018)',
    'The same three objectives are answered at leaf, plant and canopy level; Part K and Step N17 compare the levels.');
  const LV = [['Leaf level', 'ASD FieldSpec (leaf clip / contact probe)', 'one graded leaf on one date', 'Part L (field leaves), Step N6 (glasshouse leaves)', 1.8, C.purple, C.lpurple],
    ['Plant level', 'RGB, multispectral, thermal and hyperspectral images from 1.0 m', 'one plant (one pot) on one date', 'Part N – glasshouse', 2.35, C.gold, C.lgold],
    ['Canopy level', 'UAV hyperspectral, multispectral, RGB, thermal (30 m)', 'one subplot (2.5 m × 1.5 m) on one date', 'Parts B–D, Objectives 1–3, Part S; farmers\' fields', 2.9, C.blue, C.lblue]];
  LV.forEach((l, i) => {
    const x = 0.6 + i * 4.2, d = l[4];
    circle(s, x + (3.85 - d) / 2, 1.65 + (2.9 - d) / 2, d, l[0], l[5], { fill: l[6], tc: l[5], fs: 16 });
    N(s, x, 4.75, 3.85, 0.5, null, '**Sensor:** ' + l[1], l[5], 'FFFFFF', { fs: 12, align: 'left' });
    N(s, x, 5.3, 3.85, 0.45, null, '**Sample:** ' + l[2], l[5], 'FFFFFF', { fs: 12, align: 'left' });
    N(s, x, 5.8, 3.85, 0.55, null, '**Part:** ' + l[3], l[5], 'FFFFFF', { fs: 12, align: 'left' });
  });
  Ln(s, 2.52, 1.75, 2.52, 1.5, C.grey); Ln(s, 2.52, 1.5, 10.9, 1.5, C.grey); A(s, 10.9, 1.5, 10.9, 1.62, C.grey); lab(s, 4.6, 1.42, 4.2, 0.28, 'Part K: leaf ↔ canopy (same subplot and date)', { fontSize: 11, fill: { color: 'FFFFFF' } });
  A(s, 8.17, 3.1, 8.75, 3.1, C.grey); lab(s, 7.85, 3.15, 1.2, 0.3, 'Step N17', { fontSize: 11 });

  // ---------------------------------------------------------------- master workflow
  s = slide('Master workflow of the methodology', 'Introduction', 'Ma et al. (2026); Mustafa et al. (2023); Hastie et al. (2009)',
    'Parts A–D are done once; then each objective runs on the prepared tables, and the leaf, plant and staghead analyses follow the same logic.');
  N(s, 0.45, 1.6, 12.43, 0.7, 'Part A – Field experiment and data collection', 'design · inoculation · healthy plots · 14 flight dates · scoring and DI · ASD leaves · labels · covariates and station weather · physiology · farmers\' fields · glasshouse', C.g, C.lt, { fs: 13 });
  hflow(s, [['Part B – UAV processing', 'calibration → crop mask → subplot means', C.blue, C.lblue], ['Part C – Features', 'bands, red edge, continuum removal, indices, texture, thermal', C.blue, C.lblue], ['Part D – Split and z-score', '7:3 by plots; folds; z-score ONCE', C.gold, C.lgold]], 0.45, 2.65, 12.43, 0.95, 0.4, { fs: 13 });
  hflow(s, [['Objective 1', 'characterisation; DSF of each camera', C.g, C.lt], ['Objective 2', 'detection and severity by fusion', C.g, C.lt], ['Objective 3', 'pre-symptomatic prediction', C.g, C.lt]], 0.45, 3.95, 12.43, 0.95, 0.4, { fs: 13 });
  hflow(s, [['Part S', 'staghead severity (plot)', C.teal, C.lteal], ['Part L', 'leaf level (ASD)', C.purple, C.lpurple], ['Part K', 'leaf ↔ canopy link', C.purple, C.lpurple], ['Part N', 'plant level (glasshouse)', C.gold, C.lgold]], 0.45, 5.25, 12.43, 0.95, 0.35, { fs: 13 });
  [2.53, 6.67, 10.8].forEach(x => { A(s, x, 2.32, x, 2.63); });
  A(s, 10.8, 3.62, 10.8, 3.93); Ln(s, 10.8, 3.78, 2.53, 3.78); A(s, 2.53, 3.78, 2.53, 3.93); A(s, 6.67, 3.78, 6.67, 3.93);
  A(s, 6.67, 4.92, 6.67, 5.23);

  // ================================================================ Part A
  sec('Part A – Data collection');
  s = slide('Experimental design: from treatments to samples', 'Part A', 'Mishra et al. (2009); Liu et al. (2024); Chattopadhyay et al. (2011)',
    'Different crop ages and varieties at one inoculation date give a range of severity, with healthy plots of the same age and variety.');
  N(s, 0.45, 1.75, 2.2, 1.5, '4 sowing dates', 'D1 19 Nov · D2 26 Nov · D3 3 Dec · D4 10 Dec 2026 (41, 34, 27, 20 days old at inoculation)', C.g, C.lt, { fs: 12 });
  lab(s, 2.65, 2.25, 0.4, 0.5, '×', { fontSize: 24, italic: false, color: C.dk });
  N(s, 3.05, 1.75, 2.0, 1.5, '3 varieties', 'V1 PM 26 · V2 Pusa Vijay · V3 PM 37', C.g, C.lt, { fs: 12 });
  lab(s, 5.05, 2.25, 0.4, 0.5, '=', { fontSize: 24, italic: false, color: C.dk });
  N(s, 5.45, 1.75, 2.0, 1.5, '12 treatments', 'sowing date × variety', C.g, C.lt, { fs: 13 });
  A(s, 7.47, 2.15, 8.0, 1.95); A(s, 7.47, 2.85, 8.0, 3.05);
  N(s, 8.02, 1.55, 2.3, 0.9, '36 inoculated plots', 'R1, R2, R3 × 12 treatments', C.red, C.lred, { fs: 12 });
  N(s, 8.02, 2.65, 2.3, 0.9, '12 healthy plots', 'one per treatment; separate block, 10 m buffer', C.blue, C.lblue, { fs: 12 });
  A(s, 10.34, 2.0, 10.7, 2.3); A(s, 10.34, 3.1, 10.7, 2.8);
  N(s, 10.72, 1.9, 2.16, 1.3, '48 plots (5 × 3 m)', '× 4 subplots = 192 subplots', C.g, C.lt, { fs: 12 });
  A(s, 11.8, 3.22, 11.8, 3.75);
  N(s, 0.45, 3.8, 12.43, 0.5, null, '**On every one of the 14 dates (baseline + 13):**', C.grey, C.lgrey, { fs: 14 });
  [['192', 'UAV subplot samples per camera'], ['960', 'tagged plants (5 per subplot)'], ['2880', 'leaf grades (L3, L5, LL)'], ['576', 'ASD leaf spectra (centre plant)'], ['192', 'subplot disease indices']].forEach((r, i) => {
    const x = 0.45 + i * 2.53; T(s, r[0], x, 4.45, 2.3, 0.75, { fontSize: 30, bold: true, color: C.g, align: 'center', valign: 'middle' }); T(s, r[1], x, 5.2, 2.3, 0.6, { fontSize: 13, align: 'center', color: C.dk });
  });

  s = slide('Field layout and the fixed 7:3 split', 'Part A', 'Ma et al. (2026); Roberts et al. (2017); Bijlwan et al. (2025)',
    'Whole plots are assigned to training or test before the first flight; healthy and inoculated plots are split separately.');
  V.img = V.img || null;
  s.addImage({ path: '/home/user/meta/thesis_build/meth2627v3/fig/g02_layout.png', x: 0.45, y: 1.55, w: 7.6, h: 4.75, sizing: { type: 'contain', w: 7.6, h: 4.75 } });
  BL(s, ['**Healthy block:** plots 1–12 (one per treatment), 10 m from the inoculated block.', '**Inoculated block:** R3 (13–24), R2 (25–36), R1 (37–48).', '**Test plots (15):** 1, 4, 5, 8 and 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48.',
    '**Network validation plots (11):** 6, 7, 11, 19, 24, 26, 28, 30, 36, 39, 41.', '**Subplots:** 4 per plot; every sample keeps its plot code.'], 8.3, 1.6, 4.58, 4.7, { box: { fontSize: 14 }, ps: 8 });

  // season timeline
  s = slide('Season timeline 2026-27', 'Part A', 'Chattopadhyay et al. (2011); Pandey et al. (2013); Verma et al. (2023); Ram and Awasthi (2018)',
    'One baseline day before any spray or inoculation, three pre-symptomatic dates, then weekly post-symptomatic dates – the same intervals in the glasshouse.');
  const d0 = Date.UTC(2026, 10, 12), d1 = Date.UTC(2027, 2, 20), X0 = 2.55, W = 10.25;
  const X = (y, m, d) => X0 + W * (Date.UTC(y, m - 1, d) - d0) / (d1 - d0);
  const rows = ['Sowing (field)', 'Baseline, inoculation', 'UAV flights + scoring + ASD', 'Confirmation leaves', 'Physiology (field)', 'Fungicide (healthy block)', 'Glasshouse'];
  rows.forEach((r, i) => { const y = 1.75 + i * 0.62; rect(s, 0.45, y, 12.43, 0.52, i % 2 ? 'FFFFFF' : 'F5F8F2', 'E1E8DC'); T(s, r, 0.5, y, 2.0, 0.52, { fontSize: 12, bold: true, valign: 'middle', color: C.g }); });
  [[2026, 11, 15, 'Nov'], [2026, 12, 1, 'Dec'], [2027, 1, 1, 'Jan'], [2027, 2, 1, 'Feb'], [2027, 3, 1, 'Mar']].forEach(m => { const x = X(m[0], m[1], m[2]); Ln(s, x, 1.7, x, 6.1, 'C9D3C2', 0.75); T(s, m[3], x - 0.3, 6.08, 0.6, 0.3, { fontSize: 11, align: 'center', color: C.grey }); });
  const mk = (row, y, m, d, col, t, sh) => { const x = X(y, m, d), yy = 1.75 + row * 0.62; s.addShape(sh || pres.shapes.OVAL, { x: x - 0.08, y: yy + 0.18, w: 0.16, h: 0.16, fill: { color: col }, line: { color: col } }); if (t) T(s, t, x - 0.45, yy - 0.04, 0.9, 0.22, { fontSize: 9, align: 'center', color: C.dk }); };
  [[2026, 11, 19, 'D1'], [2026, 11, 26, 'D2'], [2026, 12, 3, 'D3'], [2026, 12, 10, 'D4']].forEach(d => mk(0, d[0], d[1], d[2], '6D4C41', d[3]));
  mk(1, 2026, 12, 29, C.g, '29 Dec −1'); mk(1, 2026, 12, 30, C.red, '', pres.shapes.STAR_5_POINT); T(s, 'inoculation 30 Dec', X(2026, 12, 30) + 0.12, 1.75 + 0.62 + 0.12, 1.6, 0.28, { fontSize: 10, color: C.red });
  [[1, 1], [1, 4], [1, 7]].forEach(d => mk(2, 2027, d[0], d[1], 'E67E22'));
  [[1, 11], [1, 18], [1, 25], [2, 1], [2, 8], [2, 15], [2, 22], [3, 1], [3, 8], [3, 15]].forEach(d => mk(2, 2027, d[0], d[1], C.blue));
  T(s, '2, 5, 8 DAI', X(2027, 1, 1) - 0.4, 1.75 + 2 * 0.62 - 0.04, 1.0, 0.22, { fontSize: 9, color: 'E67E22' }); T(s, '12–75 DAI weekly', X(2027, 2, 8) - 0.5, 1.75 + 2 * 0.62 - 0.04, 1.4, 0.22, { fontSize: 9, color: C.blue });
  [[1, 1], [1, 4], [1, 7]].forEach(d => mk(3, 2027, d[0], d[1], C.purple)); T(s, '24 plots × 6 leaves', X(2027, 1, 8) + 0.1, 1.75 + 3 * 0.62 + 0.12, 1.8, 0.28, { fontSize: 10, color: C.purple });
  [[1, 7, '8'], [1, 18, '19'], [2, 8, '40'], [3, 1, '61']].forEach(d => mk(4, 2027, d[0], d[1], C.teal, d[2] + ' DAI', pres.shapes.RECTANGLE));
  for (let k = 0; k < 12; k++) { const t = Date.UTC(2026, 11, 29) + k * 7 * 86400000; if (t > Date.UTC(2027, 2, 15)) break; const dt = new Date(t); mk(5, dt.getUTCFullYear(), dt.getUTCMonth() + 1, dt.getUTCDate(), '00897B', '', pres.shapes.TRIANGLE); }
  [[2026, 11, 15], [2026, 11, 25], [2026, 12, 5], [2026, 12, 15]].forEach(d => mk(6, d[0], d[1], d[2], '6D4C41'));
  mk(6, 2027, 1, 4, C.red, '', pres.shapes.STAR_5_POINT);
  [[1, 3], [1, 6], [1, 9], [1, 12], [1, 16], [1, 23], [1, 30], [2, 6], [2, 13], [2, 20]].forEach(d => mk(6, 2027, d[0], d[1], C.gold));
  T(s, '10 dates to 47 DAI', X(2027, 2, 22), 1.75 + 6 * 0.62 + 0.1, 1.9, 0.32, { fontSize: 10, color: C.gold });

  // inoculation decision flow
  s = slide('Inoculation on 30 December 2026: decision flow', 'Part A', 'Chattopadhyay et al. (2011); Pandey et al. (2013); Chatterjee et al. (2022); Verma et al. (2023)',
    'Inoculate only on a favourable forecast; if it is delayed, every flight moves by the same days so the DAI schedule is kept.');
  N(s, 0.45, 2.85, 2.2, 1.0, 'Start', '3-day forecast before 30 Dec', C.g, C.lt);
  A(s, 2.67, 3.35, 3.05, 3.35);
  D(s, 3.07, 2.35, 3.0, 2.0, 'Forecast favourable?', C.gold, C.lgold, 14);
  T(s, 'morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C', 3.0, 1.75, 3.2, 0.55, { fontSize: 11, italic: true, align: 'center', color: C.gold });
  A(s, 6.09, 3.35, 6.6, 3.35); lab(s, 6.0, 2.95, 0.7, 0.3, 'yes', { color: C.g, bold: true });
  vflow(s, [['Irrigate both blocks', '1–2 days before inoculation'], ['Prepare inoculum', 'Delhi isolate, 1.5 × 10⁵ zoosporangia mL⁻¹; 4 h cool for zoospore release'], ['Inoculate in the evening', 'both leaf surfaces of R1–R3; water spray on the healthy block'], ['Record', 'time, count, weather; inspect every scored leaf on 2, 5, 8 DAI']], 6.62, 1.6, 3.4, 4.75, 0.2, { fs: 12 });
  A(s, 4.57, 4.37, 4.57, 5.0); lab(s, 4.6, 4.45, 0.6, 0.3, 'no', { color: C.red, bold: true });
  N(s, 3.07, 5.02, 3.0, 1.2, 'Delay 2–3 days', 'shift every flight by the same number of days (−1, 2, 5, 8, 12 DAI … kept)', C.red, C.lred, { fs: 12 });
  VH(s, 3.05, 5.62, 1.55, 3.87, C.red);
  N(s, 10.3, 1.6, 2.58, 4.75, 'Why 30 December?', ['natural onset in the 2nd week of January (Verma 2023)', 'all sowings have true leaves (D4 is 20 days old; Chatterjee 2022)', 'latent period 9–12 days (Pandey 2013) → first pustules after the 8-DAI flight'], C.blue, C.lblue, { fs: 12, align: 'left', valign: 'top' });

  // healthy plot protection
  s = slide('Keeping the healthy plots healthy', 'Part A', 'Ram and Awasthi (2018); Sanjana Veni et al. (2024); Chattopadhyay et al. (2011)',
    'Fungicide alone is incomplete, so distance, hygiene and mock sprays are added, and the label always comes from the score.');
  T(s, 'One week of the cycle (healthy block)', 0.45, 1.6, 7.5, 0.35, { fontSize: 14, bold: true, color: C.g });
  hflow(s, [['Day 0', 'flight + scoring + ASD', C.blue, C.lblue], ['Day 1', 'spray Ridomil MZ 0.25% or mancozeb 0.2% (alternate)', C.teal, C.lteal], ['Days 2–6', 'no spray (≥ 5 days to the flight)', C.grey, C.lgrey], ['Day 7', 'next flight', C.blue, C.lblue]], 0.45, 2.05, 7.6, 1.5, 0.25, { fs: 12 });
  T(s, 'First spray: 29 Dec, after the baseline flight and one day before inoculation; inoculated block gets a mock water spray at the same time.', 0.45, 3.7, 7.6, 0.7, { fontSize: 13, italic: true, color: C.grey });
  [['Distance', '10 m buffer free of crucifer weeds and volunteer mustard'], ['Hygiene', 'healthy block first every day; separate sprayers; clean gloves'], ['Monitoring', 'score healthy plots on every date; a subplot with pustules is labelled by its score'], ['Spray timing', 'never on a flight day or the day before (wet leaves, fresh residue)']].forEach((r, i) => {
    N(s, 8.4 + (i % 2) * 2.27, 1.6 + Math.floor(i / 2) * 2.3, 2.17, 2.1, r[0], r[1], C.g, C.lt, { fs: 12 });
  });

  // sensors
  s = slide('Sensors on the UAV and on the ground', 'Part A', 'Ma et al. (2026); Feng et al. (2022); Liu et al. (2024); Welles and Norman (1991)',
    'All UAV cameras see the same subplot ROIs on the same day; the ground sensors give the labels and the physiological explanation.');
  chip(s, 0.45, 1.6, 6.05, 0.42, 'UAV – 30 m, 11:00–14:00 h, panels and RTK GCPs', C.blue, { fs: 13 });
  [['Headwall Co-Aligned HP', '400–2500 nm, 483 bands, 2.2 cm', 'pigments, structure, water'], ['Headwall Nano (back-up)', '400–1000 nm', 'VNIR record'], ['MicaSense RedEdge-MX', '475–840 nm, 5 bands, 2 cm', 'bands, indices, texture'], ['DJI Phantom RGB', '0.8 cm', 'colour, texture'], ['FLIR Vue Pro R', '7.5–13.5 µm, 3.9 cm', 'canopy temperature']].forEach((r, i) => {
    const y = 2.12 + i * 0.84; N(s, 0.45, y, 2.6, 0.72, r[0], r[1], C.blue, C.lblue, { fs: 11 }); A(s, 3.07, y + 0.36, 3.4, y + 0.36); N(s, 3.42, y, 3.08, 0.72, null, r[2], C.blue, 'FFFFFF', { fs: 12 });
  });
  chip(s, 6.83, 1.6, 6.05, 0.42, 'Ground – same day as the flight', C.g, { fs: 13 });
  [['ASD FieldSpec', 'leaf clip, 350–2500 nm', 'leaf spectra (leaf level)'], ['Visual scoring', '5 plants × 3 leaves, 0–9 key', 'disease index (labels)'], ['Digital camera', 'RGB photographs', 'record of grades'], ['Canopy analyser', 'LAI-2200C', 'leaf area index'], ['IRGA + laboratory', 'LI-6400; leaf samples', 'gas exchange, pigments, RWC, MSI, protein']].forEach((r, i) => {
    const y = 2.12 + i * 0.84; N(s, 6.83, y, 2.6, 0.72, r[0], r[1], C.g, C.lt, { fs: 11 }); A(s, 9.45, y + 0.36, 9.78, y + 0.36); N(s, 9.8, y, 3.08, 0.72, null, r[2], C.g, 'FFFFFF', { fs: 12 });
  });

  // a field day
  s = slide('Order of work on one data-collection day', 'Part A', 'Liu et al. (2024); Mahlein et al. (2019); Calderón et al. (2014)',
    'A fixed order keeps dates comparable: physiology before the flight, images while leaves are undisturbed, then grading and ASD.');
  const t0 = 8, t1 = 17, XX = h => 2.4 + 10.4 * (h - t0) / (t1 - t0);
  ['Physiology (4 dates)', 'UAV flight', 'Leaf scoring', 'ASD leaf spectra', 'Laboratory'].forEach((r, i) => { const y = 1.8 + i * 0.85; rect(s, 0.45, y, 12.43, 0.7, i % 2 ? 'FFFFFF' : 'F5F8F2', 'E1E8DC'); T(s, r, 0.5, y, 1.9, 0.7, { fontSize: 13, bold: true, color: C.g, valign: 'middle' }); });
  for (let h = 8; h <= 17; h++) { Ln(s, XX(h), 1.75, XX(h), 6.1, 'D0D8CA', 0.75); T(s, h + ':00', XX(h) - 0.35, 6.08, 0.7, 0.3, { fontSize: 11, align: 'center', color: C.grey }); }
  const bar = (row, a, b, t, col) => { const y = 1.8 + row * 0.85 + 0.12; chip(s, XX(a), y, XX(b) - XX(a), 0.46, t, col, { fs: 11 }); };
  bar(0, 8.5, 9.5, 'LAI (diffuse light)', C.teal); bar(0, 9.5, 11.5, 'IRGA on leaf L3 of the centre plant', C.teal);
  bar(1, 10.4, 11, 'panels', C.grey); bar(1, 11, 14, 'flights of all cameras (11:00–14:00 h)', C.blue); bar(1, 14, 14.6, 'panels', C.grey);
  bar(2, 9, 16.5, 'grade L3, L5, LL of 5 tagged plants per subplot (both surfaces) + photographs', C.red);
  bar(3, 11.5, 16.5, 'centre plant: 3 graded leaves × 2 readings; white reference every plot', C.purple);
  bar(4, 12, 17, 'leaf samples (physiology dates) processed the same day', C.gold);

  // scoring and DI
  s = slide('Leaf scoring and the disease index of a subplot', 'Part A', 'Conn et al. (1990); Mishra et al. (2009); Liu et al. (2024); Bock et al. (2010)',
    'Fifteen graded leaves of five plants spread over the subplot give a disease index that represents the area seen by the cameras.');
  rect(s, 0.6, 1.75, 3.6, 3.4, 'EEF3E8', C.g, { lw: 1.5 }); rect(s, 0.85, 1.98, 3.1, 2.94, 'EEF3E8', C.grey, { dash: true });
  [[1.05, 2.15], [3.35, 2.15], [1.05, 4.3], [3.35, 4.3]].forEach(p => circle(s, p[0], p[1], 0.42, '', C.g));
  s.addShape(pres.shapes.STAR_5_POINT, { x: 2.13, y: 3.2, w: 0.5, h: 0.5, fill: { color: C.purple }, line: { color: C.purple } });
  T(s, 'subplot 2.5 × 1.5 m: 4 corner plants + centre plant (★ = ASD plant); dashed = inner buffer', 0.6, 5.2, 3.6, 0.75, { fontSize: 11, italic: true, align: 'center', color: C.grey });
  A(s, 4.3, 3.45, 4.75, 3.45);
  N(s, 4.8, 1.75, 2.4, 1.1, 'Each tagged plant', 'leaves L3, L5 and the lowest green leaf (LL)', C.g, C.lt, { fs: 12 });
  const G = [['0', '0%'], ['1', '1–5%'], ['3', '6–10%'], ['5', '11–25%'], ['7', '26–50%'], ['9', '> 50%']], GC = ['2E7D32', '9CCC65', 'FDD835', 'FB8C00', 'E53935', '8E24AA'];
  G.forEach((g, i) => { chip(s, 4.8 + (i % 3) * 0.82, 3.0 + Math.floor(i / 3) * 0.75, 0.76, 0.65, 'grade ' + g[0] + '\n' + g[1], GC[i], { fs: 10, tc: i === 2 ? C.dk : 'FFFFFF' }); });
  T(s, 'leaf area with pustules (Conn et al., 1990 diagrams); both surfaces with a 10× lens', 4.8, 4.55, 2.4, 0.7, { fontSize: 10, italic: true, color: C.grey, align: 'center' });
  A(s, 7.3, 3.45, 7.75, 3.45);
  N(s, 7.8, 1.75, 2.7, 1.6, 'Subplot DI (%)', 'DI = Σ(grade × leaves) / (9 × 15) × 100', C.blue, C.lblue, { fs: 13 });
  N(s, 7.8, 3.5, 2.7, 1.5, 'Worked rule', '15 leaves; e.g. Σ = 33 → DI = 33 / 135 × 100 = 24.4%', C.blue, 'FFFFFF', { fs: 12 });
  A(s, 10.6, 3.45, 10.95, 3.45);
  [['0', 'DI = 0'], ['1', '0–5'], ['3', '5–10'], ['5', '10–25'], ['7', '25–50'], ['9', '> 50']].forEach((c, i) => chip(s, 11.0, 1.75 + i * 0.6, 1.88, 0.5, 'class ' + c[0] + ': ' + c[1], GC[i], { fs: 11, tc: i === 2 ? C.dk : 'FFFFFF' }));
  T(s, 'DI classes use the leaf limits (Task B)', 11.0, 5.4, 1.88, 0.6, { fontSize: 10, italic: true, color: C.grey, align: 'center' });

  // labels decision tree
  s = slide('Labels: decision trees', 'Part A', 'Tian et al. (2021); Lv et al. (2023); Mandal et al. (2023); Chen et al. (2023)',
    'Post-symptomatic samples get three labels from the DI; pre-symptomatic subplots get one of only two groups, from their later status.');
  T(s, 'Post-symptomatic dates (12–75 DAI)', 0.45, 1.55, 5.9, 0.35, { fontSize: 14, bold: true, color: C.g });
  N(s, 0.45, 2.0, 2.0, 0.8, 'Subplot-date', 'DI from 15 leaves', C.g, C.lt, { fs: 12 });
  A(s, 2.47, 2.4, 2.85, 2.4);
  D(s, 2.87, 1.85, 1.9, 1.1, 'DI = 0?', C.gold, C.lgold, 13);
  A(s, 4.79, 2.4, 5.1, 2.0); A(s, 4.79, 2.4, 5.1, 2.8);
  chip(s, 5.12, 1.75, 1.25, 0.45, 'healthy', C.blue, { fs: 12 }); chip(s, 5.12, 2.6, 1.25, 0.45, 'diseased', C.red, { fs: 12 });
  lab(s, 4.6, 1.75, 0.6, 0.3, 'yes', { fontSize: 11 }); lab(s, 4.6, 2.8, 0.6, 0.3, 'no', { fontSize: 11 });
  [['Task A', 'healthy vs diseased', C.g], ['Task B', 'DI class 0, 1, 3, 5, 7, 9', C.blue], ['Task C', 'DI (%) – regression', C.purple]].forEach((r, i) => N(s, 0.45 + i * 1.97, 3.45, 1.85, 1.2, r[0], r[1], r[2], 'FFFFFF', { fs: 12 }));
  T(s, 'A class with < 5% of the samples is merged with its neighbour.', 0.45, 4.8, 5.9, 0.4, { fontSize: 12, italic: true, color: C.grey });
  Ln(s, 6.6, 1.6, 6.6, 6.3, 'C9D3C2', 1);
  T(s, 'Pre-symptomatic dates (2, 5, 8 DAI)', 6.85, 1.55, 6.0, 0.35, { fontSize: 14, bold: true, color: C.purple });
  N(s, 6.85, 2.0, 1.7, 0.8, 'Subplot', 'on 2, 5, 8 DAI', C.purple, C.lpurple, { fs: 12 });
  A(s, 8.57, 2.4, 8.9, 2.4);
  D(s, 8.92, 1.85, 1.85, 1.1, 'Inoculated?', C.gold, C.lgold, 12);
  HV(s, 10.79, 2.4, 11.81, 2.73); lab(s, 10.8, 2.05, 0.6, 0.3, 'yes', { fontSize: 11 });
  D(s, 10.75, 2.75, 2.13, 1.35, 'pustules only after 8 DAI?', C.gold, C.lgold, 10);
  A(s, 11.81, 4.12, 11.81, 4.73); lab(s, 11.85, 4.25, 0.6, 0.3, 'yes', { fontSize: 11 }); chip(s, 11.05, 4.75, 1.52, 0.5, 'later-infected', C.red, { fs: 12 });
  A(s, 10.9, 3.75, 10.62, 4.08); lab(s, 10.55, 3.62, 0.5, 0.3, 'no', { fontSize: 11 });
  A(s, 9.85, 2.97, 8.3, 3.53); lab(s, 9.0, 2.95, 0.6, 0.3, 'no', { fontSize: 11 });
  D(s, 7.0, 3.55, 2.6, 1.4, 'clean on all dates\nand confirmation\nnegative?', C.gold, C.lgold, 10);
  A(s, 8.3, 4.97, 8.3, 5.23); lab(s, 8.35, 4.95, 0.6, 0.3, 'yes', { fontSize: 11 }); chip(s, 7.65, 5.25, 1.3, 0.5, 'healthy', C.blue, { fs: 12 });
  A(s, 9.62, 4.25, 9.83, 4.25); lab(s, 9.5, 3.9, 0.5, 0.3, 'no', { fontSize: 11 }); chip(s, 9.85, 4.0, 1.25, 0.5, 'not used', C.grey, { fs: 12 });
  T(s, 'Inoculated subplots without pustules on later dates are also not used; no spray-effect check.', 6.85, 5.8, 6.0, 0.5, { fontSize: 11, italic: true, color: C.grey });

  // confirmation leaves
  s = slide('Confirmation leaves: is the pathogen there before symptoms?', 'Part A', 'Tian et al. (2021); Bohnenkamp et al. (2021); Zhang et al. (2024); Mishra et al. (2009)',
    'Extra leaves from the border rows show whether inoculated plots carried the pathogen on 2, 5 and 8 DAI and whether healthy plots stayed free.');
  N(s, 0.45, 2.6, 2.5, 1.6, 'Pick leaves', '2, 5, 8 DAI; 6 untagged border-row leaves per plot; 12 healthy + 12 R1 plots', C.g, C.lt, { fs: 12 });
  A(s, 2.97, 3.0, 3.6, 2.25); A(s, 2.97, 3.4, 3.6, 3.4); A(s, 2.97, 3.8, 3.6, 4.55);
  N(s, 3.62, 1.65, 3.0, 1.2, 'Microscope (3 leaves)', 'cleared and stained pieces, 100–200×: hyphae and haustoria?', C.blue, C.lblue, { fs: 12 });
  N(s, 3.62, 2.95, 3.0, 1.0, 'Moist box (3 leaves)', '18–20 °C, both surfaces every 2 days for 14 days: pustules?', C.blue, C.lblue, { fs: 12 });
  N(s, 3.62, 4.05, 3.0, 1.0, 'PCR (optional)', 'only if a test for ~~A. candida~~ is available'.replace(/~~/g, ''), C.grey, C.lgrey, { fs: 12 });
  A(s, 6.64, 2.25, 7.25, 3.15); A(s, 6.64, 3.45, 7.25, 3.45); A(s, 6.64, 4.55, 7.25, 3.75);
  D(s, 7.27, 2.45, 2.2, 2.0, 'any test positive?', C.gold, C.lgold, 12);
  A(s, 9.49, 3.45, 9.95, 3.45);
  N(s, 9.97, 1.65, 2.91, 1.5, 'Inoculated plot positive', '→ share of inoculated plots infected on 2, 5, 8 DAI', C.red, C.lred, { fs: 12 });
  N(s, 9.97, 3.35, 2.91, 1.5, 'Healthy plot positive', '→ its subplots leave the healthy group; check its sprays', C.purple, C.lpurple, { fs: 12 });
  T(s, 'The result is reported per plot; it does not change the label of single subplots (the checked leaves are not the scored leaves).', 0.45, 5.45, 12.43, 0.6, { fontSize: 13, italic: true, color: C.grey, align: 'center' });

  // farmers' fields
  s = slide('Farmers\' fields: GPS and coloured flags (independent test)', 'Part A', 'Ma et al. (2026); Yuan et al. (2025); Liu et al. (2026a)',
    'The flag makes each graded patch visible in the UAV image, so label and pixels come from the same place; these data only test frozen models.');
  hflow(s, [['1 Choose patches', '8–10 fields; patches of every DI class, 2.5 m × 1.5 m', C.g, C.lt], ['2 Grade', '5 plants (centre + corners), L3, L5, LL → patch DI → class', C.g, C.lt], ['3 Flag + GPS', 'flag of the class colour at a corner; RTK GNSS of corners and flag', C.gold, C.lgold], ['4 Fly', 'four cameras, IARI settings (30 m), 2–3 dates', C.blue, C.lblue], ['5 Find flags', 'ROI = patch beside the flag; crop mask; features', C.blue, C.lblue], ['6 Test', 'frozen IARI models and constants (Step 2.11)', C.red, C.lred]], 0.45, 1.65, 12.43, 1.75, 0.22, { fs: 12 });
  T(s, 'Flag code', 0.45, 3.75, 3.0, 0.35, { fontSize: 14, bold: true, color: C.g });
  [['class 0  DI = 0', 'no flag', 'FFFFFF', C.dk], ['class 1  0–5', 'white', 'FFFFFF', C.dk], ['class 3  5–10', 'yellow', 'FDD835', C.dk], ['class 5  10–25', 'blue', '1E88E5', 'FFFFFF'], ['class 7  25–50', 'orange', 'FB8C00', 'FFFFFF'], ['class 9  > 50', 'red', 'E53935', 'FFFFFF']].forEach((f, i) => {
    const x = 0.45 + i * 2.08; Ln(s, x + 0.25, 4.25, x + 0.25, 5.5, '6D4C41', 2.5);
    if (i > 0) s.addShape(pres.shapes.RIGHT_TRIANGLE, { x: x + 0.27, y: 4.25, w: 0.65, h: 0.42, flipV: true, fill: { color: f[2] }, line: { color: '595959', width: 0.75 } });
    T(s, f[0], x + 0.5, 4.75, 1.55, 0.35, { fontSize: 12, bold: true }); T(s, f[1], x + 0.5, 5.1, 1.55, 0.35, { fontSize: 12, italic: true, color: C.grey });
  });
  T(s, 'Ma et al. (2026) used 5 levels and 4 colours with a 3 × 3-pixel ROI; here 6 DI classes (orange added) and a subplot-size ROI, because the IARI models use subplot means.', 0.45, 5.75, 12.43, 0.55, { fontSize: 12, italic: true, color: C.grey });
};
