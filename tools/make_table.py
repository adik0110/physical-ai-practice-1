"""Собирает таблицу результатов урока 6 из логов results/runs/*.log.

Запуск (на хосте, без зависимостей):
    python3 tools/make_table.py
Пишет results/lesson6_results.csv и печатает таблицу в Markdown.
"""

import csv
import glob
import os
import re

RUNS = "results/runs"
TOTAL = re.compile(
    r"Итого: захватов (\d+)/(\d+), success rate = (\d+)/\d+, средняя награда ([\d.]+)"
)


def parse(path):
    text = open(path, encoding="utf-8").read().replace("\r", "\n")
    m = TOTAL.search(text)
    if not m:
        return None
    grasps, n, succ, reward = m.groups()
    return int(grasps), int(n), int(succ), float(reward)


def describe(name):
    """exp2_x0.8_y0.15 -> ('Эксп. 2', 'cube_x=0.8, cube_y=0.15')"""
    if name.startswith("exp1"):
        return "Эксп. 1 (in-domain)", "—", 0, 0.0
    m = re.match(r"exp2_(final_)?x([\d.]+)_y([\d.]+)", name)
    if m:
        final, x, y = m.groups()
        label = "Эксп. 2, итог (SR ≈ base/2)" if final else "Эксп. 2"
        return label, f"cube_x={x}, cube_y={y}", 2 if final else 1, float(x) + float(y)
    m = re.match(r"exp3_(final_)?noise([\d.]+)", name)
    if m:
        final, noise = m.groups()
        label = "Эксп. 3, итог (SR ≈ base/2)" if final else "Эксп. 3"
        return label, f"obs_noise={noise}", 4 if final else 3, float(noise)
    return None


def main():
    rows = []
    for path in glob.glob(os.path.join(RUNS, "exp*.log")):
        name = os.path.basename(path)[:-4]
        d = describe(name)
        r = parse(path)
        if d and r:
            label, params, group, key = d
            grasps, n, succ, reward = r
            rows.append((group, key, label, params, grasps, n, succ, reward, name))
    rows.sort()

    with open("results/lesson6_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["эксперимент", "параметры", "захватов", "эпизодов",
                    "success_rate", "средняя_награда", "лог"])
        for _, _, label, params, g, n, s, rew, name in rows:
            w.writerow([label, params, g, n, s, f"{rew:.1f}", f"{RUNS}/{name}.log"])

    print("| Эксперимент | Параметры | SR (захватов / 10) | Донёс до цели | Средняя награда |")
    print("|---|---|---|---|---|")
    for _, _, label, params, g, n, s, rew, _ in rows:
        bold = "**" if "итог" in label or label.startswith("Эксп. 1") else ""
        print(f"| {bold}{label}{bold} | {params} | {bold}{g}/{n}{bold} | {s}/{n} | {rew:.0f} |")


if __name__ == "__main__":
    main()
