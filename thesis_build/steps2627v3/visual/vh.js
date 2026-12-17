// Diagram helpers for the visual deck (native shapes, Times New Roman).
const L0 = require('../deck/lib.js');
const { pres, F, FS, C, S, T, box, arr, line } = L0;
function refs(s, t) { T(s, [{ text: 'References: ', options: { bold: true, italic: true, color: C.g } }, { text: t, options: { italic: true } }], 0.45, 1.07, 12.43, 0.38, { fontSize: 12, color: '3A3A3A', valign: 'middle' }); }
function key(s, t) {
  s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y: 6.48, w: 12.43, h: 0.5, fill: { color: C.lgold }, line: { color: C.gold, width: 1 } });
  T(s, [{ text: 'Key idea: ', options: { bold: true, color: C.gold } }, { text: t }], 0.55, 6.48, 12.25, 0.5, { valign: 'middle', fontSize: 14 });
}
function slide(title, tag, ref, k) { const s = S(title, tag); if (ref) refs(s, ref); if (k) key(s, k); return s; }
function N(s, x, y, w, h, head, body, col = C.g, fill = C.lt, o = {}) { box(s, x, y, w, h, head, body, col, fill, Object.assign({ fs: 13 }, o)); }
function D(s, x, y, w, h, text, col = C.gold, fill = C.lgold, fs = 12) { box(s, x, y, w, h, null, text, col, fill, { shape: pres.shapes.DIAMOND, fs }); }
function A(s, x1, y1, x2, y2, col = '595959', w = 1.5) { arr(s, x1, y1, x2, y2, col, w); }
function Ln(s, x1, y1, x2, y2, col = '595959', w = 1.5) { line(s, x1, y1, x2, y2, col, w); }
function HV(s, x1, y1, x2, y2, col) { Ln(s, x1, y1, x2, y1, col); A(s, x2, y1, x2, y2, col); }   // horizontal then vertical arrow
function VH(s, x1, y1, x2, y2, col) { Ln(s, x1, y1, x1, y2, col); A(s, x1, y2, x2, y2, col); }   // vertical then horizontal arrow
function lab(s, x, y, w, h, t, o = {}) { T(s, t, x, y, w, h, Object.assign({ fontSize: 12, align: 'center', valign: 'middle', italic: true, color: C.grey }, o)); }
function chip(s, x, y, w, h, t, col, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: col }, line: { color: o.lc || col, width: 1 }, rectRadius: 0.05 });
  s.addText(t, { x, y, w, h, fontFace: F, fontSize: o.fs || 12, bold: o.bold !== false, color: o.tc || 'FFFFFF', align: 'center', valign: 'middle', isTextBox: true, margin: 0.03 });
}
function circle(s, x, y, d, t, col = C.g, o = {}) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: o.fill || col }, line: { color: col, width: 1.25 } });
  if (t) s.addText(t, { x, y, w: d, h: d, fontFace: F, fontSize: o.fs || 12, bold: o.bold !== false, color: o.tc || 'FFFFFF', align: 'center', valign: 'middle', isTextBox: true, margin: 0 });
}
function rect(s, x, y, w, h, fill, lc, o = {}) { s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: Object.assign({ color: lc || fill, width: o.lw || 1 }, o.dash ? { dashType: 'dash' } : {}) }); }
// horizontal flow: items [head, body, col, fill]; returns box width
function hflow(s, items, x, y, w, h, gap = 0.3, o = {}) {
  const n = items.length, bw = (w - gap * (n - 1)) / n;
  items.forEach((it, i) => { const bx = x + i * (bw + gap); N(s, bx, y, bw, h, it[0], it[1], it[2] || C.g, it[3] || C.lt, o); if (i < n - 1) A(s, bx + bw + 0.02, y + h / 2, bx + bw + gap - 0.02, y + h / 2); });
  return bw;
}
function vflow(s, items, x, y, w, h, gap = 0.25, o = {}) {
  const n = items.length, bh = (h - gap * (n - 1)) / n;
  items.forEach((it, i) => { const by = y + i * (bh + gap); N(s, x, by, w, bh, it[0], it[1], it[2] || C.g, it[3] || C.lt, o); if (i < n - 1) A(s, x + w / 2, by + bh + 0.02, x + w / 2, by + bh + gap - 0.02); });
  return bh;
}
// funnel of centred bars with decreasing width
function funnel(s, items, x, y, wmax, wmin, h, gap = 0.12) {
  const n = items.length, bh = (h - gap * (n - 1)) / n;
  items.forEach((it, i) => {
    const w = wmax - (wmax - wmin) * i / Math.max(1, n - 1), bx = x + (wmax - w) / 2, by = y + i * (bh + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: bx, y: by, w, h: bh, fill: { color: it[2] || C.lt }, line: { color: it[3] || C.g, width: 1.25 }, rectRadius: 0.05 });
    s.addText([{ text: it[0], options: { bold: true, color: it[3] || C.g, breakLine: !!it[1] } }].concat(it[1] ? [{ text: it[1], options: {} }] : []), { x: bx, y: by, w, h: bh, fontFace: F, fontSize: 13, color: C.dk, align: 'center', valign: 'middle', isTextBox: true, margin: 0.03 });
  });
  return bh;
}
module.exports = Object.assign({}, L0, { refs, key, slide, N, D, A, Ln, HV, VH, lab, chip, circle, rect, hflow, vflow, funnel });
