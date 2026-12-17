"""Correct slide 35 (Objective 2 – deep-learning models) of the user's master deck (v9 → v10), aligned with v3 Steps 2.5, 2.6
and D4: which sets and tasks each network covers (DNN-F1 15 sets, A–C; DNN-F2 11 fused sets, A–C, one branch per camera of the
set; DT-EDNet Tasks A, B); BN/ReLU/dropout in the DNN-F2 branches; output softmax (A, B) or linear (C) for both DNNs; pseudo-image
size k = ⌈√p⌉ (≥ 3), group order, empty cells 0; DT-EDNet = 1 kernel transformer block with CBAM + 4 token transformer blocks
(4 heads), class token → LayerNorm → linear head; full training settings (weight decay, cosine to 1e-6, clipping, class-weighted
cross-entropy, 22 fit + 11 validation plots, best validation epoch); comparisons, HS configurations and module ablation;
references moved to the bottom with the method papers of SE, CBAM, EfficientNet, ResNet, ConvNeXt V2 and AdamW.
Usage: SCRATCH=<dir> python3 fix_slide35.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v9.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v10.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide35_deep_learning_corrected.pptx')
LPUR, TIRC = 'EFE7F6', 'B03A2E'


def nb(t):  # no line break inside hyphenated words or around ' + '
    return t.replace('-', '⁠-⁠').replace(' + ', ' + ')


OUTPUT = nb('DNN-F1 (15 sets) and DNN-F2 (11 sets) for Tasks A, B, C; DT-EDNet and three comparison networks for Tasks A, B; '
            'same z-scores, plots and training settings.')
REFS = ('Maimaitijiang et al. (2020); Ma et al. (2026); Deng et al. (2024); Hu et al. (2018); Woo et al. (2018); He et al. (2016); '
        'Tan and Le (2019); Woo et al. (2023); Loshchilov and Hutter (2019)')
TRAIN = ['AdamW 6 × 10⁻⁴, weight decay 10⁻⁵, cosine schedule to 10⁻⁶',
         '300 epochs, batch 32, gradient clipping 1.2',
         'class-weighted cross-entropy, label smoothing 0.01 (A, B)',
         'fit on 22 plots; stop on 11 plots (patience 60); best epoch kept']
COMP = ['EfficientNet-B0, ResNet18, ConvNeXt V2-Atto: identical settings',
        'HS inputs: OW, VI, TF, OW + VI, OW + TTFI, OW + VI + TTFI',
        'other inputs: the DSFs of the 15 sensor sets',
        'DT-EDNet without SE, without dual transformer, without both']


def p(runs, sz=1300, algn='ctr', before=0):
    return ('<a:p><a:pPr marL="0" indent="0" algn="%s"><a:spcBef><a:spcPts val="%d"/></a:spcBef><a:buNone/></a:pPr>%s'
            '<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>') % (algn, before, ''.join(runs), sz)


def line(i, x, y, w, h, head=True):
    flip = ' flipH="1"' if w < 0 else ''
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Line %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm%s><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="15875"><a:solidFill><a:srgbClr val="595959"/></a:solidFill><a:prstDash val="solid"/>%s</a:ln></p:spPr></p:sp>'
            ) % (i, i, flip, min(x, x + w), y, abs(w), h, '<a:tailEnd type="triangle"/>' if head else '')


def card(nid, x, y, w, h, title, body, col, fill, tsz=1400):
    paras = [p([run(nb(title), col, True, tsz)], tsz)] + ([p([run(nb(body), TXT, False, 1300)])] if body else [])
    return rect(nid, x, y, w, h, fill, col, 7143) + text(nid + 1, x + 45720, y, w - 91440, h, paras), nid + 2


def fix(xml):
    xml = strip_shapes(xml)
    new, nid = [], 100
    X0, W = 411480, 11365992
    g = emu(0.30); cw = (W - 2 * g) // 3
    xs = [X0 + k * (cw + g) for k in range(3)]
    heads = [('DNN-F1 (input level)', '15 sensor sets; Tasks A, B, C', GREEN),
             ('DNN-F2 (intermediate level)', '11 fused sets; Tasks A, B, C', BLUE),
             ('DT-EDNet (pseudo-image)', 'Tasks A, B; 3 comparison networks', PURPLE)]
    for x, (t, s, col) in zip(xs, heads):
        new.append(text(nid, x, emu(1.00), cw, emu(0.32), [p([run(nb(t), col, True, 1500)], 1500, 'l')])); nid += 1
        new.append(text(nid, x, emu(1.30), cw, emu(0.28), [p([run(nb(s), GREY, False, 1300, True)], 1300, 'l')])); nid += 1
    TOP, BOT = 1.62, 4.02
    # ---- DNN-F1: input → two dense layers → output
    x = xs[0]; c = x + cw // 2
    f1 = [(TOP, 0.62, 'Input', 'joined z-scores of the set (after VIF)', GOLD, LGOLD),
          (TOP + 0.82, 0.76, 'Dense 64 → dense 32', 'each with batch normalisation, ReLU, dropout 0.3', GREEN, LGREEN),
          (BOT - 0.62, 0.62, 'Output', 'softmax (A, B) or linear (C)', RED, LRED)]
    for k, (y, h, t, b, col, fill) in enumerate(f1):
        s, nid = card(nid, x, emu(y), cw, emu(h), t, b, col, fill); new.append(s)
        if k < 2:
            y2 = f1[k + 1][0]
            new.append(line(nid, c, emu(y + h), 0, emu(y2 - y - h) - 9144)); nid += 1
    # ---- DNN-F2: one branch per camera of the set → concatenation → output
    x = xs[1]; bg = emu(0.08); bw = (cw - 3 * bg) // 4
    cams = [('HS', GREEN), ('MS', BLUE), ('RGB', GOLD), ('TIR', TIRC)]
    yh, hh, yd, hd = emu(TOP), emu(0.36), emu(TOP + 0.48), emu(0.48)
    yc, hc, yo = emu(2.92), emu(0.64), emu(BOT - 0.32)
    for k, (cam, col) in enumerate(cams):
        bx = x + k * (bw + bg); bc = bx + bw // 2
        new.append(rect(nid, bx, yh, bw, hh, col, col, 10909, 12700))
        new.append(text(nid + 1, bx, yh, bw, hh, [p([run(cam, 'FFFFFF', True, 1400)], 1400)])); nid += 2
        new.append(line(nid, bc, yh + hh, 0, yd - yh - hh - 9144)); nid += 1
        new.append(rect(nid, bx, yd, bw, hd, 'FFFFFF', col, 10909))
        new.append(text(nid + 1, bx, yd, bw, hd, [p([run('dense 32', TXT, False, 1300)])])); nid += 2
        tx = x + cw // 2 + int((k - 1.5) * emu(0.30))
        new.append(line(nid, bc, yd + hd, tx - bc, yc - yd - hd - 9144)); nid += 1
    s, nid = card(nid, x, yc, cw, hc, 'concatenation → dense 32', 'branches: BN, ReLU, dropout 0.3; 2–4 per set', BLUE, LBLUE); new.append(s)
    new.append(line(nid, x + cw // 2, yc + hc, 0, yo - yc - hc - 9144)); nid += 1
    s, nid = card(nid, x, yo, cw, emu(0.32), 'Output: softmax (A, B) or linear (C)', '', RED, LRED, 1300); new.append(s)
    # ---- DT-EDNet: pseudo-image → conv + SE → dual transformer → class token head
    x = xs[2]; c = x + cw // 2; hs, gs = 0.54, 0.08
    steps = [('k × k pseudo-image', 'k = ⌈√p⌉ (≥ 3); group order; empty cells 0', GOLD, LGOLD),
             ('Conv embedding + SE', '3 × 3 conv, 128 channels; squeeze-and-excitation', PURPLE, LPUR),
             ('Dual transformer', '1 kernel block (CBAM) + 4 token blocks, 4 heads', PURPLE, LPUR),
             ('Class token → LayerNorm → head', 'softmax over the classes (A, B)', RED, LRED)]
    for k, (t, b, col, fill) in enumerate(steps):
        y = TOP + k * (hs + gs)
        s, nid = card(nid, x, emu(y), cw, emu(hs), t, b, col, fill, 1300); new.append(s)
        if k < 3: new.append(line(nid, c, emu(y + hs), 0, emu(gs) - 4572)); nid += 1
    # ---- training and comparison boxes
    hw = (W - g) // 2; yt, ht = emu(4.14), emu(1.50)
    boxes = [('Training (same for all networks)', TRAIN, GREYC, LGREY),
             ('Comparisons and ablation (Ma et al., 2026)', COMP, PURPLE, LPUR)]
    for k, (t, rows, col, fill) in enumerate(boxes):
        xx = X0 + k * (hw + g)
        paras = [p([run(t, col, True, 1400)], 1400)] + [p([run(nb(r), TXT)], 1300, 'l', 300) for r in rows]
        new.append(rect(nid, xx, yt, hw, ht, fill, col, 5000))
        new.append(text(nid + 1, xx + 91440, yt, hw - 182880, ht, paras)); nid += 2
    s, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide35.xml', 'deep-learning models', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix35'))
