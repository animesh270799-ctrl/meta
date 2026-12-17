import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-meta/c5704ca0-f1ca-5695-b9e0-a810fbe166a9/scratchpad/m2627')
from lib import *
from refs import R

D = '/tmp/claude-0/-home-user-meta/c5704ca0-f1ca-5695-b9e0-a810fbe166a9/scratchpad/m2627/edit/deck/ppt/'
SL = D + 'slides/slide{}.xml'
NT = D + 'notesSlides/notesSlide{}.xml'
WJ = '⁠'

# ============================ S12 – grading key ============================
x = rd(SL.format(12))
x = set_t(x, 'Bisht et al., 2015', 'Bisht et al., 2018')
wr(SL.format(12), x)
n = rd(NT.format(12))
n = n_sub(n, 'DISEASE INDEX –', 'The grading key uses standard area diagrams.',
          'The grades follow the white-rust disease assessment key of Bisht et al. (2018).')
n = n_set(n, '• Conn et al. (1990)',
          '• Bisht et al. (2018) – What the study did: Disease assessment key for white rust (Albugo candida) of rapeseed-mustard: a 0–9 rating scale developed from photographs of infected leaves, for scoring from seedling to maturity. Why I follow it here: The 0–9 grades of the leaf area covered by pustules; the same limits define the subplot DI classes.')
n = n_set(n, 'Conn, K.L., Tewari', R['Bisht2018'])
# keep alphabetical order: Bisht must come before Bock
s1, e1, t1 = n_find(n, 'Bisht, K.S.')
para = n[s1:e1]
n = n[:s1] + n[e1:]
s2, e2, t2 = n_find(n, 'Bock, C.H.')
n = n[:s2] + para + n[s2:]
wr(NT.format(12), n)

# ============================ S27 – TreeSHAP ============================
x = rd(SL.format(27))
x = set_t(x, ' (Lundberg and Lee, 2017)', ' (Lundberg and Lee, 2017; TreeSHAP: Lundberg et al., 2020)')
wr(SL.format(27), x)
n = rd(NT.format(27))
n = n_sub(n, 'SHAP TOP 40% –', 'bands ranked by mean |SHAP|;', 'bands ranked by mean |SHAP| computed with TreeSHAP (exact SHAP values for tree ensembles);')
n = n_add_studies(n, ['• Lundberg et al. (2020) – What the study did: TreeSHAP: exact SHAP values for tree ensembles computed in polynomial time, and global feature importance from the mean |SHAP| of local explanations. Why I follow it here: TreeSHAP for the 500-tree random forest that ranks the bands.'])
n = n_add_refs(n, [R['Lundberg2020']])
wr(NT.format(27), n)

# ============================ S34 – ML models: imbalance + pooled OOF score ============================
x = rd(SL.format(34))
rr = ref_rpr(x)
x = set_t(x, 'balanced class weights', 'class weights w = N / (K · n_c) (A, B)')
x = after_run(x, 'class weights w = N / (K · n_c) (A, B)', run(rr, ' (Nguyen et al., 2023)'))
x = set_t(x, 'balanced class weights; scale-free', 'class weights as SVM (A, B); scale-free')
x = set_t(x, 'no class weights', 'no class weights → random oversampling of the training part only (A, B)')
x = after_run(x, 'no class weights → random oversampling of the training part only (A, B)', run(rr, ' (Batista et al., 2004)'))
x = set_t(x, 'own scaling off (scale = False)', 'own scaling off (scale = False); oversampling as k-NN (A, B)')
body = rpr_of(x, 'Stability check for the best model of each task: SFFS repeated over 100 random GroupKFold(3) divisions; how often each feature is chosen.')
bold = body.replace('<a:rPr lang="en-US" sz="1300"', '<a:rPr lang="en-US" sz="1300" b="1"', 1)
ppr = ppr_of(x, 'Stability check for the best model of each task: SFFS repeated over 100 random GroupKFold(3) divisions; how often each feature is chosen.')
para = ('<a:p>' + ppr + run(bold, 'Unequal classes and inner score: ') +
        run(body, 'weights and oversampling only inside the training part of each fold – scoring folds and test plots stay real; SFFS and grid search scored by macro-F1 (A, B) or R² (C) of the pooled out-of-fold predictions of the 3 folds') +
        run(rr, ' (Forman and Scholz, 2010; Cuenca-Romero et al., 2024)') + '</a:p>')
