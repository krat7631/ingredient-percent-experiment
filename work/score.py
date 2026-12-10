"""Score rules, LLM and LLM-clipped against the label, using the pre-registered criterion.

    python score.py            # reads rules.csv, llm.csv, sample.csv; writes results.csv and prints a summary

Pass rule (PREREGISTRATION.md):
  label >= 10%  -> estimate within +/-5 percentage points
  label <  10%  -> estimate within 2x either way (label/2 .. label*2)
A method is good enough on a group if it passes on >= 70% of that group.
Labels that are impossible under the label's own ordering are excluded from pass rates.
"""
import csv
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STARTER = HERE.parent / "starter"
sys.path.insert(0, str(STARTER))
from estimate import declared  # same percent parser the rules baseline uses  # noqa: E402

THRESHOLD = 0.70
MODELS = ["haiku", "sonnet", "opus"]
APPROACHES = ["rules"] + [f"{m}{suffix}" for m in MODELS for suffix in ("", "_clipped")]

def bounds(p):
    """Lower/upper bounds on the target from the label's ordering (same logic as estimate.rules_estimate)."""
    ings, t = p["ingredients"], p["target_position"] - 1
    pct = {i: declared(x) for i, x in enumerate(ings) if i != t and declared(x) is not None}
    upper = min([100 / (t + 1), 100 - sum(pct.values())] + [v for i, v in pct.items() if i < t])
    lower = max([0.0] + [v for i, v in pct.items() if i > t])
    return lower, upper, pct


def impossible(label, p):
    """Pre-registered exclusion rule: the label value cannot be true given the label's own ordering."""
    lower, upper, pct = bounds(p)
    t = p["target_position"] - 1
    return (label > 100 / (t + 1) + 1e-9 or label + sum(pct.values()) > 100 + 1e-9
            or any(v < label for i, v in pct.items() if i < t)
            or any(v > label for i, v in pct.items() if i > t))


def passes(est, label):
    if est is None:
        return False
    if label >= 10:
        return abs(est - label) <= 5
    return label / 2 <= est <= label * 2


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def main():
    products = {json.loads(l)["id"]: json.loads(l) for l in open(STARTER / "data" / "products.jsonl")}
    truth = {r["id"]: float(r["label_percent"]) for r in csv.DictReader(open(STARTER / "data" / "truth.csv"))}
    sample = list(csv.DictReader(open(HERE / "sample.csv")))
    rules = {r["id"]: num(r["estimate_percent"]) for r in csv.DictReader(open(HERE / "rules.csv"))}
    llm = {m: {r["id"]: num(r["estimate_percent"]) for r in csv.DictReader(open(HERE / f"llm_{m}.csv"))}
           for m in MODELS}

    for m in MODELS:
        missing = [s["id"] for s in sample if llm[m].get(s["id"]) is None]
        if missing:
            print(f"WARNING: {m}: {len(missing)} products have no answer (scored as fail): {', '.join(missing)}")

    rows = []
    for s in sample:
        i, p, label = s["id"], products[s["id"]], truth[s["id"]]
        lower, upper, _ = bounds(p)
        est = {"rules": rules[i]}
        row = {"id": i, "position_group": s["position_group"], "other_percent": s["other_percent"],
               "target": p["target"], "name": p["name"], "label": label,
               "allowed_low": round(lower, 2), "allowed_high": round(upper, 2),
               "excluded": impossible(label, p)}
        for m in MODELS:
            l = llm[m].get(i)
            est[m] = l
            est[f"{m}_clipped"] = None if l is None else (lower if lower > upper else min(max(l, lower), upper))
            row[f"{m}_outside_allowed"] = l is not None and not (lower - 1e-9 <= l <= upper + 1e-9)
        for a in APPROACHES:
            row[a] = est[a]
            row[f"{a}_pass"] = passes(est[a], label)
            row[f"{a}_abs_err"] = None if est[a] is None else round(abs(est[a] - label), 2)
        rows.append(row)

    with open(HERE / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    scored = [r for r in rows if not r["excluded"]]
    excl = [r for r in rows if r["excluded"]]

    groups = [("ALL", scored)]
    groups += [(f"pos {g}", [r for r in scored if r["position_group"] == g]) for g in ["1st", "2nd-3rd", "4th+"]]
    groups += [(f"other% {g}", [r for r in scored if r["other_percent"] == g]) for g in ["declared", "none"]]
    groups += [("label>=10%", [r for r in scored if r["label"] >= 10]), ("label<10%", [r for r in scored if r["label"] < 10])]

    print(f"Scored {len(scored)} products ({len(excl)} excluded as impossible labels: "
          f"{', '.join(r['id'] for r in excl)})")
    print("Cells: pass rate (passes/n). * = meets the 70% bar. Last column: median abs error, points.\n")
    print("| approach | " + " | ".join(f"{name} (n={len(g)})" for name, g in groups) + " | median err |")
    print("|---" * (len(groups) + 2) + "|")
    for a in APPROACHES:
        cells = []
        for _, g in groups:
            n = sum(r[f"{a}_pass"] for r in g)
            rate = n / len(g)
            cells.append(f"{rate:.0%}{'*' if rate >= THRESHOLD else ''} ({n}/{len(g)})")
        errs = [r[f"{a}_abs_err"] for r in scored if r[f"{a}_abs_err"] is not None]
        print(f"| {a} | " + " | ".join(cells) + f" | {statistics.median(errs):.1f} |")

    print()
    for m in MODELS:
        out = sum(r[f"{m}_outside_allowed"] for r in scored)
        closer = sum(1 for r in scored if None not in (r[f"{m}_abs_err"], r["rules_abs_err"])
                     and r[f"{m}_abs_err"] < r["rules_abs_err"])
        worse = sum(1 for r in scored if None not in (r[f"{m}_abs_err"], r["rules_abs_err"])
                    and r[f"{m}_abs_err"] > r["rules_abs_err"])
        print(f"{m}: answers outside the label's allowed range {out}/{len(scored)}; "
              f"closer than rules on {closer}, further on {worse}")

    print("\nExcluded (impossible) labels, what each approach said:")
    for r in excl:
        said = ", ".join(f"{m} {r[m]:g}" if r[m] is not None else f"{m} -" for m in ["rules"] + MODELS)
        print(f"  {r['id']} label {r['label']:g}% (allowed {r['allowed_low']:g}-{r['allowed_high']:.0f}): {said}"
              f"  [{r['name'][:35]}]")

if __name__ == "__main__":
    main()
