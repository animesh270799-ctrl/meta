// A0 portrait poster (33.11 x 46.81 in) for the ISAP National Seminar AIAB, 21-23 January 2027, ICAR-NBSS&LUP Nagpur.
// Content: ASD 2025-26 leaf-level analysis of white rust (updated methodology, steps L1-L7). Real results only (asdL2/out).
// Layout v3: header; full-width band (Introduction + Objectives | methodology workflow flow chart); four balanced columns
// (6 figures, 7 tables, a key-findings box per results column); conclusions band; references.
// Build: python3 figs_poster.py && NODE_PATH=/home/user/meta/thesis_build/leaf/node_modules node poster.js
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
const NAVY = C.accent1, RED = C.accent2, GREEN = C.accent3, GOLD = C.accent4, PALE = C.accent5, PURPLE = C.accent6, BAND = C.background2, TXT = C.text1, WHITE = C.background1;
const BLUE = '1F4E79', TEAL = '1D6B6B', GREY = '404040';
const W = 33.11, H = 46.81, M = 0.7, GUT = 0.45, CW = (W - 2 * M - 3 * GUT) / 4;
const X = [0, 1, 2, 3].map(i => M + i * (CW + GUT));
const FIG = path.join(__dirname, 'fig');
const BODY = 22, CAP = 18;
const HB = 4.3, SB = 0.75;           // header band, seminar strip
const BY = HB + SB + 0.35, BH = 7.2; // top band (introduction | workflow)
const CY = BY + BH + 0.35;           // columns start
const KY = 40.5, KH = 3.25;          // conclusions band
const YB = KY - 0.2;                 // columns end
const RY = KY + KH + 0.3;            // references

pres.defineSlideMaster({ title: 'POSTER', background: { color: WHITE }, objects: [
  { rect: { x: 0, y: 0, w: W, h: HB, fill: { color: NAVY } } },
  { rect: { x: 0, y: HB, w: W, h: SB, fill: { color: PALE } } },
  { placeholder: { options: { name: 'title', type: 'title', x: M, y: 0.2, w: W - 2 * M, h: 2.35, fontSize: 66, bold: true, color: WHITE, fontFace: F, valign: 'middle', align: 'center' }, text: '' } }] });
pres.addSection({ title: 'Poster' });
let s = pres.addSlide({ masterName: 'POSTER', sectionTitle: 'Poster' });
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
  s.addText(runs, Object.assign({ x, y, w, h, fontFace: F, fontSize: BODY, color: TXT, valign: 'top', isTextBox: true, margin: 0.04, objectName: nm('text') }, o));
}
function BL(items, x, y, w, h, o = {}) {
  const runs = [];
  items.forEach((t, i) => {
    const parts = rich(t); const last = i === items.length - 1;
    parts.forEach((p, j) => {
      const op = Object.assign({}, j === 0 ? (o.num ? { bullet: { type: 'number', indent: 28 } } : { bullet: { indent: 24 } }) : {}, p.options);
      if (j === 0) op.paraSpaceAfter = o.ps === undefined ? 6 : o.ps;
      if (p.options.bold) op.color = o.lead || NAVY;
      if (j === parts.length - 1 && !last) op.breakLine = true;
      runs.push({ text: p.text, options: op });
    });
  });
  s.addText(runs, { x, y, w, h, fontFace: F, fontSize: o.fs || BODY, color: TXT, valign: 'top', isTextBox: true, margin: 0.05, objectName: nm('bullets') });
}
function HEAD(n, text, x, y, w = CW) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.8, fill: { color: NAVY }, line: { color: NAVY }, rectRadius: 0.1, objectName: nm('head') });
  s.addShape(pres.shapes.OVAL, { x: x + 0.1, y: y + 0.09, w: 0.62, h: 0.62, fill: { color: WHITE }, line: { color: WHITE }, objectName: nm('headnum') });
  T(String(n), x + 0.1, y + 0.09, 0.62, 0.62, { fontSize: 28, bold: true, color: NAVY, align: 'center', valign: 'middle', margin: 0 });
  T(text, x + 0.88, y, w - 0.95, 0.8, { fontSize: 32, bold: true, color: WHITE, valign: 'middle', margin: 0 });
  return y + 0.95;
}
function IMG(file, x, y, w, ratio, alt) { const h = w / ratio; s.addImage({ path: path.join(FIG, file), x, y, w, h, altText: alt, objectName: nm('fig') }); return y + h; }
function CAPT(text, x, y, w, h = 0.5) { T(text, x, y, w, h, { fontSize: CAP, italic: true, color: GREY, margin: 0.02 }); return y + h; }
function TTL(text, x, y, w, h = 0.45) { T(text, x, y, w, h, { fontSize: 19, bold: true, color: NAVY, margin: 0.02, valign: 'bottom' }); return y + h + 0.05; }
function TILE(big, small, x, y, w, h, col, bf) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: BAND }, line: { color: col, width: 2.25 }, rectRadius: 0.1, objectName: nm('tile') });
  T(big, x, y + 0.05, w, h * 0.5, { fontSize: bf, bold: true, color: col, align: 'center', valign: 'middle', margin: 0 });
  T(small, x + 0.06, y + h * 0.52, w - 0.12, h * 0.46, { fontSize: 14, color: TXT, align: 'center', valign: 'top', margin: 0 });
}
function TILEROW(items, x, y, w, h = 1.6, bf = 30) { const tw = (w - (items.length - 1) * 0.15) / items.length; items.forEach((t, i) => TILE(t[0], t[1], x + i * (tw + 0.15), y, tw, h, t[2], bf)); return y + h; }
// PowerPoint refuses a file with a negative width or height, so a leftward or upward arrow is written with positive size and flipped
function ARROW(x, y, w, h, col = NAVY, wd = 2.5) {
  const o = { x: w < 0 ? x + w : x, y: h < 0 ? y + h : y, w: Math.abs(w), h: Math.abs(h), line: { color: col, width: wd, endArrowType: 'triangle' }, objectName: nm('arrow') };
  if (w < 0) o.flipH = true;
  if (h < 0) o.flipV = true;
  s.addShape(pres.shapes.LINE, o);
}
function BOX(text, x, y, w, h, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: o.fill || WHITE }, line: { color: o.line || NAVY, width: o.lw || 1.25 }, rectRadius: 0.08, objectName: nm('box') });
  T(text, x + 0.05, y, w - 0.1, h, { fontSize: o.fs || 15, color: o.color || TXT, bold: !!o.bold, align: 'center', valign: 'middle', margin: 0.02 });
}
const lines = (t, w, fs) => Math.max(1, Math.ceil(t.length * 1.08 / ((w - 0.12) / (fs * 0.47 / 72))));
const chipH = (t, w, fs = 15) => 0.16 + lines(t, w, fs) * fs * 1.18 / 72;

