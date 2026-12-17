// Light presentation of the 2025-26 ASD leaf analysis (<= 60 slides): method + inline references + output per step, 1–2 line conclusion per result slide.
// Helpers (masters, chart, tbl, heat) copied from d5_ppt.js; data from pptdata.json.
// Part L ASD 2025-26 leaf analysis deck: native, editable charts (same data as the Excel workbook), step cards and references on every step slide.
const pptxgen = require('pptxgenjs'); const fs = require('fs'); const path = require('path');
const { applyTheme } = require('/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts/apply_theme.js');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'pptdata.json'), 'utf8')); const OUT = process.argv[2] || path.join(__dirname, 'ASD_2025-26_leaf_analysis_presentation.pptx');
const THEME = { name: 'PartL', headFontFace: 'Cambria', bodyFontFace: 'Calibri', colors: { dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '1F3864', lt2: 'F3F5F9', accent1: '1F3864', accent2: '2E7D32', accent3: 'C0392B', accent4: 'D9A400', accent5: '2F5D8A', accent6: '7F7F7F', hlink: '0563C1', folHlink: '7030A0' } };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE'; pres.theme = { headFontFace: 'Cambria', bodyFontFace: 'Calibri' }; pres.title = 'Leaf-level analysis of the 2025-26 ASD spectra (presentation)';
const C = pres.SchemeColor; const NAVY = '1F3864', GREEN = '2E7D32', RED = 'C0392B', GREY = '595959', LIGHT = 'F3F5F9';
pres.defineSlideMaster({ title: 'TITLE', background: { color: NAVY }, objects: [], slideNumber: undefined });
pres.defineSlideMaster({ title: 'SECTION', background: { color: NAVY }, objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontSize: 36, bold: true, color: 'FFFFFF', fontFace: 'Cambria' }, text: '' } }] });
pres.defineSlideMaster({ title: 'CONTENT', background: { color: 'FFFFFF' }, margin: [0.3, 0.4, 0.5, 0.4],
  objects: [{ rect: { x: 0, y: 0, w: 13.333, h: 0.95, fill: { color: LIGHT } } }, { line: { x: 0.4, y: 0.95, w: 12.53, h: 0, line: { color: NAVY, width: 1.25 } } },
            { text: { text: 'ASD leaf spectra 2025-26 · updated methodology · white rust of mustard', options: { x: 0.4, y: 7.08, w: 8, h: 0.3, fontSize: 9, color: '7F7F7F', fontFace: 'Calibri' } } },
            { placeholder: { options: { name: 'title', type: 'title', x: 0.4, y: 0.12, w: 12.5, h: 0.75, fontSize: 24, bold: true, color: NAVY, fontFace: 'Cambria', valign: 'middle' }, text: '' } }],
  slideNumber: { x: 12.4, y: 7.06, w: 0.6, h: 0.3, fontSize: 9, color: '7F7F7F', fontFace: 'Calibri' } });
