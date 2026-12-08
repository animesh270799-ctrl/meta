from c_lib import *


def add():
    h1('11. Part K – Link between the leaf (ASD) and the canopy (UAV) analyses (Part III)')
    p('Part K joins the two analyses on the same subplots and dates. Every ASD leaf belongs to the centre plant of one subplot that the UAV images on the same day, and every subplot DI is built from the grades of five plants including that centre plant. '
      'The link is made in seven steps: match the data (K1), compare the labels (K2), bring the leaf spectra to the camera bands (K3), compare the spectra band by band (K4), compare the selected features (K5), test the leaf indices on canopy spectra (K6) and test a frozen leaf model on canopy spectra (K7). Leaf and canopy selections stay separate (Parts L and Objective 1); Part K only compares and transfers them.')
    rows = [['Step', 'Question', 'Leaf data', 'Canopy data', 'Output'],
            ['K1', 'which leaf belongs to which UAV sample?', 'centre-plant leaves (3 per subplot-date)', 'subplot spectra (B13)', 'matched table'],
            ['K2', 'does the centre plant represent the subplot?', 'grades of the centre plant', 'subplot DI (5 plants)', 'agreement statistics'],
            ['K3', 'how would the camera see the leaf spectrum?', '1-nm leaf spectra', 'Headwall and MicaSense band responses', 'leaf spectra at camera bands'],
            ['K4', 'do leaf and canopy spectra respond alike?', 'resampled plant-mean spectra', 'subplot spectra', 'band-wise r and response curves'],
            ['K5', 'are the same bands and indices selected?', 'leaf OW, VI, WRI (L5)', 'canopy OW, VI, WRI (1.2–1.4)', 'overlap table (± 10 nm)'],
            ['K6', 'do leaf indices work on canopy spectra?', 'leaf index formulas (L5.3)', 'subplot spectra and DI', 'r, thresholds, balanced accuracy'],
            ['K7', 'does a leaf model work on canopy spectra?', 'leaf model on resampled spectra', 'subplot spectra of test plots', 'transfer metrics']]
    tab('linkplan', rows=rows, caption='The seven steps that link the leaf and canopy analyses.', widths=[700, 2700, 2100, 2100, 2000], size=15)
    P = 'K Leaf–canopy link'
    step('K1', 'Matching leaves to UAV subplot samples', part=P,
         data='2496 centre-plant leaf sets (192 subplots × 13 dates; 1920 post-symptomatic and 576 pre-symptomatic) and the UAV subplot samples of the same dates; baseline date separately.',
         what='The three ASD leaves (L3, L5, LL) of the centre plant of each subplot are averaged into one plant-mean leaf spectrum and joined to the UAV subplot sample of the same date.',
         why='Leaf and canopy can be compared only on the same plants, subplots and dates.',
         do=['Plant-mean leaf spectrum = mean of the three leaf spectra (each the mean of its 2 readings, Step L1) of the centre plant.', 'Join by plot, subplot and date to the UAV subplot sample (Step B13); ASD measured on the flight day (± 1 day, recorded).', 'Keep the split column of Step D1 (leaves and subplots of a plot on the same side).'],
         check=['One matched row per subplot-date; date difference between ASD and flight recorded.'],
         out='Matched leaf–canopy table → K2–K7.',
         papers=[('Martínez-Martínez et al. (2018)', 'Common bean angular leaf spot; severity estimated from leaf reflectance and from canopy reflectance of the same crop, and the two scales compared.', 'Leaf and canopy spectra of the same plants compared.'),
                 ('Yu et al. (2021)', 'Pine wilt disease; field spectrometer data of sampled trees and UAV hyperspectral data of the same trees compared for early detection.', 'Ground spectra matched to UAV pixels of the same plants.'),
                 ('Cross et al. (2024)', 'Wheat stripe rust; leaf and canopy reflectance of the same plots used to predict severity with random forest.', 'Leaf and canopy data of the same plots.')])
    step('K2', 'Agreement of the centre-plant grade with the subplot disease index', part=P,
         data='Matched table (all 48 plots, 13 dates).',
         what='The disease index of the centre plant (from its three leaf grades) is compared with the subplot DI (five plants).',
         why='The ASD measures one plant, the UAV sees the whole subplot; the agreement of the labels limits how well leaf results can agree with canopy results.',
         do=['Centre-plant DI = Σ grades / (3 × 9) × 100 (same formula as the subplot DI, Step A3).', 'Pearson and Spearman r between the centre-plant DI and the subplot DI per date and pooled; class agreement (exact and within one class) of the DI classes.'],
         check=['Agreement table per date.'],
         out='Label agreement → interpretation of K4–K7.',
         papers=[('Mishra et al. (2009)', 'White rust of Indian mustard; leaf-based disease index from graded leaves.', 'Same disease index formula for the plant and the subplot.'),
                 ('Liu et al. (2024)', 'Wheat powdery mildew; plot disease index from graded leaves of sampled plants compared with UAV plot features.', 'Plot DI from sampled plants as the canopy label.')])
    step('K3', 'Resampling the leaf spectra to the camera bands', part=P,
         data='Plant-mean leaf spectra (1-nm, smoothed, Step L3).',
         what='Every leaf spectrum is converted to the 483 Headwall bands and the five MicaSense bands with the spectral response of each band.',
         why='Leaf and canopy spectra can be compared band by band, and leaf formulas applied to camera data, only on the same bands.',
         do=['Headwall: Gaussian response of each band with its centre and full width at half maximum from the image header; band value = Σ R(λ)·w(λ) / Σ w(λ).', 'MicaSense: the published band responses (centres 475, 560, 668, 717, 840 nm).', 'Remove the same regions as Step B3 (water vapour and detector junction).'],
         check=['483 resampled values per leaf spectrum; a check spectrum resampled and plotted over the original.'],
         out='Leaf spectra at camera bands → K4, K6, K7.',
         alt='The same resampling can simulate satellite bands (for example Sentinel-2) for later up-scaling.',
         papers=[('Zeng et al. (2017)', 'Multispectral camera and spectrometer on one UAV: precise alignment of the spectrometer footprint with the image, then fusion to estimate spectra for every multispectral pixel.', 'Point spectra related to image pixels after alignment and band matching.'),
                 ('Zheng et al. (2018)', 'Wheat yellow rust; canopy hyperspectral data resampled to the Sentinel-2 bands with their spectral response functions to build and test a new index.', 'Resampling to another sensor with its band responses.'),
                 ('Poblete et al. (2023)', 'Vascular pathogens; detection from satellite multispectral bands compared with airborne hyperspectral and thermal detection.', 'Transfer of disease features to a sensor with fewer bands.')])
    step('K4', 'Band-wise agreement and response of leaf and canopy spectra', part=P,
         data='Matched table, post-symptomatic dates; all 48 plots (description).',
         what='For every camera band: Pearson r between plant-mean leaf reflectance and subplot reflectance within each date; the % difference from class 0 of leaf and canopy spectra; r of each band with the DI at both scales.',
         why='Shows in which spectral regions the leaf signal of white rust is kept, weakened or changed at canopy scale (soil, shadow, structure and flowers act only at canopy scale).',
         do=['r(leaf, canopy) per band and date; curve against wavelength.', 'Curves of (class − class 0)/class 0 × 100 for leaf (grade classes) and canopy (DI classes) on the same axes.', 'Correlation curves r(band, DI) for leaf and canopy.'],
         check=['Three sets of curves for every post-symptomatic date and pooled.'],
         out='Regions where leaf and canopy agree → K5, discussion.',
         papers=[('Bohnenkamp et al. (2019)', 'Wheat yellow rust; hyperspectral imaging from a ground vehicle and from a UAV compared; spectral differences between scales influenced which features were relevant.', 'Scale-dependent spectral response compared band by band.'),
                 ('Cross et al. (2024)', 'Wheat stripe rust; leaf reflectance gave better severity models than canopy reflectance; important regions differed between scales.', 'Leaf vs canopy response compared.'),
                 ('Martínez-Martínez et al. (2018)', 'Angular leaf spot; leaf and canopy spectra both related to severity, with different accuracy.', 'Severity response at both scales.')])
    step('K5', 'Overlap of the selected leaf and canopy features', part=P,
         data='Leaf features of L5 (training leaves) and canopy features of Activities 1.2–1.4 (training plots).',
         what='Leaf and canopy optimal wavelengths, selected indices and WRI bands are compared; two bands are counted as common when they lie within 10 nm of each other.',
         why='Features selected at both scales are robust white rust features; features found at one scale only show what the other scale misses.',
         do=['Table of leaf OW and canopy OW with the nearest partner band and the distance in nm.', 'Common indices of leaf VI and canopy VI.', 'Distance between the bands of the leaf and canopy WRI.', 'Overlap of the sensitive regions of the leaf and canopy continuum-removed spectra (Steps L5.1 and 1.1.4) in the four regions both can measure.'],
         check=['Overlap table for Tasks A, B and C.'],
         out='Robust white rust bands → discussion, Objective 2 interpretation.',
         papers=[('Lv et al. (2023)', 'Southern corn leaf blight; sensitive features of two experiments merged when they lay within 10 nm of each other.', 'The 10-nm rule for common bands.'),
                 ('Bohnenkamp et al. (2019)', 'Wheat yellow rust; feature sets transferred between scales performed worse than features selected on each data set itself.', 'Leaf and canopy selections are made separately and only compared.')])
    step('K6', 'Leaf indices computed on canopy spectra', part=P,
         data='Formulas from training leaves; thresholds from the training plots; evaluated on the test plots.',
         what='The leaf NDSI_best, RSI_best and WRI (Step L5.3) are computed from the UAV subplot spectra (nearest Headwall bands) and related to the subplot DI.',
         why='A leaf index that still follows the DI on canopy spectra can be used from the UAV and carried to cheaper sensors.',
         do=['Compute each leaf index on the subplot spectra of all dates.', 'r with the subplot DI (training plots).', 'Threshold for healthy vs diseased chosen on the training plots (maximum balanced accuracy); balanced accuracy, sensitivity and specificity on the test plots.', 'Compare with the canopy WRI of Step 1.3.2.'],
         check=['Index values, r and test metrics for every leaf index.'],
         out='Leaf-to-canopy transfer of the indices → conclusions.',
         papers=[('Liu et al. (2026a)', 'Wheat powdery mildew; a specific vegetation index developed from ground spectra and used to track the disease from UAV images.', 'Leaf/ground index tested at UAV scale.'),
                 ('Mahlein et al. (2013)', 'Spectral disease indices with a single optimised threshold scored by balanced accuracy.', 'Threshold and balanced accuracy for the transferred index.'),
                 ('Yu et al. (2021)', 'Pine wilt disease; ground-spectrometer features compared with UAV hyperspectral features for early detection.', 'Ground-derived features applied to UAV data.')])
    step('K7', 'Frozen leaf model applied to canopy spectra', part=P,
         data='Leaf model trained on the training leaves resampled to Headwall bands; applied once to the UAV subplot spectra of the test plots.',
         what='The leaf model of Task A (and Task B) is refitted on leaf spectra resampled to the Headwall bands (features of the leaf DSF recomputed on these bands, same settings as L6), frozen and applied to the UAV subplot spectra of the test plots.',
         why='Tests directly whether a model learned from leaves can grade canopies; the result is compared with the canopy model of Objective 2 on the same test plots.',
         do=['Refit the best leaf model of L6 on resampled training leaves (no new tuning beyond the L6 grid).', 'Apply it to the subplot spectra of the 15 test plots: Task A (healthy vs diseased) and Task B (DI class; leaf grade classes and DI classes share the limits of the key used with Conn et al., 1990).', 'Metrics of Step 2.7 (OA, balanced accuracy, macro-F1, within-one accuracy, quadratic weighted kappa); difference from the canopy model with a plot-bootstrap interval.'],
         check=['No refitting on UAV data; same test plots as Objective 2.'],
         out='Transfer performance → conclusions.',
         q='Why not train one model on leaves and canopies together? → The scales differ in background, structure and flowers; Bohnenkamp et al. (2019) found that features transferred between scales performed worse, so each scale is modelled on its own and the transfer is only tested.',
         papers=[('Bohnenkamp et al. (2019)', 'Wheat yellow rust; models and features transferred from one imaging scale to another performed worse than those built on the data set itself.', 'Transfer tested with a frozen model and compared with the canopy model.'),
                 ('Zheng et al. (2018)', 'Index built on hyperspectral data and tested on simulated and real Sentinel-2 data.', 'A model built at one scale tested on another sensor.'),
                 ('Conn et al. (1990)', 'Disease assessment key (area diagrams) for rapeseed-mustard, usable for white rust; leaf limits 1–5, 6–10, 11–25, 26–50 and > 50%.', 'Same limits for leaf grades and DI classes, so classes can be compared.')])
