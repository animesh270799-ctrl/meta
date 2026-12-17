#!/bin/bash
# Rebuild the review manuscript (figures -> content checks -> Word -> PDF)
set -e
cd "$(dirname "$0")"
python3 g_review.py
python3 build_review.py
NODE_PATH=/opt/node22/lib/node_modules node chair_build.js
python3 to_pdf_review.py ../outputs/Review_AI_multimodal_sensing_white_rust_mustard.docx ../outputs/Review_AI_multimodal_sensing_white_rust_mustard.pdf
