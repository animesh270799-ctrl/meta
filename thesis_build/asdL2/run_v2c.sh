#!/bin/bash
# resume after a container restart: SFFS stability of tasks B and C in parallel (own checkpoints), then the merge pass that writes the outputs
cd "$(dirname "$0")"; O=out
TASKS=B python3 l12_stability.py 50 20 > $O/l12_B.log 2>&1 &
TASKS=C python3 l12_stability.py 50 20 > $O/l12_C.log 2>&1 &
wait
python3 l12_stability.py 50 20 > $O/l12.log 2>&1 && python3 verify_v2.py > $O/verify.log 2>&1; echo ALLDONE > $O/run_v2.done
