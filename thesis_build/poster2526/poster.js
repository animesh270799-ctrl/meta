// A0 portrait poster (33.11 x 46.81 in) for the ISAP National Seminar AIAB, 21-23 January 2027, ICAR-NBSS&LUP Nagpur.
// Content: ASD 2025-26 leaf-level analysis of white rust (updated methodology, steps L1-L7). Real results only (asdL2/out).
// Build: NODE_PATH=/home/user/meta/thesis_build/leaf/node_modules node poster.js
const path = require('path');
const pptxgen = require('pptxgenjs');
const { applyTheme } = require('/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts/apply_theme.js');

const F = 'Times New Roman';
const THEME = { name: 'White rust ASD poster ISAP 2027', headFontFace: F, bodyFontFace: F,
  colors: { dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '1F3864', lt2: 'F3F5F9', accent1: '1F3864', accent2: 'C0392B', accent3: '2E7D32', accent4: 'B7791F', accent5: 'D6E0EE', accent6: '5B2C83', hlink: '1F4E79', folHlink: '5B2C83' } };
const pres = new pptxgen();
pres.defineLayout({ name: 'A0P', width: 33.11, height: 46.81 }); pres.layout = 'A0P';
pres.theme = { headFontFace: F, bodyFontFace: F };
pres.title = 'Leaf-level hyperspectral detection and grading of white rust in Indian mustard – poster'; pres.author = 'Animesh Panda';
const C = pres.SchemeColor;
const NAVY = C.accent1, RED = C.accent2, GREEN = C.accent3, GOLD = C.accent4, PALE = C.accent5, BAND = C.background2, TXT = C.text1, WHITE = C.background1;
const W = 33.11, H = 46.81, M = 0.8, GUT = 0.6, CW = (W - 2 * M - 2 * GUT) / 3;
const X = [M, M + CW + GUT, M + 2 * (CW + GUT)];
const FIG = path.join(__dirname, 'fig');
const BODY = 26, CAP = 21;

pres.defineSlideMaster({ title: 'POSTER', background: { color: WHITE }, objects: [
  { rect: { x: 0, y: 0, w: W, h: 4.95, fill: { color: NAVY } } },
  { rect: { x: 0, y: 4.95, w: W, h: 0.85, fill: { color: PALE } } },
  { placeholder: { options: { name: 'title', type: 'title', x: M, y: 0.3, w: W - 2 * M, h: 2.6, fontSize: 68, bold: true, color: WHITE, fontFace: F, valign: 'middle', align: 'center' }, text: '' } }] });

pres.addSection({ title: 'Poster' });
const s = pres.addSlide({ masterName: 'POSTER', sectionTitle: 'Poster' });
let oid = 0; const nm = (p) => p + '_' + (++oid);

