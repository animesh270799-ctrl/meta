"""User decision (3 Dec 2026): leave the calendar and crop baseline (M0/M1/M2, ΔS, ΔC) out of the advisory PPT; keep it in the final
methodology file. Master v12 → v13:
- slide 37 rebuilt as 'Objective 2 – evaluation on the test plots' (metric table, Task A confusion matrix without numbers, why boxes);
- slide 32: the 'Credit and transfer' line and the output no longer mention the baseline; Meyer et al. (2018) removed;
- slide 41 (staghead): 'calendar and crop baseline' removed from the Evaluation box;
- slide 43 (ASD in short): box 'Calendar baseline / with leaf position' → 'Leaf test metrics / by leaf position, stage, date' (v3 L7).
Usage: SCRATCH=<dir> python3 fix_remove_baseline.py"""
import os, re
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v12.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v13.pptx')
O = os.path.join(H, '..', '..', 'outputs')
TMP = os.environ.get('SCRATCH', '/tmp')
X0, W = 411480, 11365992


def nb(t):
    return (t.replace('-', '⁠-⁠').replace('–', '⁠–⁠').replace(' + ', ' + ')
            .replace('Step ', 'Step '))


def p(runs, sz=1300, algn='ctr', before=0):
    return ('<a:p><a:pPr marL="0" indent="0" algn="%s"><a:spcBef><a:spcPts val="%d"/></a:spcBef><a:buNone/></a:pPr>%s'
            '<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>') % (algn, before, ''.join(runs), sz)


def swap(xml, pairs):
    for a, b in pairs:
        assert xml.count(a) == 1, 'not found once: ' + a[:60]
        xml = xml.replace(a, b)
    return xml


LN = ''.join('<a:%s w="6350" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr val="BFBFBF"/></a:solidFill><a:prstDash val="solid"/></a:%s>' % (s, s)
             for s in ('lnL', 'lnR', 'lnT', 'lnB'))


def cell(t, col, fill, b=False, algn='l'):
    return ('<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:pPr marL="0" indent="0" algn="%s"><a:buNone/></a:pPr>%s<a:endParaRPr lang="en-US" sz="1300" dirty="0"/></a:p></a:txBody>'
            '<a:tcPr marL="64008" marR="64008" marT="27432" marB="27432" anchor="ctr">%s<a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:tcPr></a:tc>') % (algn, run(nb(t), col, b, 1300), LN, fill)


def frame(i, x, y, widths, rh, trs):
    grid = ''.join('<a:gridCol w="%d"/>' % w for w in widths)
    return ('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="%d" name="Table %d"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            '<p:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            '<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>%s</a:tblGrid>%s</a:tbl></a:graphicData></a:graphic></p:graphicFrame>') % (
        i, i, x, y, sum(widths), rh * len(trs), grid, ''.join('<a:tr h="%d">%s</a:tr>' % (rh, r) for r in trs))


# ------------------------------------------------------------------ slide 37: evaluation only
METRICS = [('Task', 'Metrics on the 15 test plots (600 subplot-dates, Step 2.7)', 'Main metric'),
           ('A – healthy vs diseased', 'confusion matrix, OA, kappa, balanced accuracy, macro-F1, sensitivity, specificity, AUC', 'macro-F1'),
           ('B – DI class', 'confusion matrix, OA, kappa, balanced accuracy, macro-F1, within-one-class accuracy, quadratic weighted kappa', 'macro-F1'),
           ('C – DI (%)', 'R², RMSE, RPD = SD / RMSE', 'R²')]
WHY = [('Why macro-F1 as the main metric', 'every class gets the same weight; overall accuracy rewards a model that predicts the largest class', BLUE, LBLUE),
       ('Ordered DI classes (Task B)', 'within-one-class accuracy and weighted kappa: a near miss counts less than a far miss', BLUE, LBLUE),
       ('Low-severity check', 'Task A recall and Task C RMSE for subplots with 0 < DI ≤ 10: is light, early infection detected?', GOLD, LGOLD),
       ('95% intervals', '2000 bootstrap resamples of whole test plots (the 40 subplot-dates of a plot stay together)', GOLD, LGOLD)]
OUT37 = nb('one metric row per model × sensor set × task with 95% intervals → ranking, fusion gain, results by stratum and maps (Steps 2.8–2.10).')
REFS37 = ('Ma et al. (2026); Brodersen et al. (2010); Cohen (1968); Cross et al. (2024); Mandal et al. (2023); Deng et al. (2024); '
          'Abdulridha et al. (2023); Efron and Tibshirani (1993); Roberts et al. (2017)')