let SEC = 'Introduction';
const section = (t, sub) => { SEC = t; pres.addSection({ title: t }); const s = pres.addSlide({ masterName: 'SECTION', sectionTitle: t }); s.addText(t, { placeholder: 'title' }); if (sub) s.addText(sub, { x: 0.8, y: 3.85, w: 11.7, h: 1.0, fontSize: 18, color: 'D6DCE5', fontFace: 'Calibri', isTextBox: true }); return s; };
const slide = (t) => { const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: SEC }); s.addText(t, { placeholder: 'title' }); return s; };
const refs = (s, t) => { if (t) s.addText([{ text: 'References: ', options: { bold: true } }, { text: t }], { x: 0.4, y: 6.62, w: 12.5, h: 0.42, fontSize: 9.5, italic: true, color: '404040', fontFace: 'Calibri', valign: 'top', isTextBox: true, margin: 0 }); };
const banner = (s, t, y = 6.12) => { s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.4, y, w: 12.5, h: 0.44, fill: { color: 'E2EFDA' }, line: { color: GREEN, width: 0.75 }, rectRadius: 0.06, objectName: 'output' }); s.addText([{ text: 'Output: ', options: { bold: true, color: GREEN } }, { text: t, options: { color: '1A1A1A' } }], { x: 0.55, y, w: 12.2, h: 0.44, fontSize: 12, fontFace: 'Calibri', valign: 'middle', isTextBox: true, margin: 0 }); };
const bul = (s, items, o) => s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 4 } })), { fontSize: 13, color: '1A1A1A', fontFace: 'Calibri', valign: 'top', isTextBox: true, ...o });
const fmtLabel = (vals) => vals.every(v => v === null || Number.isInteger(v)) ? '0' : (Math.max(...vals.filter(v => v !== null).map(Math.abs)) >= 10 ? '0.0' : '0.000');
function chart(s, id, x, y, w, h, o = {}) {
  const c = D.charts[id]; if (!c) { s.addText('(chart ' + id + ' not available)', { x, y, w, h, isTextBox: true }); return; }
  const base = { x, y, w, h, showTitle: true, title: c.title, titleFontSize: 11, titleColor: NAVY, titleFontFace: 'Calibri', chartColors: c.colors, catAxisLabelFontSize: 9, valAxisLabelFontSize: 9,
    catAxisLabelColor: '404040', valAxisLabelColor: '404040', valGridLine: { color: 'E3E3E3', size: 0.5 }, catGridLine: { style: 'none' }, showLegend: c.series.length > 1, legendPos: 'b', legendFontSize: 9,
    showCatAxisTitle: !!c.xlab, catAxisTitle: c.xlab || '', showValAxisTitle: !!c.ylab, valAxisTitle: c.ylab || '', catAxisTitleFontSize: 9.5, valAxisTitleFontSize: 9.5, catAxisTitleColor: '404040', valAxisTitleColor: '404040' };
  let type, data;
  if (c.kind === 'scatter') {
    type = pres.charts.SCATTER; data = [{ name: 'X', values: c.x }].concat(c.series.map(r => ({ name: r.name, values: r.values })));
    Object.assign(base, { lineSize: 1.5, lineDataSymbol: 'circle', lineDataSymbolSize: 4, valAxisLabelFormatCode: 'General', catAxisLabelFormatCode: 'General', catAxisLabelPos: 'low', valAxisLabelPos: 'low' });
    const xs = c.x.filter(v => v !== null), lo = Math.min(...xs), hi = Math.max(...xs);
    if (lo >= 350 && hi <= 2500 && hi - lo > 300) Object.assign(base, { catAxisMinVal: Math.floor(lo / 100) * 100, catAxisMaxVal: Math.ceil(hi / 100) * 100, catAxisMajorUnit: w < 5 ? 400 : 200 });
  } else if (c.kind === 'line') {
    const xs = c.x.map(Number); type = pres.charts.SCATTER; data = [{ name: 'X', values: xs }].concat(c.series.map(r => ({ name: r.name, values: r.values })));
    Object.assign(base, { lineSize: 1.5, lineDataSymbol: c.markers ? 'circle' : 'none', lineDataSymbolSize: 5, valAxisLabelFormatCode: 'General', catAxisLabelFormatCode: 'General', catAxisLabelPos: 'low', valAxisLabelPos: 'low' });
    const lo = Math.min(...xs), hi = Math.max(...xs);
    if (lo >= 350 && hi <= 2500 && hi - lo > 300) Object.assign(base, { catAxisMinVal: Math.floor(lo / 100) * 100, catAxisMaxVal: Math.ceil(hi / 100) * 100, catAxisMajorUnit: w < 5 ? 400 : 200 });
    else Object.assign(base, { catAxisMinVal: lo, catAxisMaxVal: hi });
  } else {
    type = pres.charts.BAR; data = c.series.map(r => ({ name: r.name, labels: c.x, values: r.values }));
    Object.assign(base, { barDir: c.kind === 'bar' ? 'bar' : 'col', barGapWidthPct: 60, catAxisOrientation: c.kind === 'bar' ? 'minMax' : 'minMax' });
    if (c.point_colors && c.series.length === 1) base.chartColors = c.point_colors;
    if (c.labels_on) Object.assign(base, { showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 8, dataLabelColor: '404040', dataLabelFormatCode: fmtLabel(c.series.flatMap(r => r.values)) });
  }
  if (c.ymin !== null && c.ymin !== undefined) { base.valAxisMinVal = c.ymin; base.valAxisMaxVal = c.ymax; }
  s.addChart(type, data, Object.assign(base, o));
}
function tbl(s, rows, x, y, w, colW, fs = 11, o = {}) {
  const hdr = rows[0].map(t => ({ text: t, options: { bold: true, color: 'FFFFFF', fill: { color: NAVY }, align: 'center', valign: 'middle' } }));
  const body = rows.slice(1).map((r, i) => r.map(t => ({ text: String(t), options: { fill: { color: i % 2 ? 'F2F2F2' : 'FFFFFF' }, valign: 'middle' } })));
  s.addTable([hdr].concat(body), { x, y, w, colW, fontSize: fs, fontFace: 'Calibri', color: '1A1A1A', border: { type: 'solid', pt: 0.5, color: 'BFBFBF' }, margin: 0.04, autoPage: false, ...o });
}
function heat(s, M, labels, x, y, cw, ch, maxv, color, title, fmt = (v) => String(v)) {
  if (title) s.addText(title, { x, y: y - 0.38, w: cw * (labels.length + 1), h: 0.34, fontSize: 11, bold: true, color: NAVY, isTextBox: true, margin: 0 });
  const rgb = (v) => { const t = Math.min(1, v / maxv); const c0 = [255, 255, 255], c1 = color; return c0.map((a, i) => Math.round(a + (c1[i] - a) * t).toString(16).padStart(2, '0')).join('').toUpperCase(); };
  const rows = [[{ text: '', options: { fill: { color: 'FFFFFF' } } }].concat(labels.map(l => ({ text: l, options: { bold: true, fill: { color: LIGHT }, align: 'center' } })))];
  M.forEach((r, i) => rows.push([{ text: labels[i], options: { bold: true, fill: { color: LIGHT }, align: 'center' } }].concat(r.map(v => ({ text: fmt(v), options: { fill: { color: rgb(v) }, align: 'center', color: v / maxv > 0.6 ? 'FFFFFF' : '1A1A1A' } })))));
  s.addTable(rows, { x, y, w: cw * (labels.length + 1), colW: Array(labels.length + 1).fill(cw), rowH: ch, fontSize: 10, fontFace: 'Calibri', border: { type: 'solid', pt: 0.5, color: 'BFBFBF' }, margin: 0.02 });
}// ======================================================================= light-deck helpers
const ST = Object.fromEntries(D.steps.map(s => [s.code, s]));
const F = D.facts, T = D.tabs;
const ALLTEXT = [];                      // every text placed on a slide (to build the reference list from the citations used)
const CITEC = '2F5D8A';
const keep = (t) => { ALLTEXT.push(String(t)); return t; };
function methodText(s, method, settings, x, w) {
  const runs = [{ text: 'Method and reference', options: { bold: true, color: NAVY, fontSize: 18, breakLine: true, paraSpaceAfter: 8 } }];
  method.forEach(([t, r]) => {
    keep(t); if (r) keep(r);
    runs.push({ text: t, options: { bullet: { indent: 16 }, fontSize: 16, color: '1A1A1A', breakLine: true, paraSpaceAfter: r ? 1 : 9 } });
    if (r) runs.push({ text: '\u00A0\u00A0\u00A0\u00A0\u00A0(' + r + ')', options: { fontSize: 13, italic: true, color: CITEC, breakLine: true, paraSpaceAfter: 9 } });
  });
  if (settings && settings.length) {
    runs.push({ text: 'Key settings', options: { bold: true, color: GREY, fontSize: 15, breakLine: true, paraSpaceBefore: 6, paraSpaceAfter: 4 } });
    settings.forEach((t, i) => { keep(t); runs.push({ text: t, options: { bullet: { indent: 16 }, fontSize: 14, color: '404040', breakLine: i < settings.length - 1, paraSpaceAfter: 3 } }); });
  }
  s.addText(runs, { x, y: 1.12, w, h: 5.0, valign: 'top', fontFace: 'Calibri', isTextBox: true, margin: 0.04 });
}
function output(s, t) {
  keep(t);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.4, y: 6.3, w: 12.5, h: 0.55, fill: { color: 'E2EFDA' }, line: { color: GREEN, width: 0.75 }, rectRadius: 0.06, objectName: 'output' });
  s.addText([{ text: 'Output: ', options: { bold: true, color: GREEN } }, { text: t, options: { color: '1A1A1A' } }], { x: 0.55, y: 6.3, w: 12.2, h: 0.55, fontSize: 13, fontFace: 'Calibri', valign: 'middle', isTextBox: true, margin: 0 });
}
function concl(s, t) {
  keep(t);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.4, y: 6.2, w: 12.5, h: 0.68, fill: { color: 'EAF1F8' }, line: { color: NAVY, width: 0.75 }, rectRadius: 0.06, objectName: 'conclusion' });
  s.addText([{ text: 'Conclusion: ', options: { bold: true, color: NAVY } }, { text: t, options: { color: '1A1A1A' } }], { x: 0.55, y: 6.2, w: 12.2, h: 0.68, fontSize: 13.5, fontFace: 'Calibri', valign: 'middle', isTextBox: true, margin: 0 });
}
function mslide(title, method, o = {}) {
  const s = slide(keep(title)); const W = o.visual ? 7.2 : 12.5;
  methodText(s, method, o.settings, 0.4, W);
  if (o.visual) o.visual(s, 7.85, 1.15, 5.05, 4.95);
  output(s, o.output); return s;
}
function rslide(title) { return slide(keep(title)); }
function statsV(items) {
  return (s, x, y, w, h) => {
    const n = items.length, gap = 0.15, hh = (h - gap * (n - 1)) / n;
    items.forEach(([v, l], i) => {
      keep(v); keep(l); const yy = y + i * (hh + gap);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: yy, w, h: hh, fill: { color: LIGHT }, line: { color: 'D0D7E2', width: 0.75 }, rectRadius: 0.08, objectName: 'stat ' + l });
      s.addText([{ text: v, options: { bold: true, fontSize: 24, color: NAVY, fontFace: 'Cambria', breakLine: true } }, { text: l, options: { fontSize: 12, color: GREY } }],
        { x: x + 0.1, y: yy, w: w - 0.2, h: hh, align: 'center', valign: 'middle', isTextBox: true, margin: 0.02 });
    });
  };
}
function flowV(items) {
  return (s, x, y, w, h) => {
    const n = items.length, gap = 0.32, hh = (h - gap * (n - 1)) / n;
    items.forEach(([t, sub], i) => {
      keep(t); keep(sub || ''); const yy = y + i * (hh + gap);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: yy, w, h: hh, fill: { color: i === n - 1 ? 'E2EFDA' : 'E8F1FA' }, line: { color: '7F7F7F', width: 0.75 }, rectRadius: 0.08, objectName: 'flow ' + t });
      s.addText([{ text: t, options: { bold: true, fontSize: 14, color: NAVY, breakLine: !!sub } }].concat(sub ? [{ text: sub, options: { fontSize: 11.5, color: '404040' } }] : []),
        { x: x + 0.08, y: yy, w: w - 0.16, h: hh, align: 'center', valign: 'middle', isTextBox: true, margin: 0.02 });
      if (i < n - 1) s.addShape(pres.shapes.LINE, { x: x + w / 2, y: yy + hh + 0.03, w: 0, h: gap - 0.06, line: { color: '404040', width: 1.5, endArrowType: 'triangle' } });
    });
  };
}
function grid4(s, ids, h = 2.42) { const P = [[0.4, 1.08], [6.7, 1.08], [0.4, 1.08 + h + 0.08], [6.7, 1.08 + h + 0.08]]; ids.forEach((id, i) => chart(s, id, P[i][0], P[i][1], 6.2, h)); }
function gradeLegend(s, id) {   // one legend for all charts of the slide (grade colours as in the charts)
  const c = D.charts[id]; const names = c.series.map(r => r.name.split(' (')[0]); const cols = c.colors;
  const runs = []; names.forEach((nm, i) => { runs.push({ text: '\u25A0 ', options: { color: cols[i % cols.length], fontSize: 14 } }); runs.push({ text: nm + '     ', options: { color: '404040', fontSize: 12 } }); });
  s.addText(runs, { x: 0.4, y: 0.98, w: 12.5, h: 0.32, align: 'center', valign: 'middle', fontFace: 'Calibri', isTextBox: true, margin: 0 });
}
const chartV = (id) => (s, x, y, w, h) => chart(s, id, x, y, w, h);
const tableV = (rows, colW, fs = 11) => (s, x, y, w, h) => { rows.forEach(r => r.forEach(keep)); tbl(s, rows, x, y, w, colW, fs); };
const pct = (a, b) => (100 * a / b).toFixed(0) + '%';

