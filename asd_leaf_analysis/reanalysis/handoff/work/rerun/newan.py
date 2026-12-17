"""New analyses for Tasks A and B (requested 8 Dec 2026):
1. F1 of every class for every model (test leaves).
2. Scatter matrix of the six most important indices, coloured by class (as Rumpf et al., 2010; Mahlein et al., 2010).
3. Per-class and macro F1 of every model on each measurement date (as F1 by days after inoculation).
Outputs: out/new/*.csv and fig/N_*.png."""
import os, pickle, numpy as np, pandas as pd
from sklearn.metrics import f1_score, precision_recall_fscore_support
from common import LEAF, TE, target, GR
import sty
from sty import plt, save, MC
os.makedirs('out/new', exist_ok=True)
E = pickle.load(open('out/eval2.pkl', 'rb'))
D = pickle.load(open('data.pkl', 'rb'))
CHOSEN = {'A': 'DNN-F1', 'B': 'ResNet18'}
ORDER = ['SVM', 'RF', 'k-NN', 'PLS', 'DNN-F1', 'DT-EDNet', 'EfficientNet-B0', 'ResNet18', 'ConvNeXt V2-Atto']
NAME = {'PLS': 'PLS-DA'}
CLS = {'A': ['healthy', 'diseased'], 'B': [f'grade {g}' for g in GR]}

# ---------------------------------------------------------------- 1. per-class F1, precision, recall of every model
for t in 'AB':
    rows = []
    for m in ORDER:
        pc = E[t]['per_class'][m]
        row = dict(model=NAME.get(m, m), family=E[t]['R'][m]['family'], chosen=(m == CHOSEN[t]))
        for c in CLS[t]:
            row[f'F1 {c}'] = pc.loc[c, 'F1']
        row['macro-F1'] = E[t]['table'].loc[m, 'macro_F1']
        for c in CLS[t]:
            row[f'precision {c}'] = pc.loc[c, 'precision']; row[f'recall {c}'] = pc.loc[c, 'recall']
        rows.append(row)
    n = E[t]['per_class'][ORDER[0]]['n'].astype(int)
    T = pd.DataFrame(rows)
    T.to_csv(f'out/new/per_class_{t}.csv', index=False)
    pd.DataFrame({'class': CLS[t], 'test leaves': n.values}).to_csv(f'out/new/per_class_n_{t}.csv', index=False)
    print('== per-class F1, task', t); print(T[['model'] + [f'F1 {c}' for c in CLS[t]] + ['macro-F1']].round(3).to_string(index=False))
    # figure: heat table
    M = T[[f'F1 {c}' for c in CLS[t]]].values
    fig, ax = plt.subplots(figsize=(1.2 + 1.1 * len(CLS[t]), 4.2))
    im = ax.imshow(M, cmap='RdYlGn', vmin=0, vmax=1, aspect='auto')
    ax.set_xticks(range(len(CLS[t])), [f'{c}\n(n = {k})' for c, k in zip(CLS[t], n.values)], fontsize=8)
    ax.set_yticks(range(len(T)), [f"{a}{' (chosen)' if b else ''}" for a, b in zip(T.model, T.chosen)], fontsize=8)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f'{M[i, j]:.2f}', ha='center', va='center', fontsize=8)
    ax.grid(False); fig.colorbar(im, ax=ax, fraction=0.04, label='F1')
    sty.title(ax, f'Task {t}: F1 of each class on the 684 test leaves')
    save(fig, f'N_perclass_{t}.png')

# ---------------------------------------------------------------- 2. scatter matrix of the six most important indices
RF = pd.read_csv(os.path.join(os.path.dirname(__file__), '../../../../../thesis_build/asdL2/out/L5_4_relieff.csv'))
IDX = {}
for t in 'AB':
    s = RF[(RF.task == t) & ~RF.feature.str.startswith('CR_')].sort_values('weight', ascending=False)
    IDX[t] = s.feature.head(6).tolist()
    s.head(6).assign(rank=range(1, 7)).to_csv(f'out/new/top_indices_{t}.csv', index=False)
print('important indices', IDX)
L4 = D['l4'].set_index('leaf_id'); FE = D['feat'].set_index('leaf_id')
def col(f):
    return (L4[f] if f in L4 else FE[f]).reindex(LEAF.leaf_id).values
COLA = {0: '#1a9641', 1: '#d7301f'}; MK = {0: 'o', 1: 'D'}
for t in 'AB':
    X = pd.DataFrame({f: col(f) for f in IDX[t]})
    lab = (LEAF.grade.values > 0).astype(int) if t == 'A' else LEAF.grade.values
    X.insert(0, 'grade', LEAF.grade.values); X.insert(0, 'class', np.where(lab == 0, 'healthy', 'diseased') if t == 'A' else lab)
    X.insert(0, 'split', LEAF.split.values); X.insert(0, 'leaf_id', LEAF.leaf_id.values)
    X.to_csv(f'out/new/scatter_{t}.csv', index=False)
    k = len(IDX[t]); fig, axs = plt.subplots(k - 1, k - 1, figsize=(11, 10))
    levels = [0, 1] if t == 'A' else GR
    colors = (lambda v: COLA[v]) if t == 'A' else (lambda v: sty.GC[GR.index(v)])
    names = (lambda v: ['healthy (grade 0)', 'diseased (grade > 0)'][v]) if t == 'A' else (lambda v: f'grade {v}')
    for i in range(1, k):
        for j in range(k - 1):
            ax = axs[i - 1, j]
            if j >= i:
                ax.axis('off'); continue
            for v in levels[::-1]:                      # highest grade first, healthy last (on top)
                mk = lab == v
                ax.scatter(X[IDX[t][j]][mk], X[IDX[t][i]][mk], s=4, c=colors(v), marker=(MK[v] if t == 'A' else 'o'),
                           alpha=0.55, linewidths=0, label=names(v))
            ax.tick_params(labelsize=6)
            if j == 0: ax.set_ylabel(IDX[t][i], fontsize=9)
            if i == k - 1: ax.set_xlabel(IDX[t][j], fontsize=9)
    h, l = axs[k - 2, 0].get_legend_handles_labels(); h, l = h[::-1], l[::-1]
    axs[0, k - 2].legend(h, l, loc='upper right', markerscale=3, fontsize=9, frameon=False)
    fig.suptitle(f'Task {t}: the six most important indices (ReliefF), all 2255 leaves', x=0.02, ha='left', fontweight='bold')
    save(fig, f'N_scatter_{t}.png')

