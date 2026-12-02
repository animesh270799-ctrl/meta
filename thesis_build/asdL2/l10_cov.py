"""STEP L8 (v2): calendar and crop baseline WITHOUT weather, on the leaves of the 36 unsprayed plots only (25 training, 11 test plots).
M0 = random forest on DAS, variety, sowing date, growth stage and leaf position (GroupKFold(3) by plot); M1 = the best leaf-spectrum model of the task (L7),
refitted on the unsprayed training leaves with its fixed features and settings; M2 = the M1 model type on the leaf DSF + covariates (SFFS and grid search repeated;
networks retrained). dS = M1 - M0 and dC = M2 - M1 on the unsprayed test leaves with 95% intervals from 2000 plot-bootstrap resamples;
within-date metrics of M1; leave-one-date-out test of M0 and M1 (Meyer et al. 2018; Roberts et al. 2017)."""
import os, sys, json, pickle, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import GridSearchCV
from mlxtend.feature_selection import SequentialFeatureSelector as SFS
import joblib
import configL as C
import lmods as L6
O = C.OUT; M = pd.read_csv(os.path.join(O, 'L2_meta.csv')); ALL = pd.read_csv(os.path.join(O, 'L5_all_features_z.csv')); SEL = json.load(open(os.path.join(O, 'L5_selection.json')))          # features z-scored once (L4.2)
B = json.load(open(os.path.join(O, 'L7_best.json')))['best']
COV = pd.concat([pd.get_dummies(M[['variety', 'timing', 'leaf']].astype(str), prefix=['var', 'sow', 'leaf']).astype(float), M[['DAS', 'stage_code']].astype(float)], axis=1)
COV.assign(date=M.date, plot=M['plot']).to_csv(os.path.join(O, 'L8_covariates.csv'), index=False)
_t = (M.split == 'TRAIN').values; COV = (COV - COV[_t].mean()) / COV[_t].std(ddof=0).replace(0, 1)          # L4.2 z-score (training-leaf mean and SD); RF M0 is unaffected
U = (M.block != 'C').values; tr = ((M.split == 'TRAIN').values) & U; te = ((M.split == 'TEST').values) & U
Y = {'A': M.diseased.values.astype(int), 'B': M.grade.map({g: i for i, g in enumerate(C.GRADES)}).values.astype(int), 'C': M.grade.values.astype(float)}
MAIN = {'A': 'macro_F1', 'B': 'macro_F1', 'C': 'R2'}; SC = {'A': 'f1_macro', 'B': 'f1_macro', 'C': 'neg_root_mean_squared_error'}
DATES = sorted(M.date.unique())
def mval(task, y, p, s=None): return L6.metrics(task, y, p, s)[0][MAIN[task]]
def splits(mask):
    f = M.inner_fold.values[mask]; return [(np.where(f != k)[0], np.where(f == k)[0]) for k in (1, 2, 3)]
GRID0 = {'max_features': ['sqrt', 0.3], 'min_samples_leaf': [1, 3, 5]}
def rf(task): return RandomForestClassifier(500, class_weight='balanced', random_state=C.SEED, n_jobs=4) if task != 'C' else RandomForestRegressor(500, random_state=C.SEED, n_jobs=4)
import l08_nets as N6
FIT0, VA0, TE0 = N6.fit.copy(), N6.va.copy(), N6.te.copy()
def run_net(net, task, Xin, cols, fitm, vam, tem):
    N6.fit, N6.va, N6.te = fitm, vam, tem
    p, s, _, _, _ = N6.run(net, task, Xin=Xin, cols=cols, save=False)
    N6.fit, N6.va, N6.te = FIT0, VA0, TE0; return p, s
def m1_fit_predict(task, trm, tem):
    """the best L6 model of the task, refitted on the leaves in trm with fixed features and settings; predictions for tem"""
    name = B[task]; fam = 'ML' if name in ('SVM', 'RF', 'k-NN', 'PLS') else 'DL'
    if fam == 'ML':
        J = joblib.load(os.path.join(O, 'L6_models', '%s_%s.joblib' % (task, name.replace('-', '')))); cols = J['features']; est = clone(J['model']).fit(ALL[cols].values[trm], Y[task][trm])
        p = est.predict(ALL[cols].values[tem]); s = L6.score_of(est, ALL[cols].values[tem], task)
    else:
        cols = SEL['DSF'][task]; p, s = run_net(name, task, ALL[cols].values, cols, FIT0 & trm, VA0 & trm, tem)
    if task == 'C': p = np.clip(p, 0, 9)
    return p, s, fam
