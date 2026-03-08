#!/usr/bin/env bash
# Run from repo root. Copies letsencrypt-setup.sh to EC2 and runs it there (sudo).
# Usage: CERTBOT_EMAIL=you@proxant.ai ./infra/run-letsencrypt-remote.sh

set -e
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KEY="$REPO_ROOT/infra/dental-proxant-key.pem"
HOST="ec2-user@dental.proxant.ai"
SETUP="$REPO_ROOT/infra/letsencrypt-setup.sh"

if [[ ! -f "$KEY" ]] || [[ ! -f "$SETUP" ]]; then
  echo "Missing key or setup script."
  exit 1
fi

echo "Copying letsencrypt-setup.sh to server and running (sudo)..."
scp -i "$KEY" -o StrictHostKeyChecking=accept-new "$SETUP" "$HOST:/tmp/letsencrypt-setup.sh"
ssh -i "$KEY" "$HOST" "sudo bash /tmp/letsencrypt-setup.sh"

echo "Done. Test: https://dental.proxant.ai"