// ---------- header ----------
s.addText([{ text: 'Leaf-level hyperspectral detection and severity grading of white rust (' }, { text: 'Albugo candida', options: { italic: true } }, { text: ') in Indian mustard using machine learning' }], { placeholder: 'title' });
T('Animesh Panda', M, 2.6, W - 2 * M, 0.72, { fontSize: 40, bold: true, color: WHITE, align: 'center', valign: 'middle' });
T('Division of Agricultural Physics, ICAR-Indian Agricultural Research Institute, New Delhi 110 012', M, 3.32, W - 2 * M, 0.62, { fontSize: 28, color: 'D6DCE5', align: 'center', valign: 'middle' });
T('National Seminar on Agrophysical Innovations for Atmanirbhar Bharat (AIAB) · 21–23 January 2027 · ICAR-NBSS&LUP, Nagpur · Theme 3: Geospatial Technologies & Remote Sensing',
  M, HB, W - 2 * M, SB, { fontSize: 24, color: NAVY, bold: true, align: 'center', valign: 'middle' });

// ---------- band, left: introduction and objectives ----------
let x = X[0], y = BY;
y = HEAD(1, 'Introduction', x, y);
BL(['Indian mustard is the third most important oilseed crop in the world (Verma et al., 2023); white rust (__Albugo candida__) is one of its major diseases in India (Sanjana Veni et al., 2024).',
  'Visual grading with area keys (Conn et al., 1990) is slow and subjective.',
  'Infection changes leaf pigments, cell structure and water, and so the leaf spectrum (Mahlein et al., 2010; Lv et al., 2023).'], x, y, CW, 3.15, { fs: 21, ps: 5 });
y += 3.2;
y = HEAD(2, 'Objectives', x, y);
BL(['Describe the leaf spectral response to six white rust grades.',
  'Select sensitive wavelengths, indices and a White Rust Index (WRI).',
  'Test models for detection, grading and grade regression.'], x, y, CW, BY + BH - y, { num: true, fs: 21, ps: 5 });

// ---------- band, right: methodology workflow ----------
const BX = X[1], BW = 3 * CW + 2 * GUT;
HEAD(3, 'Methodology workflow (steps L1–L7)', BX, BY, BW);
const FY = BY + 0.95, FH = BH - 0.95;
const stages = [
  { t: 'Field and ASD data', c: GREEN, wt: 1, chips: ['Field trial, ICAR-IARI, 2025-26', '48 plots: block C protected, R1–R3 unsprayed', '3 varieties × 4 sowing dates', 'ASD FieldSpec leaf clip, 350–2500 nm', 'Leaves L3, L5, LL; 4 dates', 'Grades 0–9 (Conn et al., 1990)'] },
  { t: 'L1–L2 · checks and split', c: BLUE, wt: 1, chips: ['2339 spectra read → 2255 kept', 'Split by plot (Roberts et al., 2017)', 'Training: 33 plots, 1571 leaves', 'Test: 15 plots, 684 leaves', 'Networks: 22 fit + 11 validation plots', 'Inner GroupKFold(3) by plot'] },
  { t: 'L3 · pre-processing', c: TEAL, wt: 0.92, chips: ['Savitzky–Golay (11, 2) (Savitzky and Golay, 1964)', '400–2400 nm', '5-nm bands for selection', 'Reflectance (R)', 'First derivative (FD)'] },
  { t: 'L4 · spectral features', c: PURPLE, wt: 1, chips: ['48 published vegetation indices', 'Red edge: REP, Dr, SDr', 'Continuum removal (Kokaly and Clark, 1999)', '21 CR parameters: depth, area, λ in 7 regions'] },
  { t: 'L5 · feature selection (training leaves only)', c: GOLD, wt: 1.78, special: true },
  { t: 'L6 · leaf models', c: RED, wt: 1.2, chips: ['Input: DSF of each task', 'ML: SVM/SVR, RF, k-NN, PLS', 'SFFS + grid search, GroupKFold(3) (Pudil et al., 1994)', 'Networks: DNN-F1, DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto (Ma et al., 2026)', 'Early stopping on the validation plots'] },
  { t: 'L7 · test evaluation', c: NAVY, wt: 1.1, chips: ['684 test leaves, predicted once', 'A healthy vs diseased: macro-F1, AUC', 'B six grades: QWK, within one grade', 'C grade score: R², RMSE, RPD', '95% CI from 2000 plot resamples'] }];
