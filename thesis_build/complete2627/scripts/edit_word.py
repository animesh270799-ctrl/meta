"""Apply the approved 8 Dec 2026 updates to the 2026-27 methodology Word file.

Runs on a fresh run-merged unpack in wedit/doc (document.xml) and the paragraph
index wedit/paras.pkl built from that same file. All edits are collected as
(start, end, replacement) on the ORIGINAL string and applied from the end.
"""
import pickle, re, sys
sys.path.insert(0, '/tmp/claude-0/-home-user-meta/c5704ca0-f1ca-5695-b9e0-a810fbe166a9/scratchpad/m2627')
from refs import R

BASE = '/tmp/claude-0/-home-user-meta/c5704ca0-f1ca-5695-b9e0-a810fbe166a9/scratchpad/m2627/wedit/'
W = BASE + 'doc/word/document.xml'
x = open(W, encoding='utf-8').read()
P = pickle.load(open(BASE + 'paras.pkl', 'rb'))
assert len(x) == P[-1][1] or x.find('</w:body>') > P[-1][1], 'paras.pkl does not match document.xml'


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def pxml(i):
    s, e, _ = P[i]
    return x[s:e]


# ---------- per-paragraph edit state ----------
NEW = {}      # i -> current xml of paragraph i
AFTER = {}    # i -> list of xml strings inserted after paragraph i
RAW = []      # (pos, xml) raw insertions at an offset of the original string
DEL = set()


def cur(i):
    return NEW.get(i, pxml(i))


def check(i, must):
    t = P[i][2]
    assert must in t, f'para {i}: expected {must!r} in {t[:120]!r}'


def set_text(xml, new):
    ts = re.findall(r'<w:t(?: xml:space="preserve")?>', xml)
    assert len(ts) == 1, f'{len(ts)} w:t in {xml[:200]}'
    return re.sub(r'<w:t(?: xml:space="preserve")?>.*?</w:t>',
                  lambda m: '<w:t xml:space="preserve">' + esc(new) + '</w:t>', xml, count=1, flags=re.S)


def settext(i, must, new):
    check(i, must)
    NEW[i] = set_text(cur(i), new)


def sub(i, old, new):
    xml = cur(i)
    o = esc(old)
    assert xml.count(o) == 1, f'para {i}: {xml.count(o)} x {old!r} in {P[i][2][:150]!r}'
    NEW[i] = xml.replace(o, esc(new))


def append(i, tail):
    xml = cur(i)
    m = list(re.finditer(r'</w:t>', xml))
    k = m[-1].start()
    NEW[i] = xml[:k] + esc(tail) + xml[k:]
    NEW[i] = NEW[i].replace('<w:t>', '<w:t xml:space="preserve">')


def add_after(i, texts, like=None):
    """Clone paragraph `like` (default i) for every text and insert after paragraph i."""
    src = pxml(like if like is not None else i)
    AFTER.setdefault(i, []).extend(set_text(src, t) for t in texts)


# ---------- generic builders (cloned from the document's own XML) ----------
BODY = pxml(6208)                     # body text paragraph
H3 = pxml(5552)                       # Heading 3
CAP = pxml(5277)                      # table caption (bold number + italic title)
GAP = pxml(5293)                      # empty paragraph after a table
REF_P = pxml(9255)                    # reference-list paragraph
BULLET = pxml(3778)                   # bullet line inside a card (not used for body)


def body(t, bold_lead=None):
    if bold_lead is None:
        return set_text(BODY, t)
    rp = re.search(r'<w:rPr>.*?</w:rPr>', BODY).group(0)
    rpb = rp.replace('<w:sz ', '<w:b/><w:bCs/><w:sz ', 1)
    xml = set_text(BODY, t)
    k = xml.find('<w:r>')
    lead = '<w:r>' + rpb + '<w:t xml:space="preserve">' + esc(bold_lead) + '</w:t></w:r>'
    return xml[:k] + lead + xml[k:]


def heading3(t):
    return set_text(H3, t)


def caption(num, title):
    xml = CAP.replace('Table 113. ', esc(num) + ' ')
    return xml.replace('Machine-learning models and tuning grids.', esc(title))


def ref_para(t):
    return set_text(REF_P, t)


# table cloned from Table 113 (header row + one data row as templates)
T113 = x[P[5277][1]:P[5293][0]]
assert T113.startswith('<w:tbl>') and T113.endswith('</w:tbl>')
_rows = re.findall(r'<w:tr>.*?</w:tr>', T113, flags=re.S)
HDR_CELL = re.findall(r'<w:tc>.*?</w:tc>', _rows[0], flags=re.S)[0]
DAT_CELL = re.findall(r'<w:tc>.*?</w:tc>', _rows[1], flags=re.S)[0]
TBLPR = re.search(r'<w:tblPr>.*?</w:tblPr>', T113, flags=re.S).group(0)


def cell(tpl, w, t):
    c = re.sub(r'<w:tcW w:w="\d+"', f'<w:tcW w:w="{w}"', tpl, count=1)
    c = c.replace('<w:keepNext w:val="true"/>', '<w:keepNext w:val="false"/>')
    return set_text(c, t)


def table(widths, header, rows):
    assert sum(widths) == 9638
    grid = '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths) + '</w:tblGrid>'
    out = ['<w:tbl>', TBLPR, grid,
           '<w:tr><w:trPr><w:tblHeader w:val="true"/><w:cantSplit w:val="true"/></w:trPr>' +
           ''.join(cell(HDR_CELL, w, h) for w, h in zip(widths, header)) + '</w:tr>']
    for r in rows:
        assert len(r) == len(widths)
        out.append('<w:tr><w:trPr><w:cantSplit w:val="true"/></w:trPr>' +
                   ''.join(cell(DAT_CELL, w, t) for w, t in zip(widths, r)) + '</w:tr>')
    out.append('</w:tbl>')
    return ''.join(out)


