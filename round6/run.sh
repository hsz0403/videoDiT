#!/usr/bin/env bash
# Execute one stage. Round 6 schedules one launch per measurement panel.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
phase=$1
devices=$2
run() { local module=$1;shift;.venv/bin/python -m "round6.$module" "$@"; }
launch() { local group=$1;shift;run launch "$group" "$devices" "$@"; }
preflight() { .venv/bin/python -c 'import sys;from round6.core import videos;videos(sys.argv[1])' "$1"; }
case "$phase" in
 sources)
    run core
    launch R0b/sources/generation video R0b/sources
    ;;
 synth)
    preflight R0b/sources
    run export R0b/sources
    run sheets sources
    launch R0b/synthetic/synthesis synthetic
    PYTHONPATH="round5/local/packages:${PYTHONPATH:-}" .venv/bin/python -c 'from round6.synthetic import collect; collect()'
    run export R0b/synthetic
    ;;
 calibrate|filter_a|validate)
    case "$phase" in
        calibrate) stage=R0b/A-dev;;
        filter_a) stage=R0b/A-eval;;
        validate) stage=R0b/B;;
    esac
    run judge panel "$stage"
    launch "$stage/judging" rotation "$stage"
    run judge "$phase"
    run sheets "${stage##*/}"
    case "$phase" in
        calibrate) run validation lock_report;;
        filter_a) run validation retained;;
        validate) run validation summary;;
    esac
    ;;
 r1|r2|confirm)
    case "$phase" in
        r1) run panels prepare; stage=R1;;
        r2) stage=R2/dev;;
        confirm) stage=R2/confirm;;
    esac
    if [[ "$phase" != confirm || -f "round6/results/v1/$stage/config.json" ]]; then
        launch "$stage/generation" video "$stage"
        preflight "$stage"
        launch "$stage/judging" rotation "$stage"
        run export "$stage"
    fi
    case "$phase" in
        r1) run panels baseline;;
        r2) run panels select;;
        confirm) run panels confirm;;
    esac
    ;;
 *) echo "Unknown stage" >&2;exit 2;;
esac