// ======================================================================= 1. introduction
pres.addSection({ title: 'Introduction' }); SEC = 'Introduction';
let s = pres.addSlide({ masterName: 'TITLE', sectionTitle: 'Introduction' });
s.addText('Leaf-level analysis of the 2025-26 ASD spectra', { x: 0.8, y: 1.6, w: 11.7, h: 1.0, fontSize: 36, bold: true, color: 'FFFFFF', fontFace: 'Cambria', isTextBox: true });
s.addText('White rust of Indian mustard – updated methodology: pre-processing, indices, continuum removal, feature selection and leaf models', { x: 0.8, y: 2.7, w: 11.7, h: 0.9, fontSize: 20, color: 'D6DCE5', fontFace: 'Calibri', isTextBox: true });
s.addText(keep('Steps L1–L7 · ASD FieldSpec leaf-clip spectra of 11 Feb, 24 Feb, 3 Mar and 13 Mar 2026 · grades of Conn et al. (1990) · ICAR-IARI, Division of Agricultural Physics'), { x: 0.8, y: 4.3, w: 11.7, h: 0.8, fontSize: 14, color: 'BFC9D9', fontFace: 'Calibri', isTextBox: true });

s = slide('The analysis at a glance');
const stat = (x, v, l) => { keep(l); s.addText(v, { x, y: 1.2, w: 2.9, h: 0.8, fontSize: 34, bold: true, color: NAVY, fontFace: 'Cambria', align: 'center', isTextBox: true }); s.addText(l, { x, y: 2.0, w: 2.9, h: 0.6, fontSize: 12, color: GREY, align: 'center', isTextBox: true }); };
stat(0.5, String(F.n_final), 'leaf spectra after checks (of ' + F.n_read + ' read)'); stat(3.6, '13', 'panels: 3 leaf positions, 3 stages, 3 varieties, 4 dates'); stat(6.7, F.n_train + ' / ' + F.n_test, 'training / test leaves (33 / 15 plots)'); stat(9.8, '3', 'tasks: detection, six grades, grade score');
T.best.forEach(r => r.forEach(keep)); tbl(s, T.best, 0.5, 3.0, 12.3, [2.9, 1.6, 2.6, 5.2], 12.5);
concl(s, 'A single leaf spectrum detects white rust well (macro-F1 0.845), but neighbouring grades overlap: exact grading reaches 43%, within one grade 80%.');

s = slide('Data and design (2025-26 season)');
methodText(s, [
  ['48 plots at ICAR-IARI: fungicide-protected block C (plots 1–12, healthy) and three unsprayed replications (plots 13–48, natural infection)', ''],
  ['3 varieties × 4 sowing dates (9 Dec, 18 Dec, 27 Dec 2025; 9 Jan 2026)', ''],
  ['ASD FieldSpec leaf clip, 350–2500 nm; leaves L3, L5 and the lowest green leaf (LL); 11 Feb, 24 Feb, 3 Mar, 13 Mar 2026', 'leaf-clip protocol as in Lv et al., 2023'],
  ['Each leaf graded 0, 1, 3, 5, 7 or 9 with area diagrams of 1–50% diseased leaf area', 'Conn et al., 1990'],
  ['Tasks: A = healthy vs diseased; B = six grades; C = grade as a number', '']], null, 0.4, 6.9);
chart(s, 'c02', 7.5, 1.1, 5.4, 4.95);
concl(s, 'Disease increased through the season: no grade 7–9 leaf on 11 Feb and 79% of them on 3 and 13 March, so dates and grades are linked.');

s = slide('Order of the steps');
const fb = (x, y, t, col, sub) => { keep(t); keep(sub); s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.3, h: 1.05, fill: { color: col }, line: { color: '7F7F7F', width: 0.75 }, rectRadius: 0.1, objectName: 'flow ' + t });
  s.addText([{ text: t, options: { bold: true, fontSize: 12.5, color: NAVY, breakLine: true } }, { text: sub, options: { fontSize: 11, color: '1A1A1A' } }], { x: x + 0.04, y, w: 2.22, h: 1.05, align: 'center', valign: 'middle', isTextBox: true, margin: 0.02 }); };
