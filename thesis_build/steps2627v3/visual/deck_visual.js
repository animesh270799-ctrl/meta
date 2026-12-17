// Visual methodology deck 2026-27 (version 3): flow charts and diagrams, native shapes, no demo data.
const V = require('./vh.js');
require('./va.js')();
try { require('./vb.js')(); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
try { require('./vc.js')(); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
const OUT = '/home/user/meta/thesis_build/outputs/White_rust_2026-27_v3_visual_methodology.pptx';
V.pres.writeFile({ fileName: OUT }).then(async () => {
  const { applyTheme } = require('/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts/apply_theme.js');
  await applyTheme(OUT, V.THEME); console.log('written', OUT, V.pres.slides.length, 'slides');
});
