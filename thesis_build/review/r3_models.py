"""Review manuscript – Sections 6–9 (models, fusion, validation; comparison; gaps and roadmap; conclusions) and end matter."""
from dsl import *


def add():
    # ------------------------------------------------------------ 6
    h1('6. AI models, data fusion and validation', newpage=False)
    h2('6.1 Classical machine learning')
    p('Classical models work on engineered features (indices, bands, textures, temperatures) and dominate studies with a few hundred to a few thousand samples. Linear and chemometric models – discriminant analysis, PLSR and logistic regression – are interpretable and robust for small data (Zhang et al., 2012; Krishna et al., 2014; Das et al., 2015). '
      'Kernel methods – SVM, support vector regression and Gaussian process regression – handle non-linear class boundaries and give uncertainty (Revill et al., 2020; Shafiee et al., 2021; Zhang et al., 2022). Tree ensembles – random forest, gradient boosting and Cubist – rank features, need little scaling and were best in many disease studies (Su et al., 2018; Abdulridha et al., 2023; Ruan et al., 2022). '
      'Shallow neural networks such as back-propagation networks and extreme learning machines fit non-linear responses (Liu et al., 2020; Maimaitijiang et al., 2017; Singh et al., 2024). Novelty detectors learn only one class and suit cases where diseased samples are rare: a one-class SVM mapped a weed from UAV multispectral images at 96% (Alexandridis et al., 2017), and hierarchical self-organising maps separated stresses (Pantazi et al., 2017).')
    h2('6.2 Deep learning')
    p('Convolutional neural networks (CNNs) learn features from images or spectra. On leaf images, YOLO detectors localise lesions (YOLOv4: Aldakheel et al., 2024; YOLOv4 versus YOLOv7: Wang et al., 2023; YOLOv11 for mustard: Sachan et al., 2026), and classification backbones such as Xception estimate rust severity at low cost (Syeda et al., 2025). '
      'For hyperspectral data, a point-centred CNN with embedded feature selection reached 97.98% with five bands for moldy peanuts (Yuan et al., 2022), a 3-D CNN learned features from hyperspectral cubes of grapevine vein-clearing virus better than a 2-D CNN with limited samples (Nguyen et al., 2021), and Inception-ResNet networks detected yellow rust from UAV hyperspectral images (Zhang et al., 2019b). '
      'Attention and transformer models are the newest family: multi-level feature fusion with attention gave interpretable plant disease classification above 95.27% (Dai et al., 2024), a lightweight multisource network reached 94.3% with 28.5 ms inference (Albahli, 2025), and dual-transformer and cross-attention networks fused spectral, image and environmental features (Ma et al., 2026; Deng et al., 2024; Lu et al., 2025). '
      'Deep time-series models forecast disease from sequences of weather and sensor data (He et al., 2025). Reviews of deep learning in UAV disease detection and rice blast (Zhu et al., 2024; Prateeksha and Lepakshi, 2025) conclude that deep models need large, diverse and well-labelled datasets, which do not yet exist for white rust.')
    tab('models', rows=[['Model family', 'Principle', 'Strengths', 'Limitations', 'Examples in disease sensing'],
                        ['Linear / chemometric (LDA, QDA, PLSR, logistic, LASSO)', 'linear combinations of features or latent variables', 'interpretable; stable with few samples; handles collinearity (PLSR)', 'misses non-linear effects', 'Krishna et al. (2014); Das et al. (2015); Ren et al. (2026)'],
                        ['Kernel (SVM, SVR, GPR)', 'maximum-margin or Bayesian kernel functions', 'non-linear; small data; GPR gives uncertainty', 'tuning of C, γ; scaling needed', 'Zhang et al. (2022); Revill et al. (2020); Shafiee et al. (2021)'],
                        ['Tree ensembles (RF, XGBoost, Cubist)', 'many decision trees, bagging or boosting', 'robust; feature importance; no scaling', 'extrapolates poorly; can overfit small groups', 'Su et al. (2018); Ruan et al. (2022); Abdulridha et al. (2023)'],
                        ['Shallow networks (BP, ELM, ANN)', 'one or few hidden layers', 'non-linear responses; fast', 'unstable with small data', 'Liu et al. (2020); Maimaitijiang et al. (2017); Singh et al. (2024)'],
                        ['One-class / SOM', 'learn the normal class or topological maps', 'rare-disease and novelty settings', 'threshold choice', 'Alexandridis et al. (2017); Pantazi et al. (2017)'],
                        ['CNN (1-D, 2-D, 3-D)', 'learned convolutional filters', 'learns spectral–spatial features', 'needs large labelled data; less transparent', 'Zhang et al. (2019b); Nguyen et al. (2021); Yuan et al. (2022)'],
                        ['Detectors (YOLO family)', 'single-stage object detection', 'locates lesions; real time', 'needs bounding-box labels', 'Aldakheel et al. (2024); Wang et al. (2023); Sachan et al. (2026)'],
                        ['Attention / transformer', 'self- and cross-attention between tokens or modalities', 'models long-range and cross-modal relations', 'data-hungry; heavy', 'Deng et al. (2024); Lu et al. (2025); Ma et al. (2026); Albahli (2025)'],
                        ['Time-series DL', 'recurrent or attention models over time', 'forecasting from weather and sensor sequences', 'needs long records', 'He et al. (2025)']],
        caption='AI model families used in disease sensing.', widths=[1800, 1750, 1850, 1700, 1970], size=16)
    h2('6.3 Data fusion levels')
    p('Fusion is classified by where information is combined ({T:fusion}). **Data-level (pixel) fusion** merges raw images before features are extracted – pan-sharpening of UAV hyperspectral images (Zhao et al., 2018), hyperspectral–multispectral fusion (Yokoya et al., 2017), spectrometer–camera fusion (Zeng et al., 2017) and UAV–satellite spatiotemporal fusion (Xiao et al., 2023). '
      '**Feature-level fusion** concatenates features from each source and is the most common level (Samadzadegan et al., 2025): indices, temperatures and textures (Feng et al., 2021), fluorescence, hyperspectral and phenotypic features (Mustafa et al., 2023), or RGB, multispectral and thermal features (Fei et al., 2023). '
      '**Intermediate (model-level) fusion** gives each modality its own branch and joins learned representations: concatenation layers (DNN-F2; Maimaitijiang et al., 2020), dual branches for spectra and physiology (Yu et al., 2025) and cross-attention (Deng et al., 2024; Lu et al., 2025). '
      '**Decision-level fusion** combines the outputs of separate models by voting or Bayesian rules (Feng et al., 2020; Lu et al., 2025; Patil and Kumar, 2022). Surveys of multimodal alignment and fusion (Li and Tang, 2024), of computer vision, IoT and fusion for crop disease (Ouhami et al., 2021) and of multi-mode plant stress analytics (Zandi et al., 2025) agree that fusion helps most when sources are complementary and well co-registered, and that adding sensors does not always help: two sensors can beat three (Mahlein et al., 2019).')
    tab('fusion', rows=[['Level', 'What is combined', 'Typical methods', 'Advantages', 'Risks', 'Examples'],
                        ['Data (pixel)', 'raw images or spectra', 'pan-sharpening, HS–MS fusion, spatiotemporal fusion', 'keeps all information; fills spatial or temporal gaps', 'needs precise co-registration and radiometric match', 'Zhao et al. (2018); Zeng et al. (2017); Xiao et al. (2023)'],
                        ['Feature', 'features from each source', 'concatenation + selection, PCA', 'simple; works with classical ML', 'high dimensionality; redundancy', 'Feng et al. (2021); Mustafa et al. (2023); Fei et al. (2023)'],
                        ['Intermediate (model)', 'learned representations', 'modality branches, concatenation layer, cross-attention', 'learns cross-modal relations', 'needs more data; less interpretable', 'Maimaitijiang et al. (2020); Deng et al. (2024); Yu et al. (2025)'],
                        ['Decision', 'model outputs', 'majority voting, weighting, Bayesian fusion', 'robust to a missing sensor; modular', 'ignores interactions between sources', 'Feng et al. (2020); Patil and Kumar (2022); Lu et al. (2025)']],
        caption='Data fusion levels for multimodal disease sensing.', widths=[1200, 1300, 1700, 1600, 1500, 1770], size=16)
    h2('6.4 Validation practice')
    p('Validation design decides whether reported accuracies transfer. Random cross-validation over spatio-temporal data gave R² 0.90 and 0.92, but leave-location-out validation only 0.24 and 0.49 (Meyer et al., 2018); data with temporal, spatial or group structure must be split by blocks (Roberts et al., 2017). For disease sensing this means splitting by plot, field, date or season – never by leaf or pixel from the same plot – and tuning and feature selection inside the training folds only (Chen et al., 2023). '
      'Independent seasons are the strongest test (Selvaprakash et al., 2026; Liu et al., 2026a). Metrics should match the task: balanced accuracy, macro-F1 and AUC for imbalanced detection, quadratic weighted kappa and within-one-class accuracy for ordinal grades (Cross et al., 2024), and R², RMSE and residual prediction deviation for disease-index regression. '
      'When sensor features are compared with simple baselines, the baseline (for example calendar, crop and weather variables) should be fitted on the same folds, analogous to adjusting for the baseline in controlled trials (Vickers and Altman, 2001), so that the added value of sensing is measured rather than assumed (Zhang et al., 2014a).')
    h2('6.5 Explainability')
    p('Model explanations link AI outputs to physiology: random-forest importance identified sensitive Sentinel-2 bands (Zheng et al., 2018), backward selection showed the importance of red-region bands for Fusarium head blight (Liu et al., 2020), attention maps made plant disease classification interpretable (Dai et al., 2024), and trait retrieval tied stripe rust severity to pigments, leaf area and canopy temperature (Ren et al., 2026). For white rust, explanations should be checked against the expected signals of Section 4 – red edge, NIR structure, SWIR water and pustule brightness.')

    # ------------------------------------------------------------ 7
    h1('7. Comparative synthesis of approaches', newpage=False)
    p('{T:compare} compares the main sensing tasks. Three patterns stand out. First, binary detection is mature at every scale (typically 80–98% accuracy), whereas exact severity grading remains difficult because neighbouring grades overlap spectrally (Cross et al., 2024; Mandal et al., 2023); regression of a continuous disease index or evaluation within one grade is a better target. '
      'Second, pre-symptomatic detection has been demonstrated only at leaf or plant scale under controlled inoculation (Zhu et al., 2017; Veys et al., 2019; Gold et al., 2020; Terentev et al., 2023), and infection status of asymptomatic samples is often not confirmed (Zhang et al., 2024). '
      'Third, fusion gains are consistent but usually moderate – for example 5.8 percentage points over reflectance alone (Moshou et al., 2005), 4–13 points over single modalities (Patil and Kumar, 2022) and 9 points when remote sensing was added to weather (Zhang et al., 2014a), with three image modalities better than one or two (Deng et al., 2024) – and are largest when the sources measure different processes (reflectance, temperature, texture, weather).')
    tab('compare', rows=[['Task', 'Most suitable data', 'Typical methods', 'Reported performance (other pathosystems)', 'Status for white rust of mustard'],
                         ['Detection (healthy vs diseased)', 'leaf spectra; UAV MS/HS; RGB images', 'indices, SVM, RF, CNN, YOLO', '80–98% (e.g. Su et al., 2018; Zhang et al., 2022)', 'RGB detector (Sachan et al., 2026); leaf spectra preliminary (Box 1)'],
                         ['Pre-symptomatic detection', 'leaf HS, fluorescence, thermal under inoculation', 'derivatives, CR, wavelets, SVM, time series', '2–13 dai; 80–100% (Zhu et al., 2017; Veys et al., 2019; Terentev et al., 2023)', 'not studied; window 4–13 days (Section 3.2)'],
                         ['Severity grading (ordinal)', 'leaf HS; UAV HS + texture', 'ordinal classifiers, RF, CNN', 'exact 45–52%; within one 79–96% (Cross et al., 2024)', 'not studied'],
                         ['Disease-index regression', 'UAV MS/HS + thermal + texture', 'PLSR, RF, SVR, fusion networks', 'R² 0.63–0.87 (Ren et al., 2026; Deng et al., 2024; Feng et al., 2021)', 'not studied'],
                         ['Mapping and upscaling', 'UAV + Sentinel-2 / PlanetScope / LISS-IV', 'index transfer, spatiotemporal fusion, GPR', 'OA 84–89% (Zheng et al., 2018; Ruan et al., 2022)', 'mustard mapping only (Gumma et al., 2020; Neetu and Ray, 2019)'],
                         ['Forecasting and risk', 'weather + satellite indices + phenology', 'logistic regression, RF, ANN, deep time series', 'OA 69% → 78% with RS (Zhang et al., 2014a); ANN best (Singh et al., 2024)', 'weather models exist (Chattopadhyay et al., 2011; Singh et al., 2024)']],
        caption='Comparison of sensing tasks, methods and readiness for white rust of mustard.', widths=[1550, 1750, 1650, 2200, 1920], size=16)

    # ------------------------------------------------------------ 8
    h1('8. Research gaps and roadmap', newpage=False)
    p('The review identifies eight gaps ({T:gaps}). The central one is that no peer-reviewed hyperspectral, UAV or satellite study of white rust on mustard was found; the nearest evidence concerns other mustard and oilseed rape diseases (Bhattacharya and Chattopadhyay, 2013; Shukla et al., 2023; Kong et al., 2018; Cao et al., 2018). '
      'A recommended workflow ({F:workflow}) links the scales: (1) controlled inoculation with confirmed infection and daily leaf spectra, thermal and fluorescence measurements within the 4–13-day window; (2) disease-specific leaf indices and continuum-removal features tested across varieties and seasons; (3) multimodal UAV flights (hyperspectral or multispectral, thermal, RGB) over protected and inoculated plots, with flower masking at the staghead stage; (4) transfer of indices and models from leaf to UAV with scale-specific re-selection; and (5) Sentinel-2 (and PlanetScope for small fields) risk maps within a mustard mask, combined with weather-based forecasts, validated by plot, location and season.')
    myfig('workflow', 'f7_workflow.png', 'Recommended leaf → UAV → satellite workflow for AI-based multimodal sensing of white rust, derived from the reviewed approaches.', 640)
    tab('gaps', rows=[['Gap', 'Evidence', 'Recommended research'],
                      ['No spectral, UAV or satellite study of white rust', 'only RGB detection (Sachan et al., 2026); Alternaria spectra (Shukla et al., 2023)', 'leaf-to-UAV hyperspectral, thermal and fluorescence studies of white rust'],
                      ['Pre-symptomatic window untested', 'incubation 4–13 days (Pandey et al., 2013; Mishra et al., 2009)', 'daily measurements after inoculation with molecular confirmation'],
                      ['Pustule versus chlorosis signal unknown', 'white pustules on lower leaf surface (Chatterjee et al., 2022)', 'measure both leaf surfaces; image pustule area'],
                      ['Stagheads not sensed', 'systemic infection of inflorescence (Chatterjee et al., 2022)', 'inflorescence imaging with flower masking'],
                      ['Labels coarse and subjective', 'visual keys (Conn et al., 1990; Bisht et al., 2018)', 'image-based pustule area; repeated scoring; ordinal metrics'],
                      ['Scale transfer weak', 'ground features fail on UAV (Bohnenkamp et al., 2019)', 'scale-specific selection; UAV as bridge (Revill et al., 2020)'],
                      ['Small fields for satellites', 'Planet helps fields < 600 m² (Rao et al., 2021)', 'PlanetScope + Sentinel-2 fusion; mustard masks'],
                      ['Validation optimistic', 'random vs grouped CV (Meyer et al., 2018)', 'plot-, location- and season-blocked validation; baselines']],
        caption='Research gaps and recommended research for white rust of mustard.', widths=[2300, 3300, 3470], size=17)

    # ------------------------------------------------------------ 9
    h1('9. Conclusions', newpage=False)
    p('White rust of Indian mustard combines local pustules, chlorosis and systemic stagheads under cool, humid weather, giving sensors several targets: pigment and red-edge changes, NIR structural loss, SWIR water changes, pustule brightness, canopy temperature and fluorescence decline. '
      'Studies of comparable diseases show that leaf hyperspectral data detect infection before symptoms, that fusing spectral, thermal and texture features estimates disease indices with validation R² of about 0.86 in proximal and 0.80 in UAV studies, and that satellite red-edge indices combined with phenology and weather map and forecast rust diseases at 84–89% accuracy. Classical machine learning remains strong for small datasets, attention-based networks lead multimodal fusion, and grouped validation is essential. '
      'For white rust itself, sensing evidence is limited to RGB deep learning and to related mustard diseases. The roadmap proposed here – disease-specific leaf features, multimodal UAV transfer and weather-aware Sentinel-2 risk maps, validated across plots and seasons – offers a practical route to operational white rust surveillance in India.')

    # ------------------------------------------------------------ end matter
    h1('Declarations', newpage=False)
    p('**CRediT authorship contribution statement.** Animesh Panda: Conceptualization, Investigation, Data curation, Writing – original draft, Writing – review and editing. [Supervisor and co-authors to be added.]',
      '**Funding.** [To be completed by the author.]',
      '**Declaration of competing interest.** The author declares no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper. [To be confirmed.]',
      '**Data availability.** No new data were generated for the review; Box 1 and {F:spectra} summarise unpublished preliminary data of the author, available on reasonable request. [To be confirmed.]',
      '**Declaration of generative AI and AI-assisted technologies in the writing process.** [To be completed by the author according to the target journal\'s policy.]',
      '**Acknowledgements.** [To be completed by the author.]',
      '**Copyright of reproduced figures.** Figures reproduced from published papers are used under the open-access licences stated in their captions; the authors of those papers retain copyright.')
    h2('Abbreviations')
    tab('abbr', rows=[['Abbreviation', 'Meaning', 'Abbreviation', 'Meaning'],
                      ['AI', 'artificial intelligence', 'NDVI', 'normalised difference vegetation index'],
                      ['ANN', 'artificial neural network', 'NDRE', 'normalised difference red-edge index'],
                      ['ASD', 'Analytical Spectral Devices spectroradiometer', 'NIR', 'near infrared'],
                      ['AUC', 'area under the ROC curve', 'OA', 'overall accuracy'],
                      ['CNN', 'convolutional neural network', 'PLSR', 'partial least squares regression'],
                      ['CR', 'continuum removal', 'QDA', 'quadratic discriminant analysis'],
                      ['dai', 'days after inoculation', 'RF', 'random forest'],
                      ['DAS', 'days after sowing', 'RGB', 'red–green–blue (colour) imagery'],
                      ['DI', 'disease index', 'RH', 'relative humidity'],
                      ['DWSI', 'disease–water stress index', 'SFFS', 'sequential floating forward selection'],
                      ['GLCM', 'grey-level co-occurrence matrix', 'SVM / SVR', 'support vector machine / regression'],
                      ['GPR', 'Gaussian process regression', 'SWIR', 'shortwave infrared'],
                      ['HS / MS', 'hyperspectral / multispectral', 'Tc − Ta', 'canopy minus air temperature'],
                      ['JM', 'Jeffries–Matusita distance', 'UAV', 'unmanned aerial vehicle'],
                      ['LST', 'land-surface temperature', 'VNIR', 'visible and near infrared'],
                      ['ML', 'machine learning', 'YOLO', 'You Only Look Once (detector)']],
        caption='Abbreviations used in the text.', widths=[1300, 3235, 1300, 3235], size=17)
