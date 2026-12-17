"""Correct slide 33 (Objective 2 – 15 sensor sets and the fusion levels) of the user's master deck (v7 → v8), aligned with v3
Steps 2.1, 2.2, 2.5, 2.5.1, 2.6 and the fusion-level table: S1–S4 = no fusion (reference for the fusion gain), S5–S15 = 11 fused
sets; the data (pixel) level shown as 'not used' with the reason; feature level also feeds the pseudo-image networks (missing on
the user's slide) and applies VIF again; DNN-F2 and decision-level fusion only on the 11 fused sets; decision-level camera models
= best ML model of S1–S4, stacking on out-of-fold predictions; references at the bottom. Keeps the user's layout and colours.
Usage: SCRATCH=<dir> python3 fix_slide33.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v7.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v8.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide33_sensor_sets_fusion_levels_corrected.pptx')
LPUR, SETF, SETL = 'EFE7F6', 'F5F7FB', '1F3864'

ROWS = [('Single', ['S1 HS', 'S2 MS', 'S3 RGB', 'S4 TIR'], 'no fusion: reference for the fusion gain'),
        ('Pairs', ['S5 HS+MS', 'S6 HS+RGB', 'S7 HS+TIR', 'S8 MS+RGB', 'S9 MS+TIR', 'S10 RGB+TIR'], ''),
        ('Triplets', ['S11 HS+MS+RGB', 'S12 HS+MS+TIR', 'S13 HS+RGB+TIR', 'S14 MS+RGB+TIR'], 'S5–S15 = 11 fused sets'),
        ('All four', ['S15 HS+MS+RGB+TIR'], 'start of the drop-one-camera ablation')]
LEVELS = [('Data (pixel) level', GREYC, LGREY, 'raw images or bands stacked pixel by pixel (early fusion)',
           [('Not used: ', 'severity is scored per subplot, so pixel truth cannot be collected')]),
          ('Feature level', GREEN, LGREEN, 'DSF z-scores of the set’s cameras joined in one table; VIF < 10 again',
           [('Used in: ', 'ML models, DNN-F1 and the pseudo-image networks; all 15 sets')]),
          ('Intermediate level', BLUE, LBLUE, 'one network branch per camera; the learned outputs are joined inside the network',
           [('Used in: ', 'DNN-F2; 11 fused sets (S5⁠–⁠S15)')]),
          ('Decision level', PURPLE, LPUR, 'one model per camera (best ML model of S1–S4); only the predictions are combined',
           [('Used in: ', 'majority vote, soft vote, stacking of out-of-fold predictions; 11 fused sets')])]
OUTPUT = '15 sensor sets × 3 tasks at subplot level; the three fusion levels and each fused set vs its best single camera are compared on the same test plots.'
REFS = ('Maimaitijiang et al. (2020); Ouhami et al. (2021); Feng et al. (2020); Samadzadegan et al. (2025); Mahlein et al. (2019); '
        'Fei et al. (2023); Mustafa et al. (2023)')


def fix(xml):
    xml = strip_shapes(xml)
    new, nid = [], 100
    X0, W = 411480, 11365992
    LW, G = emu(1.45), emu(0.12)
    bw = (W - LW - G - 5 * G) // 6
    RH, RG, Y0 = emu(0.50), emu(0.10), emu(1.00)
    for r, (lab, sets, note) in enumerate(ROWS):
        y = Y0 + r * (RH + RG)
        new.append(rect(nid, X0, y, LW, RH, GREYC, GREYC, 7143, 12700))
        new.append(text(nid + 1, X0, y, LW, RH, [para([run(lab, 'FFFFFF', True, 1500)], 1500)])); nid += 2
        for k, s in enumerate(sets):
            x = X0 + LW + G + k * (bw + G); w = 2 * bw + G if len(sets) == 1 else bw
            new.append(rect(nid, x, y, w, RH, SETF, SETL, 10909, 15875))
            new.append(text(nid + 1, x, y, w, RH, [para([run(s, TXT, False, 1300)], 1300)])); nid += 2
        if note:
            xn = X0 + LW + G + max(len(sets), 2) * (bw + G)
            new.append(text(nid, xn, y, X0 + W - xn, RH, [para([run(note, GREY, False, 1300, True)], 1300, 'l')])); nid += 1
    # fusion levels: four columns (header, what is joined, where it is used)
    g4 = emu(0.15); w4 = (W - 3 * g4) // 4
    yh, hh, yb, hb, yu, hu = emu(3.50), emu(0.40), emu(3.96), emu(0.82), emu(4.84), emu(0.76)
    for k, (t, col, fill, body, used) in enumerate(LEVELS):
        x = X0 + k * (w4 + g4)
        new.append(rect(nid, x, yh, w4, hh, col, col, 7143, 12700))
        new.append(text(nid + 1, x, yh, w4, hh, [para([run(t, 'FFFFFF', True, 1500)], 1500)])); nid += 2
        new.append(rect(nid, x, yb, w4, hb, fill, col, 7143, 15875))
        new.append(text(nid + 1, x + 54864, yb, w4 - 109728, hb, [para([run(body, TXT, False, 1300)], 1300)])); nid += 2
        new.append(rect(nid, x, yu, w4, hu, 'FFFFFF', col, 7143, 15875))
        new.append(text(nid + 1, x + 54864, yu, w4 - 109728, hu, [para([run(a, col if k == 0 else TXT, True, 1300), run(b, TXT, False, 1300)], 1300) for a, b in used])); nid += 2
    s, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide33.xml', '15 sensor sets and the fusion levels', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix33'))
