from c_lib import *


def add():
    h1('12. Part N – Glasshouse pot study: plant-level analysis (RGB, multispectral, thermal and hyperspectral images and ASD leaf spectra)')
    p('Part N repeats the three objectives at plant level in pots in the glasshouse of the Division of Plant Pathology, IARI. The main need of the pot experiment is that moisture can be maintained so that white rust is induced; the controlled conditions also let the sensor responses be checked without field variation. '
      'The 12 treatments of the field are grown with one plant per pot: 36 inoculated pots (R1–R3) and 12 healthy pots in a separate isolation compartment. After droplet inoculation the plants are covered with polythene for 3 days at RH 80–90% and about 19 °C. On 10 dates (DAI −1, 2, 5, 8 and then every 7 days, the same intervals as the UAV flights) every plant is imaged from above with the RGB, multispectral (MX), thermal and hyperspectral cameras at a fixed height above the canopy, its leaves are graded, and three graded leaves are measured with the ASD spectroradiometer. '
      'The plant is masked in every image and each feature is averaged over the crop pixels of the plant – the plant is the sample of the image analysis (plant level), and each ASD leaf is a sample of the leaf-level analysis. The steps follow the field and UAV chapters and refer to them where the method is the same; the split is by pot.')
    myfig('potchain', 'g18_pot_chain.png', 'Steps of Part N (glasshouse pot study, plant level).')
    P = 'N Pot study'

    # ---------------------------------------------------------------- data collection
    h2('N-I. Data collection in the glasshouse')
    step('N1', 'Pots, treatments, plants and layout', part=P,
         what='The 12 treatments (4 sowing dates × 3 varieties) are grown in pots: 3 inoculated pots per treatment (R1–R3, 36 pots) in the inoculated compartment and one healthy pot per treatment (12 pots) in a separate isolation compartment – 48 pots with one plant each. The plant is the sample unit of the image analysis (plant-level analysis).',
         why='The same treatments as the field let the plant and field results be compared (Step N17); the healthy pots give the healthy reference of every treatment and date; one plant per pot makes each image, disease index and physiology sample belong to one plant.',
         do=['Sow D1–D4 at 10-day intervals – D1 15 November, D2 25 November, D3 5 December and D4 15 December 2026 – with V1 PM 26, V2 Pusa Vijay and V3 PM 37, in pots of the same size and soil mix; inoculation on 4 January 2027 then falls at 50, 40, 30 and 20 days after sowing (DAS) for D1–D4.',
             'Sow 4–5 seeds per pot and thin to one plant about 2 weeks after sowing.',
             'Number the pots 1–48 and label each with its code DxVy (D = sowing date, V = variety) and number; place them as in the layout figure: healthy pots 1–12 in the isolation compartment; inoculated pots 13–24 (R3), 25–36 (R2) and 37–48 (R1) in the inoculated compartment.',
             'Give all pots the same irrigation and fertiliser; do not spray any fungicide on any pot.'],
         settings=['48 pots × 1 plant; 36 inoculated + 12 healthy; fixed positions of the layout figure.'],
         check=['48 labelled pots with one plant each.', 'Pot plan (number, code, replication, compartment) written down.'],
         out='Pot plan → N2–N17.',
         alt='Without fungicide the inoculated and healthy pots differ only by the inoculum (in the field the healthy plots need fungicide because of natural infection, Step A1.2). If a healthy plant shows pustules, it is not used in the healthy group (Step N5).',
         q='Why one plant per pot and a separate compartment for healthy pots? → One plant per pot makes the image, the grades and the physiology of a sample belong to one plant (plant-level analysis), as one plant per pot was measured by Baranowski et al. (2015); the separate compartment keeps spores away from the healthy pots, as inoculated and uninoculated plants were kept apart by Mishra et al. (2009) and Veys et al. (2019).',
         papers=[('Mishra et al. (2009)', 'White rust of Indian mustard: potted seedlings of six ~~Brassica juncea~~ genotypes inoculated with ~~Albugo candida~~, with uninoculated control plants.', 'Inoculated and uninoculated potted plants of the same host and pathogen.'),
                 ('Veys et al. (2019)', 'Light leaf spot of oilseed rape: 18 inoculated and 5 mock-inoculated plants grown in pots and imaged from 3 to 31 days after inoculation.', 'Inoculated and healthy pots imaged over time.'),
                 ('Baranowski et al. (2015)', 'Oilseed rape grown in 7 × 7 cm pots (four replicates of 14 pots, one plant per pot) and inoculated with ~~Alternaria~~ species; control plants kept for comparison.', 'One plant per pot of a ~~Brassica~~ crop for sensor measurements.')])
    myfig('potlayout', 'g19_pot_layout.png', 'Layout of the 48 pots in the glasshouse (user\'s design): healthy pots 1–12 in the isolation compartment; inoculated pots 13–24 (R3), 25–36 (R2) and 37–48 (R1). Pot code DxVy = sowing date x, variety y; the number is the pot ID.')
    rows = [['Sowing date', 'Date', 'Age at inoculation (4 Jan 2027)', 'Healthy pot (isolation)', 'R3 pot', 'R2 pot', 'R1 pot'],
            ['D1', '15 Nov 2026', '50 DAS', 'D1V1 7, D1V2 5, D1V3 3', 'D1V1 24, D1V2 13, D1V3 23', 'D1V1 34, D1V2 30, D1V3 25', 'D1V1 41, D1V2 42, D1V3 38'],
            ['D2', '25 Nov 2026', '40 DAS', 'D2V1 9, D2V2 2, D2V3 8', 'D2V1 22, D2V2 19, D2V3 16', 'D2V1 31, D2V2 35, D2V3 27', 'D2V1 43, D2V2 39, D2V3 40'],
            ['D3', '5 Dec 2026', '30 DAS', 'D3V1 4, D3V2 11, D3V3 10', 'D3V1 15, D3V2 17, D3V3 21', 'D3V1 36, D3V2 32, D3V3 29', 'D3V1 37, D3V2 44, D3V3 48'],
            ['D4', '15 Dec 2026', '20 DAS', 'D4V1 12, D4V2 1, D4V3 6', 'D4V1 14, D4V2 18, D4V3 20', 'D4V1 28, D4V2 26, D4V3 33', 'D4V1 47, D4V2 45, D4V3 46']]
    tab('potplan', rows=rows, caption='Sowing dates, crop age at inoculation and pot numbers of every treatment (V1 PM 26, V2 Pusa Vijay, V3 PM 37).', widths=[900, 1200, 1300, 1600, 1550, 1550, 1500], size=14)

    step('N2', 'Droplet inoculation and high humidity under a polythene cover', part=P,
         what='On 4 January 2027 the leaves of the 36 inoculated plants receive 10-µL droplets of the zoosporangial suspension (1.5 × 10^{5} zoosporangia mL^{−1}) on the upper (adaxial) surface; the healthy plants receive droplets of sterile water in their own compartment. The plants are covered with polythene for 3 days at RH 80–90% and about 19 °C.',
         why='~~A. candida~~ needs free water and high humidity to infect; maintaining this moisture is the reason for the pot experiment. Droplets of a known volume and concentration give a known dose on every leaf (Mishra et al., 2009), and the healthy plants receive the same treatment with water.',
         do=['Prepare the suspension as in Step A1.1 (Delhi isolate, 1.5 × 10^{5} zoosporangia mL^{−1}, haemocytometer count; kept cool for 4 h for zoospore release; Pandey et al., 2013).',
             'In the late afternoon place 10-µL droplets on the adaxial surface of every fully expanded leaf of each inoculated plant, spread over the lamina (the same number of droplets on every leaf; record it); give the healthy plants water droplets in the isolation compartment.',
             'Cover the plants of each compartment with transparent polythene on a frame (the sheet must not touch the leaves) for 3 days; keep RH 80–90% and about 19 °C.',
             'After the cover is removed, keep both compartments humid (RH 80–90%) and record temperature and RH with a logger every 30 min.',
             'Write down the inoculation time, suspension count, droplets per leaf, temperature and RH.'],
         settings=['10-µL droplets of 1.5 × 10^{5} zoosporangia mL^{−1} on the adaxial surface; polythene cover for 3 days; RH 80–90%, about 19 °C; logger every 30 min.'],
         check=['Suspension count and zoospore release recorded.', 'Logger shows RH 80–90% under the cover in both compartments.', 'Pustules on the inoculated plants by 12–19 DAI (if not, re-inoculate as in Step A1.1).'],
         out='Inoculated and healthy plants → N3–N5.',
         alt='If pustules appear on fewer than half of the inoculated plants by 19 DAI, the inoculation is repeated and the DAI counted from the new date (as Step A1.1). Spraying the whole plant to run-off (as in the field) is the alternative; droplets are used because they give a known dose on every leaf.',
         q='Why droplets and a polythene cover for 3 days? → Mishra et al. (2009) inoculated potted ~~Brassica juncea~~ with 10-µL droplets of a zoosporangial suspension and kept the plants at 80–90% RH and 19 °C for 3 days; Dev et al. (2019) kept inoculated plants above 90% RH for 72 h.',
         papers=[('Mishra et al. (2009)', 'White rust of Indian mustard: potted plants inoculated with 10-µL droplets of a zoosporangial suspension (1.44 × 10^{5} mL^{−1}) and kept in a humid chamber at 80–90% RH and 19 °C for 3 days; incubation period 10–13 days.', 'Same droplet inoculation, humidity and temperature.'),
                 ('Dev et al. (2019)', 'After inoculation the plants were kept in a propagator box in the dark for 72 h at > 90% RH and 18 ± 2 °C, then at > 80% RH; disease appeared 10–15 days after inoculation.', 'High humidity for 72 h; symptoms expected about 10–15 DAI.'),
                 ('Baranowski et al. (2015)', 'Oilseed rape: relative humidity raised to 85% for 72 h by covering the plants with plastic hoods after inoculation.', 'A plastic cover for 72 h.'),
                 ('Pandey et al. (2013)', 'Zoosporangial suspension kept cool so that zoospores are released before inoculation; incubation period 4–9 days and latent period 9–12 days.', 'Same suspension preparation as the field.')])

    step('N3', 'Data-collection dates and the order of work on each date', part=P,
         what='The plants are measured on 10 dates: the day before inoculation (baseline), three pre-symptomatic dates (2, 5, 8 DAI) and six post-symptomatic dates at the same 7-day interval as the UAV flights (12, 19, 26, 33, 40 and 47 DAI). On each date the work is done in the same order.',
         why='The same intervals as the field make the plant and canopy results comparable date by date; a fixed order keeps the measurements comparable: images first (leaves undisturbed), then ASD, then grading (leaves are turned over), then destructive samples.',
         do=['Check that the leaves are dry before imaging (no droplets or dew).',
             '09:00–10:45 h (physiology dates only): gas exchange with the IRGA on leaf L3 (Step N7).',
             '11:00–13:00 h: RGB, MX, thermal and hyperspectral images of every plant in the same pot order (Step N4).',
             'ASD readings of the three graded leaves L3, L5 and LL (Step N6).',
             'Grading of all green leaves on both surfaces (Step N5).',
             'Physiology dates only: leaf sample for the laboratory (Step N7).'],
         check=['All 48 plants measured on the date, in the fixed order.', 'Date sheet: start and end time, sky, air temperature and RH.'],
         out='Date schedule → N4–N7.',
         papers=[('Mahlein et al. (2019)', 'Fusarium head blight under controlled conditions: thermal, fluorescence and hyperspectral measurements made one after another on the same day; thermal imaging in the greenhouse from 8:00 to 9:30 am.', 'All sensors on the same day, at a fixed time and in a fixed order.'),
                 ('Veys et al. (2019)', 'Plants scanned at 3, 6, 9, 12, 15, 18, 21, 24, 27 and 31 days after inoculation.', 'Repeated measurements every few days from inoculation.')])
    PD = [('3 Jan 2027', '−1'), ('4 Jan 2027', '0'), ('6 Jan', '2'), ('9 Jan', '5'), ('12 Jan', '8'), ('16 Jan', '12'), ('23 Jan', '19'), ('30 Jan', '26'), ('6 Feb', '33'), ('13 Feb', '40'), ('20 Feb', '47')]
    PHY = {'8', '19', '33', '47'}
    r1 = [['Date (DAI)', 'Inoculation', 'RGB (digital camera)', 'Multispectral', 'Thermal', 'Hyperspectral image', 'ASD spectro-radiometer', 'IRGA', 'Visual disease severity']]
    r2 = [['Date (DAI)', 'RWC', 'MSI', 'Chl a, b, carotenoid', 'Anthocyanin', 'Protein']]
    for d, dai in PD:
        lab = '%s (%s)' % (d, dai)
        if dai == '0':
            r1.append([lab, '✓ (droplets)'] + [''] * 7); r2.append([lab] + [''] * 5); continue
        ph = '✓' if dai in PHY else ''
        r1.append([lab, '', '✓', '✓', '✓', '✓', '✓', ph, '✓']); r2.append([lab, ph, ph, ph, ph, ph])
    tab('tl_glass', rows=r1, caption='Timeline of data collection (glasshouse). Stage: −1 baseline; 2, 5, 8 DAI pre-symptomatic; 12–47 DAI post-symptomatic. Physiology dates = 8, 19, 33 and 47 DAI.', widths=[1500, 1000, 1100, 1100, 900, 1100, 1100, 800, 1000], size=13)
    tab('tl_glass_bio', rows=r2, caption='Timeline of data collection (glasshouse): biophysico-chemical parameters (every plant, Step N7).', widths=[2400, 1300, 1300, 1700, 1500, 1400], size=14)

    step('N4', 'Imaging each plant from above (RGB, MX, thermal and hyperspectral cameras)', part=P,
         what='Each plant is imaged from directly above with the RGB, MicaSense RedEdge-MX and FLIR thermal cameras mounted together on a stand, and scanned with the Headwall Nano-Hyperspec line scanner (400–1000 nm) moved along the boom, with the lenses 1.0 m above the top of the canopy on every date.',
         why='A fixed distance keeps the pixel size the same on all dates, so texture and other features stay comparable (texture depends on pixel size; Yue et al., 2019). A fixed black background and reference targets in every image make the images comparable between pots and dates.',
         do=['Lay a black matte cotton cloth on the floor of the imaging spot (same cloth on every date) and put the pot in the middle.',
             'Put the MX reflectance panel, a grey card and four aluminium-foil markers (corners of a fixed square around the pot) on the cloth, inside the camera view.',
             'Raise the boom so that the lenses are 1.0 m above the highest leaf (measure with a ruler); point the cameras straight down over the pot centre. Pixel size is then about 0.3 mm (RGB), 0.7 mm (MX) and 1.3 mm (thermal).',
             'Switch the thermal camera on 15 min before the first image; set emissivity 0.98.',
             'Take one image with each camera; RGB with fixed exposure and white balance on all dates.', 'Hyperspectral: move the line scanner along the boom over the pot at a constant speed (one scan per plant) with the reflectance panel inside the scan; record a dark scan (lens covered) at the start of the session and after every 12 pots.',
             'Image the panel alone at the start, after every 12 pots and at the end; record air temperature and RH at canopy height at the same times.',
             'File names: pot, date, camera.'],
         settings=['Height 1.0 m above the canopy top; nadir view; black cloth background; panel, grey card and 4 markers in view; 11:00–13:00 h; emissivity 0.98; hyperspectral line scan with panel and dark scan.'],
         check=['Four images (RGB, MX, thermal, hyperspectral) per plant and date, sharp and with all markers visible.', 'Panel images at start, middle and end.', 'Height written down for every date.'],
         out='Raw pot images → N8.',
         alt='If light changes quickly under the net (passing clouds), image the panel more often; the thermal images are normalised with the air temperature and with the healthy pots of the same date (Step N11).',
         q='Why a black background? → The background material changes the measured reflectance; a black background gave the most consistent results (Zhang et al., 2024), and it also separates easily from the plants in the crop mask (Step N10).',
         papers=[('Veys et al. (2019)', 'Whole oilseed rape plants imaged from above with a multispectral imaging system; infection detected 12 days after inoculation, 13 days before visible symptoms.', 'Whole pot imaged from above.'),
                 ('Baranowski et al. (2015)', 'Thermal camera held perpendicular to the leaves (0.6 m and 1.5 m); emissivity of the leaves 0.98; measurements at 21 °C and 70% RH.', 'Fixed distance, perpendicular view, emissivity 0.98, air conditions recorded.'),
                 ('Zhang et al. (2024)', 'Tomato leaves imaged on different background materials: in the visible–near-infrared range the white and black backgrounds gave different reflectance; a black background is recommended for consistent results.', 'Same black background in every image.'),
                 ('Yue et al. (2019)', 'UAV RGB textures depend on the ground resolution (1–30 cm) and on canopy cover.', 'Fixed distance so that pixel size and texture stay the same.'),
                 ('Leinonen and Jones (2004)', 'Visible and thermal images registered with ground control points before the leaf area of the visible image was used on the thermal image.', 'Four markers in every image as control points (Step N9).'),
                 ('Mahlein et al. (2019)', 'Fusarium head blight under controlled conditions: hyperspectral images of inoculated and non-inoculated wheat ears recorded together with thermal and chlorophyll-fluorescence images on the days after inoculation.', 'Hyperspectral images of inoculated and healthy plants beside thermal images.')])
    myfig('potsetup', 'g16_pot_setup.png', 'How the pot study is set up (schematic): (a) polythene tent after inoculation; (b) imaging stand with the three cameras 1.0 m above the canopy; (c) top view of one image with markers and panel.')

    step('N5', 'Leaf grading, plant disease index and labels', part=P,
         what='After the images and ASD readings, every green leaf of the plant is graded on the 0–9 scale (both surfaces); the plant DI and the labels of the three tasks and of the pre-symptomatic groups are set.',
         why='The plant DI is the reference of every plant model, computed with the same scale and formula as the field (Step A3), so that plant and field are comparable.',
         do=['Grade every green leaf on the 0–9 scale with the limits of Step A3 (0, 1–5, 6–10, 11–25, 26–50, > 50% leaf area; area diagrams of Conn et al., 1990); look at both surfaces with a 10× hand lens (blisters can appear first on the lower surface; Chou et al., 2000).',
             'Plant DI = Σ(x × f) / (9 × Σf) × 100 over all graded leaves of the plant; record the number of leaves.',
             'Post-symptomatic dates (12–47 DAI): Task A = DI = 0 or > 0; Task B = DI class (limits of Step A3; merge classes with < 5% of samples); Task C = DI (%).',
             'Pre-symptomatic dates (2, 5, 8 DAI): healthy = healthy (non-inoculated) plant without pustules on any date; later-infected = inoculated plant without pustules on 2–8 DAI and with first pustules on a later date. All other plants are not used (as Step A5).'],
         check=['All green leaves graded per plant and date.', 'Every plant-date has its labels; class counts tabulated.'],
         out='Plant DI and labels → N11–N16.',
         papers=[('Mishra et al. (2009)', 'White rust of Indian mustard: DI = sum of all numerical ratings × 100 / (maximum grade × number of leaves examined).', 'Same DI formula.'),
                 ('Conn et al. (1990)', 'Disease assessment key with area diagrams of 1, 5, 10, 20, 30 and 50% of the leaf area with lesions; usable for white rust.', 'Same grading key as the field.'),
                 ('Chou et al. (2000)', '~~Albugo candida~~ on ~~Arabidopsis~~: blisters visible on the lower surface 8 days after inoculation while the upper surface showed no symptoms.', 'Both surfaces graded.'),
                 ('Tian et al. (2021)', 'Rice leaf blast: leaves that eventually showed stable lesions were labelled infected at the asymptomatic stage; leaves clean on all days were healthy.', 'Pre-symptomatic labels from later symptoms.'),
                 ('Lv et al. (2023)', 'Southern corn leaf blight: inoculated leaves were infected samples if they finally showed stable lesions; control leaves clean on all days were healthy.', 'Same labelling rule.')])

    step('N6', 'ASD leaf spectra of each plant (leaf level)', part=P,
         what='The three leaves L3, L5 and LL of each plant, graded in Step N5, are measured with the ASD FieldSpec and its contact probe (2 readings per leaf, averaged per leaf); each leaf is one sample of the leaf-level analysis of the glasshouse, with its own grade.',
         why='The contact probe has its own light source, so the readings do not depend on the light in the glasshouse; leaf spectra of graded leaves link the glasshouse to the leaf-level analysis of the field (Part L), while the hyperspectral image gives the plant-level spectrum.',
         do=['Same instrument settings and white-reference routine as the field (Step A4).',
             'Two readings per leaf at fixed positions – the middle of the leaf on each side of the midrib – not aimed at pustules; leaf spectrum = mean of the 2 readings.',
             'Pre-process as in Part L (Steps L1–L4: splice correction, Savitzky–Golay 11/2, 400–2400 nm, indices and continuum removal), with the single z-score of L4 computed on the leaves of the training pots.',
             'Leaf table: pot, leaf position, date, grade, spectrum; analysed as Part L (L5–L7) with the pot split of Step N12.'],
         check=['6 readings per plant and date; no saturated or noisy readings (Step L1 checks).'],
         out='Glasshouse leaf spectra → leaf-level analysis (as Part L) and comparison with the field leaves (N17).',
         alt='An ASD bare-fibre reading from above the plant would depend on the light in the glasshouse; the plant-level spectrum comes from the hyperspectral image instead.',
         q='Why ASD leaf readings if the plant is imaged by a hyperspectral camera? → The image gives the plant-level spectrum; the contact probe gives stable leaf-level spectra of the graded leaves, comparable with the field leaves (Part L), as leaf spectra of graded leaves were used for mustard and other diseases (Shukla et al., 2023; Chen et al., 2023).',
         papers=[('Shukla et al. (2023)', 'Alternaria blight of mustard: ASD FieldSpec 4 leaf spectra of severity grades 0–4; noisy regions removed and Savitzky–Golay smoothing.', 'ASD leaf spectra of graded mustard leaves.'),
                 ('Chen et al. (2023)', 'Tobacco viruses: ASD FieldSpec 4 leaf spectra of graded leaves; Savitzky–Golay smoothing with a 5-point window and second-order polynomial.', 'ASD leaf spectra related to leaf grades.'),
                 ('Gold et al. (2020)', 'Potato late and early blight: contact leaf spectra separated infected from healthy plants with more than 80% accuracy two to four days before visible symptoms.', 'Contact leaf spectra for pre-symptomatic detection.')])

    step('N7', 'Biophysical and biochemical parameters', part=P,
         what='On 8, 19, 33 and 47 DAI the parameters of the glasshouse timeline (pigments, anthocyanin, protein, relative water content, membrane stability and gas exchange with the IRGA – 10 parameters) are measured on every plant.',
         why='They show what the disease does to the plant and are the targets of the estimation models (Step N16).',
         do=['09:00–10:45 h, before imaging: gas exchange on leaf L3 (LI-6400, Step A7 settings).',
             'After grading: pick the 4th leaf from the top (not an ASD leaf; graded before it is removed), keep it cool and process it the same day.',
             'Methods as in the table of Step A7.'],
         check=['48 samples per parameter and date; codes join to pot and date.'],
         out='Parameter table → N13, N16.',
         alt='Removing one leaf per plant on 4 dates changes the canopy a little; it is the same for all plants and is done after imaging.',
         papers=[('Mishra et al. (2009)', 'White rust of Indian mustard: protein, total phenols and sugars of inoculated leaves of six genotypes related to the disease index.', 'Biochemical parameters of infected and healthy plants of the same host and pathogen.'),
                 ('Maimaitijiang et al. (2017)', 'Soybean: biochemical (chlorophyll content, nitrogen concentration) and biophysical parameters (leaf area index, fresh and dry biomass) estimated from fused RGB, multispectral and thermal data.', 'Parameters measured as targets for sensor-based estimation.'),
                 ('Yu et al. (2025)', 'Rice sheath blight: ASD spectra measured with gas exchange (LI-6800) and chlorophyll fluorescence during infection.', 'Gas exchange on the same plants as the spectra.')])

    # ---------------------------------------------------------------- processing
    h2('N-II. Image processing and pot features')
    step('N8', 'Calibration of the images', part=P,
         what='MX and hyperspectral digital numbers are converted to reflectance with the panel, RGB colours are corrected with the grey card, and thermal images are converted to temperature.',
         why='Only calibrated values can be compared between pots, dates and the field.',
         do=['MX: empirical line with the panel image taken closest in time (start, middle or end of the session); the downwelling light sensor is not used under the net.',
             'RGB: scale the three channels so that the grey card is neutral grey; colour indices are ratios (Step C4).',
             'Thermal: radiometric image → temperature with emissivity 0.98, the air temperature and RH of the session and a distance of 1.0 m.', 'Hyperspectral: reflectance = (raw − dark) / (panel − dark) × certified panel reflectance, band by band; Savitzky–Golay smoothing (5, 2) as Step B4.'],
         check=['Panel reflectance within ± 0.02 of its certified value.', 'Leaf temperatures within air temperature ± 15 °C.'],
         out='Calibrated images → N9.',
         papers=[('Aasen et al. (2018)', 'Review of UAV spectral sensing: radiometric calibration with reference panels and quality checks.', 'Panel-based reflectance calibration.'),
                 ('Liu et al. (2024)', 'Wheat powdery mildew: multispectral images converted to reflectance with an empirical method and three target cloths.', 'Empirical line with a reference target.'),
                 ('Baranowski et al. (2015)', 'Thermal images of oilseed rape leaves with an emissivity of 0.98, air temperature and RH recorded.', 'Emissivity 0.98 and air conditions in the temperature conversion.')])

    step('N9', 'Band alignment and co-registration of the four cameras', part=P,
         what='The five MX band images are aligned to each other, and the RGB, thermal and hyperspectral images are registered to the MX image with the four aluminium markers; each camera keeps its own pixel size.',
         why='The MX lenses are a few centimetres apart, which shifts the bands by many pixels at 1 m; the crop mask (Step N10) must fall on the same leaves in every camera.',
         do=['Align the MX bands to the 717-nm band (feature matching); residual < 1 pixel.',
             'Mark the centres of the 4 markers in the RGB, MX and thermal images (bright in RGB and MX, distinct in thermal because foil has a low emissivity).',
             'First-order polynomial warp of the RGB, thermal and hyperspectral images to the MX image with the 4 markers, nearest neighbour; each image keeps its own pixel size (as Step B6).'],
         check=['Marker residual < 1 MX pixel (0.7 mm) for every pot and date.'],
         out='Aligned images → N10.',
         papers=[('Leinonen and Jones (2004)', 'The visible image was warped onto the thermal image with ground control points, a first-order polynomial and nearest neighbour, before the classified leaf area was laid over the thermal image.', 'Markers as control points; first-order warp; nearest neighbour.'),
                 ('Aasen et al. (2018)', 'Images recorded by separate sensors need spatial co-registration.', 'All three cameras registered before the mask is shared.')])

    step('N10', 'Background removal: crop mask of each pot image', part=P,
         what='The crop (the plant) is separated from the black cloth, pot rim, soil, markers and panel with OSAVI from the calibrated MX image and an Otsu threshold; small holes inside the leaves are filled so that pustules and spots stay in the crop; the mask is laid over the RGB, thermal and hyperspectral images with a small inner buffer.',
         why='Soil, pot and background change reflectance and temperature independently of disease; only crop pixels are averaged (overall change of the pot). Pustules are white and have a low OSAVI, so without hole filling the threshold would remove part of the disease itself.',
         do=['OSAVI = 1.16 × (R_{840} − R_{668}) / (R_{840} + R_{668} + 0.16) for every MX pixel.',
             'Otsu threshold of the OSAVI histogram of each image → crop mask (OSAVI above the threshold).',
             'Remove specks smaller than 50 pixels; fill holes inside the mask up to 25 mm² (pustules of the Delhi isolate are 0.5–1.5 mm; Pandey et al., 2013), so that pustules and chlorotic spots enclosed by leaf tissue are kept while larger soil gaps stay out.',
             'From flowering, add yellow flower pixels inside the plant area (RGB hue 40–70°, high saturation) and check them on 5 images per date.',
             'Turn the mask into polygons and lay it over the RGB and thermal images with the inner-buffer rule of Step B10.1 (0.71 × camera pixel + registration error, at least one MX pixel): about 1 mm for RGB and 2 mm for thermal, so that mixed leaf–background pixels are left out.',
             'Check: overlay the mask on the RGB image of 5 pots per date; record the crop pixel count of every pot.'],
         settings=['OSAVI soil factor 0.16; Otsu per image; holes ≤ 25 mm² filled; specks < 50 pixels removed; inner buffer RGB 1 mm, thermal 2 mm.'],
         check=['Mask overlay correct on the checked pots (soil, pot rim and cloth excluded; pustules inside leaves kept).', 'Crop pixel count of every pot and date recorded.'],
         out='Crop masks of the four cameras → N11.',
         alt='An RGB-only mask (excess green with Otsu; Woebbecke et al., 1995; Otsu, 1979) is used only as a check, because it removes white pustules and yellow flowers more strongly.',
         q='How is the background removed, and are the pustules lost? → OSAVI from the MX image with an Otsu threshold separates the plants from the black cloth and soil, as Veys et al. (2019) removed the background of oilseed rape images; small holes inside the leaves (pustules, spots) are filled, so the disease stays in the averaged crop area.',
         papers=[('Veys et al. (2019)', 'Oilseed rape images: the background was removed with an OSAVI mask (soil factor 0.16, R800 and R670) corrected by an Otsu threshold.', 'Same OSAVI + Otsu background removal (MX bands 840 and 668 nm).'),
                 ('Zhang et al. (2019a)', 'Maize canopy temperature: canopy map from the RGB image by an Otsu threshold of the red–green ratio index; mixed canopy–soil pixels of the coarser thermal camera biased canopy temperature.', 'Mask from a finer image used on the thermal image; edge pixels left out by the buffer.'),
                 ('Baranowski et al. (2015)', 'Thermal images of oilseed rape: the areas of individual leaves were selected with a polygon tool and the temperatures of all pixels inside were used.', 'Leaf area as polygons on the thermal image; mean of the pixels inside.'),
                 ('Maimaitijiang et al. (2020)', 'A binary mask from a classification of the multispectral image excluded soil and weed pixels from all spectral, structure, thermal and texture features.', 'One crop mask for all cameras.'),
                 ('Pandey et al. (2013)', '~~A. candida~~ isolates: small pustules (0.5–1.5 mm) in the New Delhi and Hisar isolates.', 'Hole-filling size chosen to keep pustules inside the crop area.'),
                 ('Woebbecke et al. (1995)', 'Colour indices for separating plants from soil and residue; the excess green index separated plants best.', 'RGB check mask.'),
                 ('Otsu (1979)', 'Automatic threshold that maximises the between-class variance of a grey-level histogram.', 'Threshold of the OSAVI image.')])
    myfig('potproc', 'g17_pot_processing.png', 'Processing of one pot image (schematic, synthetic image): (1) RGB image; (2) OSAVI; (3) Otsu crop mask with small holes (pustules) filled; (4) thermal image with the buffered mask; (5) one row of averaged features per pot and date.')

    step('N11', 'Plant features: averages over the crop mask', part=P,
         what='For every plant and date, each feature of each camera is computed from the crop pixels and averaged to one value (plant level).',
         why='The overall change of the plant is used, not single spots; one value per feature and plant matches the plant DI.',
         do=['MX: 5 band means, 12 indices, 10 normalised differences and GLCM texture of the 5 bands (as Step C4), averaged over the crop mask.',
             'RGB: colour indices, hue–saturation–value and GLCM texture of R, G and B (as Step C4).',
             'Thermal: mean, median, SD, percentiles and MTD of the crop pixels; CTD = Tc − Ta, CTR = Tc / Ta, NRCT within the images of the date, difference from the mean Tc of the healthy pots of the same date; GLCM texture (as Step C5).',
             'Hyperspectral: mean reflectance and first derivative of the crop pixels, red-edge parameters, continuum-removal parameters, the 48 indices and GLCM texture of the principal components (as Steps C1–C3).',
             'Save one table per sensor: pot, date, DAI, treatment, labels, features.'],
         check=['48 rows per date in each of the four tables (HS, MX, RGB, thermal); no missing values.'],
         out='Four plant feature tables → N12–N16.',
         papers=[('Ma et al. (2026)', 'Rice blast: the sample spectrum was the average reflectance of the rice pixels in each region of interest.', 'Mean of the crop pixels as the sample value.'),
                 ('Fei et al. (2023)', 'Wheat yield from RGB, multispectral and thermal sensors: the average of all extracted pixel values of each plot was used as its feature.', 'One averaged value per unit and camera.'),
                 ('Oerke et al. (2006)', 'Cucumber downy mildew: the maximum temperature difference within a leaf increased during pathogenesis, but air temperature and humidity also changed leaf temperature.', 'MTD and normalised temperatures.'),
                 ('Liu et al. (2024)', 'Wheat powdery mildew: band reflectance, vegetation indices, GLCM textures and canopy temperature per plot.', 'Same feature groups.')])

    step('N12', 'Split by pot, inner validation and the single z-score', part=P,
         what='15 pots are set aside as test pots (the 12 inoculated pots of R3 and 3 healthy pots); the other 33 pots train the models; inner validation is by groups of pots; every feature is z-scored once with the training-pot constants.',
         why='All dates of a pot are related, so a pot must be either training or test; the same 33/15 ratio as the field keeps the designs comparable.',
         do=['Test pots: the 12 R3 inoculated pots (13–24) + the healthy pots 4 (D3V1), 5 (D1V2) and 8 (D2V3) – three sowing dates and all three varieties; write the list down before the first measurement.',
             'Training pots: 24 inoculated + 9 healthy = 33.',
             'Inner validation: GroupKFold(3) by pot inside the training pots (as Step D2).',
             'z-score every plant feature once, at the beginning, with the mean and SD of the training pots (rule of Step D3); the pre-symptomatic set gets its own constants once after the baseline corrections (Step 3.2), and the ASD leaves with the training-pot leaves (Step N6); no later step scales again.',
             'Leakage rules of Step D5.'],
         check=['Test-pot list fixed before the first measurement.', 'No pot in both training and test.'],
         out='Training and test pot tables → N13–N16.',
         papers=[('Bijlwan et al. (2025)', 'Wheat yellow rust and powdery mildew: 70% of the samples for training with grid search and 3-fold cross-validation, 30% for the test.', 'About 70:30 split with 3-fold inner validation.'),
                 ('Ma et al. (2026)', 'Rice blast: features selected and models trained on the training data only and tested once on independent data.', 'Test pots used once at the end.')])
    rows = [['Data set', 'Dates', 'Training pots (33)', 'Test pots (15)', 'Total'],
            ['Post-symptomatic (Objectives 1–2)', '12, 19, 26, 33, 40, 47 DAI', '198', '90', '288'],
            ['Pre-symptomatic (Objective 3)', '2, 5, 8 DAI', '99 (maximum)', '45 (maximum)', '144'],
            ['Physiology (Step N16)', '8, 19, 33, 47 DAI', '132', '60', '192'],
            ['ASD leaves, post-symptomatic (leaf level)', '12–47 DAI, 3 leaves per plant', '594', '270', '864'],
            ['Baseline', '−1 DAI', '33', '15', '48']]
    tab('potsamples', rows=rows, caption='Plant-date (and leaf) samples of each data set (pre-symptomatic numbers fall if plants are not used, Step N5).', widths=[2800, 2300, 1700, 1500, 1100], size=16)

    # ---------------------------------------------------------------- objectives
    h2('N-III. The three objectives in the pot study')
    step('N13', 'Objective 1 in pots: characterisation and feature selection', part=P,
         what='Healthy and inoculated pots are compared for every sensor (spectra, bands, colour, temperature) by date and grade; then the disease-specific features of each sensor are selected on the training pots; the physiology is related to DI and to the selected features.',
         why='Shows how white rust changes each sensor signal under controlled conditions and gives the input features of the models (N14–N16).',
         do=['Mean hyperspectral plant spectra, MX bands, colour values and temperatures of healthy and inoculated plants on each date and for each DI class; difference curves.',
             't-test of plant means for every feature and date (Benjamini–Hochberg correction).',
             'Sensitive regions: correlation of hyperspectral plant reflectance and first derivative with DI, and continuum-removed spectra by grade (as Steps 1.1.4 and C1.1); the same for the ASD leaves with the leaf grade (as Part L).',
             'Selection per sensor on the z-scored training pots: relevance (|r| with DI, ReliefF) → redundancy filter (|r| > 0.9, keep the more relevant feature) → VIF < 10 → selected features of each sensor (as Steps 1.4–1.6).',
             'Correlate each physiological parameter with DI and with the selected features (as Step 1.7).'],
         check=['Response curves and test tables per sensor and date.', 'Selected feature list of each sensor (training pots only).'],
         out='Selected features of each sensor → N14–N16.',
         papers=[('Shukla et al. (2023)', 'Alternaria blight of mustard: sensitive regions from the correlation of reflectance and derivatives with the grade and from continuum removal (400–560, 561–750, 750–760, 930–1100, 1110–1350 nm).', 'Sensitive regions of the plant and leaf spectra.'),
                 ('Mahlein et al. (2013)', 'Sugar-beet leaf diseases under controlled inoculation: disease-specific indices from the most relevant wavelengths of leaf spectra.', 'Disease-specific features under controlled conditions.'),
                 ('Lin et al. (2024)', 'Rice sheath blight: features ranked by relevance, and features with Pearson r above 0.9 with a better-ranked feature removed.', 'Same redundancy filter.'),
                 ('Mishra et al. (2009)', 'White rust of Indian mustard: biochemical constituents of inoculated leaves related to the disease index.', 'Physiology related to DI.')])

    step('N14', 'Objective 2 in pots: single-sensor detection, severity grades, DI and multi-sensor fusion', part=P,
         what='On the post-symptomatic plant-dates, each sensor alone and every combination of the four imaging sensors (HS, MX, RGB, thermal) is used for Task A (healthy vs diseased), Task B (DI class) and Task C (DI %); fusion at feature level and at decision level. The ASD leaves are modelled at leaf level as in Part L.',
         why='Tests which sensor and which combination detects and grades white rust best when field variation is removed.',
         do=['15 sensor sets: 4 single sensors, 6 pairs, 4 triplets and all four (as Step 2.1, the same four sensors as the UAV).',
             'Models: SVM/SVR, random forest, k-NN and PLS-DA/PLSR, each with SFFS (at most 10 features) and grid search with GroupKFold(3) by pot (as Steps 2.3–2.4).',
             'Feature-level fusion: join the z-scores of the selected features of the sensors of each set; VIF < 10 again (as Step 2.2); no new scaling.', 'Leaf level: the glasshouse ASD leaves with the leaf grade, models of Part L (L6–L7) on the pot split.',
             'Decision-level fusion: one model per sensor combined by majority voting, soft voting and stacking (as Step 2.5.1).',
             'Test once on the 15 test pots (z-scored with the stored training-pot constants): overall accuracy, kappa, balanced accuracy, macro-F1 (Tasks A, B); R², RMSE (Task C); 95% intervals from 2000 bootstrap resamples of the test pots (as Step 2.7).',
             'Calendar check: a model with DAI, variety and sowing date only (as Step 2.9).'],
         settings=['Deep networks are not trained on the plants: 198 training plant-dates are too few – choice of this study.'],
         check=['Metrics for 15 sensor sets × 3 tasks on the test pots.', 'Calendar-only model reported beside the sensor models.'],
         out='Best sensor and best fusion at plant level → N17.',
         papers=[('Mahlein et al. (2019)', 'Fusarium head blight under controlled conditions: SVM on thermal, fluorescence and hyperspectral parameters alone and combined; thermal + hyperspectral gave the best mean accuracy (90%) and adding fluorescence did not improve it (87%).', 'Every single sensor and every combination compared under controlled conditions.'),
                 ('Abdulridha et al. (2019)', 'Citrus canker: laboratory hyperspectral leaf images classified with RBF and KNN into healthy and asymptomatic, early and late stages (RBF 94%, 96% and 100%).', 'Detection and stage classification under controlled conditions.'),
                 ('Chen et al. (2023)', 'Tobacco viruses: binary (healthy/infected) and six-grade models from ASD leaf spectra.', 'Task A and grade classification.'),
                 ('Feng et al. (2022)', 'Wheat powdery mildew: indices, temperature parameters and texture fused at feature level; PLSR, random forest and SVR compared.', 'Feature-level fusion of spectral, thermal and texture features.')])

    step('N15', 'Objective 3 in pots: pre-symptomatic detection', part=P,
         what='On 2, 5 and 8 DAI the healthy and later-infected plants (Step N5) are compared and classified for each sensor and sensor set; the earliest detection day of each sensor is found.',
         why='In the glasshouse the inoculation date is exact, there is no outside inoculum and no fungicide, so a pre-symptomatic difference can only come from the infection.',
         do=['Baseline corrections and their single z-score as Step 3.2: version 1 = healthy-baseline normalisation per date and variety from the healthy training pots; version 2 = change from the plant\'s own DAI −1 value; each version z-scored once with the pre-symptomatic training-pot constants.',
             'ANCOVA of later-infected vs healthy plants with the DAI −1 value as covariate (as Step 1.8.0).',
             'Selection with the binary label on the training pots (as Step 1.8.2).',
             'Models as Step 3.4 (SVM, random forest, k-NN, PLS-DA with SFFS) for the 15 sensor sets.',
             'Earliest detection day of each sensor: first DAI on which the predicted scores of later-infected and healthy test plants differ (t-test, p < 0.05), as Step 3.5.'],
         check=['Pre-symptomatic group counts per date.', 'Earliest detection day per sensor.'],
         out='Earliest plant-level detection → N17.',
         papers=[('Mahlein et al. (2019)', 'Fusarium head blight: pigment-specific simple ratios (PSSRa, PSSRb) from hyperspectral images separated infected from non-inoculated spikelets 3 days after inoculation; thermal and fluorescence responses from 5 days; SVM accuracy 3 days after inoculation 78% (thermal), 56% (fluorescence) and 78% (hyperspectral).', 'Earliest response and accuracy of each sensor under controlled conditions.'),
                 ('Veys et al. (2019)', 'Oilseed rape light leaf spot: whole plants imaged from above; 92% accuracy 12 days after inoculation and 13 days before visible symptoms.', 'Pre-symptomatic detection of a ~~Brassica~~ disease from images of whole plants.'),
                 ('Zhu et al. (2017)', 'Tobacco mosaic virus: hyperspectral images of inoculated and healthy plants 2, 4 and 6 days after inoculation, before visible symptoms.', 'Early dates compared with healthy plants.'),
                 ('Terentev et al. (2023)', 'Wheat leaf rust: inoculated and healthy plants compared day by day; detected with 97–100% accuracy from the fourth day after inoculation with an SVM.', 'Day-by-day pre-symptomatic classification.'),
                 ('Lv et al. (2023)', 'Southern corn leaf blight: spectra normalised to the healthy baseline before inoculation before asymptomatic detection.', 'Baseline normalisation.'),
                 ('Chou et al. (2000)', '~~A. candida~~ on ~~Arabidopsis~~: sugars rose and photosynthetic gene expression fell in the invaded region from 6 days after inoculation, before blisters at 8 days.', 'White rust changes the leaf before pustules.')])

    step('N16', 'Estimation of the biophysical and biochemical parameters from the sensors', part=P,
         what='Each of the 10 parameters of Step N7 is estimated from the selected features (z-scores) of each sensor and of the fused sets.',
         why='Shows which sensor carries information on which plant process (for example pigments, water status, transpiration), which helps to explain the disease signals.',
         do=['Samples: 48 pots × 4 dates = 192 (132 training, 60 test; same pot split).',
             'Inputs: selected features of each sensor (N13) and the feature-level fused sets (N14).',
             'Models: PLSR and random forest regression, tuned with GroupKFold(3) by pot.',
             'Test once: R², RMSE and RMSE as % of the mean, for every parameter and input set.',
             'Table: best input set for each parameter.'],
         check=['Metrics for 10 parameters × input sets on the test pots.'],
         out='Parameter estimation results → N17 and discussion of Objective 1.',
         papers=[('Maimaitijiang et al. (2017)', 'Soybean: chlorophyll content, nitrogen concentration, leaf area index and biomass estimated from fused UAV RGB, multispectral and thermal data with extreme learning regression and other models.', 'Plant parameters estimated from single and fused sensors.'),
                 ('Yu et al. (2025)', 'Rice sheath blight: Pearson correlation selected eight physiological parameters that, with the spectral bands, gave 94% early detection.', 'Physiological parameters linked to spectra.'),
                 ('Calderón et al. (2013)', 'Verticillium wilt of olive: canopy temperature and narrow-band indices related to field physiological measurements.', 'Sensor features related to plant physiology.')])

    step('N17', 'Comparison of the plant (glasshouse) and field results', part=P,
         what='The selected features, the best sensors and fusions, and the earliest detection days at plant level are compared with those of the field at canopy level (UAV) and leaf level (ASD).',
         why='Features and sensors that work in both settings are robust; differences show what field conditions change.',
         do=['Overlap of the selected hyperspectral plant features with the UAV hyperspectral features (± 10 nm, as Step K5), and of the glasshouse leaf features with the field leaf features (Part L).',
             'Best single sensor and best fusion for Tasks A–C: plant level vs canopy level (table).',
             'Earliest detection day: plants (N15) vs field canopy (Step 3.5) and field leaves (Step L9).',
             'Correlations of physiology with DI: plants vs field (Step 1.7).'],
         check=['One comparison table per item (1)–(4).'],
         out='Plant–field comparison → thesis discussion.',
         papers=[('Abdulridha et al. (2019)', 'Citrus canker detected in the laboratory and then in the grove with the same camera on a UAV; the water index and ARI/TCARI 1 detected canker in both the laboratory and the orchard.', 'Same features tested under controlled and field conditions.'),
                 ('Bohnenkamp et al. (2019)', 'Wheat yellow rust: hyperspectral detection on a ground vehicle and a UAV; optimised feature sets applied across scales.', 'Features compared across measurement scales.'),
                 ('Zhang et al. (2024)', 'Tomato bacterial leaf spot: models trained on flat detached leaves were difficult to apply to living plants because of different leaf angles and distances.', 'Pot and field results compared, not transferred blindly.')])
