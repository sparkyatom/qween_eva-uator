# Historical Evaluation Summary (Anonymized)

This summary is derived from the supplied aggregate evaluation export dated 12 November 2026. Individual identifiers, student source files, per-submission explanations, and raw result rows are not published.

## Recorded run

- Model: `qwen2.5-coder:7b`
- Inference: local Ollama API at `127.0.0.1:11434`
- Compiler check: GCC syntax-only (`-std=c11 -Wall -Wextra -fsyntax-only`)
- Assignments: 5 and 6
- C source files processed: **898**
- LLM assessments completed: **810**
- Syntax-check failures: **86**
- Evaluation errors: **2** (not student marks)

## Per-assignment processing

| Assignment | Files processed | LLM evaluated | Syntax errors | Evaluation errors |
|---|---:|---:|---:|---:|
| 5 | 470 | 428 | 40 | 2 |
| 6 | 428 | 382 | 46 | 0 |
| **Total** | **898** | **810** | **86** | **2** |

## Recorded score distribution

| Score | Records |
|---:|---:|
| 10/10 | 659 |
| 9/10 | 66 |
| 8/10 | 45 |
| 7/10 | 3 |
| 6/10 | 7 |
| 5/10 | 1 |
| 0/10 | 115 |

The 0/10 group includes the 86 GCC syntax failures under the configured grading policy and 29 zero scores returned by source-based LLM assessment. The two evaluation errors are excluded from this score distribution.

## Interpretation and limitations

These figures describe the output of one recorded run. They are **workflow and score-distribution counts, not independently validated accuracy measurements**. The supplied artifacts do not include a reference-grade comparison or runtime test benchmark. GCC `-fsyntax-only` checks syntax; it does not establish runtime correctness. LLM-generated marks require instructor review.
