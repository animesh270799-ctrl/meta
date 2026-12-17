"""Collect the final leaf models of the re-analysis (Tasks A and B) in one folder with predict.py,
an example input table and a README.

Usage: python3 package_models.py DEST_DIR
"""
import os, sys, shutil, glob, joblib, torch
import numpy as np, pandas as pd
import res
from common import TE, target

DEST = sys.argv[1]; os.makedirs(DEST, exist_ok=True)
E = res.ev(); NAME = {'PLS': 'PLS-DA'}
rows = []
for t in 'AB':
    T = E[t]['table']
    for m in res.ML + res.NN:
        f = f'models/ml_{t}_{m}.joblib' if m in res.ML else f'models/nn_{t}_{m}.pt'
        if not os.path.exists(f) or m not in E[t]['R']: continue
        shutil.copy(f, os.path.join(DEST, os.path.basename(f)))
        feats = joblib.load(f)['features'] if f.endswith('.joblib') else torch.load(f, map_location='cpu', weights_only=False)['features']
        rows.append(dict(file=os.path.basename(f), task=t, model=NAME.get(m, m), family='ML' if m in res.ML else 'network', n_features=len(feats),
                         features=', '.join(feats), inner_macro_F1=round(float(T.loc[m, 'inner']), 4), test_macro_F1=round(float(T.loc[m, 'macro_F1']), 4),
                         chosen='yes' if m == E[t]['best'] else ''))
shutil.copy('predict.py', os.path.join(DEST, 'predict.py'))
idx = pd.DataFrame(rows); idx.to_csv(os.path.join(DEST, 'model_index.csv'), index=False)

# example input: the DSF features (raw values) of the 684 test leaves
U = list(dict.fromkeys(res.DSF['A'] + res.DSF['B']))
F = res.FEAT.loc[TE, ['leaf_id', 'plot', 'date', 'leaf', 'grade'] + U].copy()
F.to_csv(os.path.join(DEST, 'example_test_leaves_features.csv'), index=False)

# check: every file reproduces its test predictions through predict.py
sys.dont_write_bytecode = True; sys.path.insert(0, DEST)
import importlib; pr = importlib.import_module('predict')
mx = 0.0
for r in rows:
    t = r['task']; m = {v: k for k, v in NAME.items()}.get(r['model'], r['model'])
    _, p, _, _ = pr.predict(os.path.join(DEST, r['file']), F)
    mx = max(mx, float(np.abs(np.asarray(p, float) - np.asarray(E[t]['R'][m]['pred'], float)).max()))
print('models', len(rows), '; max |difference| from the reported test predictions:', mx)
assert mx == 0.0

bA, bB = E['A']['best'], E['B']['best']
def line(t, m):
    T = E[t]['table']; return f"{NAME.get(m, m)} (inner macro-F1 {T.loc[m, 'inner']:.3f}; test macro-F1 {T.loc[m, 'macro_F1']:.3f})"
readme = f"""# Leaf models – re-analysis of the 2025-26 ASD leaf spectra (white rust of mustard)

Tasks
- Task A: healthy vs diseased leaf. Output 0 = healthy (grade 0), 1 = diseased (grade > 0).
- Task B: six leaf grades. Output class 0-5 = grade 0, 1, 3, 5, 7, 9.

Chosen model of each task (highest inner score, fixed before the test; Cawley and Talbot, 2010)
- Task A: {line('A', bA)}  -> file {'nn_A_' + bA + '.pt' if bA in res.NN else 'ml_A_' + bA + '.joblib'}
- Task B: {line('B', bB)}  -> file {'nn_B_' + bB + '.pt' if bB in res.NN else 'ml_B_' + bB + '.joblib'}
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
    e.g. python predict.py {('nn_A_' + bA + '.pt') if bA in res.NN else ('ml_A_' + bA + '.joblib')} example_test_leaves_features.csv out_A.csv

Outputs
- Task A: pred_class (0/1), pred_label (healthy/diseased) and, where the model gives probabilities, prob_diseased.
- Task B: pred_class (0-5) and pred_grade (0, 1, 3, 5, 7, 9).

Requirements: Python 3, numpy, pandas, scikit-learn, joblib; for the .pt files also torch and timm.
Check: every file reproduces the test predictions reported in the methodology report and the workbook (sheet 'Step 7 Predictions') exactly.
"""
open(os.path.join(DEST, 'README.txt'), 'w').write(readme)
print('saved', DEST)
