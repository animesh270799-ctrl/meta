"""Poster figures (final width about 10 in on the A0 poster, text about 20 pt) from the 2025-26 ASD leaf analysis (asdL2/out). Run before poster.js."""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 21, 'axes.titlesize': 22, 'axes.labelsize': 21, 'legend.fontsize': 18, 'xtick.labelsize': 19, 'ytick.labelsize': 19,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': 1.2})
O = '/home/user/meta/thesis_build/asdL2/out'; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fig')
GC = ['#2E7D32', '#9CCC65', '#F9A825', '#FB8C00', '#E53935', '#8E24AA']; G = [0, 1, 3, 5, 7, 9]
def save(f, n): f.savefig(os.path.join(D, n), dpi=300, bbox_inches='tight'); plt.close(f)
m = pd.read_csv(os.path.join(O, 'L2_meta.csv')); S = pd.read_csv(os.path.join(O, 'L5_1_spectra_by_grade.csv')); wl = S['wavelength'].values

ct = pd.crosstab(m['date'], m['grade']).reindex(columns=G, fill_value=0)
f, ax = plt.subplots(figsize=(10, 5.4)); x = np.arange(len(ct)); w = 0.13
for i, g in enumerate(G): ax.bar(x + (i - 2.5) * w, ct[g].values, w, color=GC[i], label='grade %d' % g)
ax.set_xticks(x); ax.set_xticklabels([pd.Timestamp(d).strftime('%d %b') for d in ct.index]); ax.set_ylabel('Number of leaves'); ax.set_xlabel('Date (2026)')
ax.legend(ncol=3, frameon=False, loc='upper left', fontsize=17); ax.set_ylim(0, ct.values.max() * 1.35)
save(f, 'p1_grades.png')

f, ax = plt.subplots(figsize=(10, 5.6))
for i, g in enumerate(G): ax.plot(wl, S['R_mean_g%d' % g], color=GC[i], lw=2.6, label='grade %d' % g)
ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Reflectance'); ax.legend(ncol=2, frameon=False, fontsize=17); ax.set_xlim(400, 2400)
save(f, 'p2a_spectra.png')

f, ax = plt.subplots(figsize=(10, 5.6))
for i, g in enumerate(G[1:]): ax.plot(wl, S['diff_pct_g%d' % g], color=GC[i + 1], lw=2.6, label='grade %d' % g)
ax.axhline(0, color='k', lw=1)
for xx, t in ((680, 'red'), (800, 'NIR'), (1450, 'water'), (1950, 'water')): ax.axvline(xx, color='#9E9E9E', lw=1, ls='--'); ax.text(xx + 15, -19, t, fontsize=17, color='#555555')
ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Difference from grade 0 (%)'); ax.set_xlim(400, 2400); ax.set_ylim(-22, 82)
ax.legend(ncol=1, frameon=False, loc='upper left', bbox_to_anchor=(0.27, 1.0), fontsize=17)
save(f, 'p2b_diff.png')

re_ = pd.read_csv(os.path.join(O, 'L5_1_rededge_by_stratum.csv')); re_ = re_[re_['family'] == 'All leaves'].set_index('grade')
f, axs = plt.subplots(1, 2, figsize=(10, 5.0), gridspec_kw={'width_ratios': [1.35, 1]}); f.subplots_adjust(wspace=0.45)
k = (wl >= 660) & (wl <= 770)
for i, g in enumerate(G): axs[0].plot(wl[k], S['FD_mean_g%d' % g][k] * 1000, color=GC[i], lw=2.6, label=str(g))
axs[0].set_xlabel('Wavelength (nm)'); axs[0].set_ylabel(r'First derivative ($\times 10^{-3}$)'); axs[0].legend(title='grade', frameon=False, fontsize=15, title_fontsize=15, loc='upper right')
ci = re_.loc[G, 'REP_sd'] / np.sqrt(re_.loc[G, 'n']) * 1.96
axs[1].bar([str(g) for g in G], re_.loc[G, 'REP_mean'], color=GC, yerr=ci, capsize=4); axs[1].set_ylim(697, 712.5)
for i, g in enumerate(G): axs[1].text(i, re_.loc[g, 'REP_mean'] + ci.iloc[i] + 0.3, '%.1f' % re_.loc[g, 'REP_mean'], ha='center', fontsize=14, rotation=90, va='bottom')
axs[1].set_xlabel('Leaf grade'); axs[1].set_ylabel('REP (nm)')
save(f, 'p3_rededge.png')

f, ax = plt.subplots(figsize=(10, 5.2))
for col, c, lab, lw in (('r_R', '#1F4E79', 'reflectance', 2.6), ('r_FD', '#C0392B', 'first derivative', 1.8), ('r_CR', '#2E7D32', 'continuum removed', 2.6)):
    i = int(np.nanargmax(np.abs(S[col].values)))
    ax.plot(wl, S[col], color=c, lw=lw, label='%s (max |r| %.2f, %d nm)' % (lab, abs(S[col].values[i]), wl[i]))
    ax.plot(wl[i], S[col].values[i], 'o', ms=12, mfc='white', mec=c, mew=2.8, zorder=5)
ax.axhline(0, color='k', lw=1)
ax.set_ylim(-0.95, 0.8); ax.set_xlim(400, 2400); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Pearson r with grade'); ax.legend(frameon=False, loc='lower right', ncol=1, fontsize=16, borderaxespad=0.1)
save(f, 'p4_corr.png')

