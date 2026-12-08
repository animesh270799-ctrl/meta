# Reference audit of the ASD 2025-26 leaf re-analysis (Tasks A and B)

Checked 8 Dec 2026 against the full texts of the uploaded PDFs.

**Status (8 Dec 2026, later):** the corrections of section 2 and the two references of section 3 (Field & Welsh 2007; Lundberg et al. 2020) are applied in the detailed Word report, the deck and the workbook, together with the 32 cited papers that were missing from the reference list. The optional deviations of section 4 are **not** applied. Still open: the source of the 0/1/3/5/7/9 numbers and % limits (Conn et al. 1990 gives only the drawings).

Step numbers follow the deliverables (1, 1.1, 2 … 7; formerly L1 … L7).

✓ = claim found in the full text · ◐ = partly supported / wording to fix · ✗ = wrong attribution · — = no PDF uploaded (link below)

## 1. Step-by-step audit

| Step | Method used | Reference(s) | Full text | Verdict |
|---|---|---|---|---|
| 1 | Leaf grades 0, 1, 3, 5, 7, 9 | Conn et al. (1990) | ✓ | ◐ Conn gives the area drawings (1, 5, 10, 20, 30, 50%) and says the key can be used for white rust, but not the 0/1/3/5/7/9 numbers or their % limits |
| 1.1 | Parabolic splice correction | Hueni & Bialek (2017); Beal & Eamon (2009) | ✓ / — | ✓ Hueni & Bialek has the equations; Beal & Eamon is an ASD technical note (no PDF) |
| 1.1 | Splice check | Eljanyani et al. (2026) | ✓ | ✓ checks splice steps (they cut 990–1010 nm instead of correcting) |
| 2 | Split by plot, GroupKFold | Roberts et al. (2017) | ✓ | ✓ random CV under-estimates error with grouped data; blocked CV — but Roberts is missing from the reference list |
| 2 | Train / validation / independent test | Ma et al. (2026) | ✓ | ✓ |
| 3 | Savitzky–Golay window 11, order 2, first derivative | Eljanyani et al. (2026); Savitzky & Golay (1964) | ✓ / — | ✓ (w = 11, p = 2, d = 1) |
| 3 | 5-nm bands; water bands kept | — | — | ◐ own settings (Thenkabail 2004 aggregated to 10 nm); say "own setting" |
| 4 | 48 indices, REP, Dr, SDr | original index papers | partly | ◐ about 29 cited papers (mostly index papers, VIgreen = Gitelson et al. 2002) missing from the list; REP double peak (Cho & Skidmore 2006 ✓) |
| 4.1 | Whole-spectrum hull (first/last = 1); band depth | Shukla et al. (2023); Kokaly & Clark (1999) | ✓ | ✓ |
| 5.1 | Sensitive regions r > 0.65 | Shukla et al. (2023) | ✓ | ✓ (r > 0.65); "p < 0.01" is ours (always true with 2255 leaves) |
| 5.2 | Effective range R² > 0.5 in both NDSI and RSI maps | Ma et al. (2026) | ✓ | ✓ |
| 5.2 | Top-5% fallback | Tian et al. (2021) | ✓ | ✓ (top 5% cut-off) |
| 5.2 | SHAP → CARS, PLS components by MCCV | Ma et al. (2026); Li et al. (2009) | ✓ | ✓; "top 40% of SHAP" is our setting (Ma gives no fraction) |
| 5.2 | SHAP TreeExplainer | Lundberg & Lee (2017) | — | ◐ TreeExplainer is Lundberg et al. (2020) |
| 5.3 | WRI = NDSI + w·R, w ∈ {−1, −0.5, 0, 0.5, 1}, exhaustive | Mahlein et al. (2013) | ✓ | ✓ exact weights |
| 5.4 | JM-sorted greedy removal, |r| > 0.9 | Lin et al. (2024) | ✓ | ✓ |
| 5.4 | Pearson or Spearman > 0.9 = redundant | Nitu et al. (2025) | ✓ | ✓ |
| 5.4 | ReliefF top 10%, k = 10 | Lv et al. (2023); Robnik-Šikonja & Kononenko (2003) | ✓ | ✓ |
| 5.5 | VIF > 10 removed | Lv et al. (2023) | ✓ | ✓ |
| 5.6 | Jeffries–Matusita distance | Lin et al. (2024); Mandal et al. (2023) | ✓ | ✓ |
| 5.7 | PCA, t-SNE, UMAP, cosine, SAM | Selvaprakash et al. (2026); Jolliffe & Cadima (2016) | ✓ | ✓ |
| 6 | ML-SFFS | Tian et al. (2021); Pudil et al. (1994) | ✓ / — | ✓ |
| 6 | Pooled out-of-fold macro-F1 | Forman & Scholz (2010) | ✓ | ✓ |
| 6 | Class weights N/(K·n_c) | Nguyen et al. (2023) | ✓ | ✓ |
| 6 | Random oversampling of training part | Batista et al. (2004) | ✓ | ✓ |
| 6 | "Class-weighted deep classifiers" | Ojo & Zahid (2023) | ✓ | ✗ Ojo & Zahid is about oversampling / SMOTE / GAN, not weighted loss |
| 6 | Network settings: AdamW 6e-4, wd 1e-5, cosine → 1e-6, 300 epochs, batch 32, label smoothing 0.01, clip 1.2, patience 60; pseudo-2D input | Ma et al. (2026) | ✓ | ✓ all values |
| 6 | 4 × 4 → 32 × 32 enlargement (DEV-6) | — | — | ◐ own declared deviation; no paper |
| 6 | Selection before test | Cawley & Talbot (2010) | ✓ | ✓ |
| 7 | BA (binary) | Menon et al. (2013); Brodersen et al. (2010) | ✓ / — | ◐ Menon is two-class only |
| 7 | MCC, multiclass R_K | Chicco & Jurman (2020); Gorodkin (2004) | ✓ | ✓ |
| 7 | Within-one-grade, QWK | Cross et al. (2024) | ✓ | ◐ leaf off-by-one is 79–86% (canopy model 96%), not 79–96% |
| 7 | Inner vs test optimism | Moscovich & Rosset (2022) | ✓ | ◐ bias can go either way |
| 7 | Plot bootstrap CI | Efron & Tibshirani (1993) | — | ◐ resampling whole plots = cluster bootstrap (Field & Welsh 2007) |
| 6–7 | z-score inside each model, training constants only | Shafiee et al. (2021); Hastie et al. (2009); Moscovich & Rosset (2022) | ✓ / — / ✓ | ◐ Shafiee standardises before the model but does not say the constants come from the training set only |

