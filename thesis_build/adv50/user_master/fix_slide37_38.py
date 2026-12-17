"""Correct slides 37 and 38 of the user's master deck (v11 → v12), aligned with v3 Steps 2.7–2.11.
Slide 37 (evaluation and the calendar and crop baseline): metric table with a 'main metric' column (macro-F1 A, B; R² C), kappa and
balanced accuracy also for Task B, confusion matrix and per-class precision / recall / F1, the low-severity check (0 < DI ≤ 10) and
the 2000 whole-plot bootstrap; baseline only on the INOCULATED subplots (25 training plots = 1000 subplot-dates, 11 test plots =
440; missing on the user's slide); M0 = random forest on DAI, variety, sowing date, growth stage, no sensor and no weather; M1 = best
sensor model of the task refitted on the inoculated subplots; M2 = M1 model type with SFFS and grid search repeated, DAI and stage
z-scored, variety and sowing date 0/1; ΔS and ΔC with 95% intervals; within-date and leave-one-date-out checks; why boxes.
Slide 38 (comparison, maps and independent test): 'Results by stratum' added (Step 2.10, missing); ranking by the main metric;
fusion gain for all three fusion levels; ablation box = drop-one-camera from S15 + network comparison / DT-EDNet ablation + SHAP of
the best ML model; maps for the 10 post-symptomatic dates + error maps; farmers' fields: frozen models once on the GPS-TAGGED
patches (no flags – user decision), same processing and frozen z-score constants, no refitting or tuning.
Usage: SCRATCH=<dir> python3 fix_slide37_38.py"""
import os, re
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v11.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v12.pptx')
ONE37 = os.path.join(H, '..', '..', 'outputs', 'Slide37_evaluation_baseline_corrected.pptx')
ONE38 = os.path.join(H, '..', '..', 'outputs', 'Slide38_comparison_maps_farmers_corrected.pptx')
TMP = os.environ.get('SCRATCH', '/tmp')
X0, W = 411480, 11365992
RX = X0 + W


def nb(t):  # no line break inside hyphenated words, ranges, 'Step 2.x' or around ' + '
    return (t.replace('-', '⁠-⁠').replace('–', '⁠–⁠').replace(' + ', ' + ')
            .replace('Step ', 'Step ').replace(' − ', ' − '))


def p(runs, sz=1300, algn='ctr', before=0):
    return ('<a:p><a:pPr marL="0" indent="0" algn="%s"><a:spcBef><a:spcPts val="%d"/></a:spcBef><a:buNone/></a:pPr>%s'
            '<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>') % (algn, before, ''.join(runs), sz)


def line(i, x1, y1, x2, y2, head=True):
    flip = (' flipH="1"' if x2 < x1 else '') + (' flipV="1"' if y2 < y1 else '')
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Line %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm%s><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="15875"><a:solidFill><a:srgbClr val="595959"/></a:solidFill><a:prstDash val="solid"/>%s</a:ln></p:spPr></p:sp>'
            ) % (i, i, flip, min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1), '<a:tailEnd type="triangle"/>' if head else '')


def card(nid, x, y, w, h, title, body, col, fill, tsz=1400, before=200, adj=7143):
    paras = [p([run(nb(title), col, True, tsz)], tsz)] + [p([run(nb(b), TXT, False, 1300)], before=before) for b in body]
    return rect(nid, x, y, w, h, fill, col, adj) + text(nid + 1, x + 64008, y, w - 128016, h, paras), nid + 2


LN = ''.join('<a:%s w="6350" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr val="BFBFBF"/></a:solidFill><a:prstDash val="solid"/></a:%s>' % (s, s)
             for s in ('lnL', 'lnR', 'lnT', 'lnB'))


def cell(t, col, fill, b=False, algn='l'):
    return ('<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:pPr marL="0" indent="0" algn="%s"><a:buNone/></a:pPr>%s<a:endParaRPr lang="en-US" sz="1300" dirty="0"/></a:p></a:txBody>'
            '<a:tcPr marL="64008" marR="64008" marT="27432" marB="27432" anchor="ctr">%s<a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:tcPr></a:tc>') % (algn, run(nb(t), col, b, 1300), LN, fill)