const SG = 0.38, unit = (BW - SG * (stages.length - 1)) / stages.reduce((a, b) => a + b.wt, 0);
let sx = BX;
function stack(items, x0, y0, w0, h0, col, fs = 15, arrows = false) {
  const hs = items.map(t => chipH(t, w0, fs)); const tot = hs.reduce((a, b) => a + b, 0);
  const g = Math.max(arrows ? 0.26 : 0.08, Math.min(arrows ? 0.45 : 0.3, (h0 - tot) / Math.max(1, items.length - 1)));
  let yy = y0;
  items.forEach((t, i) => {
    BOX(t, x0, yy, w0, hs[i], { line: col, fs });
    if (arrows && i < items.length - 1) ARROW(x0 + w0 / 2, yy + hs[i], 0, g, col, 2);
    yy += hs[i] + g;
  });
  return yy - g;
}
stages.forEach((st, i) => {
  const sw = st.wt * unit;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: sx, y: FY, w: sw, h: FH, fill: { color: 'FAFBFD' }, line: { color: st.c, width: 1.5 }, rectRadius: 0.1, objectName: nm('stage') });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: sx + 0.07, y: FY + 0.07, w: sw - 0.14, h: 0.8, fill: { color: st.c }, line: { color: st.c }, rectRadius: 0.08, objectName: nm('stagehead') });
  T(st.t, sx + 0.1, FY + 0.07, sw - 0.2, 0.8, { fontSize: 17, bold: true, color: WHITE, align: 'center', valign: 'middle', margin: 0 });
  const iy = FY + 1.0, ih = FH - 1.1, ix = sx + 0.12, iw = sw - 0.24;
  if (!st.special) stack(st.chips, ix, iy, iw, ih, st.c);
  else {
    const cw2 = (iw - 0.15) / 2, mh = 0.62, my = FY + FH - 0.1 - mh;
    T('R and FD bands', ix, iy - 0.05, cw2, 0.32, { fontSize: 14, italic: true, color: GOLD, align: 'center', margin: 0 });
    T('indices and CR parameters', ix + cw2 + 0.15, iy - 0.05, cw2, 0.32, { fontSize: 14, italic: true, color: GOLD, align: 'center', margin: 0 });
    const ca = ['R² maps of NDSI, RSI (all band pairs)', 'Effective ranges: 237 bands', 'SHAP (Lundberg and Lee, 2017): 474 → 190', 'CARS (Li et al., 2009): 38 optimal wavelengths (OW)'];
    const cb = ['75 features: 48 indices, red edge, 21 CR, NDSI, RSI, WRI', '|r| > 0.9 redundancy filter: 29–31 kept', 'ReliefF (Robnik-Šikonja and Kononenko, 2003): top 5 = VI'];
    const ea = stack(ca, ix, iy + 0.32, cw2, my - iy - 0.32 - 0.38, st.c, 14, true);
    const eb = stack(cb, ix + cw2 + 0.15, iy + 0.32, cw2, my - iy - 0.32 - 0.38, st.c, 14, true);
    ARROW(ix + cw2 / 2, ea, 0, my - ea, st.c, 2); ARROW(ix + cw2 + 0.15 + cw2 / 2, eb, 0, my - eb, st.c, 2);
    BOX('OW + VI → VIF < 10 → DSF: 17 (A), 16 (B), 16 (C) features', ix, my, iw, mh, { fill: 'FFF4D9', line: st.c, lw: 2, fs: 15, bold: true, color: TXT });
  }
  if (i < stages.length - 1) ARROW(sx + sw + 0.03, FY + 0.47, SG - 0.06, 0, NAVY, 3);
  sx += sw + SG;
});

// ---------- columns (v3: balanced figures, tables and text) ----------
// Each column is drawn twice: a dry run (no shapes) measures its height, then the spare space is shared equally
// between the gaps so that every column ends just above the conclusions band.
const DRY = { addText() {}, addShape() {}, addImage() {}, addTable() {} };
let EX = 0, NG = 0, KFB = null, HASKF = false;
const g = (v) => { NG++; return v + EX; };
function justify(fn) {
  const real = s; s = DRY; EX = 0; NG = 0; KFB = null; HASKF = false;
  const end = fn(); const n = NG;
  s = real; EX = Math.max(0, (YB - end) / n);
  if (HASKF) { EX = Math.min(EX, 0.45); KFB = YB; }  // the key-findings box takes the rest (larger text)
  const fin = fn(); KFB = null;
  console.log(fn.name, '| natural end', end.toFixed(2), '| gaps', n, '| extra per gap', EX.toFixed(2), '| final end', fin.toFixed(2));
}
const plain = (t) => t.replace(/\*\*|__/g, '');
const kLines = (t, w, f) => Math.ceil(plain(t).length / (0.94 * (w / (f * 0.40 / 72))));
const kH = (items, w, f) => 0.72 + items.reduce((a, t) => a + kLines(t, w - 0.6, f) * f * 1.2 / 72 + 4 / 72, 0) + 0.15;
function KF(items, x, y, w, col = NAVY, fs0 = 20, title = 'Key findings') {
  HASKF = true; let fs = fs0, ps = 4, h = kH(items, w, fs0);
  if (KFB) {
    const avail = KFB - y; fs = [24, 23, 22, 21, 20].find(f => kH(items, w, f) <= avail) || fs0;
    ps = 4 + Math.min(12, Math.max(0, (avail - kH(items, w, fs)) * 72 / items.length)); h = avail;
  }
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: BAND }, line: { color: col, width: 2 }, rectRadius: 0.12, objectName: nm('keybox') });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.15, y: y + 0.12, w: 2.55, h: 0.5, fill: { color: col }, line: { color: col }, rectRadius: 0.08, objectName: nm('keytitle') });
  T(title, x + 0.15, y + 0.12, 2.55, 0.5, { fontSize: 20, bold: true, color: WHITE, align: 'center', valign: 'middle', margin: 0 });
  BL(items, x + 0.15, y + 0.72, w - 0.3, h - 0.78, { fs, ps, lead: col });
  return y + h;
}
const HD = (t, o = {}) => ({ text: t, options: Object.assign({ bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 16, align: 'center', valign: 'middle' }, o) });
const CL = (t, o = {}) => ({ text: String(t), options: Object.assign({ fontSize: 16, valign: 'middle', color: TXT, align: 'center' }, o) });
const TB = { fontFace: F, border: { type: 'solid', color: 'BFBFBF', pt: 0.75 }, margin: 0.04 };
const sum = (a) => a.reduce((p, q) => p + q, 0);