x = clone_shape(x, 'Text 121', 3001, 'Text imbalance', 5.47, 0.62, para)
wr(SL.format(34), x)

n = rd(NT.format(34))
n = n_sub(n, 'MODELS AND GRIDS (table) –', 'ε ∈ {0.1, 0.5} for SVR; balanced class weights.',
          'ε ∈ {0.1, 0.5} for SVR; class weights w_c = N / (K · n_c) for Tasks A and B (N = training subplot-dates, K = number of classes, n_c = subplot-dates of class c), so an error on a small class costs more.')
n = n_sub(n, 'MODELS AND GRIDS (table) –', 'min_samples_leaf ∈ {1, 3, 5}; balanced class weights; scale-free.',
          'min_samples_leaf ∈ {1, 3, 5}; the same class weights; scale-free.')
n = n_sub(n, 'MODELS AND GRIDS (table) –', 'uniform or distance weights. PLS-DA/PLSR: 1–15 components, own scaling off.',
          'uniform or distance weights; k-NN cannot take class weights, so for Tasks A and B the training part of each fold is randomly oversampled (subplot-dates of the smaller classes copied until every class is as large as the largest). PLS-DA/PLSR: 1–15 components, own scaling off; PLS-DA gets the same random oversampling.')
n = n_after(n, 'STABILITY –', [
    'UNEQUAL CLASSES AND INNER SCORE (updated after the 2025-26 leaf analysis) – Class weights and oversampling are used only on the training part of each fold; the scoring fold and the test plots are never weighted or copied, so every score comes from real subplot-dates (Cuenca-Romero et al. (2024) applied synthetic oversampling to the training set only and kept the test sets as real data). Random oversampling was as good as more complex balancing methods (Batista et al., 2004) and copies only real feature vectors. Class weights for imbalance as in Nguyen et al. (2023).',
    'SCORE OF SFFS AND GRID SEARCH – The predictions of the 3 scoring folds are pooled (every training subplot-date predicted once, by a model that did not see its plot), and macro-F1 (A, B) or R² (C) is computed once on the pooled predictions, not as the mean of three fold scores; averaging F1 over small or unbalanced folds is biased (Forman and Scholz, 2010). For Task C the lowest pooled RMSE and the highest pooled R² give the same choice. This pooled out-of-fold score is the inner score that chooses the best model of each task before the test (slide 38).'])
n = n_add_studies(n, [
    '• Nguyen et al. (2023) (study described on slide 23) – Used here for: Class weights computed to offset the unequal numbers of samples in each disease status (healthy, mild, severe).',
    '• Batista et al. (2004) – What the study did: Compared ten methods for balancing training data on 13 data sets; random oversampling performed as well as more complex oversampling methods. Why I follow it here: Random oversampling of the training part for k-NN and PLS-DA, which cannot take class weights.',
    '• Cuenca-Romero et al. (2024) – What the study did: Wheat yellow and brown rust from leaf spectra with unbalanced classes: SMOTE applied to the whole data set or to the training set only; with SMOTE on the training set only, the testing and second validation sets consisted exclusively of real data. Why I follow it here: Balancing only the training part; test plots stay real.',
    '• Forman and Scholz (2010) – What the study did: Showed that averaging F1 over cross-validation folds is biased when folds are small or classes unbalanced, and recommended computing F1 once on the pooled fold predictions. Why I follow it here: SFFS and grid search scored by macro-F1 of the pooled out-of-fold predictions.'])
n = n_add_refs(n, [R['Batista2004'], R['Cuenca2024'], R['Forman2010'], R['Nguyen2023']])
wr(NT.format(34), n)