def table(i, x, y, widths, rh, rows):
    grid = ''.join('<a:gridCol w="%d"/>' % w for w in widths)
    trs = []
    for r, row in enumerate(rows):
        if r == 0: cells = [cell(t, 'FFFFFF', NAVY, True, 'ctr') for t in row]
        else:
            fill = 'F5F7FB' if r % 2 else 'FFFFFF'
            cells = [cell(row[0], TXT, 'E6EBF3', True)] + [cell(t, TXT, fill) for t in row[1:-1]] + [cell(row[-1], RED, fill, True, 'ctr')]
        trs.append('<a:tr h="%d">%s</a:tr>' % (rh, ''.join(cells)))
    return ('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="%d" name="Table %d"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            '<p:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            '<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>%s</a:tblGrid>%s</a:tbl></a:graphicData></a:graphic></p:graphicFrame>') % (
        i, i, x, y, sum(widths), rh * len(rows), grid, ''.join(trs))


# ------------------------------------------------------------------ slide 37
METRICS = [('Task', 'Metrics on the 15 test plots (600 subplot-dates, Step 2.7)', 'Main metric'),
           ('A – healthy vs diseased', 'confusion matrix, OA, kappa, balanced accuracy, macro-F1, sensitivity, specificity, AUC', 'macro-F1'),
           ('B – DI class', 'confusion matrix, OA, kappa, balanced accuracy, macro-F1, within-one-class accuracy, quadratic weighted kappa', 'macro-F1'),
           ('C – DI (%)', 'R², RMSE, RPD = SD / RMSE', 'R²')]
NOTE37 = ('Tasks A, B also precision, recall, F1 of each class  •  low-severity check (0 < DI ≤ 10): Task A recall, Task C RMSE  •  '
          '95% intervals: 2000 bootstraps of whole test plots')
OUT37 = nb('M0, M1, M2, ΔS and ΔC with 95% intervals: the cameras add information only if ΔS > 0 with its interval above 0 and the '
           'within-date metrics are above chance.')
REFS37 = ('Ma et al. (2026); Brodersen et al. (2010); Cohen (1968); Cross et al. (2024); Mandal et al. (2023); Deng et al. (2024); '
          'Zhang et al. (2014a); Meyer et al. (2018); Efron and Tibshirani (1993)')