# =====================================================================
# 1. Grading key: Conn et al. (1990) -> Bisht et al. (2018)
# =====================================================================
settext(436, 'Conn et al. (1990)', 'Bisht et al. (2018)')
settext(437, 'disease assessment key (area diagrams)', 'disease assessment key for white rust (Albugo candida) of rapeseed-mustard, 0–9 scale')
sub(1139, '(area diagrams of Conn et al., 1990)', '(white-rust key of Bisht et al., 2018)')
settext(1140, 'Conn et al. (1990)', 'Bisht et al. (2018)')
settext(1284, 'Conn et al. (1990)', 'Bisht et al. (2018)')
settext(2130, 'Conn et al. (1990): Disease assessment key for Alternaria',
        '• Bisht et al. (2018): Disease assessment key for white rust (Albugo candida) of rapeseed-mustard: a 0–9 rating scale of the leaf area covered by pustules, developed from photographs of infected leaves for scoring from seedling to maturity.')
settext(2139, 'Conn et al. (1990): Area diagrams',
        '• Bisht et al. (2018): White-rust key for grading the leaves on the 0–9 scale; its grade limits (1–5, 6–10, 11–25, 26–50 and > 50%) are also the limits of the subplot DI classes.')
sub(2148, 'using the area diagrams of Conn et al. (1990)', 'using the white-rust disease assessment key of Bisht et al. (2018)')
sub(2163, '(area diagrams of Conn et al., 1990)', '(white-rust key of Bisht et al., 2018)')
sub(2165, 'Conn et al. (1990)', 'Bisht et al. (2018)')
settext(7009, 'Conn et al. (1990): Disease assessment key (area diagrams)',
        '• Bisht et al. (2018): Disease assessment key for white rust of rapeseed-mustard (0–9 scale); leaf limits 1–5, 6–10, 11–25, 26–50 and > 50%.')
sub(7013, 'Conn et al. (1990)', 'Bisht et al. (2018)')
sub(7016, 'the key used with Conn et al., 1990', 'the white-rust key of Bisht et al., 2018')
sub(7025, 'Conn et al. (1990)', 'Bisht et al. (2018)')
settext(7498, 'Conn et al. (1990): Disease assessment key with area diagrams',
        '• Bisht et al. (2018): Disease assessment key for white rust of rapeseed-mustard: 0–9 scale of the leaf area covered by pustules, developed from photographs of infected leaves.')
sub(7504, 'Conn et al. (1990)', 'Bisht et al. (2018)')
sub(7509, 'area diagrams of Conn et al., 1990', 'white-rust key of Bisht et al., 2018')
sub(7520, 'Conn et al. (1990)', 'Bisht et al. (2018)')
sub(8456, 'Conn et al. (1990), ', '')
for i in (8501, 9150, 9177):
    settext(i, '✓ Conn et al. (1990)', '○ Bisht et al. (2018)')
check(9285, 'Conn, K.L., Tewari')
DEL.add(9285)

# =====================================================================
# 2. Table 10 – two update rows (8 Dec 2026)
# =====================================================================
sub(1104, '(first six rows)', '(first eight rows)')
rs = x.rfind('<w:tr>', 0, P[1109][0])
re_ = x.find('</w:tr>', P[1112][1]) + len('</w:tr>')
row_tpl = x[rs:re_]
assert row_tpl.count('<w:p>') == 4


def table10_row(cells):
    ps = re.findall(r'<w:p>.*?</w:p>', row_tpl, flags=re.S)
    out = row_tpl
    for p, t in zip(ps, cells):
        out = out.replace(p, set_text(p, t), 1)
    return out


pos10 = x.find('</w:tr>', P[1132][1]) + len('</w:tr>')
RAW.append((pos10, table10_row([
    'Update 8 Dec 2026 – unequal classes and choice of the best model',
    'balanced class weights (k-NN and PLS-DA none); SFFS and grid search by macro-F1 / negative RMSE; best epoch by validation OA; no rule for the best model of a task; metrics without MCC, AMAE or baseline; leaf Task C',
    'class weights w_c = N / (K · n_c) (SVM, RF, networks) and random oversampling of the training part of each fold (k-NN, PLS-DA), scoring folds and test plots real (Step D4); SFFS and grid search by pooled out-of-fold macro-F1 / R² (Objective 3: AUC); best epoch by validation macro-F1 (deviation from Ma et al., 2026); comparison networks get a 32 × 32 input; best model per task fixed by the inner score before the test (Step 2.8 and the box after it); MCC, AMAE, majority-class baseline, class counts, cluster bootstrap (Step 2.7); F1 of each class by date (Step 2.10); TreeSHAP; leaf lane Tasks A and B only',
    'Nguyen et al. (2023); Batista et al. (2004); Cuenca-Romero et al. (2024); Forman and Scholz (2010); Fawcett (2006); Sokolova and Lapalme (2009); He et al. (2016); Cawley and Talbot (2010); Varma and Simon (2006); Chicco and Jurman (2020); Gorodkin (2004); Baccianella et al. (2009); Field and Welsh (2007); Tomaszewski et al. (2023); Lundberg et al. (2020)'])
    + table10_row([
    'Update 8 Dec 2026 – grading key',
    'area diagrams of an Alternaria blackspot key (rapeseed-mustard)',
    'white-rust disease assessment key of Bisht et al. (2018); grade limits and DI classes unchanged',
    'Bisht et al. (2018)'])))

# =====================================================================
# 3. Validation-design table (Step D-section)
# =====================================================================
append(3902, '; score = pooled out-of-fold predictions of the 3 folds; this inner score also fixes the best model of each task before the test (2.8)')
append(3904, '; Forman and Scholz (2010); Cawley and Talbot (2010)')
settext(3915, 'number of epochs; network kept', 'best epoch (validation macro-F1, or RMSE for Task C); network kept')
append(3916, '; Sokolova and Lapalme (2009)')
append(3928, '; Field and Welsh (2007)')

