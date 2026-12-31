# Local LLM-Based Programming Assignment Evaluator

A resumable C programming assignment evaluation pipeline combining **GCC syntax checking** with **Qwen2.5-Coder running locally through Ollama**. It assesses source code against assignment-specific rubrics and generates JSON and CSV reports.

> **Important:** This is an LLM-assisted source-code review tool, not a runtime autograder. GCC runs with `-fsyntax-only`; submitted programs are not executed and output is not compared with test cases. Human review of model-generated marks is required.

## 1. How it works

```text
C submissions -> discover Assignment 5/6 files -> GCC syntax check
       -> assignment-specific rubric prompt -> Qwen2.5-Coder via Ollama
       -> structured assessment -> checkpoint + JSON/CSV reports
```

## Project flow diagram

The diagram below shows the complete evaluation pipeline, from C submissions to the final reports.

```mermaid
flowchart TD
    A["C source submissions"] --> B["Discover .c files"]
    B --> C["Identify assignment and submission"]
    C --> D{"Assignment 5 or 6?"}
    D -- "No" --> U["SKIPPED_UNKNOWN_ASSIGNMENT"]
    D -- "Yes" --> E["Check source size"]
    E --> F["GCC syntax-only validation"]
    F --> G{"Syntax check passed?"}
    G -- "No" --> H["Record SYNTAX_ERROR<br/>Configured score: 0/10"]
    G -- "Yes" --> I["Load assignment-specific question and rubric"]
    I --> J["Build evaluation prompt with C source"]
    J --> K["Ollama local API"]
    K --> L["Qwen2.5-Coder model"]
    L --> M["Receive structured JSON"]
    M --> N["Normalize score, verdict and explanation"]
    N --> O["Record EVALUATED result"]
    K -. "Request/model failure" .-> P["EVALUATION_ERROR<br/>Not a student score"]
    U --> Q["Persist checkpoint"]
    H --> Q
    O --> Q
    P --> Q
    Q --> R["evaluation_results.json"]
    Q --> S["Assignment 5 CSV"]
    Q --> T["Assignment 6 CSV"]
    Q --> V["Combined CSV"]
    R --> W["Human review of marks and explanations"]
    S --> W
    T --> W
    V --> W
```

**Execution boundary:** GCC checks syntax only. The evaluator does not run the submitted C programs. Qwen assesses source code against the relevant rubric, and the generated assessment should be reviewed by a human.

## 2. Repository structure

```text
qween_eva-uator/
├── src/evaluate_assignments.py
├── examples/submissions/
│   ├── Assignment_5/
│   └── Assignment_6/
├── docs/evaluation-summary.md
├── requirements.txt
├── run_evaluation.sh
├── .gitignore
└── README.md
```

The included examples are synthetic. Do not add real student submissions, student identifiers, or private evaluation reports to this public repository.

## 3. Requirements

- Linux (Ubuntu/Debian commands are shown below)
- Python 3.9+
- GCC
- Ollama
- Qwen2.5-Coder model available in Ollama

The evaluator uses Python's standard library only; no extra Python packages are required.

Check your tools:

```bash
python3 --version
gcc --version
ollama --version
```

On Ubuntu/Debian, install Python, GCC and Git if needed:

```bash
sudo apt update
sudo apt install -y python3 gcc git
```

Install Ollama using https://ollama.com/download, then download the model:

```bash
ollama pull qwen2.5-coder:7b
ollama list
```

The 7B model needs sufficient system RAM/VRAM. If your machine cannot run it, use a smaller compatible model and pass its exact installed tag with `--model`.

## 4. Run on your own PC or laptop

### Step 1 — Clone the repository

```bash
mkdir -p ~/projects
cd ~/projects
git clone https://github.com/sparkyatom/qween_eva-uator.git
cd qween_eva-uator
```

If you already cloned it:

```bash
cd ~/projects/qween_eva-uator
git pull origin main
```

### Step 2 — Start Ollama

In a terminal:

```bash
ollama serve
```

If Ollama is already running as a service, do not start a second server. In another terminal, check the API:

```bash
ollama list
curl http://127.0.0.1:11434/api/tags
```

### Step 3 — Prepare your C submissions

The evaluator recursively searches for `.c` files. Use assignment-specific folders:

```text
my_submissions/
├── Assignment_5/
│   ├── student_001.c
│   └── student_002.c
└── Assignment_6/
    ├── student_003.c
    └── student_004.c
```

You can first test the setup with the synthetic examples in `examples/submissions/`.

### Step 4 — Run evaluation

From the repository root:

```bash
python3 src/evaluate_assignments.py \
  --input-dir ./examples/submissions \
  --output-dir ./example_evaluation_output \
  --model qwen2.5-coder:7b \
  --ollama-url http://127.0.0.1:11434
```

To evaluate your own submissions, change the input path:

```bash
python3 src/evaluate_assignments.py \
  --input-dir /absolute/path/to/my_submissions \
  --output-dir ./evaluation_output \
  --model qwen2.5-coder:7b \
  --ollama-url http://127.0.0.1:11434
```

### Step 5 — View the output

The output directory contains:

```text
evaluation_output/
├── evaluation_results.json
├── assignment_5_results.csv
├── assignment_6_results.csv
└── all_assignments_results.csv
```

Open the CSV files in Excel or LibreOffice Calc. The JSON file contains detailed records and run metadata.

## 5. Run on a remote Linux GPU server

### Option A — Run both the evaluator and Ollama on the GPU server (recommended)

**1. Connect from your PC:**

```bash
ssh YOUR_USERNAME@YOUR_GPU_SERVER
```

Replace the placeholders with your actual SSH username and server hostname/IP.

**2. Check server prerequisites:**

```bash
python3 --version
gcc --version
ollama --version
```

If Python or GCC is missing, use the server's approved installation method or ask the administrator. You may not have sudo access on a shared server.

**3. Clone the repository on the server:**

```bash
mkdir -p ~/projects
cd ~/projects
git clone https://github.com/sparkyatom/qween_eva-uator.git
cd qween_eva-uator
```

**4. Make sure the model is available:**

```bash
ollama pull qwen2.5-coder:7b
ollama list
```

Start Ollama if it is not already running:

```bash
ollama serve
```

In another server terminal, check:

```bash
curl http://127.0.0.1:11434/api/tags
```

**5. Copy your submission folder from your PC to the server.**

Run this on your **PC** (not inside the SSH session):

```bash
scp -r /path/to/my_submissions YOUR_USERNAME@YOUR_GPU_SERVER:~/my_submissions
```

For example:

```bash
scp -r ~/projects/my_submissions YOUR_USERNAME@YOUR_GPU_SERVER:~/my_submissions
```

**6. Run evaluation on the server:**

```bash
cd ~/projects/qween_eva-uator

python3 src/evaluate_assignments.py \
  --input-dir ~/my_submissions \
  --output-dir ~/evaluation_output \
  --model qwen2.5-coder:7b \
  --ollama-url http://127.0.0.1:11434
```

**7. Copy reports back to your PC.**

Run this on your **PC**:

```bash
scp -r YOUR_USERNAME@YOUR_GPU_SERVER:~/evaluation_output ~/projects/
```

### Option B — Run the evaluator on your PC, but use Ollama on the GPU server

Use this if your C files are on your PC and you want the GPU server to host the model. GCC must be installed on your PC because the evaluator runs there.

First, make sure Ollama is running on the GPU server and its API is bound to the server's localhost interface. Then, from a terminal on your **PC**, create an SSH tunnel:

```bash
ssh -L 11434:127.0.0.1:11434 YOUR_USERNAME@YOUR_GPU_SERVER
```

Keep that SSH session open. In another PC terminal, check the tunnel:

```bash
curl http://127.0.0.1:11434/api/tags
```

Now run the evaluator on your PC:

```bash
cd ~/projects/qween_eva-uator

python3 src/evaluate_assignments.py \
  --input-dir /path/to/my_submissions \
  --output-dir ./evaluation_output \
  --model qwen2.5-coder:7b \
  --ollama-url http://127.0.0.1:11434
```

**Security:** Do not expose Ollama port 11434 directly to the public internet. Use localhost or a protected SSH tunnel.

## 6. Use the launcher script

The repository includes `run_evaluation.sh`. Set the environment variables:

```bash
INPUT_DIR=./examples/submissions \
OUTPUT_DIR=./example_evaluation_output \
OLLAMA_MODEL=qwen2.5-coder:7b \
bash run_evaluation.sh
```

For a custom Ollama URL:

```bash
INPUT_DIR=/path/to/my_submissions \
OUTPUT_DIR=./evaluation_output \
OLLAMA_MODEL=qwen2.5-coder:7b \
OLLAMA_HOST=http://127.0.0.1:11434 \
bash run_evaluation.sh
```

## 7. Command-line options

See all options:

```bash
python3 src/evaluate_assignments.py --help
```

| Option | Description |
|---|---|
| `--input-dir` | Submission directory (required). |
| `--output-dir` | Output directory for reports. |
| `--model` | Installed Ollama model tag. |
| `--ollama-url` | Ollama API base URL. |
| `--gcc` | GCC executable name or path. |
| `--gcc-timeout` | Maximum seconds per syntax check. |
| `--llm-timeout` | Maximum seconds per LLM request. |
| `--retries` | Retries after an Ollama request failure. |
| `--max-source-mb` | Maximum accepted C source size in MB. |
| `--num-ctx` | Context-window setting sent to Ollama. |
| `--fresh` | Ignore existing checkpoint and start again. |

Completed records are checkpointed in `evaluation_results.json`. Re-running the same command can reuse completed records when a source file's hash has not changed. Use `--fresh` to ignore the previous checkpoint.

## 8. Troubleshooting

- **Connection refused:** Start Ollama and check `curl http://127.0.0.1:11434/api/tags`. If using a GPU server through an SSH tunnel, make sure the tunnel is still open.
- **Model not found:** Run `ollama list`; pull the model or pass the exact installed model tag.
- **GCC not found:** Install GCC on the machine running the evaluator.
- **No C files found:** Check that the input directory exists and contains `.c` files.
- **Unknown assignment:** Use directory names containing `Assignment_5` or `Assignment_6`, or filenames such as `asn5_student.c` and `asn6_student.c`.
- **Evaluation error:** Check Ollama connectivity, model availability and available memory. Re-running the command retries failed records.

## 9. Rubrics and limitations

The current evaluator includes two assignment rubrics:

- **Assignment 5:** Recursive island detection in a 2-D grid, including all eight neighbours and island-ID output.
- **Assignment 6:** Histogram of student marks using `K = M/B + 1` and bin index `marks[i]/B`.

The configured policy assigns 0/10 to GCC syntax-check failures. For compilable submissions, Qwen assesses source code against the relevant rubric. Correct but non-optimal implementations are intended to receive full marks; style and formatting are not grading criteria.

GCC syntax-only checking does not prove runtime correctness. The LLM can make mistakes, so review marks and explanations before using them for consequential grading. An `EVALUATION_ERROR` is a processing failure, not a student score.

## 10. Privacy and responsible use

- Obtain permission before processing student submissions.
- Keep student names, roll numbers, source files and detailed reports private.
- Do not commit real student work or raw evaluation exports to this public repository.
- Do not execute untrusted C programs on a shared server. This evaluator does not execute them.
- Keep the Ollama API private; do not expose it to untrusted networks.

## 11. Recorded evaluation summary

An anonymized aggregate summary is available in [`docs/evaluation-summary.md`](docs/evaluation-summary.md). The counts describe the recorded workflow; they are not model-accuracy measurements.

## License

No license is currently included. Add one only after confirming that you have the right to license the code and all included materials.
