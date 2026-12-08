"""Shared text for the report, workbook, deck and guide (added 8 Dec 2026).
Step numbers follow the user's request: 1, 1.1, 2, 3, 4, 4.1, 5.1-5.7, 6, 7 (no 'L')."""
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
NEW = os.path.join(HERE, 'out', 'new')

# ------------------------------------------------------------------ per step: input, output, why this approach, parameters
# params: (parameter, value used, what it shows / controls, why this value)
STEP = {
'1': dict(
  input='Four ASD export files (11 Feb, 24 Feb, 3 Mar, 13 Mar 2026; one spectrum per leaf, 350–2500 nm at 1 nm), the leaf record sheets (plot, leaf position, grade) and the plot plan (block, variety, sowing date).',
  output='Leaf table of 2255 leaves: date, plot, block, variety, sowing date, days after sowing, growth stage, leaf position, grade, diseased (0/1), sprayed or not, and 2151 reflectance values. Passed to Step 1.1.',
  why='One checked table is the single source for every later step, so every number in the analysis can be traced to a leaf. Simple range and duplicate checks remove only faulty records; no statistical outlier removal is used, so real but unusual diseased leaves are kept.',
  params=[('Leaf positions kept', 'L3, L5, LL', 'which leaves enter the analysis', 'the positions recorded on every date'),
          ('Grade scale', '0, 1, 3, 5, 7, 9', 'severity class of each leaf (share of leaf area with pustules)', 'standard area diagrams of Conn et al. (1990), stated as usable for white rust'),
          ('Duplicate check', 'identical spectra removed', 'repeated export of the same reading', 'a duplicate would count one leaf twice'),
          ('Range check', '0 ≤ R ≤ 1 in 400–2400 nm', 'physically impossible reflectance', 'a value outside 0–1 means a clip or file error'),
          ('Join with plot plan', 'by plot number', 'block, variety, sowing date of each leaf', 'needed for the split (Step 2) and for the strata (Step 7)')]),
'1.1': dict(
  input='The 2255 raw spectra (350–2500 nm) of Step 1.',
  output='Splice-corrected spectra (350–2500 nm, 1 nm); the step at 1000 nm fell by 80% (median 0.0021 → 0.00042). Passed to Step 3.',
  why='The three detectors of the ASD can disagree slightly at 1000 and 1800 nm. A step there would look like a real spectral feature to the derivative and to band selection. The parabolic correction of the ASD software removes it while keeping the shape of each detector range (Hueni and Bialek, 2017), so no bands have to be deleted.',
  params=[('Reference detector', 'SWIR1, 1001–1800 nm', 'the range that is not changed', 'it overlaps both joins, as in the ASD correction'),
          ('Corrected ranges', 'VNIR 725–1000 nm; SWIR2 1801–1950 nm', 'how far from the join the correction reaches', 'the correction grows towards the join (parabolic), as in Hueni and Bialek (2017)'),
          ('Residual threshold', '|median excess step| ≤ 5 × 10⁻⁴', 'whether a step is left after correction', 'about the natural change of reflectance over one band'),
          ('Fallback', 'remove 990–1010 nm', 'used only if a step remains', 'as Eljanyani et al. (2026); it was not needed')]),
'2': dict(
  input='The 2255 corrected leaves and the plot plan (48 plots).',
  output='Split labels: 1571 training leaves (33 plots) and 684 test leaves (15 plots: 4 fungicide-protected + 11 unsprayed); three inner folds by plot (GroupKFold) for the machine-learning models; 1045 network-fitting and 526 network-validation leaves (11 plots). Used by every later step that learns from the data.',
  why='Leaves of one plot share variety, sowing date, microclimate and inoculum, so they are not independent. If leaves of the same plot were in training and test, the test score would be too optimistic (Roberts et al., 2017). Splitting whole plots tests the models on new plots, which is what a field map needs.',
  params=[('Test plots', '15 of 48 (4 healthy + 11 unsprayed)', 'leaves used only once, at the end', 'the plots fixed in the 2026-27 plan; about 30% of the leaves'),
          ('Inner validation', 'GroupKFold(3) by plot', 'how SFFS and grid search score a choice', 'every grade occurs in every fold (minimum 27 grade-9 leaves)'),
          ('Network validation plots', '11 plots (526 leaves)', 'early stopping and choice of epoch for the networks', 'networks need a fixed validation set'),
          ('Random seed', '42', 'repeatability of folds and models', 'any fixed value; reported so the run can be repeated')]),
'3': dict(
  input='The corrected spectra (350–2500 nm) of Step 1.1.',
  output='Smoothed reflectance and first derivative at 1 nm (400–2400 nm, 2001 bands) for Steps 4–5.1; 5-nm band means of both (401 bands each) for the band searches of Step 5.2.',
  why='Smoothing removes detector noise before the derivative, which amplifies noise. The first derivative removes brightness differences between leaves (offset) and sharpens the red edge and water features. The 5-nm bands keep the spectral detail but reduce neighbouring, almost identical bands, which makes the band searches faster and more stable.',
  params=[('Savitzky–Golay window', '11 bands (11 nm)', 'how many neighbouring bands are fitted together', 'removes noise but keeps features wider than about 10 nm (Eljanyani et al., 2026)'),
          ('Polynomial order', '2', 'shape of the local fit', 'keeps peaks and the red edge; the common choice for leaf spectra'),
          ('Derivative', 'first, same filter', 'slope of the spectrum (nm⁻¹)', 'removes offset; red-edge and water features become peaks'),
          ('Range', '400–2400 nm', 'bands analysed', 'the ends below 400 and above 2400 nm are noisy'),
          ('Water bands', 'kept', 'about 1350–1450 and 1800–1950 nm', 'the leaf clip has its own lamp, so there is no atmospheric absorption'),
          ('Band width for searches', '5 nm (λ ± 2 nm)', 'resolution of Step 5.2', 'own setting: neighbouring 1-nm bands are almost identical')]),
'4': dict(
  input='Smoothed reflectance and first derivative at 1 nm (Step 3).',
  output='51 values per leaf: 48 published spectral indices (39 base + 9 SWIR) and three red-edge parameters (REP, Dr, SDr). Passed to Steps 5.1 and 5.4.',
  why='Published indices summarise pigments, structure and water in a few numbers that other studies can compare. The red edge is the clearest sign of chlorophyll loss, so its position and slope are added. All indices are computed so that the data, not a choice made beforehand, decide which ones are useful (Step 5.4).',
  params=[('Indices', '48 (formulas in sheet "Step 4")', 'pigment, structure, water and disease indices', 'the full list of the methodology, with the original references'),
          ('REP', 'wavelength of the largest first derivative in 680–760 nm', 'position of the red edge (nm)', 'moves to shorter wavelengths when chlorophyll falls (Horler et al., 1983)'),
          ('Dr', 'largest first derivative in 680–760 nm', 'steepness of the red edge', 'falls with chlorophyll loss (Filella and Peñuelas, 1994)'),
          ('SDr', 'sum of the first derivative over 680–760 nm', 'area under the red-edge peak', 'related to total chlorophyll (Filella and Peñuelas, 1994)')]),
'4.1': dict(
  input='Smoothed reflectance at 1 nm (Step 3).',
  output='Continuum-removed spectra (400–2400 nm) and 21 band-depth parameters per leaf (maximum band depth MBD, its wavelength λMBD and absorption area A in seven regions). Passed to Steps 5.1 and 5.4.',
  why='Continuum removal shows the depth and shape of each absorption independent of the overall brightness of the leaf. White rust destroys chlorophyll and changes leaf water, so the absorption features become shallower and can move; band depth captures this directly (Kokaly and Clark, 1999; Shukla et al., 2023).',
  params=[('Hull', 'upper convex hull (monotone chain)', 'the continuum line over the spectrum', 'standard definition; CR = R / continuum'),
          ('Regions', '400–560, 561–750, 930–1100, 1110–1350, 1350–1800, 1800–2100, 2100–2400 nm', 'absorption features of pigments and water', 'each region holds one absorption feature'),
          ('MBD', 'largest 1 − CR in the region', 'how deep the absorption is', 'falls when chlorophyll or water is lost'),
          ('λMBD', 'wavelength of MBD', 'where the absorption centre lies', 'shifts when the absorbing material changes'),
          ('Area A', 'sum of 1 − CR over the region', 'total strength of the absorption', 'less noisy than a single band')]),
'5': dict(
  input='All leaf features of Steps 3–4.1.', output='Response curves (5.1), optimal wavelengths (5.2), leaf indices (5.3), the leaf VI (5.4), the disease-specific feature set (5.5) and separability measures (5.6–5.7).',
  why='Step 5 first describes how white rust changes the spectrum (5.1), then selects a small, non-redundant feature set with training leaves only (5.2–5.5), and finally measures how far the classes can be separated (5.6–5.7).', params=[]),
'5.1': dict(
  input='Smoothed reflectance, first derivative and continuum-removed reflectance (Steps 3, 4.1), the indices (Step 4) and the grades of all 2255 leaves.',
  output='Mean curves of each grade, difference from grade 0 (%), correlation of every band and index with the grade, sensitive regions (|r| > 0.65), and the same curves for 13 panels (3 leaf positions, 3 growth stages, 3 varieties, 4 dates). Descriptive only; nothing is selected here.',
  why='Before selecting features it must be clear which parts of the spectrum respond to white rust and whether the response is the same across leaf positions, stages, varieties and dates. If a band only responds on one date it may reflect crop age rather than disease (Mahlein et al., 2010; Shukla et al., 2023).',
  params=[('Statistics', 'mean ± SD per grade', 'typical spectrum of each grade', 'simple and comparable with the literature'),
          ('Difference from grade 0', '(R_grade − R_0) / R_0 × 100', 'size and direction of change', 'shows where disease raises or lowers reflectance'),
          ('Correlation', 'Pearson r of each band with the grade', 'strength of the linear relation', 'quick screen of sensitive bands'),
          ('Sensitive region', 'r > 0.65 in absolute value', 'bands strongly related to the grade', 'threshold of Shukla et al. (2023); p < 0.01 is always met with 2255 leaves'),
          ('Minimum per panel', '5 leaves per grade', 'which grade curves are drawn in a panel', 'means of fewer leaves are unstable')]),
'5.2': dict(
  input='Training leaves only (1571): 5-nm reflectance and first-derivative bands (Step 3) and the grade.',
  output='Effective ranges (bands of the best NDSI and RSI pairs) and 38 optimal wavelengths (OW), all first-derivative bands. Passed to Step 5.5.',
  why='Hundreds of neighbouring bands carry almost the same information, and a model trained on all of them overfits. The R² maps find the regions that respond to the grade, SHAP ranks the bands inside these regions by their contribution in a non-linear model, and CARS removes redundant neighbours. This three-stage route follows Ma et al. (2026), where it gave a small, stable band set for rice blast.',
  params=[('R² maps', 'NDSI and RSI of all 5-nm pairs vs grade', 'which band pairs follow the grade', 'Ma et al. (2026)'),
          ('Effective range rule', 'R² > 0.5 in both maps, else top 5% of each map', 'which bands go forward', 'Ma et al. (2026); top-5% fallback as Tian et al. (2021); no pair reached 0.5'),
          ('SHAP model', 'random forest, 500 trees, TreeExplainer', 'contribution of each band to the prediction', 'tree SHAP is exact and fast (Lundberg et al., 2020)'),
          ('SHAP cut-off', 'top 40% of bands', 'candidates passed to CARS', 'own setting; Ma et al. (2026) give no fraction'),
          ('PLS components', 'Monte Carlo CV, 50 divisions by plot, 1–15', 'complexity of the PLS model inside CARS', 'Ma et al. (2026); Li et al. (2009)'),
          ('CARS iterations', '50', 'number of shrinking band subsets tried', 'Li et al. (2009)'),
          ('Subset choice', 'lowest GroupKFold(3) RMSE', 'the optimal wavelengths', 'scored on training plots only')]),
'5.3': dict(
  input='Training leaves: 5-nm reflectance bands and the grade.',
  output='NDSI_best (795, 805 nm), RSI_best and the White Rust Index WRI (the NDSI of 780 and 830 nm), computed at 1 nm for every leaf. Passed to Step 5.4.',
  why='A two- or three-band index specific to white rust is simple, transferable to multispectral cameras and easy to explain. The search follows Mahlein et al. (2013), who built disease-specific indices for sugar beet by an exhaustive search of band pairs and a weighted third band.',
  params=[('NDSI / RSI pairs', 'all 5-nm pairs ≥ 10 nm apart', 'best two-band index', 'pairs closer than 10 nm are nearly the same band'),
          ('WRI form', 'NDSI(λ1, λ2) + w · R(λ3)', 'index with an optional third band', 'Mahlein et al. (2013)'),
          ('Weight w', '−1, −0.5, 0, 0.5, 1', 'how much the third band adds', 'the weights of Mahlein et al. (2013); w = 0 was best'),
          ('Candidate pairs', '200 best NDSI pairs, λ1, λ2 ≥ 50 nm apart', 'search space of WRI', 'wider pairs are more robust to band shifts'),
          ('Score', '|r| with the grade (choice); balanced accuracy (reported)', 'how well the index follows the grade', 'r chooses; BA shows detection value')]),
'5.4': dict(
  input='Training leaves: 75 features = 51 indices and red-edge parameters (Step 4) + 21 continuum-removal parameters (Step 4.1) + NDSI_best, RSI_best, WRI (Step 5.3).',
  output='29 (Task A) and 31 (Task B) features left after the redundancy filter; their ReliefF ranking; the leaf VI = top 10% (three features per task): A – CR_lam_2100_2400, CR_lam_1800_2100, WRI; B – REP, RSI_best, CR_lam_1800_2100. Passed to Step 5.5.',
  why='Many indices measure the same thing (e.g. several chlorophyll indices), so they are filtered first (|r| > 0.9 removed, as Lin et al., 2024; Nitu et al., 2025). ReliefF then judges each remaining feature by how well it separates near neighbours of different classes, so it also finds non-linear relevance that r misses (Robnik-Šikonja and Kononenko, 2003). Taking the top 10% follows Lv et al. (2023).',
  params=[('Relevance order', 'single-feature JM (A); |r| with grade (B)', 'which of two correlated features is kept', 'keeps the more relevant one'),
          ('Redundancy threshold', '|Pearson r| or |Spearman ρ| > 0.9', 'when two features count as duplicates', 'Lin et al. (2024); Nitu et al. (2025)'),
          ('ReliefF neighbours', 'k = 10', 'how many near hits and misses are compared', 'recommended value (Robnik-Šikonja and Kononenko, 2003)'),
          ('Scaling', 'min–max inside ReliefF', 'equal weight of all features in the distance', 'part of the algorithm'),
          ('VI size', 'top 10% of the ranking (3 features)', 'how many indices go forward', 'Lv et al. (2023): 10% of 29–31 = 3')]),
'5.5': dict(
  input='Training leaves: the 38 OW (Step 5.2) and the three VI features of each task (Step 5.4).',
  output='The leaf disease-specific feature set (DSF): 16 features for Task A and 15 for Task B (largest remaining VIF 8.60 and 7.73). This is the input of every model in Step 6.',
  why='The model input should hold no strongly collinear features, which make model weights unstable and the importance of a feature hard to read. Removing the feature with the largest VIF one at a time until all VIF < 10 follows Lv et al. (2023).',
  params=[('VIF', '1 / (1 − R²_j), R²_j from regressing feature j on all others', 'how well a feature is explained by the others', 'standard collinearity measure'),
          ('Threshold', 'VIF < 10', 'when collinearity is acceptable', 'Lv et al. (2023)'),
          ('Removal', 'largest VIF first, one at a time', 'order of removal', 'removing all at once would drop too many features')]),
'5.6': dict(
  input='Training leaves: the DSF of each task (Step 5.5), z-scored with the mean and SD of the training leaves.',
  output='JM distance healthy vs diseased (1.70), grade 0 vs each grade (1.50–1.95) and between every pair of grades (Task B: neighbouring grades 0.43–0.89).',
  why='JM shows, before any model is trained, how far the classes can be separated with the selected features. It explains why detection (Task A) works well and why neighbouring grades (Task B) are confused (Lin et al., 2024; Mandal et al., 2023).',
  params=[('Distance', 'Jeffries–Matusita under Gaussian classes', 'separability from 0 (same) to 2 (fully separate)', 'standard in hyperspectral class separability'),
          ('Scaling', 'z-score, training constants', 'equal units for all features', 'the covariance must not be dominated by one unit'),
          ('Pairs', 'A: healthy vs diseased and grade 0 vs each grade; B: all 15 grade pairs', 'where confusion is expected', 'matches the two tasks')]),
'5.7': dict(
  input='All 2255 leaves: smoothed reflectance (400–2400 nm).',
  output='PCA variance, loadings and scores; two-dimensional t-SNE and UMAP maps coloured by grade and by date; cosine-similarity and SAM matrices (2255 × 2255) with their means within and between grades and dates.',
  why='These unsupervised views show whether the leaves group by disease or by something else. Here they group first by date, which warns that date and crop age change the spectrum more than the grade does (Selvaprakash et al., 2026).',
  params=[('PCA input', 'z-scored bands (all leaves)', 'main directions of variation', 'descriptive only, so all leaves are used'),
          ('t-SNE', '2 dimensions, perplexity 30, PCA start, seed 42', 'local neighbourhoods of leaves', 'default perplexity for some thousand points (van der Maaten and Hinton, 2008)'),
          ('UMAP', '15 neighbours, minimum distance 0.1, seed 42', 'local and some global structure', 'default settings (McInnes et al., 2018)'),
          ('Input of t-SNE and UMAP', 'first 30 PCs (99.998% of variance)', 'noise-reduced spectra', 'common practice; faster and more stable'),
          ('Cosine similarity', 'cos θ of two spectra', 'similarity in shape, 1 = identical', 'ignores overall brightness'),
          ('SAM', 'θ = arccos(cos θ) in radians', 'spectral angle between two leaves', 'Kruse et al. (1993); brightness-independent')]),
'6': dict(
  input='Training leaves: the DSF of each task (Step 5.5) as raw values, the grades and the folds of Step 2.',
  output='18 fitted models (9 per task: SVM, RF, k-NN, PLS-DA, DNN-F1, DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto) with their selected features and settings; the model of each task chosen by the inner score (A: DNN-F1, inner 0.909; B: ResNet18, 0.454). Model files in the folder "models".',
  why='Several model families are compared because no single family is best for every data set: kernel (SVM), tree ensemble (RF), distance (k-NN), linear latent variable (PLS-DA) and neural networks. The model is chosen by the inner score before the test leaves are touched, so the test result is an honest estimate (Cawley and Talbot, 2010). Class imbalance is handled inside every model.',
  params=[('SFFS', 'floating forward, 1–15 features, macro-F1 of pooled out-of-fold predictions', 'which DSF features each ML model uses', 'Tian et al. (2021); Forman and Scholz (2010)'),
          ('Grid search', 'SVM C, γ; RF max_features, min_samples_leaf; k-NN k, weights; PLS 1–15 components', 'model settings', 'small grids around the usual defaults'),
          ('Class weights', 'w_c = N / (K · n_c)', 'larger penalty for errors on rare classes', 'balanced weights (Nguyen et al., 2023)'),
          ('Random oversampling', 'every class up to the largest, training part only', 'equal class sizes for k-NN and PLS-DA', 'Batista et al. (2004); test leaves stay real'),
          ('Network optimiser', 'AdamW 6e-4, weight decay 1e-5, cosine to 1e-6', 'speed and stability of learning', 'settings of Ma et al. (2026)'),
          ('Epochs / patience / batch', '300 / 60 / 32', 'length of training and early stopping', 'Ma et al. (2026)'),
          ('Label smoothing / gradient clip', '0.01 / 1.2', 'over-confidence and exploding updates', 'Ma et al. (2026)'),
          ('Pseudo-image', '4 × 4 (k = ⌈√p⌉), empty cells 0, enlarged to 32 × 32', 'input of the image networks', 'Ma et al. (2026) reshape spectra to 2-D; 32 × 32 is the smallest input of the stride-32 networks (own deviation)')]),
'7': dict(
  input='The 684 test leaves (15 plots), their DSF values and grades, and the 18 fitted models of Step 6.',
  output='Confusion matrices, OA, BA, macro-F1, MCC, kappa, per-class precision, recall and F1, sensitivity, specificity and AUC (Task A), within-one-grade accuracy, QWK, MAE and macro-averaged MAE (Task B), 95% plot-bootstrap CIs, results by leaf position, stage, date, variety and spray block, low-severity check, per-class F1 of every model and F1 by date with linear trends.',
  why='With unequal classes, overall accuracy hides poor results on rare classes; macro-F1, balanced accuracy and MCC give each class equal weight (Sokolova and Lapalme, 2009; Chicco and Jurman, 2020). The F1 of each class shows which class fails. Grades are ordered, so near misses are measured with within-one-grade accuracy, QWK and macro-averaged MAE (Cross et al., 2024; Baccianella et al., 2009).',
  params=[('Main metric', 'macro-F1', 'mean F1 of all classes', 'equal weight to every class (imbalanced data)'),
          ('Per-class F1', '2 × precision × recall / (precision + recall) of each class', 'how well one class is found without false alarms', 'shows the classes a model misses'),
          ('BA / MCC', 'mean recall; Matthews (Gorodkin R_K for 6 classes)', 'balanced performance', 'not inflated by the majority class'),
          ('QWK / within one / AMAE', 'quadratic kappa; |error| ≤ 1 grade; mean MAE per grade', 'size of grade errors', 'grades are ordered'),
          ('Confidence interval', '2000 resamples of whole test plots', 'uncertainty of macro-F1', 'leaves of a plot are not independent (cluster bootstrap, Field and Welsh, 2007)'),
          ('Baseline', 'always the training majority class', 'score without learning', 'shows the real gain of each model'),
          ('F1 by date', 'per-class and macro-F1 on each measurement date; linear trend over days', 'how detection improves as disease develops', 'as F1 by days after inoculation (Tomaszewski et al., 2023)')]),
}