# =====================================================================
# 4. Step D4 – class balance
# =====================================================================
settext(3770, 'Classifiers use balanced class weights',
        'Unequal classes (Tasks A, B): SVM and random forest use class weights w_c = N / (K · n_c); k-NN and PLS-DA, which cannot take class weights, get random oversampling of the training part of each fold; the networks use class-weighted cross-entropy with label smoothing 0.01. Scoring folds, validation plots and test plots are never weighted or copied.')
settext(3772, 'Healthy and severe classes have unequal numbers',
        'Healthy and severe classes have unequal numbers of samples; without weights or oversampling the models favour the largest class and miss the rare classes.')
add_after(3779, [
    '• Nguyen et al. (2023): Wheat yellow rust (healthy, mild, severe), UAV multispectral; class weights were computed to offset the unequal numbers of samples in each class, and F1 was reported because of the imbalance.',
    '• Cuenca-Romero et al. (2024): Wheat yellow and brown rust; unbalanced classes balanced with SMOTE applied either to the whole data set or to the training set only; with the training-set-only option the testing and second validation sets consisted exclusively of real data.',
    '• Batista et al. (2004): Method support; ten balancing methods compared on 13 data sets; random oversampling performed as well as the more complex oversampling methods.'], like=3778)
add_after(3782, [
    '• Nguyen et al. (2023): Class weights for SVM, random forest and the networks.',
    '• Cuenca-Romero et al. (2024): Balancing only inside the training part; scoring folds and test plots stay real.',
    '• Batista et al. (2004): Random oversampling for k-NN and PLS-DA (copies of real feature vectors; no synthetic samples).'], like=3781)
settext(3784, '(1) class_weight = balanced',
        '(1) SVM and random forest: class weights w_c = N / (K · n_c) (class_weight = balanced), with N = training subplot-dates, K = number of classes and n_c = subplot-dates of class c, computed on the training part of each fold.')
settext(3785, '(2) Networks: class-weighted cross-entropy',
        '(2) k-NN and PLS-DA: random oversampling of the smaller classes in the training part of each fold (copies until every class is as large as the largest), after the z-score of Step D3.')
add_after(3785, [
    '(3) Networks: class-weighted cross-entropy with label smoothing 0.01; weights from the 22 fitting plots.',
    '(4) Never weighted or copied: the scoring fold, the 11 validation plots and the test plots; macro-F1, balanced accuracy and MCC judge every class equally (Step 2.7).'])
settext(3787, '☐ Class counts of the training plots tabulated',
        '☐ Class counts of the training plots tabulated (Step A5); no weighted or copied sample in a scoring fold, the validation plots or the test plots.')
settext(3791, 'Why balanced class weights?',
        'Why class weights for some models and oversampling for others? → SVM, random forest and the networks accept class weights; k-NN and PLS-DA do not, so their training part is randomly oversampled (Batista et al., 2004). Only training data are balanced; the scoring folds and test plots stay real (Cuenca-Romero et al., 2024), and macro-F1 and balanced accuracy then judge all classes equally.')
append(3793, '; Nguyen et al. (2023); Cuenca-Romero et al. (2024); Batista et al. (2004)')

# =====================================================================
# 5. Step 1.2.2 and L5.2 – TreeSHAP
# =====================================================================
sub(4158, 'mean |SHAP| per band (TreeSHAP)', 'mean |SHAP| per band (TreeSHAP; Lundberg et al., 2020)')
append(4169, '; Lundberg et al. (2020)')
sub(6439, '(2) Random forest SHAP ranking (top 40%)', '(2) Random forest SHAP ranking (TreeSHAP; Lundberg et al., 2020; top 40%)')
append(6447, '; Lundberg et al. (2020)')

# =====================================================================
# 6. Step 2.3 – SFFS score
# =====================================================================
add_after(5220, ['• Forman and Scholz (2010): Method support; averaging F1 over cross-validation folds is biased when folds are small or classes unequal; F1 computed once on the pooled fold predictions is recommended.'], like=5219)
add_after(5225, ['• Forman and Scholz (2010): SFFS score = macro-F1 (or R²) of the pooled out-of-fold predictions.'], like=5224)
sub(5227, 'Criterion: macro-F1 (Tasks A, B) or negative RMSE (Task C); folds of Step D2.',
    'Criterion: macro-F1 (Tasks A, B) or R² (Task C) of the pooled out-of-fold predictions of the 3 folds – every training subplot-date is predicted once by a model that did not see its plot, and one score is computed from the pooled predictions, not the mean of three fold scores (Forman and Scholz, 2010); on pooled predictions the highest R² and the lowest RMSE give the same choice. Folds of Step D2; class weights or oversampling of Step D4 inside the training part of each fold.')
append(5237, '; Forman and Scholz (2010)')

# =====================================================================
# 7. Step 2.4 – grid search, inner score, Table 113
# =====================================================================
settext(5244, 'SVM/SVR, random forest, k-NN and PLS-DA/PLSR are tuned by grid search',
        'SVM/SVR, random forest, k-NN and PLS-DA/PLSR are tuned by grid search with the same inner folds and the pooled out-of-fold score of Step 2.3, refitted on all 33 training plots and used once on the test plots; class weights (SVM, random forest) or random oversampling (k-NN, PLS-DA) handle the unequal classes (Step D4).')
settext(5265, '(2) Grid search on the SFFS subset',
        '(2) Grid search on the SFFS subset (GroupKFold(3)); score = pooled out-of-fold macro-F1 (A, B) or R² (C); for Tasks A and B class weights w_c = N / (K · n_c) for SVM and random forest, and random oversampling of the training part of each fold for k-NN and PLS-DA (Step D4).')
