#!/usr/bin/env bash
# Deploys the committed HEAD to the VPS. Run from the repository root:
#   bash deploy/deploy.sh [user@host]
# Builds the frontend locally (the VPS has no Node and little RAM), ships the
# backend source + built frontend as a new release, migrates, and switches the
# `current` symlinks. The previous release stays on disk for rollback.
set -euo pipefail

TARGET="${1:-root@177.153.203.15}"
REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

if [ -n "$(git status --porcelain)" ]; then
  echo "Working tree has uncommitted changes; commit them first." >&2
  exit 1
fi

SHA=$(git rev-parse --short HEAD)
RELEASE="$(date +%Y%m%d%H%M%S)-$SHA"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

echo "==> Building frontend ($SHA)"
# The API URL comes from frontend/.env.production. Don't pass it as an env var
# here: Git Bash on Windows rewrites "/api/v1" into "C:/Program Files/Git/api/v1".
(cd frontend && pnpm install --frozen-lockfile --silent && env -u VITE_API_BASE_URL pnpm build >/dev/null)
if grep -rqE 'Program Files|localhost:8000' frontend/dist/assets/*.js; then
  echo "Build has a wrong API base URL baked in (expected /api/v1); aborting." >&2
  exit 1
fi
tar -czf "$WORK/frontend.tgz" -C frontend/dist .

echo "==> Packaging backend"
git archive --format=tar.gz -o "$WORK/backend.tgz" HEAD backend

echo "==> Uploading release $RELEASE"
scp -q "$WORK/frontend.tgz" "$WORK/backend.tgz" "$TARGET:/tmp/"

ssh "$TARGET" RELEASE="$RELEASE" bash -s <<'REMOTE'
set -euo pipefail
APP=/opt/financeflow
WEB=/var/www/financeflow
REL="$APP/releases/$RELEASE"

install -d -o financeflow -g financeflow "$REL"
tar -xzf /tmp/backend.tgz -C "$REL"
chown -R financeflow:financeflow "$REL"

echo "    installing Python deps"
sudo -u financeflow env HOME="$APP" UV_PYTHON_INSTALL_DIR="$APP/.python" \
  bash -c "cd '$REL/backend' && uv sync --frozen --no-dev --python 3.12 -q"

echo "    running migrations"
sudo -u financeflow bash -c "cd '$REL/backend' && set -a && . $APP/shared/backend.env && set +a && .venv/bin/alembic upgrade head"

install -d "$WEB/releases/$RELEASE"
tar -xzf /tmp/frontend.tgz -C "$WEB/releases/$RELEASE"
rm -f /tmp/frontend.tgz /tmp/backend.tgz

healthy() {
  for i in $(seq 1 20); do
    curl -fsS http://127.0.0.1:8001/health >/dev/null 2>&1 && return 0
    sleep 1
  done
  return 1
}

PREV_APP=$(readlink "$APP/current" || true)
PREV_WEB=$(readlink "$WEB/current" || true)

echo "    switching to $RELEASE"
ln -sfn "$REL" "$APP/current"
ln -sfn "$WEB/releases/$RELEASE" "$WEB/current"
systemctl restart financeflow-api

if ! healthy; then
  echo "API failed to start:"; journalctl -u financeflow-api -n 40 --no-pager
  if [ -n "$PREV_APP" ] && [ -n "$PREV_WEB" ]; then
    echo "    rolling back to $(basename "$PREV_APP")"
    ln -sfn "$PREV_APP" "$APP/current"
    ln -sfn "$PREV_WEB" "$WEB/current"
    systemctl restart financeflow-api
  fi
  exit 1
fi

# Keep the 3 most recent releases of each.
ls -1dt "$APP"/releases/* | tail -n +4 | xargs -r rm -rf
ls -1dt "$WEB"/releases/* | tail -n +4 | xargs -r rm -rf
echo "    healthy"
REMOTE

echo "==> Deployed $RELEASE"
