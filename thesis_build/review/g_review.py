"""Figures of the review (300 dpi): multiscale framework, corpus composition, white rust infection timeline and sensing windows,
leaf spectra of white-rust grades (author's 2025-26 ASD data), AI and fusion pipeline."""
import os, json, textwrap, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HERE = os.path.dirname(os.path.abspath(__file__)); FG = os.path.join(HERE, 'fig'); os.makedirs(FG, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'savefig.dpi': 300, 'savefig.bbox': 'tight', 'axes.spines.top': False, 'axes.spines.right': False})
from corpus_class import CLASS, YEAR

def box(ax, x, y, w, h, txt, fc, ec='#555555', fs=7.6, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.08', fc=fc, ec=ec, lw=0.8))
    ax.text(x + w / 2, y + h / 2, txt, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal', wrap=True)
def arrow(ax, x1, y1, x2, y2, c='#444444'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='->', color=c, lw=1.1))

# ---------------- Figure 1: multiscale framework
fig, ax = plt.subplots(figsize=(8.6, 5.4)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 6.4)
cols = ['#E8F1FA', '#EAF5E4', '#FDF0E1']
lev = [('Leaf / ground\n(proximal)', 'ASD spectroradiometer (350–2500 nm,\nleaf clip or canopy); hyperspectral imaging;\nthermal; fluorescence; RGB', 'mm–cm; one leaf\nor plant; highest\nspectral detail', 4.75),
       ('UAV (drone)', 'hyperspectral; multispectral; thermal;\nRGB; LiDAR – on one or several\nplatforms, co-registered', 'cm; whole plots;\nflexible timing', 2.95),
       ('Satellite', 'multispectral (Sentinel-2, LISS-IV,\nWorldView, PlanetScope); hyperspectral\n(Hyperion, PRISMA); microwave', '3–30 m; fields\nto regions;\nfixed revisit', 1.15)]
for i, (t, s_, r, y) in enumerate(lev):
    box(ax, 0.1, y, 1.75, 1.25, t, cols[i], fs=7.8, bold=True); box(ax, 2.0, y, 4.45, 1.25, s_, 'white', fs=6.9); box(ax, 6.6, y, 1.55, 1.25, r, '#F5F5F5', fs=6.6)
for y in (4.75, 2.95): arrow(ax, 4.22, y, 4.22, y - 0.55)
box(ax, 8.35, 1.15, 1.55, 4.85, 'AI\n\nfeature selection\n(indices, CR,\nSHAP, ReliefF,\nVIF, SFFS)\n\nmachine learning\n& deep learning\n\nfusion: data,\nfeature, decision', '#F6E6F0', fs=7.0)
for y in (5.37, 3.57, 1.77): arrow(ax, 8.15, y, 8.35, y)
box(ax, 0.1, 0.12, 8.05, 0.75, 'Weather and crop context: temperature, RH, leaf wetness, sowing date, crop stage\n(forecasting models; calendar and crop baseline)', '#FFF8DC', fs=7.0)
arrow(ax, 4.1, 0.87, 4.1, 1.12)
ax.text(5.0, 6.36, 'Outputs: white rust detection (incl. pre-symptomatic), severity grade / disease index, staghead incidence, risk maps', ha='center', fontsize=8, style='italic')
ax.text(4.22, 6.08, 'scaling up ↓   ground truth ↑', ha='center', fontsize=7.2, color='#555555')
fig.savefig(os.path.join(FG, 'f1_framework.png')); plt.close(fig)

# ---------------- Figure 2: corpus composition
P = ['Leaf / ground', 'UAV', 'Satellite / airborne', 'Weather / forecasting', 'Pathogen biology / assessment', 'Methods / reviews']
Mo = ['Hyperspectral', 'Multispectral', 'Thermal', 'RGB / texture', 'Fluorescence', 'Structure (LiDAR, height, radar)', 'Weather / IoT']
cp = {p: sum(p in v[0] for v in CLASS.values()) for p in P}; cm = {m: sum(m in v[1] for v in CLASS.values()) for m in Mo}
yrs = pd.Series([YEAR[k] for k in CLASS if YEAR[k]]); bins = [(1990, 2009), (2010, 2014), (2015, 2019), (2020, 2022), (2023, 2024), (2025, 2026)]
cy = {'%d–%d' % b if b[0] != b[1] else str(b[0]): int(((yrs >= b[0]) & (yrs <= b[1])).sum()) for b in bins}
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.3))
for ax, d, t, c in ((axs[0], cy, '(a) Papers by publication year', '#2F5D8A'), (axs[1], cp, '(b) Papers by platform / theme', '#2E7D32'), (axs[2], cm, '(c) Papers by sensing modality', '#C0392B')):
    k = list(d); v = list(d.values())
    if ax is axs[0]: ax.bar(range(len(k)), v, color=c); ax.set_xticks(range(len(k))); ax.set_xticklabels(k, rotation=30, ha='right', fontsize=7.5); [ax.text(i, x + 0.6, str(x), ha='center', fontsize=7) for i, x in enumerate(v)]
    else: ax.barh(range(len(k)), v, color=c); ax.set_yticks(range(len(k))); ax.set_yticklabels(k, fontsize=7.5); ax.invert_yaxis(); [ax.text(x + 0.5, i, str(x), va='center', fontsize=7) for i, x in enumerate(v)]
    ax.set_title(t, loc='left', fontsize=9, fontweight='bold')
