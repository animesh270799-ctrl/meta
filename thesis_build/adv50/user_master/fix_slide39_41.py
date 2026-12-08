"""Correct slides 39, 40 and 41 of the user's master deck (v13 → v14), aligned with v3 Steps 3.1–3.6 and S1–S7, and harmonise
'later-infected' → 'early-infected' (the user's Objective 3 wording) on slide 31.
Slide 39 (Objective 3 flowchart): step numbers; labels = healthy (non-inoculated) vs early-infected (inoculated, pustules later),
others not used; V1 / V2 + single z-score; selection on each version (Step 1.8.2); GroupKFold(3) and 'better version kept';
180 test samples once, metrics per date AND pooled (sensitivity, specificity, balanced accuracy, macro-F1, AUC); earliest day
definition; risk maps 1, 4, 7 Jan; sample line with the class sizes (96 + ≤ 300 training, 48 + ≤ 132 test).
Slide 40 (baseline corrections): inputs with dates; V1 for reflectance (recompute FD, red edge, CR, indices from R*) AND the
difference alignment for thermal/texture (missing); V2 for every feature, no constants from other plots; what each version
removes; z-score constants = 396 pre-symptomatic training samples, one file per version; better version on the inner
GroupKFold(3) score; check of the healthy curves; how test samples are treated.
Slide 41 (staghead): the user's '5 tagged plants' written as 20 per plot (5 per subplot, v3 S1/A3) – asked to confirm;
tasks S-A / S-C; MS and thermal features; mRMR, VIF with the staghead fraction kept, SFFS, no networks; evaluation metrics and
the partial correlation with leaf DI; staghead-favourable limits; why stagheads are modelled separately.
Usage: SCRATCH=<dir> python3 fix_slide39_41.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v13.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v14.pptx')
O = os.path.join(H, '..', '..', 'outputs')
TMP = os.environ.get('SCRATCH', '/tmp')
X0, W = 411480, 11365992
RX = X0 + W
LPUR, TEAL, LTEAL = 'EFE7F6', '1D6B6B', 'E2F1F1'


def nb(t):
    return (t.replace('-', '⁠-⁠').replace('–', '⁠–⁠').replace(' + ', ' + ')
            .replace('Step ', 'Step ').replace(' − ', ' − ').replace('DAI −', 'DAI −'))


def p(runs, sz=1300, algn='ctr', before=0):
    return ('<a:p><a:pPr marL="0" indent="0" algn="%s"><a:spcBef><a:spcPts val="%d"/></a:spcBef><a:buNone/></a:pPr>%s'
            '<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>') % (algn, before, ''.join(runs), sz)


def line(i, x1, y1, x2, y2, head=True):
    flip = (' flipH="1"' if x2 < x1 else '') + (' flipV="1"' if y2 < y1 else '')
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Line %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm%s><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="15875"><a:solidFill><a:srgbClr val="595959"/></a:solidFill><a:prstDash val="solid"/>%s</a:ln></p:spPr></p:sp>'
            ) % (i, i, flip, min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1), '<a:tailEnd type="triangle"/>' if head else '')


def card(nid, x, y, w, h, title, body, col, fill, tsz=1400, before=200, italic_last=False):
    paras = [p([run(nb(title), col, True, tsz)], tsz)]
    for k, b in enumerate(body):
        it = italic_last and k == len(body) - 1
        paras.append(p([run(nb(b), GREY if it else TXT, False, 1300, it)], before=before))
    return rect(nid, x, y, w, h, fill, col, 7143) + text(nid + 1, x + 54864, y, w - 109728, h, paras), nid + 2


def snake(nid, boxes, ncol, y1, h, gap_y, g=emu(0.30)):
    """two rows of boxes with arrows; the last box of row 1 links down to the first box of row 2"""
    new = []; bw = (W - (ncol - 1) * g) // ncol
    for k, (t, body, col, fill) in enumerate(boxes):
        r, c = divmod(k, ncol); x = X0 + c * (bw + g); y = y1 + r * (h + gap_y)
        s, nid = card(nid, x, y, bw, h, t, body, col, fill); new.append(s)
        if c < ncol - 1 and k < len(boxes) - 1:
            new.append(line(nid, x + bw + 18288, y + h // 2, x + bw + g - 18288, y + h // 2)); nid += 1
    xa = X0 + (ncol - 1) * (bw + g) + bw // 2; xb = X0 + bw // 2; ym = y1 + h + gap_y // 2
    new.append(line(nid, xa, y1 + h + 9144, xa, ym, False)); nid += 1
    new.append(line(nid, xa, ym, xb, ym, False)); nid += 1
    new.append(line(nid, xb, ym, xb, y1 + h + gap_y - 9144)); nid += 1
    return ''.join(new), nid


# ------------------------------------------------------------------ slide 39
B39 = [('Labels (Step 3.1)', ['healthy (non-inoculated plots) vs early-infected (inoculated, pustules later); others not used'], GREEN, LGREEN),
       ('Baseline corrections (Step 3.2)', ['V1 healthy baseline; V2 own baseline (DAI −1); each z-scored once'], GOLD, LGOLD),
       ('Selection (Step 1.8.2)', ['per camera on each version; binary label; 33 training plots'], GREEN, LGREEN),
       ('Fusion (Step 3.3)', ['15 sensor sets; VIF < 10; SFFS ≤ 10'], GREEN, LGREEN),
       ('Machine learning only (Step 3.4)', ['SVM, random forest, k-NN, PLS-DA; GroupKFold(3); better version kept'], BLUE, LBLUE),
       ('Test per date (Step 3.5)', ['180 test samples once; 2, 5, 8 DAI and pooled: sensitivity, specificity, balanced accuracy, macro-F1, AUC'], RED, LRED),
       ('Earliest day (Step 3.5)', ['first DAI on which the predicted scores of early-infected and healthy test subplots differ (t-test, p < 0.05)'], PURPLE, LPUR),
       ('Risk maps (Step 3.6)', ['probability of infection per subplot on 1, 4 and 7 January'], GREEN, LGREEN)]
OUT39 = nb('the earliest day, and the camera set, that separate early-infected from healthy subplots before symptoms, and risk maps for 1, 4 and 7 January.')
REFS39 = 'Tian et al. (2021); Lv et al. (2023); Stewart-Oaten et al. (1986); Gold et al. (2020); Mahlein et al. (2019); Zarco-Tejada et al. (2018)'


def fix39(xml):
    xml = strip_shapes(xml)
    s, nid = snake(100, B39, 4, emu(1.00), emu(1.50), emu(0.36))
    new = [s]
    new.append(text(nid, X0, emu(4.50), W, emu(0.34), [p([run(nb('Samples (2, 5, 8 DAI): training 96 healthy + up to 300 early-infected (396); test 48 + up to 132 (180); '
                                                                'balanced class weights for SVM and random forest.'), GREY, False, 1300, True)])])); nid += 1
    new.append(text(nid, X0, emu(4.88), W, emu(0.62), [p([run(nb('Deep-learning and pseudo-image networks are not used here: the pre-symptomatic data set is small '
                                                                '(at most 396 training samples).'), RED, True, 1400)], 1400)])); nid += 1
    s, nid = output_and_refs(nid, OUT39, REFS39); new.append(s)
    return finish(xml, new)


# ------------------------------------------------------------------ slide 40
OUT40 = nb('two baseline-corrected, z-scored versions of the pre-symptomatic features; the better version on the training folds is kept.')
REFS40 = 'Lv et al. (2023); Stewart-Oaten et al. (1986); Vickers and Altman (2001); Bijlwan et al. (2025); Oerke et al. (2006)'


def fix40(xml):
    xml = strip_shapes(xml)
    new, nid = [], 100
    ix, iw = X0, emu(2.25)
    vx, vw = ix + iw + emu(0.40), emu(5.45)
    zx, zw = vx + vw + emu(0.35), emu(2.05)
    mx = zx + zw + emu(0.35); mw = RX - mx
    y1, h1, y2, h2 = emu(1.00), emu(1.92), emu(3.12), emu(1.42)
    yi, hi = emu(2.02), emu(1.62)
    s, nid = card(nid, ix, yi, iw, hi, 'Inputs', ['unscaled features of every subplot on DAI −1 (29 Dec) and 2, 5, 8 DAI (1–7 Jan)'], NAVY, 'F5F7FB'); new.append(s)
    s, nid = card(nid, vx, y1, vw, h1, 'Version 1 – healthy baseline',
                  ['reflectance: R* = R × (healthy mean on DAI −1 / healthy mean of the date), per variety; 8 healthy training plots',
                   'then derivative, red edge, continuum removal and indices recomputed from R*',
                   'thermal, texture: x* = x − (healthy mean of the date − healthy mean on DAI −1)',
                   'removes the date and variety effects'], BLUE, LBLUE, before=150, italic_last=True); new.append(s)
    s, nid = card(nid, vx, y2, vw, h2, 'Version 2 – own baseline',
                  ['Δx = x(date) − x(same subplot, DAI −1), for every feature', 'needs no constants from other plots',
                   'removes plot differences (soil, emergence, plant density)'], PURPLE, LPUR, before=150, italic_last=True); new.append(s)
    for y, h in ((y1, h1), (y2, h2)):
        zy = y + h // 2 - emu(0.62)
        s, nid = card(nid, zx, zy, zw, emu(1.24), 'z-score once', ['mean and SD of the 396 training samples; own constants'], GOLD, LGOLD, 1300, 100); new.append(s)
        new.append(line(nid, vx + vw + 18288, y + h // 2, zx - 18288, y + h // 2)); nid += 1
        new.append(line(nid, ix + iw + 18288, yi + hi // 2, vx - 18288, y + h // 2)); nid += 1
        new.append(line(nid, zx + zw + 18288, y + h // 2, mx - 18288, emu(2.83))); nid += 1
    s, nid = card(nid, mx, emu(2.08), mw, emu(1.50), 'ML models', ['better version on the inner GroupKFold(3) score kept'], GREEN, LGREEN, 1400, 150); new.append(s)
    g = emu(0.25); nw = (W - g) // 2
    notes = [('Check: ', 'the healthy training means of 2, 5 and 8 DAI lie on the DAI −1 curve of each variety', GREEN, LGREEN),
             ('Test samples: ', 'training ratios (V1), their own DAI −1 values (V2) and the stored constants; no test information used', RED, LRED)]
    for k, (a, b, col, fill) in enumerate(notes):
        x = X0 + k * (nw + g)
        new.append(rect(nid, x, emu(4.70), nw, emu(0.86), fill, col, 7143))
        new.append(text(nid + 1, x + 64008, emu(4.70), nw - 128016, emu(0.86), [p([run(a, col, True), run(nb(b), TXT)], 1300, 'l')])); nid += 2
    s, nid = output_and_refs(nid, OUT40, REFS40); new.append(s)
    return finish(xml, new)


# ------------------------------------------------------------------ slide 41
B41 = [('Count (S1)', ['staghead severity (%) = staghead racemes / total racemes × 100; 20 tagged plants per plot (5 per subplot), averaged'], TEAL, LTEAL),
       ('Labels (S2)', ['one plot on one date; S-A presence (severity > 0), S-C severity (%); same split and folds'], TEAL, LTEAL),
       ('Features (S3)', ['staghead pixel fraction (SAM class); RGB colour and texture of inflorescence pixels; HS, MS indices; thermal'], BLUE, LBLUE),
       ('Selection + models (S4–S5)', ['|r| > 0.9, ReliefF / mRMR, VIF < 10 (fraction kept); RF, SVM/SVR, k-NN, PLS with SFFS; no networks'], GREEN, LGREEN),
       ('Evaluation (S6)', ['test plots once; S-A balanced accuracy, macro-F1, AUC; S-C R², RMSE, RPD; partial r with leaf DI held constant'], RED, LRED),
       ('Weather and maps (S7)', ['staghead-favourable days (Tmax 20–29 °C, Tmin > 12 °C, morning RH > 97%) vs severity increase; maps'], GOLD, LGOLD)]
OUT41 = nb('stagheads are a systemic symptom: plot-level severity is modelled from inflorescence features and separated from leaf severity.')
REFS41 = ('Ram and Awasthi (2018); Chattopadhyay et al. (2011); Mishra et al. (2009); Moshou et al. (2005); Huang et al. (2020); '
          'Su et al. (2018); Mehta (2019)')


def fix41(xml):
    xml = strip_shapes(xml)
    s, nid = snake(100, B41, 3, emu(1.00), emu(1.50), emu(0.36))
    new = [s]
    new.append(text(nid, X0, emu(4.50), W, emu(1.10), [
        p([run(nb('From flowering (BBCH 60) on every flight date, plus a final count one week before maturity; staghead incidence is not recorded.'), GREY, False, 1300, True)]),
        p([run(nb('Why separate: stagheads come from systemic infection of the inflorescence, appear later than leaf pustules and follow different weather limits.'), GREY, False, 1300, True)], before=300)])); nid += 1
    s, nid = output_and_refs(nid, OUT41, REFS41); new.append(s)
    return finish(xml, new)


def fix31(xml):
    assert xml.count('later-infected') == 3
    return xml.replace('later-infected', 'early-infected')


build(SRC, OUT, os.path.join(O, 'Slide39_objective3_flowchart_corrected.pptx'), 'slide39.xml', 'Objective 3 – flowchart', fix39, os.path.join(TMP, 'f39'))
build(OUT, OUT, os.path.join(O, 'Slide40_baseline_corrections_corrected.pptx'), 'slide40.xml', 'baseline corrections and their single z-score', fix40, os.path.join(TMP, 'f40'))
build(OUT, OUT, os.path.join(O, 'Slide41_staghead_corrected.pptx'), 'slide41.xml', 'Staghead severity at plot level', fix41, os.path.join(TMP, 'f41'))
build(OUT, OUT, os.path.join(O, 'Slide31_physiology_presymptomatic_corrected.pptx'), 'slide31.xml', 'physiological basis and the pre-symptomatic stage', fix31, os.path.join(TMP, 'f31'))
