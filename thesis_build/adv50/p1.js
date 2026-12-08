// Slides 1–20: introduction and data collection (the data-collection part is also written as a separate file).
const H = require('./h.js');
const { pres, C, F, section, slide, T, BL, N, D, A, Ln, HV, VH, chip, circle, rect, hflow, vflow, tb, IMG, sec } = H;
const HEALTHY = [[['D3V1', 4], ['D1V2', 5], ['D4V1', 12]], [['D1V3', 3], ['D4V3', 6], ['D3V2', 11]], [['D2V2', 2], ['D1V1', 7], ['D3V3', 10]], [['D4V2', 1], ['D2V3', 8], ['D2V1', 9]]];
const R3 = [[['D1V2', 13], ['D4V3', 20], ['D3V3', 21]], [['D4V1', 14], ['D2V2', 19], ['D2V1', 22]], [['D3V1', 15], ['D4V2', 18], ['D1V3', 23]], [['D2V3', 16], ['D3V2', 17], ['D1V1', 24]]];
const R2 = [[['D4V1', 28], ['D3V3', 29], ['D3V1', 36]], [['D2V3', 27], ['D1V2', 30], ['D2V2', 35]], [['D4V2', 26], ['D2V1', 31], ['D1V1', 34]], [['D1V3', 25], ['D3V2', 32], ['D4V3', 33]]];
const R1 = [[['D3V1', 37], ['D3V2', 44], ['D4V2', 45]], [['D1V3', 38], ['D2V1', 43], ['D4V3', 46]], [['D2V2', 39], ['D1V2', 42], ['D4V1', 47]], [['D2V3', 40], ['D1V1', 41], ['D3V3', 48]]];