axs[0].set_ylabel('Number of papers'); axs[1].set_xlabel('Number of papers (a paper can count in several groups)'); axs[2].set_xlabel('Number of papers')
fig.tight_layout(); fig.savefig(os.path.join(FG, 'f2_corpus.png')); plt.close(fig)
json.dump(dict(n=len(CLASS), platform=cp, modality=cm, years=cy), open(os.path.join(HERE, 'corpus_counts.json'), 'w'), indent=1)

# ---------------- Figure 3: timeline of white rust infection and sensing windows (values from the cited papers)
fig, ax = plt.subplots(figsize=(7.4, 4.6)); rows = []
rows.append(('Arabidopsis: metabolic and photosynthetic changes\n(Chou et al., 2000)', 6, 8, '#9467BD'))
rows.append(('Arabidopsis: blisters visible from 8 dai (Chou et al., 2000)', 8, 14, '#7F0000'))
rows.append(('Incubation period, 7 Indian isolates (Pandey et al., 2013)', 4, 9, '#D9A400'))
rows.append(('Latent period, 7 Indian isolates (Pandey et al., 2013)', 9, 12, '#F46D43'))
rows.append(('B. juncea: incubation period\n(Mishra et al., 2009; Chatterjee et al., 2022)', 10, 13, '#D73027'))
rows.append(('Light leaf spot, oilseed rape: 92% (Veys et al., 2019)', 12, 12.4, '#1F77B4'))
rows.append(('Wheat leaf rust: 97–100% from 4 dai (Terentev et al., 2023)', 4, 4.4, '#1F77B4'))
rows.append(('Tobacco mosaic virus: up to 95% at 2 dai (Zhu et al., 2017)', 2, 2.4, '#1F77B4'))
rows.append(('Fusarium head blight: PSSR at 3 dai, thermal and\nfluorescence from 5 dai (Mahlein et al., 2019)', 3, 5, '#1F77B4'))
R = rows[::-1]
for k, (lab, a, b, c) in enumerate(R):
    ax.barh(k, b - a if b - a > 0.5 else 0.45, left=a, color=c, height=0.55)
ax.set_yticks(range(len(R))); ax.set_yticklabels([r[0] for r in R], fontsize=7.4); ax.tick_params(axis='y', length=0)
ax.set_xlim(0, 15); ax.set_xticks(range(0, 16, 2)); ax.set_xlabel('Days after inoculation (dai)'); ax.spines['left'].set_visible(False)
ax.axvspan(0, 8, color='#EAF5E4', zorder=0); ax.axhline(3.5, color='#888888', lw=0.7, ls='--')
ax.text(0.15, 8.5, 'White rust (Albugo candida)', ha='left', va='center', fontsize=7.6, fontweight='bold', color='#7F0000')
ax.text(0.15, 3.2, 'Detection windows in other pathosystems', ha='left', va='center', fontsize=7.6, fontweight='bold', color='#1F77B4')
ax.text(4, -0.85, 'before visible blisters (Arabidopsis)', ha='center', fontsize=7.2, color='#2E7D32'); ax.set_ylim(-1.2, 8.8)
fig.savefig(os.path.join(FG, 'f3_timeline.png')); plt.close(fig)

