# Rules or an LLM for missing ingredient percentages?

## 1. Goal

**Question.** Should a tool estimate missing ingredient percentages with the label-ordering rules, an LLM, or neither, and on which products?

**Success criterion** (written before any run):

- An estimate **passes** if within **±5 percentage points** of the label when the label says 10% or more, or within **2× either way** below 10% (points alone would pass 1.8% estimated as 6.8%).
- A method is **good enough** on a group if **at least 70%** pass. If both are, the higher pass rate wins; within 5 points, the rules win (free, explainable).

Before writing this I had seen one number: the rules put 43% of all 200 products within ±5 points.

## 2. What I ran

**Products.** 42, random (fixed seed), 7 from each of 6 groups: target position (1st / 2nd–3rd / 4th+) × whether another percentage is declared, so I can say *which* products each method suits.

**Bad labels.** Rule fixed in advance: exclude values impossible under the label's own ordering (e.g. 70% for the 6th ingredient, max 17%). Four went: nutrition-panel text, split ingredient names, a "cocoa solids 90%" claim. **38 scored.**

**Approaches.**

1. **Rules**: the starter script, unchanged.
2. **LLM**: `prompt_v1` unchanged (no evidence it needed changing); one fresh session per product, no tools or files, neutral system prompt. Three models (Claude Haiku 5.5, Sonnet 5.5, Opus 5.5) to test whether size matters; the pre-set rule names the *cheapest* model that passes.
3. **LLM clipped** into the range the ordering allows: the likeliest prompt fix, tested free.

I switched from pasting into a chat to scripted calls for time, recorded before seeing any answer.

**Cost.** $0: calls ran on my Claude subscription via the Claude Code command line. Equivalent API price $1.31 (Haiku $0.02, Sonnet $0.47, Opus $0.82), plus one test call outside the sample.

**Tools.** Claude Code wrote the scripts and helped draft this write-up. Criterion, sample design, exclusion rule and decision are mine.

**Code, data and pre-registration:** [github.com/krat7631/ingredient-percent-experiment](https://github.com/krat7631/ingredient-percent-experiment)

## 3. Results

| Approach | All (38) | 1st ingredient (14) | 2nd–3rd (12) | 4th+ (12) | Median error |
|---|---|---|---|---|---|
| Rules | **34%** | 14% | 42% | 50% | 6.5 pts |
| Haiku 5.5 | **74%** | 64% | 75% | 83% | 3.0 pts |
| Sonnet 5.5 | **68%** | 50% | 75% | 83% | 2.0 pts |
| Opus 5.5 | **82%** | 71% | 92% | 83% | 1.8 pts |

Clipping changed nothing: LLM answers broke the ordering twice in 114. **Rules** are worst on the first ingredient, which they set from list length alone: bacon (87% pork) gets 44%.

**Failures I read** (appendix):

- **Big main ingredients come out low.** Every LLM miss of 10+ points on a first ingredient was an underestimate: tomato in Heinz sauce (75%; models 45–60), oats in Jordans granola (68%; 40–58), wheat flakes in Fruit & Fibre (73%; Haiku 30, Sonnet 38).
- **Small ingredients in the product name come out high.** Strawberry Kefir: 1% purée (models 5–9.5%); Maple Syrup granola: 2% syrup (3–5%). The name promises more than the recipe holds.
- **Some failures are probably the label's**: a crispbread listing "rye flour 85%" then "rye flour" again; a stock cube's "vegetables 24%" (all models 11–14%).
- **Excluded labels.** For "Steamed" at 90%, Haiku and Opus also said 90, likely reading "Brown Basmati Rice (Steamed)": a real value under the wrong name. No model copied the chocolate bars' cocoa claims.

## 4. Decision

- **Never use the rules alone**: below 70% in every group.
- **Use an LLM, split by position** (always visible on the label):
  - **2nd place or later: Claude Haiku 5.5**, 79% (19 of 24), about $0.0006 per product;
  - **first ingredient: Claude Opus 5.5**, the only model passing there, 71% (10 of 14), about $0.02 per product.
- **Skip clipping**: it adds nothing.

For a safety reader: a wrong first-ingredient estimate is usually too low; an estimate for the ingredient a product is named after, usually too high.

**What I am unsure of**

- **Sample size.** 74% of 38 means anywhere from 58% to 85%; Opus's 71% on first ingredients rests on 10 of 14 (45–88%). The LLM beating the rules is clear; any model truly clearing 70% is not. Until confirmed, I would show LLM values as flagged estimates, not facts.
- **Who is tested.** Every product here declares a percentage, usually because the ingredient is featured. Products declaring nothing, the real use case, may differ.
- **Repeatability.** One answer per product; variation between runs is unmeasured.

**With another day:** ~150 products weighted to first ingredients, Haiku and Opus, three runs each; check disputed labels against Open Food Facts photos; one prompt change aimed at the low first-ingredient misses, judged on fresh products.

---

## Appendix

**Pass rates by group** (* meets 70%). n = 38 after excluding P006, P071, P161, P181.

| Approach | Other % declared (20) | None declared (18) | Label ≥10% (22) | Label <10% (16) |
|---|---|---|---|---|
| Rules | 35% | 33% | 23% | 50% |
| Haiku 5.5 | 65% | 83%* | 68% | 81%* |
| Sonnet 5.5 | 70%* | 67% | 59% | 81%* |
| Opus 5.5 | 80%* | 83%* | 77%* | 88%* |

**Products failed by two or more models** (label vs rules / Haiku / Sonnet / Opus)

| Id | Product | Target (position) | Label | Rules | H | S | O |
|---|---|---|---|---|---|---|---|
| P009 | Heinz cherry tomato & basil sauce | Tomato (1) | 75 | 33.1 | 45 | 55 | 60 |
| P196 | Jordans Super Nutty Granola | Oat flakes (1) | 68 | 38.6 | 40 | 55 | 58 |
| P182 | Mr Organic baked beans | Haricot beans (1) | 60 | 38.6 | 52 | 52 | 51 |
| P074 | Tesco Fruit & Fibre | Wheat flakes (1) | 73 | 27.8 | 30 | 38 | 72 |
| P059 | Kallø vegetable stock cubes | Vegetables (3) | 24 | 11.8 | 14 | 12 | 11 |
| P076 | Ryvita black pepper crispbread | Black pepper (3) | 3.5 | 15 | 1 | 1.5 | 2 |
| P021 | Activia Strawberry Kefir | Strawberry purée (4) | 1 | 7.5 | 9.5 | 5 | 5 |
| P037 | Kallø veggie cakes | Green peas (5) | 6 | 7 | 3.5 | 2 | 1.5 |

**Test set** (seed 42). 1st ingredient: P003 P005 P008 P009 P010 P019 P026 P069 P074 P122 P138 P177 P182 P196. 2nd–3rd: P001 P020 P059 P068 P071 P076 P093 P118 P132 P133 P157 P161 P168 P192. 4th+: P006 P017 P021 P036 P037 P046 P054 P063 P107 P150 P165 P171 P181 P194.
