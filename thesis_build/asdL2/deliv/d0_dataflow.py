"""Per-step data flow of the 2025-26 leaf analysis (as run): input data, normalisation / scaling, which leaves give the scaling constants,
analysis output files (asdL2/out) and the sheets of the Excel workbook. Checked against the analysis code (l01_qc ... l12_stability, lmods)."""
F_ = {'n_train': 1571, 'n_test': 684, 'n_fit': 1045, 'n_val': 526, 'n_final': 2255}

def flow(F):
    n = dict(F_, **{k: F[k] for k in F_ if k in F}); OWn = len(F.get('OW', [])) or 38
    D = {}
    def d(code, data, norm, const, files, sheets): D[code] = dict(data=data, norm=norm, const=const, files=files, sheets=sheets)
    d('L1', 'Four ASD FieldSpec export files (11 Feb, 24 Feb, 3 Mar, 13 Mar 2026): 1-nm leaf reflectance 350–2500 nm (2151 values per leaf) with the header labels (plot, variety, growth stage, leaf position, grade); plot plan (block, variety, sowing date).',
      'None – reflectance kept in its original 0–1 units (range check only).', '—',
      'L1_meta.csv, L1_checks.csv, L1_flow.csv, L1_duplicates_removed.csv', 'Leaf_table, L1')
    d('L1.1', '1-nm reflectance of every leaf from L1 (350–2500 nm), around the detector joins at 1000/1001 nm and 1800/1801 nm.',
      'Not a feature normalisation: detector-join correction – the VNIR end (725–1000 nm) and the SWIR2 start (1801–1950 nm) are multiplied by a parabolic correction factor so that they meet the SWIR1 (1001–1800 nm, reference) at the joins.', 'each leaf on its own',
      'L1_X.npy (splice-corrected 1-nm reflectance), L1_splice_per_leaf.csv, L1_splice_summary.csv', 'L1.1, L1.1_per_leaf')
    d('L2', 'Plot number of every leaf (leaf table, L1); fixed lists of the 15 test plots and 11 network-validation plots of the 2026-27 plan.',
      'None (split only).', '—', 'L2_meta.csv (columns split, inner_fold, nn_part), L2_split.json, L2_split_counts.csv', 'L2, Leaf_table (split columns)')
    d('L3', 'Splice-corrected 1-nm reflectance 350–2500 nm of every leaf (L1.1).',
      'No z-score here. Savitzky–Golay smoothing (11 bands, order 2) and first derivative with the same filter (the derivative removes brightness offsets); trimmed to 400–2400 nm; 5-nm band means. Values stay in reflectance units (derivative in nm⁻¹).', '—',
      'L3_spectra.npz (R1, FD1 = 1-nm smoothed reflectance and first derivative; R5, FD5 = 5-nm bands), L3_summary.csv', 'L3, Data_R5 (5-nm reflectance)')
    d('L4', '1-nm smoothed reflectance 400–2400 nm (L3) for the 48 indices; 1-nm first derivative 680–760 nm (L3) for REP, Dr and SDr.',
      'No scaling of the values. The indices are ratios or normalised differences of reflectance by definition (e.g. ND = (Ra − Rb)/(Ra + Rb)); REP, Dr and SDr come from the derivative.', '—',
      'L4_indices.csv (48 indices + REP, Dr, SDr)', 'L4, L4_values, L4_RedEdge')
    d('L4.1', '1-nm smoothed reflectance 400–2400 nm of every leaf (L3).',
      'Continuum removal: each spectrum divided by its own upper convex hull (CR = R / Rc, 0–1); band depth BD = 1 − CR. No z-score.', 'each leaf on its own (its own hull)',
      'L4_continuum.npz (CR1, CR5), CR_ columns of L4_indices.csv (21 parameters)', 'L4.1, L4.1_Formulas, L4_values (CR_ columns)')
    d('L5.1', 'All %d leaves: 5-nm reflectance, 5-nm first derivative and 5-nm continuum-removed reflectance (L3, L4.1); the 51 indices and red-edge parameters and the 21 CR parameters (L4, L4.1); grade, leaf position, growth stage, variety and date (L1).' % n['n_final'],
      'Curves in original units (no z-score). Difference from grade 0 (%%) = 100 × (mean of the grade − mean of grade 0) / mean of grade 0. Pearson r with the grade (scale-free).', 'grade-0 mean of the same panel (for the % difference)',
      'L5_1_spectra_by_grade.csv, L5_1_curves_by_stratum.csv, L5_1_r_by_stratum.csv, L5_1_index_r.csv, L5_1_rededge_by_stratum.csv, L5_1_sensitive_regions.csv', 'L5.1, L5.1_Strata, L5.1_Curves, L5.1_Formulas')
    d('L5.2', 'Training leaves (%d): 5-nm reflectance for the NDSI and RSI R² maps; 5-nm reflectance and first-derivative bands inside the effective ranges (474 candidates) for SHAP and CARS; target = leaf grade 0–9.' % n['n_train'],
      'R² maps: unscaled reflectance (R² is scale-free). SHAP: random forest on unscaled bands (trees are scale-free). CARS–PLS: z-score of the 190 SHAP-kept bands with the mean and SD of the training leaves; PLS without further scaling.', 'training leaves (%d), for the CARS z-score' % n['n_train'],
      'L5_2_NDSI_R2.npy, L5_2_RSI_R2.npy, L5_2_shap.csv, L5_2_mccv.csv, L5_2_cars.csv, L5_selection.json (%d OW)' % OWn, 'L5.2')
    d('L5.3', 'Training leaves: 5-nm reflectance (the R² maps of L5.2) for the band search; the chosen indices are then computed from the 1-nm smoothed reflectance of every leaf.',
      'None: indices computed on reflectance; scored by |r| with the grade (scale-free) and by the balanced accuracy of one threshold on the index value.', '—',
      'L5_3_wri_top.csv, L5_3_wri_best_by_w.csv, L5_3_wri_search_all.csv, L5_3_wri_search_ba.csv, L5_3_wri_ba.json; NDSI_best, RSI_best, WRI columns of L5_all_features.csv', 'L5.3, L5_features')
    d('L5.4', 'Training leaves: 75 features = 48 indices + REP, Dr, SDr (L4) + 21 CR parameters (L4.1) + NDSI_best, RSI_best, WRI (L5.3); targets: diseased (Task A), grade class (B), grade value (C).',
      'Redundancy filter: Pearson and Spearman r on the original values (scale-free); relevance = single-feature JM (A) or |r| (B, C), both scale-free. ReliefF / RReliefF: min–max scaling of every feature to 0–1 with the training-leaf minimum and maximum (part of the algorithm); RReliefF also scales the grade to 0–1.', 'training leaves (minimum and maximum, for ReliefF)',
      'L5_4_filter.csv, L5_4_relieff.csv, L5_selection.json (VI)', 'L5.4')
    d('L5.5', 'Training leaves: the %d optimal wavelengths (5-nm first-derivative bands, L5.2) + the 5 VI features of each task (L5.4).' % OWn,
      'VIF computed on z-scored features (training-leaf mean and SD); the VIF itself does not depend on the scale.', 'training leaves',
      'L5_5_vif_rounds.csv, L5_selection.json (DSF), L5_all_features.csv', 'L5.5, L5_features')
    d('L5.6', 'Training leaves: the task-B DSF features (L5.5) and the six grades.',
      'z-score of the task-B DSF features with the training-leaf mean and SD before the JM distance.', 'training leaves', 'L5_6_jm.csv', 'L5.6')
    d('L5.7', 'All %d leaves: 5-nm smoothed reflectance (401 bands, L3).' % n['n_final'],
      'z-score of each 5-nm band with the mean and SD of all %d leaves (descriptive step, not used for selection).' % n['n_final'], 'all %d leaves' % n['n_final'],
      'L5_7_pca_variance.csv, L5_7_pca_loadings.csv, L5_7_pca_scores.csv, L5_7_pca_ellipses.csv', 'L5.7')
    d('L6', 'Training leaves: the DSF of each task (16–17 features, L5.5; values from L5_all_features.csv) with the targets. ML: all %d leaves with GroupKFold(3) folds by plot (L2). Networks: %d fitting + %d validation leaves.' % (n['n_train'], n['n_fit'], n['n_val']),
      'SVM/SVR and k-NN: z-score (StandardScaler) inside the model pipeline – fitted on the training part of each inner fold during SFFS and grid search, and on all %d training leaves for the final model. PLS: built-in scaling (X and y standardised within each fit). Random forest: none (scale-free). Networks: z-score with the mean and SD of the %d network-fitting leaves; validation and test leaves use the same constants. Stability check: the same pipelines (SVM of Task A scaled inside each fold; RF none).' % (n['n_train'], n['n_fit']),
      'inner-fold training part; %d training leaves (final ML models); %d fitting leaves (networks)' % (n['n_train'], n['n_fit']),
      'L6_ml_summary_*.csv, L6_sffs_paths_*.csv, L6_ml_predictions_*.csv, L6_dl_summary_*.csv, L6_dl_history_*.csv, L6_dl_predictions_*.csv, L6_models/ (fitted models), L6_stability_runs.csv, L6_stability_frequency.csv', 'L6')
    d('L7', 'Test leaves (%d, 15 plots): the DSF of each task, predicted once by every fitted L6 model; observed grades.' % n['n_test'],
      'The test leaves are scaled with the constants of each fitted model (SVM/k-NN pipelines: %d training leaves; networks: %d fitting leaves; PLS: its training fit; RF: none); they never enter any constant. Metrics on the original grade scale.' % (n['n_train'], n['n_fit']),
      'constants of the fitted models (training leaves only)', 'L7_metrics.csv, L7_confusion.csv, L7_strata.csv, L7_low_severity.csv, L7_best.json', 'L7, L7_Predictions, L7_Formulas')
    d('L8', 'Unsprayed plots only (36 plots; 1319 training, 558 test leaves): covariates DAS, variety, sowing date, growth stage, leaf position (M0); the DSF of the task (M1); DSF + covariates (M2).',
      'M0: random forest on unscaled covariates. M1, M2 with SVM (Task A): z-score inside the pipeline, fitted on the unsprayed training leaves (covariates included in M2). Random forest (Tasks B, C): none.', 'unsprayed training leaves (SVM pipeline)',
      'L8_covariates.csv, L8_models.csv, L8_gains.csv, L8_within_date.csv, L8_leave_one_date_out.csv, L8_importance.csv, L8_predictions.csv', 'L8, L8_Predictions')
    return D