const X5 = [0.45, 3.0, 5.55, 8.1, 10.65], Y3 = [1.25, 2.95, 4.65];
const FL = [[['L1 Leaf table', F.n_read + ' → ' + F.n_final + ' leaves'], ['L2 Split by plot', '33 training / 15 test plots'], ['L3 Pre-processing', 'smoothing, derivative, 5 nm'], ['L4 Indices', '48 indices + red edge'], ['L4.1 Continuum removal', '21 band-depth parameters']],
            [['L5.5 Feature set', 'VIF < 10 → DSF'], ['L5.4 Filter + ReliefF', 'leaf VI (5 per task)'], ['L5.3 Leaf indices', 'NDSI, RSI, WRI'], ['L5.2 Optimal bands', 'R² maps → SHAP-CARS'], ['L5.1 Leaf response', 'curves in 13 panels']],
            [['L5.6–L5.7', 'JM separability; PCA'], ['L6 Models', 'ML (SFFS + grid); networks'], ['L7 Test metrics', F.n_test + ' test leaves, once'], null, null]];
const FC = ['E8F1FA', 'EAF5E4', 'F6E6F0'];
FL.forEach((row, r) => row.forEach((b, i) => { if (b) fb(X5[i], Y3[r], b[0], FC[r], b[1]); }));
const arr = (x1, y1, x2, y2) => s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: x2 < x1, line: { color: '404040', width: 1.5, endArrowType: 'triangle' } });
for (let i = 0; i < 4; i++) { arr(X5[i] + 2.3, Y3[0] + 0.52, X5[i + 1], Y3[0] + 0.52); arr(X5[i + 1], Y3[1] + 0.52, X5[i] + 2.3, Y3[1] + 0.52); }
for (let i = 0; i < 2; i++) arr(X5[i] + 2.3, Y3[2] + 0.52, X5[i + 1], Y3[2] + 0.52);
arr(X5[4] + 1.15, Y3[0] + 1.05, X5[4] + 1.15, Y3[1]); arr(X5[0] + 1.15, Y3[1] + 1.05, X5[0] + 1.15, Y3[2]);
s.addText(keep('Blue = data preparation · green = feature selection (training leaves only; L5.1 and L5.7 describe all leaves) · pink = models and test.'), { x: 0.45, y: 5.95, w: 12.4, h: 0.4, fontSize: 12, italic: true, color: GREY, isTextBox: true });

// ======================================================================= L1
pres.addSection({ title: 'L1 Leaf table' }); SEC = 'L1 Leaf table';
mslide('Step L1 – Leaf table and data checks', [
  ['Four ASD files read into one table: one row per leaf with date, plot, variety, sowing date, growth stage, leaf position, grade and 2151 reflectance values', 'Chen et al., 2023; Lv et al., 2023'],
  ['Grades 0–9 kept as recorded with the area-diagram key', 'Conn et al., 1990'],
  ['Checks: leaf positions L3, L5, LL only; exact duplicate spectra removed; reflectance within 0–1 (400–2400 nm); plot plan joined by plot number', '']],
  { visual: statsV([[String(F.n_read), 'spectra read'], [F.n_L4 + ' + ' + F.n_dup, 'removed: L4 leaves + exact duplicate spectra'], [String(F.n_final), 'leaves in the final table']]),
    output: 'Checked leaf table of ' + F.n_final + ' leaves (grades 0/1/3/5/7/9 = 552/389/409/501/278/126) → L2.' });
s = rslide('L1 results: sample flow and checks');
chart(s, 'c01', 0.4, 1.1, 5.6, 4.95);
{ const rows = T.checks.filter(r => !/splice|Detector/i.test(r[1])).map(r => [r[1], r[2].length > 60 ? r[2].slice(0, 58) + '…' : r[2], r[3]]); rows[0] = ['Check', 'Result', 'Status']; rows.forEach(r => r.forEach(keep)); tbl(s, rows, 6.2, 1.15, 6.7, [2.2, 3.7, 0.8], 10); }
concl(s, F.n_read + ' spectra gave ' + F.n_final + ' leaves; all checks passed, every plot was sampled on every date and no leaf of the protected block had a grade above 0.');
s = rslide('L1 results: grades by leaf position, growth stage and variety');
chart(s, 'c03', 0.4, 1.1, 4.1, 4.95); chart(s, 'c04', 4.6, 1.1, 4.1, 4.95); chart(s, 'c05', 8.8, 1.1, 4.1, 4.95);
concl(s, 'Lower leaves are more diseased (grades 7–9: L3 11%, L5 18%, LL 27%); vegetative-stage leaves are mostly healthy (43% grade 0); V3 is slightly less severe (14% grades 7–9 vs 19–21%).');

// ======================================================================= L2
pres.addSection({ title: 'L2 Split by plot' }); SEC = 'L2 Split by plot';
mslide('Step L2 – Split by plot', [
  ['Plots, not leaves, are split: the 15 test plots of the 2026-27 plan (4 healthy + 11 unsprayed) form the test set; the other 33 plots are used for all selection and training', 'Ma et al., 2026; Roberts et al., 2017'],
  ['Inner validation by plot: GroupKFold(3) for machine learning; 11 validation plots for the networks', 'Tian et al., 2021; Lv et al., 2023'],
  ['Reason: leaves of one plot share plants, conditions and grading; a leaf-level split would overstate accuracy', 'Roberts et al., 2017']],
  { visual: tableV([['Step', 'All leaves', 'Training', 'Test'], ['L1–L4.1 table, pre-processing, indices, CR', '✓', '', ''], ['L5.1 response, L5.7 PCA', '✓', '', ''], ['L5.2–L5.6 selection', '', '✓', '—'], ['L6 models', '', '✓', '—'], ['L7 test metrics', '', '', '✓ once']], [2.45, 0.85, 0.9, 0.85], 11),
    output: F.n_train + ' training leaves (33 plots; network fitting ' + F.n_fit + ' + validation ' + F.n_val + ') and ' + F.n_test + ' test leaves (15 plots, 30.3%) → L3–L7.' });
s = rslide('L2 results: grade distribution of each part');
chart(s, 'c06', 0.4, 1.1, 4.1, 4.95); chart(s, 'c07', 4.6, 1.1, 4.1, 4.95); chart(s, 'c07b', 8.8, 1.1, 4.1, 4.95);
concl(s, 'No plot is on both sides; all six grades occur in every part in similar proportions (grade 0: 24% of training and 25% of test leaves).');

