"""Correct slide 30 (Objective 1 – feature selection for each camera → DSF) of the user's master deck (v4 → v5), aligned with
v3 methodology Activity 1.6 (Steps 1.6.1–1.6.5): candidate numbers of every group; the |r| > 0.9 filter before ReliefF / mRMR in
every group; ReliefF for Tasks A, B and RReliefF for Task C (k = 10); all four normalised temperatures (CTD, CTR, NRCT, difference
from healthy) always kept; pool size before VIF; VIF removes the largest value one at a time until all < 10; why per camera;
references moved to the bottom (Liu 2024, Huang 2020, Feng 2022 added). Keeps the user's layout and colours (green rows, grey VIF).
Usage: SCRATCH=<dir> python3 fix_slide30.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v4.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v5.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide30_camera_DSF_corrected.pptx')

F = '|r| > 0.9 filter'
RR = 'ReliefF / RReliefF'
ROWS = [('Hyperspectral', [('Bands: R + FD (966)', 'effective ranges → SHAP top 40% → CARS → OW ≈ 10\u2060\u2013\u206015'),
                           ('Indices (66)', F + ' → ' + RR + ' → VI top 5'),
                           ('Texture (24, 3 PCs)', F + ' → mRMR top 6 → TF1–TF6 + TTFI')], 'pool 22–27', 'DSF-HS'),
        ('Multispectral', [('Spectral (18): 5 bands + 13 indices', F + ' → ' + RR + ' → top 5'),
                           ('Texture (40 = 8 measures × 5 bands)', F + ' → mRMR top 6 → + TTFI-MS')], 'pool 12', 'DSF-MS'),
        ('RGB', [('Colour (9): 6 indices + mean H, S, V', F + ' → ' + RR + ' → top 5'),
                 ('Texture (24 = 8 measures × R, G, B)', F + ' → mRMR top 6 → + TTFI-RGB')], 'pool 12', 'DSF-RGB'),
        ('Thermal', [('Statistics (6) + texture (8)', F + ' → ' + RR + ' → top 5'),
                     ('Normalised temperatures (4)', 'CTD, CTR, NRCT, difference from healthy plots \u2192 not screened, always passed to VIF')], 'pool 9', 'DSF-TIR')]
NOTE = ['Run once per task (A, B, C) on the 33 training plots; ReliefF for Tasks A and B (classes), RReliefF for Task C (DI %), k = 10.',
        'Per camera, so about 1000 HS candidates cannot swamp the few RGB and thermal features; VIF drops the largest value one at a time until all < 10.']
OUTPUT = 'one disease-specific feature set (DSF) per camera and task (4 × 3 = 12); cameras are joined only in Objective 2.'
REFS = ('Ma et al. (2026); Mustafa et al. (2023); Liu et al. (2024); Huang et al. (2020); Feng et al. (2022); '
        'Robnik-Šikonja & Kononenko (2003); Lv et al. (2023); Tian et al. (2021)')


def gbox(nid, x, y, w, h, title, body, col, fill):
    """group box: bold coloured title (14 pt) + body (13 pt), as the user's original 13-pt boxes"""
    xml = rect(nid, x, y, w, h, fill, col, 3429)
    xml += text(nid + 1, x + 36576, y + 9144, w - 73152, h - 18288, [para([run(title, col, True, 1400)], 1400), para([run(body, TXT, False, 1300)], 1300)])
    return xml, nid + 2


def fix(xml):
    xml = strip_shapes(xml)
    new, nid = [], 60
    X0, W = 411480, 11365992
    LW, G, A1, VW, A2, DW = emu(1.40), emu(0.12), emu(0.28), emu(1.30), emu(0.26), emu(1.05)
    GW = W - LW - G - A1 - VW - A2 - DW
    RH, RG, Y0 = emu(0.97), emu(0.08), emu(1.00)
    for r, (cam, groups, pool, dsf) in enumerate(ROWS):
        y = Y0 + r * (RH + RG)
        # camera label (dark green, white bold 15 pt as in the original)
        new.append(rect(nid, X0, y, LW, RH, GREEN, GREEN, 7143, 12700))
        new.append(text(nid + 1, X0, y, LW, RH, [para([run(cam, 'FFFFFF', True, 1500)], 1500)])); nid += 2
        n = len(groups); bw = (GW - (n - 1) * G) // n; x = X0 + LW + G
        for k, (t, b) in enumerate(groups):
            gold = t.startswith('Normalised')
            s, nid = gbox(nid, x + k * (bw + G), y, bw, RH, t, b, GOLD if gold else GREEN, LGOLD if gold else LGREEN); new.append(s)
        xv = X0 + LW + G + GW
        new.append(arrow(nid, xv + 27432, y + RH // 2, A1 - 54864)); nid += 1
        xv += A1
        new.append(rect(nid, xv, y, VW, RH, LGREY, GREYC, 7143, 12700))
        new.append(text(nid + 1, xv, y, VW, RH, [para([run('VIF < 10', GREYC, True, 1400)], 1400), para([run(pool, TXT, False, 1300)], 1300)])); nid += 2
        xd = xv + VW
        new.append(arrow(nid, xd + 27432, y + RH // 2, A2 - 54864)); nid += 1
        xd += A2
        new.append(rect(nid, xd, y + emu(0.12), DW, RH - emu(0.24), GREEN, GREEN, 10909, 12700))
        new.append(text(nid + 1, xd, y + emu(0.12), DW, RH - emu(0.24), [para([run(dsf, 'FFFFFF', True, 1400)], 1400)])); nid += 2
    ny = Y0 + 4 * RH + 3 * RG + emu(0.05)
    new.append(text(nid, X0, ny, W, emu(0.58), [para([run(t, GREY, False, 1300, True)], 1300, 'l') for t in NOTE], anchor='t')); nid += 1
    s, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide30.xml', 'feature selection for each camera', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix30'))
