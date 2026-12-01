"""Schematic figures (synthetic spectra, no data) for the 2025-26 ASD leaf methodology."""
import os, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from scipy.interpolate import PchipInterpolator
from scipy.signal import savgol_filter
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, 'fig'); os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#666', 'axes.grid': True, 'grid.color': '#e8e8e8', 'grid.linewidth': 0.6})
GR = [0, 1, 3, 5, 7, 9]
COL = dict(zip(GR, ['#84b9f3', '#519ced', '#2370cd', '#1757ac', '#0e3d7e', '#0a2a57']))
wl = np.arange(400, 2401, 1.0)


def leaf(sev=0.0):
    """synthetic leaf spectrum; sev 0 (healthy) to 1 (grade 9): red edge shifts to shorter wavelengths, NIR falls, visible rises (smooth everywhere)"""
    va = [(400, .055), (450, .05), (500, .07), (550, .13), (600, .085), (650, .055), (680, .045), (700, .045), (800, .045)]
    na = [(800, .50), (900, .51), (960, .49), (1000, .50), (1080, .50), (1150, .46), (1200, .43), (1260, .46), (1300, .44), (1400, .30), (1450, .22), (1550, .33),
          (1650, .37), (1750, .34), (1850, .25), (1940, .12), (2050, .20), (2200, .24), (2300, .20), (2400, .15)]
    xv, yv = np.array(va).T; xn, yn = np.array(na).T
    rep = 716 - 14 * sev; nir = 0.50 - 0.08 * sev
    b = PchipInterpolator(xv, yv)(np.minimum(wl, 800)) * (1 + 0.45 * sev)
    L = 1 / (1 + np.exp(-(wl - rep) / 10.5))
    r = b + (nir - b) * L
    hi = wl > 800
    r[hi] = PchipInterpolator(xn, yn)(wl[hi]) * (nir / 0.50)
    return r


def save(fig, n):
    fig.savefig(os.path.join(FIG, n), dpi=220, bbox_inches='tight'); plt.close(fig)


# m01 chain of steps
fig, ax = plt.subplots(figsize=(13, 6.3)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
def box(x, y, w, h, t, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.25,rounding_size=0.8', fc=c, ec='#333', lw=0.8)); ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=8.3)
def arr(a, b): ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='-|>', lw=1.0, color='#333'))
P1, P2, P3, P4 = '#DCEBF7', '#E8F5E9', '#FDE9E7', '#FFF3D6'
rows = [[('L1 Leaf table\nand checks', P1), ('L1.1 Detector join:\nremove 990–1010 nm', P1), ('L2 Split by plot\n33 / 15', P1), ('L3 SG 11/2 per\nsegment, FD, 5 nm', P1), ('L4 Indices and\nred-edge parameters', P1), ('L4.1 Continuum\nremoval (7 regions)', P1)],
        [('L5.1 Leaf response\ncurves by grade', P2), ('L5.2 R² maps →\nSHAP-CARS', P2), ('L5.3 NDSI, RSI,\nWRI', P2), ('L5.4 |r| > 0.9 filter,\nReliefF', P2), ('L5.5 VIF → DSF', P2), ('L5.6 JM; L5.7 PCA', P2)],
        [('L6 Models (ML\nand networks)', P3), ('L7 Test metrics\n(once)', P3), ('L8 Calendar and\ncrop baseline\n(no weather)', P3), ('L9 Pre-symptomatic\n(not applicable)', '#EEEEEE'), ('K1–K7 Leaf–canopy\ncheck, 24 Feb 2026', P4)]]
for r, items in enumerate(rows):
    y = 72 - r * 31; n = len(items); w = 14.2 if n == 6 else 17.5; gap = (100 - 2 - n * w) / (n - 1)
    for i, (t, c) in enumerate(items):
        x = 1 + i * (w + gap); box(x, y, w, 20, t, c)
        if i: arr((x - gap + 0.3, y + 10), (x - 0.3, y + 10))
arr((93, 72), (8, 61.5)); arr((93, 41), (8, 30.5))
ax.text(50, 3, 'Blue: data preparation · green: description (L5.1, L5.7 all leaves) and selection (L5.2–L5.6, training leaves only) · pink: models and evaluation · yellow: leaf–canopy check', ha='center', fontsize=8.5, style='italic')
save(fig, 'm01_chain.png')

