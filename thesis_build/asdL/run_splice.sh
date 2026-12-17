#!/bin/bash
# Full re-run of Steps L6-L9 (+ L8 covariate baseline and SFFS stability) on the splice-corrected spectra (out_splice; L1-L5.6 already done there).
cd "$(dirname "$0")"; export PARTL_OUT=$PWD/out_splice PARTL_NOGUARD=1; L=out_splice
python3 l07_ml.py SVM,k-NN,PLS > $L/l07a.log 2>&1
(NT=2 python3 l08_nets.py DNN-F1,DT-EDNet > $L/l08a.log 2>&1; NT=2 python3 l08_nets.py "EfficientNet-B0,ResNet18,ConvNeXt V2-Atto" > $L/l08b.log 2>&1) &
python3 l07_ml.py RF > $L/l07b.log 2>&1
wait
python3 l09_eval.py > $L/l09.log 2>&1
python3 l11_link.py > $L/l11.log 2>&1
python3 l10_cov.py > $L/l10.log 2>&1 &
python3 l12_stability.py 50 20 > $L/l12.log 2>&1
wait
echo ALL DONE > $L/done.flag