function column1() {
  const x = X[0]; let y = HEAD(4, 'Study design and data', x, CY);
  const tw1 = (CW - 0.15) / 2;
  [['48', 'plots (12 protected, 36 unsprayed)', GREEN], ['3 × 4', 'varieties × sowing dates', NAVY], ['4', 'ASD dates, Feb–Mar 2026', GOLD], ['2255', 'graded leaf spectra', RED]]
    .forEach((t, i) => TILE(t[0], t[1], x + (i % 2) * (tw1 + 0.15), y + Math.floor(i / 2) * 1.65, tw1, 1.5, t[2], 42));
  y += 3.15 + g(0.2);
  y = TTL('Table 1. Study design', x, y, CW);
  const k1 = (t) => ({ text: t, options: { bold: true, color: NAVY, fill: { color: BAND }, fontSize: 18, valign: 'middle' } });
  const v1 = (t) => ({ text: t, options: { fontSize: 18, valign: 'middle', color: TXT } });
  const design = [['Location', 'ICAR-IARI, New Delhi; 2025-26 season'], ['Plots', '48: block C (1–12) fungicide-protected; R1–R3 (13–48) unsprayed'], ['Varieties × sowings', 'V1–V3 × 9 Dec, 18 Dec, 27 Dec 2025, 9 Jan 2026'],
    ['Instrument', 'ASD FieldSpec, leaf clip, 350–2500 nm'], ['Leaves', 'L3, L5 and the lowest green leaf (LL)'], ['Dates', '11 Feb, 24 Feb, 3 Mar, 13 Mar 2026']];
  const rh1 = [0.52, 0.78, 0.78, 0.52, 0.52, 0.52];
  s.addTable(design.map(r => [k1(r[0]), v1(r[1])]), Object.assign({ x, y, w: CW, colW: [2.05, CW - 2.05], rowH: rh1, objectName: nm('tdesign') }, TB, { margin: 0.05 }));
  y += sum(rh1) + g(0.2);
  y = TTL('Table 2. Leaf grading key (Conn et al., 1990) and leaves per grade', x, y, CW, 0.7);
  const GC = ['2E7D32', '9CCC65', 'F9A825', 'FB8C00', 'E53935', '8E24AA'];
  const key = [['0', '0', 382, 170], ['1–5', '1', 273, 116], ['6–10', '3', 277, 132], ['11–25', '5', 349, 152], ['26–50', '7', 199, 79], ['> 50', '9', 91, 35]];
  const rowsK = [[HD('Leaf level disease percent'), HD('Leaf disease class/grade'), HD('Training leaves'), HD('Test leaves')]];
  key.forEach((r, i) => {
    const bg = i % 2 === 0 ? 'D9DCE1' : 'ECEDF0';
    rowsK.push([CL(r[0], { fontSize: 17, fill: { color: bg } }), CL(r[1], { fontSize: 18, bold: true, color: i === 1 ? TXT : WHITE, fill: { color: GC[i] } }),
      CL(r[2], { fontSize: 17, fill: { color: bg } }), CL(r[3], { fontSize: 17, fill: { color: bg } })]);
  });
  rowsK.push([CL('Total', { fontSize: 17, bold: true, fill: { color: BAND } }), CL('', { fill: { color: BAND } }), CL('1571', { fontSize: 17, bold: true, fill: { color: BAND } }), CL('684', { fontSize: 17, bold: true, fill: { color: BAND } })]);
  const rh2 = [0.76, 0.46, 0.46, 0.46, 0.46, 0.46, 0.46, 0.46];
  s.addTable(rowsK, { x, y, w: CW, colW: [2.15, 2.1, 1.67, CW - 5.92], rowH: rh2, fontFace: F, valign: 'middle', border: { type: 'solid', color: WHITE, pt: 1.5 }, margin: 0.04, objectName: nm('tkey') });
  y += sum(rh2) + g(0.2);
  // three modelling tasks
  y = TTL('Three modelling tasks (same leaves, same split)', x, y, CW);
  [['A', 'Detection: healthy (grade 0) vs diseased (grades 1–9)', GREEN], ['B', 'Grading: the six grades 0, 1, 3, 5, 7, 9', GOLD], ['C', 'Grade score: the grade as a number (regression)', PURPLE]].forEach((t, i) => {
    const yy = y + i * 0.76;
    s.addShape(pres.shapes.OVAL, { x, y: yy, w: 0.64, h: 0.64, fill: { color: t[2] }, line: { color: t[2] }, objectName: nm('taskdot') });
    T(t[0], x, yy, 0.64, 0.64, { fontSize: 24, bold: true, color: WHITE, align: 'center', valign: 'middle', margin: 0 });
    BOX(t[1], x + 0.78, yy, CW - 0.78, 0.64, { line: t[2], fs: 19 });
  });
  y += 3 * 0.76 - 0.12 + g(0.2);
  // split by plot (flow chart)
  y = TTL('Split by plot (Roberts et al., 2017)', x, y, CW);
  const tb = 4.6; BOX('All: 48 plots · 2255 leaves', x + (CW - tb) / 2, y, tb, 0.6, { fill: NAVY, line: NAVY, color: WHITE, bold: true, fs: 17 });
  const bw = 3.6, lx = x, rx = x + CW - bw, my2 = y + 0.6 + 0.4;
  ARROW(x + CW / 2 - 0.6, y + 0.6, lx + bw / 2 - (x + CW / 2 - 0.6), 0.4, NAVY, 2.25); ARROW(x + CW / 2 + 0.6, y + 0.6, rx + bw / 2 - (x + CW / 2 + 0.6), 0.4, NAVY, 2.25);
  BOX('Training: 33 plots · 1571 leaves\n(selection and fitting)', lx, my2, bw, 0.9, { fill: 'E8F3E9', line: GREEN, lw: 1.75, fs: 16 });
  BOX('Test: 15 plots · 684 leaves\n(predicted once)', rx, my2, bw, 0.9, { fill: 'F9E7E7', line: RED, lw: 1.75, fs: 16 });
  const by2 = my2 + 0.9 + 0.35, sbw = (bw - 0.15) / 2;
  ARROW(lx + bw / 2 - 0.4, my2 + 0.9, -(bw / 2 - 0.4 - sbw / 2), 0.35, GREEN, 2); ARROW(lx + bw / 2 + 0.4, my2 + 0.9, (sbw + 0.15 + sbw / 2) - (bw / 2 + 0.4), 0.35, GREEN, 2);
  BOX('Fit: 22 plots · 1045 leaves', lx, by2, sbw, 0.85, { line: GREEN, fs: 15 }); BOX('Validation: 11 plots · 526 (networks)', lx + sbw + 0.15, by2, sbw, 0.85, { line: GREEN, fs: 15 });
  T('ML models: inner GroupKFold(3) on the 33 training plots', rx, by2, bw, 0.85, { fontSize: 15, italic: true, color: GREY, align: 'center', valign: 'middle' });
  y = by2 + 0.85 + g(0.2);
  // sowing, sampling and disease progress
  y = TTL('Sowing, ASD sampling and disease progress', x, y, CW);
  const t0 = Date.UTC(2025, 11, 1), t1 = Date.UTC(2026, 2, 20), lx0 = x + 0.25, lw0 = CW - 0.5, ly = y + 1.05;
  const px = (d) => lx0 + (d - t0) / (t1 - t0) * lw0;
  s.addShape(pres.shapes.LINE, { x: lx0, y: ly, w: lw0, h: 0, line: { color: NAVY, width: 3, endArrowType: 'triangle' }, objectName: nm('tline') });
  [['Dec', Date.UTC(2025, 11, 1)], ['Jan', Date.UTC(2026, 0, 1)], ['Feb', Date.UTC(2026, 1, 1)], ['Mar', Date.UTC(2026, 2, 1)]].forEach(([t, d]) => {
    s.addShape(pres.shapes.LINE, { x: px(d), y: ly - 0.1, w: 0, h: 0.2, line: { color: NAVY, width: 1.5 }, objectName: nm('tick') });
    T(t, px(d) - 0.3, ly + 0.08, 0.6, 0.3, { fontSize: 14, color: GREY, align: 'center', margin: 0 });
  });
  [['D1', '9 Dec', Date.UTC(2025, 11, 9)], ['D2', '18 Dec', Date.UTC(2025, 11, 18)], ['D3', '27 Dec', Date.UTC(2025, 11, 27)], ['D4', '9 Jan', Date.UTC(2026, 0, 9)]].forEach(([a, b, d]) => {
    s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: px(d) - 0.13, y: ly - 0.3, w: 0.26, h: 0.24, fill: { color: GREEN }, line: { color: GREEN }, objectName: nm('sow') });
    T(a, px(d) - 0.3, ly - 0.66, 0.6, 0.32, { fontSize: 15, color: GREEN, bold: true, align: 'center', valign: 'bottom', margin: 0 });
  });
  [['11 Feb', Date.UTC(2026, 1, 11), 0], ['24 Feb', Date.UTC(2026, 1, 24), 0], ['3 Mar', Date.UTC(2026, 2, 3), 1], ['13 Mar', Date.UTC(2026, 2, 13), 0]].forEach(([b, d, lv]) => {
    s.addShape(pres.shapes.OVAL, { x: px(d) - 0.13, y: ly - 0.32, w: 0.26, h: 0.26, fill: { color: RED }, line: { color: RED }, objectName: nm('asd') });
    T(b, px(d) - 0.42, ly - 0.66 - lv * 0.32, 0.84, 0.32, { fontSize: 14, color: RED, bold: true, align: 'center', valign: 'bottom', margin: 0 });
  });
  T([{ text: '▲ sowing D1–D4: 9, 18, 27 Dec, 9 Jan    ', options: { color: GREEN, bold: true } }, { text: '● ASD sampling', options: { color: RED, bold: true } }], x, ly + 0.42, CW, 0.32, { fontSize: 15, align: 'center', margin: 0 });
  y = ly + 0.9;
  const dp = [['', '11 Feb', '24 Feb', '3 Mar', '13 Mar'], ['Leaves', 419, 540, 648, 648], ['Diseased (%)', 45, 83, 81, 83], ['Mean grade', 0.7, 3.4, 3.5, 4.3]];
  const rh3 = [0.5, 0.48, 0.48, 0.48];
  s.addTable(dp.map((r, i) => r.map((c, j) => i === 0 ? HD(c) : (j === 0 ? CL(c, { bold: true, color: NAVY, fill: { color: BAND }, align: 'left' }) : CL(c, { fontSize: 17, bold: i === 2, color: i === 2 ? RED : TXT })))),
    Object.assign({ x, y, w: CW, colW: [1.95, (CW - 1.95) / 4, (CW - 1.95) / 4, (CW - 1.95) / 4, (CW - 1.95) / 4], rowH: rh3, objectName: nm('tprog') }, TB));
  return y + sum(rh3);
}

