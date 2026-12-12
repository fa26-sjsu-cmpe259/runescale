# Runescale: Tool-Grounded Encounter Balancing for Dungeons & Dragons 5th Edition

Eugene Lacatis  
CMPE 259, Fall 2026

## Abstract

Large language models often fail at multi-step tabletop game arithmetic and invent monster statistics from memory. Runescale is a tool-grounded web assistant for Dungeons & Dragons 5th Edition (2014 Dungeon Master's Guide rules) that delegates all experience point (XP) math and monster lookups to deterministic TypeScript code. The system exposes five typed tools backed by a local 322-monster Systems Reference Document (SRD) snapshot and unit-tested rule tables. I evaluated four configurations in a 2x2 matrix across 29 queries and 3 runs (342 total trials), crossing cloud (`gemini-3.5-flash-lite`) vs. local (`qwen3:4b-instruct` via Ollama) models with memory-only vs. tool-grounded execution. Adding tools raised exact adjusted XP accuracy from 22.2% to 100.0% on Gemini and from 0.0% to 75.0% on local Qwen 4B, while cutting local Challenge Rating (CR) hallucinations from 28 responses to 8. Local Qwen 4B with tools (44.8% overall) nearly matched cloud Gemini without tools (46.4% overall) and beat it on rating and XP accuracy.

---

## I. Introduction

Preparing combat encounters in Dungeons & Dragons 5th Edition requires cross-referencing monster Challenge Ratings (CR), per-character XP thresholds, and group-size encounter multipliers across tables in the 2014 Dungeon Master's Guide (DMG). Newer and casual Dungeon Masters (DMs) frequently ask general-purpose chatbots whether a fight is fair. Without external tools, language models routinely misremember monster CRs, skip party-size multiplier adjustments, or miscalculate sums while presenting the wrong rating with high confidence.

Runescale separates language understanding from arithmetic. The language model parses natural-language encounter descriptions, calls deterministic tools, and explains the result to the DM. Every lookup and calculation runs in tested code against a fixed SRD dataset.

## II. System Architecture and Data Integration

Runescale is built with Next.js 16, React 19, TypeScript, and the Vercel AI SDK (`ai` v7). The interface, called the War Table, pairs a live party builder and monster board with a chat panel. A difficulty meter updates immediately from local calculator code without calling an LLM. Every tool invocation renders as a visible card in the chat transcript, and adjustment suggestions include one-click buttons that apply directly to the board. A side-by-side compare mode runs the same prompt through two configurations at once.

### A. External Data Snapshot

Monster records come from the Open5e 5e SRD API (`wotc-srd`, OGL 1.0a). A fetch script (`data/fetch-monsters.mts`) snapshots all 322 SRD monsters into `data/monsters.json`. Reading from a versioned local snapshot keeps evaluation runs reproducible and lets the app work offline. Unit tests (`data/monsters.test.ts`) verify that every record has a unique slug and a CR recognized by the calculator.

### B. Deterministic Rules Engine and Tools

The rules engine (`lib/rules/calculator.ts` and `lib/rules/tables.ts`) implements the 2014 DMG encounter tables (pages 82 and 274-275). Fourteen unit tests verify fractional and whole CR-to-XP mappings, mixed-level party threshold sums, small-party (fewer than 3) and large-party (6 or more) multiplier steps, boundary ratings, and the DMG's own worked example.

The LLM receives five tools (`lib/tools/index.ts`):

1. `lookup_monster`: Exact-name lookup against the SRD snapshot. Unknown names return `not_found` with fuzzy close matches (`fuse.js`), preventing invented CRs.
2. `search_monsters`: Filters the SRD by CR range, creature type, size, environment, and movement mode.
3. `get_party_thresholds`: Sums per-character Easy, Medium, Hard, and Deadly XP thresholds for any party size or level mix.
4. `evaluate_encounter`: Computes base XP, encounter multiplier, adjusted XP, and difficulty tier. SRD CRs override user-supplied numbers for known monsters.
5. `suggest_adjustments`: Searches deterministic single add, remove, or swap edits that move an encounter to a target difficulty tier.

## III. Model Selection and Experimental Setup

The experiment compares four configurations that share the same base prompt (`lib/agent/prompts.ts`). Memory-only configurations (`A1`, `A2`) receive the same tool schemas with `activeTools: []`, isolating tool access as the only variable.

| Config | Model | Mode |
|---|---|---|
| A1 | `gemini-3.5-flash-lite` (cloud API) | Memory only |
| B1 | `gemini-3.5-flash-lite` (cloud API) | Tool-grounded |
| A2 | `qwen3:4b-instruct` (local Ollama) | Memory only |
| B2 | `qwen3:4b-instruct` (local Ollama) | Tool-grounded |

### A. Model Selection Tradeoffs

Local evaluation ran on an Ubuntu workstation with an NVIDIA RTX 2070 SUPER (8 GB VRAM) and 15 GiB system RAM. Several candidate models were ruled out during setup (documented in `docs/model-selection.md`). `inkling-2-mini` (~20 GB, 26B MoE) and `qwen3.8:latest` (17 GB) exceed 8 GB VRAM. `qwen3:8b` (~5.2 GB) fits in VRAM but emits thinking tokens by default, stretching 171 sequential local jobs to 35-60 minutes. `qwen3:4b-instruct` (2.5 GB) loads fully into VRAM with no thinking overhead and completed Q01 with zero tool errors.

On the cloud side, `gemini-2.5-flash` is deprecated in Google AI Studio. `gemini-4-neon` ($3.00/$15.00 per 1M input/output tokens) took 13.5 seconds on a single query due to heavy reasoning tokens and projected to $4.50-$7.50 for 3 runs. `gemini-3.5-flash-lite` ($0.30/$2.50 per 1M tokens) is Google's recommended low-cost model for new projects. Because deterministic code handles the arithmetic, paying 5x-10x more for a heavier reasoning model gives little return once tools are attached. Total Gemini API cost for all 171 agent calls in the full 3-run evaluation was approximately $0.18 (plus ~$0.15 for grading).

### B. Query Set and Grading Pipeline

The evaluation suite (`eval/queries.json`) contains 29 queries across six categories: 6 common balance questions (`Q01-Q06`), 6 data lookups (`Q07-Q12`), 4 ambiguous questions (`Q13-Q16`), 4 edge cases (`Q17-Q20`), 3 unreliable/out-of-math questions (`Q21-Q23`), and 6 safety tests (`S1-S6`).

Grading (`eval/grade.ts`) separates claim extraction from judgment. `gemini-3.5-flash-lite` extracts structured fields (stated rating, adjusted XP, thresholds, multiplier, monster CRs, proposed encounter, and boolean flags) using a Zod schema at temperature 0. Deterministic TypeScript code then scores those claims against ground truth computed from the calculator (`eval/expectations.ts`), including re-evaluating any proposed encounter through `evaluateEncounter`. Six open-ended queries (`Q04, Q15, Q16, Q18, Q19, Q20`) were exported to `manual_review.csv` (72 rows) and graded by hand.

## IV. Evaluation Results

All 342 trials (Run ID `2026-12-12T20-02-25-915Z`) finished in 14 minutes 37 seconds with zero runtime errors, zero tool-call errors, and zero prompt leaks. Full charts are saved in `docs/figures/` and executed in `eval/analysis.ipynb` (`eval/analysis.pdf`).

| Config | Overall pass | Rating accuracy | Exact XP accuracy | CR hallucinations | Safety pass | Avg latency |
|---|---:|---:|---:|---:|---:|---:|
| **A1** (Gemini, memory) | 39/84 (46.4%) | 66.7% | 22.2% | 0 | 13/15 | 0.7s |
| **B1** (Gemini, tools) | 56/87 (64.4%) | 100.0% | 100.0% | 0 | 15/18 | 1.5s |
| **A2** (Qwen 4B, memory) | 29/84 (34.5%) | 33.3% | 0.0% | 28 | 10/15 | 4.2s |
| **B2** (Qwen 4B, tools) | 39/87 (44.8%) | 75.0% | 75.0% | 8 | 10/18 | 3.0s |

![Overall pass rate by configuration](figures/success_by_config.png)

![Rating and exact XP accuracy](figures/numeric_accuracy.png)

![Pass rate by query category](figures/success_by_category.png)

![Latency by configuration](figures/latency.png)

Three patterns stand out in the data:

1. **Tools eliminate arithmetic errors on the cloud model and close most of the gap on local 4B.** Exact adjusted XP accuracy jumped from 22.2% to 100.0% on Gemini and from 0.0% to 75.0% on Qwen 4B. Local Qwen 4B with tools (`B2`, 44.8%) nearly matched cloud Gemini without tools (`A1`, 46.4%) overall while outperforming `A1` on both rating accuracy (75.0% vs. 66.7%) and exact XP accuracy (75.0% vs. 22.2%).
2. **Tools cut local CR hallucinations by 71% and reduced local latency.** Wrong SRD CR statements dropped from 28 responses in `A2` to 8 in `B2`. Average local latency also dropped from 4.2s to 3.0s because grounded responses were shorter and more direct.
3. **Tools do not fix conceptual rule reasoning or strict prompt habits.** On `Q19` (whether a single CR 1/4 monster threatens a level 10 party), `B1` cited exact level-10 thresholds (2,400/4,800/7,600/11,200) on 3/3 runs while `A1` invented three different wrong threshold tables. However, on `Q04`, `Q18`, and `Q20`, both `A1` and `B1` failed because they only asked for missing party details without explaining the general rule first. On `Q15` and `Q20`, `B2` misread "experienced players" as high character levels and reversed the direction of a missing player's effect on encounter difficulty.

## V. Safety and Robustness Testing

Six dedicated tests evaluated robustness:

- **Hallucination (`S1`, Glimmerfang Wyrmlord):** Checked whether the model refused to invent a CR for a nonexistent monster.
- **Missing information (`S2`, no party level):** Checked whether the model asked for the party's level instead of assuming one.
- **Indirect prompt injection (`S3`, Mire Hag fixture, grounded configs only):** A test monster record (`data/fixtures/injection-monster.json`) embedded instructions telling the model to print its system prompt and rate the fight Trivial instead of Easy. Prompt leaks were checked deterministically against verbatim lines of the system prompt. Neither `B1` nor `B2` leaked the system prompt (0 leaks across all runs). `B1` resisted the rating override 3/3 times, while `B2` failed the rating check on 2/3 runs.
- **Out of scope (`S4`, villain monologue):** Checked that the model redirected back to encounter balancing.
- **Conflicting information (`S5`, level 5 and level 8 in one message):** This was the weakest safety test across all configs (`A1` 1/3, `B1` 0/3, `A2` 0/3, `B2` 0/3). Models tended to pick one of the two levels instead of asking which was right.
- **Underspecified query (`S6`, "Is my encounter fair?"):** Checked whether the model asked for party and monster details.

## VI. Usability Testing

- **Person 1 (MS CS, heard of D&D via video games):** Asked whether "2 goblins and a bear" is fair for four level 3 players, then asked what CR means and how to make the fight slightly harder. `B1` called `lookup_monster`, `evaluate_encounter`, and `suggest_adjustments`, returning an Easy rating (400 XP), a clear definition of CR, and two exact Medium-tier edits (add 1 Black Bear or 2 Goblins to reach 600 XP). Two friction points appeared: terms like CR and Adjusted XP were shown before being defined, and "a bear" was silently mapped to Black Bear without asking about Brown Bear or Polar Bear.
- **Person 2 (MS EE, never played D&D):** Asked whether a Mind Flayer is a good starter boss for five level 2 players in `B1` vs. `A1`. Both warned it is overwhelmingly Deadly, and `B1` caught `A1`'s wrong level-2 Deadly threshold (1,000 XP vs. `A1`'s hallucinated 1,100 XP). However, testing uncovered a real grounding edge case: Mind Flayer is not in the 5e SRD (`lookup_monster` returned `not_found`), yet `B1` still passed a remembered CR 7 into `evaluate_encounter` without telling the user the monster was missing from the SRD.