res, gains, preds, imps, lodo, within = [], [], [], [], [], []
for task in 'ABC':
    ck = os.path.join(O, 'L8_ckpt_%s.pkl' % task)
    if os.path.isfile(ck):
        a_ = pickle.load(open(ck, 'rb')); res += a_[0]; gains += a_[1]; preds += a_[2]; imps += a_[3]; lodo += a_[4]; within += a_[5]; print(task, 'loaded from checkpoint', flush=True); continue
    n0 = [len(x) for x in (res, gains, preds, imps, lodo, within)]
    g0 = GridSearchCV(rf(task), GRID0, scoring=SC[task], cv=splits(tr)).fit(COV.values[tr], Y[task][tr]); p0 = g0.predict(COV.values[te])
    s0 = g0.predict_proba(COV.values[te])[:, 1] if task == 'A' else None
    if task == 'C': p0 = np.clip(p0, 0, 9)
    imp = pd.Series(g0.best_estimator_.feature_importances_, COV.columns).sort_values(ascending=False); imps += [dict(task=task, covariate=k, importance=float(x)) for k, x in imp.items()]
    p1, s1, fam = m1_fit_predict(task, tr, te)
    cols = SEL['DSF'][task]; X2 = np.hstack([ALL[cols].values, COV.values]); names2 = cols + list(COV.columns); m1 = B[task]
    if fam == 'ML':
        sfs = SFS(L6.base(m1, task), k_features=(1, min(C.SFFS_MAX, X2.shape[1])), forward=True, floating=True, scoring=SC[task], cv=splits(tr), n_jobs=(1 if m1 == 'RF' else 4)).fit(X2[tr], Y[task][tr])
        ci = list(sfs.k_feature_idx_); g2 = GridSearchCV(L6.base(m1, task), L6.grid(m1, task, len(ci)), scoring=SC[task], cv=splits(tr), n_jobs=(1 if m1 == 'RF' else 4)).fit(X2[tr][:, ci], Y[task][tr])
        p2 = g2.predict(X2[te][:, ci]); s2 = L6.score_of(g2.best_estimator_, X2[te][:, ci], task); chosen2 = [names2[i] for i in ci]
    else:
        p2, s2 = run_net(m1, task, X2, names2, FIT0 & tr, VA0 & tr, te); chosen2 = names2
    if task == 'C': p2 = np.clip(p2, 0, 9)
    yt = Y[task][te]; v = {'M0': mval(task, yt, p0, s0), 'M1': mval(task, yt, p1, s1), 'M2': mval(task, yt, p2, s2)}
    res.append(dict(task=task, metric=MAIN[task], M0_model='RF (DAS, variety, sowing date, growth stage, leaf position)', M0_params=json.dumps(g0.best_params_), M1_model=m1, M2_features=' '.join(chosen2), **v,
                    dS=v['M1'] - v['M0'], dC=v['M2'] - v['M1'], top_covariates=', '.join('%s %.2f' % (k, x) for k, x in imp.head(5).items()), train_leaves=int(tr.sum()), test_leaves=int(te.sum())))
    for i, leaf in enumerate(np.where(te)[0]):
        preds.append(dict(task=task, leaf=int(leaf), y=float(yt[i]), M0=float(p0[i]), M1=float(p1[i]), M2=float(p2[i]), sM0=(None if s0 is None else float(s0[i])), sM1=(None if s1 is None else float(s1[i])), sM2=(None if s2 is None else float(s2[i]))))
    pl = M['plot'].values[te]; rng = np.random.default_rng(C.SEED); tp = np.unique(pl); ix = {q: np.where(pl == q)[0] for q in tp}; bs = {'dS': [], 'dC': []}
    for _ in range(2000):
        ii = np.concatenate([ix[q] for q in rng.choice(tp, len(tp))])
        try:
            a0, a1, a2 = (mval(task, yt[ii], p[ii], None if s is None else s[ii]) for p, s in ((p0, s0), (p1, s1), (p2, s2))); bs['dS'].append(a1 - a0); bs['dC'].append(a2 - a1)
        except ValueError: pass
    for gname in ('dS', 'dC'):
        lo, hi = np.percentile(bs[gname], [2.5, 97.5]); gains.append(dict(task=task, gain=gname, value=res[-1][gname], CI_low=lo, CI_high=hi, n_boot=len(bs[gname])))
    dts = M.date.values[te]
    for d in DATES:
        k = dts == d
        try: within.append(dict(task=task, date=d, n=int(k.sum()), M0=mval(task, yt[k], p0[k], None if s0 is None else s0[k]), M1=mval(task, yt[k], p1[k], None if s1 is None else s1[k])))
        except ValueError: within.append(dict(task=task, date=d, n=int(k.sum()), M0=np.nan, M1=np.nan))
    for d in DATES:                                                       # leave-one-date-out: train on the other dates (training plots), test on date d (test plots)
        trd = tr & (M.date.values != d); ted = te & (M.date.values == d)
        e0 = clone(g0.best_estimator_).fit(COV.values[trd], Y[task][trd]); q0 = e0.predict(COV.values[ted]); r0 = e0.predict_proba(COV.values[ted])[:, 1] if task == 'A' else None
        if task == 'C': q0 = np.clip(q0, 0, 9)
        q1, r1, _ = m1_fit_predict(task, trd, ted); yd = Y[task][ted]
        try: lodo.append(dict(task=task, held_out_date=d, n_test=int(ted.sum()), M0=mval(task, yd, q0, r0), M1=mval(task, yd, q1, r1)))
        except ValueError: lodo.append(dict(task=task, held_out_date=d, n_test=int(ted.sum()), M0=np.nan, M1=np.nan))
    print(task, {k: round(x, 3) for k, x in v.items()}, 'M1 =', m1, '| top covariates', imp.head(4).round(2).to_dict(), flush=True)
    pickle.dump(tuple(x[n0[i]:] for i, x in enumerate((res, gains, preds, imps, lodo, within))), open(ck, 'wb'))
pd.DataFrame(res).to_csv(os.path.join(O, 'L8_models.csv'), index=False); pd.DataFrame(gains).to_csv(os.path.join(O, 'L8_gains.csv'), index=False)
pd.DataFrame(preds).to_csv(os.path.join(O, 'L8_predictions.csv'), index=False); pd.DataFrame(imps).to_csv(os.path.join(O, 'L8_importance.csv'), index=False)
pd.DataFrame(lodo).to_csv(os.path.join(O, 'L8_leave_one_date_out.csv'), index=False); pd.DataFrame(within).to_csv(os.path.join(O, 'L8_within_date.csv'), index=False)
pd.set_option('display.width', 220); print(pd.DataFrame(gains).round(3).to_string(index=False)); print(pd.DataFrame(lodo).round(3).to_string(index=False)); print(pd.DataFrame(within).round(3).to_string(index=False))