// ======================================================================= L3
pres.addSection({ title: 'L3 Pre-processing' }); SEC = 'L3 Pre-processing';
mslide('Step L3 – Pre-processing', [
  ['Savitzky–Golay smoothing, window 11 bands, polynomial order 2', 'Savitzky and Golay, 1964; Falcioni et al., 2026; Liu et al., 2026b'],
  ['First derivative with the same filter', 'Liu et al., 2026b; Lv et al., 2023'],
  ['Trimmed to 400–2400 nm (noisy detector ends removed); water bands kept because the leaf clip has its own light source', 'Meng et al., 2020'],
  ['5-nm band means for the band searches; features z-scored with training-leaf constants only', 'band averaging as in Mandal et al., 2023']],
  { visual: statsV([['2001 → 401', 'bands (1 nm → 5 nm), reflectance and derivative'], ['0.00017', 'residual SD between raw and smoothed spectra']]),
    output: 'Smoothed reflectance and first derivative (401 + 401 bands of 5 nm per leaf; 1-nm spectra kept for L4 and L4.1).' });
s = rslide('L3 results: smoothing and first derivative');
chart(s, 'c09', 0.4, 1.1, 6.2, 4.95); chart(s, 'c10', 6.7, 1.1, 6.2, 4.95);
concl(s, 'Smoothing removed only noise (residual SD 0.00017); the derivative peak of the grade-9 leaf is lower and earlier (700 nm) than that of the grade-0 leaf (715 nm).');

// ======================================================================= L4
pres.addSection({ title: 'L4 Indices and red edge' }); SEC = 'L4 Indices and red edge';
mslide('Step L4 – Spectral indices and red-edge parameters', [
  ['48 published indices: greenness, pigment ratios, stress, water and SWIR disease indices', 'Zhang et al., 2012; Mahlein et al., 2013; Apan et al., 2004; Mandal et al., 2022; Selvaprakash et al., 2026'],
  ['Red-edge parameters from the first derivative (680–760 nm): position (REP), amplitude (Dr) and area (SDr)', 'Horler et al., 1983; Filella and Peñuelas, 1994']],
  { visual: tableV(T.l4groups, [2.6, 0.8, 1.65], 11), output: '51 features per leaf (48 indices + REP, Dr, SDr) → L5.1, L5.4.' });
s = rslide('L4 results: the red edge moves with the grade');
chart(s, 'c12b', 0.4, 1.1, 6.2, 4.95, { lineSize: 2.0 }); chart(s, 'c12c', 6.7, 1.1, 6.2, 1.6); chart(s, 'c12d', 6.7, 2.77, 6.2, 1.6); chart(s, 'c12e', 6.7, 4.44, 6.2, 1.6);
concl(s, 'REP shifts from 709.0 nm (grade 0) to 701.4 nm (grade 9), a blue shift of 7.6 nm; Dr falls by 16% – chlorophyll loss. Strongest published index: RVSI (r = 0.55).');

// ======================================================================= L4.1
pres.addSection({ title: 'L4.1 Continuum removal' }); SEC = 'L4.1 Continuum removal';
mslide('Step L4.1 – Continuum removal', [
  ['Upper convex hull over 400–2400 nm; continuum-removed reflectance CR = reflectance / hull', 'Kokaly and Clark, 1999; Shukla et al., 2023'],
  ['Band depth in 7 absorption regions (pigment 400–750 nm, water 930–2100 nm, dry matter 2100–2400 nm): maximum depth, its wavelength and area → 21 parameters', 'Kokaly and Clark, 1999'],
  ['Same approach as the continuum-removal study of Alternaria blight of mustard', 'Shukla et al., 2023']],
  { visual: chartV('k02'), output: 'Whole-spectrum CR curves and 21 band-depth parameters per leaf → L5.1, L5.4.' });
s = rslide('L4.1 results: mean CR of each grade and band depth by region');
chart(s, 'k01', 0.4, 1.1, 6.2, 4.95); chart(s, 'k04', 6.7, 1.1, 6.2, 4.95);
concl(s, 'Absorption features become shallower with the grade in every region (maximum depth 561–750 nm: 0.793 → 0.679): less chlorophyll and water in diseased leaves.');
s = rslide('L4.1 results: the 21 parameters and their relation with the grade');
chart(s, 'k05', 0.4, 1.1, 5.4, 4.95); T.crreg.forEach(r => r.forEach(keep)); tbl(s, T.crreg, 6.0, 1.15, 6.9, [1.15, 2.25, 1.35, 1.35, 0.8], 10.5);
concl(s, 'Strongest parameter: band area 561–750 nm (r = −0.54), then depths at 561–750 and 1350–1800 nm; the 2100–2400 nm area hardly changes (r = −0.16).');

// ======================================================================= L5.1
pres.addSection({ title: 'L5.1 Leaf response' }); SEC = 'L5.1 Leaf response';
mslide('Step L5.1 – Leaf response to white rust', [
  ['Mean reflectance, first derivative and CR of each grade; difference from grade 0 (%)', 'Mahlein et al., 2010; Lv et al., 2023'],
  ['Pearson r of every band, CR band and index with the grade; "sensitive region" = |r| > 0.65', 'Shukla et al., 2023'],
  ['Repeated in 13 panels – 3 leaf positions, 3 growth stages, 3 varieties, 4 dates (≥ 5 leaves per grade)', 'stage-wise analysis as in Tian et al., 2021'],
  ['Red-edge position and amplitude of every grade in each panel', 'Zhang et al., 2012']],
  { visual: statsV([['13', 'panels (strata)'], ['0.616', 'highest |r| (first derivative, 800 nm)'], ['none', 'band with |r| > 0.65']]), output: 'Response curves and correlation tables → interpretation of L5.2–L5.6.' });
s = rslide('L5.1 results: mean reflectance and difference from grade 0');
chart(s, 'c11', 0.4, 1.1, 6.2, 4.95); chart(s, 'c13', 6.7, 1.1, 6.2, 4.95);
concl(s, 'With the grade, reflectance rises in the red (680 nm: +45% at grade 9) and water bands (1450 nm: +50%; 1950 nm: +70%) and falls in the NIR (800 nm: −9%).');
s = rslide('L5.1 results: correlation with the grade and the strongest features');
chart(s, 'c14', 0.4, 1.1, 6.2, 3.3); T.sens.forEach(r => r.forEach(keep)); tbl(s, T.sens, 0.5, 4.5, 6.0, [1.8, 1.0, 1.0, 2.2], 11); chart(s, 'c15', 6.7, 1.1, 6.2, 4.95);
concl(s, 'The derivative correlates best (|r| 0.616 at 800 nm), CR 0.539 and reflectance 0.457; no band passes |r| > 0.65 (Shukla et al., 2023). Best single feature: RVSI (r = 0.55).');
s = rslide('L5.1 results: correlation of the first derivative in each panel');
chart(s, 'c16', 0.4, 1.1, 4.6, 4.95); [['c17f1', 5.1, 1.1], ['c17f2', 9.0, 1.1], ['c17f3', 5.1, 3.6], ['c17f4', 9.0, 3.6]].forEach(([id, x, y]) => chart(s, id, x, y, 3.85, 2.45));
concl(s, 'In 11 of 13 panels the derivative r peaks at 785–860 nm (|r| 0.49–0.65), always above the reflectance (|r| 0.21–0.52); 11 Feb is weak (0.33, few diseased leaves).');
const FAMR = [['leaf position and growth stage', [[1, 3], [2, 3]], 'All leaf positions and the flowering and pod stages respond alike at grade 9 (680 nm +34 to +47%, 1950 nm +43 to +89%); vegetative leaves (up to grade 7) change mainly in the red edge (+35% at 695 nm) and hardly in the water bands (below +9%).'],
  ['variety and date', [[3, 3], [4, 4]], 'The three varieties respond alike (680 nm +43 to +46% at grade 9); the response grows through the season – below 8% on 11 Feb (highest grade 5), largest on 3 Mar (680 nm +50%, 1950 nm +103%).']];