# ------------------------------------------------------------------ model architectures (Step 6)
ARCH_HEAD = ['Model', 'Original design', 'Structure used here', 'Input (Task A / B)', 'Changed for this data set', 'Parameters (A / B)', 'Final settings (A / B)']
ARCH = [
 ['SVM', 'Support-vector classifier with RBF kernel (Cortes and Vapnik, 1995)', 'RBF kernel; one-vs-one for six grades', 'SFFS subset, z-scored: 10 / 11 features', 'balanced class weights; scaler fitted on training leaves only', 'support vectors (data-dependent)', 'C 1, γ 0.1 / C 1, γ scale'],
 ['RF', 'Random forest of decision trees (Breiman, 2001)', '500 trees, majority vote', 'SFFS subset, raw values: 10 / 8', 'balanced class weights', '500 trees', 'max_features √p, min leaf 1 / same'],
 ['k-NN', 'Nearest-neighbour vote', 'Euclidean distance in z-scored space', 'SFFS subset, z-scored: 11 / 6', 'random oversampling of the training part (after scaling)', 'stores training leaves', 'k 5, uniform / same'],
 ['PLS-DA', 'PLS regression on class indicators (Barker and Rayens, 2003; Wold et al., 2001)', 'PLS on one-hot classes; class = largest predicted value', 'SFFS subset, z-scored: 8 / 9', 'random oversampling; internal PLS scaling off (scaled before)', 'components × features', '2 / 9 components'],
 ['DNN-F1', 'Fully connected network of the methodology (feature-level fusion)', 'Dense 64 → BN → ReLU → Dropout 0.3 → Dense 32 → BN → ReLU → Dropout 0.3 → Dense K', 'DSF vector, z-scored: 16 / 15', 'K = 2 / 6 outputs; class-weighted loss', '3,426 / 3,494', 'best epoch 124 / 226'],
 ['DT-EDNet', 'Dual-transformer network for early rice-blast detection (Ma et al., 2026)', '3 × 3 conv embedding (128 ch) → SE block → kernel-transformer block (conv + BN + GELU + CBAM, residual) → 16 tokens + class token + position embedding → 4 transformer layers (4 heads, FFN 256, pre-norm, dropout 0.03) → LayerNorm → linear head', '4 × 4 pseudo-image of the DSF (B: 15 values + 1 empty cell)', 'input is a 4 × 4 pseudo-image of leaf features instead of UAV image patches; K = 2 / 6; trained from scratch', '690,357 / 690,873', 'best epoch 12 / 8'],
 ['EfficientNet-B0', 'Image network with MBConv blocks and SE (Tan and Le, 2019)', 'stem 3 × 3 stride 2 → 16 MBConv blocks → 1280 features → linear head', '4 × 4 pseudo-image enlarged to 32 × 32', '1 input channel (not RGB); K outputs; no ImageNet weights; each cell repeated as an 8 × 8 block', '4,009,534 / 4,014,658', 'best epoch 12 / 21'],
 ['ResNet18', 'Residual network (He et al., 2016)', '7 × 7 conv stride 2 + max-pool → 4 stages × 2 basic residual blocks (64-128-256-512) → global pool → linear head', '4 × 4 pseudo-image enlarged to 32 × 32', 'as EfficientNet-B0', '11,171,266 / 11,173,318', 'best epoch 28 / 7'],
 ['ConvNeXt V2-Atto', 'Modern convolutional network with GRN (Woo et al., 2023)', '4 × 4 patch stem stride 4 (40 ch) → 4 stages [2, 2, 6, 2] blocks, depthwise 7 × 7 conv + GRN (40-80-160-320) → linear head', '4 × 4 pseudo-image enlarged to 32 × 32', 'as EfficientNet-B0; 32 × 32 is the smallest input it reduces to 1 × 1', '3,386,762 / 3,388,046', 'best epoch 84 / 13'],
]
ARCH_TEXT = [
 'All nine models receive the same disease-specific feature set (DSF) of Step 5.5 – 16 features for Task A and 15 for Task B – so differences between them come from the model, not from the input. The machine-learning models first choose their own subset of the DSF with SFFS.',
 'The four image networks (DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto) were designed for images, where neighbouring pixels are related. A leaf gives 15–16 numbers, not an image. Following Ma et al. (2026), who reshaped the spectral vector into a pseudo-2-D representation, the DSF is written row by row into a k × k grid with k = ⌈√p⌉ = 4 (the 16th cell of Task B is 0).',
 'EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto halve the image size five times (overall stride 32). A 4 × 4 input would vanish after two halvings, so the pseudo-image is enlarged to 32 × 32 by nearest-neighbour repetition (each value becomes an 8 × 8 block): the information is unchanged, and the last stage still has a 1 × 1 map. This is a declared deviation (DEV-6); the original stems were kept.',
 'All networks have one input channel (the pseudo-image is not a colour image), K = 2 (Task A) or 6 (Task B) outputs, and were trained from scratch (no ImageNet weights), because natural-image features do not apply to a grid of spectral features.',
 'Class imbalance: every network uses cross-entropy weighted by w_c = N / (K · n_c), computed on the 1045 network-fitting leaves (Task A healthy 2.065, diseased 0.660; Task B up to 3.706 for grade 9), with label smoothing 0.01. The epoch with the highest validation macro-F1 (526 leaves of 11 plots) is kept.',
 'Size matters: DNN-F1 has about 3,400 weights, DT-EDNet about 0.69 million and ResNet18 about 11.2 million, against 1045 fitting leaves. Most large networks reach their best validation score within 7–28 epochs (ConvNeXt V2-Atto, Task A: 84) and then overfit; early stopping (patience 60) keeps the best epoch. That the 3,400-weight DNN-F1 and the 11-million-weight ResNet18 reach similar test scores shows that the information in 16 features, not the size of the network, limits the result.',
]