// ---------- helpers ----------
function rich(str, base = {}) {
  const out = [];
  String(str).split(/(\*\*[^*]+\*\*|__[^_]+__)/).forEach(p => {
    if (!p) return;
    if (p.startsWith('**')) out.push({ text: p.slice(2, -2), options: Object.assign({}, base, { bold: true }) });
    else if (p.startsWith('__')) out.push({ text: p.slice(2, -2), options: Object.assign({}, base, { italic: true }) });
    else out.push({ text: p, options: Object.assign({}, base) });
  });
  return out;
}
function T(text, x, y, w, h, o = {}) {
  const runs = typeof text === 'string' ? rich(text) : text;
  s.addText(runs, Object.assign({ x, y, w, h, fontFace: F, fontSize: BODY, color: TXT, valign: 'top', isTextBox: true, margin: 0.05, objectName: nm('text') }, o));
}
function BL(items, x, y, w, h, o = {}) {
  const runs = [];
  items.forEach((t, i) => {
    const parts = rich(t); const last = i === items.length - 1;
    parts.forEach((p, j) => {
      const op = Object.assign({}, j === 0 ? (o.num ? { bullet: { type: 'number', indent: 34 } } : { bullet: { indent: 30 } }) : {}, p.options);
      if (j === 0) op.paraSpaceAfter = o.ps === undefined ? 8 : o.ps;
      if (p.options.bold) op.color = o.lead || NAVY;
      if (j === parts.length - 1 && !last) op.breakLine = true;
      runs.push({ text: p.text, options: op });
    });
  });
  s.addText(runs, { x, y, w, h, fontFace: F, fontSize: o.fs || BODY, color: TXT, valign: 'top', isTextBox: true, margin: 0.06, objectName: nm('bullets') });
}
// section heading: navy rounded bar with a numbered circle (poster motif)
function HEAD(n, text, x, y, w = CW) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.9, fill: { color: NAVY }, line: { color: NAVY }, rectRadius: 0.12, objectName: nm('head') });
  s.addShape(pres.shapes.OVAL, { x: x + 0.12, y: y + 0.08, w: 0.74, h: 0.74, fill: { color: WHITE }, line: { color: WHITE }, objectName: nm('headnum') });
  T(String(n), x + 0.12, y + 0.08, 0.74, 0.74, { fontSize: 34, bold: true, color: NAVY, align: 'center', valign: 'middle', margin: 0 });
  T(text, x + 1.05, y, w - 1.15, 0.9, { fontSize: 40, bold: true, color: WHITE, valign: 'middle', margin: 0 });
}
function IMG(file, x, y, w, ratio, alt) {
  const h = w / ratio;
  s.addImage({ path: path.join(FIG, file), x, y, w, h, altText: alt, objectName: nm('fig') });
  return y + h;
}
function CAPT(text, x, y, w, h = 0.72) { T(text, x, y, w, h, { fontSize: CAP, italic: true, color: '404040' }); return y + h; }
function TILE(big, small, x, y, w, h, col, bf = 50) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: BAND }, line: { color: col, width: 2.5 }, rectRadius: 0.12, objectName: nm('tile') });
  T(big, x, y + 0.08, w, h * 0.52, { fontSize: bf, bold: true, color: col, align: 'center', valign: 'middle', margin: 0 });
  T(small, x + 0.1, y + h * 0.56, w - 0.2, h * 0.42, { fontSize: 19, color: TXT, align: 'center', valign: 'top', margin: 0 });
}

// ---------- header ----------
s.addText([{ text: 'Leaf-level hyperspectral detection and severity grading of white rust (' }, { text: 'Albugo\u00A0candida', options: { italic: true } }, { text: ') in Indian mustard using machine learning' }], { placeholder: 'title' });
T('Animesh Panda', M, 3.0, W - 2 * M, 0.8, { fontSize: 44, bold: true, color: WHITE, align: 'center', valign: 'middle' });
T('Division of Agricultural Physics, ICAR-Indian Agricultural Research Institute, New Delhi 110 012', M, 3.85, W - 2 * M, 0.7, { fontSize: 32, color: 'D6DCE5', align: 'center', valign: 'middle' });
T('National Seminar on Agrophysical Innovations for Atmanirbhar Bharat (AIAB) · 21–23 January 2027 · ICAR-NBSS&LUP, Nagpur · Theme 3: Geospatial Technologies & Remote Sensing',
  M, 4.95, W - 2 * M, 0.85, { fontSize: 26, color: NAVY, bold: true, align: 'center', valign: 'middle' });

const Y0 = 6.25, YB = 40.85 - 0.15;

// ---------- column 1 ----------
let x = X[0], y = Y0;
HEAD(1, 'Introduction', x, y); y += 1.05;
BL(['Indian mustard is the third most important oilseed crop in the world (Verma et al., 2023); white rust (__Albugo candida__) is one of its major diseases in India (Sanjana Veni et al., 2024).',
  'Visual grading with area diagrams (Conn et al., 1990) is slow, subjective and limited to small areas.',
  'Infection changes leaf pigments, cell structure and water, which alter reflectance in the visible, red-edge, NIR and SWIR regions (Mahlein et al., 2010; Lv et al., 2023).',
  'A leaf-level spectral library is the first step towards UAV and satellite mapping of the disease.'], x, y, CW, 4.9, { fs: 28 });
y += 5.15;
HEAD(2, 'Objectives', x, y); y += 1.05;
BL(['Describe the leaf spectral response to six white rust grades.',
  'Select sensitive wavelengths, indices and a White Rust Index (WRI).',
  'Test machine-learning and network models for detection, six-grade classification and grade regression.'], x, y, CW, 3.2, { num: true, fs: 28 });