settext(5266, '(3) Refit the best setting on all training samples.',
        '(3) Refit the best setting on all training samples (same weights or oversampling, from all 33 training plots); the pooled out-of-fold score of the best setting is the inner score of the model, used in Step 2.8 to fix the best model before the test.')
append(5275, '; Forman and Scholz (2010); Batista et al. (2004); Nguyen et al. (2023)')
append(5282, '; class weights w_c = N / (K · n_c) (A, B)')
append(5283, '; Nguyen et al. (2023) (class weights)')
append(5285, '; the same class weights (A, B)')
append(5288, '; random oversampling of the training part (A, B)')
append(5289, '; Batista et al. (2004) (oversampling)')
append(5291, '; random oversampling as k-NN (A, B)')

# =====================================================================
# 8. Step 2.5 – best epoch
# =====================================================================
sub(5322, 'early stopping on the 11 validation plots; best epoch kept.',
    'early stopping on the 11 validation plots; best epoch = highest validation macro-F1 (Tasks A, B) or lowest validation RMSE (Task C) (Step 2.6); class-weighted cross-entropy for Tasks A and B (Step D4).')
settext(5324, '☐ Learning curves saved; best epoch recorded.', '☐ Learning curves saved; best epoch (validation macro-F1 or RMSE) recorded.')
append(5330, '; Sokolova and Lapalme (2009)')

# =====================================================================
# 9. Step 2.6 – best epoch rule, 32 x 32 input, Table 117
# =====================================================================
sub(5384, 'with identical settings.', 'with identical settings; the three comparison networks get the pseudo-image enlarged to 32 × 32 (nearest neighbour).')
add_after(5394, [
    '• Sokolova and Lapalme (2009): Method support; systematic analysis of 24 performance measures for binary, multi-class, multi-labelled and hierarchical classification, including how macro-averaging (every class counts equally) differs from micro-averaging and accuracy.',
    '• He et al. (2016): Method support; ResNet reduces its input 32 times (five stride-2 steps) and was designed for 224 × 224 images.'], like=5393)
settext(5398, '• Ma et al. (2026): Same networks, settings, model selection',
        '• Ma et al. (2026): Same networks, settings, configurations and ablation; validation on whole plots (Step D2); best epoch by validation macro-F1 instead of OA (deviation, see (3)).')
add_after(5398, [
    '• Sokolova and Lapalme (2009): Best epoch by validation macro-F1 because the classes are unequal.',
    '• He et al. (2016): The comparison networks get a 32 × 32 input, so the image does not vanish after five stride-2 steps.'], like=5397)
append(5400, ' For EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto the k × k image is enlarged to 32 × 32 by nearest-neighbour copying (each cell becomes a block of equal values; no new values are made), because these networks reduce the image 32 times; DT-EDNet uses the k × k image directly.')
sub(5402, 'keep the model with the highest validation OA.',
    'keep the epoch with the highest validation macro-F1 (Tasks A, B) – a deviation from Ma et al. (2026), who kept the highest validation OA with classes of equal size; with unequal classes OA rewards predicting the largest class (Sokolova and Lapalme, 2009); class-weighted cross-entropy (Step D4).')
append(5412, '; Sokolova and Lapalme (2009); He et al. (2016)')
settext(5420, 'k × k pseudo-image of the selected features', 'k × k pseudo-image of the selected features (enlarged to 32 × 32, nearest neighbour, for the three comparison networks)')
check(5433, 'Model selection')
check(5434, 'highest validation OA')
settext(5435, 'same', 'highest validation macro-F1 (unequal classes; Sokolova and Lapalme, 2009)')

# =====================================================================
# 10. Step 2.7 – metrics
# =====================================================================
add_after(5461, [
    '• Chicco and Jurman (2020); Gorodkin (2004): MCC is high only when all four cells of the confusion matrix are good, while accuracy and F1 can be inflated by unequal classes; R_K is its multiclass form.',
    '• Baccianella et al. (2009): Macro-averaged mean absolute error (AMAE) for ordered classes: the MAE of each class, then the mean over the classes, so small classes count equally.',
    '• Field and Welsh (2007): Bootstrap of clustered data: resampling whole clusters keeps the correlation inside a cluster in every resample.'], like=5460)
add_after(5470, [
    '• Chicco and Jurman (2020); Gorodkin (2004): MCC for Task A and R_K for Task B.',
    '• Baccianella et al. (2009): AMAE for the ordered DI classes of Task B.',
    '• Field and Welsh (2007): Whole test plots resampled for the 95% intervals.'], like=5469)
sub(5472, 'macro-averaged recall and F1; Task A also',
    'macro-averaged recall and F1, the Matthews correlation coefficient (MCC; its multiclass form R_K for Task B) and the number of subplot-dates of each class (training and test); Task A also')
sub(5473, ') and quadratic weighted kappa, because', '), quadratic weighted kappa and the macro-averaged mean absolute error (AMAE, in classes), because')
append(5475, '; MCC = (TP·TN − FP·FN) / √[(TP + FP)(TP + FN)(TN + FP)(TN + FN)] (Chicco and Jurman, 2020) and R_K from the K × K confusion matrix (Gorodkin, 2004); AMAE = mean over the K observed classes of the mean |predicted − observed| class step (Baccianella et al., 2009).')
add_after(5477, [
    '(7) Majority-class baseline: every metric also for a "model" that always predicts the largest class of the training plots (Task C: the training-mean DI, R² ≈ 0); it can have a high OA but MCC = 0, so it shows the real gain of each model.',
    '(8) 95% intervals: 2000 bootstrap resamples of whole test plots (cluster bootstrap; the 40 subplot-dates of a plot stay together; Field and Welsh, 2007).'])
