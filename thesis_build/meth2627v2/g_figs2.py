"""Schematic figures of methodology version 2 (no data): workflow, timeline, Part B chain, model families, leaf chain and link."""
import os, datetime as dt
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 10})
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fig')


def save(fig, n):
    fig.savefig(os.path.join(D, n), dpi=200, bbox_inches='tight'); plt.close(fig)


def boxes(ax, items, fs=9):
    for (x, y, w, h, t, c) in items:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.25,rounding_size=0.8', fc=c, ec='#333', lw=0.8))
        ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=fs)


def arrow(ax, a, b, **k):
    ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='-|>', color='#333', lw=0.9, **k))


G, B_, O, P_, Y, K = '#E2EFDA', '#DDEBF7', '#FCE4D6', '#EDE2F6', '#FFF2CC', '#F4D9D9'

# g01 overall workflow
fig, ax = plt.subplots(figsize=(11.5, 7.4)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
boxes(ax, [(1, 84, 98, 12, 'Part A – Field experiment and data collection: design, inoculation timing (A1.1), healthy-plot protection (A1.2), baseline flight 29 Dec (A2.1),\n13 flights after inoculation, scoring and disease index, ASD leaves, labels, calendar and crop covariates, micrometeorology (A6.1), physiology, Bharatpur, glasshouse', G)], fs=8.6)
boxes(ax, [(1, 62, 31, 15, 'Part B – UAV processing (B1–B13)\ncalibration → 483 bands → smoothing →\nUTM 43N → co-registration → SAM + NDVI\ncrop mask → mean of crop pixels', B_),
           (35, 62, 30, 15, 'Part C – Features of each camera\nHS bands + first derivative, indices,\ntexture; MS; RGB; thermal (CTD, CTR,\nNRCT, difference from healthy)', B_),
           (68, 62, 31, 15, 'Part D – Split and preparation\n7:3 by whole plots; GroupKFold(3);\n22 : 11 network validation; ONE z-score\n(training plots); validation table D7', Y)], fs=8.6)
boxes(ax, [(1, 36, 31, 18, 'Part I – Objective 1\nresponse curves, SHAP-CARS bands,\nWRI, indices, texture, DSF per camera,\nphysiology, baseline analysis (1.8.0),\nweather and microclimate (1.9)', B_),
           (35, 36, 30, 18, 'Part I – Objective 2\n15 sensor sets; SVM, RF, k-NN, PLS;\nDNN-F1, DNN-F2; DT-EDNet and\ncomparison networks; calendar and\ncrop baseline; maps; Bharatpur', B_),
           (68, 36, 31, 18, 'Part I – Objective 3\nhealthy-baseline normalisation;\nlater-infected vs healthy (2, 5, 8 DAI);\nearliest detection day; risk maps', B_)], fs=8.6)
boxes(ax, [(1, 10, 46, 18, 'Part II – Part L: ASD leaf spectra (centre plant)\nL1 checks + splice step → L2 same split → L3 smoothing,\nFD, 5-nm bands, one z-score → L4 indices → L5 leaf\nObjective 1 → L6 models → L7 metrics → L8 calendar and\ncrop baseline → L9 pre-symptomatic leaves', P_),
           (52, 10, 47, 18, 'Part III – Part K: leaf–canopy link\nK1 matching → K2 label agreement → K3 resampling to\ncamera bands → K4 band-wise agreement → K5 overlap of\nselected features (± 10 nm) → K6 leaf indices on UAV\nspectra → K7 frozen leaf model on canopy spectra', K)], fs=8.6)
for x in (16, 50, 84): arrow(ax, (x, 84), (x, 77.5))
arrow(ax, (32.3, 69.5), (34.7, 69.5)); arrow(ax, (65.3, 69.5), (67.7, 69.5))
for x in (16, 50, 84): arrow(ax, (84, 62), (x, 54.5))
arrow(ax, (24, 36), (24, 28.5)); arrow(ax, (47.3, 19), (51.7, 19)); arrow(ax, (50, 36), (75, 28.5))
ax.text(50, 3, 'Everything that learns (selection, tuning, early stopping, z-score constants) uses the 33 training plots only; the 15 test plots are used once.', ha='center', fontsize=9.5, style='italic')
save(fig, 'g01_workflow.png')

# g04 timeline
d0 = dt.date(2026, 11, 15); day = lambda s: (dt.date(*s) - d0).days
fig, ax = plt.subplots(figsize=(11.5, 4.0)); ax.set_ylim(-1.6, 4.6); ax.set_xlim(0, day((2027, 3, 20))); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
ax.axhline(0, color='#333', lw=1)
for k, d in enumerate([(2026, 11, 19), (2026, 11, 26), (2026, 12, 3), (2026, 12, 10)]):
    ax.plot(day(d), 0, 'v', color='#6D4C41', ms=9); ax.text(day(d), -0.6, 'D%d\n%d %s' % (k + 1, d[2], 'Nov' if d[1] == 11 else 'Dec'), ha='center', fontsize=7.5)
ax.plot([day((2026, 12, 29))] * 2, [0.15, 1.15], color='#2E7D32', lw=3); ax.text(day((2026, 12, 29)) - 1, 1.3, '29/12 baseline', rotation=90, fontsize=7, ha='center', va='bottom', color='#2E7D32')
ax.plot(day((2026, 12, 30)), 0, '*', color='#C0392B', ms=16); ax.text(day((2026, 12, 30)) + 1, -0.85, 'inoculation\n30 Dec (evening)', ha='center', fontsize=7.5, color='#C0392B')
pre = [(2027, 1, 1), (2027, 1, 4), (2027, 1, 7)]
post = [(2027, 1, 11), (2027, 1, 18), (2027, 1, 25), (2027, 2, 1), (2027, 2, 8), (2027, 2, 15), (2027, 2, 22), (2027, 3, 1), (2027, 3, 8), (2027, 3, 15)]
for d in pre + post:
    c = '#E67E22' if d in pre else '#2E75B6'; ax.plot([day(d)] * 2, [0.15, 1.15], color=c, lw=2.5)
    ax.text(day(d), 1.3, '%d/%d' % (d[2], d[1]), rotation=90, fontsize=7, ha='center', va='bottom')
for d in [(2027, 1, 7), (2027, 1, 18), (2027, 2, 8), (2027, 3, 1)]: ax.plot(day(d), 2.75, 's', color='#7B1FA2', ms=7)
spr = [dt.date(2026, 12, 29) + dt.timedelta(days=7 * i) for i in range(12)]
for i, d in enumerate(spr):
    if d > dt.date(2027, 3, 15): break
    ax.plot((d - d0).days + (0 if i == 0 else 0), -1.2, '^', color='#00897B', ms=6)
ax.text(day((2026, 11, 17)), -1.25, 'fungicide on the healthy block ▲ (29 Dec, then every 7 days, day after a flight)', fontsize=7.8, color='#00897B')
ax.text(day((2026, 12, 29)) - 2, 3.9, 'flights of all four cameras + scoring of 5 plants per subplot + ASD of the centre plant (baseline + 13 dates)', fontsize=8.5)
ax.text(day((2026, 11, 17)), 2.65, 'physiology (4 dates) ■', fontsize=8.5, color='#7B1FA2')
ax.text(day((2026, 11, 17)), 3.25, 'baseline DAI −1 (green); pre-symptomatic 2, 5, 8 DAI (orange); post-symptomatic 12–75 DAI weekly (blue)', fontsize=8.0)
save(fig, 'g04_timeline.png')

# g06 Part B chain
fig, ax = plt.subplots(figsize=(11.5, 5.0)); ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis('off')
row1 = ['B1 Radiometric\ncalibration', 'B2 Mosaics,\ngeoreferencing', 'B3 HS band subset\n613 → 483', 'B4 Savitzky–Golay\n(5, order 2)', 'B5 UTM 43N,\nclip to field', 'B6 Co-registration\nto HS (no resampling)', 'B7 Plot and\nsubplot ROIs']
row2 = ['B8 Training ROIs\nsoil, shadow, grass,\nmustard + flowers', 'B9 SAM (0.3 rad)\n+ NDVI\n(R898, R684)', 'B10 Crop mask\nNDVI > 0.6 × SAM\nmustard, erode 1 px', 'B11 Crop\npolygons', 'B12 SMACC\nendmembers\n(check only)', 'B13 Subplot spectrum\n= mean of crop-mask\npixels (flowers kept)']
for i, t in enumerate(row1):
    x = 1 + i * 14.1; boxes(ax, [(x, 38, 12.4, 14, t, G)], fs=7.8)
    if i: arrow(ax, (x - 1.5, 45), (x - 0.2, 45))
for i, t in enumerate(row2):
    x = 1 + i * 16.5; boxes(ax, [(x, 12, 14.6, 16, t, B_ if i < 5 else O)], fs=7.8)
    if i: arrow(ax, (x - 1.7, 20), (x - 0.2, 20))
arrow(ax, (92, 38), (8, 28.5), connectionstyle='arc3,rad=-0.12')
ax.text(50, 3, 'Repeated on every date (baseline + 13). Output: one table per camera, one row per subplot and date (mean of crop-mask pixels; temperatures for thermal).', ha='center', fontsize=9)
save(fig, 'g06_processing.png')

# g11 model families and pseudo-image (schematic)
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2), gridspec_kw=dict(width_ratios=[1.6, 1]))
a = ax[0]; a.set_xlim(0, 100); a.set_ylim(0, 100); a.axis('off')
boxes(a, [(2, 70, 30, 24, 'Machine learning\nSVM/SVR, random forest,\nk-NN, PLS-DA/PLSR\n(SFFS ≤ 15 features)', B_),
          (36, 70, 30, 24, 'Feature-fusion networks\nDNN-F1 (input-level)\nDNN-F2 (one sub-network per\ncamera, concatenation)', P_),
          (70, 70, 28, 24, 'Pseudo-image networks\nDT-EDNet, EfficientNet-B0,\nResNet18, ConvNeXt V2\n(Tasks A and B)', O),
          (2, 30, 96, 26, 'Same 33 training plots and same 15 test plots for every model and sensor set; inputs from the one z-score table (Step D3)\nML: SFFS and grid search by GroupKFold(3) over the training plots → refit on all 33 training plots\nNetworks: fit on 22 training plots; early stopping on 11 validation plots → test once', Y)], fs=8.6)
