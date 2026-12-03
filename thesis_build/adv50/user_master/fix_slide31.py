"""Correct slide 31 (Objective 1 – physiological basis and the pre-symptomatic stage) of the user's master deck (v5 → v6), aligned
with v3 methodology Activities 1.7 (Steps 1.7.1–1.7.2) and 1.8 (Steps 1.8.0–1.8.3): the four physiology dates and sample size;
outlier screening, paired t-test of 12 pairs (Wilcoxon if not normal) and two-way ANOVA within the inoculated plots; correlation
with DI only on the three post-symptomatic dates (DI = 0 on 7 January); balance test on DAI −1; BACI cell for healthy plots
after = plot + date (not 'date effect' alone); the BACI contrast; ANCOVA with 95% CI and Benjamini–Hochberg; the rest of
Activity 1.8 (curves + t-test, pre-symptomatic selection, earliest feature); references moved to the bottom.
Usage: SCRATCH=<dir> python3 fix_slide31.py"""
import os
from slidekit import *
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v5.pptx')
OUT = os.path.join(H, 'White_rust_advisory_committee_2026-27_user_corrected_v6.pptx')
ONE = os.path.join(H, '..', '..', 'outputs', 'Slide31_physiology_presymptomatic_corrected.pptx')
TEAL, LTEAL, LPUR, DIV = '1D6B6B', 'E2F1F1', 'EFE7F6', 'C9D0DC'
NB = ' '

OUTPUT = 'why the features respond (physiology), and which features respond before symptoms and from which date (baseline-adjusted effect).'
REFS = ('Mishra et al. (2009); Tian et al. (2021); Calderón et al. (2013); Zarco-Tejada et al. (2018); Stewart-Oaten et al. (1986); '
        'Vickers and Altman (2001); Benjamini and Hochberg (1995)')


def p(runs, sz=1300, algn='l', before=0):
    return ('<a:p><a:pPr marL="0" indent="0" algn="%s"><a:spcBef><a:spcPts val="%d"/></a:spcBef><a:buNone/></a:pPr>%s'
            '<a:endParaRPr lang="en-US" sz="%d" dirty="0"/></a:p>') % (algn, before, ''.join(runs), sz)


def line(i, x, y, w, h, col, head=False, lw=19050):
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Line %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:prstDash val="solid"/>%s</a:ln></p:spPr></p:sp>'
            ) % (i, i, x, y, w, h, lw, col, '<a:tailEnd type="triangle"/>' if head else '')


def card(nid, x, y, w, h, fill, col, paras, anchor='ctr', adj=4615):
    xml = rect(nid, x, y, w, h, fill, col, adj) + text(nid + 1, x + 54864, y + 18288, w - 109728, h - 36576, paras, anchor)
    return xml, nid + 2


