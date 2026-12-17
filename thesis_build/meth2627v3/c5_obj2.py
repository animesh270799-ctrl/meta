from c_lib import *


def add():
    h1('7. Objective 2 – Detection and severity discrimination through artificial intelligence-based multimodal data fusion')
    p('Objective 2 builds and compares predictive models on the post-symptomatic subplot-dates: 1320 from the 33 training plots for fusion, tuning and training, 600 from the 15 test plots for the single final test. '
      'All 15 sensor sets – the 4 single cameras and their 11 combinations – are modelled for the three tasks. Their inputs are the features selected in Objective 1 on the training plots, joined at feature level (Step 2.2). '
      'Models: SVM/SVR, random forest, k-NN and PLS-DA/PLSR, each with SFFS (Step 2.3) and grid search (Step 2.4); DNN-F1 for all 15 sets and DNN-F2 for the 11 fused sets (Step 2.5); DT-EDNet and its three comparison networks for Tasks A and B (Step 2.6).')
    myfig('models', 'g11_models.png', 'Model families, inner validation and test of Objective 2 (left); arrangement of the selected features as a pseudo-image for the networks (right, schematic).')
    P = 'Objective 2'

    h2('Activity 2.1 – Tasks and sensor sets')
    step('2.1', 'Three tasks and 15 sensor sets', part=P,
         what='Task A: healthy vs diseased; Task B: DI class; Task C: DI (%). Sensor sets: four single cameras, six pairs, four triplets and all four cameras.',
         why='The objective asks which camera or combination works best; all combinations are tested on the same plots so that differences are due to the cameras.',
         do=['S1 HS, S2 MS, S3 RGB, S4 TIR; S5 HS+MS, S6 HS+RGB, S7 HS+TIR, S8 MS+RGB, S9 MS+TIR, S10 RGB+TIR; S11 HS+MS+RGB, S12 HS+MS+TIR, S13 HS+RGB+TIR, S14 MS+RGB+TIR; S15 all four.',
             'Tabulate class counts of Tasks A and B on the training and test plots.'],
         check=['Class counts table; classes with < 5% merged (Step A5).'],
         out='Task × sensor-set matrix → 2.2.',
         papers=[('Maimaitijiang et al. (2020)', 'Soybean yield from UAV RGB, multispectral and thermal cameras (method support); PLSR, random forest, SVR and DNN-F1 run on every single camera and every camera combination, DNN-F2 on the two- and three-camera combinations; 70% training and 30% test samples.', 'All single cameras and all combinations modelled with the same models and split.'),
                 ('Tian et al. (2021)', 'Rice leaf blast; infected vs healthy leaves classified separately at the asymptomatic, early and mild stages.', 'Detection task (Task A).'),
                 ('Feng et al. (2022)', 'Wheat powdery mildew; models from each single data source (indices, temperature, texture) compared with fused sources.', 'Single cameras and their combinations compared.'),
                 ('Abdulridha et al. (2023)', 'Wheat stem rust; drone hyperspectral data of 960 plots classified into four severity classes (healthy, mild, moderate, severe) and mild vs healthy (88%).', 'Detection plus severity classes.'),
                 ('Mahlein et al. (2019)', 'Fusarium head blight; SVM on each sensor alone and on every combination of thermal, fluorescence and hyperspectral parameters (seven data sets).', 'Every single sensor and every combination compared.')])

    h2('Activity 2.2 – Feature-level fusion of the selected camera features')
    rows = [['Fusion level', 'What is joined', 'Used here', 'Step', 'Research papers'],
            ['Data (pixel) level – early fusion', 'raw images or bands of the cameras', 'not used – disease severity is scored per plot and subplot (Step A3); pixel-level ground truth cannot be collected', '—', 'Samadzadegan et al. (2025)'],
            ['Feature level', 'selected features of the cameras in one input table', 'yes – ML models and DNN-F1', '2.2–2.5', 'Feng et al. (2022); Samadzadegan et al. (2025)'],
            ['Intermediate level', 'learned representation of each camera inside one network', 'yes – DNN-F2', '2.5', 'Maimaitijiang et al. (2020)'],
            ['Decision (model) level – late fusion', 'predictions of one model per camera', 'yes – voting and stacking', '2.5.1', 'Feng et al. (2020); Fei et al. (2023); Ouhami et al. (2021)']]
    tab('fusionlevels', rows=rows, caption='Fusion levels and where each is used.', widths=[1900, 2200, 2700, 800, 2000], size=15)
    step('2.2', 'Feature-level fusion of the camera feature sets selected in Objective 1', part=P,
         data='33 training plots only (1320 subplot-dates per camera).',
         what='The disease-specific feature sets of the cameras, selected once on the training plots in Objective 1 (Step 1.6.5), are joined for each of the 15 sensor sets; VIF < 10 is applied again to the joined set on the training plots.',
         why='Each sensor set needs one input table; joining features of different cameras creates new collinearity, which VIF removes. No new selection is needed because the camera feature sets were already chosen on the training plots only, and no new scaling is needed because every column is already a z-score (Step D3), as the fusion studies scaled features once before joining them (Feng et al., 2020; Huang et al., 2020).',
         do=['Take the DSF of each camera and task from Step 1.6.5 (training plots).', 'For each sensor set, join the DSFs of its cameras by subplot code and date: the joined columns are the z-scores of Step D3 (worked example in Step D3), so all cameras are already on one scale and nothing is scaled again.', 'Remove the feature with the largest VIF until all VIF < 10 (training plots; VIF is the same on raw or z-scored values).', 'Test samples: compute the same features with the wavelengths and formulas fixed on the training plots and z-score them with the stored D3 constants.'],
         check=['One input table for each of the 15 sensor sets × 3 tasks; no step used the test plots.'],
         out='Inputs of every model → 2.3–2.6.',
         q='Why not select again here? → The Objective 1 selection already used only the 33 training plots, so its feature sets can be used as they are; only the joining of cameras is new.',
         papers=[('Feng et al. (2020)', 'Rice leaf diseases identified from multisource spectral data; fusion of the sources compared with single sources, including decision-level fusion that combined single-model predictions by majority voting.', 'Fusion compared with single sources; feature-level fusion chosen here.'),
                 ('Maimaitijiang et al. (2017)', 'Soybean phenotyping: features from UAV RGB, multispectral and thermal sensors fused to estimate biochemical and biophysical parameters with extreme learning regression and other models.', 'The same three UAV cameras fused at feature level.'),
                 ('Moshou et al. (2005)', 'Wheat yellow rust: hyperspectral reflectance (450–900 nm) and multispectral fluorescence images of the same plants fused with Kohonen self-organising maps for early detection under field conditions.', 'Fusion of two optical sensors for disease detection.'),
                 ('Samadzadegan et al. (2025)', 'Review of more than 950 multi-sensor and multi-platform remote-sensing fusion studies: feature-level fusion was the most common approach, ahead of pixel-level and decision-level fusion.', 'Feature-level fusion of the camera feature sets.'),
                 ('Ma et al. (2026)', 'Rice blast; feature selection and model training on the 2023 data only; testing on independent 2024 data.', 'Features chosen on the training data and used unchanged for the models.'),
                 ('Feng et al. (2022)', 'Wheat powdery mildew; vegetation indices, thermal temperature parameters and texture features fused at feature level; PLSR, random forest and SVR compared.', 'Feature-level fusion by concatenation.'),
                 ('Liu et al. (2024)', 'Wheat powdery mildew; spectral, texture and canopy-temperature features fused after Pearson correlation and recursive feature elimination.', 'Same fusion level after selection.'),
                 ('Huang et al. (2020)', 'Wheat Fusarium head blight; spectral bands, colour and texture features, each screened on its own, fused for severity diagnosis; spectral + colour fusion was best (PSO-SVM, 92% on the prediction set).', 'Features selected within each group, then fused at feature level.'),
                 ('Mustafa et al. (2023)', 'Wheat Fusarium head blight; the selected features of the hyperspectral, fluorescence and phenotyping data were fused after VIF < 10 and ML-SFFS chose the combination; two to three kinds of features were optimal for asymptomatic detection (87.04%).', 'Per-sensor selected features joined, VIF, then SFFS (Step 2.3).')])

    h2('Activity 2.3 – Machine-learning models')
    step('2.3', 'Sequential floating forward selection', part=P,
         what='For each ML model, SFFS adds the feature that most improves the GroupKFold(3) score and after each addition tries to remove one; the subset with the best score (at most 15 features) is kept.',
         why='Each model may need a different, smaller subset of the DSF.',
         do=['Input: the joined z-scores of Step 2.2; no scaler inside the folds (the single z-score of Step D3 is already applied). Criterion: macro-F1 (Tasks A, B) or negative RMSE (Task C); folds of Step D2.', 'Record the best subset of each size up to 15; keep the best one.',
             'Stability check for the best model of each task (Step 2.8): repeat SFFS over 100 random GroupKFold(3) divisions of the training plots; report how often each feature is selected and whether the most frequent subset equals the chosen one.'],
         check=['Subset and inner score of every model × sensor set × task.'],
         out='Feature subsets → 2.4.',
         papers=[('Tian et al. (2021)', 'Rice leaf blast; SFFS wrapped around LDA, k-NN and SVM found optimal combinations of 2–4 features (SVM-SFFS best); 4-fold cross-validation repeated 100 times, the most frequently selected combination retained.', 'SFFS wrapped around each model; selection frequency over 100 repetitions for the best model.'),
                 ('Lv et al. (2023)', 'Southern corn leaf blight; RELIEF-F followed by SFFS determined the optimal feature combination; models evaluated by overall accuracy and macro-F1 (SVM, 4-fold cross-validation repeated 100 times).', 'SFFS after Relief-F and VIF; macro-F1 reported.'),
                 ('Mustafa et al. (2023)', 'Wheat Fusarium head blight; ML-SFFS with k-NN, random forest and SVM (mlxtend) on the VIF-screened features of three sensors; the k-NN model was best for severity (R² 0.92).', 'SFFS wrapped around k-NN, random forest and SVM on fused sensor features.'),
                 ('Shafiee et al. (2021)', 'Wheat yield from UAV multispectral bands and indices (method support); sequential forward selection wrapped around SVR chose the best feature subset, compared with LASSO.', 'Sequential selection wrapped around SVR (Task C).')])
    step('2.4', 'Models, tuning grids and final fit', part=P,
         what='SVM/SVR, random forest, k-NN and PLS-DA/PLSR are tuned by grid search with the same inner folds, refitted on all 33 training plots and used once on the test plots.',
         why='Classical models are the reference for the networks and are used in most disease studies.',
         do=['Inputs: the z-scores of the SFFS subset (Step D3); no scaler in the model pipeline and PLS with its own scaling switched off (scale = False); random forest is unaffected by scaling.', 'Grid search on the SFFS subset (GroupKFold(3)).', 'Refit the best setting on all training samples.', 'Predict the 600 test samples once (z-scored with the stored D3 constants) and save the model, subset, predictions and the constants file needed for new data.'],
         check=['Model files and test predictions for 4 models × 15 sets × 3 tasks.'],
         out='ML predictions → 2.7.',
         papers=[('Tian et al. (2021)', 'Rice leaf blast; SVM (RBF) C and γ by grid search; k-NN and LDA as the other criterion models; 4-fold cross-validation repeated 100 times.', 'SVM C and γ tuned by grid search with cross-validation.'),
                 ('Chen et al. (2023)', 'Tobacco viruses; SVM penalty C and the number of random-forest trees chosen by grid search with cross-validation in the training set only (random 8:2 split); test set used once.', 'Grid search inside the training data; test used once.'),
                 ('Bijlwan et al. (2025)', 'Wheat yellow rust and powdery mildew; model settings tuned by grid search with 3-fold cross-validation inside the 70% training set.', 'Grid search inside the training data.'),
                 ('Abdulridha et al. (2023); Yuan et al. (2025)', 'Wheat stem rust: QDA, random forest, decision tree and SVM on UAV hyperspectral bands and indices (random forest best, 85%; 70:30, 10 runs); rice bacterial blight: random forest, SVM and k-NN on UAV features.', 'Random forest, SVM and k-NN on UAV data.'),
                 ('Zhang et al. (2012); Mandal et al. (2023); Krishna et al. (2014)', 'Wheat powdery mildew: PLSR of the disease index (7 components) and Fisher discriminant of damage levels; rice blast: PLS, random forest, MARS and SVM for severity regression and classification; wheat yellow rust (IARI): full-spectrum PLSR of disease severity.', 'PLS-DA / PLSR among the models.')])
    rows = [['Model', 'Grid (GroupKFold(3))', 'Disease papers'],
            ['SVM / SVR (RBF)', 'C ∈ {0.1, 1, 10, 100}; γ ∈ {0.001, 0.01, 0.1, scale}; ε ∈ {0.1, 0.5}', 'Tian et al. (2021); Lv et al. (2023); Yuan et al. (2025)'],
            ['Random forest', '500 trees; max_features ∈ {sqrt, 0.3}; min_samples_leaf ∈ {1, 3, 5}', 'Abdulridha et al. (2023); Liu et al. (2024); Yuan et al. (2025)'],
            ['k-NN', 'k ∈ {3, 5, 7, 9, 11}; uniform or distance weights', 'Tian et al. (2021); Yuan et al. (2025)'],
            ['PLS-DA / PLSR', '1–15 components', 'Zhang et al. (2012); Mandal et al. (2023); Krishna et al. (2014)']]
    tab('mlgrid', rows=rows, caption='Machine-learning models and tuning grids.', widths=[1800, 4600, 3200], size=16)

    h2('Activity 2.4 – Deep-learning models')
    step('2.5', 'Feature-fusion networks: input-level (DNN-F1) and intermediate-level (DNN-F2)', part=P,
         data='Fitted on 22 training plots; early stopping on the 11 validation plots; test plots used once.',
         what='DNN-F1 takes the joined feature vector of a sensor set (input-level fusion). DNN-F2 gives each camera its own sub-network and joins their outputs in a concatenation layer (intermediate-level fusion), exactly as Maimaitijiang et al. (2020). Both are trained for Tasks A, B and C; DNN-F2 only for the 11 sensor sets with two or more cameras.',
         why='Tests whether a neural network gains over the ML models on the same Objective 1 features, and whether learning each camera separately before joining (DNN-F2) helps more than joining at the input (DNN-F1).',
         do=['DNN-F1: two hidden layers (64 and 32 units), batch normalisation, ReLU, dropout 0.3; softmax (Tasks A, B) or linear output (Task C).',
             'DNN-F2: one sub-network per camera (dense 32 units, batch normalisation, ReLU, dropout 0.3) on that camera\'s selected features; outputs joined by a concatenation layer, dense 32 units, output layer.',
             'Inputs: the z-scores of Step D3 (DNN-F1 gets the joined z-scores of the set; each DNN-F2 sub-network gets the z-scores of its own camera); no new scaling – the batch normalisation layers are part of the network, not a data step. AdamW and the schedule of Step 2.6; early stopping on the 11 validation plots; best epoch kept.'],
         check=['Learning curves saved; best epoch recorded.'],
         out='DNN-F1 and DNN-F2 predictions → 2.7.',
         papers=[('Patil and Kumar (2022)', 'Rice-Fusion: CNN image features fused with agro-meteorological sensor (IoT) data for rice disease diagnosis, because a single modality may not be accurate.', 'Separate branches for different data sources fused inside the network.'),
                 ('Maimaitijiang et al. (2020)', 'Soybean yield from UAV RGB, multispectral and thermal cameras (method support); DNN-F1 joined all features at the input, DNN-F2 had one sub-network per modality joined by a concatenation layer (ReLU, dropout, batch normalisation); DNN-F2 was used only for camera combinations and consistently beat DNN-F1 (best R² 0.720).', 'Same two fusion levels and architecture; DNN-F2 only for the fused sensor sets.'),
                 ('Deng et al. (2024)', 'Wheat stripe rust; RustQNet gave UAV RGB, multispectral and index images each its own encoder and fused them inside the network to estimate the DI (R² 0.80 for three modalities, better than one or two).', 'One branch per camera fused inside the network, and regression of the DI.'),
                 ('Liu et al. (2020)', 'Wheat Fusarium head blight; a neural network classifier on UAV hyperspectral bands, indices and texture.', 'Neural network on selected UAV features.'),
                 ('Martínez-Martínez et al. (2018)', 'Bean angular leaf spot; PCA followed by an artificial neural network estimated severity from leaf reflectance (R² up to 0.87).', 'Network regression of severity.')])
    step('2.5.1', 'Model-level (decision-level) fusion of the single-camera models', part=P,
         data='33 training plots: out-of-fold predictions from GroupKFold(3) by plot; 15 test plots used once.',
         what='For every fused sensor set, one model is trained for each camera on that camera\'s own feature set (Steps 2.3–2.4), and only their predictions are combined: (1) majority voting of the predicted classes; (2) soft voting – mean of the class probabilities (Tasks A, B) or of the predicted DI (Task C); (3) stacking – a second-level model learns how to combine the camera predictions.',
         why='Decision-level fusion is the third classic fusion level besides data-level and feature-level fusion. It keeps each camera\'s model separate, so a camera that is missing or noisy on a date affects only its own vote, and it shows whether combining decisions is as good as combining features (Step 2.2) or learning a joint representation (DNN-F2, Step 2.5).',
         do=['Camera models: for each camera, the best ML model of Step 2.4 on its own DSF (single-camera sets S1–S4), using the z-scores of Step D3.',
             'Out-of-fold predictions: for every training sample, the prediction of each camera model fitted on the other two GroupKFold(3) folds (no sample is predicted by a model that saw its plot).',
             'Majority voting (Tasks A, B): equal votes; the class predicted by most cameras of the set; a tie is broken by the highest mean probability.',
             'Soft voting: unweighted mean of the probabilities (Tasks A, B) or of the predicted DI (Task C).',
             'Stacking: second-level model trained on the out-of-fold predictions of the camera models – multinomial logistic regression for Tasks A and B, ridge regression for Task C – tuned by GroupKFold(3) by plot; its inputs are class probabilities (0–1) or predicted DI (%) of the cameras, which are already on one scale and are not z-scored again.',
             'Refit the camera models on all 33 training plots, apply the second-level rule to their test-plot predictions once, and compute the metrics of Step 2.7 for the 11 fused sensor sets.',
             'Compare decision-level, feature-level (Step 2.4) and intermediate fusion (DNN-F2) on the same test plots; fusion gain = fused set − best single camera.'],
         settings=['Second-level learners: logistic regression (C by GroupKFold(3)) and ridge regression (α by GroupKFold(3)); equal voting weights.'],
         check=['Out-of-fold predictions only for training the second-level model; no test plot used before the final test.'],
         out='Decision-level fusion results for the 11 fused sensor sets → 2.7, 2.8.',
         alt='A Bayesian decision rule (Lu et al., 2025) can replace soft voting when calibrated probabilities are available.',
         q='What is the difference between feature-, intermediate- and decision-level fusion? → Feature-level joins the camera features into one input (Step 2.2); intermediate fusion learns a separate representation for each camera inside one network and joins them (DNN-F2); decision-level fusion trains a model per camera and combines only their predictions by voting or stacking (Maimaitijiang et al., 2020; Ouhami et al., 2021).',
         papers=[('Maimaitijiang et al. (2020)', 'Soybean yield from UAV RGB, multispectral and thermal data; multimodal fusion can be done at data level (early fusion), feature level and decision level (late fusion), and within a network at input-level or intermediate-level features.', 'The three fusion levels compared in this study.'),
                 ('Ouhami et al. (2021)', 'Review of computer vision, IoT and data fusion for crop disease detection: in decision (late) fusion the data of each sensor are processed separately to reach preliminary decisions, which are combined in a second stage.', 'One model per camera, decisions combined afterwards.'),
                 ('Feng et al. (2020)', 'Rice leaf diseases from three spectral datasets (hyperspectral imaging, mid-infrared, LIBS): decision-level fusion by majority voting with equal weights – the value predicted by two or three of the single-dataset models was the final prediction, otherwise the sample was unidentified.', 'Majority voting with equal votes.'),
                 ('Fei et al. (2023)', 'Wheat yield from UAV RGB, multispectral and thermal sensors: stacking ensemble with base learners including ridge regression and random forest and ridge regression as the second-level learner.', 'Stacking with a ridge second-level learner (Task C).'),
                 ('Lu et al. (2025)', 'Litchi downy blight from hyperspectral and environmental data: a feature-level fusion network compared with a classical decision-level (Bayesian) fusion over two seasons.', 'Decision-level fusion compared with feature-level fusion on the same data.'),
                 ('Samadzadegan et al. (2025)', 'Review of more than 950 remote-sensing fusion studies: fusion at pixel, feature and decision levels; feature-level fusion most common.', 'Decision-level fusion as the alternative to the feature-level approach.')])
    step('2.6', 'Pseudo-image networks: Dual Transformer Early Detection Network and its comparison networks', part=P,
         what='The selected features are arranged as a k × k pseudo-image and classified (Tasks A and B) by DT-EDNet, EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto with identical settings.',
         why='DT-EDNet is the network of the core reference paper; the three others are its comparison networks.',
         do=['Pseudo-image side k = ⌈√p⌉ (at least 3) for p features; the cells hold the z-scores of Step D3 in group order (OW, VI, texture, then the other cameras); empty cells 0 (= the training mean of a z-score); no further scaling.',
             'DT-EDNet: 3 × 3 convolutional embedding (128 channels) → squeeze-and-excitation → one kernel transformer block with CBAM and four token transformer blocks (4 heads) → class token, LayerNorm, linear head.',
             'Training: AdamW (6 × 10^{−4}, weight decay 10^{−5}), cosine schedule to 10^{−6}, 300 epochs, batch 32, label smoothing 0.01, gradient clipping 1.2, seed 42; early stopping with patience 60 and minimum improvement 5 × 10^{−5}; keep the model with the highest validation OA.',
             'Configurations on HS (Ma et al. design): OW, VI, TF, OW + VI, OW + TTFI, OW + VI + TTFI; and the DSFs of the 15 sensor sets.',
             'Module ablation of DT-EDNet: without SE, without the dual transformer group, without both.'],
         check=['All networks trained with identical settings; validation curves saved.'],
         out='Network predictions → 2.7, 2.8.',
         papers=[('Zhang et al. (2019b)', 'Wheat yellow rust detected from very high resolution UAV hyperspectral images with a deep convolutional network built from multiple Inception-ResNet layers.', 'Deep networks on UAV hyperspectral data for a rust disease.'),
                 ('Albattah et al. (2022)', 'Drone system for multiclass plant disease detection with an improved EfficientNetV2-B4 (added dense layers at the end of the architecture).', 'EfficientNet as a comparison network for disease classes.'),
                 ('Ma et al. (2026)', 'Rice blast; DT-EDNet compared with EfficientNet, ResNet18 and ConvNeXt V2 under identical settings (AdamW 6 × 10^{−4}, weight decay 10^{−5}, cosine to 10^{−6} over 300 epochs, batch 32, label smoothing 0.01, clipping 1.2, patience 60, minimum improvement 5 × 10^{−5}); the input feature vector was reshaped into a pseudo-2D representation; the model with the highest validation OA was kept; feature configurations and module ablation compared.', 'Same networks, settings, model selection, configurations and ablation; validation on whole plots (Step D2).')])
    rows = [['Setting', 'Ma et al. (2026)', 'This study'],
            ['Input', 'feature vector reshaped into a pseudo-2D representation', 'k × k pseudo-image of the selected features'], ['Optimiser, schedule', 'AdamW 6 × 10^{−4}, wd 10^{−5}; cosine to 10^{−6}', 'same'],
            ['Epochs, patience', '300; 60 (min. improvement 5 × 10^{−5})', 'same'], ['Batch, smoothing, clipping', '32; 0.01; 1.2', 'same'], ['Validation set', '10% of the training set', '11 of the 33 training plots (whole plots)'],
            ['Model selection', 'highest validation OA', 'same'], ['Tasks', 'severity classes', 'Tasks A and B']]
    tab('dlset', rows=rows, caption='Network settings of Ma et al. (2026) and of this study.', widths=[2200, 3900, 3500], size=16)

    h2('Activity 2.5 – Evaluation on the test plots')
    step('2.7', 'Test metrics', part=P,
         what='Every model is applied once to the 600 test samples; classification and regression metrics are computed.',
         why='The test plots were never used for selection, tuning or early stopping, so their metrics estimate performance on new plots.',
         do=['Tasks A and B: confusion matrix, overall accuracy (OA), Cohen\'s kappa, precision, recall and F1 of each class, macro-averaged recall and F1; Task A also sensitivity, specificity and the area under the ROC curve (AUC).',
             'Task B also: accuracy within one class (prediction at most one DI class from the observed class) and quadratic weighted kappa, because neighbouring DI classes overlap.',
             'Task C: R², RMSE and the ratio of performance to deviation RPD = SD/RMSE.',
             'Formulas: balanced accuracy = mean of the recalls of the classes (Brodersen et al., 2010); quadratic weighted kappa with disagreement weights w_{ij} = (i − j)^{2}/(K − 1)^{2} for classes i, j of K ordered classes (Cohen, 1968); within-one accuracy = share of predictions at most one class step from the observed class.',
             'Low-severity check: Task A recall for the subplots of DI classes 1 and 3 (0 < DI ≤ 10) and Task C RMSE for subplots with DI ≤ 10, to show whether light infection is detected.',
             'Main metrics: macro-F1 (A, B) and R² (C).'],
         check=['One metric row per model × sensor set × task.'],
         out='Metric table → 2.8–2.10.',
         papers=[('Ma et al. (2026)', 'Rice blast; OA, specificity, precision, recall, F1, kappa, macro-average recall and F1, and per-class precision, recall and F1 on the test set.', 'Same classification metrics.'),
                 ('Liu et al. (2020)', 'Wheat Fusarium head blight; the area under the ROC curve to judge disease detection.', 'AUC for Task A.'),
                 ('Guo et al. (2021); Feng et al. (2022)', 'Wheat yellow rust; wheat powdery mildew: R² and RMSE of disease-index estimation (Feng et al.: R² 0.872 calibration, 0.862 validation for the fused random forest).', 'R² and RMSE for Task C.'),
                 ('Mandal et al. (2023)', 'Rice blast; R², RMSE and RPD of severity models.', 'RPD for Task C.'),
                 ('Cross et al. (2024)', 'Wheat stripe rust; exact severity-class accuracy 45–52% rose to 79–96% when a prediction one class off was accepted.', 'Accuracy within one class reported for Task B.'),
                 ('Abdulridha et al. (2023); Deng et al. (2024)', 'Wheat stem rust: mildly diseased vs healthy plots classified separately (88%); wheat stripe rust: RMSE reported for DI ≤ 10 (5.47) to judge early detection.', 'Low-severity check of Tasks A and C.'),
                 ('Cohen (1968)', 'Weighted kappa: agreement corrected for chance with disagreement weights, so that near misses of ordered classes count less than far misses.', 'Quadratic weighted kappa for the ordered DI classes.'),
                 ('Brodersen et al. (2010)', 'Balanced accuracy = mean of the per-class accuracies (recalls), which does not reward predicting the largest class.', 'Balanced accuracy with unequal class sizes.')])
    tab('metrics_ex', rows=[['', 'Predicted healthy', 'Predicted diseased', 'Metric', 'Value'], ['Observed healthy', '150 (TN)', '30 (FP)', 'OA = (150 + 380)/600', '0.883'], ['Observed diseased', '40 (FN)', '380 (TP)', 'sensitivity = 380/420; specificity = 150/180', '0.905; 0.833'],
                         ['', '', '', 'kappa', '0.73'], ['', '', '', 'macro-F1', '0.86']], caption='Worked example of the Task A metrics (illustrative counts of 600 test samples).', widths=[1800, 1700, 1800, 2700, 1600], size=16)

    h2('Activity 2.6 – Comparison, interpretation and the calendar and crop baseline')
    step('2.8', 'Comparison of sensor sets and models, ablation and Shapley additive explanations', part=P,
         what='Sensor sets and models are ranked by the main metric; the fusion gain is the difference between a fused set and its best single camera; networks are compared on the HS configurations; DT-EDNet modules are ablated; SHAP shows the features used by the best models.',
         why='Answers which camera or combination is best and why.',
         do=['Rank all model × sensor-set results per task.', 'Fusion gain = metric(fused set) − metric(best single camera in it).', 'Drop-one-camera ablation: for the all-camera set S15, remove each camera in turn and record the loss of accuracy of the best model.', 'Network comparison and DT-EDNet ablation (Step 2.6).', 'SHAP of the best ML model of each task.'],
         check=['Ranking table, fusion-gain table, ablation table, SHAP plots.'],
         out='Best camera / combination → conclusions.',
         papers=[('Feng et al. (2022)', 'Wheat powdery mildew; accuracy of the fused model compared with each single data source; random forest regression was stable in multi-source fusion.', 'Fusion gain over single cameras.'),
                 ('Ma et al. (2026)', 'Rice blast; network comparison on feature configurations, DT-EDNet module ablation and SHAP analysis of features.', 'Same comparison, ablation and SHAP.'),
                 ('Deng et al. (2024)', 'Wheat stripe rust; the three-modality model improved R² by 17.65–35.59% over single modalities and by 1.27–6.67% over two-modality models (R² 0.8024).', 'Fusion gain over single cameras and over pairs.'),
                 ('Mahlein et al. (2019)', 'Fusarium head blight; thermal + hyperspectral was the best combination (90%) and adding fluorescence did not help (87%).', 'Drop-one-camera ablation: more cameras are not always better.')])
    step('2.9', 'Calendar and crop baseline: what the cameras add to the calendar and the crop', part=P,
         data='Inoculated subplots only: 25 training plots (1000 subplot-dates) and 11 test plots (440 subplot-dates).',
         what='Three models are compared on the same inoculated subplots: M0 uses only the calendar and crop covariates of Step A6 (DAI, variety, sowing date, growth stage) – no sensor and no weather data; M1 uses only camera features (the best sensor set and model of the task, Step 2.8); M2 uses camera features + the calendar and crop covariates with the same model type as M1.',
         why='White rust severity rises with days after inoculation and differs by variety, sowing date and growth stage, so a camera model can look accurate by learning the calendar. Within one season the weather has one value per flight date for all plots, so weather variables only repeat the date and are not used. Healthy plots are left out because their DI is 0 by design whatever the date: M0 would misclassify them and the gain of the cameras would be inflated.',
         do=['Samples: inoculated subplots of the training and test plots (Step D1); covariates from Step A6 (variety and sowing date one-hot coded).',
             'M0: random forest on the covariates only, tuned with GroupKFold(3) by plot on the inoculated training plots (grid of Step 2.4).',
             'M1: the best sensor model of the task (Step 2.8) with its fixed features and settings, refitted on the inoculated training subplots.',
             'M2: the M1 model type on sensor features + covariates; SFFS and grid search repeated on the inoculated training subplots. The numeric covariates (DAI, growth-stage code) are z-scored once with the mean and SD of the inoculated training subplots, as the sensor features (Step D3; standardised variables as in Zhang et al., 2014a); the one-hot variety and sowing-date columns stay 0/1.',
             'Test on the inoculated test subplots: all metrics of Step 2.7; ΔS = M1 − M0 (what the cameras add to the calendar and crop) and ΔC = M2 − M1, each with a 95% confidence interval from 2000 bootstrap resamples of the test plots.',
             'Within-date metrics: M1 metrics computed separately for each flight date (DAI and stage are fixed within a date, so M0 cannot rank subplots there).',
             'Leave-one-date-out: refit M0 and M1 on the training plots without one date and predict that date in the test plots, for every date.',
             'Conclude: the cameras add information if ΔS > 0 with its interval above 0 and the within-date metrics are above chance.'],
         check=['M0, M1 and M2 fitted on the same inoculated training subplots and folds; no weather input.'],
         out='Table of M0, M1, M2, ΔS, ΔC, within-date and leave-one-date-out metrics → conclusions.',
         alt='A weather-based forecast (Zhang et al., 2014a; Bijlwan et al., 2025) needs several seasons or sites; within one season it reduces to the date. The daily weather is recorded and described (Steps A6, 1.1.3).',
         q='Why call it a calendar and crop baseline and not a weather model? → Its inputs are the days after inoculation, variety, sowing date and growth stage; weather is constant across plots on a date and is therefore not an input.',
         papers=[('Meyer et al. (2018)', 'Spatio-temporal random-forest models of air temperature (Antarctica) and soil water content (a farm); random k-fold cross-validation (R² 0.90 and 0.92) was over-optimistic compared with leave-location-out validation (R² 0.24 and 0.49); leave-time-out and leave-location-and-time-out validation were also used, and forward feature selection removed misleading variables and reduced over-fitting.', 'M0 tests how much a model learns from the calendar alone; leave-one-date-out tests the cameras on an unseen date.'),
                 ('Roberts et al. (2017)', 'Cross-validation for data with temporal, spatial or hierarchical structure; blocks of structure (time, space, groups) must be kept apart, or errors are underestimated.', 'Whole plots kept together in bootstrap and folds; dates held out as blocks.'),
                 ('Zhang et al. (2014a)', 'Wheat powdery mildew at regional scale: a forecast from meteorological factors compared with one that added two remotely sensed features; overall accuracy rose from 69% to 78%.', 'A non-sensor model as the reference; sensors credited only with their gain.'),
                 ('Chattopadhyay et al. (2011)', 'White rust of Indian mustard; crop age at first appearance and peak severity differed between sowings and were related to weather.', 'Sowing date and crop age (calendar and crop) as baseline inputs.')])
    tab('covtab', rows=[['Task', 'Main metric', 'M0 calendar and crop', 'M1 sensors', 'M2 sensors + calendar and crop', 'ΔS = M1 − M0 (95% CI)', 'ΔC = M2 − M1 (95% CI)'],
                        ['A detection', 'macro-F1', '', '', '', '', ''], ['B DI class', 'macro-F1', '', '', '', '', ''], ['C DI (%)', 'R²', '', '', '', '', '']],
        caption='Output table of Step 2.9 on the inoculated test subplots (template).', widths=[1300, 1100, 1400, 1100, 1800, 1500, 1400], size=16)

    h2('Activity 2.7 – Results by stratum, maps and independent testing')
    step('2.10', 'Results by stratum and severity maps', part=P,
         what='Test metrics of the best models are reported by variety, sowing date, growth stage and date; class and DI maps are drawn for every date.',
         why='Shows where the models work and where they fail, and gives the field maps.',
         do=['Macro-F1 and R² by variety, sowing date, stage and date (test plots).', 'Maps of predicted DI class and DI per subplot on the field layout; error maps on test plots.'],
         check=['Strata table; maps for all 10 post-symptomatic dates.'],
         out='Robustness tables and maps → conclusions.',
         papers=[('Liu et al. (2024)', 'Wheat powdery mildew; severity results by growth stage and severity maps from UAV.', 'Results by stage and maps.'),
                 ('Blasch et al. (2023)', 'Wheat rusts; detection by growth stage and variety.', 'Results by stratum.'),
                 ('Deng et al. (2024)', 'Wheat stripe rust; the DI estimated for every pixel of the UAV images over the epidemic and summarised per plot.', 'DI predicted for every subplot and drawn on the field layout.')])
    step('2.11', 'Independent testing in farmers\' fields', part=P,
         what='The tested IARI models (trained on the 33 training plots) are frozen and applied once to the flagged patches of the farmers\' fields (Step A8), processed with the same steps.',
         why='Shows whether the models work in other fields under natural infection.',
         do=['Process the farmers\' field images with Parts B–C (one ROI per flagged patch, beside its flag; crop mask of Step B10); z-score with the frozen IARI constants of Step D3.', 'Compute the selected features with the IARI wavelengths and formulas.', 'Apply the frozen models; same metrics as Step 2.7, by site type and variety; draw farm maps.'],
         check=['No refitting or tuning on the farmers\' field data.'],
         out='Independent test results and farm maps → conclusions.',
         papers=[('Ma et al. (2026)', 'Rice blast; trained models evaluated on an independent 2024 data set from natural infection.', 'Frozen models tested once on independent data.'),
                 ('Yuan et al. (2025)', 'Rice bacterial blight; UAV disease models applied at another scale and area.', 'Transfer of UAV models.'),
                 ('Liu et al. (2026a)', 'Wheat powdery mildew; an index developed on the ground applied to UAV images of other fields.', 'Application to new fields.'),
                 ('Poblete et al. (2023)', 'Vascular pathogens (Xylella, Verticillium) in olive and almond; detection with WorldView-2 and -3 satellite imagery compared with airborne hyperspectral and thermal results.', 'Testing whether UAV-level detection holds on other data.')])