FAMR.forEach(([fam, rowsF, c]) => {
  s = rslide('L5.1 results: difference from grade 0 (%) by ' + fam); gradeLegend(s, 'vD' + rowsF[0][0] + '1');
  rowsF.forEach(([fi, n], r) => { const w = n === 3 ? 4.1 : 3.06, dx = n === 3 ? 4.2 : 3.15; for (let li = 1; li <= n; li++) chart(s, 'vD' + fi + li, 0.4 + (li - 1) * dx, 1.3 + r * 2.45, w, 2.4, { showLegend: false }); });
  concl(s, c);
});
s = rslide('L5.1 results: red-edge position and amplitude in each panel');
['rer1', 'rer2', 'rer3', 'rer4'].forEach((id, i) => chart(s, id, 0.4 + i * 3.15, 1.08, 3.06, 2.5)); ['red1', 'red2', 'red3', 'red4'].forEach((id, i) => chart(s, id, 0.4 + i * 3.15, 3.62, 3.06, 2.5));
concl(s, 'REP of the highest grade lies 1.2–8.5 nm below grade 0 in all 13 panels, and Dr is lower in 12 of 13: the red-edge blue shift is not a date or leaf-position artefact.');

// ======================================================================= L5.2
pres.addSection({ title: 'L5.2 Optimal bands' }); SEC = 'L5.2 Optimal bands';
mslide('Step L5.2 – Effective ranges and optimal wavelengths', [
  ['NDSI and RSI R² maps of all 5-nm band pairs with the grade; effective ranges = bands with R² > 0.5, or the top 5% of each map when no pair reaches 0.5', 'Ma et al., 2026'],
  ['SHAP ranking of reflectance and derivative bands in the ranges (random forest, 500 trees); top 40% kept', 'Lundberg and Lee, 2017; Breiman, 2001'],
  ['CARS with PLS (components by Monte-Carlo cross-validation); subset with the lowest GroupKFold(3) RMSE = optimal wavelengths (OW)', 'Li et al., 2009; Ma et al., 2026']],
  { visual: flowV([['474 candidate bands', 'reflectance + derivative in the ranges'], ['190 bands', 'top 40% by SHAP'], ['38 optimal wavelengths', 'CARS, GroupKFold(3) RMSE 1.998']]), output: '38 optimal wavelengths (all first-derivative bands) → L5.5.' });
s = rslide('L5.2 results: R² maps and effective ranges');
s.addImage({ path: path.join(__dirname, 'fig', 'h01_ndsi.png'), x: 0.4, y: 1.2, w: 4.4, h: 3.83 }); s.addImage({ path: path.join(__dirname, 'fig', 'h02_rsi.png'), x: 4.9, y: 1.2, w: 4.4, h: 3.83 });
T.ranges.forEach(r => r.forEach(keep)); tbl(s, T.ranges, 9.5, 1.3, 3.4, [1.3, 0.65, 0.65, 0.8], 11.5);
concl(s, 'Best pair NDSI/RSI(795, 805) explains only R² = 0.355; with no pair reaching 0.5, the top-5% rule gave six effective ranges (237 bands, 520–2090 nm).');
s = rslide('L5.2 results: SHAP, PLS components and the optimal wavelengths');
chart(s, 'c21', 0.4, 1.1, 4.3, 4.95); chart(s, 'c25', 4.85, 1.1, 8.05, 3.2); chart(s, 'c22', 4.85, 4.38, 8.05, 1.72);
concl(s, 'SHAP favours red-edge and NIR-shoulder derivative bands; CARS (14 PLS components) kept 38 first-derivative bands: green, red/red edge, 970-nm water, 1190–1465 and 1725–1820 nm.');

// ======================================================================= L5.3
pres.addSection({ title: 'L5.3 Leaf indices' }); SEC = 'L5.3 Leaf indices';
mslide('Step L5.3 – Leaf indices: best NDSI, RSI and the White Rust Index', [
  ['Best NDSI and RSI band pairs (bands ≥ 10 nm apart)', 'Thenkabail et al., 2004'],
  ['White Rust Index WRI = NDSI(λ1, λ2) + w·R(λ3) with w from −1 to 1; chosen by |r| with the grade', 'Mahlein et al., 2013'],
  ['Balanced accuracy of healthy vs diseased (one threshold) reported as a second score', 'Mahlein et al., 2013']],
  { visual: statsV([['NDSI(780, 830)', 'WRI chosen (w = 0, no third band)'], ['r = −0.591', 'correlation with the grade'], ['0.760', 'balanced accuracy, healthy vs diseased']]), output: 'NDSI_best, RSI_best and WRI for every leaf → L5.4.' });
s = rslide('L5.3 results: WRI search and WRI by grade');
chart(s, 'c27', 0.4, 1.1, 4.3, 3.4); T.wri_w.forEach(r => r.forEach(keep)); tbl(s, T.wri_w, 0.5, 4.6, 4.1, [0.6, 0.8, 0.8, 0.8, 1.1], 10); chart(s, 'c26', 4.9, 1.1, 8.0, 4.95);
concl(s, 'A third band did not help (best w = 0): WRI = NDSI(780, 830) on the NIR shoulder falls steadily from grade 0 to grade 9 (r = −0.591).');

// ======================================================================= L5.4
pres.addSection({ title: 'L5.4 Filter and ReliefF' }); SEC = 'L5.4 Filter and ReliefF';
mslide('Step L5.4 – Redundancy filter and ReliefF ranking', [
  ['Pool of 75 features: 48 indices, 3 red-edge parameters, 21 CR parameters, NDSI_best, RSI_best, WRI', ''],
  ['Greedy redundancy filter: keep the most relevant feature, remove every feature with |r| > 0.9 to a kept one, repeat', 'Lin et al., 2024; Nitu et al., 2025'],
  ['ReliefF (Tasks A, B) or RReliefF (Task C), k = 10; top five per task = leaf vegetation-index set (VI)', 'Kira and Rendell, 1992; Robnik-Šikonja and Kononenko, 2003']],
  { visual: chartV('c28d'), output: 'Leaf VI: five features per task → L5.5.' });
s = rslide('L5.4 results: ReliefF weights and the leaf VI');
chart(s, 'c28a', 0.4, 1.1, 4.1, 2.9); chart(s, 'c28b', 4.6, 1.1, 4.1, 2.9); chart(s, 'c28c', 8.8, 1.1, 4.1, 2.9); T.vi.forEach(r => r.forEach(keep)); tbl(s, T.vi, 0.4, 4.15, 12.5, [1.0, 3.8, 3.8, 3.9], 11.5);
concl(s, 'The filter kept 29–31 of 75 features; CR parameters fill 3, 2 and 2 of the five VI places (A, B, C) and the 1940-nm water-band wavelength (CR_lam_1800_2100) is selected in every task.');

