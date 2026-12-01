"""Interview question → answer for steps without a question in their module."""
Q = {
 'L2': 'Why split by plot and not by leaf? → Leaves of one plot share plants, conditions and grading; a leaf-level split would put near-copies of the same plot in training and test and overstate accuracy (Roberts et al., 2017).',
 'L5.2': 'Why R² maps before SHAP-CARS? → The maps show which band regions relate to the grade at all; SHAP and CARS then pick a small set of optimal wavelengths inside these regions (Ma et al., 2026).',
 'L5.3': 'Why build a White Rust Index? → A data-driven index for this disease can be compared with published indices and computed on UAV spectra (K6), following the disease-index form of Mahlein et al. (2013).',
 'L5.4': 'Why |r| > 0.9 for redundancy? → Indices correlated above 0.9 carry nearly the same information; keeping the most relevant one of each group follows Lin et al. (2024).',
 'L5.5': 'Why VIF < 10? → Collinear inputs make coefficients and feature importances unstable; VIF above 10 marks strong collinearity, the rule of Lv et al. (2023).',
 'L5.6': 'What does the JM distance add? → It shows, before any classifier, which grade pairs the selected features can separate; neighbouring grades are expected to overlap (Mandal et al., 2023).',
 'L5.7': 'Why relate the components to DAS and leaf position? → A component that follows date or leaf age must not be read as a disease component.',
 'L6': 'Why both machine learning and networks? → The machine-learning models with SFFS are interpretable; the networks test whether a non-linear model gains from the same features, as Ma et al. (2026) compared.',
 'L7': 'Why within-one accuracy and weighted kappa? → Grades are ordered; a grade-5 leaf called grade 3 is a smaller error than one called grade 9, and these metrics credit near misses (Cohen, 1968).',
 'L9': 'Is the leaf data useless for early detection then? → No; it gives the leaf response and models after symptoms, and the 2026-27 trial adds the pre-symptomatic leaves.',
 'K1': 'Why plot means on 24 February? → The UAV gives one spectrum per plot on that day, so the leaves of the plot are averaged to the same unit.',
 'K3': 'Why resample with Gaussian band responses? → A camera band integrates light over its width; the Gaussian response gives the value the camera would record from the leaf spectrum (Zheng et al., 2018).',
 'K4': 'Why compare against block C? → Block C is the healthy reference of the same day at both scales, so the differences show the disease response at leaf and canopy level.',
 'K6': 'Why choose the threshold on training plots only? → The test plots must stay unseen until the final evaluation, as for every model.',
}
