#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ ! -f backend/.env ]; then
  cp backend/.env.example backend/.env
  echo ""
  echo "===================================================="
  echo "  No API keys found -> running in DEMO MODE"
  echo "  The full UI works with sample outfit data."
  echo "  For real searches, paste your keys into:"
  echo "    backend/.env   (MISTRAL_API_KEY, SERPAPI_API_KEY)"
  echo "  then re-run:  bash run.sh"
  echo "===================================================="
  echo ""
fi

if ! pip show uvicorn >/dev/null 2>&1; then
  echo "Installing backend dependencies ..."
  pip install -q --timeout 60 --retries 8 -r backend/requirements.txt || \
  pip install -q --timeout 120 --retries 8 -r backend/requirements.txt
fi

if [ ! -d frontend/node_modules/next ]; then
  echo "Installing frontend dependencies (first run takes ~1 min) ..."
  cd frontend && npm install --no-audit --no-fund --fetch-retries=8 && cd ..
fi

echo "Starting API on port 8000 ..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir backend &
BACKEND_PID=$!
trap 'kill $BACKEND_PID 2>/dev/null' EXIT

sleep 3

echo "Starting web app on port 3000 ..."
echo ""
echo "  Open the forwarded 'Outfit Finder UI' port when it appears."
echo ""
cd frontend
npm run dev
