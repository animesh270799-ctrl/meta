from c_lib import *

HUENI = ('Hueni and Bialek (2017)', 'ASD FieldSpec 3 and 4 tested in a climate chamber: the radiometric steps at the joins of the VNIR, SWIR1 and SWIR2 detectors are driven by the ambient temperature (a long warm-up does not remove them) and depend on the at-sensor radiance; humidity had no detectable effect; errors of the VNIR and SWIR2 relative to the quasi-stable SWIR1 reached 16% and 21% (reflectance errors 2–6%); the parabolic correction of the ASD software differed by less than 2% from their temperature model and is preferred over additive, multiplicative or linear-interpolation corrections.', 'Parabolic correction with the SWIR1 as reference (equations reproduced in the paper); excess step checked before and after.')
ELJ = ('Eljanyani et al. (2026)', 'Olive leaf nitrogen from ASD FieldSpec 4 Hi-Res spectra with a plant probe: every spectrum checked for splice discontinuities near 1000 nm; 990–1010 nm ("discontinuity at the VNIR/SWIR detector junction") removed with the noisy ends and the water bands; the Savitzky–Golay filter (window 11, order 2) applied separately to each retained segment.', 'Same removal of 990–1010 nm and the same smoothing of each segment on its own.')


def add():
    P = 'L ASD leaf spectra'
    h1('2. Data preparation (Steps L1–L4.1)')
    step('L1', 'Leaf table and data checks', part=P, data='All spectra in the four 2025-26 export files.',
         what='The four ASD export files (11 Feb, 24 Feb, 3 Mar and 13 Mar 2026) are read into one leaf table: one row per leaf with date, plot, block, variety, sowing date, growth stage, leaf position and grade, and its 2151 reflectance values (350–2500 nm); the table is checked.',
         why='Every later step assumes one correct spectrum per leaf with the right label and identifiers.',
         do=['Read the four files; take plot, variety, growth stage, status, leaf position and grade from the header rows of each leaf column.',
             'Add block (C, R1, R2, R3) and sowing date from the plot plan; check that the variety in the file agrees with the plot plan.',
             'Keep leaf positions L3, L5 and LL only (other positions are not part of the design).',
             'Check grades (0, 1, 3, 5, 7, 9), 2151 bands, no missing values, reflectance between 0 and 1, all 48 plots on every date.',
             'Remove exact duplicate spectra (all 2151 values equal), keeping one copy; list date, plot and leaf of every removed copy.',
             'Compute DAS = sampling date − sowing date; list leaves of the fungicide block C with a grade above 0.'],
         settings=['One spectrum per leaf in the export files (instrument average), so the two-reading average of the 2026-27 plan is not applied.'],
         check=['Leaves per date, plot and leaf position counted; duplicates and C-block leaves with grade > 0 listed in a check table.'],
         out='Leaf table and raw spectra → L1.1.',
         q='Why remove exact duplicates? → Two identical 2151-band spectra cannot come from two different leaves; keeping both would count one leaf twice and could put the same spectrum in the selection and in the models twice.',
         papers=[('Chen et al. (2023)', 'Tobacco viruses; ASD FieldSpec 4 leaf spectra (350–2500 nm) organised with their severity grades.', 'Leaf spectra joined to their grades.'),
                 ('Lv et al. (2023)', 'Southern corn leaf blight; leaf-clip spectra of asymptomatic and symptomatic leaves organised by stage and severity.', 'One spectrum per leaf with its labels.'),
                 ('Mandal et al. (2023)', 'Rice blast; ASD spectra pre-processed before analysis (noisy water-absorption bands removed, Savitzky–Golay filter).', 'Checks and pre-processing before analysis.')])

    step('L1.1', 'Detector joins: parabolic splice correction and residual check', part=P, data='All leaves of the checked leaf table.',
         what='The ASD records 350–1000 nm (VNIR), 1001–1800 nm (SWIR1) and 1801–2500 nm (SWIR2) with three detectors, and the spectra can show a step at the joins. Every spectrum is corrected with the parabolic splice correction of the ASD software (Beal and Eamon, ASD technical note), with the equations given by Hueni and Bialek (2017): the end of the VNIR (725–1000 nm) and the start of the SWIR2 (1801–1950 nm) are scaled to the SWIR1, with a correction that grows towards the join. The remaining step is then checked; only if a step remains is the join band 990–1010 nm removed (Eljanyani et al., 2026).',
         why='A step at a detector join is an instrument artefact that depends on the ambient temperature and on target brightness (Hueni and Bialek, 2017); left in the data it produces a false first-derivative peak and false band-pair signals near 1000 nm. Hueni and Bialek (2017) found the parabolic correction closest to the measured thermal response of the instrument (differences below 2% from their temperature model) and preferred it over a single additive or multiplicative shift of a detector, which introduces errors.',
         do=['Excess step at each join of every spectrum before correction: e = (R_{1001} − R_{1000}) − ½[(R_{1000} − R_{999}) + (R_{1002} − R_{1001})] (the jump minus the local slope); the same at 1800/1801 nm.',
             'VNIR end, 725 ≤ λ ≤ 1000 nm: c(λ) = (λ − 725)^{2} × (R_{1001} − R_{1000}) / [R_{1000} × (1000 − 725)^{2}] + 1; corrected R(λ) = c(λ) × R(λ). At 725 nm c = 1; at 1000 nm c = R_{1001}/R_{1000}, so the VNIR meets the SWIR1.',
             'SWIR2 start, 1801 ≤ λ ≤ 1950 nm: c(λ) = (λ − 1950)^{2} × (R_{1800} − R_{1801}) / [R_{1801} × (1800 − 1950)^{2}] + 1; corrected R(λ) = c(λ) × R(λ). At 1950 nm c = 1; near 1801 nm the SWIR2 meets the SWIR1.',
             'The SWIR1 (1001–1800 nm) is the reference and is not changed. The correction is applied to the exported reflectance of every leaf (the raw .asd files are not used); it is the correction ViewSpec Pro applies at export.',
             'Excess step after correction at both joins; median and interquartile range per date, before and after.',
             'If the median excess step after correction is larger than 5 × 10^{−4} reflectance at a join, remove 990–1010 nm (or 1790–1810 nm) from every spectrum and treat the two sides as separate segments in Steps L3 and L4.1 (Eljanyani et al., 2026); otherwise keep all bands.'],
         settings=['Parabolic correction regions 725–1000 nm and 1801–1950 nm (SWIR1 reference); residual-step threshold 5 × 10^{−4} for the fallback removal – choice of this study.'],
         check=['Excess step before and after correction at both joins, per date.', 'The same band list for every leaf.'],
         out='Splice-corrected spectra → L3.',
         alt='Removing the join band (990–1010 nm) instead of correcting it, as Eljanyani et al. (2026), is the fallback; it leaves a gap, so smoothing, derivative and continuum removal must then be done on each side separately.',
         q='Which splice correction do you use and why? → The parabolic correction of the ASD software (Beal and Eamon), with the equations given by Hueni and Bialek (2017), who found it closest to the measured thermal response of the instrument and preferred it to single-shift corrections; the remaining step is checked, and the join band is removed only if a step remains.',
         papers=[HUENI, ('Eljanyani et al. (2026)', ELJ[1], 'Removal of 990–1010 nm and smoothing of each segment on its own kept as the fallback if a step remains.')])
    myfig('splice', 'm02_splice.png', 'Parabolic splice correction (schematic, synthetic spectrum): (a) step at the VNIR–SWIR1 join; (b) correction factor c(λ) over 725–1000 nm; (c) corrected spectrum.')

    step('L2', 'The same 7:3 split by plot and inner validation', part=P, data='All leaves; the split is by plot number.',
         what='Leaves of the 15 test plots of the 2026-27 plan form the test set; leaves of the 33 training plots are used for all selection and training, with GroupKFold(3) by plot for the machine-learning models and 11 validation plots for the networks.',
         why='Leaves of one plot share plants, conditions and grading; a plot must be wholly in training or in test, so that the test shows how the models work on new plots. The same plot plan as 2026-27 keeps the two seasons comparable.',
         do=['Test plots: 1, 4, 5, 8 (block C) and 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48 (unsprayed) – 4 healthy and 11 unsprayed plots.',
             'Training plots: the other 33 (8 healthy, 25 unsprayed).',
             'GroupKFold(3) by plot on the training plots with the fixed folds of the 2026-27 plan: fold 1 = 6, 10, 15, 19, 22, 26, 30, 34, 39, 42, 47; fold 2 = 3, 9, 12, 17, 21, 24, 29, 33, 38, 41, 45; fold 3 = 2, 7, 11, 16, 20, 23, 28, 32, 36, 40, 43.',
             'Network validation plots: 6, 7, 11, 19, 24, 26, 28, 30, 36, 39, 41; the networks are fitted on the other 22 training plots.',
             'Count leaves per grade in training and test and per date.'],
         settings=['Seed 42; test plots fixed before any step.'],
         check=['No plot on both sides.', 'Leaf counts per grade in training and test written down.'],
         out='Split leaf table → L3–L8.',
         papers=[('Ma et al. (2026)', 'Rice blast; 7:3 stratified split; 10% of the training set as validation; the model with the highest validation accuracy tested once.', 'Same proportion, validation inside training, test once – here by whole plots.'),
                 ('Roberts et al. (2017)', 'Cross-validation strategies for data with temporal, spatial or group structure: groups must be held out together, otherwise errors are underestimated.', 'Split and folds by whole plots.'),
                 ('Tian et al. (2021); Lv et al. (2023)', 'Rice leaf blast; southern corn leaf blight: cross-validation inside the training data for SFFS and the SVM.', 'Cross-validation inside the training data; here GroupKFold(3) by plot.')])

    step('L3', 'Pre-processing: smoothing, range, first derivative and 5-nm bands', part=P, data='All leaves (leaf by leaf); scaling constants from the training leaves only.',
         what='Each splice-corrected spectrum is smoothed with a Savitzky–Golay filter (window 11, order 2), trimmed to 400–2400 nm (water bands kept), differentiated with the same filter, and reduced to 5-nm bands for the band searches; the features are z-scored once with the training-leaf constants.',
         why='Smoothing must come before the derivative; the detector ends are noisy; with the leaf clip the water bands measure leaf water; neighbouring 1-nm values are almost identical.',
         do=['Savitzky–Golay smoothing on 350–2500 nm, window 2n + 1 = 11 points (n = 5; 11 nm at 1-nm sampling), second-order polynomial (on each segment separately only if the fallback of L1.1 removed a join band).',
             'Trim to 400–2400 nm: 2001 bands at 1 nm.',
             'First derivative with the same filter (derivative order 1, Δλ = 1 nm).',
             '5-nm bands = mean of the five 1-nm values around 400, 405 … 2400 nm: 401 reflectance and 401 derivative bands for the band searches; indices use the 1-nm spectra.',
             'Scaling (layer 3, Section 1.4): z-score every leaf feature with the mean and SD of the training leaves; store the constants; the test leaves use the same constants.'],
         check=['2001 bands at 1 nm and 401 bands at 5 nm per leaf; no missing values.', 'Scaled training features have mean ≈ 0 and SD ≈ 1.'],
         out='Smoothed spectra, derivatives, 5-nm bands and the scaled leaf table → L4, L4.1, L5.',
         alt='The 11-point, second-order filter is the setting of ASD contact-probe leaf studies (Falcioni et al., 2026; Eljanyani et al., 2026); some ASD leaf disease studies used 5 points (Chen et al., 2023; Shukla et al., 2023), which keeps more fine detail but leaves the 1-nm derivative noisier.',
         q='Why smooth before the derivative? → Differentiation amplifies noise; the Savitzky–Golay filter gives the smoothed value and the derivative from the same local polynomial (Savitzky and Golay, 1964).',
         papers=[('Savitzky and Golay (1964)', 'Smoothing and differentiation by a moving least-squares polynomial fitted in a window of 2n + 1 points; the same convolution gives the smoothed value and the derivatives.', 'Smoothing and first derivative with one filter.'),
                 ('Falcioni et al. (2026)', 'ASD FieldSpec with a plant probe (contact), 400–2400 nm at 1 nm: Savitzky–Golay smoothing with window length 11 and polynomial order 2.', 'Same instrument mode, range and filter (11, 2).'),
                 ('Eljanyani et al. (2026)', 'Olive leaf nitrogen from ASD FieldSpec 4 Hi-Res plant-probe spectra: Savitzky–Golay filter with window 11 and polynomial order 2 for smoothing and first derivative.', 'Same filter (11, 2) for smoothing and first derivative on ASD contact spectra.'),
                 ('Liu et al. (2026b)', 'Peach leaf shot-hole disease severity graded from leaf hyperspectral images: Savitzky–Golay smoothing with a window of 11 points and a second-order polynomial; first and second derivatives with the same filter.', 'Same filter (11, 2) for leaf-level disease grading.'),
                 ('Meng et al. (2020)', 'Southern corn rust; leaf-clip spectra trimmed at the noisy ends (400–2450 nm) before building disease indices.', 'Noisy ends removed.'),
                 ('Mandal et al. (2023)', 'Rice blast; 1-nm spectra averaged to 10-nm bands before band selection and the two-band index search.', 'Band averaging (here 5 nm) for the searches.'),
                 ('Bijlwan et al. (2025)', 'Crop disease severity models; inputs centred and scaled with the training-part constants.', 'One z-score with training-leaf constants.')])

    step('L4', 'Published indices and red-edge parameters', part=P, data='All leaves (leaf by leaf).',
         what='The 48 published indices of the methodology (Chapter 5) and three red-edge parameters – red-edge position (REP), red-edge amplitude (D_{r}) and red-edge area (SD_{r}) – are computed for every leaf from the smoothed 1-nm spectrum and its first derivative.',
         why='Published indices are physically interpretable and comparable with other studies and with the UAV data; white rust reduces chlorophyll, which moves the red edge to shorter wavelengths and lowers the derivative peak.',
         do=['Compute the 48 indices at 1 nm with the nearest available band, including RBI_{R} = (R_{1068} − R_{1560})/(R_{1068} + R_{1560}) (Selvaprakash et al., 2026).',
             'First derivative FD(λ) from Step L3 (the slope of the local second-order polynomial at λ; at 1-nm spacing close to [R(λ + 1) − R(λ − 1)] / 2).',
             'REP = the wavelength at which FD is largest within 680–760 nm.',
             'D_{r} = FD(REP), the largest FD within 680–760 nm (unit nm^{−1}).',
             'SD_{r} = Σ FD(λ) × Δλ for λ = 680 … 760 nm, Δλ = 1 nm (81 values; unitless).',
             'Worksheet form (one leaf per row, FD of 680–760 nm in 81 columns under a header row of wavelengths): REP = INDEX(wavelengths, MATCH(MAX(FD row), FD row, 0)); D_{r} = MAX(FD row); SD_{r} = SUM(FD row) × 1.'],
         check=['51 values per leaf; REP between about 690 and 740 nm for every leaf.', 'A few leaves recomputed by hand (worksheet formulas) give the same REP, D_{r} and SD_{r}.'],
         out='Index table → L5.1, L5.4.',
         alt='REP can also be found by linear interpolation between 700 and 740 nm or by fitting a Gaussian to the derivative peak; the maximum of the 1-nm derivative is used because the spectra are already smoothed and sampled every 1 nm.',
         q='What do REP, D_{r} and SD_{r} tell you? → REP is where the reflectance rises fastest between red and near-infrared; chlorophyll loss moves it to shorter wavelengths (blue shift); D_{r} is the height and SD_{r} the area of the derivative peak, which fall with severity (Mandal et al., 2022; Zhang et al., 2012).',
         papers=[('Zhang et al. (2012)', 'Wheat powdery mildew, leaf spectra; derivative features – amplitude, position and area of the red edge – among the spectral features.', 'Same three red-edge parameters.'),
                 ('Yu et al. (2021)', 'Pine wilt disease; red-edge parameters were the best features for the early stage from hyperspectral data.', 'Red-edge parameters as disease features.'),
                 ('Mandal et al. (2022)', 'Rice blast, ASD spectra (IARI); the amplitude of the red-edge first-derivative peak fell as severity increased; first derivative by least-squares polynomial fitting.', 'Red-edge amplitude as a severity feature; derivative by the same filter.'),
                 ('Mandal et al. (2023)', 'Rice blast; 26 published indices and two new blast indices; REP, red-edge amplitude and area.', 'Published indices and red-edge parameters.'),
                 ('Selvaprakash et al. (2026)', 'Rice blast (IARI); leaf spectral index RBI = (R1068 − R1560)/(R1068 + R1560) from the best band pair.', 'RBI_{R} in its published normalised-difference form.'),
                 ('Mahlein et al. (2013); Apan et al. (2004)', 'Sugar-beet diseases (Healthy Index); sugarcane orange rust (DWSI).', 'Disease indices included.')])
    rows = [['Parameter', 'Formula', 'Worksheet formula (one leaf per row)', 'Unit'],
            ['First derivative FD(λ)', 'Savitzky–Golay derivative (window 11, order 2) ≈ [R(λ + 1) − R(λ − 1)] / 2', 'from Step L3 (81 columns, 680–760 nm)', 'nm^{−1}'],
            ['Red-edge position REP', 'λ at max FD(λ), 680 ≤ λ ≤ 760 nm', '=INDEX(wl, MATCH(MAX(fd), fd, 0))', 'nm'],
            ['Red-edge amplitude D_{r}', 'max FD(λ), 680 ≤ λ ≤ 760 nm', '=MAX(fd)', 'nm^{−1}'],
            ['Red-edge area SD_{r}', 'Σ FD(λ) × Δλ, λ = 680 … 760 nm, Δλ = 1 nm', '=SUM(fd)*1', 'unitless']]
    tab('reform', rows=rows, caption='Red-edge parameters: formulas and worksheet formulas (wl = header row of wavelengths 680–760 nm; fd = the 81 derivative values of one leaf).', widths=[2100, 3300, 2900, 1300], size=15)
    myfig('rededge', 'm04_rededge.png', 'Red-edge parameters (schematic, synthetic spectra of a healthy and a severely diseased leaf): (a) reflectance; (b) first derivative with REP (dot), D_{r} (height of the dot) and SD_{r} (shaded area, 680–760 nm).')

    step('L4.1', 'Continuum removal and absorption-feature parameters', part=P, data='All leaves (leaf by leaf).',
         what='The continuum is the upper convex hull of the spectrum: straight segments joining the local reflectance maxima, never below the spectrum. Dividing the spectrum by it gives the continuum-removed reflectance CR(λ) = R(λ)/R_{c}(λ), which is 1 on the hull and below 1 inside absorption features. Two hulls are used: (1) one hull over the whole spectrum (400–2400 nm; first and last band = 1) for the CR curves and sensitive regions, as Shukla et al. (2023); (2) a hull between the two shoulders of each absorption region for band depth BD(λ) = 1 − CR(λ), maximum band depth (MBD), its wavelength (λ_{MBD}) and absorption area, as Kokaly and Clark (1999).',
         why='Continuum removal puts every absorption feature on a common baseline, so pigment, water and dry-matter absorptions can be compared between leaves, dates and grades independently of overall brightness; in mustard it selected nearly the same Alternaria-sensitive regions as the correlation of reflectance and derivatives (Shukla et al., 2023).',
         do=['Use the smoothed, unscaled 1-nm reflectance of Step L3 (layer 2, Section 1.4).',
             'Whole-spectrum hull: upper convex hull of the spectrum over 400–2400 nm; CR(λ) = R(λ)/R_{c}(λ) → CR spectrum for Step L5.1 (the narrow 750–760 nm region of Shukla et al. (2023) is read from this curve).',
             'Feature-wise hulls for the seven regions of the table below: hull between the two end bands (shoulders) of each region; CR within the region; BD(λ) = 1 − CR(λ).',
             'Parameters per region: MBD = max BD; λ_{MBD} = wavelength of MBD; area A = Σ BD(λ) × Δλ (Δλ = 1 nm) → 7 × 3 = 21 features.',
             'The 750–760 nm region is used only in the whole-spectrum CR curve: across this narrow window the reflectance rises steadily, so a hull between 750 and 760 nm touches the spectrum and its band depth is 0; it is not an absorption feature for band-depth parameters. If the fallback of L1.1 removed a join band, no hull may cross the gap.',
             'Store the CR spectrum (for L5.1) and the 21 parameters (for L5.4) of every leaf.',
             'Selection of the continuum-removal parameters: they are not used directly; on the training leaves they join the indices in Step L5.4 (relevance-ranked |r| > 0.9 redundancy filter, Lin et al., 2024; ReliefF ranking, Lv et al., 2023; Ma et al., 2026), then the VIF limit (L5.5) and SFFS inside the models (L6) – in the same spirit as Kokaly and Clark (1999), who selected band-depth features by stepwise regression, and Shukla et al. (2023), who kept the continuum-removed regions correlated with the grade.'],
         settings=['Upper convex hull (monotone chain) on the kept 1-nm bands; regions as in the table below.'],
         check=['Whole-spectrum CR = 1 at 400 and 2400 nm and at every hull vertex; CR ≤ 1 everywhere.', 'Feature-wise CR = 1 at both shoulders of every region; 0 ≤ BD < 1.'],
         out='CR spectra → L5.1; 21 absorption parameters → L5.4.',
         alt='The upper convex hull is the same algorithm as the continuum removal of ENVI (Spectral → Continuum Removal), which can be used to check the result on a few leaves. The narrow 750–760 nm region of Shukla et al. (2023) is kept because the leaf clip has its own light and no atmospheric oxygen absorption.',
         q='What does continuum removal add to reflectance and the first derivative? → It isolates the depth and area of each absorption feature from a common baseline, independent of brightness (Kokaly and Clark, 1999); in mustard it confirmed the disease-sensitive regions found by correlation (Shukla et al., 2023).',
         papers=[('Shukla et al. (2023)', 'Alternaria blight of mustard (Bharatpur; seasons 2016-17 and 2017-18); ASD FieldSpec 4 leaf spectra of severity grades 0–4; noisy regions removed and Savitzky–Golay smoothing; sensitivity analysis (correlation of reflectance, first and second derivatives with the grade, r > 0.65) and continuum removal (convex hull through the local maxima, end bands = 1) used side by side; continuum-removed spectra differed between grades in 400–560, 561–750, 750–760, 930–1100 and 1110–1350 nm, with sensitive bands at 424, 712 and 757 nm; both methods gave nearly the same regions.', 'Same continuum removal on ASD leaf spectra of mustard and the same five regions (750–760 nm read from the whole-spectrum CR curve only, because it has no absorption feature of its own), plus the three SWIR regions of Kokaly and Clark (1999); 930–1100 nm is kept because the join at 1000 nm is corrected (L1.1).'),
                 ('Kokaly and Clark (1999)', 'Leaf biochemistry from dried-leaf spectra: continuum removed over absorption features (around 1730, 2100 and 2300 nm), band depth BD = 1 − R/R_{c} normalised by the depth at the band centre, and related to nitrogen, lignin and cellulose by stepwise regression.', 'Band depth from the feature-wise continuum; SWIR features at 2100 and 2300 nm added for the leaf-clip spectra.')])
    rows = [['Region (nm)', 'Main absorber', 'Shoulders (nm)', 'Parameters', 'Reference'],
            ['400–560', 'chlorophyll and carotenoids (blue)', '400, 560', 'MBD, λ_{MBD}, A', 'Shukla et al. 2023'],
            ['561–750', 'chlorophyll (red) and red edge', '561, 750', 'MBD, λ_{MBD}, A', 'Shukla et al. 2023'],
            ['930–1100', 'leaf water (970 nm)', '930, 1100', 'MBD, λ_{MBD}, A', 'Shukla et al. 2023'],
            ['1110–1350', 'leaf water (1200 nm)', '1110, 1350', 'MBD, λ_{MBD}, A', 'Shukla et al. 2023'],
            ['1350–1800', 'leaf water (1450 nm)', '1350, 1800', 'MBD, λ_{MBD}, A', 'Kokaly and Clark 1999'],
            ['1800–2100', 'leaf water (1940 nm)', '1800, 2100', 'MBD, λ_{MBD}, A', 'Kokaly and Clark 1999'],
            ['2100–2400', 'dry matter (cellulose, lignin, protein; 2100 and 2300 nm)', '2100, 2400', 'MBD, λ_{MBD}, A', 'Kokaly and Clark 1999'],
            ['750–760 (CR curve only)', 'narrow region sensitive to disease in mustard', 'no feature (band depth 0)', '–', 'Shukla et al. 2023']]
    tab('crreg', rows=rows, caption='Absorption regions of the feature-wise continuum (21 parameters).', widths=[1600, 3000, 1800, 1500, 1700], size=15)
    myfig('cr', 'm03_continuum.png', 'Continuum removal (schematic, synthetic leaf spectrum): (a) whole-spectrum upper convex hull; (b) continuum-removed spectrum; (c) feature-wise hull of the 561–750 nm region with band depth, MBD, λ_{MBD} and absorption area.')

    h1('3. Objective 1 with the leaf spectra (Steps L5.1–L5.7)')
    p('L5.1 and L5.7 describe all leaves; the selection steps L5.2–L5.5 use the training leaves only, and their leaf disease-specific feature set (DSF) is used unchanged by the models (L6).')
    step('L5.1', 'Leaf response to white rust: spectral response curves of every grade by variety, growth stage, date and leaf position', part=P, data='All leaves: description only.',
         what='Mean spectra of each grade (0, 1, 3, 5, 7, 9) are drawn for all leaves together and separately for each variety (V1, V2, V3), growth stage (vegetative, flowering, pod formation), date (11 Feb, 24 Feb, 3 Mar, 13 Mar 2026) and leaf position (L3, L5, LL): reflectance, first derivative and continuum-removed reflectance, the difference from grade 0, and the correlation of every band, continuum-removed band and index with the grade; sensitive regions (|r| > 0.65, p < 0.01) are compared for reflectance, derivative and continuum removal as Shukla et al. (2023).',
         why='Model-free evidence of where and how white rust changes the leaf spectrum. The strata show whether the response is the same in every variety, stage, date and leaf position: the grade is expected to rise with the date and to be higher on lower leaves, so a response seen only when the strata are pooled could be a date or leaf-position effect.',
         do=['Fourteen panels: 1 for all leaves, 3 for the varieties, 3 for the growth stages, 4 for the dates and 3 for the leaf positions.',
             'In each panel draw one curve per grade: the mean of the 5-nm reflectance (401 bands); write the number of leaves (n) in the legend; draw a grade only if it has at least 5 leaves in that panel.',
             'Repeat the 14 panels for the first derivative and for the continuum-removed spectrum (Step L4.1).',
             'Difference from grade 0 in each panel: (mean of grade g − mean of grade 0) / mean of grade 0 × 100, for every band.',
             'Pearson r of every 5-nm reflectance band, derivative band, continuum-removed band and index with the grade, for all leaves and within each stratum; mark the sensitive regions (|r| > 0.65, p < 0.01).',
             'Mean ± SD of REP, D_{r} and SD_{r} (Step L4) per grade, for all leaves and within each stratum.',
             'Output table (worksheet): one sheet per stratum family (variety, growth stage, date, leaf position) with the mean, SD and n of every grade × level at each 5-nm band, and one line chart per level; the same for the derivative, the continuum-removed spectrum and the red-edge parameters.',
             'Colours: one blue hue from light (grade 0) to dark (grade 9) on every chart, with a legend.'],
         settings=['5-nm bands (401); minimum 5 leaves per grade and panel; |r| > 0.65 and p < 0.01 for sensitive regions (Shukla et al., 2023).'],
         check=['14 panels × 3 spectrum types and the difference panels drawn; legends with n.', 'Correlation curves for all leaves and every stratum; sensitive regions listed.'],
         out='Leaf response curves and sensitive regions → L5.2–L5.7, discussion.',
         q='Why draw the curves separately for each date and leaf position? → Grade is expected to rise with date and to be higher on lower leaves, so pooled curves can mix the disease with leaf age and season; a response that appears inside every date and leaf position is due to the disease.',
         papers=[('Mandal et al. (2023)', 'Rice blast; spectra of each severity level and their difference from healthy plants; correlation of 26 indices with the score.', 'Mean curves per grade, difference from grade 0 and correlation.'),
                 ('Shukla et al. (2023)', 'Alternaria blight of mustard: correlation of reflectance, first and second derivatives with the grade (r > 0.65) and continuum-removed spectra compared to select the sensitive regions.', 'Sensitive regions of reflectance, derivative and continuum-removed spectra.'),
                 ('Mahlein et al. (2010)', 'Sugar-beet leaves with three diseases; spectral difference at each wavelength.', 'Difference spectra.'),
                 ('Lv et al. (2023); Tian et al. (2021)', 'Leaf spectra compared stage by stage (asymptomatic, symptomatic).', 'Comparison within strata.'),
                 ('Zhang et al. (2022)', 'Rice leaf blast; the spread (standard deviation) of whole-leaf reflectance differed between disease grades.', 'Leaf spectra compared between grades.'),
                 ('Cross et al. (2024)', 'Wheat stripe rust; leaf spectra scored in 10 classes; exact class accuracy 45–52%, rising to 79–96% when one class off was allowed (neighbouring classes overlap).', 'Overlap of neighbouring grades expected in the curves.')])
    myfig('resp', 'm05_response_layout.png', 'Layout of the leaf-response figures of Step L5.1 (synthetic curves, no data): one panel per stratum with one curve per grade, and the difference from grade 0.')
    rows = [['Family', 'Levels (panels)', 'Curves in each panel', 'Spectrum types'],
            ['All leaves', '1', 'grades 0, 1, 3, 5, 7, 9 (n ≥ 5)', 'R, FD, CR, % difference from grade 0'],
            ['Variety', 'V1, V2, V3', 'same', 'same'],
            ['Growth stage', 'vegetative, flowering, pod formation', 'same', 'same'],
            ['Date', '11 Feb, 24 Feb, 3 Mar, 13 Mar 2026', 'same', 'same'],
            ['Leaf position', 'L3, L5, LL', 'same', 'same']]
    tab('respset', rows=rows, caption='The sets of leaf-response curves of Step L5.1 (14 panels per spectrum type).', widths=[1800, 3200, 2400, 2200], size=15)

    step('L5.2', 'Effective wavelength ranges and optimal wavelengths (R² maps, SHAP and CARS)', part=P, data='Training leaves only; fixed here and used unchanged in L6.',
         what='NDSI and RSI R² maps of all 5-nm band pairs (unscaled reflectance) with the leaf grade; effective ranges = bands in pairs with R² > 0.5 in both maps, or, if no pair reaches 0.5, bands in the top 5% of R² of each map; SHAP ranking and CARS on the scaled reflectance and derivative bands inside the ranges give the optimal wavelengths (OW).',
         why='Finds the bands most related to white rust before any model, in the same way as for the UAV data.',
         do=['401 bands → 401 × 400 / 2 = 80 200 band pairs per index; R² maps; effective ranges; record which rule (0.5 or top 5%) was used.',
             'Random forest SHAP ranking of the bands in the ranges (top 40% kept); Monte Carlo cross-validation by plot (50 random 80 : 20 divisions of the training plots) for the number of PLS components; CARS with 50 iterations; the subset with the lowest GroupKFold(3) RMSE is the OW.'],
         check=['Effective ranges and the OW list written down.'],
         out='Leaf OW → L5.5.',
         papers=[('Ma et al. (2026)', 'Rice blast; NDSI/RSI R² maps (R² > 0.5) and SHAP-CARS with MCCV and CARS.', 'Same maps and SHAP-CARS.'),
                 ('Tian et al. (2021)', 'Rice leaf blast; top 5% of features by separability.', 'Top-5% fall-back.')])

    step('L5.3', 'Leaf indices: best NDSI, best RSI and the White Rust Index', part=P, data='Training leaves only; formulas then computed for all leaves.',
         what='Best NDSI and RSI pairs (bands at least 10 nm apart) and the leaf White Rust Index WRI = NDSI(λ_{1}, λ_{2}) + w × R_{λ3} (λ_{1}, λ_{2} at least 50 nm apart, w ∈ {−1, −0.5, 0, 0.5, 1}).',
         why='A data-driven leaf index for white rust that can be compared with published indices and, later, computed on canopy spectra.',
         do=['Search on unscaled 5-nm reflectance: λ_{1}, λ_{2} from the 200 best NDSI pairs of the R² map; λ_{3} every 10 nm over 400–2400 nm; score = |r| with the grade (used to choose the index, because the grade is the label of Tasks B and C) and balanced accuracy of healthy vs diseased with one threshold (reported for every combination).', 'Compute the chosen indices at 1 nm for all leaves.'],
         check=['Formulas of NDSI_best, RSI_best and WRI written down.'],
         out='Leaf indices → L5.4.',
         alt='Mahlein et al. (2013) searched 6-nm bands among the best 25% of RELIEF-F-weighted wavelengths; the leaf search uses 5-nm bands, the 200 best NDSI pairs and λ_{3} every 10 nm, because neighbouring narrow bands are largely redundant (Thenkabail et al., 2004).',
         papers=[('Mahlein et al. (2013)', 'Sugar-beet diseases; spectral disease index = normalised difference of two wavelengths at least 50 nm apart plus a weighted single wavelength (weights −1 to 1).', 'WRI form, 50-nm rule and weights.'),
                 ('Ma et al. (2026)', 'Rice blast; R² maps of all NDSI and RSI band pairs used to locate the bands related to severity.', 'Candidate pairs taken from the R² map.'),
                 ('Thenkabail et al. (2004)', 'Hyperspectral narrow bands (400–2500 nm) for crops and vegetation: 22 optimal bands characterised and classified the vegetation; accuracy rose only marginally up to 30 bands.', 'Coarser search steps justified by band redundancy.')])

    step('L5.4', 'Redundancy filter and Relief-F ranking of the leaf indices', part=P, data='Training leaves only.',
         what='The 51 indices and red-edge parameters, the 21 continuum-removal parameters (Step L4.1) and NDSI_best, RSI_best and WRI are filtered together: the most relevant index is kept and every index correlated with it at |r| > 0.9 is removed, repeatedly; ReliefF (Tasks A, B) and RReliefF (Task C) with k = 10 rank the rest; the top five per task are the leaf VI.',
         why='Many indices measure the same thing; keeping one of each correlated group and ranking the rest gives a small, non-redundant index set.',
         do=['Greedy redundancy removal: rank by relevance (|r| with the grade for Tasks B and C; JM distance between healthy and diseased leaves for Task A), keep the top index, remove indices with Pearson or Spearman |r| > 0.9 to it; repeat until no index is left (Lin et al., 2024).',
             'ReliefF / RReliefF on the scaled table of L3, k = 10; top five per task.'],
         check=['Leaf VI of Tasks A, B and C.'],
         out='Leaf VI → L5.5.',
         papers=[('Lin et al. (2024)', 'Early detection of rice sheath blight from ASD FieldSpec 3 canopy spectra: key wavelengths and vegetation indices ranked by their Jeffries–Matusita distance between healthy and diseased samples; the top feature kept and every feature with Pearson r > 0.9 to it removed, repeated until no feature was left.', 'Same greedy correlation step with r > 0.9.'),
                 ('Nitu et al. (2025)', 'Pearson and Spearman correlation between vegetation indices; coefficients above 0.9 taken as strong redundancy.', 'Same 0.9 cut-off.'),
                 ('Kokaly and Clark (1999)', 'Band-depth features of continuum-removed absorption features related to leaf nitrogen, lignin and cellulose by stepwise multiple linear regression (a subset of band depths chosen).', 'Continuum-removal parameters selected with the other features, not all used.'),
                 ('Shukla et al. (2023)', 'Alternaria blight of mustard: continuum-removed spectra compared between grades and the regions that differed kept, alongside the regions with r > 0.65 between reflectance or derivatives and the grade.', 'Continuum-removed features kept by their relation with the grade.'),
                 ('Ma et al. (2026)', 'Rice blast; correlation among indices and Relief ranking (top five).', 'Same filter idea and Relief ranking.'),
                 ('Lv et al. (2023)', 'Southern corn leaf blight; RELIEF-F weights ranked the features; the top 10% were kept.', 'Relief-F ranking of leaf features.')])

    step('L5.5', 'Variance inflation factor and the leaf disease-specific feature set', part=P, data='Training leaves only; the leaf DSF is the input of L6.',
         what='For each task, the leaf OW and VI are pooled and the feature with the largest variance inflation factor (VIF) is removed until all VIF < 10; the rest is the leaf DSF.',
         why='Collinear inputs make models unstable and hard to interpret.',
         do=['Iterative VIF removal to VIF < 10 on the scaled training leaves.'],
         check=['Leaf DSF of Tasks A, B and C.'],
         out='Leaf DSF → L5.6, L6.',
         papers=[('Lv et al. (2023)', 'Southern corn leaf blight; features with VIF above 10 not used for modelling.', 'Same rule.')])

    step('L5.6', 'Separability of the leaf grades (Jeffries–Matusita distance)', part=P, data='Training leaves (leaf DSF of Task B).',
         what='Jeffries–Matusita (JM) distance between every pair of grades on the leaf DSF of Task B.',
         why='Shows which grades the selected features can separate before any classifier.',
         do=['B = (1/8)(μ_{i} − μ_{j})^{T} Σ^{−1}(μ_{i} − μ_{j}) + (1/2) ln[|Σ| / √(|Σ_{i}||Σ_{j}|)] with Σ = (Σ_{i} + Σ_{j})/2; JM = 2(1 − e^{−B}); all 15 grade pairs.', 'Read neighbouring grades separately from distant grades.'],
         check=['JM table (0–2; > 1.9 well separated).'],
         out='Separability → interpretation of L7.',
         papers=[('Mandal et al. (2023)', 'Rice blast; Jeffries–Matusita distance between the ten severity levels on the bands chosen by GA-PLS; almost all pairs separable (JM > 1.92) except levels 4 and 5.', 'Same JM analysis between grades.')])

    step('L5.7', 'Principal component analysis of the leaf spectra', part=P, data='All leaves: description only.',
         what='PCA of the z-scored 5-nm reflectance; scores of the first components with grade ellipses; each component is interpreted from its loadings and its correlation with the grade, DAS and leaf position.',
         why='Shows the main structure of the data and the overlap of grades, and whether the main components follow disease or leaf age and date.',
         do=['PCA on all leaves; PC1–PC2 and PC1–PC3 with 95% ellipses per grade; loadings plot.', 'For the first five components: r with the grade, with DAS and by leaf position.'],
         check=['Explained variance of the first five components.'],
         out='Visual check → discussion.',
         papers=[('Selvaprakash et al. (2026)', 'Rice blast; PCA of leaf spectra; most variance in five components.', 'Exploratory PCA.'),
                 ('Bijlwan et al. (2025)', 'Wheat diseases; variables z-scored before principal component analysis so that variables with large values do not dominate.', 'z-score before PCA.')])

    h1('4. Objective 2 with the leaf spectra and the baseline (Steps L6–L8)')
    step('L6', 'Leaf models', part=P, data='Training leaves (networks: 22 fit plots and 11 validation plots).',
         what='The leaf DSF of L5.5 is the input; SVM/SVR, random forest, k-NN and PLS-DA/PLSR (SFFS and grid search with GroupKFold(3)), DNN-F1 (all tasks) and the four pseudo-image networks of the methodology (Tasks A and B) are trained.',
         why='Gives the leaf-level detection and grading models and shows how much information a single leaf spectrum carries.',
         do=['Use the leaf DSF of L5.5 unchanged.', 'Machine learning: SFFS (at most 15 features) and grid search with the fixed GroupKFold(3) folds; refit on all training leaves.',
             'Networks: fit on the 22 plots, early stopping on the 11 validation plots; keep the model with the highest validation accuracy (Tasks A, B) or lowest RMSE (Task C).',
             'SFFS stability: repeat SFFS of the best machine-learning model over repeated GroupKFold(3) divisions and report how often each feature is chosen.',
             'Predict the test leaves once; Task C predictions are limited to 0–9.'],
         check=['Models and test predictions for every model type and task.'],
         out='Leaf predictions → L7.',
         papers=[('Ma et al. (2026)', 'Rice blast; DT-EDNet and comparison networks with identical settings; model with the highest validation accuracy tested once.', 'Same networks and settings.'),
                 ('Tian et al. (2021); Lv et al. (2023)', 'Leaf spectra; SFFS-wrapped SVM, k-NN and LDA.', 'SFFS + ML models.'),
                 ('Chen et al. (2023); Mandal et al. (2023)', 'Tobacco viruses: SVM and random forest on ASD leaf spectra (binary and six-grade models); rice blast: SVM, random forest, PLS and MARS on ASD spectra.', 'Same ML models on ASD spectra.')])

    step('L7', 'Leaf test metrics', part=P, data='Test leaves of the 15 test plots, used once.',
         what='Metrics on the test leaves: overall accuracy (OA), balanced accuracy, kappa, macro-F1, per-class F1, sensitivity, specificity and AUC (Task A); within-one accuracy and quadratic weighted kappa (Task B); R², RMSE and RPD (Task C).',
         why='Shows how well each model works on leaves of new plots; ordered grades need metrics that credit near misses.',
         do=['Compute all metrics once on the test leaves.', 'Confusion matrices; results by date, growth stage, variety and leaf position.', '95% intervals from 2000 bootstrap resamples of the test plots.'],
         check=['One metric row per model and task, with intervals.'],
         out='Leaf results → L8, conclusions.',
         papers=[('Ma et al. (2026)', 'Rice blast; OA, kappa, macro recall, macro-F1 and per-class scores.', 'Same classification metrics.'),
                 ('Lv et al. (2023)', 'Southern corn leaf blight; overall accuracy and macro-F1 for asymptomatic detection, symptomatic detection and severity classes.', 'Same metrics at leaf level.'),
                 ('Mandal et al. (2023)', 'Rice blast; R², RMSE and RPD.', 'Regression metrics.'),
                 ('Cohen (1968); Brodersen et al. (2010)', 'Weighted kappa for ordered classes; balanced accuracy as the mean recall of the classes.', 'Quadratic weighted kappa and balanced accuracy.')])

    step('L8', 'Calendar and crop baseline without weather', part=P, data='Leaves of the 36 unsprayed plots only: 25 training plots and 11 test plots.',
         what='M0 uses only DAS, variety, sowing date, growth stage and leaf position (no weather); M1 is the best leaf-spectrum model of the task (L6); M2 uses the leaf spectrum and these covariates; all three on the same unsprayed training and test leaves.',
         why='The grade is expected to rise with the date and to differ by leaf position, variety and growth stage; the leaf spectrum is credited only with what it adds to this calendar and crop information. Weather is the same for every leaf on a date, so it would only repeat the date and is not used. Leaves of the fungicide block are left out because their grade is 0 by design.',
         do=['M0: random forest on DAS, variety, sowing date, growth stage and leaf position, tuned with GroupKFold(3) by plot on the unsprayed training plots.',
             'M1: the best leaf-spectrum model of L6, refitted on the unsprayed training leaves with its fixed features and settings.',
             'M2: the M1 model type on the leaf DSF plus the covariates; SFFS and grid search repeated on the unsprayed training leaves.',
             'On the 11 unsprayed test plots: all metrics of L7; ΔS = M1 − M0 and ΔC = M2 − M1, each with a 95% interval from 2000 bootstrap resamples of the test plots.',
             'Within-date metrics of M1 (each of the four dates); leave-one-date-out test of M0 and M1 (train on three dates, test on the fourth).'],
         check=['Same unsprayed leaves and folds for M0, M1 and M2; no weather input.'],
         out='Added value of the leaf spectra → conclusions.',
         q='Why no weather in the baseline? → Within one season every leaf sampled on a date has the same station weather, so weather only re-codes the date, which DAS already carries; the weather record is kept to describe the epidemic.',
         papers=[('Meyer et al. (2018)', 'Spatio-temporal machine learning; models that learned time and location looked accurate under random validation; leave-time-out validation exposed it.', 'Calendar-only M0 and leave-one-date-out test.'),
                 ('Roberts et al. (2017)', 'Cross-validation for structured data; groups and time blocks must be held out together.', 'Plot bootstrap and date blocks.'),
                 ('Zhang et al. (2014a)', 'Wheat powdery mildew; a non-sensor forecast model compared with one that added remotely sensed features.', 'Non-sensor reference model; the sensor credited with its gain.')])