for x in (17, 51, 84): arrow(a, (x, 70), (x, 56.5))
b = ax[1]; k = 5; lab = ['OW'] * 12 + ['VI'] * 5 + ['TF'] * 5 + ['0'] * 3
col = {'OW': '#2E75B6', 'VI': '#E67E22', 'TF': '#C0392B', '0': '#FFFFFF'}
for i in range(k):
    for j in range(k):
        t = lab[i * k + j]; b.add_patch(plt.Rectangle((j, k - 1 - i), 1, 1, fc=col[t], ec='#555'))
        b.text(j + 0.5, k - 0.5 - i, t, ha='center', va='center', fontsize=8, color='w' if t != '0' else 'k')
b.set_xlim(0, k); b.set_ylim(0, k); b.set_aspect('equal'); b.set_xticks([]); b.set_yticks([])
b.set_title('Pseudo-image k × k (k = smallest integer ≥ √p; 22 features → 5 × 5;\nfeature groups in order, empty cells 0) – schematic', fontsize=9)
save(fig, 'g11_models.png')

# g14 leaf chain and link
fig, ax = plt.subplots(figsize=(11.5, 6.0)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
it = ['L1 Leaf table, mean of\n2 readings, checks,\nsplice-step check', 'L2 Same 7:3\nsplit by plot,\n22 : 11 for networks', 'L3 SG smoothing,\n400–2400 nm, FD,\n5-nm bands, z-score', 'L4 48 indices (incl.\nRBI_R) + 3 red-edge\nparameters', 'L5 Leaf Objective 1:\nR² maps, SHAP-CARS,\nWRI, ReliefF, VIF, JM, PCA',
      'L6 ML + DL models\n(leaf DSF)', 'L7 Test leaves:\nmetrics (BA, QWK,\nwithin-one)', 'L8 Calendar and crop\nbaseline (inoculated\nleaves)', 'L9 Pre-symptomatic\nleaves (2, 5, 8 DAI)']
for i, t in enumerate(it):
    x = 1 + (i % 5) * 19.8; y = 70 if i < 5 else 40
    boxes(ax, [(x, y, 17.5, 22, t, P_)], fs=8.2)
    if i % 5: arrow(ax, (x - 2.1, y + 11), (x - 0.2, y + 11))
arrow(ax, (90, 70), (10, 62.5), connectionstyle='arc3,rad=-0.12')
lk = ['K1 Match\nleaves to\nsubplots', 'K2 Centre plant\nvs subplot DI', 'K3 Resample to\nHeadwall / MS\nbands', 'K4 Band-wise\nagreement', 'K5 Overlap of\nOW, VI, WRI\n(± 10 nm)', 'K6 Leaf indices\non UAV spectra', 'K7 Frozen leaf\nmodel on canopy']
for i, t in enumerate(lk):
    x = 1 + i * 14.1; boxes(ax, [(x, 6, 12.4, 20, t, K)], fs=8.0)
    if i: arrow(ax, (x - 1.5, 16), (x - 0.2, 16))
ax.text(50, 30, 'Part K – link of the leaf (Part L) and canopy (Objectives 1–2) results on the same subplots and dates', ha='center', fontsize=9.5, style='italic')
save(fig, 'g14_leaf_chain.png')

# g15 transfer of the HS crop polygons to the native grids with an inner buffer (schematic)
from scipy import ndimage
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
res = 0.05; W, H = 44.0, 30.0
xf = np.arange(0, W, res) + res / 2; yf = np.arange(0, H, res) + res / 2; X, Y = np.meshgrid(xf, yf)
canopy = np.zeros_like(X, bool)
for cx, cy, a, b_, th in [(10, 15, 9, 6, 20), (20, 17, 8, 7, -15), (30, 14, 9, 6, 30), (37, 18, 5, 4, 0), (16, 9, 5, 3.5, 40), (26, 22, 5, 3, -30)]:
    t = np.radians(th); u = (X - cx) * np.cos(t) + (Y - cy) * np.sin(t); v = -(X - cx) * np.sin(t) + (Y - cy) * np.cos(t)
    canopy |= (u / a) ** 2 + (v / b_) ** 2 <= 1
hs = 2.2; nx, ny = int(W // hs), int(H // hs)
hsm = np.zeros((ny, nx), bool)
for i in range(ny):
    for j in range(nx):
        blk = canopy[int(i * hs / res):int((i + 1) * hs / res), int(j * hs / res):int((j + 1) * hs / res)]
        hsm[i, j] = blk.mean() >= 0.5
hsm = ndimage.binary_erosion(hsm)
fine = np.zeros_like(canopy)
ii = np.minimum((Y / hs).astype(int), ny - 1); jj = np.minimum((X / hs).astype(int), nx - 1)
inside = (X < nx * hs) & (Y < ny * hs); fine[inside] = hsm[ii[inside], jj[inside]]
dist = ndimage.distance_transform_edt(fine) * res
def at(x, y):
    i = np.clip((y / res).astype(int), 0, dist.shape[0] - 1); j = np.clip((x / res).astype(int), 0, dist.shape[1] - 1)
    return dist[i, j], fine[i, j]
fig, axs = plt.subplots(1, 4, figsize=(14, 3.9))
cams = [('Hyperspectral mask, 2.2 cm', 2.2, 0.0, 0.0), ('Multispectral, 2.0 cm\ninner buffer 2.2 cm', 2.0, 0.7, 2.2), ('RGB, 0.8 cm\ninner buffer 2.2 cm', 0.8, 0.3, 2.2), ('Thermal, 3.9 cm\ninner buffer 3.9 cm', 3.9, 1.1, 3.9)]
for ax, (title, px, off, b) in zip(axs, cams):
    ax.imshow(canopy, extent=(0, W, 0, H), origin='lower', cmap=matplotlib.colors.ListedColormap(['#F3EBDD', '#CDE8B5']), interpolation='nearest')
    if b == 0:
        for i in range(ny):
            for j in range(nx):
                if hsm[i, j]: ax.add_patch(plt.Rectangle((j * hs, i * hs), hs, hs, fc='#2E7D32', ec='w', lw=0.3, alpha=0.75))
        n_in = int(hsm.sum()); ax.set_title('%s\n%d crop pixels (SAM + NDVI, eroded)' % (title, n_in), fontsize=9)
    else:
        xs = np.arange(off, W, px); ys = np.arange(off, H, px); n_in = n_edge = 0
        for x0 in xs:
            for y0 in ys:
                if x0 + px > W or y0 + px > H: continue
                d, f = at(np.array(x0 + px / 2), np.array(y0 + px / 2))
                if d >= b: ax.add_patch(plt.Rectangle((x0, y0), px, px, fc='#1F5FA8', ec='w', lw=0.2, alpha=0.75)); n_in += 1
                elif f: ax.add_patch(plt.Rectangle((x0, y0), px, px, fc='#E67E22', ec='w', lw=0.2, alpha=0.55)); n_edge += 1
        for x0 in xs: ax.axvline(x0, color='#999', lw=0.25)
        for y0 in ys: ax.axhline(y0, color='#999', lw=0.25)
        ax.contour(X, Y, dist, levels=[b], colors='#C0392B', linewidths=1.1, linestyles='--')
        ax.set_title('%s\n%d pixels used, %d edge pixels left out' % (title, n_in, n_edge), fontsize=9)
    ax.contour(X, Y, fine.astype(float), levels=[0.5], colors='k', linewidths=1.0)
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.set_xticks([0, 10, 20, 30, 40]); ax.set_yticks([0, 10, 20, 30]); ax.tick_params(labelsize=7)
    ax.set_xlabel('cm', fontsize=8)
leg = [Patch(fc='#CDE8B5', label='mustard canopy (ground)'), Patch(fc='#2E7D32', alpha=0.75, label='HS crop-mask pixel'), Line2D([], [], color='k', lw=1, label='crop polygon (Step B11, no pixel size)'),
       Line2D([], [], color='#C0392B', ls='--', lw=1.1, label='inner buffer (Step B10.1)'), Patch(fc='#1F5FA8', alpha=0.75, label='native pixel used (centre inside buffer)'), Patch(fc='#E67E22', alpha=0.55, label='edge pixel left out (may mix crop and soil)')]
fig.subplots_adjust(wspace=0.12, bottom=0.2); fig.canvas.draw()
y0 = axs[0].get_position().y0
fig.legend(handles=leg, loc='upper center', ncol=3, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, y0 - 0.09))
save(fig, 'g15_mask_transfer.png')

# ---------------- Part N (net-house pot study) figures
from matplotlib.patches import Rectangle, Ellipse, Polygon as MPoly, Circle, FancyArrowPatch
# g16 set-up
fig, axs = plt.subplots(1, 3, figsize=(15, 5.2), gridspec_kw={'width_ratios': [1.15, 1.2, 1]})
ax = axs[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis('off'); ax.set_aspect('equal')
ax.add_patch(MPoly([[0.6, 0.8], [9.4, 0.8], [9.4, 4.6], [5, 6.2], [0.6, 4.6]], closed=True, fc='#DCEBF7', ec='#2E75B6', lw=1.5, alpha=0.6))
for i in range(6):
    x = 1.3 + i * 1.35
    ax.add_patch(MPoly([[x - 0.45, 0.8], [x + 0.45, 0.8], [x + 0.55, 1.6], [x - 0.55, 1.6]], closed=True, fc='#B5651D', ec='k', lw=0.6))
    for dx in (-0.22, 0.22):
        ax.plot([x + dx, x + dx], [1.6, 2.6], color='#2E7D32', lw=1.5)
        for yy, ww in ((2.2, 0.55), (2.7, 0.45)):
            ax.add_patch(Ellipse((x + dx, yy), ww, 0.22, angle=25 if dx < 0 else -25, fc='#43A047', ec='none'))
ax.add_patch(Rectangle((8.4, 2.6), 0.6, 0.45, fc='#FFF59D', ec='k', lw=0.6)); ax.text(8.7, 3.25, 'T/RH\nlogger', ha='center', fontsize=7.5)
ax.text(5, 5.0, 'transparent polythene tent on a frame', ha='center', fontsize=9, color='#1F4E79')
ax.text(5, 0.25, '36 inoculated pots (2 plants each): RH > 90% for 72 h after spraying,\nthen closed every night until 18 DAI; 12 mock pots in a second tent', ha='center', fontsize=8.3)
ax.set_title('(a) Step N2 – high humidity after inoculation', fontsize=10)
ax = axs[1]; ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis('off'); ax.set_aspect('equal')
ax.add_patch(Rectangle((0.3, 0.4), 9.4, 0.25, fc='#222', ec='none')); ax.text(8.2, 0.05, 'black matte cloth', fontsize=7.5, ha='center')
ax.add_patch(MPoly([[4.2, 0.65], [5.8, 0.65], [6.0, 1.8], [4.0, 1.8]], closed=True, fc='#B5651D', ec='k', lw=0.8))
for dx in (-0.45, 0.45):
    ax.plot([5 + dx, 5 + dx], [1.8, 3.4], color='#2E7D32', lw=2)
    for yy, ww, a in ((2.4, 1.0, 20), (3.0, 0.9, -20), (3.45, 0.7, 10)):
        ax.add_patch(Ellipse((5 + dx, yy), ww, 0.3, angle=a if dx < 0 else -a, fc='#43A047', ec='none'))
ax.plot([1.0, 1.0], [0.65, 6.6], color='#555', lw=3); ax.plot([1.0, 5.6], [6.6, 6.6], color='#555', lw=3)
for i, (lab, c) in enumerate((('RGB', '#9E9E9E'), ('MX', '#1565C0'), ('TIR', '#C62828'))):
    ax.add_patch(Rectangle((4.15 + i * 0.55, 6.05), 0.48, 0.5, fc=c, ec='k', lw=0.6)); ax.text(4.39 + i * 0.55, 5.8, lab, ha='center', fontsize=7)
ax.annotate('', xy=(6.6, 3.6), xytext=(6.6, 6.05), arrowprops=dict(arrowstyle='<->', lw=1.2))
ax.text(6.75, 4.8, '1.0 m from lens\nto canopy top\n(raised as the\nplants grow)', fontsize=8, va='center')
ax.plot([4.2, 5.8], [3.6, 3.6], ls=':', color='k', lw=0.8)
ax.add_patch(Rectangle((1.8, 0.66), 0.8, 0.12, fc='#EEEEEE', ec='k', lw=0.6)); ax.text(2.2, 0.95, 'reflectance\npanel', ha='center', fontsize=7)
ax.add_patch(Rectangle((7.0, 0.66), 0.7, 0.12, fc='#9E9E9E', ec='k', lw=0.6)); ax.text(7.35, 0.95, 'grey card', ha='center', fontsize=7)
ax.text(1.15, 7.0, 'stand with horizontal boom; cameras point straight down', fontsize=8)
ax.set_title('(b) Step N4 – imaging the pot from above', fontsize=10)
ax = axs[2]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis('off'); ax.set_aspect('equal')
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fc='#222', ec='none'))
ax.add_patch(Rectangle((1.2, 1.2), 7.6, 7.6, fill=False, ec='#FFD54F', lw=1.2, ls='--')); ax.text(5, 9.0, 'camera footprint (about 0.8 × 0.8 m)', ha='center', fontsize=7.5, color='#FFD54F')
ax.add_patch(Circle((5, 5), 2.4, fc='#8D6E63', ec='#5D4037', lw=3))
rng = np.random.default_rng(3)
for cx, cy in ((4.1, 5.2), (5.9, 4.8)):
    for k in range(7):
        a = rng.uniform(0, 2 * np.pi); r = rng.uniform(0.6, 1.4)
        ax.add_patch(Ellipse((cx + r * np.cos(a), cy + r * np.sin(a)), 1.4, 0.55, angle=np.degrees(a), fc='#43A047', ec='#2E7D32', lw=0.4))
