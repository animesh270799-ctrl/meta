"""Model package of the 2025-26 leaf analysis (updated methodology): the 12 machine-learning models (joblib) and 11 networks (PyTorch) used in the analysis,
as saved by l07_ml.py / l08_nets.py, with index, README and the class files needed to load them. Nothing is refitted or re-run."""
import os, sys, json, shutil, numpy as np, pandas as pd, joblib, torch
HERE = os.path.dirname(os.path.abspath(__file__)); A2 = os.path.join(HERE, '..'); O = os.path.join(A2, 'out'); PK = os.path.join(HERE, 'pkg')
sys.path.insert(0, A2); import configL as C
DST = '/home/user/meta/thesis_build/outputs/ASD_2025-26_updated_methodology_models'
if os.path.isdir(DST): shutil.rmtree(DST)
os.makedirs(os.path.join(DST, 'ml')); os.makedirs(os.path.join(DST, 'dl'))
for f in ('wr_networks.py', 'lmods.py'): shutil.copy(os.path.join(PK, f), DST)          # original class definitions, needed to load the PLS and network files
SEL = json.load(open(os.path.join(O, 'L5_selection.json')))
json.dump({k: SEL[k] for k in ('ndsi', 'rsi', 'wri', 'OW', 'VI', 'DSF')}, open(os.path.join(DST, 'feature_selection.json'), 'w'), indent=1)
TN = {'A': 'detection', 'B': 'six_grades', 'C': 'grade_score'}
MET = pd.read_csv(os.path.join(O, 'L7_metrics.csv')).set_index(['task', 'model'])
MS = pd.concat([pd.read_csv(os.path.join(O, f)) for f in ('L6_ml_summary_SVM_kNN_PLS.csv', 'L6_ml_summary_RF.csv')]).set_index(['task', 'model'])
DS = pd.concat([pd.read_csv(os.path.join(O, f)) for f in ('L6_dl_summary_DNNF1_DTEDNet.csv', 'L6_dl_summary_EfficientNetB0_ResNet18_ConvNeXtV2Atto.csv')]).set_index(['task', 'model'])
NORM = {'SVM': 'z-score inside the model pipeline (StandardScaler fitted on the 1571 training leaves)', 'k-NN': 'z-score inside the model pipeline (StandardScaler fitted on the 1571 training leaves)',
        'PLS': 'built-in PLS scaling (X standardised within the fit on the 1571 training leaves)', 'RF': 'none (random forest is scale-free)'}
def perf(t, m):
    r = MET.loc[(t, m)]
    if t == 'A': return 'macro-F1 %.3f (95%% CI %.3f–%.3f); OA %.3f; AUC %.3f' % (r.macro_F1, r.CI_low, r.CI_high, r.OA, r.AUC)
    if t == 'B': return 'macro-F1 %.3f (95%% CI %.3f–%.3f); OA %.3f; within one grade %.3f; QWK %.3f' % (r.macro_F1, r.CI_low, r.CI_high, r.OA, r.within1, r.QWK)
    return 'R² %.3f (95%% CI %.3f–%.3f); RMSE %.2f; RPD %.2f' % (r.R2, r.CI_low, r.CI_high, r.RMSE, r.RPD)
rows = []
for f in sorted(os.listdir(os.path.join(O, 'L6_models'))):
    t, rest = f.split('_', 1); name = rest.rsplit('.', 1)[0]; fam = 'ML' if f.endswith('.joblib') else 'DL'
    model = {'kNN': 'k-NN', 'ConvNeXt_V2-Atto': 'ConvNeXt V2-Atto'}.get(name, name); mid = '%s_%s' % (t, model)
    newf = '%s/%s_%s_%s.%s' % ('ml' if fam == 'ML' else 'dl', t, TN[t], name, f.rsplit('.', 1)[1]); shutil.copy(os.path.join(O, 'L6_models', f), os.path.join(DST, newf))
    if fam == 'ML':
        J = joblib.load(os.path.join(O, 'L6_models', f)); feats = J['features']; s = MS.loc[(t, model)]; setting = s.grid_best; norm = NORM[model]
        mname = {'SVM': 'SVM' if t != 'C' else 'SVR', 'PLS': 'PLS-DA' if t != 'C' else 'PLSR'}.get(model, model)
    else:
        D = torch.load(os.path.join(O, 'L6_models', f), map_location='cpu', weights_only=False); feats = D['features']; s = DS.loc[(t, model)]
        setting = 'best epoch %d of %d (early stopping on 11 validation plots)' % (s.best_epoch, s.epochs_run); mname = model
        norm = 'z-score with the mean and SD of the 1045 network-fitting leaves (stored in the file)' + ('' if model == 'DNN-F1' else '; features arranged as a %d×%d pseudo-image' % (D['k'], D['k']))
    rows.append(dict(model_id=mid, task=t, task_name=TN[t].replace('_', ' '), family=fam, model=mname, file=newf, n_features=len(feats), features=' '.join(feats), setting=setting, scaling=norm, test_performance=perf(t, model)))