y += 3.45;
HEAD(3, 'Materials and methods', x, y); y += 1.1;
const tw = (CW - 3 * 0.2) / 4;
[['48', 'plots (12 protected, 36 unsprayed)', GREEN], ['3 × 4', 'varieties × sowing dates', NAVY], ['4', 'ASD dates, Feb–Mar 2026', GOLD], ['2255', 'graded leaf spectra', RED]]
  .forEach((t, i) => TILE(t[0], t[1], x + i * (tw + 0.2), y, tw, 1.95, t[2]));
y += 2.1;
BL(['**Field trial** ICAR-IARI, 2025-26: block C (plots 1–12) protected with fungicide; R1–R3 (plots 13–48) unsprayed, natural infection.',
  '**Sowings** 9 Dec, 18 Dec, 27 Dec 2025 and 9 Jan 2026.',
  '**ASD FieldSpec** leaf clip, 350–2500 nm; leaves L3, L5 and the lowest green leaf; 11 Feb, 24 Feb, 3 Mar and 13 Mar 2026.',
  '**Grades** 0, 1, 3, 5, 7, 9 with the area key of Conn et al. (1990).',
  '**Tasks** A: healthy vs diseased; B: six grades; C: grade as a number.'], x, y, CW, 3.6, { fs: 24, ps: 6 });
y += 3.75;
// native workflow (L1-L7)
const steps = [
  ['L1', 'Leaf table and checks: 2339 spectra read → 2255 kept'],
  ['L2', 'Split by plot: 33 training plots (1571 leaves), 15 test plots (684); GroupKFold(3) (Roberts et al., 2017)'],
  ['L3', 'Savitzky–Golay smoothing (11, 2), 400–2400 nm, first derivative, 5-nm bands (Savitzky and Golay, 1964)'],
  ['L4', 'Spectral indices, red-edge parameters, continuum removal (Kokaly and Clark, 1999)'],
  ['L5', 'R² maps → SHAP-CARS bands, WRI, ReliefF, VIF → disease-specific feature set (DSF); JM distance (Li et al., 2009)'],
  ['L6', 'SVM, RF, k-NN, PLS with SFFS; DNN-F1, DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto (Pudil et al., 1994; Ma et al., 2026)'],
  ['L7', 'Test leaves predicted once; macro-F1, QWK, within-one-grade, R²; 95% CI from 2000 plot resamples (Cross et al., 2024)']];
const bh = 1.22, bg = 0.2;
steps.forEach((st, i) => {
  const by = y + i * (bh + bg);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 1.15, y: by, w: CW - 1.15, h: bh, fill: { color: BAND }, line: { color: NAVY, width: 1.5 }, rectRadius: 0.1, objectName: nm('step') });
  s.addShape(pres.shapes.OVAL, { x, y: by + (bh - 0.95) / 2, w: 0.95, h: 0.95, fill: { color: i < 4 ? NAVY : (i === 4 ? GOLD : RED) }, line: { color: WHITE }, objectName: nm('stepnum') });
  T(st[0], x, by + (bh - 0.95) / 2, 0.95, 0.95, { fontSize: 28, bold: true, color: WHITE, align: 'center', valign: 'middle', margin: 0 });
  T(st[1], x + 1.3, by, CW - 1.4, bh, { fontSize: 22, valign: 'middle', margin: 0.02 });
  if (i < steps.length - 1) s.addShape(pres.shapes.LINE, { x: x + 0.475, y: by + (bh + 0.95) / 2, w: 0, h: bg + (bh - 0.95), line: { color: NAVY, width: 2.5, endArrowType: 'triangle' }, objectName: nm('arrow') });
});
y += steps.length * (bh + bg) - bg + 0.2;
y = IMG('p1_grades.png', x, y, CW, 2630 / 1504, 'Number of leaves of each grade on each sampling date');
CAPT('Fig. 1. Leaves of each grade on each date: disease rises from 11 Feb to 13 Mar 2026.', x, y, CW);

