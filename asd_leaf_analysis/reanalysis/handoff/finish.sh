#!/bin/bash
# After run_remaining.sh: refresh the report TOC, build the workbook, the slide guide and the model package.
# Run from anywhere:  bash asd_leaf_analysis/reanalysis/handoff/finish.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
WORK="$HERE/work"; DELIV="$REPO/asd_leaf_analysis/reanalysis/deliverables"
SK=/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114
TMP="${TMPDIR:-/tmp}/asd_finish"; mkdir -p "$TMP" /tmp/claude-0/s/456182216175/scratchpad/upd/lo
DECK="$DELIV/ASD_2025-26_leaf_reanalysis_53_slides_tasks_AB.pptx"
REP="$DELIV/ASD_2025-26_methodology_reanalysis_tasks_AB.docx"
XLSX="$DELIV/ASD_2025-26_leaf_reanalysis_steps_tasks_AB.xlsx"
GUIDE="$DELIV/ASD_2025-26_leaf_reanalysis_slide_guide_53_slides.docx"

echo "== a. report: refresh the table of contents (LibreOffice) and write the PDF"
python3 "$WORK/upd/tools/lo_toc.py" "$REP" "${REP%.docx}.pdf" "$TMP/report_toc.docx"
cp "$TMP/report_toc.docx" "$REP"

echo "== b. Excel workbook"
cd "$WORK/wb"
python3 wb_build.py ../meth/steps.xlsx "$REP" "$XLSX"
python3 "$SK/xlsx/scripts/recalc.py" "$XLSX" 900

echo "== c. slide guide"
cd "$WORK/guide"
python3 guide_build.py "$DECK" "$GUIDE"
python3 "$SK/docx/scripts/office/soffice.py" --headless --convert-to pdf --outdir "$DELIV" "$GUIDE" >/dev/null 2>&1

echo "== d. model files"
cd "$WORK/rerun"
python3 package_models.py "$REPO/asd_leaf_analysis/reanalysis/models"
echo "FINISHED"
