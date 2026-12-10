"""Draw the stratified test set: 7 random products from each of 6 groups (42 total).

Groups = target position (1st / 2nd-3rd / 4th or later)
       x whether the label declares a percentage for any OTHER ingredient (yes / no).

    python sample.py          # writes my_ids.txt and sample.csv next to this file
"""
import csv
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "starter" / "data" / "products.jsonl"
SEED = 42
PER_GROUP = 7
PERCENT = re.compile(r"(\d+(?:\.\d+)?)%\s*$")  # same pattern as starter/estimate.py


def position_group(p):
    pos = p["target_position"]
    return "1st" if pos == 1 else "2nd-3rd" if pos <= 3 else "4th+"


def has_other_percent(p):
    t = p["target_position"] - 1
    return any(PERCENT.search(x) for i, x in enumerate(p["ingredients"]) if i != t)


def main():
    products = [json.loads(line) for line in open(DATA)]
    groups = {}
    for p in products:
        key = (position_group(p), "declared" if has_other_percent(p) else "none")
        groups.setdefault(key, []).append(p)

    rng = random.Random(SEED)
    chosen = []
    for key in sorted(groups):
        pool = sorted(groups[key], key=lambda p: p["id"])  # stable order before sampling
        picks = rng.sample(pool, PER_GROUP)
        print(f"{key[0]:8} {key[1]:9} pool {len(pool):3} -> picked {PER_GROUP}")
        chosen += [(key, p) for p in sorted(picks, key=lambda p: p["id"])]

    (HERE / "my_ids.txt").write_text("".join(p["id"] + "\n" for _, p in chosen))
    with open(HERE / "sample.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "position_group", "other_percent", "target_position", "target", "name", "brand"])
        for (pg, op), p in chosen:
            w.writerow([p["id"], pg, op, p["target_position"], p["target"], p["name"], p["brand"]])
    print(f"{len(chosen)} products -> my_ids.txt, sample.csv (seed {SEED})")


if __name__ == "__main__":
    main()
