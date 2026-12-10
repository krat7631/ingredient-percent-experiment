# Estimating hidden ingredient percentages: rules vs LLM

A small, pre-registered experiment: should a tool estimate the missing percentage of an ingredient from a UK food label using label-ordering **rules**, an **LLM**, or neither, and on which products?

- **Write-up:** [WRITEUP.md](WRITEUP.md) (also as PDF: [WRITEUP.pdf](WRITEUP.pdf))
- **Pre-registration:** [work/PREREGISTRATION.md](work/PREREGISTRATION.md): success criterion, test set, exclusion rule and approaches, written before any results; amendments are dated and say why.

## Result in one line

On 38 products, the rules passed 34%; Claude Haiku 5.5 74%, Sonnet 5.5 68%, Opus 5.5 82% (pass = within ±5 points for labels ≥10%, within 2× below 10%; bar = 70%). Decision: never the rules alone; Haiku for ingredients in 2nd place or later, Opus for the first ingredient. The sample is small; see the write-up for the uncertainty.

## Files

| File | What it is |
|---|---|
| `work/sample.py` | Draws the stratified test set (seed 42) → `my_ids.txt`, `sample.csv` |
| `work/run_models.py` | Sends each prompt to Claude Haiku / Sonnet / Opus 5.5, one fresh headless session per product, no tools → `llm_<model>.csv` |
| `work/score.py` | Applies the pre-registered criterion and exclusion rule; prints pass rates by group → `results.csv` |
| `work/rules.csv` | Output of the provided rules baseline on the test set |
| `work/prompts.jsonl` | The exact prompts sent (provided `prompt_v1`, unchanged) |
| `work/llm_*.csv` | Every model answer, with the exact model id and equivalent API cost |
| `work/results.csv` | One row per product: label, allowed range, every approach's estimate, pass/fail, error |

## Running it

The scripts expect the take-home's `starter/` folder (data, `estimate.py`, `prompt_v1.txt`) at the repository root. It is not included here. With it in place:

```bash
cd work
python sample.py
python ../starter/estimate.py rules --ids my_ids.txt --out rules.csv
python ../starter/estimate.py prompts --ids my_ids.txt --out prompts.jsonl
python run_models.py        # needs the Claude Code CLI (`claude`) logged in
python score.py
```

Python 3.9+, standard library only.

## Data

Product data is derived from [Open Food Facts](https://world.openfoodfacts.org) and is available under the [Open Database License (ODbL) v1.0](https://opendatacommons.org/licenses/odbl/1-0/); individual contents under the [Database Contents License](https://opendatacommons.org/licenses/dbcl/1-0/). The CSV and JSONL files here that contain product data are shared under the same licence.

## Tools

Claude Code wrote the scripts and helped draft the write-up. The criterion, sample design, exclusion rule and decision were mine.