# ---------------- Figure 4: leaf spectra of white-rust grades (author's 2025-26 ASD data, updated methodology)
sp = pd.read_csv('/home/user/meta/thesis_build/asdL2/out/L5_1_spectra_by_grade.csv'); GC = {0: '#1A9850', 1: '#66BD63', 3: '#D9A400', 5: '#F46D43', 7: '#D73027', 9: '#7F0000'}
cnt = pd.read_csv('/home/user/meta/thesis_build/asdL2/out/L2_meta.csv').grade.value_counts()
fig, axs = plt.subplots(1, 2, figsize=(10, 3.5))
for g in GC: axs[0].plot(sp.wavelength, sp['R_mean_g%d' % g], color=GC[g], lw=1.2, label='Grade %d (n = %d)' % (g, cnt[g]))
for g in list(GC)[1:]: axs[1].plot(sp.wavelength, sp['diff_pct_g%d' % g], color=GC[g], lw=1.2, label='Grade %d' % g)
axs[1].axhline(0, color='#777777', lw=0.6)
axs[0].set_title('(a) Mean leaf reflectance of each grade', loc='left', fontsize=9, fontweight='bold'); axs[1].set_title('(b) Difference from grade 0 (%)', loc='left', fontsize=9, fontweight='bold')
for a in axs: a.set_xlabel('Wavelength (nm)'); a.set_xlim(400, 2400); a.legend(fontsize=6.5, frameon=False, ncol=2)
axs[0].set_ylabel('Reflectance'); axs[1].set_ylabel('Difference (%)')
fig.tight_layout(); fig.savefig(os.path.join(FG, 'f4_spectra.png')); plt.close(fig)

# ---------------- Figure 5: AI and fusion pipeline
fig, ax = plt.subplots(figsize=(8.6, 4.6)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 5.6)
src = ['Leaf spectra (ASD)', 'UAV hyperspectral', 'UAV multispectral', 'UAV thermal / RGB', 'Satellite + weather']
for i, s in enumerate(src): box(ax, 0.05, 4.55 - i * 1.0, 1.75, 0.7, s, '#E8F1FA', fs=7.4)
box(ax, 2.1, 0.55, 1.9, 4.7, 'Pre-processing\n\nsplice correction,\nsmoothing, derivatives\n\nradiometric calibration,\nco-registration\n\ncrop / soil / shadow\nmasking\n\nplot extraction', 'white', fs=7.0)
box(ax, 4.3, 0.55, 1.9, 4.7, 'Features\n\nbands, derivatives,\nred-edge parameters\n\nindices, disease\nindices (SDI, WRI)\n\ncontinuum removal\n\ntexture, CTD,\nplant traits', 'white', fs=7.0)
box(ax, 6.5, 0.55, 1.6, 4.7, 'Selection\n\ncorrelation,\nReliefF, SHAP,\nCARS, SPA\n\nVIF, SFFS\n\nredundancy\nfilters', 'white', fs=7.0)
box(ax, 8.35, 2.95, 1.6, 2.3, 'Models\nSVM, RF, PLS,\nk-NN, ELM\nCNN, transformer,\nattention fusion', '#F6E6F0', fs=7.0)
box(ax, 8.35, 0.55, 1.6, 2.15, 'Validation\ngrouped by plot,\nleave-date-out,\nbaseline models,\nbootstrap CI', '#FFF8DC', fs=7.0)
for i in range(5): arrow(ax, 1.8, 4.9 - i * 1.0, 2.1, 4.9 - i * 1.0)
arrow(ax, 4.0, 2.9, 4.3, 2.9); arrow(ax, 6.2, 2.9, 6.5, 2.9); arrow(ax, 8.1, 4.1, 8.35, 4.1); arrow(ax, 9.15, 2.95, 9.15, 2.7)
ax.text(3.05, 5.35, 'data-level fusion', ha='center', fontsize=7.4, color='#2F5D8A', style='italic'); ax.text(6.2, 5.35, 'feature-level fusion', ha='center', fontsize=7.4, color='#2E7D32', style='italic')
ax.text(9.15, 5.35, 'decision-level fusion', ha='center', fontsize=7.4, color='#C0392B', style='italic')
fig.savefig(os.path.join(FG, 'f5_pipeline.png')); plt.close(fig)
print('figures written')

# ---------------- Figure 6: flow diagram of the literature corpus (PRISMA-style)
fig, ax = plt.subplots(figsize=(7.6, 6.4)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 8.6)
L = [(7.3, 'PDF files supplied for the review\nn = 212'), (5.6, 'Unique files\n(byte-identical copies removed)\nn = 161'), (3.9, 'Research papers\nn = 150 files'),
     (2.2, 'Unique papers\n(second copies of the same paper removed)\nn = 129'), (0.3, 'Papers included in the review\nn = 138')]