// ---------- column 2 ----------
x = X[1]; y = Y0;
HEAD(4, 'Results I · leaf spectral response', x, y); y += 1.1;
const tw2 = (CW - 3 * 0.2) / 4;
[['+45%', 'red reflectance (680 nm), grade 9', RED], ['+50–70%', 'water bands (1450, 1950 nm)', GOLD], ['−9%', 'NIR reflectance (800 nm)', NAVY], ['−7.6 nm', 'red-edge position (709.0 → 701.4)', GREEN]]
  .forEach((t, i) => TILE(t[0], t[1], x + i * (tw2 + 0.2), y, tw2, 1.95, t[2], 40));
y += 2.15;
y = IMG('p2a_spectra.png', x, y, CW, 2610 / 1551, 'Mean leaf reflectance of each grade, 400 to 2400 nm');
y = CAPT('Fig. 2. Mean reflectance of each leaf grade (2255 leaves).', x, y, CW, 0.55);
y = IMG('p2b_diff.png', x, y + 0.25, CW, 2635 / 1553, 'Percentage difference of each grade from grade 0');
y = CAPT('Fig. 3. Difference from healthy leaves: red and water bands rise, NIR falls with the grade.', x, y, CW);
y = IMG('p3_rededge.png', x, y + 0.25, CW, 2670 / 1440, 'First-derivative red edge and red-edge position by grade');
y = CAPT('Fig. 4. Red edge: the first-derivative peak falls and the red-edge position (REP, ±95% CI) shifts to shorter wavelengths.', x, y, CW);
y = IMG('p4_corr.png', x, y + 0.25, CW, 2693 / 1458, 'Pearson correlation of reflectance, first derivative and continuum-removed spectra with the grade');
y = CAPT('Fig. 5. Correlation with the grade (training leaves): the first derivative is the most sensitive.', x, y, CW);
BL(['Diseased leaves reflect more in the red and water bands (pigment and water loss) and less in the NIR (damaged mesophyll) (Mahlein et al., 2010).',
  'REP of grade 9 lay 1.2–8.5 nm below grade 0 in all 13 panels (leaf positions, stages, varieties, dates).',
  'Band depth of the continuum-removed spectrum falls with the grade in every absorption region (561–750 nm: 0.79 → 0.68).',
  'No band reached |r| > 0.65: single leaf grades overlap in their spectra.'], x, y + 0.2, CW, YB - y - 0.2, { fs: 26, ps: 8 });

// ---------- column 3 ----------
x = X[2]; y = Y0;
HEAD(5, 'Results II · sensitive features', x, y); y += 1.05;
BL(['**474 candidate features → 38 optimal wavelengths** (SHAP-CARS), all first-derivative: green 525–595, red edge 645–870, 915–1095, 1190–1465 and 1725–1820 nm.',
  '**WRI** = (R780 − R830)/(R780 + R830), r = −0.59 with the grade.',
  '**DSF**: 17, 16 and 16 features for tasks A, B and C; the water-band position near 1940 nm (continuum removal) is kept in every task.'], x, y, CW, 2.75, { fs: 25, ps: 6 });
y += 2.8;
const jw = 6.5;
const jy = IMG('p5_jm.png', x, y, jw, 1995 / 1671, 'Jeffries-Matusita distance between leaf grades');
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + jw + 0.2, y: y + 0.2, w: CW - jw - 0.2, h: jy - y - 0.4, fill: { color: BAND }, line: { color: NAVY, width: 1.5 }, rectRadius: 0.12, objectName: nm('jmbox') });
T([{ text: 'Separability (JM, 0–2)', options: { bold: true, color: NAVY, breakLine: true } },
  { text: '0 vs 9: 1.94', options: { bold: true, color: GREEN, breakLine: true } }, { text: 'near-complete', options: { breakLine: true } },
  { text: '0 vs 1: 1.39', options: { bold: true, color: GOLD, breakLine: true } }, { text: 'early infection seen', options: { breakLine: true } },
  { text: 'neighbours: 0.51–0.93', options: { bold: true, color: RED, breakLine: true } }, { text: 'poorly separated' }],
  x + jw + 0.35, y + 0.35, CW - jw - 0.5, jy - y - 0.7, { fontSize: 22, valign: 'middle' });
