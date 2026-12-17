"""Figures changed or added in version 3 (schematics only, no data): workflow, per-camera selection chain (with continuum removal
and the |r| > 0.9 rule), glasshouse pot set-up, pot layout, Part N chain and the farmers' field flag method."""
import os, shutil
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Ellipse, Polygon as MPoly
plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 10})
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fig')
G, B_, O, P_, Y, K = '#E2EFDA', '#DDEBF7', '#FCE4D6', '#EDE2F6', '#FFF2CC', '#F4D9D9'


def save(fig, n):
    fig.savefig(os.path.join(D, n), dpi=200, bbox_inches='tight'); plt.close(fig)


def boxes(ax, items, fs=9):
    for (x, y, w, h, t, c) in items:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.25,rounding_size=0.8', fc=c, ec='#333', lw=0.8))
        ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=fs, wrap=True)


def arrow(ax, a, b, **k):
    ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='-|>', color='#333', lw=0.9, **k))


# g01 overall workflow --------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11.5, 7.4)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
boxes(ax, [(1, 84, 98, 12, 'Part A – Field experiment and data collection: design, inoculation (A1.1), healthy-plot protection (A1.2), baseline flight 29 Dec (A2.1),\n13 flights, scoring and disease index, ASD leaves, labels, covariates and station weather, physiology, farmers\' fields (A8), glasshouse pots (A9)', G)], fs=8.6)
boxes(ax, [(1, 62, 31, 15, 'Part B – UAV processing (B1–B13)\ncalibration → 483 bands → smoothing →\nUTM 43N → co-registration → SAM + NDVI\ncrop mask → mean of crop pixels', B_),
           (35, 62, 30, 15, 'Part C – Features of each camera\nHS bands, first derivative, red edge,\ncontinuum removal, indices, texture;\nMS; RGB; thermal (CTD, CTR, NRCT)', B_),
           (68, 62, 31, 15, 'Part D – Split and preparation\n7:3 by whole plots; GroupKFold(3);\n22 : 11 network validation;\nz-score ONCE (training plots, D3)', Y)], fs=8.6)
boxes(ax, [(1, 36, 31, 18, 'Part I – Objective 1 (canopy level)\nresponse curves, SHAP-CARS bands,\nWRI, indices, texture, DSF per camera,\nphysiology, baseline analysis (1.8.0),\nstation weather and disease (1.9)', B_),
           (35, 36, 30, 18, 'Part I – Objective 2 (canopy level)\n15 sensor sets; SVM, RF, k-NN, PLS;\nDNN-F1, DNN-F2; DT-EDNet and\ncomparison networks; calendar and\ncrop baseline; maps; farmers\' fields', B_),
           (68, 36, 31, 18, 'Part I – Objective 3 (canopy level)\nhealthy-baseline normalisation\n+ own-baseline change (3.2);\nlater-infected vs healthy (2, 5, 8 DAI);\nearliest detection day; risk maps', B_)], fs=8.6)
boxes(ax, [(1, 10, 31, 18, 'Part II – Part L (leaf level)\nASD spectra of single graded leaves:\nchecks, smoothing, features, z-score\nonce, Objectives 1–3 with leaves', P_),
           (35, 10, 30, 18, 'Part III – Part K (leaf ↔ canopy)\nmatching, resampling to camera\nbands, overlap of selected features,\nleaf model on canopy spectra', K),
           (68, 10, 31, 18, 'Part N (plant level)\nglasshouse pots, one plant per pot:\nRGB, MS, thermal, HS images +\nASD leaves; Objectives 1–3', O)], fs=8.6)
for x in (16, 50, 84): arrow(ax, (x, 84), (x, 77.5))
arrow(ax, (32.3, 69.5), (34.7, 69.5)); arrow(ax, (65.3, 69.5), (67.7, 69.5))
for x in (16, 50, 84): arrow(ax, (84, 62), (x, 54.5))
arrow(ax, (16, 36), (16, 28.5)); arrow(ax, (32.3, 19), (34.7, 19)); arrow(ax, (50, 36), (50, 28.5))
ax.text(50, 3, 'Everything that learns (selection, tuning, early stopping, z-score constants) uses the training plots (pots, leaves) only; the test plots are used once.', ha='center', fontsize=9.5, style='italic')
save(fig, 'g01_workflow.png')