IDX = pd.DataFrame(rows).sort_values(['task', 'family', 'model_id'], ascending=[True, False, True]); IDX.to_csv(os.path.join(DST, 'models_index.csv'), index=False)
L = ['# White rust leaf models – ASD leaf-clip spectra, ICAR-IARI 2025-26 (updated methodology)', '',
     'Models of Steps L6–L7 of the 2025-26 leaf analysis: fitted on the **1571 training leaves (33 plots)** and tested once on the **684 test leaves (15 plots)**. '
     'The test performance in the table is that single test on leaves of new plots (95% CI from 2000 plot-bootstrap resamples).', '',
     '## Tasks', '', '- **A** detection: 0 = healthy (grade 0), 1 = diseased (grade > 0)', '- **B** six grades: 0, 1, 3, 5, 7, 9 (Conn et al. 1990 key)', '- **C** grade as a number: 0–9 (regression)', '',
     '**Best models:** A = SVM, B = RF, C = RF.', '',
     '## Input features (computed in the analysis, Steps L1.1–L5.3)', '',
     'Raw reflectance 350–2500 nm at 1 nm (ASD export) → **L1.1** parabolic splice correction (VNIR 725–1000 nm and SWIR2 1801–1950 nm scaled to SWIR1) → **L3** Savitzky–Golay (window 11, order 2), first derivative with the same filter, 400–2400 nm, 5-nm band means → '
     '**L4** 48 indices + REP, Dr, SDr → **L4.1** 21 continuum-removal parameters → **L5.3** NDSI(%d, %d), RSI(%d, %d), WRI = NDSI(%d, %d). No z-score in this step.' % (SEL['ndsi'][0], SEL['ndsi'][1], SEL['rsi'][0], SEL['rsi'][1], SEL['wri']['l1'], SEL['wri']['l2']), '',
     '## Normalisation inside the models', '', '- SVM / SVR and k-NN: z-score (StandardScaler) is part of the saved pipeline (fitted on the 1571 training leaves).', '- PLS-DA / PLSR: built-in PLS scaling (fitted on the training leaves).',
     '- Random forest: no scaling (scale-free).', '- Networks: z-score with the mean and SD of the 1045 network-fitting leaves, stored in each `.pt` file (scaler_mean, scaler_sd); apply z = (x − scaler_mean) / scaler_sd before the network.', '',
     '## Disease-specific feature sets (L5.5, VIF < 10)', ''] + ['- %s (%s): %s' % (t, TN[t].replace('_', ' '), ', '.join(SEL['DSF'][t])) for t in 'ABC'] + ['', 'Each machine-learning model uses its own SFFS subset (column *features*).', '',
     '## How to load a model (Python)', '', '```', 'import joblib, torch, sys; sys.path.insert(0, "<this folder>")', 'import lmods, wr_networks          # needed to load the PLS and network files',
     'm = joblib.load("ml/A_detection_SVM.joblib")        # dict: model, features, task, name', 'X = feature_table[m["features"]].values                # same features as the analysis (reflectance-scale values)', 'pred = m["model"].predict(X)                          # Task B returns the class index: 0..5 = grades 0, 1, 3, 5, 7, 9',
     'd = torch.load("dl/A_detection_DNN-F1.pt", map_location="cpu", weights_only=False)   # state_dict, net, features, scaler_mean, scaler_sd, k, n_out', 'net = wr_networks.build(d["net"], d["k"], len(d["features"]), d["n_out"], 0.03); net.load_state_dict(d["state_dict"]); net.eval()',
     '```', '', 'The features of every leaf of the analysis are in the analysis files (asdL2/out/L5_all_features.csv) and in the Excel sheet L5_features.', '', '## Files', '',
     '| Model id | File | Task | Model | Features used | Setting | Scaling | Test performance (684 leaves, 15 plots) |', '|---|---|---|---|---|---|---|---|']
L += ['| %s | %s | %s | %s | %s | %s | %s | %s |' % (r.model_id, r.file, r.task, r.model, r.features.replace(' ', ', '), str(r.setting).replace('|', '/'), r.scaling, r.test_performance) for r in IDX.itertuples()]
L += ['', '## Other files', '', '- `feature_selection.json` – NDSI/RSI/WRI bands, optimal wavelengths (OW), VI and DSF of each task.', '- `models_index.csv` – the table above.',
      '- `wr_networks.py`, `lmods.py` – the original network and PLS class definitions of the analysis (needed to load the files).', '',
      'The three large CNN weight files (EfficientNet-B0, ResNet18, ConvNeXt V2-Atto) are in the separate zip `..._CNN_weights.zip`; unzip it into the same folder (it contains `dl/`).']
open(os.path.join(DST, 'README.md'), 'w').write('\n'.join(L) + '\n'); print('package written', DST, len(IDX), 'models')