y = CAPT('Fig. 6. Jeffries–Matusita distance between grades (training leaves).', x, jy, CW, 0.55);
y += 0.15;
HEAD(6, 'Results III · leaf models', x, y); y += 1.1;
const th = { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 22, align: 'center', valign: 'middle' };
const td = (t, o = {}) => ({ text: t, options: Object.assign({ fontSize: 22, valign: 'middle', color: TXT }, o) });
s.addTable([
  [{ text: 'Task', options: th }, { text: 'Best', options: th }, { text: 'Main metric (95% CI)', options: th }, { text: 'Other metrics', options: th }],
  [td('A · healthy vs diseased'), td('SVM', { bold: true, color: RED, align: 'center' }), td('macro-F1 0.845 (0.791–0.897)'), td('OA 0.876; AUC 0.941')],
  [td('B · six grades'), td('RF', { bold: true, color: RED, align: 'center' }), td('macro-F1 0.375 (0.332–0.413)'), td('within one grade 0.798; QWK 0.676')],
  [td('C · grade score'), td('RF', { bold: true, color: RED, align: 'center' }), td('R² 0.504 (0.400–0.589)'), td('RMSE 1.93; RPD 1.42')]],
  { x, y, w: CW, colW: [2.6, 0.95, 3.35, 3.2], rowH: [0.6, 0.85, 0.85, 0.85], fontFace: F, border: { type: 'solid', color: 'BFBFBF', pt: 1 }, fill: { color: WHITE }, margin: 0.06, objectName: nm('table') });
y += 3.3;
y = IMG('p6_models.png', x, y, CW, 2940 / 1751, 'Test metric of every model for the three tasks');
y = CAPT('Fig. 7. Test results of all models (bars ±95% CI; red = best; dark = machine learning, light = networks).', x, y, CW);
y = IMG('p7_confusion.png', x, y + 0.05, CW, 2511 / 1477, 'Confusion matrices of the best models for tasks A and B');
y = CAPT('Fig. 8. Confusion matrices, 684 test leaves (H = healthy, D = diseased).', x, y, CW, 0.5);
y = IMG('p8_strata.png', x, y + 0.1, CW, 2648 / 1082, 'Task A macro-F1 of SVM by leaf position, growth stage and variety');
y = CAPT('Fig. 9. Task A (SVM) by leaf position, growth stage and variety.', x, y, CW, 0.5);
BL(['SVM: sensitivity 0.877, specificity 0.871; 74% of grade-1 leaves detected.',
  'Exact grade 43%, within one grade 80% (as in Cross et al., 2024); networks did not beat SVM.'], x, y + 0.1, CW, YB - y - 0.1, { fs: 25, ps: 6 });

// ---------- conclusions band ----------
const CY = 40.85, CH = 2.8;
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: CY, w: W - 2 * M, h: CH, fill: { color: NAVY }, line: { color: NAVY }, rectRadius: 0.15, objectName: nm('concl') });
T('Conclusions', M + 0.3, CY + 0.1, 4.2, CH - 0.2, { fontSize: 46, bold: true, color: WHITE, valign: 'middle', align: 'center' });
const cons = [
  'A single ASD leaf-clip spectrum detects white rust reliably (SVM macro-F1 0.845, AUC 0.941).',
  'The white rust signature: red and water reflectance rise, NIR falls, red edge shifts 7.6 nm to the blue; first derivatives are most sensitive.',
  'Neighbouring grades overlap (JM 0.51–0.93): exact grading 43%, but 80% of leaves within one grade.',
  'The selected bands and the WRI (780, 830 nm) guide band choice for UAV hyperspectral mapping in 2026-27.'];
const cx0 = M + 4.7, cw = (W - 2 * M - 4.9 - 3 * 0.25) / 4;
cons.forEach((t, i) => {
  const cx = cx0 + i * (cw + 0.25);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y: CY + 0.25, w: cw, h: CH - 0.5, fill: { color: WHITE }, line: { color: WHITE }, rectRadius: 0.1, objectName: nm('conc') });
  s.addShape(pres.shapes.OVAL, { x: cx + 0.15, y: CY + 0.45, w: 0.7, h: 0.7, fill: { color: [GREEN, RED, GOLD, NAVY][i] }, line: { color: WHITE }, objectName: nm('concnum') });
  T(String(i + 1), cx + 0.15, CY + 0.45, 0.7, 0.7, { fontSize: 30, bold: true, color: WHITE, align: 'center', valign: 'middle', margin: 0 });
  T(t, cx + 0.95, CY + 0.3, cw - 1.05, CH - 0.6, { fontSize: 24, valign: 'middle' });
});

