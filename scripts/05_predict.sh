#!/bin/bash
# Runs ON THE POD. Waits for training to finish, then predicts with the saved checkpoints.
# Final model: the whole small area. Previews: a smaller crop (letters ΘΗ and ΓΕΙΝω plus blank papyrus) at 5k, 10k, 15k and 20k.
set -uo pipefail
until grep -q ^EXIT /root/logs/04_train.log; do sleep 5; done
grep -q "^EXIT 0" /root/logs/04_train.log || { echo "training did not finish cleanly"; exit 1; }
cd /root/villa/vesuvius; mkdir -p predictions
S=w00_20231016151002; Z=/root/ink-dataset/phercparis4/$S/$S.zarr; R=runs/ink_tutorial
predict(){ # checkpoint, output, row start, row stop, column start, column stop
  echo "== $2 start $(date +%T)"
  uv run --no-sync python -m vesuvius.ink_detection.inference.infer "$Z" "$R/$1" "predictions/$2" \
    --overlap 0.5 --blend-mode hann --batch-size 4 --roi "$3" "$4" "$5" "$6" || return 1
  echo "== $2 done $(date +%T)"
}
bad=0
for n in 020000 005000 010000 015000; do predict ckpt_$n.pth preview_$n.tif 9600 15616 14336 23680 || bad=1; done
predict ckpt_020000.pth area_020000.tif 9216 17920 14336 28672 || bad=1
ls -la predictions; exit $bad
