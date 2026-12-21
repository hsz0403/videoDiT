#!/usr/bin/env bash
# Run one locked phase on a supplied, comma-separated GPU allocation.
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
phase=$1
gpu=$2
shift 2
run() { local mod=$1; shift; .venv/bin/python -m "round5.$mod" "$@"; }
launch() { local dir=$1; shift; run launch "$dir" "$gpu" "$@"; }
eval_panel() {
  local s=$1
  .venv/bin/python -c 'from round5.plans import evaluation; import sys; evaluation(sys.argv[1])' "$s"
  launch "$s/eval/generation" video "$s/eval"
  launch "$s/eval/judges" score "$s/eval"
  run color "$s/eval"
}
motion() {
  local dir=$1
  shift
  launch "$dir/generation" video "$@"
  launch "$dir/tracking" score motion "$@"
  run collect "$@"
}
case "$phase" in
  m1)
    run direction m1
    motion M/M1 M/M1/taught M/M1/base
    launch M/M1/control/generation video M/M1/control
    launch M/M1/control/judges score M/M1/control
    run color M/M1/control
    ;;
  m2)
    run direction m2
    motion M/M2 M/M2/base_clean M/M2/taught_clean M/M2/taught_attacked
    run direction lock
    ;;
  m3)
    run direction m3
    states=(M/M3/B0)
    if .venv/bin/python -c 'from round5.core import *; sys.exit(not read(ROOT/"M/M2/selection.json")["selected"]["single"])'; then
      run launch M/M3/row/text "${gpu%%,*}" direction proof
      states+=(M/M3/row)
    fi
    motion M/M3 "${states[@]}"
    ;;
  spin)
    export PYTHONPATH="round5/local/packages:${PYTHONPATH:-}"
    run spin prepare
    launch R/generation video R/R1 R/R2/dev
    launch R/judging rotation R/R1 R/R2/dev
    run spin select
    if test -f round5/results/v1/R/R2/confirm/config.json; then
      launch R/R2/generation video R/R2/confirm
      launch R/R2/judging rotation R/R2/confirm
    fi
    run spin report
    ;;
  eval)
    for stage in "$@"; do eval_panel "$stage"; done
    ;;
  lora)
    for stage in "$@"; do
      launch "$stage/train" lora "$stage"
      run evidence "$stage"
    done
    ;;
  row)
    for name in "$@"; do
      launch "T/T2/$name/train" row "$name"
      run export "T/T2/$name/train"
    done
    ;;
  pool)
    for stage in "$@"; do
      launch "$stage/data/generation" video "$stage/data"
      launch "$stage/data/judges" score "$stage/data"
      run pool build "$stage"
    done
    ;;
  train-dit)
    stage=$1
    launch "$stage/vae" pool encode "$stage"
    run schedule "$stage/main"
    launch "$stage/main/train" learn train "$stage/main" "dit-$(date -u +%s)-$$"
    test -s "round5/results/v1/$stage/main/s2000/checkpoint.json" || { echo "Training yielded before the last checkpoint" >&2; exit 1; }
    run dev prepare "$stage"
    ;;
  dev)
    stage=$1
    states=()
    for step in $(seq 250 250 2000); do states+=("$stage/main/s$step/dev"); done
    launch "$stage/main/generation" video "${states[@]}"
    launch "$stage/main/judges" score "${states[@]}"
    run dev lock "$stage"
    ;;
  *) echo 'Unknown phase' >&2; exit 2 ;;
esac