settext(5479, '☐ One metric row per model × sensor set × task.', '☐ One metric row per model × sensor set × task, beside the majority-class baseline and the class counts.')
append(5485, '; Chicco and Jurman (2020); Gorodkin (2004); Baccianella et al. (2009); Field and Welsh (2007)')

# =====================================================================
# 11. Step 2.8 – best model before the test, TreeSHAP
# =====================================================================
settext(5520, 'Sensor sets and models are ranked by the main metric',
        'The best model of each task is fixed before the test by its inner score on the training plots; all sensor sets and models are then ranked by the main test metric; the fusion gain is the difference between a fused set and its best single camera; networks are compared on the HS configurations; DT-EDNet modules are ablated; SHAP shows the features used by the best models.')
settext(5529, '• Ma et al. (2026): Rice blast; network comparison',
        '• Ma et al. (2026): Rice blast; "the model achieving the highest validation OA was selected as the final model" before testing; network comparison on feature configurations, DT-EDNet module ablation and SHAP analysis of features.')
add_after(5531, [
    '• Anderegg et al. (2019): Septoria tritici blotch of wheat; "the simplest model with a performance within one standard error of the absolute best model was chosen as the final model" (repeated cross-validation), then tested on 360 independent plots.',
    '• Cawley and Talbot (2010); Varma and Simon (2006): Method support; choosing a model with the same data that report its performance gives a too-optimistic estimate; cross-validation used for selection must not also report the error.',
    '• Lundberg et al. (2020): TreeSHAP: exact SHAP values for tree ensembles.'], like=5530)
settext(5534, '• Ma et al. (2026): Same comparison, ablation and SHAP.',
        '• Ma et al. (2026): Final model fixed on validation data before the test; same comparison, ablation and SHAP.')
add_after(5536, [
    '• Anderegg et al. (2019): Final model fixed before testing on independent plots.',
    '• Cawley and Talbot (2010); Varma and Simon (2006): Inner folds choose; the test plots only report.',
    '• Lundberg et al. (2020): TreeSHAP when the best ML model is a random forest.'], like=5535)
settext(5538, '(1) Rank all model × sensor-set results per task.',
        '(1) Best model of each task = highest inner score on the 33 training plots (pooled out-of-fold macro-F1 or R² of Steps 2.3–2.4; networks: best validation score on the 11 validation plots), written down before the test plots are opened.')
add_after(5538, ['(2) Rank all model × sensor-set test results per task, with 95% intervals; if a model that was not chosen scores higher on the test, both are reported and their intervals compared, with no switch after the test (2025-26 leaf Task B: random forest 0.393 vs the chosen ResNet18 0.334, intervals overlapping).'])
sub(5539, '(2) Fusion gain', '(3) Fusion gain')
sub(5540, '(3) Drop-one-camera', '(4) Drop-one-camera')
sub(5541, '(4) Network comparison', '(5) Network comparison')
settext(5542, '(5) SHAP of the best ML model of each task.',
        '(6) SHAP of the best ML model of each task (TreeSHAP when it is a random forest; Lundberg et al., 2020).')
add_after(5542, ['(7) How the disease papers chose their final model: box after this step (Tables 120a–120c).'])
settext(5544, '☐ Ranking table, fusion-gain table',
        '☐ Chosen model of each task (inner score) recorded before the test; ranking table, fusion-gain table, ablation table, SHAP plots.')
add_after(5548, ['Why choose the best model before the test? → With hundreds of models, the highest test score is partly luck; picking it afterwards overstates accuracy (Cawley and Talbot, 2010). The chosen model\'s test score is an honest estimate.'])
append(5550, '; Anderegg et al. (2019); Cawley and Talbot (2010); Varma and Simon (2006); Lundberg et al. (2020)')

# =====================================================================
# 12. Box after Step 2.8 – disease papers and their stand (user's request)
# =====================================================================
BOX = []
BOX.append(heading3('Box after Step 2.8 – How disease papers chose their final model: on training or validation data, or by the test score'))
BOX.append(body('Rule of Step 2.8: the settings, the features and the best model of each task are chosen on the 33 training plots only (GroupKFold(3) by plot; networks: 22 fitting + 11 validation plots); every model is then tested once on the 15 test plots and reported with 95% intervals; the headline result is the test score of the chosen model. With hundreds of models the highest test score is partly luck, so picking it afterwards overstates accuracy (Cawley and Talbot, 2010). This box compares the rule with the disease papers. All claims were checked in the full texts of the uploaded PDFs, except Roberts et al. (2017), Cawley and Talbot (2010), Varma and Simon (2006) and the details of Feng et al. (2022) and Lv et al. (2023).'))
BOX.append(body('', bold_lead='(a) Disease papers that chose on training or validation data before testing'))
BOX.append(caption('Table 120a.', 'Disease papers that chose on training or validation data before testing.'))
BOX.append(table([1450, 1900, 3688, 2600],
    ['Paper', 'Disease, sensor', 'Chosen on training/validation data only', 'How they tested'],
    [['Ma et al. (2026)', 'Rice blast, UAV hyperspectral',
      'Split the 2023 data 7:3 and took 10% of the training data as validation. Optimal wavelength subset fixed by validation performance. "The model achieving the highest validation OA was selected as the final model."',
      'That final model was tested on the 2023 test set and on an independent 2024 site (Dandong, natural infection)'],
     ['Anderegg et al. (2019)', 'Wheat Septoria tritici blotch, field canopy hyperspectral over time',
      'Hyperparameters tuned by 10× repeated 10-fold cross-validation. "The simplest model with a performance within one standard error of the absolute best model was chosen as the final model."',
      'Did not rely on cross-validation alone: tested on 360 independent plots of 330 varieties (GABI panel)'],
     ['Zhang et al. (2022)', 'Rice leaf blast severity (5 levels, unequal counts), leaf hyperspectral imaging',
      'Split 7:3. SVM C and γ tuned by five-fold grid search. "The best penalty parameters were determined on the basis of the highest cross-validation accuracy of the training set."',
      'Testing set only, with accuracy and micro- and macro-F1'],
     ['Nguyen et al. (2023)', 'Wheat yellow rust (healthy, mild, severe), UAV multispectral',
      'Split 60 : 20 : 20 into training, validation and test. Grid search with inner cross-validation, plus class weights for imbalance',
      'Held-out test set as the basis for comparison; F1 used because of imbalance'],
     ['Poblete et al. (2023)', 'Vascular pathogens (e.g. Xylella fastidiosa) in tree crops, airborne hyperspectral and satellite',
      'SVM hyperparameters optimised by Bayesian optimisation inside 10-fold cross-validation on the training data, with class-balance techniques',
      '30% test, split repeated 50 times'],
     ['Cross et al. (2024)', 'Wheat stripe rust, leaf and canopy hyperspectral',
      'Number of PCA components chosen by AICc on 20% validation holdouts (60 repeats), described as "parsimonious model selection". RF hyperparameters tuned by internal 5-fold cross-validation',
      'Final models retrained and evaluated on 20% holdouts (200 repeats)']]))