mt = pd.read_csv(os.path.join(O, 'L7_metrics.csv'))
order = ['SVM', 'RF', 'k-NN', 'PLS', 'DNN-F1', 'DT-EDNet', 'EfficientNet-B0', 'ResNet18', 'ConvNeXt V2-Atto']
f, axs = plt.subplots(1, 3, figsize=(10, 6.2), sharey=True); f.subplots_adjust(wspace=0.12)
for ax, (task, col, tt, xl) in zip(axs, [('A', 'macro_F1', 'A · detection', 'macro-F1'), ('B', 'QWK', 'B · six grades', 'QWK'), ('C', 'R2', 'C · grade score', 'R²')]):
    d = mt[mt['task'] == task].set_index('model').reindex(order); v = d[col].values
    lo = d['CI_low'].values if col != 'QWK' else np.full(len(v), np.nan); hi = d['CI_high'].values if col != 'QWK' else np.full(len(v), np.nan)
    y = np.arange(len(order))[::-1]; best = int(np.nanargmax(v))
    cols = ['#C0392B' if i == best else ('#1F3864' if d['family'].iloc[i] == 'ML' else '#8FA9C8') for i in range(len(order))]
    ax.barh(y, v, color=cols, height=0.7)
    if col != 'QWK': ax.errorbar(v, y, xerr=[v - lo, hi - v], fmt='none', ecolor='#333333', capsize=3, lw=1.3)
    for yy, vv, h in zip(y, v, hi):
        if np.isnan(vv): ax.text(0.02, yy, 'not run', va='center', fontsize=14, color='#888888', style='italic')
        else: ax.text((h if not np.isnan(h) else vv) + 0.015, yy, '%.2f' % vv, va='center', fontsize=14)
    ax.set_title(tt, fontsize=18); ax.set_xlabel(xl); ax.set_xlim(0, 1.13 if task != 'C' else 0.8); ax.tick_params(axis='x', labelsize=15)
axs[0].set_yticks(np.arange(len(order))[::-1]); axs[0].set_yticklabels(order, fontsize=16)
save(f, 'p6_models.png')

jm = pd.read_csv(os.path.join(O, 'L5_6_jm.csv')); M = np.zeros((6, 6))
for _, r in jm.iterrows(): i, j = G.index(int(r['grade_a'])), G.index(int(r['grade_b'])); M[i, j] = M[j, i] = r['JM']
f, ax = plt.subplots(figsize=(7.2, 6.0)); im = ax.imshow(M, cmap='YlGnBu', vmin=0, vmax=2)
ax.set_xticks(range(6)); ax.set_yticks(range(6)); ax.set_xticklabels(G); ax.set_yticklabels(G); ax.set_xlabel('Leaf grade'); ax.set_ylabel('Leaf grade')
for i in range(6):
    for j in range(6): ax.text(j, i, '%.2f' % M[i, j], ha='center', va='center', fontsize=16, color='white' if M[i, j] > 1.2 else 'black')
cb = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03); cb.set_label('JM distance (0–2)'); ax.spines[:].set_visible(True)
save(f, 'p5_jm.png')

cf = pd.read_csv(os.path.join(O, 'L7_confusion.csv'))
f, axs = plt.subplots(1, 2, figsize=(10, 4.9), gridspec_kw={'width_ratios': [1, 1.9]}); f.subplots_adjust(wspace=0.45)
for ax, (task, mod, labs, tt) in zip(axs, [('A', 'SVM', ['H', 'D'], 'Task A · SVM'), ('B', 'RF', [str(g) for g in G], 'Task B · RF')]):
    d = cf[(cf['task'] == task) & (cf['model'] == mod)]; n = len(labs); cm = np.zeros((n, n)); vals = sorted(set(d['observed']) | set(d['predicted']))
    for _, r in d.iterrows(): cm[vals.index(r['observed']), vals.index(r['predicted'])] = r['n']
    rowp = cm / cm.sum(1, keepdims=True); ax.imshow(rowp, cmap='Blues', vmin=0, vmax=1)
    for i in range(n):
        for j in range(n): ax.text(j, i, '%d' % cm[i, j], ha='center', va='center', fontsize=18 if n == 2 else 14, color='white' if rowp[i, j] > 0.55 else 'black')
    ax.set_xticks(range(n)); ax.set_yticks(range(n)); ax.set_xticklabels(labs); ax.set_yticklabels(labs); ax.set_xlabel('Predicted'); ax.set_ylabel('Observed'); ax.set_title(tt); ax.spines[:].set_visible(True)
save(f, 'p7_confusion.png')
print('poster figures written')

st = pd.read_csv(os.path.join(O, 'L7_strata.csv')); st = st[(st['task'] == 'A') & (st['model'] == 'SVM') & (st['stratum'] != 'date')]
grp = [('leaf_pos', ['L3', 'L5', 'LL'], 'Leaf position', '#1F3864'), ('stage', ['Vegetative', 'Flowering', 'Pod formation'], 'Growth stage', '#2E7D32'), ('variety', ['V1', 'V2', 'V3'], 'Variety', '#B7791F')]
f, axs = plt.subplots(1, 3, figsize=(10, 3.7), sharey=True); f.subplots_adjust(wspace=0.12)
for ax, (k, levs, tt, c) in zip(axs, grp):
    d = st[st['stratum'] == k].set_index('level').reindex(levs)
    ax.bar(range(3), d['value'], color=c, width=0.65)
    for i, (v, n) in enumerate(zip(d['value'], d['n'])): ax.text(i, v + 0.02, '%.2f' % v, ha='center', fontsize=15)
    ax.set_xticks(range(3)); ax.set_xticklabels(['Veg.', 'Flow.', 'Pod'] if k == 'stage' else levs, fontsize=16); ax.set_title(tt, fontsize=18); ax.set_ylim(0, 1.05)
axs[0].set_ylabel('macro-F1')
save(f, 'p8_strata.png')
print('strata figure written')