def arch_training():
    import pickle
    rows = []
    for t in 'AB':
        for m in ['DNN-F1', 'DT-EDNet', 'EfficientNet-B0', 'ResNet18', 'ConvNeXt V2-Atto']:
            o = pickle.load(open(os.path.join(HERE, 'out', f'nn_{t}_{m}.pkl'), 'rb'))
            rows.append([t, m, o['epochs_run'], o['best_epoch'], f"{o['best_val']:.3f}", f"{o['seconds'] / 60:.1f}"])
    return ['Task', 'Network', 'Epochs run', 'Best epoch', 'Validation macro-F1', 'Training time (min, 4 CPUs)'], rows

# ------------------------------------------------------------------ new results
def per_class(t):
    return pd.read_csv(os.path.join(NEW, f'per_class_{t}.csv'))
def by_date(t):
    return pd.read_csv(os.path.join(NEW, f'f1_by_date_{t}.csv'))
def trend(t):
    return pd.read_csv(os.path.join(NEW, f'f1_trend_{t}.csv'))
TOP = {'A': ['WRI', 'HI', 'REP', 'RR', 'NWI-2', 'DWSI-2'], 'B': ['REP', 'RSI_best', 'RVSI', 'RR', 'ARI', 'PSSRb']}
IDX_DESC = {'WRI': 'White Rust Index, NDSI(780, 830 nm) (Step 5.3)', 'HI': 'healthy index (R534 − R698)/(R534 + R698) − 0.5 R704 (Mahlein et al., 2013)', 'REP': 'red-edge position, nm (Step 4)',
            'RR': '1/R700 (Mustafa et al., 2023)', 'NWI-2': 'water index (R970 − R850)/(R970 + R850) (Babar et al., 2006)', 'DWSI-2': 'disease–water stress index R1660/R550 (Apan et al., 2004)',
            'RSI_best': 'best ratio index (Step 5.3)', 'RVSI': '(R712 + R752)/2 − R732 (Merton and Huntington, 1999)', 'ARI': '1/R550 − 1/R700 (Gitelson et al., 2001)', 'PSSRb': 'R800/R635 (Blackburn, 1998)'}

