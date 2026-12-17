#!/bin/bash
# Rebuild every deliverable of the 2025-26 leaf analysis (updated methodology) from the step outputs in ../out (one table source for Excel, PPT and Word).
set -e
cd "$(dirname "$0")"; OUT=/home/user/meta/thesis_build/outputs; SK=/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114; N=ASD_2025-26_leaf_analysis_updated_methodology
python3 d00_steps.py > /dev/null; python3 d1_tables.py > /dev/null; python3 d3_figs.py
python3 d4_excel.py $OUT/$N.xlsx && python3 $SK/xlsx/scripts/recalc.py $OUT/$N.xlsx 600
python3 d5_pptdata.py && NODE_PATH=/home/user/meta/thesis_build/leaf/node_modules node d5_ppt.js $OUT/$N.pptx && python3 d6_post.py $OUT/$N.pptx
NODE_PATH=/home/user/meta/thesis_build/leaf/node_modules node d8_ppt_lite.js $OUT/ASD_2025-26_leaf_analysis_presentation.pptx && python3 d6_post.py $OUT/ASD_2025-26_leaf_analysis_presentation.pptx   # light 50-slide presentation (no L1.1, no L8)
python3 $SK/pptx/scripts/office/validate.py $OUT/$N.pptx | tail -1
python3 d7_word.py $OUT/${N}_report.docx && NODE_PATH=/opt/node22/lib/node_modules node word_build.js
cd $OUT && (zip -dq ${N}_report.docx '*/' 2>/dev/null || true) && python3 ../satmet/to_pdf.py ${N}_report.docx ${N}_report.pdf
