#!/usr/bin/env bash
set -euo pipefail

SKIP_INKLING=0
for arg in "$@"; do
  case "$arg" in
    --skip-inkling) SKIP_INKLING=1 ;;
    *) echo "Unknown flag: $arg (supported: --skip-inkling)" >&2; exit 1 ;;
  esac
done

echo "==> 1. Checking Node.js (need v24+)"
if ! command -v node >/dev/null 2>&1; then
  echo "Node.js not found. Install Node 24 on Ubuntu 24.04:"
  echo "  curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash - && sudo apt-get install -y nodejs"
  exit 1
fi
NODE_MAJOR=$(node -p "process.versions.node.split('.')[0]")
if [ "$NODE_MAJOR" -lt 24 ]; then
  echo "Found Node $(node -v), need v24+. Upgrade with:"
  echo "  curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash - && sudo apt-get install -y nodejs"
  exit 1
fi
echo "    Node $(node -v) OK"

echo "==> 2. Installing npm dependencies"
npm install

echo "==> 3. Checking Ollama"
if ! command -v ollama >/dev/null 2>&1; then
  echo "    Installing Ollama..."
  curl -fsSL https://ollama.com/install.sh | sh
fi

if ! curl -fsS http://localhost:11434/api/tags >/dev/null 2>&1; then
  echo "    Starting ollama serve in background (logs: /tmp/ollama.log)..."
  nohup ollama serve >/tmp/ollama.log 2>&1 &
  for _ in $(seq 1 15); do
    if curl -fsS http://localhost:11434/api/tags >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done
fi

if ! curl -fsS http://localhost:11434/api/tags >/dev/null 2>&1; then
  echo "Ollama did not start on localhost:11434. Check /tmp/ollama.log." >&2
  exit 1
fi
echo "    Ollama running on localhost:11434"

echo "==> 4. Pulling local models"
ollama pull qwen3:8b
if [ "$SKIP_INKLING" -eq 0 ]; then
  ollama pull inkling-2-mini
else
  echo "    Skipped inkling-2-mini (--skip-inkling)"
fi

echo "==> 5. Checking .env.local"
if [ ! -f .env.local ]; then
  cat > .env.local <<'EOF'
GEMINI_API_KEY=
# Optional overrides:
# GEMINI_MODEL=gemini-4-neon
# EXTRACTOR_MODEL=gemini-4-hydrogen
# OLLAMA_QWEN_MODEL=qwen3:8b
# OLLAMA_INKLING_MODEL=inkling-2-mini
# OLLAMA_BASE_URL=http://localhost:11434/v1
EOF
  echo "    Created .env.local. Paste your Gemini API key into GEMINI_API_KEY before running live calls."
elif ! grep -Eq '^(GEMINI_API_KEY|GOOGLE_GENERATIVE_AI_API_KEY)=.+' .env.local; then
  echo "    .env.local exists but GEMINI_API_KEY is empty. Add your Gemini API key before running live calls."
else
  echo "    .env.local has a Gemini API key"
fi

echo "==> 6. Running unit tests"
npm test

echo ""
echo "Ready. Next commands:"
echo "  npm run dev                                        # War Table UI at http://localhost:3000"
echo "  npm run eval:smoke                                 # Quick check (Q01 + S3, 1 run across all configs)"
echo "  npm run eval -- --configs B1,A1 --runs 1           # Gemini-only 1-run pass"
echo "  npm run eval                                       # Full run (6 configs x 29 queries x 3 runs)"
