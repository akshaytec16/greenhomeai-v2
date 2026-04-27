#!/bin/bash
# GreenHomeAI v2 — One-Shot Setup Script
# Run this once on your own machine after cloning the repo.
# Usage: bash setup.sh

set -e  # stop on any error

echo ""
echo "============================================"
echo "  GreenHomeAI v2 — Environment Setup"
echo "============================================"
echo ""

# ── 1. Check Python version ───────────────────────────────────
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✅ Python $PYTHON_VERSION detected"

if [[ "$PYTHON_VERSION" < "3.10" ]]; then
  echo "❌ Python 3.10+ required. Please upgrade."
  exit 1
fi

# ── 2. Create virtual environment ────────────────────────────
echo ""
echo "Creating virtual environment (.venv)..."
python3 -m venv .venv

# ── 3. Activate and upgrade pip ──────────────────────────────
source .venv/bin/activate
pip install --upgrade pip --quiet

# ── 4. Install all dependencies ──────────────────────────────
echo "Installing Python packages (this takes 3–5 minutes)..."
pip install -r requirements.txt --quiet

echo ""
echo "✅ All packages installed"

# ── 5. Check Ollama ──────────────────────────────────────────
echo ""
if command -v ollama &> /dev/null; then
  echo "✅ Ollama detected"
  echo "   Pulling Llama 3.1 model (this is a 4.7GB download, takes ~10 min)..."
  ollama pull llama3.1
  echo "✅ Llama 3.1 ready"
else
  echo "⚠️  Ollama not found."
  echo "   Install it from: https://ollama.com"
  echo "   Then run: ollama pull llama3.1"
fi

# ── 6. Verify key imports ─────────────────────────────────────
echo ""
echo "Verifying imports..."
python3 -c "
import lightgbm, sklearn, shap, pulp, pandas, duckdb, numpy
import fastapi, uvicorn, pydantic
import chromadb
from sentence_transformers import SentenceTransformer
print('✅ All packages verified successfully')
"

# ── 7. Create data directory reminder ────────────────────────
echo ""
echo "============================================"
echo "  Setup Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "  1. Download BER data from:"
echo "     https://www.seai.ie/data-and-insights/seai-statistics/ber-statistics/"
echo "     → Place the CSV file in:  data/"
echo ""
echo "  2. Activate your environment:"
echo "     source .venv/bin/activate"
echo ""
echo "  3. Tell Claude: 'We are starting Phase 1. Run the data pipeline.'"
echo ""
