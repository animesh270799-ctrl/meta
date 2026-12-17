import json, sys
cells = []
def md(t): cells.append({"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(True)})
def code(t): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.strip("\n").splitlines(True)})

md("""
# SMACC: 30 endmembers for each of the 48 plots (24 Feb 2026 image)

**Image:** `D:\\Coalighned\\24_02_2026\\POSITIVE REF\\240226_corrected_bg0` (2355 × 2142 pixels, 483 bands, float32, BIL; background = 0)
**Plot ROIs:** `D:\\Coalighned\\24_02_2026\\48_plot_roi_new.xml` (ENVI ROI file, 48 polygons in lat/lon WGS-84; `ROI #k` = Plot k)
**Output folder:** `D:\\Coalighned\\24_02_2026\\POSITIVE REF\\EMs`

**Method:** SMACC – Sequential Maximum Angle Convex Cone (Gruninger, Ratkowski & Hoke 2004, *Proc. SPIE* 5425, doi 10.1117/12.543794), the algorithm behind ENVI's SMACC tool. The code follows the open-source Spectral Python (SPy) version of the same algorithm.
1. The first endmember is the pixel with the largest spectrum length (brightest pixel).
2. Each new endmember is the pixel that is least explained by the endmembers already found (largest residual).
3. Each endmember is a real image pixel, so its sample and line are known.
4. Abundances are kept ≥ 0 (convex-cone condition), as in the paper.

**Steps:**
1. Read the image header and open the image without loading it all into memory (≈ 9.7 GB).
2. Read the 48 polygons and convert lat/lon to image pixels. A pixel belongs to a plot when its centre is inside the polygon.
3. Leave out background pixels (0 in band 1 and band 101).
4. Run SMACC on the pixels of each plot and keep 30 endmembers.
5. Write the outputs:
   - one ENVI spectral library with all 48 × 30 = 1440 endmembers, named like the earlier library (`Plot1 EM1 (s462 l1979)`, sample/line 1-based as in ENVI);
   - one library per plot;
   - a CSV of endmember locations (sample, line, lon, lat);
   - a CSV of all spectra (for Excel).
6. Check the result: libraries re-read, every endmember pixel lies inside its own plot, plots drawn.

Needs `numpy` and `matplotlib` (Anaconda has both). Edit only cell 1, then run all cells. Expected run time is about 5–15 min (≈ 3–10 s of SMACC per plot plus disk reading).
""")
code(r'''
# ===== 1. Settings (edit only this cell) =====
import os
IMG_FOLDER = r"D:\Coalighned\24_02_2026\POSITIVE REF"
IMG_NAME   = "240226_corrected_bg0"                     # header: 240226_corrected_bg0.hdr
ROI_XML    = r"D:\Coalighned\24_02_2026\48_plot_roi_new.xml"
OUT_FOLDER = r"D:\Coalighned\24_02_2026\POSITIVE REF\EMs"
LIB_NAME   = "All_plots_SMACC30_240226_bg0"             # combined library: All_plots_SMACC30_240226_bg0.sli + .hdr
N_EM       = 30                                         # endmembers per plot
PER_PLOT_LIBRARIES = True                               # also write Plot01_SMACC30.sli ... Plot48_SMACC30.sli
SHOW_PLOT  = 1                                          # plot drawn in the check cell
''')
code(r'''
# ===== 2. Functions =====
import re, time, csv
import numpy as np
import xml.etree.ElementTree as ET
from matplotlib.path import Path

DTYPES = {1: np.uint8, 2: np.int16, 3: np.int32, 4: np.float32, 5: np.float64,
          12: np.uint16, 13: np.uint32, 14: np.int64, 15: np.uint64}

def read_hdr(path):
    """Read the ENVI header values that are needed."""
    txt = open(path, encoding="utf-8", errors="ignore").read()
    def get(key, cast=str):
        m = re.search(r"^\s*" + key + r"\s*=\s*([^\n{]+)", txt, re.M | re.I)
        return cast(m.group(1).strip()) if m else None
    h = dict(samples=get("samples", int), lines=get("lines", int), bands=get("bands", int),
             dtype=get("data type", int), interleave=(get("interleave") or "bsq").strip().lower(),
             byte_order=get("byte order", int) or 0, offset=get("header offset", int) or 0)
    m = re.search(r"wavelength\s*=\s*\{(.*?)\}", txt, re.S | re.I)
    h["wavelength"] = np.array([float(v) for v in m.group(1).split(",") if v.strip()]) if m else None
    m = re.search(r"map info\s*=\s*\{(.*?)\}", txt, re.S | re.I)
    if m is None:
        raise ValueError("The header has no 'map info' - the image must be georeferenced.")
    p = [v.strip() for v in m.group(1).split(",")]
    h["map"] = dict(name=p[0], ref_x=float(p[1]), ref_y=float(p[2]), x0=float(p[3]), y0=float(p[4]),
                    dx=float(p[5]), dy=float(p[6]))
    return txt, h

def find_data(folder, name):
    for ext in ("", ".dat", ".img", ".bsq", ".bil", ".bip", ".raw"):
        p = os.path.join(folder, name + ext)
        if os.path.isfile(p):
            return p
    raise FileNotFoundError("No data file for " + name + " in " + folder)

def open_envi(path, H):
    S, L, B = H["samples"], H["lines"], H["bands"]
    dt = np.dtype(DTYPES[H["dtype"]]).newbyteorder(">" if H["byte_order"] == 1 else "<")
    shape = {"bsq": (B, L, S), "bil": (L, B, S), "bip": (L, S, B)}[H["interleave"]]
    return np.memmap(path, dtype=dt, mode="r", offset=H["offset"], shape=shape)

def window(img, inter, r0, r1, c0, c1):
    """Lines r0..r1-1 and samples c0..c1-1 as an array (lines, bands, samples)."""
    if inter == "bil":
        return np.array(img[r0:r1, :, c0:c1])
    if inter == "bsq":
        return np.array(img[:, r0:r1, c0:c1]).transpose(1, 0, 2)
    return np.array(img[r0:r1, c0:c1, :]).transpose(0, 2, 1)      # bip

def one_band(img, inter, b, step):
    if inter == "bil":
        return np.array(img[::step, b, ::step])
    if inter == "bsq":
        return np.array(img[b, ::step, ::step])
    return np.array(img[::step, ::step, b])

def read_rois(xml_path):
    """ENVI ROI XML -> {plot number: list of polygons [(lon, lat) arrays]}; 'ROI #k' = Plot k."""
    root = ET.parse(xml_path).getroot()
    rois = {}
    for reg in root.iter("Region"):
        name = reg.get("name", "")
        k = int(re.findall(r"\d+", name)[-1])
        cs = reg.find(".//CoordSysStr")
        if cs is not None and "PROJCS" in (cs.text or ""):
            raise ValueError(f"{name}: ROI is in projected coordinates; save the ROIs in lat/lon like the image.")
        polys = []
        for ring in reg.iter("Exterior"):
            v = np.array(ring.find(".//Coordinates").text.split(), dtype=float).reshape(-1, 2)
            polys.append(v)
        rois[k] = polys
    return dict(sorted(rois.items()))

def geo_to_pix(lon, lat, mp):
    """Map (lon, lat) -> pixel coordinates (x = sample, y = line; 0 = left/top edge of the first pixel)."""
    x = (lon - mp["x0"]) / mp["dx"] + (mp["ref_x"] - 1)
    y = (mp["y0"] - lat) / mp["dy"] + (mp["ref_y"] - 1)
    return x, y

def pix_to_geo(col, row, mp):
    """Centre of pixel (col, row; 0-based) -> (lon, lat)."""
    lon = mp["x0"] + (col + 0.5 - (mp["ref_x"] - 1)) * mp["dx"]
    lat = mp["y0"] - (row + 0.5 - (mp["ref_y"] - 1)) * mp["dy"]
    return lon, lat

def plot_pixels(polys, S, L, mp):
    """Rows and columns (0-based) of the pixels whose centre lies inside the polygon(s).
    Returns rows, cols (inside the image) and the number of polygon pixels outside the image."""
    rows, cols, outside = [], [], 0
    for v in polys:
        x, y = geo_to_pix(v[:, 0], v[:, 1], mp)
        c0, c1 = int(np.floor(x.min())), int(np.ceil(x.max()))
        r0, r1 = int(np.floor(y.min())), int(np.ceil(y.max()))
        cc, rr = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
        pts = np.column_stack([cc.ravel() + 0.5, rr.ravel() + 0.5])
        inside = Path(np.column_stack([x, y])).contains_points(pts)
        r_in, c_in = rr.ravel()[inside], cc.ravel()[inside]
        ok = (r_in >= 0) & (r_in < L) & (c_in >= 0) & (c_in < S)
        outside += int((~ok).sum())
        rows.append(r_in[ok]); cols.append(c_in[ok])
    rc = np.unique(np.column_stack([np.concatenate(rows), np.concatenate(cols)]), axis=0)
    return rc[:, 0], rc[:, 1], outside

def read_pixels(img, inter, rows, cols):
    """Spectra (N, bands) of the given pixels, read through one window around the plot."""
    r0, r1, c0, c1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    w = window(img, inter, r0, r1, c0, c1)                 # (lines, bands, samples)
    return w[rows - r0, :, cols - c0]

def smacc(H, n_em):
    """SMACC (Gruninger et al. 2004), following Spectral Python's smacc().
    H: (N pixels, B bands). Returns the indices of the n_em endmember pixels (in order found)
    and the largest residual norm left after each endmember."""
    H = np.asarray(H, dtype=np.float64)
    R = H.copy()
    norms = np.sqrt(np.einsum("ij,ij->i", R, R))
    q, Fs, max_res = [], [], []
    for _ in range(min(n_em, len(H))):
        j = int(np.argmax(norms))
        if norms[j] <= 0:
            break                                            # nothing left to explain
        q.append(j)
        w = R[j].copy()
        On = R @ (w / np.dot(w, w))                          # projection on the new endmember
        alpha = np.ones_like(On)
        for F in Fs:                                         # keep earlier abundances >= 0 (oblique projection)
            t = On * F[j]
            t[t == 0.0] = 1e-10
            np.minimum(F / t, alpha, out=alpha)
        alpha[On <= 0.0] = 0.0                               # no negative abundances
        alpha[j] = 1.0                                       # the endmember pixel is removed completely
        Fn = alpha * On
        Fn[Fn <= 0.0] = 0.0
        R -= np.outer(Fn, w)
        for F in Fs:
            F -= F[j] * Fn
            F[F <= 0.0] = 0.0
        Fs.append(Fn)
        norms = np.sqrt(np.einsum("ij,ij->i", R, R))
        max_res.append(float(norms.max()))
    return np.array(q, dtype=int), max_res

def write_sli(path_noext, spectra, names, wl, description):
    """ENVI spectral library (.sli + .hdr), float32, one spectrum per line."""
    spectra = np.asarray(spectra, dtype="<f4")
    spectra.tofile(path_noext + ".sli")
    with open(path_noext + ".hdr", "w", encoding="utf-8") as f:
        f.write("ENVI\ndescription = {\n  %s [%s]}\n" % (description, time.ctime()))
        f.write("samples = %d\nlines   = %d\nbands   = 1\nheader offset = 0\n" % (spectra.shape[1], spectra.shape[0]))
        f.write("file type = ENVI Spectral Library\ndata type = 4\ninterleave = bsq\nbyte order = 0\n")
        f.write("wavelength units = Nanometers\nreflectance scale factor = 1.000000\n")
        f.write("spectra names = {\n " + ", \n ".join(names) + "}\n")
        f.write("wavelength = {\n " + ", ".join("%.6f" % v for v in wl) + "}\n")
''')
code(r'''
# ===== 3. Open the image and read the plot polygons =====
hdr_txt, H = read_hdr(os.path.join(IMG_FOLDER, IMG_NAME + ".hdr"))
img_path = find_data(IMG_FOLDER, IMG_NAME)
img = open_envi(img_path, H)
S, L, B, INTER, MP = H["samples"], H["lines"], H["bands"], H["interleave"], H["map"]
WL = H["wavelength"] if H["wavelength"] is not None else np.arange(1, B + 1, dtype=float)
B2 = min(100, B - 1)                                   # band 101: second band for the background test
print("Image :", img_path)
print(f"{S} samples x {L} lines x {B} bands, {INTER}, map: {MP['name']}, pixel {MP['dx']:.3g} x {MP['dy']:.3g}")

rois = read_rois(ROI_XML)
print(f"ROI file: {len(rois)} plots ({min(rois)}-{max(rois)}); ROI #k is taken as Plot k")

PIX = {}
print("\nPlot  pixels  background  outside-image  used")
for p, polys in rois.items():
    rows, cols, outside = plot_pixels(polys, S, L, MP)
    if len(rows) == 0:
        print(f"{p:>4}  no pixels inside the image - skipped"); continue
    spec_b = read_pixels(img, INTER, rows, cols)[:, [0, B2]]
    bg = (spec_b[:, 0] == 0) & (spec_b[:, 1] == 0)
    PIX[p] = (rows[~bg], cols[~bg])
    print(f"{p:>4}  {len(rows) + outside:>6}  {int(bg.sum()):>10}  {outside:>13}  {int((~bg).sum()):>5}")
''')
code(r'''
# ===== 4. SMACC on every plot =====
results = {}                     # plot -> dict(spectra, rows, cols, max_res, n_pix)
t0 = time.time()
for p, (rows, cols) in PIX.items():
    t1 = time.time()
    Hp = read_pixels(img, INTER, rows, cols)               # (pixels, bands), float32
    good = np.all(np.isfinite(Hp), axis=1)
    Hp, rows_p, cols_p = Hp[good], rows[good], cols[good]
    idx, max_res = smacc(Hp, N_EM)
    results[p] = dict(spectra=Hp[idx], rows=rows_p[idx], cols=cols_p[idx], max_res=max_res, n_pix=len(Hp))
    print(f"Plot {p:>2}: {len(Hp):>6} pixels -> {len(idx)} endmembers, "
          f"max residual {max_res[0]:.3f} -> {max_res[-1]:.3f}   ({time.time() - t1:.0f} s, total {time.time() - t0:.0f} s)")
''')
code(r'''
# ===== 5. Write the outputs =====
os.makedirs(OUT_FOLDER, exist_ok=True)
all_spec, all_names, loc_rows = [], [], []
for p, r in results.items():
    names = []
    for k in range(len(r["spectra"])):
        col, row = int(r["cols"][k]), int(r["rows"][k])
        lon, lat = pix_to_geo(col, row, MP)
        names.append(f"Plot{p} EM{k + 1} (s{col + 1} l{row + 1})")      # ENVI sample/line, 1-based
        loc_rows.append([p, k + 1, col + 1, row + 1, f"{lon:.8f}", f"{lat:.8f}", r["n_pix"], f"{r['max_res'][k]:.5f}"])
    all_spec.append(r["spectra"]); all_names += names
    if PER_PLOT_LIBRARIES:
        write_sli(os.path.join(OUT_FOLDER, f"Plot{p:02d}_SMACC{N_EM}"), r["spectra"], names, WL,
                  f"SMACC {N_EM} endmembers of Plot {p}, image {IMG_NAME}")
all_spec = np.vstack(all_spec)
lib = os.path.join(OUT_FOLDER, LIB_NAME)
write_sli(lib, all_spec, all_names, WL, f"SMACC {N_EM} endmembers of all plots, image {IMG_NAME}, ROIs {os.path.basename(ROI_XML)}")

with open(lib + "_locations.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Plot", "EM", "Sample (ENVI)", "Line (ENVI)", "Lon", "Lat", "Plot pixels used", "Max residual after this EM"])
    w.writerows(loc_rows)
with open(lib + "_spectra.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Wavelength (nm)"] + all_names)
    for b in range(B):
        w.writerow([f"{WL[b]:.3f}"] + [f"{v:.6f}" for v in all_spec[:, b]])
print("Saved:", lib + ".sli / .hdr", f"({all_spec.shape[0]} spectra x {B} bands)")
print("Saved:", lib + "_locations.csv")
print("Saved:", lib + "_spectra.csv")
if PER_PLOT_LIBRARIES:
    print("Saved:", len(results), "per-plot libraries Plot01_SMACC%d.sli ..." % N_EM)
''')
code(r'''
# ===== 6. Check the result =====
# 6a. re-read the combined library
back = np.fromfile(lib + ".sli", dtype="<f4").reshape(-1, B)
print("Library re-read equal to the spectra:", np.array_equal(back, all_spec.astype("<f4")))

# 6b. every endmember is a pixel of its own plot, and its spectrum equals the image pixel
bad_loc = bad_val = 0
for p, r in results.items():
    inplot = set(zip(*PIX[p]))
    for k in range(len(r["spectra"])):
        row, col = int(r["rows"][k]), int(r["cols"][k])
        bad_loc += (row, col) not in inplot
        bad_val += not np.array_equal(window(img, INTER, row, row + 1, col, col + 1)[0, :, 0], r["spectra"][k])
print(f"Endmembers outside their plot = {bad_loc};  spectra different from the image pixel = {bad_val}")
print(f"Duplicated pixels within a plot = {sum(len(r['rows']) - len(set(zip(r['rows'], r['cols']))) for r in results.values())}")

# 6c. reflectance summary of the endmembers
for t in (450, 670, 850):
    i = int(np.argmin(np.abs(WL - t)))
    v = all_spec[:, i]
    print(f"{WL[i]:.1f} nm: median {np.median(v):+.3f}, min {v.min():+.3f}, max {v.max():+.3f}, negative {int((v < 0).sum())} of {len(v)}")
''')
code(r'''
# ===== 7. Plots: 30 endmembers of one plot, and endmember locations on the image =====
import matplotlib.pyplot as plt
r = results[SHOW_PLOT]
gap = np.r_[np.diff(WL) > 10, False]                     # break lines at the water-absorption gaps
fig, ax = plt.subplots(1, 2, figsize=(14, 5))
for k, s in enumerate(r["spectra"]):
    y = s.astype(float); y[gap] = np.nan
    ax[0].plot(WL, y, lw=0.8, alpha=0.7)
m = r["spectra"].mean(axis=0).astype(float); m[gap] = np.nan
ax[0].plot(WL, m, color="k", lw=2.2, label="average of 30")
ax[0].axhline(0, color="k", lw=0.5)
ax[0].set_xlabel("Wavelength (nm)"); ax[0].set_ylabel("Reflectance")
ax[0].set_title(f"Plot {SHOW_PLOT}: {len(r['spectra'])} SMACC endmembers"); ax[0].legend(frameon=False)

step = max(1, max(S, L) // 900)
nir = one_band(img, INTER, int(np.argmin(np.abs(WL - 850))), step)
ax[1].imshow(nir, cmap="gray", vmin=0, vmax=np.percentile(nir[nir > 0], 99) if (nir > 0).any() else 1)
for p, rr in results.items():
    ax[1].plot(rr["cols"] / step, rr["rows"] / step, ".", ms=3, color="red" if p == SHOW_PLOT else "yellow")
    ax[1].text(np.median(PIX[p][1]) / step, np.median(PIX[p][0]) / step, str(p), color="cyan", fontsize=7, ha="center")
ax[1].set_title("Endmember pixels on the 850 nm band (red = plot shown left)"); ax[1].set_axis_off()
plt.tight_layout(); plt.show()
''')
md("""
**Open in ENVI:** File → Open → `EMs\\All_plots_SMACC30_240226_bg0.sli` (or a `PlotNN_SMACC30.sli`), then Display → Spectral Library Viewer.

**Notes**
- **ENVI comparison.** The result may not match ENVI's SMACC tool pixel for pixel. ENVI offers extra options (unmixing constraint, "coalesce redundant" endmembers). This code runs the algorithm as published, with abundances ≥ 0 and no coalescing.
- **Plot edges.** Plots 1, 45 and 48 run slightly beyond the image edge. The pixels outside the image are left out, and cell 3 prints how many.
- **Next step.** The combined library goes straight into the endmember Excel (same naming as the earlier library).
""")
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
      "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
for i, cc in enumerate(nb["cells"]):
    cc["id"] = f"cell{i:02d}"
json.dump(nb, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("written", sys.argv[1])
