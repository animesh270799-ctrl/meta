ASD 2025-26 leaf re-analysis – white rust of Indian mustard (Task A: healthy vs diseased; Task B: six leaf grades)
Final output folder, 8 Dec 2026

1. models/
   18 fitted models (SVM, RF, k-NN, PLS-DA; DNN-F1, DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto for each task),
   predict.py, model_index.csv (features, inner and test macro-F1 of every file), example input table and README.txt.
   Chosen models: Task A DNN-F1 (test macro-F1 0.830); Task B ResNet18 (test macro-F1 0.334, within one grade 0.747).

2. ASD_2025-26_leaf_reanalysis_workbook_tasks_AB.xlsx
   Every step (1, 1.1, 2 … 7) with its data, settings, formulas, tables and editable charts; step details
   (input, output, why, parameters); scatter matrices of the top indices (Step 5.4 Scatter A/B); model architectures
   (Step 6 Architectures); per-class F1 (Step 7 Per-class F1); F1 by date with trend formulas (Step 7 F1 by date);
   discussion, findings, references and the full data tables (leaf table, features, predictions).

3. ASD_2025-26_detailed_analysis_tasks_AB.docx / .pdf
   Detailed analysis report: each step with concept, input and output, parameters and why they were included,
   what similar studies did, model architectures and how they were adapted to these data, results, discussion,
   conclusions and references.

4. ASD_2025-26_leaf_reanalysis_presentation_60_slides.pptx
   Presentation (60 slides) with short discussion (slide 59) and conclusions (slide 60).

5. ASD_2025-26_leaf_reanalysis_slide_guide_60_slides.docx / .pdf
   Slide guide: how to explain each slide, with a step card (concept, why, position, data, result, output,
   alternatives, interview question) at the first slide of each step.
