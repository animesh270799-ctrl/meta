"""Correct slide 29 (Objective 1 – texture and the Tri-band Texture Fusion Index) of the user's master deck (v3 → v4), aligned with
v3 methodology Steps C3, C4, 1.5.1 and 1.5.2: PCA loadings from training plots; GLCM settings; greedy |r| > 0.9 filter as for the
indices; mRMR with mutual information, top six; the TTFI SEARCH step (120 ordered triplets × 3 formulas = 360, keep the highest |r|
with DI → ONE TTFI per camera, not three); formulas written with TFa, TFb, TFc (any ordered triplet of TF1–TF6); TTFI from unscaled
texture values; MS/RGB without PCA; references moved to the bottom.
Usage: SCRATCH=<dir> python3 fix_slide29.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v3.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v4.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide29_texture_TTFI_corrected.pptx')

FLOW = [('Principal components', 'PCA of the crop pixels; loadings from the training plots (all dates); first 3 PCs (> 95% variance)', GREYC, LGREY),
        ('GLCM', '3 × 3 window, distance 1, 4\u00a0directions, 64 grey levels; 8\u00a0measures × 3\u00a0PCs = 24 per subplot', BLUE, LBLUE),
        ('|r| > 0.9 filter', 'greedy, by relevance as for the indices; Pearson or Spearman; near-copies removed', RED, LRED),
        ('mRMR', 'mutual information with DI minus redundancy with the features already kept; top 6 = TF1–TF6', GREEN, LGREEN),
        ('TTFI search', '120 ordered triplets of TF1–\u2060TF6 × 3 formulas = 360 candidates; keep the highest |r| with DI', GOLD, LGOLD)]
FORM = [('TTFI1', '(TFa + TFb) / TFc'), ('TTFI2', 'TFa × TFb / TFc'), ('TTFI3', 'TFa × (TFa + TFb) / (TFb + TFc)')]
NOTE = 'TFa, TFb, TFc = any three different features of TF1–TF6, in order (6 × 5 × 4 = 120); computed from the unscaled texture values'
WHY = [('Why PCA first', 'GLCM of all 483 bands would give 3864 near-identical features; 3 PC images keep > 95% of the variance (Ma et al., 2026; Guo et al., 2021)', BLUE, LBLUE),
       ('GLCM measures', 'mean, variance, homogeneity, contrast, dissimilarity, entropy, second moment, correlation (Haralick et al., 1973)', BLUE, LBLUE),
       ('MS and RGB texture', 'no PCA: GLCM of the 5 MS bands (40) or of R, G, B (24); texture stays within its own camera because it depends on pixel size (Yue et al., 2019)', GOLD, LGOLD)]
OUTPUT = 'six texture features (TF1–TF6) and one TTFI per camera (HS, MS, RGB), from the training plots only; both go to the VIF step.'
REFS = 'Haralick et al. (1973); Ma et al. (2026); Guo et al. (2021); Lin et al. (2024); Peng et al. (2005); Yue et al. (2019)'


def fix(xml):
    xml = strip_shapes(xml)
    new, nid = [], 40
    # row 1: five-step chain with arrows
    gap = 219456; bw = (11365992 - 4 * gap) // 5; by, bh = emu(1.05), emu(1.78)
    for k, (t, b, col, fill) in enumerate(FLOW):
        x = 411480 + k * (bw + gap)
        s, nid = box(nid, x, by, bw, bh, t, b, col, fill); new.append(s)
        if k < 4: new.append(arrow(nid, x + bw + 18288, by + bh // 2, gap - 36576)); nid += 1
    # row 2: the three TTFI formulas (header bar + body), then the triplet note
    w3, g3 = (11365992 - 2 * 182880) // 3, 182880
    for k, (t, f) in enumerate(FORM):
        x = 411480 + k * (w3 + g3)
        new.append(rect(nid, x, emu(3.02), w3, emu(0.40), GOLD, GOLD, 7143, 12700))
        new.append(text(nid + 1, x, emu(3.02), w3, emu(0.40), [para([run(t, 'FFFFFF', True, 1600)], 1600)], ins=381))
        new.append(rect(nid + 2, x, emu(3.48), w3, emu(0.50), LGOLD, GOLD, 7143, 12700))
        new.append(text(nid + 3, x, emu(3.48), w3, emu(0.50), [para([run(f, TXT, False, 1600)], 1600)])); nid += 4
    new.append(text(nid, 411480, emu(4.02), 11365992, emu(0.32), [para([run(NOTE, GREY, False, 1300, True)], 1300)])); nid += 1
    # row 3: three reason boxes
    for k, (t, b, col, fill) in enumerate(WHY):
        s, nid = box(nid, 411480 + k * (w3 + g3), emu(4.40), w3, emu(1.18), t, b, col, fill, 4615); new.append(s)
    s, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide29.xml', 'texture and the Tri-band Texture Fusion Index', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix29'))
