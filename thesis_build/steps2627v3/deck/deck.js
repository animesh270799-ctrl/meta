// Detailed methodology deck 2026-27 (version 3) rendered from spec.json (deck_spec.py). Times New Roman, native tables and shapes, no demo data.
const path = require('path');
const { pres, F, FS, C, THEME, S, sec, T, BL, box, tb } = require('./lib.js');
const SPEC = require('./spec.json');
const OUT = '/home/user/meta/thesis_build/outputs/White_rust_2026-27_v3_methodology_presentation.pptx';
let curSec = null;
function ensureSec(name) { if (name !== curSec) { sec(name); curSec = name; } }
function refTop(s, refs, y = 1.1) {
  if (!refs) return 1.15;
  T(s, [{ text: 'References: ', options: { bold: true, color: C.g, italic: true } }, { text: refs, options: { italic: true } }], 0.45, y, 12.43, 0.42, { fontSize: 12, color: '3A3A3A', valign: 'middle' });
  return y + 0.5;
}
function img(s, f, x, y, wmax, hmax) { let w = wmax, h = w * f.h / f.w; if (h > hmax) { h = hmax; w = h * f.w / f.h; } s.addImage({ path: f.path, x: x + (wmax - w) / 2, y, w, h }); return [w, h]; }
let n = 0;
for (const sl of SPEC) {
  n += 1; ensureSec(sl.sec);
  let s;
  if (sl.type === 'title' || sl.type === 'section') {
    s = pres.addSlide({ masterName: 'TITLE', sectionTitle: curSec });
    s.addText(sl.title, { placeholder: 'title' });
    let body;
    if (sl.type === 'title') body = sl.sub.map((t, i) => ({ text: t, options: { breakLine: i < sl.sub.length - 1, bold: i === 0 } }));
    else {
      body = [{ text: sl.sub, options: { breakLine: true, italic: true } }];
      if (sl.items.length) body.push({ text: ' ', options: { breakLine: true } }, { text: 'Steps ' + sl.items[0] + ' to ' + sl.items[sl.items.length - 1] + ' (' + sl.items.length + ' steps)', options: {} });
    }
    s.addText(body, { placeholder: 'body' });
    continue;
  }
  s = S(sl.title, sl.tag);
  if (sl.type === 'steps') {
    const rows = [['Step', 'Method', 'Output', 'References']].concat(sl.rows.map(r => ['**' + r[0].split(' – ')[0] + '** – ' + r[0].split(' – ').slice(1).join(' – '), r[1], r[2], r[3]]));
    tb(s, rows, 0.45, 1.18, 12.43, sl.colW, { fs: 13 });
  } else if (sl.type === 'tab') {
    let y0 = refTop(s, sl.refs);
    if (sl.note) { T(s, sl.note, 0.45, y0 - 0.06, 12.43, 0.38, { fontSize: 12, italic: true, color: C.g, valign: 'middle' }); y0 += 0.4; }
    tb(s, sl.rows, 0.45, y0, 12.43, sl.colW, { fs: sl.fs, firstCol: false });
  } else if (sl.type === 'bul') {
    const y0 = refTop(s, sl.refs);
    if (sl.fig && sl.figpos === 'bottom') { BL(s, sl.items, 0.45, y0, 12.43, 2.75, { box: { fontSize: 15 }, ps: 3 }); img(s, sl.fig, 0.45, y0 + 2.8, 12.43, 6.95 - (y0 + 2.8)); }
    else if (sl.fig) { BL(s, sl.items, 0.45, y0, 6.4, 6.9 - y0, { box: { fontSize: 15 } }); img(s, sl.fig, 7.05, y0, 5.83, 6.85 - y0); }
    else if (sl.panel) { BL(s, sl.items, 0.45, y0, 7.9, 6.9 - y0, { box: { fontSize: 16 }, ps: 8 }); box(s, 8.6, y0 + 0.05, 4.28, 6.75 - y0, sl.panel[0], sl.panel[1], C.blue, C.lblue, { align: 'left', valign: 'top', fs: 15 }); }
    else BL(s, sl.items, 0.45, y0, 12.43, 6.9 - y0, { box: { fontSize: 18 }, ps: 10 });
  } else if (sl.type === 'fig') {
    const y0 = refTop(s, sl.refs);
    if (sl.side) {
      const [w, h] = img(s, sl.fig, 0.45, y0, sl.fw || 8.1, 6.3 - y0);
      tb(s, sl.side.rows, 0.45 + (sl.fw || 8.1) + 0.2, y0, 12.88 - (0.45 + (sl.fw || 8.1) + 0.2), sl.side.colW, { fs: 11 });
      if (sl.caption) T(s, sl.caption, 0.45, Math.min(y0 + h + 0.08, 6.45), sl.fw || 8.1, 0.5, { fontSize: 12, italic: true, color: C.g });
    } else {
      const [w, h] = img(s, sl.fig, 0.45, y0, sl.fw || 12.43, 6.35 - y0);
      if (sl.caption) T(s, sl.caption, 0.45, Math.min(y0 + h + 0.08, 6.5), 12.43, 0.45, { fontSize: 13, italic: true, color: C.g, align: 'center' });
    }
  }
}
pres.writeFile({ fileName: OUT }).then(async () => {
  const { applyTheme } = require('/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts/apply_theme.js');
  await applyTheme(OUT, THEME); console.log('written', OUT, n, 'slides');
});
