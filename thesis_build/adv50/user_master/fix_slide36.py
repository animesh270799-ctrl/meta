"""Correct slide 36 (Objective 2 – decision-level fusion) of the user's master deck (v10 → v11), aligned with v3 Step 2.5.1:
camera model = best ML model of the single-camera set S1–S4 (Step 2.4); only the cameras of each fused set (2–4; 11 fused sets);
TWO LANES instead of one chain – out-of-fold predictions on the 33 training plots are used ONLY to train the stacking model
(majority and soft voting need no training), while the camera models refitted on all 33 plots predict the 15 test plots once and
the three rules are applied to those predictions; majority vote Tasks A, B with equal votes and the tie rule; soft vote =
unweighted mean probability (A, B) or DI (C); stacking = multinomial logistic (A, B) / ridge (C), C or α by GroupKFold(3), inputs
not z-scored again; THREE separate fused predictions, each scored (the user's slide merged them into one box); fusion gain and
comparison with feature-level fusion and DNN-F2; references moved to the bottom (+ Feng 2020, Wolpert 1992, Lu 2025).
Usage: SCRATCH=<dir> python3 fix_slide36.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v10.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v11.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide36_decision_level_fusion_corrected.pptx')
LPUR, TIRC = 'EFE7F6', 'B03A2E'


def nb(t):  # no line break inside hyphenated words, S-ranges or around ' + '
    return t.replace('-', '⁠-⁠').replace('–', '⁠–⁠').replace(' + ', ' + ').replace('Step ', 'Step ')


OUTPUT = nb('decision-level results of the 11 fused sets (majority vote: Tasks A, B; soft vote and stacking: Tasks A, B, C), '
            'compared with feature-level fusion and DNN-F2 on the same test plots.')
REFS = ('Maimaitijiang et al. (2020); Ouhami et al. (2021); Feng et al. (2020); Fei et al. (2023); Wolpert (1992); Lu et al. (2025)')
CAMS = [('HS', GREEN, 'S1'), ('MS', BLUE, 'S2'), ('RGB', GOLD, 'S3'), ('TIR', TIRC, 'S4')]


def p(runs, sz=1300, algn='ctr', before=0):
    return ('<a:p><a:pPr marL="0" indent="0" algn="%s"><a:spcBef><a:spcPts val="%d"/></a:spcBef><a:buNone/></a:pPr>%s'
            '<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>') % (algn, before, ''.join(runs), sz)


def line(i, x, y, w, h, head=True):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Line %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="15875"><a:solidFill><a:srgbClr val="595959"/></a:solidFill><a:prstDash val="solid"/>%s</a:ln></p:spPr></p:sp>'
            ) % (i, i, x, y, w, h, '<a:tailEnd type="triangle"/>' if head else '')


def card(nid, x, y, w, h, title, body, col, fill, tsz=1400, bsz=1300, adj=7143):
    paras = [p([run(nb(title), col, True, tsz)], tsz)] + ([p([run(nb(b), TXT, False, bsz)]) for b in body])
    return rect(nid, x, y, w, h, fill, col, adj) + text(nid + 1, x + 54864, y, w - 109728, h, paras), nid + 2


def fix(xml):
    xml = strip_shapes(xml)
    new, nid = [], 100
    E_ = emu
    # ---- left: camera models (only the cameras of the set)
    cx, cw, mx, mw = E_(0.45), E_(0.90), E_(1.47), E_(2.13)
    rh, rg, y0 = E_(0.74), E_(0.15), E_(1.05)
    bus = E_(3.82)
    for k, (cam, col, s) in enumerate(CAMS):
        y = y0 + k * (rh + rg); yc = y + rh // 2
        new.append(rect(nid, cx, y, cw, rh, col, col, 7143, 12700))
        new.append(text(nid + 1, cx, y, cw, rh, [p([run(cam, 'FFFFFF', True, 1500)], 1500)])); nid += 2
        new.append(line(nid, cx + cw, yc, mx - cx - cw - 9144, 0)); nid += 1
        s_, nid = card(nid, mx, y, mw, rh, 'camera model', ['best ML model of ' + s], col, 'FFFFFF'); new.append(s_)
        new.append(line(nid, mx + mw, yc, bus - mx - mw, 0, head=False)); nid += 1
    yt, yb = y0 + rh // 2, y0 + 3 * (rh + rg) + rh // 2
    new.append(line(nid, bus, yt, 0, yb - yt, head=False)); nid += 1
    ycam_end = y0 + 4 * rh + 3 * rg
    new.append(text(nid, cx, ycam_end + E_(0.06), mx + mw - cx, E_(0.80), [
        p([run(nb('only the cameras of the set: 2 (S5–S10), 3 (S11–S14) or 4 (S15); models from Step 2.4'), GREY, False, 1300, True)])], anchor='t')); nid += 1
    # ---- lane 1: the 33 training plots → out-of-fold predictions → train the stacking model
    lx = E_(4.05); RX = 411480 + 11365992
    new.append(text(nid, lx, E_(1.00), E_(5.0), E_(0.30), [p([run('On the 33 training plots', GOLD, True, 1400, True)], 1400, 'l')])); nid += 1
    a_w = E_(3.55); a_y, a_h = E_(1.32), E_(1.00)
    s_, nid = card(nid, lx, a_y, a_w, a_h, 'Out-of-fold predictions',
                   ['each camera model, refitted on 2 of the 3 GroupKFold(3) folds, predicts the 3rd (folds of Step 2.3)'], GOLD, LGOLD); new.append(s_)
    bx = lx + a_w + E_(0.30)
    new.append(line(nid, lx + a_w + 18288, a_y + a_h // 2, bx - lx - a_w - 36576, 0)); nid += 1
    s_, nid = card(nid, bx, a_y, RX - bx, a_h, 'Train the stacking model',
                   ['multinomial logistic (A, B) or ridge (C), tuned by GroupKFold(3); inputs = probabilities or DI (not z-scored again)'],
                   PURPLE, LPUR); new.append(s_)
    # ---- lane 2: the 15 test plots → refit and predict → three rules → three fused predictions
    new.append(text(nid, lx, E_(2.50), E_(4.40), E_(0.30), [p([run('On the 15 test plots (600 subplot-dates), once', RED, True, 1400, True)], 1400, 'l')])); nid += 1
    t_y, t_h = E_(2.84), E_(1.86)
    r_w = E_(2.35)
    s_, nid = card(nid, lx, t_y, r_w, t_h, 'Refit and predict',
                   ['camera models refitted on all 33 plots', 'class probabilities (A, B) or DI (C) for every test subplot'], RED, LRED); new.append(s_)
    # arrows from the bus into both lanes
    new.append(line(nid, bus, a_y + a_h // 2, lx - bus - 9144, 0)); nid += 1
    new.append(line(nid, bus, t_y + t_h // 2, lx - bus - 9144, 0)); nid += 1
    new.append(line(nid, bus, a_y + a_h // 2, 0, t_y + t_h // 2 - a_y - a_h // 2, head=False)); nid += 1
    qx = lx + r_w + E_(0.30); q_w = E_(3.45); q_h, q_g = E_(0.58), E_(0.06)
    rules = [('Stacking (A, B, C)', 'the trained stacking model'),
             ('Soft vote (A, B, C)', 'unweighted mean probability or DI'),
             ('Majority vote (A, B)', 'equal votes; tie → highest mean probability')]
    fx = qx + q_w + E_(0.30)
    for k, (t, b) in enumerate(rules):
        y = t_y + k * (q_h + q_g); yc = y + q_h // 2
        new.append(line(nid, lx + r_w + 18288, yc, qx - lx - r_w - 36576, 0)); nid += 1
        s_, nid = card(nid, qx, y, q_w, q_h, t, [b], PURPLE, LPUR, 1300, 1300); new.append(s_)
        new.append(line(nid, qx + q_w + 18288, yc, fx - qx - q_w - 36576, 0)); nid += 1
    # stacking model (lane 1) → stacking rule (lane 2)
    sx = qx + q_w * 3 // 4
    new.append(line(nid, sx, a_y + a_h + 9144, 0, t_y - a_y - a_h - 27432)); nid += 1
    s_, nid = card(nid, fx, t_y, RX - fx, t_h, '3 fused predictions',
                   ['Step 2.7 metrics for each', 'fusion gain = fused set − best single camera'], GREEN, LGREEN); new.append(s_)
    # ---- bottom notes
    ny, nh, ng = E_(4.84), E_(0.80), E_(0.20)
    nw = (RX - lx - ng) // 2
    notes = [('Why out-of-fold? ', 'the stacking model must learn from predictions on plots the camera models did not see; voting needs no training', GOLD, LGOLD),
             ('Compared with: ', 'feature-level fusion (ML, Step 2.4) and DNN-F2 on the same test plots; alternative: Bayesian rule (Lu et al., 2025)', BLUE, LBLUE)]
    for k, (a, b, col, fill) in enumerate(notes):
        x = lx + k * (nw + ng)
        new.append(rect(nid, x, ny, nw, nh, fill, col, 7143))
        new.append(text(nid + 1, x + 64008, ny, nw - 128016, nh, [p([run(a, col, True), run(nb(b), TXT)], 1300, 'l')])); nid += 2
    s_, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s_)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide36.xml', 'decision-level fusion', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix36'))