for (x, y) in ((1.6, 1.6), (8.0, 1.6), (1.6, 8.0), (8.0, 8.0)):
    ax.add_patch(Rectangle((x, y), 0.45, 0.45, fc='#CFD8DC', ec='k', lw=0.6))
ax.text(5, 1.75, 'aluminium markers in the four corners', ha='center', fontsize=7.5, color='w')
ax.add_patch(Rectangle((6.9, 7.2), 0.9, 0.6, fc='#EEEEEE', ec='k', lw=0.5)); ax.text(7.35, 6.9, 'panel', ha='center', fontsize=7, color='w')
ax.set_title('(c) Top view of one image (2 plants)', fontsize=10)
fig.tight_layout(); save(fig, 'g16_pot_setup.png')

# g17 processing of one pot image (synthetic)
n = 400; px = 0.07   # cm per MX pixel at 1 m (about 0.7 mm)
yy, xx = np.mgrid[0:n, 0:n] * px
cx, cy = n * px / 2, n * px / 2
R = np.full((n, n), 0.04); N = np.full((n, n), 0.05)
rr = np.hypot(xx - cx, yy - cy)
pot = rr < 13.0; soil = rr < 11.8
R[pot] = 0.25; N[pot] = 0.32; R[soil] = 0.20; N[soil] = 0.30
leaf = np.zeros((n, n), bool); diseased = np.zeros((n, n), bool)
rng = np.random.default_rng(5)
for (pxc, pyc) in ((cx - 4, cy + 1.5), (cx + 4, cy - 1.5)):
    for k in range(8):
        a = rng.uniform(0, 2 * np.pi); r = rng.uniform(2.0, 5.5); L_, W_ = rng.uniform(4.5, 6.5), rng.uniform(1.8, 2.6)
        ex, ey = pxc + r * np.cos(a), pyc + r * np.sin(a)
        u = (xx - ex) * np.cos(a) + (yy - ey) * np.sin(a); v = -(xx - ex) * np.sin(a) + (yy - ey) * np.cos(a)
        m = (u / (L_ / 2)) ** 2 + (v / (W_ / 2)) ** 2 <= 1
        leaf |= m
        if k % 3 == 0: diseased |= m
