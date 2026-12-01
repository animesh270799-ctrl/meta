from c_lib import *

SRC = open('/home/user/meta/thesis_build/method3/mf3_end.py').read()
NS = {}
i = SRC.index("H = [['Group'"); j = SRC.index("\nP('R_{λ}", i); exec(SRC[i:j], NS)


def add():
    h1('6. Definitions of indices and features')
    p('R_{λ} is the reflectance at λ nm of the smoothed 1-nm leaf spectrum (nearest available band). The same 48 published indices are used for the leaf spectra and the UAV hyperspectral data of the methodology.')
    tab('hsidx', rows=NS['H'], caption='The 39 base hyperspectral indices with formulas and original references.', widths=[1900, 1700, 4100, 1900], size=15)
    h2t = [[c.replace('Ramalingam et al. 2026', 'Selvaprakash et al. 2026') for c in r] for r in NS['H2T']]
    tab('hsidx2', rows=h2t, caption='The 9 SWIR disease indices, the 3 red-edge parameters and the data-driven indices.', widths=[1900, 1700, 4100, 1900], size=15)
    cr = [['Parameter', 'Definition', 'Reference'],
          ['Continuum R_{c}(λ)', 'upper convex hull of the reflectance: straight segments joining the local maxima, never below the spectrum', 'Kokaly and Clark 1999; Shukla et al. 2023'],
          ['Whole-spectrum continuum', 'hull over 400–2400 nm (bridging 990–1010 nm); first and last band on the hull (CR = 1.0); used for the CR spectrum and sensitive regions', 'Shukla et al. 2023'],
          ['Feature-wise continuum', 'hull between the two shoulders of one absorption region; used for band depth, MBD and area', 'Kokaly and Clark 1999'],
          ['Continuum-removed reflectance CR(λ)', 'R(λ) / R_{c}(λ); 1 at the region ends, < 1 inside an absorption feature', 'Kokaly and Clark 1999'],
          ['Band depth BD(λ)', '1 − CR(λ)', 'Kokaly and Clark 1999'],
          ['Maximum band depth MBD and its wavelength λ_{MBD}', 'largest BD in the region and the wavelength where it occurs', 'Kokaly and Clark 1999'],
          ['Absorption area A', 'Σ BD(λ) × Δλ over the region (Δλ = 1 nm)', 'Kokaly and Clark 1999'],
          ['Regions, 2025-26 leaf spectra', '400–560, 561–750, 750–760, 1110–1350, 1350–1800, 1800–2100, 2100–2400 nm (21 parameters); 930–1100 nm not used (crosses the removed join band)', 'Shukla et al. 2023; Kokaly and Clark 1999']]
    tab('cridx', rows=cr, caption='Continuum-removal parameters.', widths=[2600, 4800, 2200], size=15)

    h1('7. Likely questions')
    qa('Why is the 2025-26 analysis done at leaf level and pooled over dates?', 'Every leaf has its own grade, so the leaf is the natural unit; pooling the four dates, three stages, three varieties and three leaf positions gives one feature set and one model per task, and the strata are checked separately in the response curves (L5.1), the metrics (L7) and the calendar and crop baseline (L8).')
    qa('How do you handle the step at 1000 nm?', 'The excess step at both detector joins is measured on every spectrum and 990–1010 nm is removed from every spectrum, as Eljanyani et al. (2026) did; smoothing, derivatives and the continuum are computed on each side separately. The parabolic correction (preferred by Hueni and Bialek, 2017) can be added if the raw files are exported again.')
    qa('Why are 21 continuum-removal parameters and not 24?', 'The 930–1100 nm region of the 2026-27 list would need a hull across the removed 990–1010 nm band, so it is left out; leaf water is still represented by the 1200, 1450 and 1940 nm features.')
    qa('How do you know the leaf spectrum adds information beyond the date?', 'The calendar and crop baseline (L8) predicts the grade from DAS, variety, sowing date, growth stage and leaf position only; the leaf spectrum is credited with ΔS = M1 − M0 on the unsprayed test plots, with a plot-bootstrap interval, plus within-date and leave-one-date-out tests.')
    qa('Why is the pre-symptomatic step not done for 2025-26?', 'The infection was natural, so there is no inoculation date and no leaves were sampled before symptoms; the step is planned for the inoculated 2026-27 trial.')