# ============================ S35 – networks: best epoch by macro-F1, 32 x 32 input ============================
x = rd(SL.format(35))
rr = ref_rpr(x)
old = 'fit on 22 plots; stop on 11 plots (patience 60); best epoch kept'
x = set_t(x, old, 'fit on 22 plots; stop on 11 plots (patience 60); best epoch = highest validation macro-F1 (A, B) or lowest RMSE (C)')
x = after_run(x, 'fit on 22 plots; stop on 11 plots (patience 60); best epoch = highest validation macro-F1 (A, B) or lowest RMSE (C)', run(rr, ' (Sokolova and Lapalme, 2009)'))
anchor = 'EfficientNet' + WJ + '-' + WJ + 'B0, ResNet18, ConvNeXt V2' + WJ + '-' + WJ + 'Atto: identical settings'
body = rpr_of(x, anchor)
x = add_para_after(x, anchor, run(body, 'their input: the k × k pseudo-image enlarged to 32 × 32 (nearest neighbour), as these networks reduce the image 32 times') + run(rr, ' (He et al., 2016)'))
for nm in ['Box 154', 'Text 155', 'Box 156', 'Text 157']:
    x = geom(x, nm, dcy=0.40)
for nm in ['Box 158', 'Text 159']:
    x = geom(x, nm, dy=0.37)
wr(SL.format(35), x)

n = rd(NT.format(35))
n = n_sub(n, 'TRAINING (same for all networks) –', 'best epoch kept.',
          'best epoch kept = the epoch with the highest validation macro-F1 (Tasks A, B) or the lowest validation RMSE (Task C).')
n = n_after(n, 'TRAINING (same for all networks) –', [
    'BEST EPOCH – DEVIATION FROM MA ET AL. (2026) – Ma et al. kept the model with the highest validation overall accuracy (OA); their classes were of equal size. Our classes are unequal, and OA rewards a network that predicts the largest class, so the epoch is chosen by validation macro-F1, which gives every class the same weight (Sokolova and Lapalme, 2009) and is also the main test metric (slide 37). The 11 validation plots are training plots; the test plots are never used for early stopping. Same rule as in the 2025-26 leaf analysis.'])
n = n_sub(n, 'COMPARISONS AND ABLATION –', 'EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto with identical settings;',
          'EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto with identical settings; their input is the k × k pseudo-image enlarged to 32 × 32 by nearest-neighbour copying (each cell becomes a block of equal values, no new values are made), because these networks reduce the image 32 times (five stride-2 steps) and a 4 × 4 or 5 × 5 image would vanish; DT-EDNet uses the k × k image directly (same step as in the 2025-26 leaf analysis);')
n = n_add_studies(n, [
    '• Sokolova and Lapalme (2009) – What the study did: Systematic analysis of 24 performance measures for binary, multi-class, multi-labelled and hierarchical classification, including how macro-averaging (every class counts equally) differs from micro-averaging and accuracy. Why I follow it here: Best epoch chosen by validation macro-F1 because the classes are unequal.'])
n = n_add_refs(n, [R['Sokolova2009']])
wr(NT.format(35), n)

# ============================ S37 – evaluation: MCC, AMAE, baseline, class counts, cluster bootstrap ============================
x = rd(SL.format(37))
rr = ref_rpr(x)
m = 'macro' + WJ + '-' + WJ + 'F1'
x = set_t(x, 'confusion matrix, OA, kappa, balanced accuracy, ' + m + ', sensitivity, specificity, AUC',
          'confusion matrix, OA, kappa, balanced accuracy, macro-F1, MCC, sensitivity, specificity, AUC')
x = set_t(x, 'confusion matrix, OA, kappa, balanced accuracy, ' + m + ', within' + WJ + '-' + WJ + 'one' + WJ + '-' + WJ + 'class accuracy, quadratic weighted kappa',
          'confusion matrix, OA, kappa, balanced accuracy, macro-F1, MCC, within-one-class accuracy, QWK, AMAE')
