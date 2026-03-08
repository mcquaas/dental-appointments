#!/usr/bin/env bash
# Initialize git, commit all, and push to GitHub.
# Usage: ./scripts/git-init-and-push.sh
# Default: mcquaas/dental-appointments. Override: GITHUB_REPO=owner/repo or $0 owner/repo

set -e
cd "$(dirname "$0")/.."
REPO="${1:-${GITHUB_REPO:-mcquaas/dental-appointments}}"

if [[ ! -d .git ]]; then
  git init
fi

git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/${REPO}.git"

git add -A
git status
git commit -m "Dental AI Receptionist: triage, booking, WhatsApp, deploy to EC2" || true
git branch -M main
git push -u origin main

echo "Done. Repo: https://github.com/${REPO}"