function column2() {
  const x = X[1]; let y = HEAD(5, 'Results I · leaf spectral response', x, CY);
  y = TILEROW([['+45%', 'red reflectance (680 nm), grade 9', RED], ['+50–70%', 'water bands (1450, 1950 nm)', GOLD], ['−9%', 'NIR (800 nm)', NAVY], ['−7.6 nm', 'red-edge shift (709.0 → 701.4)', GREEN]], x, y, CW, 1.55, 27) + g(0.15);
  y = IMG('q02_spectra.png', x, y, CW, 1.0575, 'Mean reflectance of each grade and difference from grade 0');
  y = CAPT('Fig. 1. (a) Mean reflectance of each grade; (b) difference from healthy leaves: red and water bands rise, NIR falls.', x, y, CW, 0.62) + g(0.12);
  y = IMG('q03_rededge.png', x, y, CW, 1.7258, 'First-derivative red edge and red-edge position by grade');
  y = CAPT('Fig. 2. Red edge: (a) the first-derivative peak falls; (b) the red-edge position (REP, ±95% CI) moves to shorter wavelengths.', x, y, CW, 0.62) + g(0.15);
  y = TTL('Table 3. Continuum-removal band depth, grade 0 vs grade 9', x, y, CW);
  const cr = [['Absorption region (nm)', 'Grade 0', 'Grade 9', 'Change'], ['400–560 (pigments)', '0.40', '0.33', '−17%'], ['561–750 (chlorophyll)', '0.79', '0.68', '−14%'], ['1350–1800 (water, 1450)', '0.73', '0.62', '−15%'], ['1800–2100 (water, 1940)', '0.73', '0.64', '−12%']];
  const rh = [0.46, 0.42, 0.42, 0.42, 0.42];
  s.addTable(cr.map((r, i) => r.map((c, j) => i === 0 ? HD(c) : CL(c, j === 0 ? { align: 'left', fill: { color: BAND } } : (j === 3 ? { bold: true, color: RED } : {})))),
    Object.assign({ x, y, w: CW, colW: [3.3, 1.35, 1.35, CW - 6.0], rowH: rh, objectName: nm('tcr') }, TB));
  y += sum(rh) + g(0.2);
  return KF(['**Red and water bands rise** in diseased leaves: pigment and water loss (Mahlein et al., 2010).',
    '**NIR falls 9%** at 800 nm: the leaf cell structure is damaged.',
    '**Red edge moves** from 709.0 to 701.4 nm as the grade rises from 0 to 9.',
    '**Absorptions get shallower** (Table 3): band depth falls by 12–17%.',
    '**First derivative** follows the grade best (|r| 0.62 at 800 nm), ahead of continuum removal (0.54 at 700 nm) and reflectance (0.46 at 695 nm).'], x, y, CW, NAVY);
}

