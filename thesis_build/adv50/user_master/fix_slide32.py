"""Correct slide 32 (Objective 2 – flowchart) of the user's master deck (v6 → v7), aligned with v3 methodology Steps 2.1–2.11:
training data and the single z-score in the DSF box; feature-level fusion = join the camera DSFs and VIF < 10 again (Step 2.2),
instead of one box listing three fusion levels; each model box shows its fusion level (feature: ML, DNN-F1, pseudo-image;
intermediate: DNN-F2; decision: voting / stacking, Step 2.5.1 – missing on the user's slide); SFFS ≤ 15; DNN-F1 15 sets, DNN-F2
11 fused sets; 22 fit + 11 validation plots; test once on 600 subplot-dates with the main metrics and 2000 plot bootstraps;
calendar and crop baseline M0 vs M1 (ΔS); frozen models in farmers' fields; references moved to the bottom.
Usage: SCRATCH=<dir> python3 fix_slide32.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v6.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v7.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide32_objective2_flowchart_corrected.pptx')

TOP = [('DSF of 4 cameras (Objective 1)', 'per camera and task; 33 training plots (1320 subplot-dates); single z-score', GOLD, LGOLD),
       ('15 sensor sets × 3 tasks', '4 single, 6 pairs, 4 triplets, all four (S1–S15); Tasks A, B, C', GREEN, LGREEN),
       ('Feature-level fusion (Step 2.2)', 'join the DSFs of the cameras in each set; VIF < 10 again on the joined set', GREEN, LGREEN)]
MODELS = [('Machine learning', 'feature level', 'SVM/SVR, random forest, k-NN, PLS-⁠DA/⁠PLSR; SFFS (≤ 15 features) + grid search, GroupKFold(3) by plot; refit on 33 plots', BLUE, LBLUE),
          ('Feature-fusion networks', 'feature + intermediate level', 'DNN-⁠F1: joined input (15 sets); DNN-⁠F2: one branch per camera (11 fused sets); fit 22 plots, early stopping on 11', PURPLE, 'EFE7F6'),
          ('Pseudo-image networks', 'feature level', 'k × k image of the features; DT-EDNet vs EfficientNet-B0, ResNet18, ConvNeXt V2-Atto; Tasks A, B; 22 + 11 plots', PURPLE, 'EFE7F6'),
          ('Decision-level fusion', 'late fusion (Step 2.5.1)', 'one model per camera; majority and soft voting, stacking of out-of-fold predictions (11 fused sets)', GOLD, LGOLD)]
TEST = [('Metrics: ', 'macro-F1, kappa, AUC (A); within-one class, weighted kappa (B); R², RMSE, RPD (C); 95% intervals from 2000 plot bootstraps'),
        ('Compare: ', 'ranking of sets and models; fusion gain = fused set − best single camera; drop-one-camera ablation; SHAP of the best models'),
        ('Credit and transfer: ', 'calendar and crop baseline M0 vs cameras M1 (ΔS) → results by stratum and maps → frozen models in farmers’ fields')]
OUTPUT = 'test-plot accuracy of every camera, fusion level and model with 95% intervals; cameras are credited only with what they add to the calendar and crop.'
REFS = ('Maimaitijiang et al. (2020); Ma et al. (2026); Tian et al. (2021); Mustafa et al. (2023); Feng et al. (2020); '
        'Ouhami et al. (2021); Meyer et al. (2018); Efron and Tibshirani (1993)')


def p(runs, sz=1300, algn='ctr', before=0):
    return ('<a:p><a:pPr marL="0" indent="0" algn="%s"><a:spcBef><a:spcPts val="%d"/></a:spcBef><a:buNone/></a:pPr>%s'
            '<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>') % (algn, before, ''.join(runs), sz)


def line(i, x, y, w, h, col='595959', head=True, lw=19050):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Line %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:prstDash val="solid"/>%s</a:ln></p:spPr></p:sp>'
            ) % (i, i, x, y, w, h, lw, col, '<a:tailEnd type="triangle"/>' if head else '')


def fix(xml):
    xml = strip_shapes(xml)
    new, nid = [], 100
    X0, W = 411480, 11365992
    # row 1: DSF → sensor sets → feature-level fusion
    g1 = emu(0.36); w1 = (W - 2 * g1) // 3; y1, h1 = emu(1.00), emu(0.92)
    for k, (t, b, col, fill) in enumerate(TOP):
        x = X0 + k * (w1 + g1)
        new.append(rect(nid, x, y1, w1, h1, fill, col, 7143))
        new.append(text(nid + 1, x + 54864, y1, w1 - 109728, h1, [p([run(t, col, True, 1400)], 1400), p([run(b, TXT, False, 1300)], before=200)])); nid += 2
        if k < 2: new.append(line(nid, x + w1 + 27432, y1 + h1 // 2, g1 - 54864, 0)); nid += 1
    # bus from the fusion box down to the four model boxes
    g2 = emu(0.15); w2 = (W - 3 * g2) // 4; y2, h2 = emu(2.30), emu(1.56)
    xf = X0 + 2 * (w1 + g1) + w1 // 2; yb = emu(2.10)
    cx = [X0 + k * (w2 + g2) + w2 // 2 for k in range(4)]
    new.append(line(nid, xf, y1 + h1, 0, yb - y1 - h1, head=False)); nid += 1
    new.append(line(nid, cx[0], yb, cx[3] - cx[0], 0, head=False)); nid += 1
    for c in cx: new.append(line(nid, c, yb, 0, y2 - yb - 9144)); nid += 1
    # row 2: four model families, each with its fusion level
    for k, (t, lvl, b, col, fill) in enumerate(MODELS):
        x = X0 + k * (w2 + g2)
        new.append(rect(nid, x, y2, w2, h2, fill, col, 5000))
        new.append(text(nid + 1, x + 54864, y2 + 18288, w2 - 109728, h2 - 36576,
                        [p([run(t, col, True, 1400)], 1400), p([run(lvl, col, False, 1300, True)]), p([run(b, TXT, False, 1300)], before=300)])); nid += 2
    # arrows into the test box
    y3, h3 = emu(4.10), emu(1.52)
    for c in cx: new.append(line(nid, c, y2 + h2, 0, y3 - y2 - h2 - 9144)); nid += 1
    new.append(rect(nid, X0, y3, W, h3, LRED, RED, 5000))
    paras = [p([run('Test once on the 15 test plots (600 subplot-dates)', RED, True, 1400)], 1400)]
    paras += [p([run(a, RED, True), run(b, TXT)], 1300, 'l', 400) for a, b in TEST]
    new.append(text(nid + 1, X0 + 91440, y3 + 18288, W - 182880, h3 - 36576, paras)); nid += 2
    s, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide32.xml', 'Objective 2 – flowchart', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix32'))
