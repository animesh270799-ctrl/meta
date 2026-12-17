# Leaf models – re-analysis of the 2025-26 ASD leaf spectra (white rust of mustard)

Tasks
- Task A: healthy vs diseased leaf. Output 0 = healthy (grade 0), 1 = diseased (grade > 0).
- Task B: six leaf grades. Output class 0-5 = grade 0, 1, 3, 5, 7, 9.

Chosen model of each task (highest inner score, fixed before the test; Cawley and Talbot, 2010)
- Task A: DNN-F1 (inner macro-F1 0.909; test macro-F1 0.830)  -> file nn_A_DNN-F1.pt
- Task B: ResNet18 (inner macro-F1 0.454; test macro-F1 0.334)  -> file nn_B_ResNet18.pt
All other models are included for comparison; model_index.csv lists every file with its features, inner and test macro-F1.

Files
- ml_<task>_<model>.joblib : SVM, RF, k-NN, PLS-DA (scikit-learn). Fitted on the 1571 training leaves with the SFFS features and the best grid setting.
- nn_<task>_<model>.pt     : DNN-F1, DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto (PyTorch weights, epoch with the best validation macro-F1).
- predict.py               : applies any model file to a table of leaves.
- model_index.csv          : task, model, features, inner and test macro-F1 of every file.
- example_test_leaves_features.csv : the DSF features of the 684 test leaves (raw values), for a first run.

Inputs
- One row per leaf. The columns must include every feature named in the model file (key "features"); other columns are copied to the output.
- The inputs are the RAW values of the disease-specific feature set (DSF): first-derivative bands (FDxxx, from the 5-nm reflectance
  smoothed with Savitzky-Golay), spectral indices and continuum-removal parameters, exactly as in the sheet 'Step 5 features' of the workbook.
  Do NOT z-score the inputs: each model file holds its own scaling constants (scaler of the ML pipelines; mean and sd of the
  1045 network-fitting leaves for the networks) and applies them itself.

Usage
    python predict.py MODEL_FILE FEATURES.csv [OUT.csv]
    e.g. python predict.py nn_A_DNN-F1.pt example_test_leaves_features.csv out_A.csv

Outputs
- Task A: pred_class (0/1), pred_label (healthy/diseased) and, where the model gives probabilities, prob_diseased.
- Task B: pred_class (0-5) and pred_grade (0, 1, 3, 5, 7, 9).

Requirements: Python 3, numpy, pandas, scikit-learn, joblib; for the .pt files also torch and timm.
Check: every file reproduces the test predictions reported in the methodology report and the workbook (sheet 'Step 7 Predictions') exactly.
