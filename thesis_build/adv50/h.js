// Helpers of the 50-slide advisory committee deck 2026-27: ASD-deck background (navy title slides, light top band, navy title),
// Times New Roman, body text 14 pt, native shapes.
const pptxgen = require('pptxgenjs');
const F = 'Times New Roman', FS = 14;
const C = { navy: '1F3864', dk: '1A1A1A', g: '2E7D32', lt: 'E8F3E9', blue: '1F4E79', lblue: 'E3EDF7', purple: '5B2C83', lpurple: 'EFE7F6', red: 'B03A2E', lred: 'F9E7E7',
  gold: '8A6100', lgold: 'FFF4D9', grey: '595959', lgrey: 'F2F2F2', teal: '1D6B6B', lteal: 'E2F1F1', band: 'F3F5F9' };
const THEME = { name: 'White rust advisory committee 2026-27', headFontFace: F, bodyFontFace: F,
  colors: { dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '1F3864', lt2: 'F3F5F9', accent1: '1F3864', accent2: '2E7D32', accent3: '1F4E79', accent4: '8A6100', accent5: 'B03A2E', accent6: '5B2C83', hlink: '1F4E79', folHlink: '5B2C83' } };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE'; pres.theme = { headFontFace: F, bodyFontFace: F };
pres.title = 'AI-based multimodal UAV sensing of white rust in Indian mustard – advisory committee 2026-27'; pres.author = 'Animesh Panda';
pres.defineSlideMaster({ title: 'TITLE', background: { color: C.navy }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 1.4, w: 11.7, h: 1.9, fontSize: 36, bold: true, color: 'FFFFFF', fontFace: F, valign: 'middle', align: 'center' }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 3.5, w: 11.7, h: 3.0, fontSize: 18, color: 'D6DCE5', fontFace: F, valign: 'top', align: 'center' }, text: '' } }] });
pres.defineSlideMaster({ title: 'SECTION', background: { color: C.navy }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.3, w: 11.7, h: 1.3, fontSize: 36, bold: true, color: 'FFFFFF', fontFace: F, valign: 'middle', align: 'center' }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 3.7, w: 11.7, h: 1.6, fontSize: 18, color: 'D6DCE5', fontFace: F, valign: 'top', align: 'center' }, text: '' } }] });
pres.defineSlideMaster({ title: 'CONTENT', background: { color: 'FFFFFF' }, margin: [0.3, 0.4, 0.5, 0.4], objects: [
  { rect: { x: 0, y: 0, w: 13.333, h: 0.95, fill: { color: C.band } } }, { line: { x: 0.4, y: 0.95, w: 12.53, h: 0, line: { color: C.navy, width: 1.25 } } },
  { text: { text: 'AI-based multimodal UAV sensing of white rust in Indian mustard · Advisory Committee · season 2026-27', options: { x: 0.4, y: 7.08, w: 10, h: 0.3, fontSize: 10, color: '7F7F7F', fontFace: F } } },
  { placeholder: { options: { name: 'title', type: 'title', x: 0.4, y: 0.1, w: 12.53, h: 0.78, fontSize: 26, bold: true, color: C.navy, fontFace: F, valign: 'middle', align: 'center' }, text: '' } }],
  slideNumber: { x: 12.4, y: 7.06, w: 0.6, h: 0.3, fontSize: 10, color: '7F7F7F', fontFace: F } });