R[leaf] = 0.05; N[leaf] = 0.45
spots = np.zeros((n, n), bool)
idx = np.argwhere(diseased)
for (i, j) in idx[rng.choice(len(idx), 60, replace=False)]:
    spots |= np.hypot(xx - j * px, yy - i * px) < rng.uniform(0.05, 0.12)
spots &= leaf
R[spots] = 0.35; N[spots] = 0.40
for (mx, my) in ((1.0, 1.0), (n * px - 2.0, 1.0), (1.0, n * px - 2.0), (n * px - 2.0, n * px - 2.0)):
    mk = (xx > mx) & (xx < mx + 1.0) & (yy > my) & (yy < my + 1.0); R[mk] = 0.8; N[mk] = 0.8
R += rng.normal(0, 0.006, R.shape); N += rng.normal(0, 0.006, N.shape)
osavi = 1.16 * (N - R) / (N + R + 0.16)
def otsu(v, bins=256):
    h, e = np.histogram(v, bins=bins); c = (e[:-1] + e[1:]) / 2; w = np.cumsum(h); mu = np.cumsum(h * c); mt = mu[-1]
    wb = w[:-1]; wf = w[-1] - wb; mb = mu[:-1] / np.maximum(wb, 1); mf = (mt - mu[:-1]) / np.maximum(wf, 1)
    return c[np.argmax(wb * wf * (mb - mf) ** 2)]
