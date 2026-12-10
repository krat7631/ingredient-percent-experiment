"""Run prompts.jsonl through three Claude models, one fresh headless session per product.

    python run_models.py                 # all three models
    python run_models.py haiku           # just one

Each call: `claude -p <prompt>` with no tools, no MCP servers, a neutral one-line system prompt,
started in an empty folder, no saved session. The model sees only the prompt text (like a new chat).
The estimate is the first number in the reply, the same rule as starter/run_llm.py.
Writes llm_<model>.csv (id, target, estimate_percent, raw_answer, model_id, cost_usd).
Re-running skips products that already have an answer, so a failed call can be retried cheaply.
"""
import csv
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = ["haiku", "sonnet", "opus"]
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")  # same as starter/run_llm.py
SYSTEM = "You are a helpful assistant."
EMPTY_DIR = Path(tempfile.mkdtemp(prefix="llm_empty_"))  # no files for the model to see
PARALLEL = 6


def ask(model, prompt):
    cmd = ["claude", "-p", prompt, "--model", model, "--tools", "", "--strict-mcp-config",
           "--system-prompt", SYSTEM, "--no-session-persistence", "--output-format", "json"]
    out = subprocess.run(cmd, cwd=EMPTY_DIR, capture_output=True, text=True, timeout=300)
    d = json.loads(out.stdout)
    if d.get("is_error"):
        raise RuntimeError(d.get("result") or d.get("subtype"))
    text = (d.get("result") or "").strip()
    m = NUMBER.search(text)
    return {"estimate_percent": m.group(0) if m else "", "raw_answer": text[:300],
            "model_id": ",".join(d.get("modelUsage", {})), "cost_usd": f"{d.get('total_cost_usd', 0):.6f}"}


def run(model):
    path = HERE / f"llm_{model}.csv"
    prompts = [json.loads(line) for line in open(HERE / "prompts.jsonl")]
    done = {}
    if path.exists():
        done = {r["id"]: r for r in csv.DictReader(open(path)) if r["raw_answer"]}
    todo = [p for p in prompts if p["id"] not in done]

    def one(p):
        try:
            return p["id"], ask(model, p["prompt"])
        except Exception as e:  # keep going; the row stays empty and is retried next run
            print(f"  {model} {p['id']} failed: {e}", file=sys.stderr)
            return p["id"], None

    with ThreadPoolExecutor(PARALLEL) as pool:
        for pid, res in pool.map(one, todo):
            if res:
                done[pid] = {"id": pid, **res}

    fields = ["id", "target", "estimate_percent", "raw_answer", "model_id", "cost_usd"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for p in prompts:
            r = done.get(p["id"], {})
            w.writerow({"id": p["id"], "target": p["target"], **{k: r.get(k, "") for k in fields[2:]}})
    answered = sum(1 for p in prompts if p["id"] in done)
    cost = sum(float(r.get("cost_usd") or 0) for r in done.values())
    print(f"{model}: {answered}/{len(prompts)} answered -> {path.name}; equivalent API cost ${cost:.4f}")


if __name__ == "__main__":
    for m in sys.argv[1:] or MODELS:
        run(m)
