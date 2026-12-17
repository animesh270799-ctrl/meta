import json, sys
src = json.load(open("/home/user/meta/thesis_build/uavhs/notebooks/smacc_30_endmembers_per_plot.ipynb"))
fn = "".join([c for c in src["cells"] if c["cell_type"] == "code"][1]["source"])
fn = fn[:fn.index("def one_band(")] + fn[fn.index("def read_rois("):fn.index("def read_pixels(")]
fn = fn.replace("# ===== 2. Functions =====", "# ===== 2. Functions =====")
cells = []
def md(t): cells.append({"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(True)})
def code(t): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.strip("\n").splitlines(True)})
md("""
# White Rust Index map – NDSI(780, 830) on the 48 plots (24 Feb 2026 image)

**Index (leaf step 5.3):** WRI = NDSI(780, 830) = (R780 − R830) / (R780 + R830), weight w = 0, no third band.
- At leaf level its correlation with the disease grade was r = −0.591, so a **lower index means more disease**.
- The band pair was searched as in Thenkabail et al. (2004); the index form follows Mahlein et al. (2013).

**Image:** `D:\\Coalighned\\24_02_2026\\subset_200526` (BIL, 483 bands, background = 0, **no offset**). The index is a ratio, so it is computed on the reflectance without the +0.17925 offset.
**Plots:** `D:\\Coalighned\\24_02_2026\\48_plot_roi_new.xml` (`ROI #k` = Plot k).
**Output folder:** `D:\\Coalighned\\24_02_2026`

**Steps**
1. Make 5-nm bands like the leaf data: R780 = mean of the image bands within 780 ± 2.5 nm (779.1, 780.8); R830 = mean within 830 ± 2.5 nm (828.3, 830.1, 831.8).
2. Compute the index for every crop pixel inside the 48 plots. Background (0) and pixels with R780 or R830 ≤ 0 are left out.
3. Map 1 – pixel map of the index. The colour legend is a disease gradient: green = healthy (high index), red = more disease (low index).
4. Map 2 – plot mean of the index next to the plot DI from the field scoring, on the same green → red gradient, plus a scatter of index vs DI.
5. Save the index image (ENVI, georeferenced), the maps (PNG, 300 dpi) and a CSV of plot statistics.

Edit only cell 1, then run all cells. Needs `numpy` and `matplotlib`.
""")
code(r'''
# ===== 1. Settings (edit only this cell) =====
import os
IMG_FOLDER = r"D:\Coalighned\24_02_2026"
IMG_NAME   = "subset_200526"                      # header: subset_200526.hdr (no offset)
ROI_XML    = r"D:\Coalighned\24_02_2026\48_plot_roi_new.xml"
OUT_FOLDER = r"D:\Coalighned\24_02_2026"
OUT_NAME   = "WRI_NDSI780_830_240226"             # index image + PNG maps + CSV get this name
BAND1, BAND2, HALF = 780, 830, 2.5                # NDSI(780, 830) with 5-nm bands (± 2.5 nm)
LINES_PER_BLOCK = 64
# Plot DI (%) from your 24_02_26_Plot_DI.xlsx (sheet Plot_DI, column J) – change here if you correct a score
DI = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0, 9: 0.0, 10: 0.0, 11: 0.0, 12: 0.0,
      13: 33.33, 14: 37.78, 15: 28.89, 16: 31.85, 17: 31.11, 18: 26.67, 19: 46.67, 20: 44.44, 21: 28.89, 22: 37.78,
      23: 34.81, 24: 67.41, 25: 45.19, 26: 42.22, 27: 39.26, 28: 44.44, 29: 46.67, 30: 64.44, 31: 62.22, 32: 44.44,
      33: 40.0, 34: 43.7, 35: 58.52, 36: 57.78, 37: 53.33, 38: 43.7, 39: 51.11, 40: 51.11, 41: 58.52, 42: 65.93,
      43: 42.22, 44: 42.22, 45: 27.41, 46: 35.56, 47: 57.78, 48: 42.22}
''')
code(fn)
code(r'''
# ===== 3. Open the image and mark the pixels of every plot =====
hdr_txt, H = read_hdr(os.path.join(IMG_FOLDER, IMG_NAME + ".hdr"))
img = open_envi(find_data(IMG_FOLDER, IMG_NAME), H)
S, L, B, INTER, MP = H["samples"], H["lines"], H["bands"], H["interleave"], H["map"]
WL = H["wavelength"]
B2 = min(100, B - 1)                                    # band 101: second band for the background test
i1 = np.where(np.abs(WL - BAND1) <= HALF)[0]
i2 = np.where(np.abs(WL - BAND2) <= HALF)[0]
assert len(i1) and len(i2), "no image band near 780 or 830 nm"
print(f"Image {S} x {L} x {B} bands, {INTER}")
print(f"R{BAND1} = mean of bands {', '.join(f'{w:.1f}' for w in WL[i1])} nm;  R{BAND2} = mean of {', '.join(f'{w:.1f}' for w in WL[i2])} nm")

rois = read_rois(ROI_XML)
PID = np.zeros((L, S), dtype=np.int16)                  # plot number of every pixel (0 = not in a plot)
for p, polys in rois.items():
    rows, cols, outside = plot_pixels(polys, S, L, MP)
    PID[rows, cols] = p
print(f"{len(rois)} plots; pixels inside plots: {int((PID > 0).sum()):,}")
''')
code(r'''
# ===== 4. Index for every crop pixel inside the plots =====
NDSI = np.full((L, S), np.nan, dtype=np.float32)
need = np.unique(np.r_[0, B2, i1, i2])                  # bands to read
t0 = time.time()
for l0 in range(0, L, LINES_PER_BLOCK):
    l1 = min(L, l0 + LINES_PER_BLOCK)
    if not (PID[l0:l1] > 0).any():
        continue
    x = (np.array(img[l0:l1][:, need, :]) if INTER == "bil" else window(img, INTER, l0, l1, 0, S)[:, need, :]).astype(np.float64)   # (lines, bands read, samples)
    k = {b: j for j, b in enumerate(need)}
    bg = (x[:, k[0], :] == 0) & (x[:, k[B2], :] == 0)
    r1 = x[:, [k[b] for b in i1], :].mean(axis=1)
    r2 = x[:, [k[b] for b in i2], :].mean(axis=1)
    ok = (PID[l0:l1] > 0) & ~bg & (r1 > 0) & (r2 > 0)
    nd = np.where(ok, (r1 - r2) / np.where(ok, r1 + r2, 1), np.nan)
    NDSI[l0:l1] = nd
print(f"done in {time.time() - t0:.0f} s; index pixels: {int(np.isfinite(NDSI).sum()):,}")
v = NDSI[np.isfinite(NDSI)]
print(f"index: min {v.min():.4f}, 2% {np.percentile(v, 2):.4f}, median {np.median(v):.4f}, 98% {np.percentile(v, 98):.4f}, max {v.max():.4f}")
''')
code(r'''
# ===== 5. Plot statistics and saved files =====
from scipy import stats as st   # only for the correlation p-value; comes with Anaconda
plots = sorted(rois)
rowsout, pm = [], {}
for p in plots:
    v = NDSI[(PID == p) & np.isfinite(NDSI)]
    pm[p] = float(np.mean(v)) if len(v) else np.nan
    rowsout.append([p, len(v), f"{pm[p]:.5f}", f"{np.median(v):.5f}" if len(v) else "", f"{np.std(v, ddof=1):.5f}" if len(v) > 1 else "", DI[p]])
base = os.path.join(OUT_FOLDER, OUT_NAME)
with open(base + "_plots.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Plot", "Pixels", "Mean index", "Median index", "SD index", "Plot DI (%)"])
    w.writerows(rowsout)

# ENVI image of the index (1 band, float32, same map info; -9999 = no data)
out = np.where(np.isfinite(NDSI), NDSI, -9999).astype("<f4")
out.tofile(base + ".dat")
mi = re.search(r"map info\s*=\s*\{.*?\}", hdr_txt, re.S | re.I).group(0)
cs = re.search(r"coordinate system string\s*=\s*\{.*?\}", hdr_txt, re.S | re.I)
with open(base + ".hdr", "w", encoding="utf-8") as f:
    f.write("ENVI\ndescription = {\n  White Rust Index NDSI(%d, %d) = (R%d - R%d)/(R%d + R%d), 5-nm bands, crop pixels of the 48 plots, image %s [%s]}\n"
            % (BAND1, BAND2, BAND1, BAND2, BAND1, BAND2, IMG_NAME, time.ctime()))
    f.write(f"samples = {S}\nlines   = {L}\nbands   = 1\nheader offset = 0\nfile type = ENVI Standard\ndata type = 4\ninterleave = bsq\nbyte order = 0\n")
    f.write(mi + "\n" + (cs.group(0) + "\n" if cs else ""))
    f.write(f"band names = {{WRI NDSI({BAND1},{BAND2})}}\ndata ignore value = -9999\n")

x = np.array([pm[p] for p in plots]); y = np.array([DI[p] for p in plots])
r_all, p_all = st.pearsonr(x, y)
d = y > 0
r_dis, p_dis = st.pearsonr(x[d], y[d])
print(f"Plot mean index vs DI: all {len(x)} plots r = {r_all:+.2f} (p = {p_all:.3f});  inoculated plots only r = {r_dis:+.2f} (p = {p_dis:.3f})")
print("Saved:", base + ".dat/.hdr,", base + "_plots.csv")
''')
code(r'''
# ===== 6. Map 1 – pixel map of the index with a disease-gradient legend =====
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Polygon as MplPolygon

rr, cc = np.nonzero(PID > 0)
pad = 20
R0, R1 = max(0, rr.min() - pad), min(L, rr.max() + pad)
C0, C1 = max(0, cc.min() - pad), min(S, cc.max() + pad)
vals = NDSI[np.isfinite(NDSI)]
VMIN, VMAX = np.percentile(vals, [2, 98])                # stretch: 2-98 % of the crop pixels
CMAP = plt.get_cmap("RdYlGn")                            # red = low index = more disease, green = healthy
m_per_px_x = MP["dx"] * 111320 * np.cos(np.radians(MP["y0"]))
m_per_px_y = MP["dy"] * 110950

def outlines(ax, label=True):
    for p, polys in rois.items():
        for v in polys:
            x, y = geo_to_pix(v[:, 0], v[:, 1], MP)
            ax.add_patch(MplPolygon(np.column_stack([x - C0, y - R0]), closed=True, fill=False, lw=0.6, ec="black"))
        if label:
            pr, pc = np.nonzero(PID == p)
            if len(pr):
                ax.text(pc.mean() - C0, pr.mean() - R0, str(p), ha="center", va="center", fontsize=7, fontweight="bold",
                        color="black", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.7))

def map_extras(ax):
    ax.set_xlim(0, C1 - C0); ax.set_ylim(R1 - R0, 0); ax.set_axis_off()
    bar_m = 5
    bar_px = bar_m / m_per_px_x
    x0, y0 = 0.04 * (C1 - C0), 0.96 * (R1 - R0)
    ax.plot([x0, x0 + bar_px], [y0, y0], color="black", lw=3)
    ax.text(x0 + bar_px / 2, y0 - 0.015 * (R1 - R0), f"{bar_m} m", ha="center", va="bottom", fontsize=8)
    ax.annotate("N", xy=(0.95, 0.95), xytext=(0.95, 0.85), xycoords="axes fraction", ha="center", fontsize=10,
                fontweight="bold", arrowprops=dict(arrowstyle="-|>", color="black"))

def gradient_bar(fig, ax, im, label, top="Healthy", bottom="More disease"):
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label(label, fontsize=9)
    cb.ax.text(0.5, 1.02, top, transform=cb.ax.transAxes, ha="center", va="bottom", fontsize=9, color="#1A9850", fontweight="bold")
    cb.ax.text(0.5, -0.02, bottom, transform=cb.ax.transAxes, ha="center", va="top", fontsize=9, color="#D73027", fontweight="bold")
    return cb

fig, ax = plt.subplots(figsize=(11, 9))
ax.imshow(np.full((R1 - R0, C1 - C0), 1.0), cmap=ListedColormap(["#EEEEEE"]), vmin=0, vmax=1)   # light grey = not crop / outside plots
im = ax.imshow(NDSI[R0:R1, C0:C1], cmap=CMAP, vmin=VMIN, vmax=VMAX, interpolation="nearest")
outlines(ax)
map_extras(ax)
gradient_bar(fig, ax, im, f"White Rust Index NDSI({BAND1}, {BAND2})")
ax.set_title(f"White Rust Index NDSI({BAND1}, {BAND2}) – crop pixels of the 48 plots, 24 Feb 2026\n"
             "lower index = more white rust (leaf-level r = −0.59); grey = soil/background", fontsize=11)
plt.tight_layout()
plt.savefig(base + "_pixel_map.png", dpi=300)
plt.show()
print("Saved:", base + "_pixel_map.png")
''')
code(r'''
# ===== 7. Map 2 – plot mean of the index next to the field DI, and index vs DI =====
PM = np.full((R1 - R0, C1 - C0), np.nan)
DIM = np.full((R1 - R0, C1 - C0), np.nan)
sub = PID[R0:R1, C0:C1]
for p in plots:
    PM[sub == p] = pm[p]
    DIM[sub == p] = DI[p]
pv = np.array([pm[p] for p in plots])
fig = plt.figure(figsize=(17, 6.5))
ax1 = fig.add_subplot(1, 3, 1); ax2 = fig.add_subplot(1, 3, 2); ax3 = fig.add_subplot(1, 3, 3)
for ax in (ax1, ax2):
    ax.imshow(np.full(PM.shape, 1.0), cmap=ListedColormap(["#F5F5F5"]), vmin=0, vmax=1)
im1 = ax1.imshow(PM, cmap=CMAP, vmin=np.nanmin(pv), vmax=np.nanmax(pv), interpolation="nearest")
outlines(ax1); map_extras(ax1)
gradient_bar(fig, ax1, im1, "Plot mean index")
ax1.set_title(f"Plot mean NDSI({BAND1}, {BAND2})", fontsize=11)
im2 = ax2.imshow(DIM, cmap="RdYlGn_r", vmin=0, vmax=max(DI.values()), interpolation="nearest")
outlines(ax2); map_extras(ax2)
gradient_bar(fig, ax2, im2, "Plot DI (%)", top="Severe", bottom="Healthy")
ax2.set_title("Plot DI (%) from field scoring", fontsize=11)
col = ["#1A9850" if DI[p] == 0 else "#D73027" for p in plots]
ax3.scatter([DI[p] for p in plots], pv, c=col, s=30, edgecolor="black", lw=0.4)
ax3.set_xlabel("Plot DI (%)"); ax3.set_ylabel(f"Plot mean NDSI({BAND1}, {BAND2})")
ax3.set_title(f"All plots r = {r_all:+.2f} (p = {p_all:.3f})\ninoculated plots r = {r_dis:+.2f} (p = {p_dis:.3f})", fontsize=10)
ax3.scatter([], [], c="#1A9850", label="Healthy block (1–12)"); ax3.scatter([], [], c="#D73027", label="Inoculated (13–48)")
ax3.legend(frameon=False, fontsize=8)
plt.tight_layout()
plt.savefig(base + "_plot_map_vs_DI.png", dpi=300)
plt.show()
print("Saved:", base + "_plot_map_vs_DI.png")
''')
md("""
**Reading the maps**
- **Legend.** Green = high index = healthy, red = low index = more disease, the direction found on leaves (r = −0.59). The colours are stretched to 2–98 % of the crop pixels, so they show *relative* differences on this date. They are not DI values: the leaf threshold cannot be moved to the canopy without calibration.
- **What to compare.** Map 2 puts the plot mean index next to the field DI, and the scatter gives the correlation.
- **Background.** Grey = background (soil, shadow, outside the crop ROI mask) or outside the plots.

**Open in ENVI / ArcGIS:** `D:\\Coalighned\\24_02_2026\\WRI_NDSI780_830_240226.hdr` (1 band, float32, georeferenced, no data = −9999).

**References:** Thenkabail, P.S., Enclona, E.A., Ashton, M.S., Van Der Meer, B. (2004). Accuracy assessments of hyperspectral waveband performance for vegetation analysis applications. *Remote Sensing of Environment* 91, 354–376. — Mahlein, A.-K., Rumpf, T., Welke, P., Dehne, H.-W., Plümer, L., Steiner, U., Oerke, E.-C. (2013). Development of spectral indices for detecting and identifying plant diseases. *Remote Sensing of Environment* 128, 21–30.
""")
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
      "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
for i, cc in enumerate(nb["cells"]):
    cc["id"] = f"cell{i:02d}"
json.dump(nb, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("written", sys.argv[1])