# g10 selection chain of each camera ------------------------------------------------------------
F = '|r| > 0.9 filter\n(Nitu 2025;\nLin 2024)'
fig, ax = plt.subplots(figsize=(11.5, 7.8)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
cams = [('Hyperspectral', '#E2EFDA', [('Bands R + FD (966)', 'NDSI/RSI maps →\neffective ranges', 'SHAP top 40%\n→ CARS', 'OW 10–15'),
                                     ('Indices: 48 + 3 red edge\n+ 12 continuum removal\n+ NDSI, RSI, WRI (66)', F, 'ReliefF /\nRReliefF', 'VI 5'),
                                     ('PCA texture (24)', F, 'mRMR top 6\n→ TTFI', '6 + TTFI')]),
        ('Multispectral', '#DDEBF7', [('5 bands + 12 indices\n+ best ND (18)', F, 'ReliefF /\nRReliefF', '5'),
                                      ('GLCM of 5 bands (40)', F, 'mRMR top 6\n→ TTFI-MS', '6 + TTFI')]),
        ('RGB', '#FFF2CC', [('6 colour indices +\nH, S, V (9)', F, 'ReliefF /\nRReliefF', '5'),
                            ('GLCM of R, G, B (24)', F, 'mRMR top 6\n→ TTFI-RGB', '6 + TTFI')]),
        ('Thermal', '#FCE4D6', [('6 statistics + 4 normalised\n+ 8 texture (18)', F, 'ReliefF / RReliefF\n(normalised kept)', '5 + 4')])]
y = 97; h = 8.2
for name, col, lanes in cams:
    top = y
    for (a1, b1, c1, d1) in lanes:
        y -= h + 1.6
        boxes(ax, [(11, y, 20, h, a1, col), (34, y, 15, h, b1, '#F2F2F2'), (52, y, 15, h, c1, '#F2F2F2'), (70, y, 9, h, d1, '#FFFFFF')], fs=7.6)
        for x0, x1 in ((31, 34), (49, 52), (67, 70)): arrow(ax, (x0, y + h / 2), (x1, y + h / 2))
        arrow(ax, (79, y + h / 2), (83, y + h / 2))
    yb = y
    ax.add_patch(FancyBboxPatch((0.5, yb), 9, top - yb - 1.6, boxstyle='round,pad=0.3', fc=col, ec='#555555', lw=0.8))
    ax.text(5, (top - 1.6 + yb) / 2, name, rotation=90, ha='center', va='center', fontsize=9, fontweight='bold')
    boxes(ax, [(83, yb, 16, top - yb - 1.6, 'pool → VIF < 10\n→ DSF of the\n' + (name if name == 'RGB' else name.lower()) + ' camera', '#FFFFFF')], fs=8)
    y -= 2.2
ax.text(50, 1.5, 'All inputs are the z-scores of Step D3 (indices and continuum removal computed on reflectance first). Run once on the 33 training plots for each task (A, B, C);\n'
        'redundant = Pearson or Spearman |r| > 0.9 (Nitu et al., 2025; greedy removal of Lin et al., 2024). The four DSFs are joined only for fused sensor sets (Step 2.2).', ha='center', fontsize=8.3, style='italic')
save(fig, 'g10_selection_chain.png')

# g16 glasshouse set-up -------------------------------------------------------------------------
fig, axs = plt.subplots(1, 3, figsize=(15, 5.2), gridspec_kw={'width_ratios': [1.15, 1.2, 1]})
ax = axs[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis('off'); ax.set_aspect('equal')
ax.add_patch(MPoly([[0.6, 0.8], [9.4, 0.8], [9.4, 4.6], [5, 6.2], [0.6, 4.6]], closed=True, fc='#DCEBF7', ec='#2E75B6', lw=1.5, alpha=0.6))
for i in range(6):
    x = 1.3 + i * 1.35
    ax.add_patch(MPoly([[x - 0.45, 0.8], [x + 0.45, 0.8], [x + 0.55, 1.6], [x - 0.55, 1.6]], closed=True, fc='#B5651D', ec='k', lw=0.6))
    ax.plot([x, x], [1.6, 2.8], color='#2E7D32', lw=1.6)
    for yy, ww, a in ((2.1, 0.7, 25), (2.5, 0.6, -25), (2.85, 0.45, 15)):
        ax.add_patch(Ellipse((x, yy), ww, 0.22, angle=a, fc='#43A047', ec='none'))
    for dx, dy in ((-0.18, 2.12), (0.15, 2.5)):
        ax.add_patch(Circle((x + dx, dy), 0.05, fc='#BBDEFB', ec='#0D47A1', lw=0.4))
ax.add_patch(Rectangle((8.4, 2.6), 0.6, 0.45, fc='#FFF59D', ec='k', lw=0.6)); ax.text(8.7, 3.25, 'T/RH\nlogger', ha='center', fontsize=7.5)
ax.text(5, 5.0, 'polythene cover for 3 days', ha='center', fontsize=9, color='#1F4E79')
ax.text(5, 0.25, '10-µL droplets (1.5 × 10$^5$ zoosporangia mL$^{-1}$) on the upper leaf surface;\nRH 80–90%, about 19 °C; healthy pots: water droplets, separate compartment', ha='center', fontsize=8.1)
ax.set_title('(a) Step N2 – droplet inoculation and cover', fontsize=10)
ax = axs[1]; ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis('off'); ax.set_aspect('equal')
ax.add_patch(Rectangle((0.3, 0.4), 9.4, 0.25, fc='#222', ec='none')); ax.text(8.2, 0.05, 'black matte cloth', fontsize=7.5, ha='center')
ax.add_patch(MPoly([[4.2, 0.65], [5.8, 0.65], [6.0, 1.8], [4.0, 1.8]], closed=True, fc='#B5651D', ec='k', lw=0.8))
ax.plot([5, 5], [1.8, 3.4], color='#2E7D32', lw=2)
for yy, ww, a in ((2.3, 1.3, 20), (2.8, 1.1, -20), (3.3, 0.8, 10)):
    ax.add_patch(Ellipse((5, yy), ww, 0.32, angle=a, fc='#43A047', ec='none'))
ax.plot([1.0, 1.0], [0.65, 6.6], color='#555', lw=3); ax.plot([1.0, 6.4], [6.6, 6.6], color='#555', lw=3)
for i, (lab, c) in enumerate((('RGB', '#9E9E9E'), ('MX', '#1565C0'), ('TIR', '#C62828'), ('HS', '#6A1B9A'))):
    ax.add_patch(Rectangle((3.85 + i * 0.6, 6.05), 0.5, 0.5, fc=c, ec='k', lw=0.6)); ax.text(4.1 + i * 0.6, 5.8, lab, ha='center', fontsize=7)
ax.annotate('', xy=(6.9, 3.5), xytext=(6.9, 6.05), arrowprops=dict(arrowstyle='<->', lw=1.2))
ax.text(7.05, 4.8, '1.0 m from lens\nto canopy top\n(raised as the\nplant grows)', fontsize=8, va='center')
ax.add_patch(Rectangle((1.8, 0.66), 0.8, 0.12, fc='#EEEEEE', ec='k', lw=0.6)); ax.text(2.2, 0.95, 'reflectance\npanel', ha='center', fontsize=7)
ax.add_patch(Rectangle((7.0, 0.66), 0.7, 0.12, fc='#9E9E9E', ec='k', lw=0.6)); ax.text(7.35, 0.95, 'grey card', ha='center', fontsize=7)
ax.text(1.15, 7.0, 'stand with boom; HS line scanner moves along the boom', fontsize=8)
ax.set_title('(b) Step N4 – imaging the plant from above', fontsize=10)
ax = axs[2]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis('off'); ax.set_aspect('equal')
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fc='#222', ec='none'))
ax.add_patch(Rectangle((1.2, 1.2), 7.6, 7.6, fill=False, ec='#FFD54F', lw=1.2, ls='--')); ax.text(5, 9.0, 'camera footprint (about 0.8 × 0.8 m)', ha='center', fontsize=7.5, color='#FFD54F')
ax.add_patch(Circle((5, 5), 2.4, fc='#8D6E63', ec='#5D4037', lw=3))
import numpy as np
rng = np.random.default_rng(3)
for k in range(10):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(0.5, 1.6)
    ax.add_patch(Ellipse((5 + r * np.cos(a), 5 + r * np.sin(a)), 1.6, 0.6, angle=np.degrees(a), fc='#43A047', ec='#2E7D32', lw=0.4))