// ---------- references and acknowledgement ----------
const RY = 44.0;
s.addShape(pres.shapes.LINE, { x: M, y: RY - 0.1, w: W - 2 * M, h: 0, line: { color: NAVY, width: 2 }, objectName: nm('refline') });
const refs = [
  'Conn, K.L. et al. (1990). Canadian Plant Disease Survey 70(1), 19–22.',
  'Cross, J.F. et al. (2024). Frontiers in Plant Science 15, 1429879.',
  'Kokaly, R.F., Clark, R.N. (1999). Remote Sens. Environ. 67, 267–287.',
  'Li, H. et al. (2009). Analytica Chimica Acta 648(1), 77–84.',
  'Lv, Z. et al. (2023). Precision Agriculture 24, 1593–1618.',
  'Ma, J. et al. (2026). IAENG Int. J. Applied Mathematics 56(11), 5380–5398.',
  'Mahlein, A.-K. et al. (2010). Precision Agriculture 11(4), 413–431.',
  'Pudil, P. et al. (1994). Pattern Recognition Letters 15(11), 1119–1125.',
  'Roberts, D.R. et al. (2017). Ecography 40(8), 913–929.',
  'Sanjana Veni, D.V.N.D. et al. (2024). Pharma Innovation J. 13(4), 45–50.',
  'Savitzky, A., Golay, M.J.E. (1964). Analytical Chemistry 36(8), 1627–1639.',
  'Verma, P.K. et al. (2023). Int. J. Stat. Appl. Math. 8(5S), 01–05.'];
T('Key references', M, RY, 4.2, 0.5, { fontSize: 24, bold: true, color: NAVY, margin: 0 });
const rw = (W - 2 * M - 7.3) / 3;
[0, 1, 2].forEach(k => {
  const runs = refs.slice(k * 4, k * 4 + 4).map((r, i) => ({ text: r, options: { breakLine: i < 3, paraSpaceAfter: 4 } }));
  T(runs, M + k * (rw + 0.15), RY + 0.55, rw, 1.8, { fontSize: 18, color: '404040', margin: 0 });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: W - M - 6.9, y: RY + 0.05, w: 6.9, h: 1.95, fill: { color: BAND }, line: { color: NAVY, width: 1.5 }, rectRadius: 0.1, objectName: nm('ack') });
T([{ text: 'Acknowledgement', options: { bold: true, color: NAVY, fontSize: 23, breakLine: true } },
  { text: 'Division of Agricultural Physics, ICAR-IARI, New Delhi, for the field trial and the ASD FieldSpec facility. Ph.D. research: AI-based multimodal UAV sensing of white rust in mustard.', options: { fontSize: 20 } }],
  W - M - 6.75, RY + 0.15, 6.6, 1.8, { margin: 0, valign: 'top' });

(async () => {
  const out = path.join(__dirname, '..', 'outputs', 'White_rust_ASD_2025-26_poster_ISAP2027.pptx');
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  const JSZip = require('jszip'); const fs = require('fs');
  const zip = await JSZip.loadAsync(fs.readFileSync(out), { createFolders: false }); let fixed = 0;
  for (const f of Object.keys(zip.files).filter(n => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let xml = await zip.file(f).async('string');
    xml = xml.replace(/<a:p>([\s\S]*?)<\/a:p>/g, (m, inner) => {
      let first = true;
      const body = inner.replace(/<a:pPr\b[^>]*?(?:\/>|>[\s\S]*?<\/a:pPr>)/g, (pp) => { if (first) { first = false; return pp; } fixed++; return ''; });
      return '<a:p>' + body + '</a:p>';
    });
    zip.file(f, xml, { createFolders: false });
  }
  fs.writeFileSync(out, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  console.log('written', out, '| extra paragraph properties removed:', fixed);
})();
