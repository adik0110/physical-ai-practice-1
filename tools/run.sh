#!/usr/bin/env bash
# Запуск inference.py внутри контейнера с сохранением лога и итоговой строки.
# Использование: tools/run.sh <имя_лога> [аргументы inference.py...]
set -u
name="$1"; shift
log="results/runs/${name}.log"
docker exec -w /workspace mujoco-sim-cpu python3 inference.py --checkpoint logs/my_first_run/model_1000.pt "$@" > "$log" 2>&1
tr '\r' '\n' < "$log" | grep -E "Итого|Traceback|Error" | tail -2 | sed "s/^/[$name] /"