def fix(xml):
    xml = strip_shapes(xml)
    new, nid = [], 60
    LX, LW, RX, RW = emu(0.45), emu(6.0), emu(6.90), emu(5.98)
    # ---------------- left: physiological basis (Activity 1.7) ----------------
    new.append(text(nid, LX, emu(1.00), LW, emu(0.32), [p([run('Physiological basis – 10 plant parameters, 4 dates', NAVY, True, 1500)], 1500)])); nid += 1
    new.append(text(nid, LX, emu(1.32), LW, emu(0.32), [p([run('7 Jan (8 DAI, no symptoms), 18 Jan, 8 Feb, 1 Mar; 48 subplots per date', GREY, False, 1300, True)])], anchor='t')); nid += 1
    s, nid = card(nid, LX, emu(1.68), LW, emu(1.62), LTEAL, TEAL, [
        p([run('Effect of infection (Step 1.7.1)', TEAL, True, 1400)], 1400, 'ctr'),
        p([run('Outliers: ', TEAL, True), run('beyond median ± 3 SD; removed only if faulty', TXT)], before=300),
        p([run('Inoculated vs healthy: ', TEAL, True), run('paired t-test, R1–R3 mean vs the healthy plot of the same treatment, 12 pairs per date (Wilcoxon if not normal)', TXT)], before=300),
        p([run('Variety, sowing date: ', TEAL, True), run('two-way ANOVA, 36 inoculated plots, LSD 5%', TXT)], before=300)]); new.append(s)
    new.append(line(nid, LX + LW // 2, emu(3.32), 0, emu(0.16), GREYC, True)); nid += 1
    s, nid = card(nid, LX, emu(3.50), LW, emu(1.36), LTEAL, TEAL, [
        p([run('Link with DI and the features (Step 1.7.2)', TEAL, True, 1400)], 1400, 'ctr'),
        p([run('Pearson r of each parameter with the subplot DI (18 Jan, 8 Feb, 1 Mar; DI = 0 on 7 Jan) and with the DSF features of the same subplot and date', TXT)], before=300),
        p([run('e.g. red edge ↔ chlorophyll, thermal ↔ stomatal conductance', TXT, False, 1300, True)], before=300)]); new.append(s)
    new.append(text(nid, LX, emu(4.98), LW, emu(0.56), [p([run('Description only (all 48 plots): the parameters explain the features; they are not model inputs.', GREY, False, 1300, True)])], anchor='t')); nid += 1
    # divider
    new.append(line(nid, emu(6.67), emu(1.05), 0, emu(4.60), DIV, False, 12700)); nid += 1
    # ---------------- right: pre-symptomatic stage (Activity 1.8) ----------------
    new.append(text(nid, RX, emu(1.00), RW, emu(0.32), [p([run('Pre-symptomatic stage – 2, 5, 8 DAI (1, 4, 7 Jan)', PURPLE, True, 1500)], 1500)])); nid += 1
    new.append(text(nid, RX, emu(1.32), RW, emu(0.32), [p([run('healthy vs later-infected subplots; plot means of all 48 plots', GREY, False, 1300, True)])], anchor='t')); nid += 1
    s, nid = card(nid, RX, emu(1.68), RW, emu(0.38), LGREY, GREYC, [p([run('Balance on DAI −1 (29 Dec): ', GREYC, True), run('t-test + 90% CI, healthy vs inoculated', TXT)], algn='ctr')], adj=10909); new.append(s)
    cw, cg, lab = emu(2.26), emu(0.08), emu(1.30)
    c1, c2 = RX + lab + cg, RX + lab + cg + cw + cg
    for x, t, f in ((c1, 'before (DAI −1)', GREYC), (c2, 'after (2, 5, 8 DAI)', PURPLE)):
        new.append(rect(nid, x, emu(2.14), cw, emu(0.32), f, f, 7143, 12700))
        new.append(text(nid + 1, x, emu(2.14), cw, emu(0.32), [para([run(t, 'FFFFFF', True, 1400)], 1400)])); nid += 2
    for y, lbl, f, cells in ((emu(2.52), 'healthy', BLUE, ('plot level', 'plot + date')),
                             (emu(2.96), 'later-infected', RED, ('plot level', 'plot + date + infection'))):
        new.append(rect(nid, RX, y, lab, emu(0.38), f, f, 7143, 12700))
        new.append(text(nid + 1, RX, y, lab, emu(0.38), [para([run(lbl, 'FFFFFF', True, 1400)], 1400)])); nid += 2
        for x, c in zip((c1, c2), cells):
            new.append(rect(nid, x, y, cw, emu(0.38), LPUR, PURPLE, 7143, 12700))
            new.append(text(nid + 1, x, y, cw, emu(0.38), [para([run(c, TXT, False, 1400)], 1400)])); nid += 2
    new.append(text(nid, RX, emu(3.38), RW, emu(0.32), [p([run('infection = change of later-infected − change of healthy (BACI)', PURPLE, False, 1300, True)], algn='ctr')])); nid += 1
    s, nid = card(nid, RX, emu(3.76), RW, emu(0.98), 'FFFFFF', PURPLE, [
        p([run('ANCOVA on plot means (Step 1.8.0)', PURPLE, True, 1400)], 1400, 'ctr'),
        p([run('x(date) = β0 + β1·group + β2·x(DAI −1) + variety + sowing date + ε', TXT)], algn='ctr', before=200),
        p([run('β1 = infection effect (95% CI); Benjamini–Hochberg over features', TXT)], algn='ctr', before=200)]); new.append(s)
    s, nid = card(nid, RX, emu(4.86), RW, emu(0.68), LPUR, PURPLE, [
        p([run('Then: ', PURPLE, True), run('curves + t-test per date (1.8.1) → selection, binary label (1.8.2) → earliest date per feature and camera (1.8.3)', TXT)], algn='ctr')], adj=10909); new.append(s)
    s, nid = output_and_refs(nid, OUTPUT, REFS); new.append(s)
    return finish(xml, new)


build(SRC, OUT, ONE, 'slide31.xml', 'physiological basis and the pre-symptomatic stage', fix, os.path.join(os.environ.get('SCRATCH', '/tmp'), 'fix31'))