BOX.append(GAP)
BOX.append(body('', bold_lead='What these papers did, in short'))
BOX.append(body('• They tuned settings, chose wavelengths and chose the final model or epoch only on training or validation data.'))
BOX.append(body('• They used the test data once, at the end.'))
BOX.append(body('• Ma et al. (2026) and Anderegg et al. (2019) chose the final model this way, before testing.'))
BOX.append(body('', bold_lead='(b) What the papers did not do'))
BOX.append(body('Most of these papers chose settings inside the training data, but then compared different algorithms (SVM vs RF vs CNN) on the test set. Nguyen et al. (2023), for example, state that the test set "laid a basis for model comparison across algorithms".'))
BOX.append(body('The stricter step is also choosing the winning model before the test. That comes from methods papers, not disease papers:'))
BOX.append(body('• Cawley and Talbot (2010) showed that choosing on the same data used to report performance gives a biased, too-optimistic result.'))
BOX.append(body('• Varma and Simon (2006) showed that cross-validation used for model selection gives a biased error estimate unless it is nested.'))
BOX.append(body('So this design follows the disease papers (tune inside the training plots, test once) and adds one stricter rule (choose the winner before the test).'))
BOX.append(body('', bold_lead='(c) How it appears on slide 38 (Ranking and best model box)'))
BOX.append(body('Best model per task: highest inner score on the 33 training plots (pooled out-of-fold macro-F1 or R²; networks: 11 validation plots), chosen before the test (Cawley and Talbot, 2010; Ma et al., 2026; Anderegg et al., 2019).'))
BOX.append(body('Test: every model tested once and reported with 95% intervals. If a non-chosen model scores higher, both are reported and their intervals compared, with no switch after the test. Overlapping intervals mean "no clear difference". This is how Task B was handled in the 2025-26 leaf analysis (RF 0.393 vs the chosen ResNet18 0.334, intervals overlapping).'))
BOX.append(body('', bold_lead='(d) Three groups of disease papers (about 20 uploaded papers checked)'))
BOX.append(caption('Table 120b.', 'Group A: final model or setting fixed before the test (by cross-validation or validation).'))
BOX.append(table([1900, 2000, 5738],
    ['Paper', 'Disease', 'What they fixed, and how (quoted from the PDF)'],
    [['Anderegg et al. (2019)', 'Septoria tritici blotch, wheat', 'Used repeated cross-validation inside the training data, then: "The simplest model with a performance within one standard error of the absolute best model was chosen as the final model." That model was then tested on a separate panel of plots.'],
     ['Ma et al. (2026)', 'Rice blast', '"The model achieving the highest validation OA was selected as the final model." Early stopping with patience 60, the same as ours. Then the test set and a separate 2024 site.'],
     ['Zhang et al. (2022)', 'Rice leaf blast', '"The best penalty parameters were determined on the basis of the highest cross-validation accuracy of the training set." The 7:3 test set came after.'],
     ['Poblete et al. (2023)', 'Vascular pathogens of tree crops', 'Hyperparameters set by Bayesian optimisation inside 10-fold cross-validation during training.'],
     ['Cross et al. (2024)', 'Wheat stripe rust', 'Number of PCA components chosen by the lowest AICc on 20% validation holdouts (60 repeats).'],
     ['Liu et al. (2026b)', 'Peach shot hole', '"The model weights corresponding to the highest validation accuracy over the 300 epochs were restored for evaluation."']]))
BOX.append(GAP)
BOX.append(caption('Table 120c.', 'Group B: best model named from the test score.'))
BOX.append(table([1900, 2000, 5738],
    ['Paper', 'Disease', 'Evidence'],
    [['Nguyen et al. (2023)', 'Wheat yellow rust, UAV', 'Split 60/20/20. "The model performance on the holdout test set laid a basis for model comparison across algorithms and datasets."'],
     ['Feng et al. (2020)', 'Rice leaf diseases', '"LR obtained the best performance, with the accuracy of 96.88% for the test set"; "CNN using PCA-HSI-MIR obtained the highest accuracy for the test set (90.38%)."'],
     ['Abdulridha et al. (2023)', 'Wheat stem rust', '70/30 split, 10 runs. "The RFC method achieved the highest overall classification accuracy (85%)… Since the RFC achieved the highest classification rate, feature selection from RFC was used." Even the band selection followed the test-based winner.'],
     ['Cuenca-Romero et al. (2024)', 'Wheat yellow and brown rust', '"The models were fine-tuned using the validation dataset." Then on the test set: "RF was the best model for yellow rust… The SVM model performed better for brown rust."'],
     ['Zhu et al. (2017)', 'Tobacco TMV, pre-symptomatic', 'Wavebands chosen by the lowest RMSEV on the validation set, but the classifiers were compared by "classification accuracies of the prediction set."'],
     ['Zhang et al. (2024)', 'Tomato bacterial leaf spot', 'Hyperparameters by grid search, then "Among the seven models tested, the LDA models had the best performance" (testing accuracy).']]))
