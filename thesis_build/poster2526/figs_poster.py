"""Poster figures (4-column A0 layout: final width 7.59 in, printed 1:1) from the 2025-26 ASD leaf analysis (asdL2/out). Run before poster.js."""
import os, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 16, 'axes.titlesize': 17, 'axes.labelsize': 16, 'legend.fontsize': 13, 'xtick.labelsize': 14, 'ytick.labelsize': 14,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': 1.1})
O = '/home/user/meta/thesis_build/asdL2/out'; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fig'); os.makedirs(D, exist_ok=True)
GC = ['#2E7D32', '#9CCC65', '#F9A825', '#FB8C00', '#E53935', '#8E24AA']; G = [0, 1, 3, 5, 7, 9]; FW = 7.59
def save(f, n): f.savefig(os.path.join(D, n), dpi=300, bbox_inches='tight', pad_inches=0.04); plt.close(f)
def tag(ax, t): ax.text(-0.01, 1.02, t, transform=ax.transAxes, fontsize=17, fontweight='bold', ha='right', va='bottom')
m = pd.read_csv(os.path.join(O, 'L2_meta.csv')); S = pd.read_csv(os.path.join(O, 'L5_1_spectra_by_grade.csv')); wl = S['wavelength'].values
sel = json.load(open(os.path.join(O, 'L5_selection.json'))); SP = np.load(os.path.join(O, 'L3_spectra.npz')); w5 = SP['w5']

# 1 leaves of each grade on each date
ct = pd.crosstab(m['date'], m['grade']).reindex(columns=G, fill_value=0)
f, ax = plt.subplots(figsize=(FW, 4.0)); x = np.arange(len(ct)); w = 0.13
for i, g in enumerate(G): ax.bar(x + (i - 2.5) * w, ct[g].values, w, color=GC[i], label='grade %d' % g)
ax.set_xticks(x); ax.set_xticklabels([pd.Timestamp(d).strftime('%d %b 2026') for d in ct.index]); ax.set_ylabel('Number of leaves')
ax.legend(ncol=3, frameon=False, loc='upper left'); ax.set_ylim(0, ct.values.max() * 1.38)
save(f, 'q01_grades.png')

# 2 (a) mean reflectance (b) % difference from grade 0
f, axs = plt.subplots(2, 1, figsize=(FW, 7.0), sharex=True); f.subplots_adjust(hspace=0.1)
for i, g in enumerate(G): axs[0].plot(wl, S['R_mean_g%d' % g], color=GC[i], lw=2.2, label='grade %d' % g)
axs[0].set_ylabel('Reflectance'); axs[0].legend(ncol=2, frameon=False, loc='upper right'); tag(axs[0], 'a')
for i, g in enumerate(G[1:]): axs[1].plot(wl, S['diff_pct_g%d' % g], color=GC[i + 1], lw=2.2)
axs[1].axhline(0, color='k', lw=1)
for xx, t in ((680, 'red'), (800, 'NIR'), (1450, 'water'), (1950, 'water')): axs[1].axvline(xx, color='#9E9E9E', lw=1, ls='--'); axs[1].text(xx + 15, -19, t, fontsize=13, color='#555555')
axs[1].set_ylim(-22, 82); axs[1].set_ylabel('Difference from grade 0 (%)'); axs[1].set_xlabel('Wavelength (nm)'); axs[1].set_xlim(400, 2400); tag(axs[1], 'b')
save(f, 'q02_spectra.png')

# 3 red edge
re_ = pd.read_csv(os.path.join(O, 'L5_1_rededge_by_stratum.csv')); re_ = re_[re_['family'] == 'All leaves'].set_index('grade')
f, axs = plt.subplots(1, 2, figsize=(FW, 3.9), gridspec_kw={'width_ratios': [1.35, 1]}); f.subplots_adjust(wspace=0.42)
k = (wl >= 660) & (wl <= 770)
for i, g in enumerate(G): axs[0].plot(wl[k], S['FD_mean_g%d' % g][k] * 1000, color=GC[i], lw=2.2, label=str(g))
axs[0].set_xlabel('Wavelength (nm)'); axs[0].set_ylabel(r'First derivative ($\times 10^{-3}$)'); axs[0].legend(title='grade', frameon=False, fontsize=12, title_fontsize=12, loc='upper right')
ci = re_.loc[G, 'REP_sd'] / np.sqrt(re_.loc[G, 'n']) * 1.96
axs[1].bar([str(g) for g in G], re_.loc[G, 'REP_mean'], color=GC, yerr=ci, capsize=3); axs[1].set_ylim(697, 712.5)
for i, g in enumerate(G): axs[1].text(i, re_.loc[g, 'REP_mean'] + ci.iloc[i] + 0.3, '%.1f' % re_.loc[g, 'REP_mean'], ha='center', fontsize=11.5, rotation=90, va='bottom')
axs[1].set_xlabel('Leaf grade'); axs[1].set_ylabel('REP (nm)'); tag(axs[0], 'a'); tag(axs[1], 'b')
save(f, 'q03_rededge.png')