thr = otsu(osavi); mask0 = osavi > thr
lab, nlab = ndimage.label(~mask0)
sizes = ndimage.sum(np.ones_like(lab), lab, range(1, nlab + 1))
small = np.isin(lab, np.where(sizes * (px * 10) ** 2 <= 25)[0] + 1)
mask = mask0 | small
rgb = np.zeros((n, n, 3)); rgb[...] = (0.08, 0.08, 0.08)
rgb[pot] = (0.45, 0.30, 0.20); rgb[soil] = (0.40, 0.30, 0.22); rgb[leaf] = (0.25, 0.55, 0.20); rgb[diseased & leaf] = (0.40, 0.58, 0.22); rgb[spots] = (0.95, 0.95, 0.90)
for (mx, my) in ((1.0, 1.0), (n * px - 2.0, 1.0), (1.0, n * px - 2.0), (n * px - 2.0, n * px - 2.0)):
    mk = (xx > mx) & (xx < mx + 1.0) & (yy > my) & (yy < my + 1.0); rgb[mk] = (0.85, 0.85, 0.88)
T = np.full((n, n), 31.0); T[pot] = 24.5; T[soil] = 26.0; T[leaf] = 18.6; T[diseased & leaf] = 19.4
T += rng.normal(0, 0.15, T.shape); T = T[::2, ::2]
fig, axs = plt.subplots(1, 5, figsize=(17, 4.2))
axs[0].imshow(rgb, origin='lower'); axs[0].set_title('(1) RGB image of a pot\n(white pustules on some leaves)', fontsize=9)
im = axs[1].imshow(osavi, origin='lower', cmap='RdYlGn', vmin=-0.1, vmax=0.8); axs[1].set_title('(2) OSAVI from the calibrated\nMX bands (840, 668 nm)', fontsize=9)
plt.colorbar(im, ax=axs[1], fraction=0.046, pad=0.02)
show = np.zeros((n, n, 3)); show[mask0] = (1, 1, 1); show[small & ~mask0] = (1.0, 0.55, 0.1)
axs[2].imshow(show, origin='lower'); axs[2].set_title('(3) Otsu threshold (OSAVI > %.2f): crop = white;\nfilled small holes (pustules, spots) = orange' % thr, fontsize=9)
im = axs[3].imshow(T, origin='lower', cmap='inferno', vmin=15, vmax=32)
er = ndimage.binary_erosion(mask[::2, ::2], iterations=1)
axs[3].contour(er.astype(float), levels=[0.5], colors='c', linewidths=0.7)
plt.colorbar(im, ax=axs[3], fraction=0.046, pad=0.02); axs[3].set_title('(4) Thermal image (°C) with the\nmask moved in by the inner buffer (cyan)', fontsize=9)
mv = lambda a: float(np.mean(a[mask]))
txt = ('(5) One row per pot and date\n(illustrative numbers)\n\n'
       'pot P07, 25 DAI, DI = 18%%\n'
       'crop pixels: %d\n'
       'OSAVI mean: %.2f\n'
       'NDRE mean: 0.29\n'
       'ExG mean: 0.21\n'
       'Tc mean: %.1f °C\n'
       'CTD = Tc − Ta: −2.4 °C\n'
       'ASD pot spectrum: mean of 12\nleaf readings') % (mask.sum(), mv(osavi), float(np.mean(T[er])))