# m02 detector join handling (synthetic)
w2 = np.arange(900, 1101, 1.0); r = PchipInterpolator(wl, leaf(0.3))(w2)
raw = r + np.where(w2 >= 1001, 0.0, -0.0)  # SWIR reference
raw = raw.copy(); raw[w2 <= 1000] -= 0.0045 * ((w2[w2 <= 1000] - 900) / 100) ** 2
noise = np.random.default_rng(2).normal(0, 0.0009, len(w2)); raw = raw + noise
fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.8))
ax = axs[0]; ax.plot(w2, raw, color='#555', lw=0.9, label='exported spectrum (illustrative)')
ax.axvline(1000.5, color='#C0392B', ls=':', lw=1); ax.text(1003, raw.min() + 0.002, 'VNIR | SWIR1\njoin (1000/1001 nm)', fontsize=8, color='#C0392B')
ax.set_title('(a) Residual step at the VNIR–SWIR1 join', fontsize=10); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Reflectance'); ax.legend(fontsize=8, frameon=False, loc='lower left')
ax = axs[1]; keep = (w2 < 990) | (w2 > 1010)
a = w2 < 990; b = w2 > 1010
ax.plot(w2[a], savgol_filter(raw[a], 11, 2), color='#1757ac', lw=1.5, label='segment 1 (… 989 nm), smoothed alone')
ax.plot(w2[b], savgol_filter(raw[b], 11, 2), color='#0e3d7e', lw=1.5, ls='--', label='segment 2 (1011 … nm), smoothed alone')
ax.axvspan(990, 1010, color='#f4cccc'); ax.text(1000, raw.max() - 0.002, 'removed\n990–1010 nm', ha='center', fontsize=8, color='#900')
ax.set_title('(b) Band removed; smoothing and derivative per segment', fontsize=10); ax.set_xlabel('Wavelength (nm)'); ax.legend(fontsize=8, frameon=False, loc='lower left')
fig.tight_layout(); save(fig, 'm02_splice.png')

# m03 continuum removal (synthetic)
def hull(x, y):
    pts = []
    for i in range(len(x)):
        while len(pts) >= 2:
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            if (x2 - x1) * (y[i] - y1) - (y2 - y1) * (x[i] - x1) >= 0: pts.pop()
            else: break
        pts.append((x[i], y[i]))
    hx, hy = np.array(pts).T
    return np.interp(x, hx, hy)
r0 = leaf(0.0); m = (wl < 990) | (wl > 1010)
xs, ys = wl[m], r0[m]; hc = hull(xs, ys)
fig, axs = plt.subplots(1, 3, figsize=(15, 3.9))
ax = axs[0]; ax.plot(xs[xs < 990], ys[xs < 990], color='#1757ac', lw=1.2, label='reflectance'); ax.plot(xs[xs > 1010], ys[xs > 1010], color='#1757ac', lw=1.2)
ax.plot(xs, hc, color='#C0392B', lw=1.0, ls='--', label='whole-spectrum hull'); ax.axvspan(990, 1010, color='#f2f2f2')
ax.set_title('(a) Upper convex hull over 400–2400 nm', fontsize=10); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Reflectance'); ax.legend(fontsize=8, frameon=False)
ax = axs[1]; cr = ys / hc; ax.plot(xs[xs < 990], cr[xs < 990], color='#0e3d7e', lw=1.2); ax.plot(xs[xs > 1010], cr[xs > 1010], color='#0e3d7e', lw=1.2)
ax.axvspan(990, 1010, color='#f2f2f2'); ax.set_ylim(0, 1.05); ax.set_title('(b) Continuum-removed spectrum CR = R / R$_c$\n(1 on the hull, first and last band = 1)', fontsize=10); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('CR')
ax = axs[2]; s = (wl >= 561) & (wl <= 750); xr, yr = wl[s], r0[s]
lc = np.interp(xr, [xr[0], xr[-1]], [yr[0], yr[-1]]); lc = np.maximum(lc, hull(xr, yr)); bd = 1 - yr / lc
ax.fill_between(xr, 0, bd, color='#9dc8f7', alpha=0.8, label='absorption area A = Σ BD·Δλ'); ax.plot(xr, bd, color='#1757ac', lw=1.4, label='band depth BD = 1 − CR')
k = bd.argmax(); ax.plot([xr[k]], [bd[k]], 'o', color='#0a2a57'); ax.annotate('MBD at λ$_{MBD}$ = %d nm' % xr[k], (xr[k], bd[k]), xytext=(xr[k] - 40, bd[k] * 0.55), fontsize=8.5, arrowprops=dict(arrowstyle='->', lw=0.8))
ax.set_title('(c) Feature-wise hull, 561–750 nm region:\nBD, MBD, λ$_{MBD}$ and area', fontsize=10); ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Band depth'); ax.set_ylim(0, 1.15); ax.legend(fontsize=8, frameon=False, loc='upper left')
fig.tight_layout(); save(fig, 'm03_continuum.png')