H = 1.0
for y, t in L: box(ax, 0.3, y, 5.4, H, t, '#E8F1FA', fs=7.6)
for (y1, _), (y2, _) in zip(L[:-1], L[1:]): arrow(ax, 3.0, y1, 3.0, y2 + H)
EX = [(6.95, 'Identical copies removed:\nn = 51'), (5.25, "Author's own reports and\nmethodology drafts excluded:\nn = 11"), (3.55, 'Second copies of a paper\nremoved: n = 21')]
for ym, t in EX:
    box(ax, 6.3, ym - 0.45, 3.5, 0.9, t, '#FDECEA', fs=7.2); ax.plot([3.0, 3.0], [ym, ym], lw=0); arrow(ax, 3.0, ym, 6.3, ym)
box(ax, 6.3, 0.25, 3.5, 1.1, 'Targeted web search (Dec 2026):\nmustard / rapeseed sensing,\nwhite rust assessment:\nn = 9 added', '#EAF5E4', fs=7.2); arrow(ax, 6.3, 0.8, 5.7, 0.8)
fig.savefig(os.path.join(FG, 'f6_prisma.png')); plt.close(fig)

# ---------------- Figure 7: recommended workflow for AI-based multiscale sensing of white rust
fig, ax = plt.subplots(figsize=(9.0, 6.6)); ax.axis('off'); ax.set_xlim(0, 12); ax.set_ylim(0, 9)
cols = [('Ground truth and leaf level', 0.1, '#E8F1FA', ['1. Trial design: inoculated / naturally infected and\nprotected (healthy) plots; varieties × sowing dates',
          '2. Disease assessment: leaf grade 0–9 (Conn et al. 1990;\nBisht et al. 2018); DI; staghead incidence and severity',
          '3. Leaf spectra (ASD): splice correction, Savitzky–Golay,\nderivatives, continuum removal, indices, red edge',
          '4. Feature selection: R² maps, SHAP–CARS, redundancy\nfilter, ReliefF, VIF, SFFS → disease-specific features',
          '5. Leaf models: detection, grade, DI; pre-symptomatic\nwindow (tagged leaves; confirmation of infection)']),
        ('UAV (canopy, plot)', 4.1, '#EAF5E4', ['6. Flights with HS, MS, thermal, RGB at fixed height;\nreference panels, sunshine sensor, GCPs',
          '7. Radiometric calibration, co-registration (native\nresolution), crop / flower / soil / shadow masks',
          '8. Plot and subplot features: spectra, indices, texture,\nCTD, plant traits; leaf indices transferred (scale check)',
          '9. Multimodal models: feature- and decision-level\nfusion; ML and deep learning; SHAP explanation',
          '10. Validation grouped by plot, leave-date-out,\ncalendar/crop baseline, bootstrap intervals']),
        ('Satellite and region', 8.1, '#FDF0E1', ['11. Mustard mask from Sentinel-2 time series\n(rabi season, field-level classification)',
          '12. Red-edge disease indices and phenology-based\nfeatures; UAV-to-satellite calibration and fusion',
          '13. Weather integration: infection windows, sowing\ndate, crop stage; forecasting models',
          '14. Risk and severity maps; early warning at\nvillage / district level',
          '15. Independent testing in new fields and seasons\nwith frozen models'])]
for title, x, fc, steps in cols:
    box(ax, x, 8.2, 3.8, 0.6, title, fc, fs=8.6, bold=True)
    for i, s in enumerate(steps):
        y = 6.9 - i * 1.55; box(ax, x, y, 3.8, 1.15, textwrap.fill(s.replace('\n', ' '), 44), 'white', fs=6.1)
        if i < 4: arrow(ax, x + 1.9, y, x + 1.9, y - 0.4)
arrow(ax, 3.9, 8.5, 4.1, 8.5); arrow(ax, 7.9, 8.5, 8.1, 8.5)
ax.text(6.0, 0.15, 'Leaf indices and models are tested on canopy and satellite data; UAV maps calibrate satellite products; ground truth flows upward at every scale.', ha='center', fontsize=7.4, style='italic')
fig.savefig(os.path.join(FG, 'f7_workflow.png')); plt.close(fig)
print('flow diagrams written')