function column3() {
  const x = X[2]; let y = HEAD(6, 'Results II · sensitive features', x, CY);
  y = IMG('q06_r2maps.png', x, y, CW, 2.223, 'NDSI and RSI R-squared maps of all band pairs with the grade');
  y = CAPT('Fig. 3. R² maps of all 5-nm band pairs (training leaves); white line = top-5% threshold; star = best pair (795, 805 nm).', x, y, CW, 0.62) + g(0.15);
  y = TTL('Feature-selection funnel (training leaves)', x, y, CW);
  const fa = [['401', '5-nm bands'], ['237', 'effective'], ['474', 'R + FD'], ['190', 'SHAP'], ['38', 'OW']], fca = ['FFE9A8', 'FFDB75', 'F5C242', 'E0A526', 'B7791F'];
  const cwA = (CW + 4 * 0.12) / 5;
  fa.forEach((t, i) => {
    s.addShape(i === 0 ? pres.shapes.PENTAGON : pres.shapes.CHEVRON, { x: x + i * (cwA - 0.12), y, w: cwA, h: 0.95, fill: { color: fca[i] }, line: { color: WHITE, width: 1 }, objectName: nm('chev') });
    T([{ text: t[0], options: { bold: true, fontSize: 19, breakLine: true } }, { text: t[1], options: { fontSize: 13 } }], x + i * (cwA - 0.12) + (i === 0 ? 0.05 : 0.3), y, cwA - 0.45, 0.95, { color: i > 2 ? WHITE : TXT, align: 'center', valign: 'middle', margin: 0 });
  });
  y += 1.07;
  const fb = [['75', 'indices + CR'], ['29–31', '|r| filter'], ['5', 'VI (ReliefF)']], fcb = ['E5DAF0', 'B79AD6', '5B2C83'], cwB = (CW * 0.62 + 2 * 0.12) / 3;
  fb.forEach((t, i) => {
    s.addShape(i === 0 ? pres.shapes.PENTAGON : pres.shapes.CHEVRON, { x: x + i * (cwB - 0.12), y, w: cwB, h: 0.95, fill: { color: fcb[i] }, line: { color: WHITE, width: 1 }, objectName: nm('chev') });
    T([{ text: t[0], options: { bold: true, fontSize: 19, breakLine: true } }, { text: t[1], options: { fontSize: 13 } }], x + i * (cwB - 0.12) + (i === 0 ? 0.05 : 0.3), y, cwB - 0.45, 0.95, { color: i === 2 ? WHITE : TXT, align: 'center', valign: 'middle', margin: 0 });
  });
  const mx = x + CW * 0.62 + 0.15;
  ARROW(x + CW - 0.5, y - 0.12, 0, 0.3, GOLD, 2.25);
  BOX('43 → VIF < 10\nDSF 17 / 16 / 16', mx, y + 0.02, x + CW - mx, 0.9, { fill: 'F9E7E7', line: RED, lw: 2, fs: 16, bold: true });
  y += 0.97 + g(0.2);
  y = TTL('Table 4. Effective ranges and optimal wavelengths (OW)', x, y, CW);
  const er = [['Range (nm)', 'Region', 'Bands', 'OW'], ['520–665', 'green–red', 30, 10], ['685–1370', 'red edge–NIR', 138, 19], ['1415–1475', 'water (1450)', 13, 2], ['1490–1540', 'SWIR', 11, 0], ['1715–1885', 'SWIR', 35, 7], ['2045–2090', 'SWIR', 10, 0], ['Total', '', 237, 38]];
  const rh = [0.46, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.42];
  s.addTable(er.map((r, i) => r.map((c, j) => i === 0 ? HD(c) : CL(c, Object.assign(i === 7 ? { bold: true, fill: { color: BAND } } : {}, j === 3 && i < 7 ? { bold: true, color: GOLD } : {})))),
    Object.assign({ x, y, w: CW, colW: [1.9, 2.6, 1.5, CW - 6.0], rowH: rh, objectName: nm('teff') }, TB));
  y += sum(rh) + g(0.2);
  y = TTL('Table 5. Disease-specific feature sets (DSF)', x, y, CW);
  s.addTable([[HD('Task'), HD('n'), HD('First-derivative bands (nm)'), HD('Continuum-removal features (λ of max. depth)')],
    [CL('A', { bold: true }), CL('17'), CL('13 shared* + 830', { align: 'left' }), CL('2100–2400, 1800–2100, 930–1100 nm', { align: 'left' })],
    [CL('B', { bold: true }), CL('16'), CL('13 shared* + 810', { align: 'left' }), CL('1800–2100, 561–750 nm', { align: 'left' })],
    [CL('C', { bold: true }), CL('16'), CL('13 shared* + 830', { align: 'left' }), CL('2100–2400, 1800–2100 nm', { align: 'left' })]],
    Object.assign({ x, y, w: CW, colW: [0.7, 0.55, 2.55, CW - 3.8], rowH: [0.72, 0.5, 0.5, 0.5], objectName: nm('tdsf') }, TB));
  y += 2.22 + 0.04;
  y = CAPT('*535, 595, 665, 755, 1055, 1075, 1190, 1250, 1455, 1755, 1795, 1810, 1820 nm.', x, y, CW, 0.62) + g(0.12);
  y = IMG('q08_wri.png', x, y, CW, 2.1765, 'White Rust Index by leaf grade');
  y = CAPT('Fig. 4. The White Rust Index (best of 1000 band combinations) falls steadily with the grade.', x, y, CW, 0.62) + g(0.15);
  y = TTL('Grade separability (Jeffries–Matusita distance, 0–2)', x, y, CW);
  y = TILEROW([['1.94', 'grades 0 vs 9: near-complete', GREEN], ['1.39', 'grades 0 vs 1: early infection seen', GOLD], ['0.51–0.93', 'neighbouring grades overlap', RED]], x, y, CW, 1.5, 30) + g(0.2);
  return KF(['**Best band pair** for NDSI and RSI: 795 and 805 nm (R² 0.36).',
    '**38 optimal wavelengths**, all first-derivative: 19 in 685–1370 nm, 10 in 520–665 nm, 7 in 1715–1885 nm.',
    '**WRI** = (R780 − R830)/(R780 + R830): r = −0.59 with the grade.',
    '**13 bands are shared** by all three tasks; each task keeps 16 or 17 features.'], x, y, CW, GOLD);
}