function intro() {
  sec('Introduction');
  let s = pres.addSlide({ masterName: 'TITLE', sectionTitle: 'Introduction' });
  s.addText('AI-based Multimodal UAV Sensing of White Rust in Indian Mustard', { placeholder: 'title' });
  s.addText([{ text: 'Objectives, data collection and methodology – season 2026-27', options: { bold: true, breakLine: true } }, { text: ' ', options: { breakLine: true } },
    { text: 'Animesh Panda (Roll No. 13098)', options: { breakLine: true } }, { text: 'Ph.D. (Agricultural Physics), ICAR-Indian Agricultural Research Institute, New Delhi', options: { breakLine: true } }, { text: ' ', options: { breakLine: true } },
    { text: 'Advisory Committee Meeting', options: { italic: true } }], { placeholder: 'body' });

  s = slide('Outline of the presentation');
  [['1', 'Objectives', 'three objectives and the data used'], ['2', 'Data collection', 'field, layout, sensors, timeline, ground truth, glasshouse'], ['3', 'Methodology', 'overall flowchart, image processing, split, z-score'], ['4', 'UAV analysis', 'Objectives 1, 2 and 3 in detail'], ['5', 'Epidemiology, ASD, glasshouse', 'weather, leaf level and plant level in short'], ['6', 'Outcomes', 'expected outcomes and work plan']].forEach((r, i) => {
    const x = 0.45 + i * 2.1; circle(s, x + 0.6, 1.45, 0.75, r[0], C.navy, { fs: 20 });
    N(s, x, 2.4, 1.85, 2.3, r[1], r[2], C.navy, 'F5F7FB', { fs: 14 }); if (i < 5) A(s, x + 1.87, 3.55, x + 2.08, 3.55);
  });
  T(s, 'Season 2026-27: four UAV cameras at canopy level, ASD leaf spectra at leaf level and a glasshouse pot study at plant level – the same three objectives at each level.', 0.45, 5.15, 12.43, 0.9, { align: 'center', italic: true, color: C.navy, fontSize: 16 });

  s = slide('Background: white rust of Indian mustard', 'Saharan et al. (2014); Mishra et al. (2009); Chattopadhyay et al. (2011); Bock et al. (2010); Mahlein (2016)', 'fast, field-wide, objective and early assessment of white rust is needed – the aim of the three objectives.', 'Need');
  BL(s, ['**Pathogen:** Albugo candida (oomycete): white pustules on leaves, chlorosis and stagheads after systemic infection.', '**Losses:** large yield losses of Indian mustard in India.', '**Weather:** cool, very humid conditions – morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C.', '**Plant changes:** infected leaves lose pigments and water and change their structure and transpiration.', '**Present assessment:** visual scoring – slow, subjective, only after pustules appear.'], 0.45, 1.5, 7.6, 4.8);
  N(s, 8.4, 1.6, 4.5, 2.1, 'Approach', 'UAV cameras record pigment, structure, water and temperature changes of the whole field repeatedly; machine and deep learning turn them into disease estimates', C.blue, C.lblue);
  N(s, 8.4, 3.95, 4.5, 2.2, 'Levels', 'leaf (ASD spectroradiometer) · plant (glasshouse images) · canopy (UAV, field)', C.g, C.lt);

  s = slide('Why multimodal sensing: plant response → camera → feature', 'Mahlein (2016); Feng et al. (2022); Liu et al. (2024); Calderón et al. (2013)', 'each camera records a different effect of infection, so the cameras are analysed separately and then fused.', 'Key point');
  [['Plant response', 0.45, 3.6, C.red], ['Camera that records it', 4.6, 3.9, C.blue], ['Features used', 9.05, 3.83, C.g]].forEach(r => chip(s, r[1], 1.5, r[2], 0.45, r[0], r[3]));
  [['pigment loss, chlorosis', 'hyperspectral, multispectral (visible, red edge)', 'bands, red-edge parameters, chlorophyll indices'], ['pustules, uneven canopy', 'RGB, multispectral, hyperspectral images', 'colour indices, texture, texture fusion index'], ['water loss, tissue damage', 'hyperspectral NIR–SWIR; ASD leaf spectra', 'NIR and SWIR bands, water indices'], ['reduced transpiration', 'thermal camera', 'canopy temperature, CTD, CTR, NRCT']].forEach((r, i) => {
    const y = 2.1 + i * 1.05; N(s, 0.45, y, 3.6, 0.85, null, r[0], C.red, C.lred); A(s, 4.08, y + 0.42, 4.57, y + 0.42);
    N(s, 4.6, y, 3.9, 0.85, null, r[1], C.blue, C.lblue); A(s, 8.53, y + 0.42, 9.02, y + 0.42); N(s, 9.05, y, 3.83, 0.85, null, r[2], C.g, C.lt);
  });

  s = slide('Objectives', 'Ma et al. (2026); Maimaitijiang et al. (2020); Tian et al. (2021)', 'Objective 1 selects the features of each camera; Objectives 2 and 3 use them unchanged on new plots.', 'Link');
  [['1', 'To characterise white rust of mustard through multimodal sensing from a UAV platform', 'Which features of each camera follow white rust?', 'optimal wavelengths, White Rust Index, disease-specific feature set (DSF) of each camera', C.g, C.lt],
   ['2', 'To detect and discriminate disease severity through AI-based multimodal data fusion', 'Which camera or fusion and which model detects and grades severity best?', 'accuracy of 15 sensor sets and all models; gain over calendar and crop; maps', C.blue, C.lblue],
   ['3', 'To predict white rust at the pre-symptomatic stage', 'Can later-infected subplots be found on 2, 5 and 8 days after inoculation?', 'pre-symptomatic models, earliest detection day, risk maps', C.purple, C.lpurple]].forEach((o, i) => {
    const x = 0.45 + i * 4.2; circle(s, x + 1.6, 1.45, 0.7, o[0], o[4], { fs: 22 });
    N(s, x, 2.25, 3.95, 1.35, null, '**' + o[1] + '**', o[4], o[5], { fs: 14 }); N(s, x, 3.7, 3.95, 1.1, 'Question', o[2], o[4], 'FFFFFF', { fs: 14 }); N(s, x, 4.9, 3.95, 1.35, 'Outputs', o[3], o[4], 'FFFFFF', { fs: 14 });
  });

  s = slide('Data used in this study (season 2026-27)', 'Ma et al. (2026); Bohnenkamp et al. (2019); Baranowski et al. (2015)', 'all models use only the 2026-27 data; every sample keeps its plot (pot) code, so all samples of a plot stay together in training or test.', 'Note');
  tb(s, [['Level', 'Data', 'Where', 'One sample', 'Used for'], ['Canopy', 'UAV hyperspectral, multispectral, RGB, thermal images', 'field (NePPA), 48 plots, 14 dates', 'one subplot on one date (mean of crop pixels)', 'Objectives 1–3 (main analysis)'],
    ['Canopy (labels)', 'leaf scores of 5 plants per subplot → disease index (DI)', 'field, 13 dates', '15 leaves per subplot', 'labels of every UAV model'], ['Leaf', 'ASD FieldSpec leaf spectra of the centre plant', 'field, 13 dates + baseline', 'one graded leaf on one date', 'leaf-level analysis (short)'],
    ['Plant', 'RGB, multispectral, thermal, hyperspectral images + ASD leaves', 'glasshouse, 48 pots, 10 dates', 'one plant (pot) on one date', 'plant-level analysis (short)'], ['Support', 'physiology (11 parameters), IARI station weather, confirmation leaves', 'field', 'subplot / day / plot', 'explanation, epidemiology'],
    ['Independent test', 'UAV images + flagged graded patches', 'farmers\' fields', 'one patch on one date', 'test of frozen models']], 0.45, 1.5, 12.43, [1.6, 3.6, 2.5, 2.5, 2.23], { fs: 14, firstCol: true });
}

