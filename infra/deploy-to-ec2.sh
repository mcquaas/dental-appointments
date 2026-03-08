#!/usr/bin/env bash
# Deploy dental app to dental.proxant.ai (EC2).
# Run from repo root: ./infra/deploy-to-ec2.sh          # full deploy (sync + build + start)
#                      ./infra/deploy-to-ec2.sh sync    # only sync code + .env, then SSH to build/test
# Uses backend/.env for secrets; sets APP_BASE_URL and CORS for production.

set -e
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KEY="$REPO_ROOT/infra/dental-proxant-key.pem"
HOST="ec2-user@dental.proxant.ai"
APP_BASE_URL="https://dental.proxant.ai"
SYNC_ONLY="${1:-}"

if [[ ! -f "$KEY" ]]; then
  echo "Missing $KEY - cannot deploy."
  exit 1
fi

# Production .env from local .env (override URL and CORS)
ENV_PROD="/tmp/dental-app-production.env"
if [[ -f "$REPO_ROOT/backend/.env" ]]; then
  sed -e "s|APP_BASE_URL=.*|APP_BASE_URL=$APP_BASE_URL|" \
      -e "s|CORS_ORIGINS=.*|CORS_ORIGINS=https://dental.proxant.ai|" \
      "$REPO_ROOT/backend/.env" > "$ENV_PROD"
else
  cp "$REPO_ROOT/backend/.env.example" "$ENV_PROD"
  sed -i.bak "s|APP_BASE_URL=.*|APP_BASE_URL=$APP_BASE_URL|" "$ENV_PROD" 2>/dev/null || true
  echo "Using .env.example - add OPENAI and TWILIO on server if needed."
fi

echo "Syncing code..."
rsync -avz --delete \
  --exclude node_modules --exclude .venv --exclude .next --exclude '*.db' \
  --exclude backend/.env --exclude backend.log --exclude frontend.log \
  -e "ssh -i \"$KEY\" -o StrictHostKeyChecking=accept-new" \
  "$REPO_ROOT/" "$HOST:/opt/dental-app/"

echo "Uploading production .env..."
scp -i "$KEY" -o StrictHostKeyChecking=accept-new "$ENV_PROD" "$HOST:/opt/dental-app/backend/.env"

if [[ "$SYNC_ONLY" == "sync" ]]; then
  echo ""
  echo "Sync only. SSH to the server and run build/start there:"
  echo "  ssh -i $KEY $HOST"
  echo ""
  echo "Then on the server:"
  echo "  cd /opt/dental-app/backend && .venv/bin/pip install -q -e . && .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 &"
  echo "  cd /opt/dental-app/frontend && npm ci --legacy-peer-deps && npm run build && npm start &"
  rm -f "$ENV_PROD"
  exit 0
fi

echo "Running on server: install deps, build, start backend and frontend..."
ssh -i "$KEY" "$HOST" "bash -s" << 'REMOTE'
set -e
cd /opt/dental-app

# Backend (needs Python 3.11+)
PYTHON=python3
if ! python3.11 --version &>/dev/null; then
  echo "Installing Python 3.11..."
  sudo dnf install -y python3.11 python3.11-pip 2>/dev/null || true
fi
command -v python3.11 &>/dev/null && PYTHON=python3.11
cd /opt/dental-app/backend
$PYTHON -m venv .venv 2>/dev/null || true
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -e .
pkill -f 'uvicorn app.main:app' 2>/dev/null || true
sleep 1
nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 > /opt/dental-app/backend.log 2>&1 &
echo "Backend started on 8000."

# Frontend (install Node if missing)
export PATH="/usr/local/bin:$PATH"
if ! command -v node &>/dev/null; then
  echo "Installing Node.js..."
  curl -sL https://rpm.nodesource.com/setup_20.x | sudo bash - 2>/dev/null || true
  sudo dnf install -y nodejs 2>/dev/null || true
fi
cd /opt/dental-app/frontend
npm ci --quiet --legacy-peer-deps
npm run build
pkill -f 'next start' 2>/dev/null || true
pkill -f 'node.*next' 2>/dev/null || true
sleep 1
nohup npm start > /opt/dental-app/frontend.log 2>&1 &
echo "Frontend started on 3000."
REMOTE

echo ""
echo "Deploy done. App: https://dental.proxant.ai (ensure nginx+SSL is set up)."
echo "If 502/connection refused, run on server: sudo bash /opt/dental-app/infra/letsencrypt-setup.sh (or check nginx)."
rm -f "$ENV_PROD"