# 4 continuum-removed spectra by grade with the 7 absorption regions
CR = np.load(os.path.join(O, 'L4_continuum.npz')); w1, CR1 = CR['w1'], CR['CR1']
f, ax = plt.subplots(figsize=(FW, 4.0))
regs = [(400, 560, 'pig.'), (561, 750, 'chl.'), (930, 1100, '970'), (1110, 1350, '1200'), (1350, 1800, '1450'), (1800, 2100, '1940'), (2100, 2400, '2100–2300')]
for j, (a, b, t) in enumerate(regs):
    ax.axvspan(a, b, color='#E3EDF7' if j % 2 == 0 else '#F3F5F9', zorder=0); ax.text((a + b) / 2, 1.035, t, ha='center', va='bottom', fontsize=11.5, color='#1F3864')
for i, g in enumerate(G): ax.plot(w1, CR1[m['grade'].values == g].mean(0), color=GC[i], lw=1.9, label='grade %d' % g)
ax.set_ylim(0.15, 1.1); ax.set_xlim(400, 2400); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Continuum-removed reflectance')
ax.legend(ncol=2, frameon=False, loc='lower left', bbox_to_anchor=(0.185, 0.0), fontsize=11.5, handlelength=1.3, columnspacing=0.8)
save(f, 'q04_cr.png')

# 5 correlation with the grade
f, ax = plt.subplots(figsize=(FW, 3.9))
for col, c, lab, lw in (('r_R', '#1F4E79', 'reflectance', 2.2), ('r_FD', '#C0392B', 'first derivative', 1.5), ('r_CR', '#2E7D32', 'continuum removed', 2.2)):
    i = int(np.nanargmax(np.abs(S[col].values)))
    ax.plot(wl, S[col], color=c, lw=lw, label='%s (max |r| %.2f, %d nm)' % (lab, abs(S[col].values[i]), wl[i]))
    ax.plot(wl[i], S[col].values[i], 'o', ms=9, mfc='white', mec=c, mew=2.2, zorder=5)
ax.axhline(0, color='k', lw=1); ax.set_ylim(-0.95, 0.8); ax.set_xlim(400, 2400); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Pearson r with grade')
ax.legend(frameon=False, loc='lower right', fontsize=12, borderaxespad=0.1)
save(f, 'q05_corr.png')

# 6 NDSI and RSI R2 maps with the top-5% contour and the best pair
f, axs = plt.subplots(1, 2, figsize=(FW, 3.9)); f.subplots_adjust(wspace=0.32)
for ax, (fn, nm, key) in zip(axs, [('L5_2_NDSI_R2.npy', 'NDSI', 'ndsi'), ('L5_2_RSI_R2.npy', 'RSI', 'rsi')]):
    A = np.load(os.path.join(O, fn)); thr = sel['thresholds'][nm]
    im = ax.imshow(A, origin='lower', extent=[w5[0], w5[-1], w5[0], w5[-1]], cmap='viridis', vmin=0, vmax=0.36, interpolation='nearest')
    ax.contour(w5, w5, np.nan_to_num(A, nan=0), levels=[thr], colors='white', linewidths=1.0)
    a, b = sel[key][0], sel[key][1]; ax.plot(b, a, marker='*', ms=15, mfc='#E53935', mec='white', mew=1.2)
    ax.set_title('%s R² (max %.2f)' % (nm, np.nanmax(A)), fontsize=15); ax.set_xlabel('λ2 (nm)', fontsize=14); ax.set_ylabel('λ1 (nm)', fontsize=14)
    ax.set_xticks([500, 1000, 1500, 2000]); ax.set_yticks([500, 1000, 1500, 2000]); ax.tick_params(labelsize=12)
cb = f.colorbar(im, ax=axs, fraction=0.025, pad=0.02); cb.set_label('R² with grade', fontsize=13); cb.ax.tick_params(labelsize=11)
save(f, 'q06_r2maps.png')

