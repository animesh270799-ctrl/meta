#!/bin/bash
# Re-run after the z-score-once change (Step L4.2): PCA, all L6 models and networks, L7, L8 and the SFFS stability on the new selection.
cd "$(dirname "$0")"; O=out; echo "start $(date)" > $O/run_z.status
python3 l05_describe.py > $O/l05_z.log 2>&1 && echo "l05 done $(date)" >> $O/run_z.status
( python3 l07_ml.py SVM,k-NN,PLS > $O/l07a_z.log 2>&1; echo "ml svm/knn/pls done $(date)" >> $O/run_z.status; python3 l07_ml.py RF > $O/l07b_z.log 2>&1; echo "ml rf done $(date)" >> $O/run_z.status ) &
P1=$!
( NT=2 python3 l08_nets.py DNN-F1,DT-EDNet > $O/l08a_z.log 2>&1; echo "nets 1 done $(date)" >> $O/run_z.status; NT=2 python3 l08_nets.py EfficientNet-B0,ResNet18,ConvNeXt\ V2-Atto > $O/l08b_z.log 2>&1; echo "nets 2 done $(date)" >> $O/run_z.status ) &
P2=$!
wait $P1 $P2
python3 l09_eval.py > $O/l09_z.log 2>&1 && echo "l09 done $(date)" >> $O/run_z.status
( NT=1 python3 l10_cov.py > $O/l10_z.log 2>&1; echo "l10 done $(date)" >> $O/run_z.status ) &
TASKS=A python3 l12_stability.py 50 20 > $O/l12_A_z.log 2>&1 &
TASKS=B python3 l12_stability.py 50 20 > $O/l12_B_z.log 2>&1 &
TASKS=C python3 l12_stability.py 50 20 > $O/l12_C_z.log 2>&1 &
wait
python3 l12_stability.py 50 20 > $O/l12_z.log 2>&1 && echo "l12 done $(date)" >> $O/run_z.status
python3 verify_v2.py > $O/verify_z.log 2>&1; echo "verify done $(date)" >> $O/run_z.status
echo ALLDONE >> $O/run_z.status
