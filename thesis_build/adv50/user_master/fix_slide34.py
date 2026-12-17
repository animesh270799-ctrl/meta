"""Correct slide 34 (Objective 2 – machine-learning models) of the user's master deck (v8 → v9), aligned with v3 Steps 2.2–2.4,
D2–D4 and the ML grid table: the join and VIF are shown as the shared input of Step 2.2; SFFS criterion (macro-F1 for Tasks A, B;
negative RMSE for Task C); grid search on the SFFS subset with the same GroupKFold(3) folds; refit on 33 plots; test once on
600 subplot-dates; classifier / regressor names per task; grids written as the exact v3 sets; balanced class weights for SVM AND
random forest (k-NN and PLS-DA have none, Step D4); no scaler inside the folds; reason boxes; SFFS stability check (Tian 2021);
180 models; references moved to the bottom. The table stays a native PowerPoint table (now three columns).
Usage: SCRATCH=<dir> python3 fix_slide34.py"""
import os, re
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v8.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v9.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide34_machine_learning_corrected.pptx')

CHAIN = [('Input (Step 2.2)', 'joined DSF z-scores of the set; VIF < 10', GOLD, LGOLD),
         ('SFFS', '≤ 15 features; macro-F1 (A, B), −RMSE (C)', BLUE, LBLUE),
         ('Grid search', 'on the SFFS subset; same GroupKFold(3) folds', BLUE, LBLUE),
         ('Refit', 'best setting on all 33 training plots', GREEN, LGREEN),
         ('Test once', '600 subplot-dates of the 15 test plots', RED, LRED)]
TABLE = [('Model (Tasks A, B / C)', 'Tuning grid (GroupKFold(3) by plot)', 'Notes'),
         ('SVM / SVR (RBF)', 'C ∈ {0.1, 1, 10, 100}; γ ∈ {0.001, 0.01, 0.1, scale}; ε ∈ {0.1, 0.5} (SVR)', 'balanced class weights'),
         ('Random forest', '500 trees; max_features ∈ {√p, 0.3}; min_samples_leaf ∈ {1, 3, 5}', 'balanced class weights; scale-free'),
         ('k-NN', 'k ∈ {3, 5, 7, 9, 11}; uniform or distance weights', 'no class weights'),
         ('PLS-DA / PLSR', '1–15 components', 'own scaling off (scale = False)')]
WHY = [('Why SFFS for each model', 'each model learns differently, so each gets its own small subset; a feature that becomes redundant can be dropped again', BLUE, LBLUE),
       ('Why GroupKFold(3) by plot', 'the 4 subplots and 10 dates of a plot are related; splitting whole plots (3 × 22 fit + 11 score) gives an honest inner score', BLUE, LBLUE),
       ('Why no scaler inside the folds', 'every feature is already a z-score from the training plots (Step D3); PLS scaling off; random forest is unaffected', GOLD, LGOLD)]
NOTE = 'Stability check for the best model of each task: SFFS repeated over 100 random GroupKFold(3) divisions; how often each feature is chosen.'
OUTPUT = '4 models × 15 sensor sets × 3 tasks = 180 tuned models, each with its own SFFS subset, refitted on 33 plots and tested once.'
REFS = ('Tian et al. (2021); Lv et al. (2023); Mustafa et al. (2023); Chen et al. (2023); Yuan et al. (2025); Abdulridha et al. (2023); '
        'Mandal et al. (2023); Roberts et al. (2017)')

LN = ''.join('<a:%s w="6350" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr val="BFBFBF"/></a:solidFill><a:prstDash val="solid"/></a:%s>' % (s, s)
             for s in ('lnL', 'lnR', 'lnT', 'lnB'))


def cell(t, col, fill, b=False, algn='l'):
    return ('<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:pPr marL="0" indent="0" algn="%s"><a:buNone/></a:pPr>%s<a:endParaRPr lang="en-US" sz="1300" dirty="0"/></a:p></a:txBody>'
            '<a:tcPr marL="64008" marR="64008" marT="27432" marB="27432" anchor="ctr">%s<a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:tcPr></a:tc>') % (algn, run(t, col, b, 1300), LN, fill)


def table(i, x, y, widths, rh, rows):
    grid = ''.join('<a:gridCol w="%d"/>' % w for w in widths)
    trs = []
    for r, row in enumerate(rows):
        if r == 0: cells = [cell(t, 'FFFFFF', NAVY, True, 'ctr') for t in row]
        else:
            fill = 'F5F7FB' if r % 2 else 'FFFFFF'
            cells = [cell(row[0], TXT, 'E6EBF3', True)] + [cell(t, TXT, fill) for t in row[1:]]
        trs.append('<a:tr h="%d">%s</a:tr>' % (rh, ''.join(cells)))
    return ('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="%d" name="Table %d"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            '<p:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            '<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>%s</a:tblGrid>%s</a:tbl></a:graphicData></a:graphic></p:graphicFrame>') % (
        i, i, x, y, sum(widths), rh * len(rows), grid, ''.join(trs))


def fix(xml):
    xml = strip_shapes(xml)
    xml = re.sub(r'<p:graphicFrame>.*?</p:graphicFrame>', '', xml, flags=re.S)
    new, nid = [], 100
    X0, W = 411480, 11365992
    g = emu(0.30); bw = (W - 4 * g) // 5; y1, h1 = emu(1.00), emu(0.92)
    for k, (t, b, col, fill) in enumerate(CHAIN):
        x = X0 + k * (bw + g)
        s, nid = box(nid, x, y1, bw, h1, t, b, col, fill, 7143); new.append(s)
        if k < 4: new.append(arrow(nid, x + bw + 27432, y1 + h1 // 2, g - 54864)); nid += 1
    w1, w3 = emu(2.60), emu(3.30)
    new.append(table(nid, X0, emu(2.10), [w1, W - w1 - w3, w3], emu(0.36), TABLE)); nid += 1
    g3 = emu(0.20); w3b = (W - 2 * g3) // 3
    for k, (t, b, col, fill) in enumerate(WHY):
        s, nid = box(nid, X0 + k * (w3b + g3), emu(4.08), w3b, emu(1.04), t, b, col, fill, 5000); new.append(s)
    new.append(text(nid, X0, emu(5.18), W, emu(0.46), [para([run(NOTE, GREY, False, 1300, True)], 1300)])); nid += 1
    s, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide34.xml', 'machine-learning models', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix34'))