for (x, y) in ((1.6, 1.6), (8.0, 1.6), (1.6, 8.0), (8.0, 8.0)):
    ax.add_patch(Rectangle((x, y), 0.45, 0.45, fc='#CFD8DC', ec='k', lw=0.6))
ax.text(5, 1.75, 'aluminium markers in the four corners', ha='center', fontsize=7.5, color='w')
ax.add_patch(Rectangle((6.9, 7.2), 0.9, 0.6, fc='#EEEEEE', ec='k', lw=0.5)); ax.text(7.35, 6.9, 'panel', ha='center', fontsize=7, color='w')
ax.set_title('(c) Top view of one image (one plant)', fontsize=10)
fig.tight_layout(); save(fig, 'g16_pot_setup.png')

# g18 Part N chain ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(13, 5.6)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
NC = '#E8F5E9'
rows = [['N1 Pots, plants\nand layout', 'N2 Droplet\ninoculation, cover', 'N3 Dates and order\nof work', 'N4 RGB, MX, thermal,\nHS images from above', 'N5 Leaf grades,\nplant DI, labels', 'N6 ASD leaf\nspectra (leaf level)', 'N7 Physiology\n(4 dates)'],
        ['N8 Calibration', 'N9 Band alignment,\nco-registration', 'N10 Crop mask\n(OSAVI + Otsu)', 'N11 Plant features\n(crop-mask means)', 'N12 Split by pot,\nz-score once'],
        ['N13 Objective 1:\ncharacterisation,\nselection', 'N14 Objective 2:\ndetection, grades,\nDI, fusion', 'N15 Objective 3:\npre-symptomatic', 'N16 Physiology\nestimation', 'N17 Plant vs field\ncomparison']]
