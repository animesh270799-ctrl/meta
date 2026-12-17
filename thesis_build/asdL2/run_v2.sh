#!/bin/bash
# v2 Part L analysis of the 2025-26 ASD leaf data (parabolic splice correction, updated methodology). Steps L1-L5 already run.
cd "$(dirname "$0")"; O=out
( python3 l07_ml.py SVM,k-NN,PLS > $O/l07a.log 2>&1; python3 l07_ml.py RF > $O/l07b.log 2>&1 ) &
P1=$!
( NT=2 python3 l08_nets.py DNN-F1,DT-EDNet > $O/l08a.log 2>&1; NT=2 python3 l08_nets.py EfficientNet-B0,ResNet18,ConvNeXt\ V2-Atto > $O/l08b.log 2>&1 ) &
P2=$!
wait $P1 $P2
python3 l09_eval.py > $O/l09.log 2>&1
NT=2 python3 l10_cov.py > $O/l10.log 2>&1
python3 l11_link.py > $O/l11.log 2>&1
python3 l12_stability.py 50 20 > $O/l12.log 2>&1
echo ALLDONE > $O/run_v2.done