# m04 red-edge parameters (synthetic)
w4 = np.arange(650, 801, 1.0)
fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.9))
for sev, g in ((0.0, 0), (1.0, 9)):
    rr = PchipInterpolator(wl, leaf(sev))(w4); fd = savgol_filter(rr, 11, 2, deriv=1, delta=1.0)
    axs[0].plot(w4, rr, color=COL[g], lw=1.6, label='grade %d (illustrative)' % g)
    s = (w4 >= 680) & (w4 <= 760); k = np.argmax(np.where(s, fd, -1)); axs[1].plot(w4, fd, color=COL[g], lw=1.6, label='grade %d' % g)
    if g == 0: axs[1].fill_between(w4[s], 0, fd[s], color=COL[g], alpha=0.25, label='SD$_r$ = Σ FD·Δλ (680–760 nm)')
    axs[1].plot([w4[k]], [fd[k]], 'o', color=COL[g], mec='white', mew=1.2); axs[1].annotate('REP %d nm, D$_r$' % w4[k], (w4[k], fd[k]), xytext=(w4[k] + 8, fd[k] * (0.95 if g == 0 else 0.7)), fontsize=8.5, arrowprops=dict(arrowstyle='->', lw=0.7))
for ax in axs: ax.axvspan(680, 760, color='#f5f5f5', zorder=0); ax.set_xlabel('Wavelength (nm)'); ax.legend(fontsize=8, frameon=False, loc='upper left')
axs[0].set_ylabel('Reflectance'); axs[0].set_title('(a) Reflectance across the red edge', fontsize=10)
axs[1].set_ylabel('First derivative (nm$^{-1}$)'); axs[1].set_title('(b) First derivative: REP, D$_r$ and SD$_r$', fontsize=10)
fig.tight_layout(); save(fig, 'm04_rededge.png')

# m05 layout of the response-curve figures (synthetic)
fig, axs = plt.subplots(2, 3, figsize=(13.5, 6.6))
titles = ['(a) All leaves', '(b) one panel per variety (V1, V2, V3)', '(c) one panel per growth stage', '(d) one panel per date (4)', '(e) one panel per leaf position (L3, L5, LL)', '(f) difference from grade 0 (%)']
for k, ax in enumerate(axs.ravel()):
    if k < 5:
        for g in GR:
            rr = leaf(g / 9.0); x5 = wl[::5]; y5 = rr[::5]; a = x5 < 990; b = x5 > 1010
            ax.plot(x5[a], y5[a], color=COL[g], lw=1.2, label='Grade %d (n = …)' % g); ax.plot(x5[b], y5[b], color=COL[g], lw=1.2)
        ax.axvspan(990, 1010, color='#f2f2f2'); ax.set_xlim(400, 2400); ax.set_ylim(0, 0.6)
    else:
        r0 = leaf(0)
        for g in GR[1:]:
            d = (leaf(g / 9.0) - r0) / r0 * 100; x5 = wl[::5]; a = x5 < 990; b = x5 > 1010
            ax.plot(x5[a], d[::5][a], color=COL[g], lw=1.2, label='Grade %d' % g); ax.plot(x5[b], d[::5][b], color=COL[g], lw=1.2)
        ax.axhline(0, color='#999', lw=0.8); ax.set_xlim(400, 2400); ax.set_ylim(-30, 60); ax.set_ylabel('Difference from grade 0 (%)')
    ax.set_title(titles[k], fontsize=10); ax.set_xlabel('Wavelength (nm)')
    if k in (0, 3): ax.set_ylabel('Reflectance')
    if k in (0, 5): ax.legend(fontsize=7, frameon=False, loc='upper right')
fig.suptitle('Layout of the leaf-response figures of Step L5.1 (synthetic curves, no data)', fontsize=11, y=1.0)
fig.tight_layout(); save(fig, 'm05_response_layout.png')
print('figures written')
