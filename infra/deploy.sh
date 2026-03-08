#!/usr/bin/env bash
# Deploy dental app to EC2 (dental.proxant.ai).
# Run from repo root: ./infra/deploy.sh

set -e
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KEY="$REPO_ROOT/infra/dental-proxant-key.pem"
HOST="ec2-user@dental.proxant.ai"

if [[ ! -f "$KEY" ]]; then
  echo "Missing $KEY - cannot deploy."
  exit 1
fi

echo "Syncing code to server (excluding node_modules, .venv, .next)..."
rsync -avz --delete \
  --exclude node_modules --exclude .venv --exclude .next --exclude '*.db' \
  --exclude backend/.env \
  -e "ssh -i $KEY -o StrictHostKeyChecking=accept-new" \
  "$REPO_ROOT/" "$HOST:/opt/dental-app/"

echo ""
echo "Code uploaded. Next: SSH and run backend + frontend."
echo ""
echo "  ssh -i $KEY $HOST"
echo ""
echo "Then on the server:"
echo "  cd /opt/dental-app/backend"
echo "  cp .env.example .env   # then edit .env (OPENAI, TWILIO, APP_BASE_URL=https://dental.proxant.ai)"
echo "  python3 -m venv .venv && source .venv/bin/activate"
echo "  pip install -e . && uvicorn app.main:app --host 0.0.0.0 --port 8000 &"
echo "  cd /opt/dental-app/frontend"
echo "  npm ci && npm run build && npm start &"
echo ""
echo "App: http://dental.proxant.ai:3000   API: http://dental.proxant.ai:8000/docs"
