import json, sys, re
src = json.load(open("/home/user/meta/thesis_build/uavhs/notebooks/smacc_30_endmembers_per_plot.ipynb"))
fn = "".join([c for c in src["cells"] if c["cell_type"] == "code"][1]["source"])
# keep the shared functions, drop SMACC
fn = fn[:fn.index("def smacc(")] + fn[fn.index("def write_sli("):]
fn = fn.replace("# ===== 2. Functions =====", "# ===== 2. Functions (same as the SMACC notebook) =====")
cells = []
def md(t): cells.append({"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(True)})
def code(t): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.strip("\n").splitlines(True)})
md("""
# Plot-level average spectrum of ALL pixels – 48 plots (24 Feb 2026 image)

**Image:** `D:\\Coalighned\\24_02_2026\\POSITIVE REF\\240226_corrected_bg0` (BIL, 483 bands, background = 0)
**Plot ROIs:** `D:\\Coalighned\\24_02_2026\\48_plot_roi_new.xml` (`ROI #k` = Plot k)
**Output:** `D:\\Coalighned\\24_02_2026\\POSITIVE REF\\plot_avg` (folder)

**Steps**
1. Find the pixels of each plot: a pixel belongs to a plot when its centre is inside the polygon (same pixels as the SMACC notebook).
2. Leave out background pixels (0 in band 1 and band 101). Every other pixel in the polygon is used; no endmembers and no extra mask.
3. Mean reflectance of those pixels in every band. The SD and the pixel count are saved too.
4. Write the outputs:
   - `plot_avg.sli/.hdr`: ENVI spectral library with 48 mean spectra, named `Plot1 mean (n=…)`;
   - `plot_avg_mean.csv`: wavelength × 48 plots, for Excel;
   - `plot_avg_sd.csv`: the SD of each plot in each band;
   - `plot_avg_pixels.csv`: pixels used per plot.
5. Check the result and plot all 48 means.

Edit only cell 1, then run all cells. Needs `numpy` and `matplotlib`. Run time is a few minutes.
""")
code(r'''
# ===== 1. Settings (edit only this cell) =====
import os
IMG_FOLDER = r"D:\Coalighned\24_02_2026\POSITIVE REF"
IMG_NAME   = "240226_corrected_bg0"                     # header: 240226_corrected_bg0.hdr
ROI_XML    = r"D:\Coalighned\24_02_2026\48_plot_roi_new.xml"
OUT_FOLDER = r"D:\Coalighned\24_02_2026\POSITIVE REF\plot_avg"
OUT_NAME   = "plot_avg"                                 # plot_avg.sli/.hdr, plot_avg_mean.csv, ...
''')
code(fn)
code(r'''
# ===== 3. Open the image and find the pixels of every plot =====
hdr_txt, H = read_hdr(os.path.join(IMG_FOLDER, IMG_NAME + ".hdr"))
img_path = find_data(IMG_FOLDER, IMG_NAME)
img = open_envi(img_path, H)
S, L, B, INTER, MP = H["samples"], H["lines"], H["bands"], H["interleave"], H["map"]
WL = H["wavelength"] if H["wavelength"] is not None else np.arange(1, B + 1, dtype=float)
B2 = min(100, B - 1)                                   # band 101: second band for the background test
print("Image :", img_path)
print(f"{S} samples x {L} lines x {B} bands, {INTER}")
rois = read_rois(ROI_XML)
print(f"ROI file: {len(rois)} plots; ROI #k is taken as Plot k")
''')
code(r'''
# ===== 4. Mean, SD and pixel count of every plot =====
MEAN, SD, INFO = {}, {}, []
t0 = time.time()
for p, polys in rois.items():
    rows, cols, outside = plot_pixels(polys, S, L, MP)
    if len(rows) == 0:
        print(f"Plot {p}: no pixels inside the image - skipped"); continue
    X = read_pixels(img, INTER, rows, cols).astype(np.float64)     # (pixels, bands)
    bg = (X[:, 0] == 0) & (X[:, B2] == 0)                          # background (ROI mask = 0)
    ok = ~bg & np.all(np.isfinite(X), axis=1)
    X = X[ok]
    MEAN[p] = X.mean(axis=0)
    SD[p] = X.std(axis=0, ddof=1)
    INFO.append([p, len(rows) + outside, int(bg.sum()), outside, len(X)])
    print(f"Plot {p:>2}: {len(X):>6} pixels used (background {int(bg.sum())}, outside image {outside})   {time.time() - t0:.0f} s")
''')
code(r'''
# ===== 5. Write the outputs =====
os.makedirs(OUT_FOLDER, exist_ok=True)
base = os.path.join(OUT_FOLDER, OUT_NAME)
plots = list(MEAN)
n_used = {r[0]: r[4] for r in INFO}
M = np.array([MEAN[p] for p in plots])
SDA = np.array([SD[p] for p in plots])
write_sli(base, M, [f"Plot{p} mean (n={n_used[p]})" for p in plots], WL,
          f"Mean spectrum of all non-background pixels of each plot, image {IMG_NAME}, ROIs {os.path.basename(ROI_XML)}")
for suffix, A in (("_mean", M), ("_sd", SDA)):
    with open(base + suffix + ".csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Wavelength (nm)"] + [f"Plot {p}" for p in plots])
        for b in range(B):
            w.writerow([f"{WL[b]:.3f}"] + [f"{v:.6f}" for v in A[:, b]])
with open(base + "_pixels.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Plot", "Pixels in polygon", "Background (0) left out", "Outside image", "Pixels used"])
    w.writerows(INFO)
for e in (".sli / .hdr", "_mean.csv", "_sd.csv", "_pixels.csv"):
    print("Saved:", base + e)
''')
code(r'''
# ===== 6. Check and plot =====
back = np.fromfile(base + ".sli", dtype="<f4").reshape(-1, B)
print("Library re-read = means:", np.allclose(back, M, atol=1e-6), f"({back.shape[0]} plots x {B} bands)")
for t in (450, 670, 850):
    i = int(np.argmin(np.abs(WL - t)))
    print(f"{WL[i]:.1f} nm: plot means from {M[:, i].min():.4f} to {M[:, i].max():.4f}")

import matplotlib.pyplot as plt
gap = np.r_[np.diff(WL) > 10, False]                     # break lines at the water-absorption gaps
fig, ax = plt.subplots(figsize=(11, 5))
for p, m in zip(plots, M):
    y = m.copy(); y[gap] = np.nan
    ax.plot(WL, y, lw=1, color="#1B7837" if p <= 12 else "#C51B7D", alpha=0.8)
ax.plot([], [], color="#1B7837", label="Plots 1–12 (healthy)")
ax.plot([], [], color="#C51B7D", label="Plots 13–48")
ax.set_xlabel("Wavelength (nm)"); ax.set_ylabel("Reflectance"); ax.legend(frameon=False)
ax.set_title("Plot-level mean spectrum of all pixels – 24 Feb 2026")
plt.tight_layout(); plt.show()
''')
md("""
**Notes**
- **Reflectance.** The values are those of `240226_corrected_bg0`, which is the reflectance + 0.17925. Subtract 0.17925 from the mean to get the reflectance before the offset. The SD does not change.
- **ENVI comparison.** ENVI ROI statistics can differ by a few edge pixels, because ENVI may decide differently which pixels on the polygon edge belong to the plot.
- **Image edge.** Plots 1, 45 and 48 run slightly past the image edge; only the pixels inside the image are used.
""")
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
      "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
for i, cc in enumerate(nb["cells"]):
    cc["id"] = f"cell{i:02d}"
json.dump(nb, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("written", sys.argv[1])
