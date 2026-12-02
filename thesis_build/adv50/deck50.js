// Advisory committee deck 2026-27: 50 slides (DC_ONLY=1 writes the separate data-collection file).
const H = require('./h.js');
const P1 = require('./p1.js'), P2 = require('./p2.js');
const DC = process.env.DC_ONLY === '1';
const OUT = DC ? '/home/user/meta/thesis_build/outputs/White_rust_2026-27_data_collection.pptx' : '/home/user/meta/thesis_build/outputs/White_rust_advisory_committee_2026-27_50_slides.pptx';
if (DC) {
  H.sec('Introduction');
  const s = H.pres.addSlide({ masterName: 'TITLE', sectionTitle: 'Introduction' });
  s.addText('Data Collection Plan – Season 2026-27', { placeholder: 'title' });
  s.addText([{ text: 'AI-based multimodal UAV sensing of white rust in Indian mustard', options: { bold: true, breakLine: true } }, { text: 'field experiment · layout · sensors · timelines · ground truth · farmers\' fields · glasshouse', options: { breakLine: true } }, { text: ' ', options: { breakLine: true } }, { text: 'Animesh Panda · Ph.D. (Agricultural Physics) · ICAR-IARI, New Delhi', options: {} }], { placeholder: 'body' });
  P1.datacollection();
} else { P1.intro(); P1.datacollection(); P2.methodology(); P2.uav(); P2.staghead(); P2.rest(); }
H.pres.writeFile({ fileName: OUT }).then(async () => {
  const { applyTheme } = require('/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx/scripts/apply_theme.js');
  await applyTheme(OUT, H.THEME); console.log('written', OUT, H.pres.slides.length, 'slides');
});