for r, items in enumerate(rows):
    y = 72 - r * 31; wbox = 12.6 if r == 0 else 17.5; gap = 13.9 if r == 0 else 19.5
    for i, t in enumerate(items):
        x = 1 + i * gap
        boxes(ax, [(x, y, wbox, 20, t, NC)], fs=8.3)
        if i: arrow(ax, (x - (gap - wbox) + 0.2, y + 10), (x - 0.2, y + 10))
arrow(ax, (95, 72), (10, 61.5)); arrow(ax, (85, 41), (10, 30.5))
save(fig, 'g18_pot_chain.png')

# g19 glasshouse pot layout (the user's design) -------------------------------------------------
HEALTHY = [[('D3V1', 4), ('D1V2', 5), ('D4V1', 12)], [('D1V3', 3), ('D4V3', 6), ('D3V2', 11)], [('D2V2', 2), ('D1V1', 7), ('D3V3', 10)], [('D4V2', 1), ('D2V3', 8), ('D2V1', 9)]]
R3 = [[('D1V2', 13), ('D4V3', 20), ('D3V3', 21)], [('D4V1', 14), ('D2V2', 19), ('D2V1', 22)], [('D3V1', 15), ('D4V2', 18), ('D1V3', 23)], [('D2V3', 16), ('D3V2', 17), ('D1V1', 24)]]
R2 = [[('D4V1', 28), ('D3V3', 29), ('D3V1', 36)], [('D2V3', 27), ('D1V2', 30), ('D2V2', 35)], [('D4V2', 26), ('D2V1', 31), ('D1V1', 34)], [('D1V3', 25), ('D3V2', 32), ('D4V3', 33)]]
R1 = [[('D3V1', 37), ('D3V2', 44), ('D4V2', 45)], [('D1V3', 38), ('D2V1', 43), ('D4V3', 46)], [('D2V2', 39), ('D1V2', 42), ('D4V1', 47)], [('D2V3', 40), ('D1V1', 41), ('D3V3', 48)]]
fig, ax = plt.subplots(figsize=(12.5, 5.2)); ax.set_xlim(0, 100); ax.set_ylim(0, 46); ax.axis('off')
groups = [(HEALTHY, 2, '#F4C7A9', 'HEALTHY (12 pots)\nisolation compartment'), (R3, 28, '#CFE8C9', 'R3 (12 pots)'), (R2, 52, '#FFF1B8', 'R2 (12 pots)'), (R1, 76, '#D9D9D9', 'R1 (12 pots)')]
for grid, x0, col, lab in groups:
    for r, row in enumerate(grid):
        for c, (code, n) in enumerate(row):
            cx, cy = x0 + 3.5 + c * 7.2, 38 - r * 8.5
            ax.add_patch(Ellipse((cx, cy), 6.0, 7.2, fc=col, ec='#666', lw=0.8))
            ax.text(cx, cy + 1.0, code, ha='center', va='center', fontsize=8.2, fontweight='bold'); ax.text(cx, cy - 1.6, str(n), ha='center', va='center', fontsize=8)
    ax.text(x0 + 10.7, 2.3, lab, ha='center', va='center', fontsize=8.6, fontweight='bold', color='#1F4E79')
ax.add_patch(Rectangle((0.6, 5.2), 23.2, 39.4, fill=False, ec='#555', ls='--', lw=1.0))
ax.add_patch(Rectangle((26.6, 5.2), 72.6, 39.4, fill=False, ec='#333', lw=1.0))
ax.text(63, 45.4, 'Inoculated compartment (white rust, 1.5 × 10$^5$ zoosporangia mL$^{-1}$)', ha='center', fontsize=9)
ax.text(12.2, 45.4, 'Isolation compartment', ha='center', fontsize=9)
save(fig, 'g19_pot_layout.png')

# g20 farmers' field flag method (schematic of Ma et al. 2026, supplied by the user) --------------
SRC = '/tmp/claude-0/-home-user-meta/c5704ca0-f1ca-5695-b9e0-a810fbe166a9/scratchpad/imgs/img3.png'
if os.path.exists(SRC): shutil.copyfile(SRC, os.path.join(D, 'g20_flags_ma.png'))
assert os.path.exists(os.path.join(D, 'g20_flags_ma.png'))
print('v3 figures written')
