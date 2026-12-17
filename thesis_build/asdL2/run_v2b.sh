#!/bin/bash
# resume: RF (L6 ML) and the three pseudo-image networks, then L7 evaluation, L8 baseline and SFFS stability (K steps and L9 not run)
cd "$(dirname "$0")"; O=out
( [ -f $O/L6_ml_summary_RF.csv ] || python3 l07_ml.py RF > $O/l07b.log 2>&1 ) &
P1=$!
( [ -f $O/L6_dl_summary_EfficientNetB0_ResNet18_ConvNeXtV2Atto.csv ] || NT=2 python3 l08_nets.py EfficientNet-B0,ResNet18,ConvNeXt\ V2-Atto > $O/l08b.log 2>&1 ) &
P2=$!
wait $P1 $P2
python3 l09_eval.py > $O/l09.log 2>&1
NT=2 python3 l10_cov.py > $O/l10.log 2>&1
python3 l12_stability.py 50 20 > $O/l12.log 2>&1
echo ALLDONE > $O/run_v2.done