# 7 effective ranges and optimal wavelengths
e = np.array(sel['effective_bands']); br = np.where(np.diff(e) > 5)[0]; st = [e[0]] + list(e[br + 1]); en = list(e[br]) + [e[-1]]
ow = sorted(int(s[2:]) for s in sel['OW'])
f, ax = plt.subplots(figsize=(FW, 3.6))
for a, b in zip(st, en): ax.axvspan(a - 2.5, b + 2.5, color='#FFE08A', alpha=0.75, zorder=0)
ax.plot(wl, S['R_mean_g0'], color=GC[0], lw=2.0); ax.plot(wl, S['R_mean_g9'], color=GC[5], lw=2.0)
ax.plot(ow, np.full(len(ow), 0.02), '|', ms=22, mew=2.4, color='#C0392B')
ax.set_ylim(0, 0.84); ax.set_xlim(400, 2400); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Reflectance')
ax.legend(handles=[Patch(color='#FFE08A', label='effective ranges (237 bands)'), Line2D([], [], color='#C0392B', marker='|', ls='', ms=14, mew=2.4, label='38 optimal wavelengths (FD)'),
                   Line2D([], [], color=GC[0], lw=2, label='grade 0'), Line2D([], [], color=GC[5], lw=2, label='grade 9')], ncol=2, frameon=False, loc='upper right', fontsize=11.5)
save(f, 'q07_effective.png')

# 8 White Rust Index by grade
R5 = SP['R5']; i780, i830 = int(np.where(w5 == 780)[0][0]), int(np.where(w5 == 830)[0][0])
wri = (R5[:, i780] - R5[:, i830]) / (R5[:, i780] + R5[:, i830])
f, ax = plt.subplots(figsize=(FW, 3.3))
bp = ax.boxplot([wri[m['grade'].values == g] for g in G], patch_artist=True, showfliers=False, widths=0.6, medianprops=dict(color='k', lw=1.6))
for p_, c in zip(bp['boxes'], GC): p_.set_facecolor(c); p_.set_alpha(0.9)
ax.set_xticklabels([str(g) for g in G]); ax.set_xlabel('Leaf grade'); ax.set_ylabel('WRI')
ax.text(0.02, 0.04, 'WRI = (R780 − R830)/(R780 + R830)\nr = −0.59 with the grade (training leaves)', transform=ax.transAxes, ha='left', va='bottom', fontsize=12.5)
save(f, 'q08_wri.png')

# 9 JM distance between grades
jm = pd.read_csv(os.path.join(O, 'L5_6_jm.csv')); M = np.zeros((6, 6))
for _, r in jm.iterrows(): i, j = G.index(int(r['grade_a'])), G.index(int(r['grade_b'])); M[i, j] = M[j, i] = r['JM']
f, ax = plt.subplots(figsize=(5.0, 4.2)); im = ax.imshow(M, cmap='YlGnBu', vmin=0, vmax=2)
ax.set_xticks(range(6)); ax.set_yticks(range(6)); ax.set_xticklabels(G); ax.set_yticklabels(G); ax.set_xlabel('Leaf grade'); ax.set_ylabel('Leaf grade')
for i in range(6):
    for j in range(6): ax.text(j, i, '%.2f' % M[i, j], ha='center', va='center', fontsize=12, color='white' if M[i, j] > 1.2 else 'black')
cb = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03); cb.set_label('JM distance (0–2)', fontsize=13); cb.ax.tick_params(labelsize=11); ax.spines[:].set_visible(True)
save(f, 'q09_jm.png')

# 10 tasks A and B: all nine models
mt = pd.read_csv(os.path.join(O, 'L7_metrics.csv'))
order = ['SVM', 'RF', 'k-NN', 'PLS', 'DNN-F1', 'DT-EDNet', 'EfficientNet-B0', 'ResNet18', 'ConvNeXt V2-Atto']
def bars(ax, d, col, ci, xl, tt, xmax):
    v = d[col].values; y = np.arange(len(d))[::-1]; best = int(np.nanargmax(v))
    cols = ['#C0392B' if i == best else ('#1F3864' if d['family'].iloc[i] == 'ML' else '#8FA9C8') for i in range(len(d))]
    ax.barh(y, v, color=cols, height=0.68)
    if ci: ax.errorbar(v, y, xerr=[v - d['CI_low'].values, d['CI_high'].values - v], fmt='none', ecolor='#333333', capsize=2.5, lw=1.1)
    hi = d['CI_high'].values if ci else v
    for yy, vv, h in zip(y, v, hi): ax.text(h + 0.015 * xmax, yy, '%.2f' % vv, va='center', fontsize=12)
    ax.set_title(tt, fontsize=15); ax.set_xlabel(xl, fontsize=14); ax.set_xlim(0, xmax); ax.tick_params(axis='x', labelsize=12); return y