x = set_t(x, '. Tasks A, B also report precision, recall and F1 of each class.', '. Tasks A, B also report the class counts and the precision, recall and F1 of each class.')
t = 'every class gets the same weight; overall accuracy rewards a model that predicts the largest class'
x = set_t(x, t, t + '; MCC is high only if all four cells are good')
x = after_run(x, t + '; MCC is high only if all four cells are good', run(rr, ' (Chicco and Jurman, 2020; Gorodkin, 2004)'))
body = rpr_of(x, 'within' + WJ + '-' + WJ + 'one' + WJ + '-' + WJ + 'class accuracy and weighted kappa: a near miss counts less than a far miss')
x = after_run(x, ' (Cohen, 1968; Cross et al., 2024)', run(body, '; AMAE: mean class error of each class, averaged over the classes') + run(rr, ' (Baccianella et al., 2009)'))
x = set_t(x, ' (Efron and Tibshirani, 1993; Roberts et al., 2017)', ' (Efron and Tibshirani, 1993; Field and Welsh, 2007; Roberts et al., 2017)')
x = set_t(x, 'one metric row per model × sensor set × task with 95% intervals → ranking, fusion gain, results by stratum and maps (Steps 2.8' + WJ + '–' + WJ + '2.10).',
          'one metric row per model × sensor set × task with 95% intervals, beside the majority-class baseline (always the largest training class) → ranking, fusion gain, results by stratum and maps (Steps 2.8–2.10).')
for nm in ['Box 105', 'Text 106', 'Box 107', 'Text 108']:
    x = geom(x, nm, dcy=0.14)
for nm in ['Box 109', 'Text 110', 'Box 111', 'Text 112']:
    x = geom(x, nm, dy=0.14, dcy=-0.10)
wr(SL.format(37), x)

n = rd(NT.format(37))
n = n_sub(n, 'TABLE –', 'balanced accuracy, macro-F1, sensitivity, specificity, AUC; main metric macro-F1.',
          'balanced accuracy, macro-F1, Matthews correlation coefficient (MCC), sensitivity, specificity, AUC; main metric macro-F1.')
n = n_sub(n, 'TABLE –', 'macro-F1, within-one-class accuracy, quadratic weighted kappa; main metric macro-F1.',
          'macro-F1, multiclass MCC, within-one-class accuracy, quadratic weighted kappa (QWK), macro-averaged mean absolute error (AMAE); main metric macro-F1.')
n = n_sub(n, 'TABLE –', 'Tasks A and B also report precision, recall and F1 of each class.',
          'Tasks A and B also report the number of subplot-dates of each class (training and test) and the precision, recall and F1 of each class.')
n = n_after(n, 'ORDERED CLASSES (Task B) –', [
    'MCC (added after the 2025-26 leaf analysis) – The Matthews correlation coefficient is high only when TP, TN, FP and FN are all good, unlike accuracy and F1 (Chicco and Jurman, 2020); for the 6 DI classes its multiclass form, the K-category correlation coefficient R_K, is used (Gorodkin, 2004). 0 = no better than chance, 1 = perfect.',
    'AMAE (added, Task B) – Macro-averaged mean absolute error: for each observed DI class the mean distance (in classes) between predicted and observed class, then the mean over the 6 classes, so a small class counts as much as a large one (Baccianella et al., 2009).',
    'MAJORITY-CLASS BASELINE AND CLASS COUNTS (added) – Every metric is also given for a "model" that always predicts the largest class of the training plots. With unequal classes it can have a high OA but a low macro-F1 and MCC = 0, so it shows the real gain of each model. The class counts of training and test plots are shown with every table.'])
n = n_sub(n, '95% INTERVALS –', '2000 bootstrap resamples of whole test plots.',
          '2000 bootstrap resamples of whole test plots (cluster bootstrap: plots are the resampled units, the 40 subplot-dates of a plot stay together; Field and Welsh, 2007).')
n = n_add_studies(n, [
    '• Chicco and Jurman (2020) – What the study did: Showed that MCC is high only when all four cells of the confusion matrix are good, while accuracy and F1 can be inflated by unequal classes. Why I follow it here: MCC added for Task A.',
    '• Gorodkin (2004) – What the study did: Defined the K-category correlation coefficient R_K, the multiclass form of MCC. Why I follow it here: Multiclass MCC for the 6 DI classes of Task B.',
    '• Baccianella et al. (2009) – What the study did: Showed that the usual MAE favours a model that predicts the large classes of ordered (ordinal) data and proposed the macro-averaged MAE, computed per class and then averaged. Why I follow it here: AMAE for the ordered DI classes of Task B.',
    '• Field and Welsh (2007) – What the study did: Bootstrap methods for clustered data: resampling whole clusters keeps the correlation inside a cluster in every resample. Why I follow it here: Whole test plots resampled for the 95% intervals.'])