TERMS = [('z-score (standardisation)', 'z = (x − mean) / SD; mean 0 and SD 1 in the leaves that gave the constants', 'L5.2 (CARS–PLS), L5.5, L5.6, L5.7, L6 (SVM, k-NN, PLS, networks), L7, L8 (SVM)'),
         ('min–max scaling', 'x′ = (x − min) / (max − min); range 0–1', 'L5.4 (ReliefF / RReliefF, inside the algorithm)'),
         ('continuum removal', 'CR = R / Rc (spectrum divided by its own convex hull); band depth = 1 − CR', 'L4.1, L5.1'),
         ('normalised-difference index', 'ND = (Ra − Rb) / (Ra + Rb): a definition of the index, not a scaling of the data', 'L4, L5.3'),
         ('difference from grade 0 (%)', '100 × (mean of the grade − mean of grade 0) / mean of grade 0', 'L5.1'),
         ('splice correction', 'VNIR end and SWIR2 start multiplied by a parabolic factor to meet the SWIR1 at the detector joins', 'L1.1'),
         ('Savitzky–Golay smoothing / derivative', 'local polynomial fit (11 bands, order 2); the first derivative removes brightness offsets', 'L3'),
         ('no scaling', 'values used in their own units', 'L1, L2, R² maps and SHAP (L5.2), L5.3, redundancy filter (L5.4), random forest (L6, L8)')]
