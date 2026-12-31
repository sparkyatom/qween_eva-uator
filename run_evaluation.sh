#!/usr/bin/env bash
set -euo pipefail

# Set INPUT_DIR to a directory containing Assignment_5/ and Assignment_6/.
INPUT_DIR="${INPUT_DIR:-./examples/submissions}"
OUTPUT_DIR="${OUTPUT_DIR:-./evaluation_output}"
MODEL="${OLLAMA_MODEL:-qwen2.5-coder:7b}"
OLLAMA_URL="${OLLAMA_HOST:-http://127.0.0.1:11434}"

python3 src/evaluate_assignments.py \
  --input-dir "$INPUT_DIR" \
  --output-dir "$OUTPUT_DIR" \
  --model "$MODEL" \
  --ollama-url "$OLLAMA_URL"