n = n_add_refs(n, [R['Baccianella2009'], R['Chicco2020'], R['Field2007'], R['Gorodkin2004']])
wr(NT.format(37), n)

# ============================ S38 – best model before the test, F1 by date, TreeSHAP ============================
x = rd(SL.format(38))
rr = ref_rpr(x)
x = set_t(x, 'Ranking ', 'Ranking and best model')
x = set_t(x, 'all model × sensor' + WJ + '-' + WJ + 'set results per task', 'all model × sensor-set results per task')
body = rpr_of(x, 'by macro' + WJ + '-' + WJ + 'F1 (A, B) or R² (C)')
b12 = body.replace('sz="1300"', 'sz="1200"')
r10 = rr.replace('sz="1100"', 'sz="1050"')
x = add_para_after(x, ' (Feng et al., 2022)',
                   run(b12, 'best model per task: highest inner score on the 33 training plots (pooled out-of-fold macro-F1 or R²; networks: 11 validation plots), chosen before the test') +
                   run(r10, ' (Cawley and Talbot, 2010; Ma et al., 2026; Anderegg et al., 2019)'))
tb = 'every model × sensor set × task, tested once on 600 subplot' + WJ + '-' + WJ + 'dates'
body = rpr_of(x, tb)
x = add_para_after(x, tb, run(body.replace('sz="1300"', 'sz="1200"'), 'with 95% intervals; if a non-chosen model scores higher, both are reported and their intervals compared – no switch after the test'))
body = rpr_of(x, 'growth stage and date (test plots)')
x = add_para_after(x, ' (Blasch et al., 2023)', run(body.replace('sz="1300"', 'sz="1200"'), 'F1 of each class by date; first DAI with F1 ≥ 0.8') + run(rr, ' (Tomaszewski et al., 2023)'))
x = set_t(x, ' (Lundberg and Lee, 2017)', ' (Lundberg and Lee, 2017; TreeSHAP: Lundberg et al., 2020)')
for nm in ['Box 102', 'Text 103', 'Box 108', 'Text 109', 'Box 114', 'Text 115']:
    x = geom(x, nm, cy=1.92)
for nm in ['Line 106', 'Line 112', 'Line 118']:
    x = geom(x, nm, y=2.92, cy=0.26)
for nm in ['Box 100', 'Text 101']:
    x = geom(x, nm, y=3.18, cy=1.02)
for nm in ['Line 107', 'Line 113', 'Line 119']:
    x = geom(x, nm, y=4.20, cy=0.22)
for nm in ['Box 104', 'Text 105', 'Box 110', 'Text 111', 'Box 116', 'Text 117']:
    x = geom(x, nm, y=4.42, cy=1.50)
x = geom(x, 'Text 120', y=5.93)
for nm in ['Box 121', 'Text 122']:
    x = geom(x, nm, y=6.32)
wr(SL.format(38), x)

n = rd(NT.format(38))
n = n_sub(n, 'TEST RESULTS (Step 2.7, centre) –', 'tested once on 600 subplot-dates.',
          'tested once on 600 subplot-dates, with 95% intervals. If a model that was not chosen scores higher on the test, both results are reported and their intervals compared; the choice is not switched after the test (overlapping intervals = no clear difference). In 2025-26 this happened for the leaf Task B: random forest 0.393 vs the chosen ResNet18 0.334, intervals overlapping.')
n = n_set(n, 'RANKING (Step 2.8) –',
          'RANKING AND BEST MODEL (Step 2.8) – All model × sensor-set results per task are ranked by macro-F1 (A, B) or R² (C). The best model of each task is fixed BEFORE the test: the model with the highest inner score on the 33 training plots – pooled out-of-fold macro-F1 (A, B) or R² (C) of the GroupKFold(3) folds for the machine-learning models, the best validation score on the 11 validation plots for the networks. Choosing the winner by the test score would make the reported result too optimistic (Cawley and Talbot, 2010); cross-validation used for selection must not also report the error (Varma and Simon, 2006). Disease studies that fixed the final model on training or validation data before testing: Ma et al. (2026) – "the model achieving the highest validation OA was selected as the final model", then tested on the test set and an independent 2024 site; Anderegg et al. (2019) – one-standard-error rule on repeated cross-validation, then 360 independent plots. Many disease studies instead named the best algorithm from the test score (e.g. Nguyen et al., 2023; Feng et al., 2020); the full comparison is in the Word file (Step 2.8).')