BOX.append(GAP)
BOX.append(body('Several papers are in both tables. Zhang et al. (2022) compared SVM vs PNN on the test set, Ma et al. (2026) compared its network with other networks on the test set, and Liu et al. (2026b) report "the best spectrum-level test accuracy was obtained with SISS + LR". The usual pattern is: settings tuned inside the training data, winner crowned on the test.', bold_lead='Mixed papers. '))
BOX.append(body('', bold_lead='Group C: no separate test (chosen and reported on the same cross-validation or validation)'))
BOX.append(body('• Tian et al. (2021), rice leaf blast: 4-fold cross-validation × 100; the OA reported comes from that same cross-validation.'))
BOX.append(body('• Yuan et al. (2025), rice diseases: 5-fold cross-validation. "The average values of these metrics across the 5 folds… were used as the comprehensive evaluation criteria."'))
BOX.append(body('• Liu et al. (2024), wheat powdery mildew DI: features chosen by 10-fold cross-validation × 500, best combination judged on the 3:1 validation set, with no third set.'))
BOX.append(body('• Feng et al. (2022) and Lv et al. (2023) follow the same pattern.'))
BOX.append(body('None of these papers uses GroupKFold or leave-one-plot-out. The closest are Anderegg et al. (2019) (a separate panel of plots), Ma et al. (2026) (a separate site) and Deng et al. (2024), who split UAV image tiles so that training, validation and test do not overlap, "avoiding label leakage issues". The split by plot of this study rests on Roberts et al. (2017), not on a disease paper.', bold_lead='Grouped cross-validation. '))
BOX.append(body('In the 2025-26 leaf analysis, Task A: DNN-F1 was chosen by its inner score (0.909) and its test score reported once (0.830); picking by the test would have taken ResNet18 and reported 0.865, which lies inside the 95% interval of DNN-F1 (0.726–0.888).', bold_lead='Example from our own data. '))
BOX.append(body('', bold_lead='References of this box'))
for k in ['Abdulridha2023', 'Anderegg2019', 'Cawley2010', 'Cross2024', 'Cuenca2024', 'Deng2024', 'Feng2020', 'Feng2022',
          'LiuB2026', 'LiuY2024', 'Lv2023', 'Ma2026', 'Nguyen2023', 'Poblete2023', 'Roberts2017', 'Tian2021', 'Varma2006',
          'Yuan2025', 'ZhangG2022', 'ZhangX2024', 'Zhu2017']:
    t = R[k]
    if k == 'LiuB2026':
        t = t.replace('(2026).', '(2026b).')
    BOX.append(ref_para(t))
BOX.append(GAP)
AFTER.setdefault(5551, []).extend(BOX)

# =====================================================================
# 13. Step 2.10 – F1 by date
# =====================================================================
add_after(5640, ['• Tomaszewski et al. (2023): Tomato diseases from temporally aggregated hyperspectral measurements; classification quality reported for each day after inoculation, low in the first days and rising as symptoms developed.'], like=5639)
add_after(5644, ['• Tomaszewski et al. (2023): F1 of each class by date and the first day it reaches 0.8.'], like=5643)
settext(5646, '(1) Macro-F1 and R² by variety',
        '(1) Macro-F1 and R² by variety, sowing date, stage and date (test plots); F1 of each class on each date with a linear trend over days, and the first DAI on which F1 reaches 0.8 (Tomaszewski et al., 2023).')
append(5655, '; Tomaszewski et al. (2023)')

# =====================================================================
# 14. Step 3.4 – pre-symptomatic models
# =====================================================================
sub(5849, '(each with SFFS, binary task, balanced class weights)',
    '(each with SFFS, binary task; class weights for SVM and random forest, random oversampling of the training part of each fold for k-NN and PLS-DA)')
settext(5865, '(1) GroupKFold(3) tuning by plot',
        '(1) GroupKFold(3) tuning by plot (the 4 subplots of a plot stay together); SFFS and grid search scored by the AUC of the pooled out-of-fold predictions (AUC does not depend on the class sizes; Fawcett, 2006).')
add_after(5865, ['(2) Unequal classes: about 32 healthy vs up to 100 latent infected training subplots per date; class weights w_c = N / (K · n_c) for SVM and random forest (Nguyen et al., 2023), random oversampling of the training part of each fold for k-NN and PLS-DA (Batista et al., 2004); scoring folds and test plots stay real.'])
sub(5866, '(2) Two input versions', '(3) Two input versions')
settext(5867, '(3) Predict the 180 test samples once.',
        '(4) The best model is fixed by the inner AUC before the test (Step 2.8; Cawley and Talbot, 2010); predict the 180 test samples once.')
append(5875, '; Fawcett (2006); Batista et al. (2004); Cawley and Talbot (2010)')

# =====================================================================
# 15. Part L – leaf lane: Tasks A and B only, same rules as the UAV models
# =====================================================================
sub(6208, 'the same three tasks at leaf level',
    'Tasks A and B at leaf level (leaf grade 0 vs > 0 and leaf grade class; no regression of the leaf grade, as in the 2025-26 leaf analysis)')