// ======================================================================= L5.5
pres.addSection({ title: 'L5.5 Feature set' }); SEC = 'L5.5 Feature set';
mslide('Step L5.5 – Disease-specific feature set (VIF < 10)', [
  ['Pool the 38 optimal wavelengths and the 5 VI features of each task (43 features)', ''],
  ['Remove the feature with the largest variance inflation factor, one at a time, until all VIF < 10', 'Lv et al., 2023']],
  { visual: statsV([['43 → 17', 'Task A features'], ['43 → 16', 'Task B features'], ['43 → 16', 'Task C features']]), output: 'Leaf disease-specific feature set (DSF) of each task → L5.6, L6.' });
s = rslide('L5.5 results: the leaf disease-specific feature set');
T.dsf.forEach(r => r.forEach(keep)); tbl(s, T.dsf, 0.4, 1.15, 7.4, [0.7, 0.9, 5.8], 11); chart(s, 'c29', 8.0, 1.1, 4.9, 4.95);
concl(s, '13 first-derivative bands are shared by all tasks (green, red, red edge, 970-nm water, SWIR 1190–1820 nm); CR parameters complete each set, CR_lam_1800_2100 in all three.');

// ======================================================================= L5.6 – L5.7
pres.addSection({ title: 'L5.6–L5.7 Separability and PCA' }); SEC = 'L5.6–L5.7 Separability and PCA';
mslide('Steps L5.6–L5.7 – Separability of the grades and PCA', [
  ['L5.6: Jeffries–Matusita (JM) distance between every pair of grades on the task-B DSF (0 = identical, 2 = fully separable)', 'Mandal et al., 2023'],
  ['L5.7: principal component analysis of the z-scored 5-nm reflectance of all leaves; scores with 95% grade ellipses and loadings', 'Jolliffe and Cadima, 2016']],
  { visual: statsV([['15', 'grade pairs (JM)'], ['401', 'bands in the PCA']]), output: 'JM matrix (expected confusion between grades) and PCA scores and loadings → interpretation of L6–L7.' });
s = rslide('L5.6 results: JM distance between grades');
{ const M = T.jm.slice(1).map(r => r.slice(1).map(Number)); heat(s, M, T.jm[0].slice(1), 0.6, 1.6, 0.78, 0.55, 2, [192, 57, 43], keep('JM matrix (0 = identical, 2 = separable)'), v => v.toFixed(2)); }
chart(s, 'c30', 6.4, 1.1, 6.5, 4.95);
concl(s, 'Only grade 0 vs 9 is nearly separable (JM 1.94); neighbouring grades overlap (JM 0.51–0.93), so the six-grade task will confuse adjacent grades.');
s = rslide('L5.7 results: variance, loadings and scores');
chart(s, 'c18', 0.4, 1.1, 4.2, 2.45); chart(s, 'c19', 0.4, 3.6, 4.2, 2.45); chart(s, 'c20', 4.75, 1.1, 8.15, 4.95);
concl(s, 'PC1–PC3 explain 94.8% of the variance; the grades overlap strongly and shift only gradually with severity – consistent with the low JM of neighbouring grades.');

// ======================================================================= L6
pres.addSection({ title: 'L6 Leaf models' }); SEC = 'L6 Leaf models';
mslide('Step L6 – Leaf models', [
  ['Input: the leaf DSF of each task (16–17 features)', ''],
  ['Machine learning: SVM/SVR, random forest, k-NN, PLS-DA/PLSR; feature subset by SFFS, then grid search, both with GroupKFold(3) by plot', 'Pudil et al., 1994; Tian et al., 2021; Chen et al., 2023'],
  ['Networks: DNN-F1 (all tasks); DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto on pseudo-images (Tasks A, B); AdamW, early stopping on 11 validation plots', 'Ma et al., 2026; Loshchilov and Hutter, 2019'],
  ['Stability: SFFS repeated over random GroupKFold(3) divisions', 'Tian et al., 2021']],
  { output: 'Fitted machine-learning models and networks → predicted once on the test leaves (L7).' });
s = rslide('L6 results: SFFS and grid search of the machine-learning models');
T.ml.forEach(r => r.forEach(keep)); tbl(s, T.ml, 0.4, 1.15, 12.5, [0.7, 1.0, 1.5, 7.2, 2.1], 11.5);
concl(s, 'Random forest had the best inner-fold score in all three tasks (A 0.862, B 0.416, C RMSE 1.97); SFFS kept 5–13 of the 16–17 DSF features, PLS lagged in every task.');
s = rslide('L6 results: network training');
chart(s, 'c32a', 0.4, 1.1, 4.1, 2.75); chart(s, 'c32b', 4.6, 1.1, 4.1, 2.75); chart(s, 'c32c', 8.8, 1.1, 4.1, 2.75);
{ const h = T.dl[0], ra = T.dl.slice(1).filter(r => r[0] !== 'B'), rb = T.dl.slice(1).filter(r => r[0] === 'B'); T.dl.forEach(r => r.forEach(keep)); tbl(s, [h].concat(ra), 0.4, 3.95, 6.1, [0.6, 1.9, 1.1, 1.1, 1.4], 10); tbl(s, [h].concat(rb), 6.8, 3.95, 6.1, [0.6, 1.9, 1.1, 1.1, 1.4], 10); }
concl(s, 'Validation accuracy peaked early (best epochs 7–148): OA 0.897–0.935 for detection and 0.456–0.498 for the six grades.');
s = rslide('L6 results: stability of the SFFS selection');
chart(s, 'c40a', 0.4, 1.1, 4.1, 4.95); chart(s, 'c40b', 4.6, 1.1, 4.1, 4.95); chart(s, 'c40c', 8.8, 1.1, 4.1, 4.95);
concl(s, 'FD1810 and CR_lam_1800_2100 were chosen in at least 90% of the repeated divisions in all three tasks: the SWIR water features are the most stable inputs.');

// ======================================================================= L7
pres.addSection({ title: 'L7 Test metrics' }); SEC = 'L7 Test metrics';
mslide('Step L7 – Test metrics', [
  ['Each model predicts the ' + F.n_test + ' test leaves of 15 plots once', ''],
  ['Task A: macro-F1, overall accuracy, kappa, sensitivity, specificity, AUC', 'Sokolova and Lapalme, 2009; Cohen, 1960'],
  ['Task B: also within-one-grade accuracy and quadratic weighted kappa', 'Cohen, 1968; Cross et al., 2024'],
  ['Task C: R², RMSE, RPD; 95% confidence intervals by resampling whole test plots (2000 times)', 'Efron and Tibshirani, 1993']],
  { visual: statsV([['0.845', 'Task A macro-F1 (SVM)'], ['0.798', 'Task B within one grade (RF)'], ['0.504', 'Task C R² (RF)']]), output: 'Test metrics of every model, by task and by stratum.' });
