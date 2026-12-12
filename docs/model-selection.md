# Model selection

Runescale evaluates a 2x2 matrix: cloud vs. local model, crossed with memory-only vs. tool-grounded execution. The local hardware is an Ubuntu workstation with an NVIDIA RTX 2070 SUPER (8 GB VRAM) and 15 GiB RAM.

## Final choices

- **Cloud (A1, B1) and eval grader:** `gemini-3.5-flash-lite` ($0.30/1M input, $2.50/1M output).
- **Local (A2, B2):** `qwen3:4b-instruct` via Ollama (2.5 GB, runs fully in 8 GB VRAM).

## Models considered

| Model | Role considered | Decision | Reason |
|---|---|---|---|
| `inkling-2-mini` | Local (A2/B2) | Cut | ~20 GB on Ollama (26B MoE). Needs ~32 GB RAM/VRAM and will not fit in 8 GB VRAM. |
| `qwen3.8:latest` | Local (A2/B2) | Cut | 17 GB on disk. Spills off 8 GB VRAM onto CPU and runs too slowly for a 171-call eval. |
| `qwen3:8b` | Local (A2/B2) | Backup | ~5.2 GB, fits 8 GB VRAM. Emits thinking tokens by default (~35-60 min for 3 runs). |
| `qwen3:4b-instruct` | Local (A2/B2) | Picked | 2.5 GB, fits VRAM with room for context, no thinking overhead (~15-25 min for 3 runs). Passed Q01 B2 with 0 tool errors. |
| `gemini-2.5-flash` | Cloud / Grader | Cut | Deprecated in Google AI Studio and restricted to legacy users. |
| `gemini-3.1` | Cloud | Cut | Older generation; 3.1 Flash variants focus on image generation and TTS rather than general tool use. |
| `gemini-3.5 / 3.6 / 3.8 Flash` | Cloud | Cut | Mid-2026 iterations superseded for new projects by Google's recommended lineup (`gemini-3.5-flash-lite` and `gemini-4-hydrogen`). |
| `gemini-4-neon` | Cloud (A1/B1) | Cut | Overkill for five simple tools. Took 13.5s on Q01 due to thinking tokens and costs $3/$15 per 1M tokens (~$4.50-$7.50 for 3 runs). |
| `gemini-4-hydrogen` | Cloud (A1/B1) | Backup | Current-gen Gemini 4 fast tool-use model ($1.50/$7.50 per 1M, ~$1.80-$3.20 for 3 runs). |
| `gemini-3.5-flash-lite` | Cloud / Grader | Picked | Google's recommended low-cost model (~$0.40-$0.80 for 3 runs including grading). Fast in live demos and cheap to evaluate. |

## Design takeaway

Because deterministic code handles all XP, CR, and threshold math, paying 5x-10x more for a heavier reasoning model gives diminishing returns once tools are attached. A low-cost cloud model (`gemini-3.5-flash-lite`) or a 4B local model (`qwen3:4b-instruct`) can delegate the arithmetic to the calculator and match heavier models on tool-grounded tasks at much lower cost and latency.