function column4() {
  const x = X[3]; let y = HEAD(7, 'Results III · leaf models', x, CY);
  y = TILEROW([['0.845', 'macro-F1, detection (SVM)', RED], ['0.941', 'AUC, detection (SVM)', NAVY], ['80%', 'within one grade (RF)', GOLD], ['0.50', 'R², grade score (RF)', GREEN]], x, y, CW, 1.55, 30) + g(0.15);
  y = TTL('Table 6. Best model of each task (684 test leaves, 15 plots)', x, y, CW, 0.7);
  const c4 = (t, o = {}) => CL(t, Object.assign({ align: 'left' }, o));
  s.addTable([[HD('Task'), HD('Best'), HD('Main metric (95% CI)'), HD('Other metrics')],
    [c4('A · healthy vs diseased'), c4('SVM', { bold: true, color: RED, align: 'center' }), c4('macro-F1 0.845 (0.791–0.897)'), c4('OA 0.876; AUC 0.941')],
    [c4('B · six grades'), c4('RF', { bold: true, color: RED, align: 'center' }), c4('macro-F1 0.375 (0.332–0.413)'), c4('within one grade 0.798; QWK 0.676')],
    [c4('C · grade score'), c4('RF', { bold: true, color: RED, align: 'center' }), c4('R² 0.504 (0.400–0.589)'), c4('RMSE 1.93; RPD 1.42')]],
    Object.assign({ x, y, w: CW, colW: [1.75, 0.8, 2.55, CW - 5.1], rowH: [0.5, 0.75, 0.75, 0.75], objectName: nm('tbest') }, TB, { margin: 0.05 }));
  y += 2.75 + g(0.2);
  y = IMG('q10_models_AB.png', x, y, CW, 1.6637, 'Test results of all models for tasks A and B');
  y = CAPT('Fig. 5. Tasks A and B, all nine models: SVM is best for detection and RF for grading (dark = machine learning; light = networks).', x, y, CW, 0.62) + g(0.12);
  y = IMG('q11_taskC.png', x, y, CW, 1.7555, 'Task C: R-squared of the regression models and RF predicted versus observed grade');
  y = CAPT('Fig. 6. Task C (grade score): RF is best (R² 0.50); its predictions rise with the grade (dashed 1:1 line).', x, y, CW, 0.62) + g(0.15);
  y = TTL('Table 7. Detection (task A, SVM) by group, macro-F1', x, y, CW);
  const st = [['Leaf position', 'L3  0.85', 'L5  0.83', 'LL  0.85'], ['Growth stage', 'Vegetative  0.78', 'Flowering  0.85', 'Pod  0.91'], ['Variety', 'V1  0.83', 'V2  0.84', 'V3  0.87']];
  s.addTable(st.map(r => r.map((c, j) => j === 0 ? CL(c, { bold: true, color: WHITE, fill: { color: NAVY }, align: 'left' }) : CL(c, { fontSize: 16 }))),
    Object.assign({ x, y, w: CW, colW: [1.75, 2.15, 2.0, CW - 5.9], rowH: [0.48, 0.48, 0.48], objectName: nm('tstrata') }, TB));
  y += 1.44 + g(0.2);
  return KF(['**Detection:** sensitivity 0.877, specificity 0.871; 74% of the leaves of grade\u00A01 detected.',
    '**Grading:** 43% exact but 80% within one grade; most errors fall in a neighbouring grade, as for wheat stripe rust (Cross et al., 2024).',
    '**Networks** (macro-F1 0.82–0.84) did not beat SVM on 16–17 features.',
    '**Weakest** at the vegetative stage (0.78) and on 11\u00A0Feb (0.67), when most diseased leaves were grade\u00A01.'], x, y, CW, RED);
}

justify(column1); justify(column2); justify(column3); justify(column4);

// ---------- conclusions band ----------
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: KY, w: W - 2 * M, h: KH, fill: { color: NAVY }, line: { color: NAVY }, rectRadius: 0.15, objectName: nm('concl') });
T([{ text: 'Conclusions', options: { fontSize: 44, bold: true, breakLine: true } }, { text: 'ASD leaf spectra, 2025-26', options: { fontSize: 20, italic: true, color: 'D6DCE5' } }],
  M + 0.2, KY + 0.1, 3.9, KH - 0.2, { color: WHITE, valign: 'middle', align: 'center' });
const cons = [
  ['Detection', 'A single ASD leaf-clip spectrum detects white rust reliably: SVM macro-F1 0.845 (95% CI 0.791–0.897), AUC 0.941; 74% of grade-1 leaves detected.'],
  ['Spectral signature', 'Diseased leaves reflect more in the red (+45%) and water bands (+50–70%) and less in the NIR (−9%); the red edge shifts 7.6 nm to shorter wavelengths.'],
  ['Sensitive features', 'First-derivative bands are the most sensitive (|r| 0.62 at 800 nm); 38 first-derivative optimal wavelengths (mostly 685–1370 nm) and the WRI (R780, R830; r = −0.59) capture the disease.'],
  ['Grading', 'Neighbouring grades overlap (JM 0.51–0.93): exact six-grade accuracy 43%, but 80% of leaves within one grade; grade score R² 0.50 (RF).'],
  ['Way forward', 'Detection holds across leaf positions, stages and varieties (macro-F1 0.78–0.91); the selected bands and WRI guide UAV hyperspectral mapping in 2026-27.']];