function datacollection() {
  section('Data collection', 'Field experiment, layout, sensors, timeline, ground truth, farmers\' fields and glasshouse – season 2026-27');
  let s = slide('Experimental design and treatments', 'Mishra et al. (2009); Chattopadhyay et al. (2011); Guo et al. (2021); Liu et al. (2024)', 'one inoculation date on four crop ages × three varieties gives a range of severity, with healthy plots of the same age and variety.');
  tb(s, [['Factor', 'Details'], ['Site, season', 'NePPA field, ICAR-IARI, New Delhi; rabi 2026-27'], ['Varieties (3)', 'V1 PM 26 · V2 Pusa Vijay · V3 PM 37'], ['Sowing dates (4)', 'D1 19 Nov · D2 26 Nov · D3 3 Dec · D4 10 Dec 2026'], ['Inoculation', '30 Dec 2026, evening; 1.5 × 10⁵ zoosporangia mL⁻¹, both leaf surfaces'], ['Crop age at inoculation', 'D1 41 · D2 34 · D3 27 · D4 20 days'], ['Plot', '5 m × 3.5 m, 4 subplots (quadrants); 0.5 m bunds; 2 m channels']], 0.45, 1.5, 7.2, [2.4, 4.8], { fs: 14, firstCol: true });
  N(s, 7.95, 1.5, 4.93, 0.95, '12 treatments', '4 sowing dates × 3 varieties', C.navy, 'F5F7FB');
  A(s, 9.4, 2.47, 8.95, 2.8); A(s, 11.4, 2.47, 11.85, 2.8);
  N(s, 7.95, 2.82, 2.35, 1.2, 'Inoculated', 'R1–R3: 36 plots (13–48)', C.red, C.lred);
  N(s, 10.53, 2.82, 2.35, 1.2, 'Healthy', '12 plots (1–12), separate block', C.blue, C.lblue);
  A(s, 9.1, 4.04, 10.1, 4.4); A(s, 11.7, 4.04, 10.7, 4.4);
  N(s, 7.95, 4.42, 4.93, 1.75, '48 plots × 4 subplots', '= 192 subplots (sampling units) on every one of 14 dates', C.g, C.lt);

  s = slide('Field layout 2026-27 (30 m buffer)', '', 'healthy block (1–12) separated from the inoculated block (R3, R2, R1) by a 30 m crucifer-free buffer; plot 5 m × 3.5 m, 0.5 m bunds, 2 m channels.', 'Layout');
  const X0 = 1.6, SC = 0.145, Y0 = 1.95;
  const px = m => X0 + m * SC, py = m => Y0 + m * SC;
  T(s, 'Total 77 m × 24 m', px(0), 1.15, px(77) - px(0), 0.32, { fontSize: 14, bold: true, align: 'center' });
  [[0, 11.5, '11.5 m'], [11.5, 41.5, '30 m buffer'], [41.5, 77, '35.5 m']].forEach(d => { A(s, px(d[0] + 1), 1.75, px(d[0]), 1.75, '404040', 1); A(s, px(d[1] - 1), 1.75, px(d[1]), 1.75, '404040', 1); Ln(s, px(d[0] + 1), 1.75, px(d[1] - 1), 1.75, '404040', 1); T(s, d[2], px(d[0]), 1.45, px(d[1]) - px(d[0]), 0.28, { fontSize: 12, bold: true, align: 'center' }); });
  const ROWY = [0, 7, 12, 19];
  const block = (grid, mx0, col) => grid.forEach((row, r) => row.forEach((p, c) => {
    const x = px(mx0 + c * 4), y = py(ROWY[r]); s.addShape(pres.shapes.RECTANGLE, { x, y, w: 3.5 * SC, h: 5 * SC, fill: { color: col }, line: { color: '7F7F7F', width: 0.75 } });
    s.addText([{ text: p[0], options: { bold: true, breakLine: true } }, { text: '(' + p[1] + ')', options: {} }], { x, y, w: 3.5 * SC, h: 5 * SC, fontFace: F, fontSize: 9, align: 'center', valign: 'middle', isTextBox: true, margin: 0 });
  }));
  block(HEALTHY, 0, 'F4C7A9'); block(R3, 41.5, 'CFE8C9'); block(R2, 53.5, 'FFF1B8'); block(R1, 65.5, 'D9D9D9');
  [[5, 0, 11.5], [17, 0, 11.5], [5, 41.5, 77], [17, 41.5, 77]].forEach(c => { rect(s, px(c[1]), py(c[0]), (c[2] - c[1]) * SC, 2 * SC, 'DEEAF6', 'DEEAF6'); T(s, 'CHANNEL', px(c[1]), py(c[0]), (c[2] - c[1]) * SC, 2 * SC, { fontSize: 9, bold: true, align: 'center', valign: 'middle', color: C.blue }); });
  rect(s, px(11.9), py(0), 29.2 * SC, 24 * SC, 'EEF5EA', '7F7F7F', { dash: true });
  T(s, [{ text: '30 m BUFFER ZONE', options: { bold: true, breakLine: true, fontSize: 16 } }, { text: 'no mustard or other crucifer; fallow or non-host crop; crucifer weeds removed', options: {} }], px(13), py(6), 26 * SC, 12 * SC, { align: 'center', valign: 'middle', fontSize: 13 });
  A(s, 1.2, py(0), 1.2, py(24), '404040', 1); A(s, 1.2, py(24), 1.2, py(0), '404040', 1); T(s, '24 m', 0.75, py(10.5), 0.5, 0.35, { fontSize: 12, bold: true });
  chip(s, 0.35, py(6.5), 0.75, 1.3, 'Amrit Sarovar', C.blue, { fs: 11 });
  [['HEALTHY (uninoculated)', 0, 11.5], ['R3 (inoculated)', 41.5, 52.5], ['R2 (inoculated)', 53.5, 64.5], ['R1 (inoculated)', 65.5, 77]].forEach(b => chip(s, px(b[1]), py(24) + 0.12, (b[2] - b[1]) * SC, 0.38, b[0], C.blue, { fs: 11 }));
  s.addShape(pres.shapes.UP_ARROW, { x: px(24), y: py(24) + 0.1, w: 0.3, h: 0.45, fill: { color: C.blue }, line: { color: C.blue } }); T(s, 'facing field', px(24) + 0.35, py(24) + 0.18, 1.4, 0.3, { fontSize: 12, italic: true });
  T(s, 'D = sowing date (D1 19 Nov, D2 26 Nov, D3 3 Dec, D4 10 Dec 2026); V = variety (V1 PM 26, V2 Pusa Vijay, V3 PM 37); number = plot', 0.45, 5.98, 12.43, 0.38, { fontSize: 12, italic: true, align: 'center', color: C.grey });

  s = slide('Inoculation and keeping the healthy plots healthy', 'Chattopadhyay et al. (2011); Pandey et al. (2013); Verma et al. (2023); Ram and Awasthi (2018)', 'inoculation only on a favourable forecast; healthy block protected by fungicide, buffer, hygiene and mock sprays – the label always comes from scoring.');
  T(s, 'Inoculation, 30 Dec 2026', 0.45, 1.45, 6.0, 0.35, { bold: true, color: C.navy, fontSize: 15 });
  vflow(s, [['Forecast check', 'morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C; else delay 2–3 days and shift all flights'], ['Inoculum', 'Delhi isolate, 1.5 × 10⁵ zoosporangia mL⁻¹, 4 h cool (zoospore release)'], ['Inoculate', 'evening; both leaf surfaces of R1–R3; water spray on the healthy block']], 0.45, 1.85, 6.0, 4.4, 0.22, { fs: 14 });
  T(s, 'Healthy block (plots 1–12)', 6.85, 1.45, 6.0, 0.35, { bold: true, color: C.navy, fontSize: 15 });
  [['Fungicide', 'Ridomil MZ 0.25% on 29 Dec (after the baseline flight), then weekly with mancozeb 0.2%'], ['Timing', 'spray the day after a flight; ≥ 5 days before the next flight'], ['Buffer and hygiene', '30 m crucifer-free buffer; healthy block first each day'], ['Monitoring', 'scored on every date; a subplot with pustules is labelled by its score']].forEach((r, i) => N(s, 6.85, 1.85 + i * 1.12, 6.03, 0.98, r[0], r[1], C.blue, C.lblue, { fs: 14 }));

  s = slide('Sensors: UAV and handheld', 'Ma et al. (2026); Feng et al. (2022); Liu et al. (2024); Welles and Norman (1991)', 'all UAV cameras are flown on the same dates over the same subplots; the ASD and ground sensors give leaf spectra, labels and physiology.');
  [['dji_rgb.png', 628, 425, 'DJI Phantom RGB'], ['micasense.jpg', 1200, 1200, 'MicaSense RedEdge-MX'], ['flir.png', 404, 364, 'FLIR Vue Pro R'], ['headwall.png', 970, 924, 'Headwall Co-Aligned HP'], ['asd.jpg', 1200, 789, 'ASD FieldSpec 4']].forEach((im, i) => {
    const x = 0.45 + i * 2.53, wmax = 2.2, hmax = 1.45; let w = wmax, h = w * im[2] / im[1]; if (h > hmax) { h = hmax; w = h * im[1] / im[2]; }
    s.addImage({ path: IMG(im[0]), x: x + (2.33 - w) / 2, y: 1.45 + (hmax - h) / 2, w, h }); T(s, im[3], x, 2.95, 2.33, 0.32, { fontSize: 13, bold: true, align: 'center', color: C.navy });
  });
  tb(s, [['Sensor', 'Bands and range', 'Ground pixel / use', 'Records'], ['RGB (DJI Phantom)', '3 bands (R, G, B)', '≈ 0.8 cm', 'colour, texture'], ['Multispectral (MicaSense RedEdge-MX)', '475, 560, 668, 717, 840 nm', '≈ 2 cm', 'bands, indices, texture'], ['Thermal (FLIR Vue Pro R)', '7.5–13.5 µm', '≈ 3.9 cm', 'canopy temperature'], ['Hyperspectral (Headwall Co-Aligned HP; Nano as back-up)', 'VNIR–SWIR 400–2500 nm; 613 → 483 usable bands', '≈ 2.2 cm', 'pigments, structure, water'], ['ASD FieldSpec 4 (leaf clip)', '350–2500 nm', 'single leaf', 'leaf spectra'], ['Canopy analyser, IRGA, laboratory', 'LAI-2200C; LI-6400; leaf samples', 'designated subplot', 'LAI, gas exchange, pigments, RWC, MSI, protein']], 0.45, 3.35, 12.43, [3.9, 3.4, 1.9, 3.23], { fs: 13, firstCol: true });

  s = slide('Season timeline of data collection 2026-27', 'Chattopadhyay et al. (2011); Pandey et al. (2013); Verma et al. (2023); Stewart-Oaten et al. (1986)', 'a baseline day before any spray or inoculation, three pre-symptomatic dates, then weekly post-symptomatic dates to 75 DAI.', 'Schedule');
  const d0 = Date.UTC(2026, 10, 12), d1 = Date.UTC(2027, 2, 20), XS = 2.75, W = 10.1;
  const X = (y, m, d) => XS + W * (Date.UTC(y, m - 1, d) - d0) / (d1 - d0);
  const rows = ['Sowing (field)', 'Baseline, inoculation', 'UAV flights + scoring + ASD', 'Confirmation leaves', 'Physiology (field)', 'Fungicide (healthy block)', 'Glasshouse'];
  rows.forEach((r, i) => { const y = 1.5 + i * 0.66; rect(s, 0.45, y, 12.43, 0.56, i % 2 ? 'FFFFFF' : 'F5F7FB', 'E1E5EE'); T(s, r, 0.5, y, 2.25, 0.56, { fontSize: 13, bold: true, valign: 'middle', color: C.navy }); });
  [[2026, 11, 15, 'Nov'], [2026, 12, 1, 'Dec'], [2027, 1, 1, 'Jan'], [2027, 2, 1, 'Feb'], [2027, 3, 1, 'Mar']].forEach(m => { const x = X(m[0], m[1], m[2]); Ln(s, x, 1.45, x, 6.15, 'C9D0DC', 0.75); T(s, m[3], x - 0.3, 6.08, 0.6, 0.28, { fontSize: 12, align: 'center', color: C.grey }); });
  const mk = (row, y, m, d, col, t, sh) => { const x = X(y, m, d), yy = 1.5 + row * 0.66; s.addShape(sh || pres.shapes.OVAL, { x: x - 0.09, y: yy + 0.2, w: 0.18, h: 0.18, fill: { color: col }, line: { color: col } }); if (t) T(s, t, x - 0.5, yy - 0.03, 1.0, 0.24, { fontSize: 10, align: 'center' }); };
  [[2026, 11, 19, 'D1'], [2026, 11, 26, 'D2'], [2026, 12, 3, 'D3'], [2026, 12, 10, 'D4']].forEach(d => mk(0, d[0], d[1], d[2], '6D4C41', d[3]));
  mk(1, 2026, 12, 29, C.g, ''); mk(1, 2026, 12, 30, C.red, '', pres.shapes.STAR_5_POINT); T(s, 'baseline 29 Dec · inoculation 30 Dec', X(2026, 12, 31) + 0.05, 1.5 + 0.66 + 0.13, 3.3, 0.3, { fontSize: 11, color: C.red });
  [[1, 1], [1, 4], [1, 7]].forEach(d => mk(2, 2027, d[0], d[1], 'E67E22')); [[1, 11], [1, 18], [1, 25], [2, 1], [2, 8], [2, 15], [2, 22], [3, 1], [3, 8], [3, 15]].forEach(d => mk(2, 2027, d[0], d[1], C.blue));
  T(s, '2, 5, 8 DAI', X(2027, 1, 1) - 0.45, 1.5 + 2 * 0.66 - 0.04, 1.1, 0.24, { fontSize: 10, color: 'E67E22' }); T(s, '12–75 DAI weekly', X(2027, 2, 8) - 0.6, 1.5 + 2 * 0.66 - 0.04, 1.6, 0.24, { fontSize: 10, color: C.blue });
  [[1, 1], [1, 4], [1, 7]].forEach(d => mk(3, 2027, d[0], d[1], C.purple)); T(s, '24 plots × 6 leaves', X(2027, 1, 9), 1.5 + 3 * 0.66 + 0.14, 2.0, 0.28, { fontSize: 11, color: C.purple });
  [[1, 7, '8'], [1, 18, '19'], [2, 8, '40'], [3, 1, '61']].forEach(d => mk(4, 2027, d[0], d[1], C.teal, d[2] + ' DAI', pres.shapes.RECTANGLE));
  for (let k = 0; k < 12; k++) { const t = Date.UTC(2026, 11, 29) + k * 7 * 86400000; if (t > Date.UTC(2027, 2, 15)) break; const dt = new Date(t); mk(5, dt.getUTCFullYear(), dt.getUTCMonth() + 1, dt.getUTCDate(), '00897B', '', pres.shapes.TRIANGLE); }
  [[2026, 11, 15], [2026, 11, 25], [2026, 12, 5], [2026, 12, 15]].forEach(d => mk(6, d[0], d[1], d[2], '6D4C41')); mk(6, 2027, 1, 4, C.red, '', pres.shapes.STAR_5_POINT);
  [[1, 3], [1, 6], [1, 9], [1, 12], [1, 16], [1, 23], [1, 30], [2, 6], [2, 13], [2, 20]].forEach(d => mk(6, 2027, d[0], d[1], C.gold)); T(s, '10 dates to 47 DAI', X(2027, 2, 22), 1.5 + 6 * 0.66 + 0.14, 1.9, 0.28, { fontSize: 11, color: C.gold });

  // field timeline table
  s = slide('Timeline of data collection – field (NePPA)', 'Ma et al. (2026); Liu et al. (2024)', '14 data dates: baseline (DAI −1), 3 pre-symptomatic and 10 post-symptomatic; physiology on 8, 19, 40 and 61 DAI.', 'Dates');
  const DT = [['29 Dec', '−1'], ['30 Dec', '0'], ['1 Jan', '2'], ['4 Jan', '5'], ['7 Jan', '8'], ['11 Jan', '12'], ['18 Jan', '19'], ['25 Jan', '26'], ['1 Feb', '33'], ['8 Feb', '40'], ['15 Feb', '47'], ['22 Feb', '54'], ['1 Mar', '61'], ['8 Mar', '68'], ['15 Mar', '75']];
  const PHY = new Set(['8', '19', '40', '61']);
  const RW = [['Inoculation', d => d === '0'], ['UAV RGB (DJI Phantom)', d => d !== '0'], ['UAV MicaSense RedEdge-MX', d => d !== '0'], ['UAV thermal (FLIR)', d => d !== '0'], ['UAV Headwall Co-Aligned HP', d => d !== '0'], ['UAV Headwall Nano (back-up)', d => d !== '0'],
    ['ASD spectroradiometer', d => d !== '0'], ['RGB digital camera', d => d !== '0'], ['Visual disease severity', d => d !== '0'], ['Confirmation leaves', d => ['2', '5', '8'].includes(d)], ['Canopy analyser (LAI)', d => PHY.has(d)], ['IRGA (gas exchange)', d => PHY.has(d)], ['Biochemical (RWC, MSI, pigments, protein)', d => PHY.has(d)]];
  const rowsT = [['Sensor / parameter'].concat(DT.map(d => d[0] + '\n' + d[1]))].concat(RW.map(r => [r[0]].concat(DT.map(d => r[1](d[1]) ? '✓' : ''))));
  tb(s, rowsT, 0.45, 1.45, 12.43, [2.98].concat(Array(15).fill(0.63)), { fs: 11, firstCol: true, center: true });

  s = slide('Ground truth: leaf scoring and the disease index (DI)', 'Conn et al. (1990); Mishra et al. (2009); Liu et al. (2024); Bock et al. (2010)', 'one DI per subplot and date from 15 graded leaves – the label of every UAV model (DI, DI class, healthy vs diseased).');
  rect(s, 0.6, 1.6, 3.4, 3.2, 'F5F7FB', C.navy, { lw: 1.5 }); rect(s, 0.85, 1.83, 2.9, 2.74, 'F5F7FB', C.grey, { dash: true });
  [[1.05, 2.0], [3.15, 2.0], [1.05, 3.95], [3.15, 3.95]].forEach(p => circle(s, p[0], p[1], 0.42, '', C.g));
  s.addShape(pres.shapes.STAR_5_POINT, { x: 2.05, y: 2.95, w: 0.5, h: 0.5, fill: { color: C.purple }, line: { color: C.purple } });
  T(s, '5 tagged plants per subplot: centre (★ = ASD plant) + 4 corners; leaves L3, L5 and the lowest green leaf; both surfaces', 0.45, 4.9, 3.7, 1.3, { fontSize: 13, italic: true, align: 'center', color: C.grey });
  tb(s, [['Grade / class', 'Leaf area with pustules', 'Subplot DI for the class', 'Class'], ['0', '0', 'DI = 0', 'healthy'], ['1', '1–5%', '0 < DI ≤ 5', 'very low'], ['3', '6–10%', '5 < DI ≤ 10', 'low'], ['5', '11–25%', '10 < DI ≤ 25', 'moderate'], ['7', '26–50%', '25 < DI ≤ 50', 'high'], ['9', '> 50%', 'DI > 50', 'very high']], 4.4, 1.6, 8.48, [1.7, 2.4, 2.4, 1.98], { fs: 14, center: true });
  N(s, 4.4, 4.85, 8.48, 1.35, 'Disease index of a subplot', 'DI (%) = Σ(grade × number of leaves) / (9 × 15) × 100   (Mishra et al., 2009); key with area diagrams of Conn et al. (1990)', C.navy, 'F5F7FB');

  s = slide('Other field data: ASD leaves, physiology, weather, confirmation leaves', 'Tian et al. (2021); Mishra et al. (2009); Chattopadhyay et al. (2011); Bohnenkamp et al. (2021)', 'leaf spectra for the leaf-level analysis, physiology to explain the sensor signals, station weather for epidemiology, confirmation leaves for the pre-symptomatic labels.', 'Use');
  [['ASD leaf spectra', 'leaf clip on the 3 graded leaves of the centre plant of every subplot; 2 readings per leaf; ViewSpec splice correction; 576 leaves per date (7488 in 13 dates)', C.purple, C.lpurple],
   ['Physiology (4 dates)', '8, 19, 40, 61 DAI; designated subplot of each plot: chlorophyll a, b, carotenoids, anthocyanin, protein, RWC, MSI, gas exchange (IRGA), LAI (canopy analyser)', C.teal, C.lteal],
   ['Station weather', 'IARI observatory, daily: Tmax, Tmin, RH I, RH II, rainfall, fog, sunshine – station data only, no microclimate', C.gold, C.lgold],
   ['Confirmation leaves', '2, 5, 8 DAI; 6 untagged border-row leaves per plot from 12 healthy + 12 R1 plots; microscope and moist box', C.blue, C.lblue]].forEach((r, i) => N(s, 0.45 + (i % 2) * 6.3, 1.5 + Math.floor(i / 2) * 2.45, 6.13, 2.25, r[0], r[1], r[2], r[3], { fs: 14 }));

  s = slide('Labels: three tasks and two pre-symptomatic groups', 'Tian et al. (2021); Lv et al. (2023); Mandal et al. (2023)', 'post-symptomatic samples get three labels from the DI; pre-symptomatic subplots are only healthy or later-infected – all others are not used.');
  T(s, 'Post-symptomatic dates (12–75 DAI)', 0.45, 1.45, 6.0, 0.35, { bold: true, color: C.navy, fontSize: 15 });
  [['Task A', 'healthy (DI = 0) vs diseased (DI > 0)', C.g], ['Task B', 'DI class 0, 1, 3, 5, 7, 9', C.blue], ['Task C', 'DI (%) – regression', C.purple]].forEach((r, i) => N(s, 0.45, 1.9 + i * 1.3, 5.9, 1.12, r[0], r[1], r[2], 'FFFFFF', { fs: 14 }));
  Ln(s, 6.65, 1.5, 6.65, 6.2, 'C9D0DC', 1);
  T(s, 'Pre-symptomatic dates (2, 5, 8 DAI)', 6.9, 1.45, 6.0, 0.35, { bold: true, color: C.purple, fontSize: 15 });
  N(s, 6.9, 1.9, 5.98, 1.25, 'Healthy', 'subplot of a non-inoculated plot; no pustules on any date (both leaf surfaces); confirmation leaves negative', C.blue, C.lblue, { fs: 14 });
  N(s, 6.9, 3.3, 5.98, 1.25, 'Later-infected', 'inoculated subplot without pustules on 2, 5, 8 DAI that shows pustules later (after the latent period)', C.red, C.lred, { fs: 14 });
  N(s, 6.9, 4.7, 5.98, 1.4, 'Not used', 'all other subplots (e.g. inoculated subplots that never show pustules); no spray-effect check', C.grey, C.lgrey, { fs: 14 });

  s = slide('Farmers\' fields: independent test data (GPS and coloured flags)', 'Ma et al. (2026); Yuan et al. (2025); Liu et al. (2026a)', 'flagged patches link ground grades to the UAV pixels; these data only test the frozen IARI models.', 'Use');
  hflow(s, [['Choose patches', '8–10 fields; patches of every DI class (2.5 m × 1.75 m)', C.g, C.lt], ['Grade', '5 plants, leaves L3, L5, LL → patch DI → class', C.g, C.lt], ['Flag + GPS', 'flag of the class colour; RTK GNSS', C.gold, C.lgold], ['Fly', 'four cameras, IARI settings, 2–3 dates', C.blue, C.lblue], ['Test', 'patch features → frozen models', C.red, C.lred]], 0.45, 1.5, 12.43, 1.75, 0.25, { fs: 14 });
  [['class 0 (DI = 0)', 'no flag', 'FFFFFF'], ['class 1 (0–5)', 'white', 'FFFFFF'], ['class 3 (5–10)', 'yellow', 'FDD835'], ['class 5 (10–25)', 'blue', '1E88E5'], ['class 7 (25–50)', 'orange', 'FB8C00'], ['class 9 (> 50)', 'red', 'E53935']].forEach((f, i) => {
    const x = 0.45 + i * 2.08; Ln(s, x + 0.25, 3.7, x + 0.25, 5.0, '6D4C41', 2.5);
    if (i > 0) s.addShape(pres.shapes.RIGHT_TRIANGLE, { x: x + 0.27, y: 3.7, w: 0.7, h: 0.45, flipV: true, fill: { color: f[2] }, line: { color: '595959', width: 0.75 } });
    T(s, f[0], x + 0.5, 4.25, 1.6, 0.35, { fontSize: 13, bold: true }); T(s, f[1], x + 0.5, 4.6, 1.6, 0.35, { fontSize: 13, italic: true, color: C.grey });
  });
  T(s, 'Method of Ma et al. (2026): 5 levels, 4 colours, 3 × 3-pixel ROI; here 6 DI classes (orange added) and a subplot-size patch, because the models use subplot means.', 0.45, 5.4, 12.43, 0.7, { fontSize: 13, italic: true, color: C.grey });

  s = slide('Glasshouse experiment (pot study)', 'Mishra et al. (2009); Dev et al. (2019); Baranowski et al. (2015)', 'moisture can be maintained in the glasshouse to induce the disease; one plant per pot is one sample (plant level).', 'Purpose');
  s.addImage({ path: IMG('g19_pot_layout.png'), x: 0.45, y: 1.5, w: 7.9, h: 3.32, sizing: { type: 'contain', w: 7.9, h: 3.32 } });
  [['Place', 'glasshouse, Division of Plant Pathology, IARI'], ['Treatments', '4 sowing dates (10-day intervals) × 3 varieties = 12'], ['Pots', '48 = 36 inoculated (R1–R3) + 12 healthy (isolation compartment); one plant each'], ['Inoculation', '4 Jan 2027 (50, 40, 30, 20 DAS); 10-µL droplets, 1.5 × 10⁵ mL⁻¹, adaxial surface'], ['Conditions', 'polythene cover 3 days; RH 80–90%; about 19 °C']].forEach((r, i) => N(s, 8.6, 1.5 + i * 0.97, 4.28, 0.88, r[0], r[1], C.gold, C.lgold, { fs: 12 }));
  T(s, 'Sowing: D1 15 Nov · D2 25 Nov · D3 5 Dec · D4 15 Dec 2026; varieties PM 26, Pusa Vijay, PM 37; pot code DxVy = sowing date x, variety y.', 0.45, 5.0, 7.9, 0.8, { fontSize: 13, italic: true, color: C.grey });

  s = slide('Timeline of data collection – glasshouse', 'Mahlein et al. (2019); Veys et al. (2019)', '10 dates: −1, 2, 5, 8 DAI, then every 7 days to 47 DAI (same intervals as the UAV); physiology on 8, 19, 33 and 47 DAI.', 'Dates');
  const GD = [['3 Jan', '−1'], ['4 Jan', '0'], ['6 Jan', '2'], ['9 Jan', '5'], ['12 Jan', '8'], ['16 Jan', '12'], ['23 Jan', '19'], ['30 Jan', '26'], ['6 Feb', '33'], ['13 Feb', '40'], ['20 Feb', '47']];
  const GP = new Set(['8', '19', '33', '47']);
  const GR = [['Inoculation (droplets)', d => d === '0'], ['RGB (digital camera)', d => d !== '0'], ['Multispectral (MicaSense)', d => d !== '0'], ['Thermal (FLIR)', d => d !== '0'], ['Hyperspectral image (Nano line scan)', d => d !== '0'], ['ASD spectroradiometer', d => d !== '0'], ['Visual disease severity', d => d !== '0'], ['IRGA (gas exchange)', d => GP.has(d)], ['RWC, MSI, Chl a, b, carotenoid, anthocyanin, protein', d => GP.has(d)]];
  tb(s, [['Sensor / parameter'].concat(GD.map(d => d[0] + '\n' + d[1]))].concat(GR.map(r => [r[0]].concat(GD.map(d => r[1](d[1]) ? '✓' : '')))), 0.45, 1.5, 12.43, [3.73].concat(Array(11).fill(0.79)), { fs: 13, firstCol: true, center: true });

  s = slide('Data inventory and division into training and test', 'Ma et al. (2026); Roberts et al. (2017); Bijlwan et al. (2025)', '15 test plots (4 healthy + 11 inoculated) are fixed before the first flight and used once; everything else is learned on the 33 training plots.', 'Rule');
  tb(s, [['Data set', 'Dates', 'Samples', 'Training (33 plots)', 'Test (15 plots)'], ['UAV, post-symptomatic (per camera)', '10 dates, 12–75 DAI', '1920 subplot-dates', '1320', '600'], ['UAV, pre-symptomatic (per camera)', '2, 5, 8 DAI', '576 subplot-dates', '396 (max.)', '180 (max.)'], ['UAV, baseline', 'DAI −1', '192 subplots', '132', '60'],
    ['Leaf grades → subplot DI', '13 dates', '2880 grades per date', '–', '–'], ['ASD leaf spectra', '13 dates', '7488 leaves', '5148', '2340'], ['Physiology (11 parameters)', '4 dates', '48 per parameter and date', '–', '–'], ['Glasshouse plants (post-symptomatic)', '6 dates', '288 plant-dates', '198 (33 pots)', '90 (15 pots)'], ['Farmers\' fields', '2–3 dates', '≥ 300 patch-dates', 'not used', 'all (independent test)']], 0.45, 1.5, 12.43, [3.9, 2.2, 2.6, 1.9, 1.83], { fs: 14, firstCol: true });
}
module.exports = { intro, datacollection };
