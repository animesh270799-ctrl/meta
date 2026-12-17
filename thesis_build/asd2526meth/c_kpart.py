from c_lib import *


def add():
    P = 'K Leaf–canopy check'
    h1('5. Leaf–canopy check for 24 February 2026 (Steps K1–K7)')
    p('On 24 February 2026 the leaves were sampled and the field was imaged by the UAV hyperspectral camera (crop-mask mean spectrum of each plot). Five steps of Part K of the methodology can be carried out with these plot-level data. K2 (centre plant vs subplot disease index) and K5 (overlap with the features selected on canopy spectra) are not applicable: the 2025-26 leaves are not tied to subplot centre plants, and no canopy selection chain was run for this single date.')
    rows = [['Step', 'Question', 'Leaf data', 'Canopy data', 'Output'],
            ['K1', 'which leaves belong to which UAV plot spectrum?', 'all leaves of the plot on 24 Feb', 'plot spectra (483 bands)', 'matched plot table'],
            ['K3', 'how would the camera see the leaf spectrum?', 'plot-mean leaf spectra (1 nm)', 'Headwall band centres', 'leaf spectra at camera bands'],
            ['K4', 'do leaf and canopy spectra respond alike?', 'resampled plot-mean spectra', 'plot spectra', 'band-wise r and response curves'],
            ['K6', 'do leaf indices work on canopy spectra?', 'leaf index formulas (L5.3)', 'plot spectra and plot DI', 'r, threshold, balanced accuracy'],
            ['K7', 'does a leaf model work on canopy spectra?', 'leaf model on resampled spectra', 'plot spectra of the 15 test plots', 'transfer metrics']]
    tab('kplan', rows=rows, caption='The leaf–canopy steps carried out for 24 February 2026.', widths=[700, 2700, 2200, 2100, 1900], size=15)
    step('K1', 'Matching leaves to the UAV plot spectra of 24 February 2026', part=P,
         what='All leaves of a plot on 24 February 2026 (after Steps L1–L3) are averaged into one plot-mean leaf spectrum, and a plot disease index is computed from their grades; both are joined to the UAV plot spectrum of the same plot.',
         why='Leaf and canopy can be compared only on the same plots and day.',
         do=['Plot-mean leaf spectrum = mean of the smoothed 1-nm spectra of all leaves of the plot on 24 Feb 2026.', 'Plot DI = Σ grades / (9 × number of leaves) × 100 (the leaf-based DI formula).', 'Join by plot number to the UAV plot spectrum; keep the split of Step L2 (same 33 training and 15 test plots).'],
         check=['48 matched rows; leaves per plot written down.'],
         out='Matched plot table → K3–K7.',
         papers=[('Martínez-Martínez et al. (2018)', 'Common bean angular leaf spot; severity estimated from leaf reflectance and from canopy reflectance of the same crop, and the two scales compared.', 'Leaf and canopy spectra of the same plots compared.'),
                 ('Mishra et al. (2009)', 'White rust of Indian mustard; disease index from graded leaves: sum of ratings × 100 / (maximum grade × leaves examined).', 'Plot DI from the leaf grades.'),
                 ('Cross et al. (2024)', 'Wheat stripe rust; leaf and canopy reflectance of the same plots used to predict severity.', 'Leaf and canopy data of the same plots.')])
    step('K3', 'Resampling the leaf spectra to the Headwall bands', part=P,
         what='Each plot-mean leaf spectrum is converted to the 483 Headwall bands with a Gaussian response for each band.',
         why='Leaf and canopy spectra can be compared band by band, and leaf formulas and models applied to camera spectra, only on the same bands.',
         do=['Band value = Σ R(λ) · w(λ) / Σ w(λ), with w a Gaussian centred on the band centre of the image header; full width at half maximum from the header, or the band spacing (about 1.76 nm in the VNIR and 6 nm in the SWIR) if the header gives none.', 'Bands in the regions removed from the UAV data (900–915, 1335–1460, 1785–1965 nm) are not compared.'],
         check=['483 resampled values per plot (minus unused bands); one resampled spectrum plotted over the original.'],
         out='Leaf spectra at the camera bands → K4, K6, K7.',
         papers=[('Zheng et al. (2018)', 'Wheat yellow rust; canopy hyperspectral data resampled to the Sentinel-2 bands with their spectral response functions to build and test a new index.', 'Resampling to another sensor with band responses.'),
                 ('Zeng et al. (2017)', 'Multispectral camera and spectrometer on one UAV: alignment of the spectrometer footprint with the image, then fusion to estimate spectra for every multispectral pixel.', 'Point spectra related to image pixels after band matching.')])
    step('K4', 'Band-wise agreement and response of leaf and canopy spectra', part=P,
         what='For every Headwall band: Pearson r between plot-mean leaf reflectance and UAV plot reflectance across the 48 plots; the % difference of diseased plots from the healthy block C at both scales; r of each band with the plot DI at both scales.',
         why='Shows in which regions the leaf signal of white rust is kept, weakened or changed at canopy scale (soil, shadow, structure and flowers act only at canopy scale).',
         do=['r(leaf, canopy) per band; curve against wavelength.', 'Curves of (plot mean − mean of block C) / mean of block C × 100 for leaf and canopy on the same axes.', 'Correlation curves r(band, plot DI) for leaf and canopy.'],
         check=['Three sets of curves.'],
         out='Regions where leaf and canopy agree → discussion.',
         papers=[('Bohnenkamp et al. (2019)', 'Wheat yellow rust; hyperspectral imaging from a ground vehicle and from a UAV compared; spectral differences between scales influenced which features were relevant.', 'Scale-dependent response compared band by band.'),
                 ('Cross et al. (2024)', 'Wheat stripe rust; leaf reflectance gave better severity models than canopy reflectance; important regions differed between scales.', 'Leaf vs canopy response compared.')])
    step('K6', 'Leaf indices computed on the UAV plot spectra', part=P,
         what='The leaf NDSI_best, RSI_best and WRI (Step L5.3) are computed from the UAV plot spectra (nearest Headwall bands) and related to the plot DI.',
         why='A leaf index that still follows the disease on canopy spectra can be used from the UAV.',
         do=['Compute each leaf index on the 48 plot spectra.', 'r with the plot DI on the 33 training plots.', 'Threshold for healthy (plot DI = 0) vs diseased chosen on the training plots (maximum balanced accuracy); balanced accuracy, sensitivity and specificity on the 15 test plots.'],
         check=['Index values, r and test metrics for every leaf index.'],
         out='Leaf-to-canopy transfer of the indices → conclusions.',
         papers=[('Liu et al. (2026a)', 'Wheat powdery mildew; a specific vegetation index developed from ground spectra and used to track the disease from UAV images.', 'Ground index tested at UAV scale.'),
                 ('Mahlein et al. (2013)', 'Spectral disease indices with a single optimised threshold scored by balanced accuracy.', 'Threshold and balanced accuracy for the transferred index.')])
    step('K7', 'Frozen leaf model applied to the UAV plot spectra', part=P,
         what='The best machine-learning leaf model of Task A and of Task C is refitted on training leaves resampled to the Headwall bands (its features recomputed on these bands; features that fall in the regions missing from the UAV spectra are left out), with the same settings as L6, frozen and applied once to the UAV plot spectra of the 15 test plots.',
         why='Tests directly whether a model learned from leaves can grade canopy spectra.',
         do=['Resample the training leaves to the Headwall bands (K3), bring the leaf and UAV spectra to 1 nm and smooth them as in L3, and compute the model features by the same formulas.', 'Refit with the L6 settings (no new tuning); list the features left out.', 'Apply to the 15 test plot spectra: Task A (plot DI = 0 vs > 0: OA, sensitivity, specificity, balanced accuracy) and Task C (predicted grade vs the mean leaf grade of the plot: R², RMSE).'],
         check=['No refitting on UAV data.'],
         out='Transfer performance → conclusions.',
         q='Why not train one model on leaves and canopies together? → The scales differ in background, structure and flowers; Bohnenkamp et al. (2019) found that features transferred between scales performed worse, so each scale is modelled on its own and the transfer is only tested.',
         papers=[('Bohnenkamp et al. (2019)', 'Wheat yellow rust; models and features transferred from one imaging scale to another performed worse than those built on the data set itself.', 'Transfer tested with a frozen model.'),
                 ('Conn et al. (1990)', 'Disease assessment key with drawings of leaves showing 1, 5, 10, 20, 30 and 50% of the area covered with lesions; usable for white rust.', 'Leaf grades of the key give the plot mean grade used for Task C.')])