const cc = [GREEN, RED, GOLD, PURPLE, BLUE], cx0 = M + 4.25, ccw = (W - 2 * M - 4.4 - 4 * 0.18) / 5;
cons.forEach((t, i) => {
  const cx = cx0 + i * (ccw + 0.18);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y: KY + 0.2, w: ccw, h: KH - 0.4, fill: { color: WHITE }, line: { color: WHITE }, rectRadius: 0.1, objectName: nm('conc') });
  s.addShape(pres.shapes.OVAL, { x: cx + 0.12, y: KY + 0.32, w: 0.6, h: 0.6, fill: { color: cc[i] }, line: { color: WHITE }, objectName: nm('concnum') });
  T(String(i + 1), cx + 0.12, KY + 0.32, 0.6, 0.6, { fontSize: 26, bold: true, color: WHITE, align: 'center', valign: 'middle', margin: 0 });
  T(t[0], cx + 0.82, KY + 0.32, ccw - 0.9, 0.6, { fontSize: 22, bold: true, color: cc[i], valign: 'middle', margin: 0 });
  T(t[1], cx + 0.15, KY + 1.0, ccw - 0.3, KH - 1.25, { fontSize: 19, valign: 'top', margin: 0 });
});

// ---------- references and acknowledgement ----------
s.addShape(pres.shapes.LINE, { x: M, y: RY - 0.1, w: W - 2 * M, h: 0, line: { color: NAVY, width: 2 }, objectName: nm('refline') });
const refs = [
  'Conn, K.L. et al. (1990). Canadian Plant Disease Survey 70(1), 19–22.',
  'Cross, J.F. et al. (2024). Frontiers in Plant Science 15, 1429879.',
  'Kokaly, R.F., Clark, R.N. (1999). Remote Sens. Environ. 67, 267–287.',
  'Li, H. et al. (2009). Analytica Chimica Acta 648(1), 77–84.',
  'Lundberg, S.M., Lee, S.-I. (2017). Adv. Neural Inf. Process. Syst. 30, 4765–4774.',
  'Lv, Z. et al. (2023). Precision Agriculture 24, 1593–1618.',
  'Ma, J. et al. (2026). IAENG Int. J. Applied Mathematics 56(11), 5380–5398.',
  'Mahlein, A.-K. et al. (2010). Precision Agriculture 11(4), 413–431.',
  'Pudil, P. et al. (1994). Pattern Recognition Letters 15(11), 1119–1125.',
  'Roberts, D.R. et al. (2017). Ecography 40(8), 913–929.',
  'Robnik-Šikonja, M., Kononenko, I. (2003). Machine Learning 53, 23–69.',
  'Sanjana Veni, D.V.N.D. et al. (2024). Pharma Innovation J. 13(4), 45–50.',
  'Savitzky, A., Golay, M.J.E. (1964). Analytical Chemistry 36(8), 1627–1639.',
  'Verma, P.K. et al. (2023). Int. J. Stat. Appl. Math. 8(5S), 01–05.'];
T('Key references', M, RY, 4.2, 0.45, { fontSize: 22, bold: true, color: NAVY, margin: 0 });
const rw = (W - 2 * M - 7.1) / 3, per = [5, 5, 4]; let ri = 0;
per.forEach((n, k) => {
  const runs = refs.slice(ri, ri + n).map((r, i) => ({ text: r, options: { breakLine: i < n - 1, paraSpaceAfter: 3 } })); ri += n;
  T(runs, M + k * (rw + 0.12), RY + 0.5, rw, 1.75, { fontSize: 16, color: GREY, margin: 0 });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: W - M - 6.8, y: RY + 0.02, w: 6.8, h: 2.05, fill: { color: BAND }, line: { color: NAVY, width: 1.25 }, rectRadius: 0.1, objectName: nm('ack') });
T([{ text: 'Acknowledgement', options: { bold: true, color: NAVY, fontSize: 21, breakLine: true } },
  { text: 'Division of Agricultural Physics, ICAR-IARI, New Delhi, for the field trial and the ASD FieldSpec facility. Ph.D. research: AI-based multimodal UAV sensing of white rust in mustard.', options: { fontSize: 18 } }],
  W - M - 6.65, RY + 0.12, 6.5, 1.85, { margin: 0, valign: 'top' });

(async () => {
  const out = path.join(__dirname, '..', 'outputs', 'White_rust_ASD_2025-26_poster_ISAP2027.pptx');
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  // pptxgenjs writes one <a:pPr> per run; keep only the first in each paragraph (otherwise bullets disappear in multi-run items)
  const JSZip = require('jszip'); const fs = require('fs');
  const zip = await JSZip.loadAsync(fs.readFileSync(out), { createFolders: false }); let fixed = 0;
  for (const f of Object.keys(zip.files).filter(n => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let xml = await zip.file(f).async('string');
    xml = xml.replace(/<a:p>([\s\S]*?)<\/a:p>/g, (m, inner) => {
      let first = true;
      const body = inner.replace(/<a:pPr\b[^>]*?(?:\/>|>[\s\S]*?<\/a:pPr>)/g, (pp) => { if (first) { first = false; return pp; } fixed++; return ''; });
      return '<a:p>' + body + '</a:p>';
    });
    // pptxgenjs gives tables shape ids 2, 3, ... that clash with other shapes; PowerPoint needs unique ids, so renumber all
    let sid = 0; xml = xml.replace(/<p:cNvPr id="\d+"/g, () => '<p:cNvPr id="' + (++sid) + '"');
    zip.file(f, xml, { createFolders: false });
  }
  fs.writeFileSync(out, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  console.log('written', out, '| extra paragraph properties removed:', fixed);
})();
