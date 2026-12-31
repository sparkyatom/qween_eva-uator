# Local LLM-Based Programming Assignment Evaluator

A resumable evaluation pipeline for C programming assignments that combines **GCC syntax checking** with **Qwen2.5-Coder served locally through Ollama**. It produces structured, rubric-guided source-code assessments and JSON/CSV reports.

> **What this is:** an LLM-assisted source-code review workflow.
>
> **What this is not:** a sandboxed, execution-based autograder. The current implementation invokes GCC with `-fsyntax-only`; it does not execute submissions or compare program output against test cases. Model-generated marks should be reviewed by an instructor.

## Highlights

- Uses a locally hosted Ollama model; the evaluator does not require a hosted LLM API.
- Applies assignment-specific question descriptions and marking criteria for Assignments 5 and 6.
- Runs GCC syntax validation before sending compilable source files to the LLM.
- Requests structured JSON from Qwen and normalizes marks, verdicts, criteria, deductions, and explanations.
- Uses source SHA-256 hashes to resume from previously completed, unchanged submissions.
- Supports request retries, timeouts, a source-size limit, and periodic result persistence.
- Writes detailed JSON and per-assignment/combined CSV reports.

## Workflow

```text
C source submissions
        |
        v
Discover files and infer assignment
        |
        v
GCC syntax-only validation
        |
        +---- failure ----> record SYNTAX_ERROR (0/10 policy)
        |
        v
Build assignment-specific rubric prompt
        |
        v
Local Ollama API (Qwen2.5-Coder)
        |
        v
Parse and normalize structured JSON
        |
        v
Persist checkpoint + JSON/CSV reports
```

## Repository layout

```text
.
├── src/
│   └── evaluate_assignments.py
├── examples/
│   └── submissions/
│       └── README.md
├── docs/
│   └── evaluation-summary.md
├── run_evaluation.sh
├── requirements.txt
└── .gitignore
```

Real student submissions, student identifiers, question-paper files, and row-level evaluation exports are intentionally excluded from this public repository. Use only anonymized samples that you have permission to share.

## Requirements

- Linux (the recorded run was performed on a Linux GPU server)
- Python 3.9 or newer
- GCC
- Ollama running locally
- The selected Qwen2.5-Coder model already available in Ollama

The evaluator uses Python's standard library only; no additional `pip install` is required for the core script.

Check the environment:

```bash
python3 --version
gcc --version
ollama --version
ollama list
curl -s http://127.0.0.1:11434/api/tags
```

Start Ollama if it is installed but not running:

```bash
ollama serve
```

Keep the Ollama API bound to localhost or another appropriately protected interface. Do not expose port `11434` to an untrusted network.

## Input directory format

The evaluator recursively discovers `.c` files. Organize inputs by assignment so the evaluator can infer which rubric to apply:

```text
submissions/
├── Assignment_5/
│   ├── sample_001.c
│   └── sample_002.c
└── Assignment_6/
    ├── sample_003.c
    └── sample_004.c
```

The original workflow also recognizes assignment indicators in filenames and parent-directory names. Avoid putting real student identifiers in filenames in shared/public examples.

## Run an evaluation

From the repository root:

```bash
python3 src/evaluate_assignments.py \
  --input-dir /path/to/submissions \
  --output-dir ./evaluation_output \
  --model qwen2.5-coder:7b \
  --ollama-url http://127.0.0.1:11434
```

Or use the launcher:

```bash
INPUT_DIR=/path/to/submissions \
OUTPUT_DIR=./evaluation_output \
OLLAMA_MODEL=qwen2.5-coder:7b \
bash run_evaluation.sh
```

See all command-line options:

```bash
python3 src/evaluate_assignments.py --help
```

Options include `--model`, `--ollama-url`, `--gcc`, `--gcc-timeout`, `--llm-timeout`, `--retries`, `--max-source-mb`, `--num-ctx`, and `--fresh`.

## Output files

The output directory contains:

```text
evaluation_output/
├── evaluation_results.json
├── assignment_5_results.csv
├── assignment_6_results.csv
└── all_assignments_results.csv
```

The JSON stores run metadata and detailed records. CSV files support filtering and spreadsheet review. Treat these outputs as potentially sensitive: they may contain identifiers, source paths, code-review explanations, and compiler diagnostics. Do not publish raw exports without authorization and anonymization.

### Recorded statuses

- `EVALUATED`: GCC passed and the model returned an assessment.
- `SYNTAX_ERROR`: GCC syntax-only validation failed; the configured policy assigns 0/10.
- `EVALUATION_ERROR`: an infrastructure, model, or processing failure occurred; this is **not a student mark**.
- `SKIPPED_UNKNOWN_ASSIGNMENT`: the evaluator could not infer the assignment.

## Marking policy and limitations

The implementation configures each assignment as a 10-mark assessment. GCC syntax failures receive 0/10. For compilable submissions, Qwen is prompted to award full marks when the required functionality is met and deduct only for concrete functional or required-feature defects. Style, variable names, formatting, comments, time complexity, memory efficiency, and algorithmic optimality are not intended to affect marks.

This policy is implemented through prompts and program logic; it is not a guarantee that the model's judgment is correct. GCC `-fsyntax-only` does not establish runtime correctness. Human review is necessary for borderline assessments, and evaluation failures must remain separate from marks.

## Recorded experiment

An anonymized aggregate summary of the supplied run is available in [`docs/evaluation-summary.md`](docs/evaluation-summary.md). The run record reports 898 C files processed, with 810 LLM assessments, 86 syntax-check failures, and 2 evaluation errors. These are workflow counts, **not accuracy metrics**.

## Responsible use

- Obtain authorization before processing or sharing student work.
- Keep student identifiers, original submissions, and detailed raw results private unless disclosure is explicitly permitted.
- Do not execute untrusted submissions on a shared host. If runtime testing is added, use an isolated sandbox with CPU, memory, filesystem, and time limits.
- Review LLM-generated marks before using them for consequential grading.

## License

No license is included. Add one only after confirming that you have the right to license the code and all included materials.