def fix37(xml):
    xml = strip_shapes(xml)
    xml = re.sub(r'<p:graphicFrame>.*?</p:graphicFrame>', '', xml, flags=re.S)
    xml = swap(xml, [('>Objective 2 – evaluation and the calendar and crop baseline<', '>Objective 2 – evaluation on the test plots<')])
    new, nid = [], 100
    w1, w3 = emu(2.45), emu(1.35)
    trs = []
    for r, row in enumerate(METRICS):
        if r == 0: trs.append(''.join(cell(t, 'FFFFFF', NAVY, True, 'ctr') for t in row))
        else:
            f = 'F5F7FB' if r % 2 else 'FFFFFF'
            trs.append(cell(row[0], TXT, 'E6EBF3', True) + cell(row[1], TXT, f) + cell(row[2], RED, f, True, 'ctr'))
    new.append(frame(nid, X0, emu(1.00), [w1, W - w1 - w3, w3], emu(0.33), trs)); nid += 1
    new.append(text(nid, X0, emu(2.38), W, emu(0.34), [p([run(nb('Every model is applied once; the test plots are never used for selection, tuning or early stopping. '
                                                              'Tasks A, B also report precision, recall and F1 of each class.'), GREY, False, 1300, True)])])); nid += 1
    # left: Task A confusion matrix (labels only, no numbers)
    lw = emu(4.35)
    new.append(text(nid, X0, emu(2.84), lw, emu(0.32), [p([run('Task A – confusion matrix', NAVY, True, 1500)], 1500)])); nid += 1
    cw0 = emu(1.45); cw1 = (lw - cw0) // 2
    GOK, BAD = 'E8F3E9', 'F9E7E7'
    trs = [cell('', 'FFFFFF', NAVY) + cell('predicted healthy', 'FFFFFF', NAVY, True, 'ctr') + cell('predicted diseased', 'FFFFFF', NAVY, True, 'ctr'),
           cell('observed healthy', TXT, 'E6EBF3', True) + cell('correct (TN)', GREEN, GOK, True, 'ctr') + cell('false alarm (FP)', RED, BAD, True, 'ctr'),
           cell('observed diseased', TXT, 'E6EBF3', True) + cell('missed (FN)', RED, BAD, True, 'ctr') + cell('correct (TP)', GREEN, GOK, True, 'ctr')]
    new.append(frame(nid, X0, emu(3.20), [cw0, cw1, cw1], emu(0.44), trs)); nid += 1
    new.append(text(nid, X0, emu(4.62), lw, emu(1.00), [
        p([run('sensitivity = TP / all diseased', TXT, False, 1300)], 1300),
        p([run('specificity = TN / all healthy', TXT, False, 1300)], 1300, before=200),
        p([run('balanced accuracy = mean of the two', TXT, False, 1300)], 1300, before=200)], anchor='t')); nid += 1
    # right: four why boxes (2 × 2)
    rx = X0 + lw + emu(0.35); rw = X0 + W - rx; g = emu(0.20)
    bw, bh = (rw - g) // 2, emu(1.32)
    for k, (t, b, col, fill) in enumerate(WHY):
        x = rx + (k % 2) * (bw + g); y = emu(2.86) + (k // 2) * (bh + emu(0.16))
        new.append(rect(nid, x, y, bw, bh, fill, col, 7143))
        new.append(text(nid + 1, x + 64008, y, bw - 128016, bh, [p([run(t, col, True, 1400)], 1400), p([run(nb(b), TXT, False, 1300)], before=300)])); nid += 2
    s, nid = output_and_refs(nid, OUT37, REFS37); new.append(s)
    return finish(xml, new)


def fix32(xml):
    return swap(xml, [('>Credit and transfer: <', '>Results and transfer: <'),
                      ('>calendar and crop baseline M0 vs cameras M1 (ΔS) → results by stratum and maps → frozen models in farmers’ fields<',
                       '>results by variety, sowing date, stage and date → severity maps → frozen models tested once in farmers’ fields<'),
                      ('model with 95% intervals; cameras are credited only with what they add to the calendar and crop.<',
                       'model with 95% intervals, severity maps and the farmers’ field test.<'),
                      ('Ouhami et al. (2021); Meyer et al. (2018); Efron', 'Ouhami et al. (2021); Efron')])


def fix41(xml):
    return swap(xml, [('>test plots; calendar and crop baseline; not just leaf severity<', '>test plots; not just leaf severity<')])


def fix43(xml):
    return swap(xml, [('>Calendar baseline<', '>Leaf test metrics<'), ('>with leaf position<', '>by leaf position, stage, date<')])


build(SRC, OUT, os.path.join(O, 'Slide32_objective2_flowchart_corrected.pptx'), 'slide32.xml', 'Objective 2 – flowchart', fix32, os.path.join(TMP, 'rb32'))
build(OUT, OUT, os.path.join(O, 'Slide37_evaluation_corrected.pptx'), 'slide37.xml', 'evaluation and the calendar and crop baseline', fix37, os.path.join(TMP, 'rb37'))
build(OUT, OUT, os.path.join(O, 'Slide41_staghead_corrected.pptx'), 'slide41.xml', 'Staghead severity at plot level', fix41, os.path.join(TMP, 'rb41'))
build(OUT, OUT, os.path.join(O, 'Slide43_ASD_in_short_corrected.pptx'), 'slide43.xml', 'ASD leaf analysis (leaf level, in short)', fix43, os.path.join(TMP, 'rb43'))
