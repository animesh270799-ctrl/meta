# ===== Colour every plot ROI by disease severity (same colour scale as the WRI maps) =====
import os, re, csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.colors import Normalize

ROI_IN   = r"D:\Coalighned\24_02_2026\48_plot_roi_new.xml"
OUT_FOLDER = r"D:\Coalighned\24_02_2026"
COLOR_BY = "DI"        # "DI"    = field DI (%): green 0 % -> red max DI   (like the 'Plot DI' map)
                       # "INDEX" = plot mean NDSI(780,830) from WRI_NDSI780_830_240226_plots.csv:
                       #           red low index -> green high index  (like the 'Plot mean NDSI' map)
INDEX_CSV = r"D:\Coalighned\24_02_2026\WRI_NDSI780_830_240226_plots.csv"
DI = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0, 9: 0.0, 10: 0.0, 11: 0.0, 12: 0.0,
      13: 33.33, 14: 37.78, 15: 28.89, 16: 31.85, 17: 31.11, 18: 26.67, 19: 46.67, 20: 44.44, 21: 28.89, 22: 37.78,
      23: 34.81, 24: 67.41, 25: 45.19, 26: 42.22, 27: 39.26, 28: 44.44, 29: 46.67, 30: 64.44, 31: 62.22, 32: 44.44,
      33: 40.0, 34: 43.7, 35: 58.52, 36: 57.78, 37: 53.33, 38: 43.7, 39: 51.11, 40: 51.11, 41: 58.52, 42: 65.93,
      43: 42.22, 44: 42.22, 45: 27.41, 46: 35.56, 47: 57.78, 48: 42.22}

def level(d):        # severity levels of your Plot_DI sheet (limits 0 / 5 / 10 / 25 / 50 %)
    return ("Healthy" if d == 0 else "Very low" if d <= 5 else "Low" if d <= 10 else
            "Moderate" if d <= 25 else "High" if d <= 50 else "Very high")
LEVELS = [("Healthy", 0, 0), ("Very low", 0, 5), ("Low", 5, 10), ("Moderate", 10, 25), ("High", 25, 50), ("Very high", 50, 100)]

# value of every plot and the colour scale
if COLOR_BY == "DI":
    VAL = dict(DI)
    CMAP = plt.get_cmap("RdYlGn_r")                       # 0 % = green ... max DI = red
    NORM = Normalize(vmin=0, vmax=max(VAL.values()))
    LABEL, TOP, BOTTOM = "Plot DI (%)", "Severe", "Healthy"