## 2. Corrections (applied)

1. Ojo & Zahid (2023): cite only for oversampling/SMOTE/GAN; weighted loss → Nguyen et al. (2023) and Miftahushudur et al. (2025).
2. Cross et al. (2024): leaf off-by-one 79–86% (canopy model 96%).
3. Add the ~29 cited papers missing from the reference list (Roberts 2017, Cho & Skidmore 2006, index papers; VIgreen = Gitelson et al. 2002, correct paper).
4. Shafiee et al. (2021): keep for "features standardised before the model"; cite Hastie et al. (2009) and Moscovich & Rosset (2022) for "constants from the training leaves only".
5. Moscovich & Rosset: "the inner estimate can be biased in either direction".
6. Menon et al.: "for two classes"; multiclass BA → Brodersen et al. (2010).
7. Mark as own settings: top 40% SHAP, p < 0.01, 5-nm bands, water bands kept, DEV-6.

## 3. References added for methods that had none (first two applied; optional ones not added)

- Plot bootstrap: Field, C.A., Welsh, A.H. (2007). Bootstrapping clustered data. JRSS-B 69(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x
- SHAP TreeExplainer: Lundberg, S.M., et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence 2, 56–67. https://doi.org/10.1038/s42256-019-0138-9
- Optional (Ma 2026 already covers the settings): Loshchilov & Hutter (2017) SGDR, https://arxiv.org/abs/1608.03983; Szegedy et al. (2016) label smoothing, https://doi.org/10.1109/CVPR.2016.308; Pascanu et al. (2013) gradient clipping, https://arxiv.org/abs/1211.5063; Prechelt (1998) early stopping, https://doi.org/10.1007/3-540-49430-8_3; O'Brien (2007) VIF, https://doi.org/10.1007/s11135-006-9018-6
- Open question: source of the 0/1/3/5/7/9 numbers and % limits (Conn gives only the drawings).

## 4. Optional deviations (not applied; ask first)

- REP by linear extrapolation (Cho & Skidmore 2006) because the maximum-derivative REP is bimodal (701–705 / 711–713 nm).
- MCC caveat (Zhu 2020).
- Ordinal methods for Task B (Gutiérrez et al. 2016).

## 5. Cited but no PDF uploaded (links to download)

| Reference | Link |
|---|---|
| Baccianella et al. (2009) | https://doi.org/10.1109/ISDA.2009.230 |
| Barker & Rayens (2003) | https://doi.org/10.1002/cem.785 |
| Beal & Eamon (2009) | ASD technical note (ask ASD / Malvern Panalytical support) |
| Breiman (2001) | https://doi.org/10.1023/A:1010933404324 |
| Brodersen et al. (2010) | https://doi.org/10.1109/ICPR.2010.764 |
| Byrt et al. (1993) | https://doi.org/10.1016/0895-4356(93)90018-V |
| Cohen (1960) | https://doi.org/10.1177/001316446002000104 |
| Cohen (1968) | https://doi.org/10.1037/h0026256 |
| Cortes & Vapnik (1995) | https://doi.org/10.1007/BF00994018 |
| Efron & Tibshirani (1993) | https://doi.org/10.1201/9780429246593 |
| Filella & Peñuelas (1994) | https://doi.org/10.1080/01431169408954177 |
| Hastie et al. (2009) | https://hastie.su.domains/ElemStatLearn/ (free PDF) |
| He et al. (2016) | https://arxiv.org/abs/1512.03385 |
| Horler et al. (1983) | https://doi.org/10.1080/01431168308948546 |
| Kira & Rendell (1992) | https://doi.org/10.1016/B978-1-55860-247-2.50037-1 |
| Kruse et al. (1993) | https://doi.org/10.1016/0034-4257(93)90013-N |
| LeCun et al. (1998) | https://doi.org/10.1007/3-540-49430-8_2 |
| Loshchilov & Hutter (2019) | https://arxiv.org/abs/1711.05101 |
| Lundberg & Lee (2017) | https://arxiv.org/abs/1705.07874 |
| McInnes et al. (2018) | https://arxiv.org/abs/1802.03426 |
| Pudil et al. (1994) | https://doi.org/10.1016/0167-8655(94)90127-9 |
| Savitzky & Golay (1964) | https://doi.org/10.1021/ac60214a047 |
| Sokolova & Lapalme (2009) | https://doi.org/10.1016/j.ipm.2009.03.002 |
| Tan & Le (2019) | https://arxiv.org/abs/1905.11946 |
| van der Maaten & Hinton (2008) | https://www.jmlr.org/papers/v9/vandermaaten08a.html |
| Wold et al. (2001) | https://doi.org/10.1016/S0169-7439(01)00155-1 |
| Woo et al. (2023) | https://arxiv.org/abs/2301.00808 |

These are the original method papers (SVM, RF, PLS, t-SNE, kappa, …); citing them is standard practice, and the claims made about them are the usual textbook definitions.