def fix37(xml):
    xml = strip_shapes(xml)
    xml = re.sub(r'<p:graphicFrame>.*?</p:graphicFrame>', '', xml, flags=re.S)
    new, nid = [], 100
    w1, w3 = emu(2.45), emu(1.35)
    new.append(table(nid, X0, emu(1.00), [w1, W - w1 - w3, w3], emu(0.33), METRICS)); nid += 1
    new.append(text(nid, X0, emu(2.37), W, emu(0.30), [p([run(nb(NOTE37), GREY, False, 1200, True)], 1200)])); nid += 1
    new.append(text(nid, X0, emu(2.70), W, emu(0.32), [p([run('Calendar and crop baseline (Step 2.9): ', NAVY, True, 1500),
                                                          run(nb('inoculated subplots only – 25 training plots (1000 subplot-dates), 11 test plots (440)'), NAVY, False, 1400)], 1500, 'l')])); nid += 1
    g = emu(0.30); cw = (W - 2 * g) // 3; ym, hm = emu(3.06), emu(0.92)
    ms = [('M0 – calendar and crop', 'random forest on DAI, variety, sowing date, growth stage; no sensor, no weather', GREYC, LGREY),
          ('M1 – sensors', 'best sensor model of the task (Step 2.8), refitted on the inoculated subplots', BLUE, LBLUE),
          ('M2 – sensors + calendar and crop', 'M1 model type, new SFFS and grid search; DAI and stage z-scored, variety and sowing date 0/1', GREEN, LGREEN)]
    cx = []
    for k, (t, b, col, fill) in enumerate(ms):
        x = X0 + k * (cw + g); cx.append(x + cw // 2)
        s, nid = card(nid, x, ym, cw, hm, t, [b], col, fill, before=100); new.append(s)
    yd, hd, dw = emu(4.14), emu(0.48), emu(3.80)
    deltas = [('ΔS = M1 − M0: ', 'what the cameras add', (cx[0] + cx[1]) // 2, 0, 1),
              ('ΔC = M2 − M1: ', 'what calendar and crop add', (cx[1] + cx[2]) // 2, 1, 2)]
    for t, b, mid, a, c in deltas:
        x = mid - dw // 2
        new.append(rect(nid, x, yd, dw, hd, LRED, RED, 10909))
        new.append(text(nid + 1, x, yd, dw, hd, [p([run(t, RED, True, 1400), run(b, TXT, False, 1300)], 1400)])); nid += 2
        new.append(line(nid, cx[a] + emu(0.25), ym + hm, x + emu(0.55), yd - 9144)); nid += 1
        new.append(line(nid, cx[c] - emu(0.25), ym + hm, x + dw - emu(0.55), yd - 9144)); nid += 1
    whys = [('Why inoculated only?', 'healthy plots have DI = 0 on every date by design; M0 would fail on them and ΔS would be inflated', GOLD, LGOLD),
            ('Why no weather?', 'within one season the weather has one value per date for all plots, so it only repeats the date', GOLD, LGOLD),
            ('Checks of the cameras', 'M1 metrics within each date (DAI and stage fixed); leave-one-date-out for M0 and M1', PURPLE, 'EFE7F6')]
    for k, (t, b, col, fill) in enumerate(whys):
        s, nid = card(nid, X0 + k * (cw + g), emu(4.74), cw, emu(0.88), t, [b], col, fill, 1300, 100); new.append(s)
    s, nid = output_and_refs(nid, OUT37, REFS37); new.append(s)
    return finish(xml, new)


# ------------------------------------------------------------------ slide 38
OUT38 = nb('best camera and fusion for each task, why they work, where they work or fail, maps of white rust, '
           'and whether the frozen models transfer to farmers’ fields.')
REFS38 = ('Feng et al. (2022); Ma et al. (2026); Deng et al. (2024); Mahlein et al. (2019); Lundberg and Lee (2017); Liu et al. (2024); '
          'Blasch et al. (2023); Yuan et al. (2025)')


def fix38(xml):
    xml = strip_shapes(xml)
    new, nid = [], 100
    g = emu(0.30); cw = (W - 2 * g) // 3
    top = [('Ranking (Step 2.8)', ['all model × sensor-set results per task', 'by macro-F1 (A, B) or R² (C)'], GREEN, LGREEN),
           ('Fusion gain (Step 2.8)', ['fused set − best single camera in it', 'feature, intermediate and decision level'], GREEN, LGREEN),
           ('Ablation and SHAP (Step 2.8)', ['drop each camera from S15 (best model)', 'network comparison, DT-EDNet ablation', 'SHAP of the best ML model per task'], GREEN, LGREEN)]
    bot = [('Results by stratum (Step 2.10)', ['macro-F1 and R² by variety, sowing date,', 'growth stage and date (test plots)'], BLUE, LBLUE),
           ('Maps (Step 2.10)', ['DI class and DI per subplot on the field', 'layout, 10 dates; error maps of test plots'], BLUE, LBLUE),
           ('Farmers’ fields (Step 2.11)', ['frozen models, once, on the GPS-tagged patches', 'same processing and z-score constants', 'no refitting or tuning; same metrics'], GOLD, LGOLD)]
    yt, ht, yc, hc, yb, hb = emu(1.00), emu(1.36), emu(2.72), emu(0.84), emu(3.92), emu(1.36)
    xc, wc = X0 + cw + g - emu(0.60), cw + emu(1.20)
    s, nid = card(nid, xc, yc, wc, hc, 'Test results (Step 2.7)', ['every model × sensor set × task, tested once on 600 subplot-dates'], RED, LRED); new.append(s)
    for k in range(3):
        x = X0 + k * (cw + g); c = x + cw // 2
        s, nid = card(nid, x, yt, cw, ht, top[k][0], top[k][1], top[k][2], top[k][3], before=100); new.append(s)
        s, nid = card(nid, x, yb, cw, hb, bot[k][0], bot[k][1], bot[k][2], bot[k][3], before=100); new.append(s)
        sx = xc + wc // 2 + (k - 1) * emu(1.30)
        new.append(line(nid, sx, yc - 9144, c, yt + ht + 9144)); nid += 1
        new.append(line(nid, sx, yc + hc + 9144, c, yb - 9144)); nid += 1
    new.append(text(nid, X0, emu(5.32), W, emu(0.36), [p([run(nb('All results come from the 15 test plots, except the farmers’ fields: an independent test under natural infection (Bharatpur).'), GREY, False, 1300, True)])])); nid += 1
    s, nid = output_and_refs(nid, OUT38, REFS38); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE37, 'slide37.xml', 'evaluation and the calendar and crop baseline', fix37, os.path.join(TMP, 'fix37'))
build(OUT, OUT, ONE38, 'slide38.xml', 'comparison, maps and independent test', fix38, os.path.join(TMP, 'fix38'))