s = rslide('L7 results: main metric of every model');
chart(s, 'c33a', 0.4, 1.1, 4.1, 4.95); chart(s, 'c33b', 4.6, 1.1, 4.1, 4.95); chart(s, 'c33c', 8.8, 1.1, 4.1, 4.95);
concl(s, 'Best: SVM for detection (macro-F1 0.845) and RF for six grades (0.375) and the score (R² 0.504); no network beat them on the 16–17 tabular features.');
s = rslide('L7 results: Task A – detection of diseased leaves');
T.metA.forEach(r => r.forEach(keep)); tbl(s, T.metA, 0.4, 1.15, 7.0, [1.6, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9], 10.5);
heat(s, T.confA.m, T.confA.labels, 0.6, 4.4, 1.15, 0.42, Math.max(...T.confA.m.flat()), [47, 93, 138], keep('Confusion matrix (' + F.best.A + ')'));
chart(s, 'c36', 7.6, 1.1, 5.3, 4.95);
concl(s, 'SVM detects diseased leaves of new plots with sensitivity 0.877 and specificity 0.871 (OA 0.876, AUC 0.941).');
s = rslide('L7 results: Task B – six grades');
T.metB.forEach(r => r.forEach(keep)); tbl(s, T.metB, 0.4, 1.15, 5.8, [1.6, 0.8, 0.8, 0.9, 0.85, 0.85], 10.5);
heat(s, T.confB.m, T.confB.labels, 0.5, 4.2, 0.62, 0.27, Math.max(...T.confB.m.flat()), [47, 93, 138], keep('Confusion matrix (' + F.best.B + ')'));
chart(s, 'c35', 6.4, 1.1, 6.5, 4.95);
concl(s, 'The exact grade is right for 43% of leaves but within one grade for 80% (QWK 0.676): most errors are between neighbouring grades, as reported by Cross et al. (2024).');
s = rslide('L7 results: Task C – grade as a number');
T.metC.forEach(r => r.forEach(keep)); tbl(s, T.metC, 0.4, 1.15, 5.6, [1.6, 1.0, 1.0, 1.0, 1.0], 11.5); chart(s, 'c37', 6.2, 1.1, 6.7, 4.95);
concl(s, 'Random forest explains half of the grade variation (R² 0.504, RMSE 1.93 grade units, RPD 1.42): useful for ranking leaves, not for exact scores.');
s = rslide('L7 results: performance by leaf position, stage, date and variety');
chart(s, 'c38a', 0.4, 1.1, 4.1, 4.95); chart(s, 'c38b', 4.6, 1.1, 4.1, 4.95); chart(s, 'c38c', 8.8, 1.1, 4.1, 4.95);
concl(s, 'Detection is stable across leaf positions and varieties (macro-F1 0.83–0.87) and weakest on 11 Feb (0.67), when few leaves were diseased; the score fails on that date (R² −0.16).');
s = rslide('L7 results: low-severity check');
chart(s, 'c39', 0.4, 1.1, 7.2, 4.95); T.low.forEach(r => r.forEach(keep)); tbl(s, T.low, 7.8, 1.2, 5.1, [0.5, 1.0, 2.1, 0.7, 0.8], 10.5);
concl(s, '74% of grade-1 test leaves were detected as diseased by SVM (up to 83% by ConvNeXt V2-Atto), against 88% of all diseased leaves: light infection is the hardest to detect.');

// ======================================================================= findings, literature, references
pres.addSection({ title: 'Findings and references' }); SEC = 'Findings and references';
s = slide('Main findings');
{ const fnd = ['Red edge: REP 709.0 → 701.4 nm from grade 0 to 9 (blue shift 7.6 nm); Dr −16% – chlorophyll loss.', 'Reflectance at grade 9: red +45%, water bands +50 to +70%, NIR −9%; the red and water-band rise appears in all 13 panels, the NIR fall in 11 of 13.',
    'Continuum removal: every absorption band becomes shallower; CR parameters fill 2–3 of the five VI places in each task.', 'Strongest single signal: first derivative at 800 nm (|r| 0.616); White Rust Index = NDSI(780, 830), r = −0.591.',
    'Feature set: 13 first-derivative bands shared by all tasks plus SWIR water-band CR parameters.', 'Detection (A): SVM macro-F1 0.845, AUC 0.941. Six grades (B): RF 43% exact, 80% within one grade. Score (C): RF R² 0.504.'];
  fnd.forEach(keep); bul(s, fnd, { x: 0.4, y: 1.2, w: 12.5, h: 4.85, fontSize: 18, paraSpaceAfter: 10 }); }
concl(s, 'A leaf-clip spectrum detects white rust reliably; exact grades remain difficult because neighbouring grades overlap spectrally (JM 0.51–0.93).');
s = slide('Findings compared with the literature');
{ const rows = T.lit.filter(r => !/^Hueni|^Meyer/.test(r[0])); rows.forEach(r => r.forEach(keep)); tbl(s, rows, 0.4, 1.12, 12.5, [2.0, 3.6, 3.6, 3.3], 11); }
concl(s, 'The direction of the spectral changes agrees with other leaf diseases; grade separation is weaker than in canopy or whole-leaf image studies.');
// reference list = references cited on the slides
const TXT = ALLTEXT.join(' \n ');
const cited = D.refs.filter(r => {
  const m = r.match(/^([^,]+),.*?\((\d{4}[a-z]?)\)/); if (!m) return false;
  const sur = m[1].trim(), yr = m[2];
  const rx = new RegExp(sur.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + "(?: et al\\.| and [^,()]+?)?,? \\(?" + yr + "(?![0-9a-z])");
  return rx.test(TXT);
});
const half = Math.ceil(cited.length / 2);
[cited.slice(0, half), cited.slice(half)].forEach((part, k) => { s = slide('References (' + (k + 1) + '/2)'); s.addText(part.map((t, i) => ({ text: t, options: { breakLine: i < part.length - 1, paraSpaceAfter: 3 } })), { x: 0.4, y: 1.1, w: 12.5, h: 5.85, fontSize: 10, fontFace: 'Calibri', color: '1A1A1A', valign: 'top', isTextBox: true }); });
console.log('references cited', cited.length, 'of', D.refs.length);
// citations on slides without an entry in the list (for checking)
const uncited = []; (TXT.match(/[A-Z][A-Za-zÀ-ž\-]+(?: et al\.| and [A-Z][A-Za-zÀ-ž\-]+)?,? \(?\d{4}[a-z]?/g) || []).forEach(c => {
  const m = c.match(/^([A-Z][A-Za-zÀ-ž\-]+).*?(\d{4}[a-z]?)$/); if (!m) return;
  if (!cited.some(r => r.startsWith(m[1] + ',') && r.includes('(' + m[2] + ')'))) uncited.push(c); });
console.log('citations without a list entry:', [...new Set(uncited)].join(' | ') || 'none');
pres.writeFile({ fileName: OUT }).then(async () => { await applyTheme(OUT, THEME); console.log('written', OUT); });