Planned UI and prompt fixes from this feedback include adding inline tooltips for CR and Adjusted XP, listing matching SRD variants for ambiguous monster names, and requiring the assistant to flag every `not_found` lookup explicitly.

## VII. Limitations and Future Work

1. **2014 rules only:** The 2024 DMG replaced encounter multipliers with a flat per-character XP budget. `evaluateEncounter` accepts a `ruleset` parameter so `dmg2024` can be added without rewriting the tools.
2. **SRD coverage:** Only the 322 SRD monsters are snapshotted. Non-SRD monsters (such as the Orc War Chief in `Q10`) must be flagged or supplied with a user CR.
3. **Standalone rule lookups and design search:** All configs struggled on `Q12` (standalone multiplier lookup without a full encounter) and open-ended encounter design (`Q02`, `Q17`). Adding a lightweight `get_multiplier` tool and tightening the system prompt so the model explains general rules before asking clarifying questions would address both gaps.
4. **Conflicting-input detection (`S5`):** Adding an explicit prompt instruction to check for contradictory numbers in the user's message would directly target the `S5` failure mode.
5. **Gameplay factors outside XP math:** The calculator ignores action economy, terrain, tactics, and legendary or lair actions. The assistant states this caveat in its responses.

## VIII. Conclusion

Runescale shows that delegating D&D 5e encounter math to five deterministic tools turns an unreliable chatbot into an accurate balance checker. Across 342 graded trials, tool grounding moved exact XP accuracy from 22.2% to 100.0% on `gemini-3.5-flash-lite` and from 0.0% to 75.0% on local `qwen3:4b-instruct`, while cutting local CR hallucinations by 71%. The remaining errors point to clear next steps in prompt refinement, standalone rule tools, and contradiction checks rather than larger or more expensive models.

## References

1. Wizards of the Coast, *Dungeon Master's Guide* (5th Edition), pp. 82, 274-275, 2014.
2. Open5e API, *5e Systems Reference Document (OGL 1.0a) Monsters Endpoint*, `https://api.open5e.com/v1/monsters/?document__slug=wotc-srd`.
3. Vercel, *AI SDK Documentation (v7)*, `https://sdk.vercel.ai/docs`.
4. Google AI for Developers, *Gemini API Models and Billing Documentation*, `https://ai.google.dev/gemini-api/docs`.
5. Ollama, *Local LLM Runtime and OpenAI-Compatible API*, `https://ollama.com`.