let SEC = '';
function sec(t) { SEC = t; pres.addSection({ title: t }); }
function rich(str, base = {}) { const out = []; String(str).split(/(\*\*[^*]+\*\*)/).forEach(p => { if (!p) return; if (p.startsWith('**')) out.push({ text: p.slice(2, -2), options: Object.assign({}, base, { bold: true }) }); else out.push({ text: p, options: Object.assign({}, base) }); }); return out; }
function T(s, text, x, y, w, h, o = {}) { const runs = typeof text === 'string' ? rich(text) : text; s.addText(runs, Object.assign({ x, y, w, h, fontFace: F, fontSize: FS, color: C.dk, valign: 'top', isTextBox: true, margin: 0.04 }, o)); }
function BL(s, items, x, y, w, h, o = {}) {
  const runs = [];
  items.forEach((t, i) => { const parts = rich(t); const last = i === items.length - 1;
    parts.forEach((p, j) => { const op = Object.assign({}, j === 0 ? { bullet: { indent: 16 }, paraSpaceAfter: o.ps === undefined ? 6 : o.ps } : {}, p.options); if (p.options.bold) op.color = o.lead || C.navy; if (j === parts.length - 1 && !last) op.breakLine = true; runs.push({ text: p.text, options: op }); }); });
  s.addText(runs, Object.assign({ x, y, w, h, fontFace: F, fontSize: o.fs || FS, color: C.dk, valign: 'top', isTextBox: true, margin: 0.05 }));
}
function box(s, x, y, w, h, head, body, col = C.g, fill = C.lt, o = {}) {
  s.addShape(o.shape || pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: col, width: o.lw || 1.25 }, rectRadius: 0.06 });
  const runs = []; if (head) runs.push({ text: head, options: { bold: true, color: col, breakLine: !!body } });
  if (body) { const L = Array.isArray(body) ? body : [body]; L.forEach((t, i) => rich(t).forEach((p, j, a) => runs.push({ text: p.text, options: Object.assign({}, p.options, j === a.length - 1 && i < L.length - 1 ? { breakLine: true } : {}) }))); }
  s.addText(runs, { x: x + 0.04, y: y + 0.02, w: w - 0.08, h: h - 0.04, fontFace: F, fontSize: o.fs || FS, color: C.dk, align: o.align || 'center', valign: o.valign || 'middle', isTextBox: true, margin: 0.04 });
}
function N(s, x, y, w, h, head, body, col = C.g, fill = C.lt, o = {}) { box(s, x, y, w, h, head, body, col, fill, o); }
function D(s, x, y, w, h, text, col = C.gold, fill = C.lgold, fs = 13) { box(s, x, y, w, h, null, text, col, fill, { shape: pres.shapes.DIAMOND, fs }); }
function line(s, x1, y1, x2, y2, col = '595959', w = 1.5, arrow = false) { const o = { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: Object.assign({ color: col, width: w }, arrow ? { endArrowType: 'triangle' } : {}) }; if (x2 < x1) o.flipH = true; if (y2 < y1) o.flipV = true; s.addShape(pres.shapes.LINE, o); }
function A(s, x1, y1, x2, y2, col = '595959', w = 1.5) { line(s, x1, y1, x2, y2, col, w, true); }
function Ln(s, x1, y1, x2, y2, col = '595959', w = 1.5) { line(s, x1, y1, x2, y2, col, w, false); }
function HV(s, x1, y1, x2, y2, col) { Ln(s, x1, y1, x2, y1, col); A(s, x2, y1, x2, y2, col); }
function VH(s, x1, y1, x2, y2, col) { Ln(s, x1, y1, x1, y2, col); A(s, x1, y2, x2, y2, col); }
function chip(s, x, y, w, h, t, col, o = {}) { s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: col }, line: { color: o.lc || col, width: 1 }, rectRadius: 0.05 }); s.addText(t, { x, y, w, h, fontFace: F, fontSize: o.fs || FS, bold: o.bold !== false, color: o.tc || 'FFFFFF', align: 'center', valign: 'middle', isTextBox: true, margin: 0.03 }); }
function circle(s, x, y, d, t, col = C.navy, o = {}) { s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: o.fill || col }, line: { color: col, width: 1.25 } }); if (t) s.addText(t, { x, y, w: d, h: d, fontFace: F, fontSize: o.fs || FS, bold: o.bold !== false, color: o.tc || 'FFFFFF', align: 'center', valign: 'middle', isTextBox: true, margin: 0 }); }
function rect(s, x, y, w, h, fill, lc, o = {}) { s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: Object.assign({ color: lc || fill, width: o.lw || 1 }, o.dash ? { dashType: 'dash' } : {}) }); }
function hflow(s, items, x, y, w, h, gap = 0.3, o = {}) { const n = items.length, bw = (w - gap * (n - 1)) / n; items.forEach((it, i) => { const bx = x + i * (bw + gap); N(s, bx, y, bw, h, it[0], it[1], it[2] || C.g, it[3] || C.lt, o); if (i < n - 1) A(s, bx + bw + 0.02, y + h / 2, bx + bw + gap - 0.02, y + h / 2); }); return bw; }
function vflow(s, items, x, y, w, h, gap = 0.25, o = {}) { const n = items.length, bh = (h - gap * (n - 1)) / n; items.forEach((it, i) => { const by = y + i * (bh + gap); N(s, x, by, w, bh, it[0], it[1], it[2] || C.g, it[3] || C.lt, o); if (i < n - 1) A(s, x + w / 2, by + bh + 0.02, x + w / 2, by + bh + gap - 0.02); }); return bh; }
function tb(s, rows, x, y, w, colW, o = {}) {
  const fs = o.fs || FS;
  const hdr = rows[0].map(c => ({ text: String(c), options: { bold: true, color: 'FFFFFF', fill: { color: o.head || C.navy }, align: 'center', valign: 'middle' } }));
  const body = rows.slice(1).map((r, i) => r.map((c, j) => ({ text: rich(String(c)), options: { fill: { color: (o.firstCol && j === 0) ? 'E4E9F2' : (i % 2 ? 'FFFFFF' : 'F5F7FB') }, valign: 'middle', bold: !!(o.firstCol && j === 0), align: o.center && j > 0 ? 'center' : 'left' } })));
  s.addTable([hdr, ...body], { x, y, w, colW, fontFace: F, fontSize: fs, color: C.dk, border: { type: 'solid', pt: 0.5, color: 'BFBFBF' }, margin: [0.03, 0.06, 0.03, 0.06], autoPage: false, rowH: o.rowH });
}
function refs(s, t) { if (t) T(s, [{ text: 'References: ', options: { bold: true, italic: true, color: C.navy } }, { text: t, options: { italic: true } }], 0.4, 1.0, 12.53, 0.36, { fontSize: 12, color: '404040', valign: 'middle' }); }
function out(s, t, lab = 'Output') {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.4, y: 6.4, w: 12.53, h: 0.55, fill: { color: 'E2EFDA' }, line: { color: C.g, width: 0.75 }, rectRadius: 0.06 });
  T(s, [{ text: lab + ': ', options: { bold: true, color: C.g } }, { text: t }], 0.55, 6.4, 12.25, 0.55, { valign: 'middle', fontSize: 14 });
}
function slide(title, ref, o, lab) { const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: SEC }); s.addText(title, { placeholder: 'title' }); refs(s, ref); if (o) out(s, o, lab); return s; }
function section(t, sub) { sec(t); const s = pres.addSlide({ masterName: 'SECTION', sectionTitle: t }); s.addText(t, { placeholder: 'title' }); if (sub) s.addText(sub, { placeholder: 'body' }); return s; }
const IMG = n => require('path').join(__dirname, 'img', n);
module.exports = { pres, F, FS, C, THEME, sec, section, slide, T, BL, box, N, D, A, Ln, HV, VH, chip, circle, rect, hflow, vflow, tb, refs, out, rich, IMG };