else:
    VAL = {}
    with open(INDEX_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            VAL[int(r["Plot"])] = float(r["Mean index"])
    CMAP = plt.get_cmap("RdYlGn")                         # low index = red (more disease) ... high = green
    NORM = Normalize(vmin=min(VAL.values()), vmax=max(VAL.values()))
    LABEL, TOP, BOTTOM = "Plot mean NDSI(780, 830)", "Healthy", "More disease"

def rgb(p):
    r, g, b, _ = CMAP(NORM(VAL[p]))
    return f"{round(r * 255)},{round(g * 255)},{round(b * 255)}"

def name(p):          # ROI name shown in ENVI's Layer Manager = the legend inside ENVI
    return f"Plot {p} - {level(DI[p])} (DI {DI[p]:.1f} %)"

# 1. new ROI XML: colour = severity, name = plot + level + DI; polygons stay the same
txt = open(ROI_IN, encoding="utf-8", newline="").read()      # newline="": keep the file's own line endings
done = []
def recolour(m):
    p = int(m.group(1))
    done.append(p)
    return f'<Region name="{name(p)}" color="{rgb(p)}"'
new = re.sub(r'<Region\s+name="ROI #(\d+)"\s+color="[^"]*"', recolour, txt)
print(f"{len(done)} ROIs recoloured")
tag = "DI" if COLOR_BY == "DI" else "WRI"
roi_out = os.path.join(OUT_FOLDER, f"48_plot_roi_colour_{tag}.xml")
open(roi_out, "w", encoding="utf-8", newline="").write(new)
print("Saved:", roi_out)

# 2. table of the colours (plot, value, R, G, B)
with open(os.path.join(OUT_FOLDER, f"48_plot_roi_colour_{tag}.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Plot", "ROI name", "Severity level", "Plot DI (%)", LABEL if COLOR_BY != "DI" else "Colour value", "R", "G", "B"])
    for p in sorted(done):
        w.writerow([p, name(p), level(DI[p]), DI[p], VAL[p]] + rgb(p).split(","))

def inside_point(v):   # label point inside the polygon (works for L-shaped plots too)
    from matplotlib.path import Path
    pth = Path(v)
    gx, gy = np.meshgrid(np.linspace(v[:, 0].min(), v[:, 0].max(), 40), np.linspace(v[:, 1].min(), v[:, 1].max(), 40))
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    pts = pts[pth.contains_points(pts)]
    c = pts.mean(axis=0)
    return pts[np.argmin(((pts - c) ** 2).sum(axis=1))]

# 3. preview PNG of the coloured ROIs with the legend (ENVI itself shows no colour bar)
fig, ax = plt.subplots(figsize=(10, 7))
for reg in re.finditer(r'<Region\s+name="ROI #(\d+)".*?</Region>', txt, re.S):
    p = int(reg.group(1))
    for c in re.findall(r"<Coordinates>(.*?)</Coordinates>", reg.group(0), re.S):
        v = np.array(c.split(), dtype=float).reshape(-1, 2)
        ax.add_patch(MplPolygon(v, closed=True, fc=CMAP(NORM(VAL[p])), ec="black", lw=0.6))
    lx, ly = inside_point(v)
    ax.text(lx, ly, f"Plot {p}\n{DI[p]:.1f}", ha="center", va="center", fontsize=6, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.7))
ax.autoscale_view(); ax.set_aspect(1 / np.cos(np.radians(28.64))); ax.set_axis_off()
sm = plt.cm.ScalarMappable(cmap=CMAP, norm=NORM)
cb = fig.colorbar(sm, ax=ax, fraction=0.035, pad=0.02); cb.set_label(LABEL)
cb.ax.text(0.5, 1.02, TOP, transform=cb.ax.transAxes, ha="center", va="bottom", fontsize=9,
           color="#D73027" if TOP == "Severe" else "#1A9850", fontweight="bold")
cb.ax.text(0.5, -0.02, BOTTOM, transform=cb.ax.transAxes, ha="center", va="top", fontsize=9,
           color="#1A9850" if BOTTOM == "Healthy" else "#D73027", fontweight="bold")
if COLOR_BY == "DI":   # level limits 25 % and 50 % marked on the colour bar
    for lo in (25, 50):
        cb.ax.axhline(lo, color="black", lw=0.8)
# legend box: what the colours and labels mean
from matplotlib.patches import Patch
hand = [Patch(fc=CMAP(NORM(np.mean([VAL[p] for p in VAL if level(DI[p]) == nm]))), ec="black",
              label=f"{nm}: {sum(level(d) == nm for d in DI.values())} plots, DI {lo}–{hi} %" if hi > lo else f"{nm}: {sum(level(d) == nm for d in DI.values())} plots, DI 0 %")
        for nm, lo, hi in LEVELS if any(level(d) == nm for d in DI.values())]
ax.legend(handles=hand, title="Severity level (colour = level mean)\nlabel: Plot no. / DI (%)", loc="lower right", fontsize=8, title_fontsize=8, frameon=True)
ax.set_title(f"48 plot ROIs coloured by {LABEL}, 24 Feb 2026", fontsize=11)
plt.tight_layout()
png = os.path.join(OUT_FOLDER, f"48_plot_roi_colour_{tag}.png")
plt.savefig(png, dpi=300); plt.show()
print("Saved:", png)
