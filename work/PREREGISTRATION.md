# Pre-registration

Written 2026-12-10 13:46 EST, before running either approach on the test set.

## Question

Should a tool estimate missing ingredient percentages with the rules, the LLM, or neither? On which products would we trust each one?

## Success criterion

An estimate **passes** for a product if:

- the label value is **10% or more**, and the estimate is within **±5 percentage points** of it; or
- the label value is **under 10%**, and the estimate is within **2× either way** (between half and double the label value).

A method is **good enough to use** on a group of products if it passes on **at least 70%** of them.

- If neither method reaches 70% → **neither** (for that group of products).
- If one method reaches 70% → use that method.
- If both reach 70% → prefer the one with the higher pass rate; if they are within 5 points of each other, prefer the rules (free, deterministic, explainable).

## Why

- Points alone hide large mistakes on small ingredients (1.8% estimated as 6.8% passes ±5 points but is almost 4× wrong). A ratio alone is too loose on big ingredients and too harsh on tiny ones, where label values are least reliable.
- 10% is the cutoff because ±5 points is half or more of the value below 10%, so a ratio becomes the fairer test there.
- 70% means a user can rely on most estimates while still expecting to check some.

## Test set (added 2026-12-10, still before any method was run on it)

42 products: 7 at random (seed 42) from each of 6 groups = target position (1st / 2nd–3rd / 4th or later) × whether the label declares a percentage for another ingredient (yes / no). Results are reported per position group (14 each) and per declared/not group (21 each); single groups of 7 are too small to judge alone. The "4th or later, none declared" group had only 9 products in the whole dataset.

## Excluding impossible labels (added 2026-12-10, before any method was run)

A label value is **excluded from pass rates** if it is impossible under the label's own ordering: above 100 / its position, heavier than a declared ingredient above it, lighter than a declared ingredient below it, or making the declared percentages sum past 100. Both methods are still run on these products and what they did is reported separately.

This rule removes 4 of the 42: P006, P071, P161, P181 (all above 100 / position). P059 and P107 have odd target names but possible values, so they stay. Scored set: 38 products.

## Approaches (added 2026-12-10, before any method was run on the test set)

1. **Rules**: `starter/estimate.py rules`, unchanged.
2. **LLM**: `starter/prompt_v1.txt`, unchanged, pasted by hand into a chat assistant, one product per prompt, $0. The model name is recorded at run time. The first number in each reply is the estimate, as in `run_llm.py`.
3. **LLM clipped to the rules' range**: the LLM's answer moved into the range the label's ordering allows (the same lower and upper bounds `estimate.py` computes). Post-processing only; no extra model calls.

Why prompt v1 unchanged: no evidence yet that it needs changing; the most likely fix (respecting the label's ordering) is tested by approach 3 at no cost.

## Amendment: how the LLM is run (2026-12-10, before any LLM answer or score was seen)

Changed from pasting by hand to running each prompt automatically, to fit the time left. Method: `claude -p` (Claude Code CLI, headless) with **no tools**, no MCP servers, a one-line neutral system prompt ("You are a helpful assistant."), started in an empty folder, **one fresh session per product**, so the model sees only the prompt text, exactly as in a new chat. Runs on the user's Claude subscription ($0 API spend); the CLI's reported equivalent API cost is recorded.

Three models instead of one, each judged separately with the same criterion and its own clipped variant:

- Claude Haiku 5.5: the model a tool would realistically run at scale
- Claude Sonnet 5.5: mid-size
- Claude Opus 5.5: best case for the LLM approach

Reason: asking whether the answer depends on model size is part of "should the tool use an LLM". Decision rule for the LLM: for each group of products, the LLM counts as good enough if **any** model reaches 70%; the recommendation names the **cheapest** model that does, because cost scales with every product. The tie-break with the rules is unchanged.

## Disclosure

Before writing this, I saw one number: the unchanged rules baseline puts 43% of all 200 products within ±5 points (median error 6.4 points). I had not seen any LLM output or any per-product results.