sub(6490, 'ReliefF (Tasks A, B) and RReliefF (Task C) with k = 10', 'ReliefF (Tasks A, B) with k = 10')
sub(6513, '(2) ReliefF / RReliefF on the scaled table', '(2) ReliefF on the scaled table')
settext(6515, '☐ Leaf VI of Tasks A, B and C.', '☐ Leaf VI of Tasks A and B.')
settext(6542, '☐ Leaf DSF of Tasks A, B, C.', '☐ Leaf DSF of Tasks A and B.')
settext(6952, '☐ Overlap table for Tasks A, B and C.', '☐ Overlap table for Tasks A and B (leaf features exist for Tasks A and B only).')
settext(6616, 'The leaf DSF of L5.5',
        'The leaf DSF of L5.5 (selected on the training leaves) is the input; SVM, random forest, k-NN and PLS-DA (SFFS + grid search, GroupKFold(3)), DNN-F1 and the four pseudo-image networks (settings of Step 2.6) are trained for Tasks A and B.')
append(6635, '; class weights (SVM, random forest) or random oversampling of the training leaves of each fold (k-NN, PLS-DA) and the pooled out-of-fold macro-F1, as in Steps D4 and 2.3.')
settext(6636, '(3) Networks: fit on 22 plots',
        '(3) Networks: fit on 22 plots, early stopping on 11 validation plots, best epoch = highest validation macro-F1 (Step 2.6); class-weighted cross-entropy; the comparison networks get the 32 × 32 input of Step 2.6.')
settext(6637, '(4) Predict the test leaves once.', '(4) Best model of each task fixed by the inner score before the test (Step 2.8); predict the test leaves once.')
append(6645, '; Batista et al. (2004); Cawley and Talbot (2010)')
settext(6652, 'Metrics on the 1800 post-symptomatic test leaves',
        'Metrics on the 1800 post-symptomatic test leaves: OA, balanced accuracy, kappa, macro-F1, MCC, per-class F1 and class counts; sensitivity, specificity, AUC (Task A); within-one accuracy, quadratic weighted kappa and AMAE (Task B); each beside the majority-class baseline.')
settext(6662, '• Mandal et al. (2023): Rice blast; R², RMSE and RPD.',
        '• Chicco and Jurman (2020); Baccianella et al. (2009): MCC is high only when all four cells of the confusion matrix are good; AMAE averages the error of each ordered class, so small classes count equally.')
settext(6667, '• Mandal et al. (2023): Regression metrics.', '• Chicco and Jurman (2020); Baccianella et al. (2009): MCC (Tasks A, B) and AMAE (Task B).')
settext(6670, '(1) Compute all metrics once on the test leaves',
        '(1) Compute all metrics once on the test leaves with the formulas of Step 2.7: OA, balanced accuracy, kappa, macro-F1, MCC, per-class F1; Task B also within-one accuracy, quadratic weighted kappa and AMAE; the majority-class baseline (always the largest training grade class) and the class counts beside every table.')
sub(6671, '95% intervals by bootstrap of the test plots.', '95% intervals by bootstrap of whole test plots (Field and Welsh, 2007).')
sub(6679, 'Mandal et al. (2023); ', '')
append(6679, '; Chicco and Jurman (2020); Baccianella et al. (2009); Field and Welsh (2007)')
settext(6742, '(4) Machine learning only: SVM, random forest, k-NN, PLS-DA with balanced class weights',
        '(4) Machine learning only: SVM and random forest with class weights, k-NN and PLS-DA with random oversampling of the training leaves of each fold (Step D4); SFFS and grid search scored by the pooled out-of-fold AUC; GroupKFold(3) by plot; each baseline version analysed separately, the better one kept; best model by the inner score before the test.')
append(6751, '; Batista et al. (2004); Fawcett (2006); Cawley and Talbot (2010)')

# =====================================================================
# 16. Final reference list – add the new references alphabetically
# =====================================================================
first_ref, last_ref = 9251, max(i for i in range(9251, len(P)) if P[i][2].strip())
new_keys = ['Baccianella2009', 'Batista2004', 'Bisht2018', 'Cawley2010', 'Chicco2020', 'Cuenca2024', 'Fawcett2006',
            'Field2007', 'Forman2010', 'Gorodkin2004', 'He2016', 'Lundberg2020', 'Sokolova2009', 'Tomaszewski2023', 'Varma2006']


def key(t):
    return t.lower().replace('&amp;', '&')


existing = [(i, P[i][2]) for i in range(first_ref, last_ref + 1) if P[i][2].strip() and i not in DEL]
for k in new_keys:
    t = R[k]
    assert not any(key(e).startswith(key(esc(t))[:25]) for _, e in existing), k
    prev = first_ref - 1
    for i, e in existing:
        if key(e) < key(esc(t)):
            prev = i
    assert prev >= first_ref, k
    AFTER.setdefault(prev, [])
    AFTER[prev].append(ref_para(t))
# several new refs after the same paragraph: keep them sorted
for i in list(AFTER):
    if first_ref <= i <= last_ref:
        AFTER[i].sort(key=lambda s: key(re.search(r'<w:t[^>]*>(.*?)</w:t>', s).group(1)))

# =====================================================================
# apply
# =====================================================================
edits = []
idx = set(NEW) | set(AFTER) | DEL
for i in idx:
    s, e, _ = P[i]
    rep = '' if i in DEL else cur(i)
    rep += ''.join(AFTER.get(i, []))
    edits.append((s, e, rep))
for pos, xml in RAW:
    edits.append((pos, pos, xml))
edits.sort(key=lambda t: (t[0], t[1]))
for a, b in zip(edits, edits[1:]):
    assert a[1] <= b[0], f'overlap {a[:2]} {b[:2]}'
y = x
for s, e, rep in sorted(edits, key=lambda t: t[0], reverse=True):
    y = y[:s] + rep + y[e:]
open(W, 'w', encoding='utf-8').write(y)

st = BASE + 'doc/word/settings.xml'
sx = open(st, encoding='utf-8').read()
if '<w:updateFields' not in sx:
    sx = sx.replace('<w:compat>', '<w:updateFields w:val="true"/><w:compat>', 1)
    open(st, 'w', encoding='utf-8').write(sx)
print('edits:', len(edits), 'chars', len(x), '->', len(y))