# ------------------------------------------------------------------ discussion and conclusion
DISCUSSION = [
 ('Detection of white rust from one leaf spectrum',
  ['The chosen Task A model (DNN-F1) detected diseased leaves of new plots with macro-F1 0.830 (95% CI 0.726–0.888), balanced accuracy 0.866, sensitivity 0.856, specificity 0.876 and AUC 0.938, against a baseline macro-F1 of 0.429. The F1 of the two classes (healthy 0.758, diseased 0.903) shows that both classes are found, not only the frequent diseased class. This level agrees with leaf-level detection studies of other leaf diseases with ASD spectra, e.g. Chen et al. (2023) for tobacco viruses and Tian et al. (2021) for rice blast at the mild stage.',
   'The spectral basis is clear and agrees with the known physiology of white rust: the red edge moves to shorter wavelengths (REP 709.0 → 701.4 nm from grade 0 to grade 9) and becomes less steep (Dr −16%), red reflectance rises and the absorption features become shallower in the continuum-removed spectra. These are the signs of chlorophyll loss and tissue damage reported for rust and mildew diseases (Mahlein et al., 2010; Cross et al., 2024). In the scatter matrix of the six most important indices (WRI, HI, REP, RR, NWI-2, DWSI-2 for Task A), healthy leaves sit at one end of each index (high WRI, HI and REP) and diseased leaves spread from there towards lower values; the two classes overlap at the healthy end, where most grade-1 leaves lie. No single pair separates the classes completely, which is why a multivariate model is needed – the same conclusion Mahlein et al. (2010) drew from their scatter matrix of indices for sugar-beet diseases.']),
 ('Why exact grades are difficult',
  ['Task B (six grades) reached macro-F1 0.334 with the chosen ResNet18 (baseline 0.066), but 75% of the leaves were placed within one grade and QWK was 0.609. The per-class F1 shows where the problem lies: grade 0 is found well (F1 0.76), grade 1 moderately (0.44), and grades 3–9 poorly (0.12–0.27). Most errors fall between neighbouring grades, as the JM distances predicted before any model was trained (neighbouring grades 0.43–0.89, against 1.93 for grade 0 vs 9).',
   'Three reasons are likely. First, the grade describes the share of the whole leaf area with pustules, while the leaf clip measures a spot about 10 mm across; a leaf of grade 5 can give a spot that looks like grade 1 or grade 9. Second, the visual grade itself has an error of about one class between raters, which Cross et al. (2024) took into account with an off-by-one accuracy (leaf models: 45–52% exact, 79–86% within one class – very close to our 41% and 75%). Third, grade 9 has only 91 training and 35 test leaves. Treating the grade as ordered (within-one accuracy, QWK, AMAE) gives a fairer picture than exact accuracy, and ordinal models are an option for future work (Gutiérrez et al., 2016).']),
 ('Detection improves as the disease develops',
  ['On 11 February most diseased test leaves were grade 1 (44 of 60), and the diseased-class F1 of DNN-F1 was 0.45; from 24 February onward it was 0.93–0.97. The linear trend of the diseased-class F1 rose by 0.016 per day and crossed 0.8 about 14 days after 11 February. The same pattern – low F1 in the first days after inoculation, rising as symptoms develop, with a trend line crossing F1 = 0.8 – was reported by Tomaszewski et al. (2023) for tomato diseases. For white rust this means the leaf spectrum is reliable once pustules cover a few percent of the leaf, but the earliest, grade-1 stage is harder (70% of grade-1 test leaves detected).',
   'The healthy-class F1 did not rise over time (0.71 on the first and last date). Healthy leaves late in the season are older and partly senescent, so their spectrum moves towards that of diseased leaves; this is also why the t-SNE and UMAP maps group the leaves first by date. Separating disease from crop age is therefore the main challenge for field use.']),
 ('Handling the class imbalance',
  ['Diseased leaves outnumber healthy ones 3.1 to 1 in the training data, and grade 9 is the rarest grade. Every model corrected for this inside the training data only: balanced class weights (SVM, RF, networks) or random oversampling (k-NN, PLS-DA). The test leaves were never resampled, so the test scores describe the real class mix (Cuenca-Romero et al., 2024). Macro-F1, balanced accuracy and MCC were used because overall accuracy would reward a model that ignores the minority class (Sokolova and Lapalme, 2009; Chicco and Jurman, 2020); the majority-class baseline shows this clearly (Task A OA would be 0.75 with no learning, but macro-F1 only 0.43).']),
 ('Machine learning versus deep learning',
  ['The networks did not clearly beat the machine-learning models. In Task A, SVM (0.829), RF (0.826), DNN-F1 (0.830) and ResNet18 (0.865) lie within each other\'s confidence intervals; in Task B the random forest gave the highest test macro-F1 (0.393), above the chosen ResNet18 (0.334), but the intervals overlap. With 16 features per leaf there is no spatial pattern for the image networks to learn: the pseudo-image only arranges the features in a grid. Image networks are expected to help with UAV images, where real spatial structure (pustule patterns, canopy texture) exists, as in Ma et al. (2026).',
   'The model was chosen by the inner score before the test, not by the test score. Choosing the test winner afterwards would overstate the result (Cawley and Talbot, 2010); the small difference between inner and test scores for Task A (0.909 vs 0.830) is the expected optimism of the selection.']),
 ('Limitations',
  ['One season and one site; four measurement dates; one spectrum per leaf; visual grades of the whole leaf against a spot measurement; the date and crop age are partly confounded with disease (late dates have more severe leaves). The red-edge position by the maximum-derivative method has two peaks (about 703 and 712 nm), which makes REP jump between them (Cho and Skidmore, 2006). The 2026-27 season (more dates, UAV images, tagged plants) is designed to address these points.']),
]
CONCLUSION = [
 'A single ASD leaf-clip spectrum detects white rust on mustard leaves of new plots reliably: the chosen model (DNN-F1) reached macro-F1 0.830, balanced accuracy 0.866 and AUC 0.938, with F1 0.758 for healthy and 0.903 for diseased leaves.',
 'White rust is seen in the spectrum mainly as a blue shift of the red edge (7.6 nm from grade 0 to 9), higher red reflectance and shallower chlorophyll and water absorptions. The selected feature set is dominated by first-derivative bands of the green, red edge, 970-nm water feature and SWIR, plus the water-band position of continuum removal and the new White Rust Index.',
 'Exact grades are difficult (macro-F1 0.334), but three of four leaves are placed within one grade (QWK 0.609). Neighbouring grades overlap spectrally (JM 0.43–0.89), and the visual grade of the whole leaf does not match the spot measured by the clip.',
 'Detection improves as the disease develops: the diseased-class F1 rose from 0.45 on 11 February (mostly grade 1) to 0.93–0.97 later; the trend crossed F1 = 0.8 about two weeks after the first date.',
 'Class imbalance was handled inside each model on the training data only, and models were judged with macro-F1, per-class F1, balanced accuracy and MCC; every model was far above the majority-class baseline.',
 'Machine learning (SVM, RF) performed as well as the deep networks on 15–16 features; the networks are expected to add value with UAV images. For the 2026-27 season: more early dates, the same split by plot, ordinal treatment of grades, and separation of disease from crop age.',
]
CONCLUSION_SHORT = ['Leaf spectrum detects white rust on new plots: macro-F1 0.830, BA 0.866, AUC 0.938 (F1 healthy 0.76, diseased 0.90).',
                    'Main signs: red-edge blue shift 7.6 nm, higher red reflectance, shallower absorptions.',
                    'Exact grades are hard (macro-F1 0.334) but 75% are within one grade (QWK 0.61).',
                    'Detection improves with disease development: diseased F1 0.45 (11 Feb) → 0.93–0.97.',
                    'Imbalance handled inside each model; per-class F1 and macro-F1 used; all models ≫ baseline.',
                    'SVM / RF ≈ networks on 16 features; networks expected to help with UAV images.']
DISCUSSION_SHORT = [('Detection', 'Both classes found (F1 0.76 / 0.90); red-edge shift and shallower absorptions agree with rust physiology (Mahlein et al., 2010).'),
                    ('Grades', 'Neighbouring grades overlap (JM 0.43–0.89); spot vs whole-leaf grade; similar to Cross et al. (2024): 45–52% exact, 79–86% within one class.'),
                    ('Time', 'F1 rises as symptoms develop, as in Tomaszewski et al. (2023); grade 1 is the hardest (70% detected).'),
                    ('Imbalance', 'Class weights / oversampling on training leaves only; macro-F1 and per-class F1 instead of accuracy (Sokolova and Lapalme, 2009).'),
                    ('Models', 'SVM, RF and networks within each other\'s CIs; 16 features have no spatial pattern for image networks.'),
                    ('Limits', 'One season, four dates, date and crop age partly confounded with disease.')]