n = n_sub(n, 'ABLATION AND SHAP (Step 2.8) –', 'SHAP of the best ML model per task.',
          'SHAP of the best ML model per task (TreeSHAP when it is a random forest).')
n = n_sub(n, 'RESULTS BY STRATUM (Step 2.10) –', 'growth stage and date on the test plots.',
          'growth stage and date on the test plots; F1 of each class on each date with a linear trend over days and the first DAI on which F1 reaches 0.8, as F1 by days after inoculation in Tomaszewski et al. (2023).')
n = n_add_studies(n, [
    '• Cawley and Talbot (2010) – What the study did: Showed that choosing a model with the same data that are used to report its performance gives a biased, too-optimistic estimate (selection bias). Why I follow it here: Best model fixed by the inner score before the test.',
    '• Varma and Simon (2006) – What the study did: Showed that the cross-validation error of the model chosen by cross-validation is biased downwards unless the selection is nested inside an outer loop. Why I follow it here: Inner folds choose, the test plots only report.',
    '• Ma et al. (2026) (study described on slide 20) – Used here for: Final model fixed on validation data ("highest validation OA") before the test and an independent site.',
    '• Anderegg et al. (2019) – What the study did: Septoria tritici blotch in wheat from field canopy hyperspectral time series; hyperparameters tuned by 10 × repeated 10-fold cross-validation and "the simplest model with a performance within one standard error of the absolute best model was chosen as the final model", then tested on 360 independent plots of 330 varieties. Why I follow it here: Final model fixed before testing on independent plots.',
    '• Tomaszewski et al. (2023) – What the study did: Tomato diseases from temporally aggregated hyperspectral measurements; classification quality reported for each day after inoculation, low in the first days and rising as symptoms develop. Why I follow it here: F1 of each class by date and the first day it reaches 0.8.',
    '• Lundberg et al. (2020) (study described on slide 27) – Used here for: TreeSHAP when the best model is a random forest.'])
n = n_add_refs(n, [R['Anderegg2019'], R['Cawley2010'], R['Lundberg2020'], R['Tomaszewski2023'], R['Varma2006'], R['Nguyen2023'], R['Feng2020']])
wr(NT.format(38), n)

# ============================ S39 – Objective 3: imbalance + AUC score ============================
x = rd(SL.format(39))
rr = ref_rpr(x)
body = rpr_of(x, '15 sensor sets; VIF < 10; SFFS ≤ 10')
x = add_para_after(x, '15 sensor sets; VIF < 10; SFFS ≤ 10', run(body, 'SFFS scored by pooled out-of-fold AUC') + run(rr, ' (Fawcett, 2006)'))
body = rpr_of(x, 'SVM, random forest, k-NN, PLS-DA; ')
b12 = body.replace('sz="1350"', 'sz="1200"')
rr12 = rr.replace('sz="1100"', 'sz="1050"')
x = add_para_after(x, 'SVM, random forest, k-NN, PLS-DA; ', run(b12, '≈ 32 healthy vs ≤ 100 latent training subplots per date: class weights (SVM, RF), oversampling (k-NN, PLS-DA)') + run(rr12, ' (Nguyen et al., 2023; Batista et al., 2004)'))
wr(SL.format(39), x)

n = rd(NT.format(39))
n = n_sub(n, '4. Fusion:', 'SFFS keeps the best combination of at most 10 features (Pudil et al., 1994).',
          'SFFS keeps the best combination of at most 10 features (Pudil et al., 1994), scored by the AUC of the pooled out-of-fold predictions of the 3 folds (AUC does not depend on the class sizes; Fawcett, 2006).')