# ---------------------------------------------------------------- 3. F1 by measurement date
lt = LEAF[TE].reset_index(drop=True); dates = sorted(lt.date.astype(str).unique())
first = pd.Timestamp(dates[0])
for t in 'AB':
    y = E[t]['y']; rows = []
    for d in dates:
        mk = (lt.date.astype(str).values == d); yy = y[mk]
        present = np.unique(yy)
        for m in ORDER:
            pp = E[t]['R'][m]['pred'][mk]
            P, R, F, N = precision_recall_fscore_support(yy, pp, labels=range(len(CLS[t])), zero_division=0)
            row = dict(date=d, days_after_first=(pd.Timestamp(d) - first).days, mean_DAS=lt.DAS.values[mk].mean(), n=int(mk.sum()),
                       model=NAME.get(m, m), chosen=(m == CHOSEN[t]),
                       macro_F1=f1_score(yy, pp, average='macro', labels=present, zero_division=0), classes_present=len(present))
            for c, f, nn in zip(CLS[t], F, N):
                row[f'F1 {c}'] = f if nn > 0 else np.nan; row[f'n {c}'] = int(nn)
            rows.append(row)
    T = pd.DataFrame(rows); T.to_csv(f'out/new/f1_by_date_{t}.csv', index=False)
    print('== F1 by date, task', t)
    print(T.pivot(index='model', columns='date', values='macro_F1').loc[[NAME.get(m, m) for m in ORDER]].round(3).to_string())
    # figure
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    x = np.array([(pd.Timestamp(d) - first).days for d in dates])
    for m in ORDER:
        s = T[T.model == NAME.get(m, m)]
        lw = 2.6 if m == CHOSEN[t] else 1.0
        ax[0].plot(x, s.macro_F1, marker='o', lw=lw, color=MC[m], label=NAME.get(m, m) + (' (chosen)' if m == CHOSEN[t] else ''))
    ax[0].set_xticks(x, [pd.Timestamp(d).strftime('%d %b') for d in dates]); ax[0].set_ylim(0, 1)
    ax[0].set_ylabel('macro-F1 (classes present on the date)'); sty.title(ax[0], f'Task {t}: macro-F1 of every model by date')
    ax[0].legend(fontsize=7, ncol=2, frameon=False)
    s = T[T.model == NAME.get(CHOSEN[t], CHOSEN[t])]
    cc = ([COLA[0], COLA[1]] if t == 'A' else sty.GC)
    for c, col_ in zip(CLS[t], cc):
        v = s[f'F1 {c}'].values; ok = ~np.isnan(v)
        ax[1].plot(x[ok], v[ok], marker='s', color=col_, label=c)
        if ok.sum() >= 2:
            b = np.polyfit(x[ok], v[ok], 1); ax[1].plot(x[ok], np.polyval(b, x[ok]), ls=':', color=col_, lw=1)
    for a in ax: a.axhline(0.8, color='#c0392b', lw=0.8, ls='--')
    ax[1].set_xticks(x, [pd.Timestamp(d).strftime('%d %b') for d in dates]); ax[1].set_ylim(0, 1)
    ax[1].set_ylabel('F1'); sty.title(ax[1], f'Task {t}: F1 of each class, {CHOSEN[t]} (dotted = linear trend)')
    ax[1].legend(fontsize=7, ncol=3 if t == 'B' else 1, frameon=False)
    save(fig, f'N_f1date_{t}.png')
    # linear trend of F1 against days after the first date (as Tomaszewski et al., 2023): slope, R2, day the trend reaches 0.8
    tr = []
    for m in ORDER:
        s = T[T.model == NAME.get(m, m)]
        for c in ['macro_F1'] + [f'F1 {c}' for c in CLS[t]]:
            v = s[c].values.astype(float); ok = ~np.isnan(v)
            if ok.sum() < 3: continue
            b = np.polyfit(x[ok], v[ok], 1); fit = np.polyval(b, x[ok])
            r2 = 1 - ((v[ok] - fit) ** 2).sum() / max(((v[ok] - v[ok].mean()) ** 2).sum(), 1e-12)
            cross = (0.8 - b[1]) / b[0] if b[0] != 0 else np.nan
            tr.append(dict(model=NAME.get(m, m), chosen=(m == CHOSEN[t]), measure=c, dates_used=int(ok.sum()), slope_per_day=b[0],
                           intercept=b[1], R2=r2, day_trend_reaches_0_8=(cross if 0 <= cross <= 60 and b[0] > 0 else np.nan),
                           first_value=v[ok][0], last_value=v[ok][-1]))
    pd.DataFrame(tr).to_csv(f'out/new/f1_trend_{t}.csv', index=False)
pickle.dump(dict(IDX=IDX, CHOSEN=CHOSEN, dates=dates), open('out/new/meta.pkl', 'wb'))
