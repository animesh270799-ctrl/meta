"""Interview question → answer for steps without a question in their module."""
Q = {
 'L2': 'Why split by plot and not by leaf? → Leaves of one plot share plants, conditions and grading; a leaf-level split would put near-copies of the same plot in training and test and overstate accuracy (Roberts et al., 2017).',
 'L5.2': 'Why R² maps before SHAP-CARS? → The maps show which band regions relate to the grade at all; SHAP and CARS then pick a small set of optimal wavelengths inside these regions (Ma et al., 2026).',
 'L5.3': 'Why build a White Rust Index? → A data-driven index for this disease can be compared with published indices and computed on canopy spectra later, following the disease-index form of Mahlein et al. (2013).',
 'L5.4': 'Why |r| > 0.9 for redundancy? → Indices correlated above 0.9 carry nearly the same information; keeping the most relevant one of each group follows Lin et al. (2024).',
 'L5.5': 'Why VIF < 10? → Collinear inputs make coefficients and feature importances unstable; VIF above 10 marks strong collinearity, the rule of Lv et al. (2023).',
 'L5.6': 'What does the JM distance add? → It shows, before any classifier, which grade pairs the selected features can separate; neighbouring grades are expected to overlap (Mandal et al., 2023).',
 'L5.7': 'Why relate the components to DAS and leaf position? → A component that follows date or leaf age must not be read as a disease component.',
 'L6': 'Why both machine learning and networks? → The machine-learning models with SFFS are interpretable; the networks test whether a non-linear model gains from the same features, as Ma et al. (2026) compared.',
 'L7': 'Why within-one accuracy and weighted kappa? → Grades are ordered; a grade-5 leaf called grade 3 is a smaller error than one called grade 9, and these metrics credit near misses (Cohen, 1968).',
}