n = n_sub(n, '5. Machine learning only:', 'Tuning by GroupKFold(3) by plot,',
          'Unequal classes: about 32 healthy vs up to 100 latent infected training subplots per date, so SVM and random forest use class weights w_c = N / (K · n_c) (Nguyen et al., 2023) and k-NN and PLS-DA random oversampling of the training part of each fold only (Batista et al., 2004); scoring folds and test plots stay real. The best model is chosen by the inner score before the test (Cawley and Talbot, 2010). Tuning by GroupKFold(3) by plot,')
n = n_add_refs(n, [R['Batista2004'], R['Cawley2010'], R['Fawcett2006'], R['Nguyen2023']])
wr(NT.format(39), n)

# ============================ S44 – ASD lanes: same rules ============================
x = rd(SL.format(44))
rr = ref_rpr(x)
x = set_t(x, 'balanced weights; GroupKFold(3)', 'weights or oversampling; GroupKFold(3)')
for nm in ['strip']:
    x = geom(x, nm, y=5.78)
body = rpr_of(x, 'Leaf–canopy link (both analyses):')
nb = body.replace(' b="1"', ' b="0"').replace('1F4E79', '1A1A1A')
lab = body
para = ('<a:p><a:pPr algn="ctr"/>' + run(lab, 'Both analyses, as the UAV models: ') +
        run(nb, 'class weights (SVM, RF, networks) or oversampling of the training leaves (k-NN, PLS-DA); best model by the inner GroupKFold(3) score before the test; test metrics with MCC, AMAE (grades) and the majority-class baseline') +
        run(rr.replace('sz="1100"', 'sz="1050"'), ' (Batista et al., 2004; Cawley and Talbot, 2010; Chicco and Jurman, 2020)') + '</a:p>')
s, e = shape_span(x, 'strip')
seg = x[s:e]
import re as _re
seg2 = _re.sub(r'<p:cNvPr id="\d+" name="strip"', '<p:cNvPr id="3002" name="rules line"', seg, count=1)
seg2 = seg2.replace('<a:solidFill><a:srgbClr val="E3EDF7"/></a:solidFill><a:ln w="9525"><a:solidFill><a:srgbClr val="1F4E79"/></a:solidFill></a:ln>', '<a:noFill/><a:ln><a:noFill/></a:ln>', 1)
mm = _re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', seg2)
seg2 = seg2.replace(mm.group(0), f'<a:off x="{mm.group(1)}" y="{int(6.36 * EMU)}"/><a:ext cx="{mm.group(3)}" cy="{int(0.58 * EMU)}"/>')
a = seg2.find('<a:p>'); b = seg2.rfind('</a:p>') + 6
seg2 = seg2[:a] + para + seg2[b:]
i = x.rfind('</p:spTree>')
x = x[:i] + seg2 + x[i:]
wr(SL.format(44), x)

n = rd(NT.format(44))
n = n_sub(n, 'POST-SYMPTOMATIC LANE (12-75 DAI).', ' - Task A grade 0 vs > 0, Task B grade class, Task C grade as a number.',
          ' - Task A grade 0 vs > 0, Task B grade class.')
n = n_after(n, 'LEAF-CANOPY LINK.', [
    'SAME RULES AS THE UAV MODELS (both lanes; updated after the 2025-26 leaf analysis). Unequal classes: class weights w_c = N / (K · n_c) for SVM, random forest and the networks; random oversampling of the training leaves of each fold for k-NN and PLS-DA (Batista et al., 2004); test leaves stay real. SFFS and grid search scored on the pooled out-of-fold predictions (macro-F1 for the post-symptomatic tasks, AUC for the pre-symptomatic lane; Forman and Scholz, 2010; Fawcett, 2006). Networks: best epoch by validation macro-F1. The best model of each task is fixed by the inner score before the test (Cawley and Talbot, 2010). Test metrics add MCC (Chicco and Jurman, 2020), AMAE for the grades (Baccianella et al., 2009) and the majority-class baseline; 95% intervals from resampling whole test plots.'])
n = n_add_refs(n, [R['Baccianella2009'], R['Batista2004'], R['Cawley2010'], R['Chicco2020'], R['Fawcett2006'], R['Forman2010']])
wr(NT.format(44), n)
print('done')
