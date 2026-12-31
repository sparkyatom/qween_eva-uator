# Synthetic example submissions

This directory contains **synthetic teaching examples**, not real student submissions. They demonstrate the evaluator's Assignment 5 and Assignment 6 workflows.

## Directory structure

```text
examples/submissions/
├── Assignment_5/
│   ├── island_correct.c
│   └── island_missing_diagonals.c
└── Assignment_6/
    ├── histogram_correct.c
    └── histogram_wrong_bin_index.c
```

## What each file demonstrates

| File | Purpose | Expected observation |
|---|---|---|
| `Assignment_5/island_correct.c` | Recursive island detection | Checks bounds, marks visited cells and explores all eight neighbours. |
| `Assignment_5/island_missing_diagonals.c` | Deliberately flawed island detection | Checks only four directions; diagonal connectivity is missed. |
| `Assignment_6/histogram_correct.c` | Histogram of marks | Uses `K = M/B + 1`, initializes all bins and increments `marks[i]/B`. |
| `Assignment_6/histogram_wrong_bin_index.c` | Deliberately flawed histogram | Uses `bin_size + 1` in the bin-index calculation. |

The flawed examples are intentionally syntactically valid so they can pass GCC's syntax-only check and reach the LLM assessment stage. Model scores can vary; these examples do not prescribe a guaranteed mark.

## Run the examples

From the repository root, make sure Ollama is running and the configured model is available, then run:

```bash
python3 src/evaluate_assignments.py \
  --input-dir ./examples/submissions \
  --output-dir ./example_evaluation_output \
  --model qwen2.5-coder:7b \
  --ollama-url http://127.0.0.1:11434
```

The output directory is created separately and contains JSON and CSV reports. It is intentionally not stored in this examples directory.

**Important:** GCC checks syntax only. The evaluator does not execute these programs or verify their runtime output. Review model-generated marks before using them.
