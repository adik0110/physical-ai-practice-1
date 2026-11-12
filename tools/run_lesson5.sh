#!/usr/bin/env bash
# Урок 5 (сравнение чекпоинтов) + эксперимент 1 урока 6.
set -u
cd "$(dirname "$0")/.."
run() { name="$1"; shift; log="results/runs/${name}.log"
  docker exec -w /workspace mujoco-sim-cpu python3 inference.py "$@" > "$log" 2>&1
  tr '\r' '\n' < "$log" | grep -E "Итого|Traceback|Error" | tail -2 | sed "s/^/[$name] /"; }
run video_iter500 --checkpoint logs/my_first_run/model_500.pt --record logs/my_first_run/video_iter500.mp4 --episodes 3
run video_iter50  --checkpoint logs/my_first_run/model_50.pt  --record logs/my_first_run/video_iter50.mp4  --episodes 3
run exp1_indomain --checkpoint logs/my_first_run/model_1000.pt --record logs/my_first_run/exp1_indomain.mp4 --episodes 10
echo DONE