axs[4].axis('off'); axs[4].text(0.02, 0.98, txt, va='top', fontsize=9.5, family='monospace')
for a in axs[:4]: a.set_xticks([]); a.set_yticks([])
fig.tight_layout(); save(fig, 'g17_pot_processing.png')

# g18 Part N chain
fig, ax = plt.subplots(figsize=(13, 5.6)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
NC = '#E8F5E9'
rows = [['N1 Pots and\ntreatments', 'N2 Inoculation,\npolythene tent', 'N3 Dates and order\nof work', 'N4 RGB, MX, thermal\nimages from above', 'N5 Leaf grades,\npot DI, labels', 'N6 ASD leaf\nspectra → pot', 'N7 Physiology\n(4 dates)'],
        ['N8 Calibration', 'N9 Band alignment,\nco-registration', 'N10 Crop mask\n(OSAVI + Otsu)', 'N11 Pot features\n(crop-mask means)', 'N12 Split by pot,\nscaling'],
        ['N13 Objective 1:\ncharacterisation,\nselection', 'N14 Objective 2:\ndetection, grades,\nDI, fusion', 'N15 Objective 3:\npre-symptomatic', 'N16 Physiology\nestimation', 'N17 Pot vs field\ncomparison']]
for r, items in enumerate(rows):
    y = 72 - r * 31; wbox = 12.6 if r == 0 else 17.5; gap = 13.9 if r == 0 else 19.5
    for i, t in enumerate(items):
        x = 1 + i * gap
        boxes(ax, [(x, y, wbox, 20, t, NC)], fs=8.3)
        if i: arrow(ax, (x - (gap - wbox) + 0.2, y + 10), (x - 0.2, y + 10))
arrow(ax, (95, 72), (10, 61.5)); arrow(ax, (85, 41), (10, 30.5))
save(fig, 'g18_pot_chain.png')
print('figures written')
