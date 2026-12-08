"""g03_survey: one plot drawn to scale, 3 m across × 5 m along (user, 3 Dec 2026), with its four subplots (1.5 m × 2.5 m),
inner buffer and the 5 tagged plants of each subplot (left); leaves graded on each tagged plant (right). Schematic, no data."""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse
plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 10})
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fig')


def dim(ax, a, b, text, horizontal, off, rot=0):
    ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='<|-|>', color='#333', lw=0.9, shrinkA=0, shrinkB=0))
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if horizontal: ax.text(mx, my + off, text, ha='center', va='center', fontsize=8.8, fontweight='bold')
    else: ax.text(mx + off, my, text, ha='center', va='center', fontsize=8.8, fontweight='bold', rotation=rot)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 6.0), gridspec_kw=dict(width_ratios=[1.1, 1]))
# left: plot 3 m (across) × 5 m (along), to scale
a1.set_xlim(-1.3, 4.3); a1.set_ylim(-1.75, 5.85); a1.set_aspect('equal'); a1.axis('off')
a1.add_patch(Rectangle((0, 0), 3, 5, fc='#EAF3E5', ec='#333', lw=1.3))
a1.plot([1.5, 1.5], [0, 5], 'k-', lw=1); a1.plot([0, 3], [2.5, 2.5], 'k-', lw=1)
for i, (x0, y0) in enumerate([(0, 2.5), (1.5, 2.5), (0, 0), (1.5, 0)]):
    bx, by, bw, bh = x0 + 0.15, y0 + 0.2, 1.2, 2.05          # inner buffer of the subplot
    a1.add_patch(Rectangle((bx, by), bw, bh, fill=False, ec='#888', ls='--', lw=0.8))
    a1.text(x0 + 0.75, y0 + 2.375, 'subplot %d' % (i + 1), ha='center', va='center', fontsize=8.3, fontweight='bold')
    for k, (fx, fy) in enumerate([(0.12, 0.07), (0.88, 0.07), (0.12, 0.93), (0.88, 0.93), (0.5, 0.5)]):
        px, py = bx + bw * fx, by + bh * fy
        if k < 4: a1.add_patch(Circle((px, py), 0.075, fc='#C0392B', ec='k', lw=0.5))
        else: a1.plot(px, py, marker='*', ms=13, color='#1F4E79', mec='k', mew=0.5)
dim(a1, (0, 5.3), (3, 5.3), '3 m (across)', True, 0.22)
dim(a1, (-0.35, 0), (-0.35, 5), '5 m (along the plot)', False, -0.25, 90)
dim(a1, (3.3, 2.5), (3.3, 5), '2.5 m', False, 0.25, 270)
dim(a1, (1.5, -0.25), (3, -0.25), '1.5 m', True, -0.2)
a1.text(1.5, -1.15, 'Plot 3 m × 5 m → 4 subplots of 1.5 m × 2.5 m; dashed line = inner buffer;\n5 tagged plants per subplot: centre (blue star = ASD plant)\nand four corners (red dots), all graded',
        ha='center', va='center', fontsize=8.3)
# right: leaves graded on each tagged plant
a2.set_xlim(0, 10); a2.set_ylim(-0.6, 10); a2.axis('off')
a2.plot([5, 5], [0.9, 9.3], color='#5B8C3A', lw=3)
for y, s, lab in ((8.2, 1, 'L3 (3rd fully expanded\nleaf from top)'), (6.4, -1, 'L5 (5th fully\nexpanded leaf)'), (2.2, 1, 'LL (lowest\ngreen leaf)')):
    a2.add_patch(Ellipse((5 + s * 1.3, y), 2.4, 0.9, angle=s * 20, fc='#8BC34A', ec='#33691E'))
    a2.text(5 + s * 2.75, y + 0.75, lab, ha='left' if s > 0 else 'right', va='center', fontsize=8.3)
a2.text(5, 0.1, 'Every tagged plant: grade the three leaves 0–9;\ncentre plant: also 2 ASD contact-probe readings per leaf', ha='center', va='center', fontsize=8.3)
fig.savefig(os.path.join(D, 'g03_survey.png'), dpi=200, bbox_inches='tight'); plt.close(fig)
print('g03_survey.png written')