f, axs = plt.subplots(1, 2, figsize=(FW, 4.9), sharey=True); f.subplots_adjust(wspace=0.1)
y = bars(axs[0], mt[mt.task == 'A'].set_index('model').reindex(order).reset_index(), 'macro_F1', True, 'macro-F1 (±95% CI)', 'A · healthy vs diseased', 1.15)
bars(axs[1], mt[mt.task == 'B'].set_index('model').reindex(order).reset_index(), 'QWK', False, 'quadratic weighted kappa', 'B · six grades', 1.0)
axs[0].set_yticks(y); axs[0].set_yticklabels(order, fontsize=13)
save(f, 'q10_models_AB.png')

# 11 task C: five regression models and RF predicted vs observed
c5 = ['SVM', 'RF', 'k-NN', 'PLS', 'DNN-F1']; lab = {'SVM': 'SVR', 'PLS': 'PLSR'}
dC = mt[mt.task == 'C'].set_index('model').reindex(c5).reset_index()
f, axs = plt.subplots(1, 2, figsize=(FW, 3.9), gridspec_kw={'width_ratios': [1, 1.15]}); f.subplots_adjust(wspace=0.55)
y = bars(axs[0], dC, 'R2', True, 'R² (±95% CI)', 'C · models', 0.8); axs[0].set_yticks(y); axs[0].set_yticklabels([lab.get(s, s) for s in c5], fontsize=13)
pr = pd.read_csv(os.path.join(O, 'L6_ml_predictions_RF.csv')); pr = pr[pr.task == 'C']
bp = axs[1].boxplot([pr[pr.y == g]['pred'].values for g in G], positions=G, widths=1.1, patch_artist=True, showfliers=False, medianprops=dict(color='k', lw=1.5))
for p_, c in zip(bp['boxes'], GC): p_.set_facecolor(c); p_.set_alpha(0.9)
axs[1].plot([0, 9], [0, 9], ls='--', color='#555555', lw=1.2); axs[1].set_xlim(-1, 10); axs[1].set_ylim(-0.5, 9.5)
axs[1].set_xticks(G); axs[1].set_xticklabels(G); axs[1].set_xlabel('Observed grade', fontsize=14); axs[1].set_ylabel('Predicted grade (RF)', fontsize=14); axs[1].set_title('RF · test leaves', fontsize=15)
axs[1].text(9.6, 0.1, 'R² 0.50\nRMSE 1.93', ha='right', va='bottom', fontsize=12.5)
save(f, 'q11_taskC.png')

# 12 task A (SVM) by leaf position, growth stage and variety
st_ = pd.read_csv(os.path.join(O, 'L7_strata.csv')); st_ = st_[(st_['task'] == 'A') & (st_['model'] == 'SVM') & (st_['stratum'] != 'date')]
grp = [('leaf_pos', ['L3', 'L5', 'LL'], 'Leaf position', '#1F3864'), ('stage', ['Vegetative', 'Flowering', 'Pod formation'], 'Growth stage', '#2E7D32'), ('variety', ['V1', 'V2', 'V3'], 'Variety', '#B7791F')]
f, axs = plt.subplots(1, 3, figsize=(FW, 2.9), sharey=True); f.subplots_adjust(wspace=0.12)
for ax, (k_, levs, tt, c) in zip(axs, grp):
    d = st_[st_['stratum'] == k_].set_index('level').reindex(levs)
    ax.bar(range(3), d['value'], color=c, width=0.65)
    for i, v in enumerate(d['value']): ax.text(i, v + 0.02, '%.2f' % v, ha='center', fontsize=11.5)
    ax.set_xticks(range(3)); ax.set_xticklabels(['Veg.', 'Flow.', 'Pod'] if k_ == 'stage' else levs, fontsize=12.5); ax.set_title(tt, fontsize=14); ax.set_ylim(0, 1.08)
axs[0].set_ylabel('macro-F1', fontsize=14)
save(f, 'q12_strata.png')
print('poster figures written')
