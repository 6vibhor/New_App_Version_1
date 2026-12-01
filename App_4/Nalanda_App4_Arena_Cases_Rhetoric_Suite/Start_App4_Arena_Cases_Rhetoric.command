#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

export PRIVATE_DIR="${NKE_PRIVATE_DIR:-$HOME/.nke_private}"
mkdir -p "$PRIVATE_DIR/sessions" "$PRIVATE_DIR/logs"
chmod 700 "$PRIVATE_DIR"
[ -f "$PRIVATE_DIR/.env" ] && chmod 600 "$PRIVATE_DIR/.env"

if [ ! -f "$PRIVATE_DIR/.auth_token" ]; then
  python3 -c "import os, secrets, pathlib; d=pathlib.Path(os.environ.get('PRIVATE_DIR') or pathlib.Path.home()/'.nke_private'); p=d/'.auth_token'; p.write_text(secrets.token_hex(32)); p.chmod(0o600)"
fi
chmod 600 "$PRIVATE_DIR/.auth_token"

TOKEN="$(cat "$PRIVATE_DIR/.auth_token")"
if [ -z "${STUDIO_PORT:-}" ] && [ -f "$PRIVATE_DIR/.env" ]; then
  ENV_PORT=$(grep -E '^STUDIO_PORT=' "$PRIVATE_DIR/.env" | tail -n1 | cut -d'=' -f2- | tr -d '"\r ')
  [ -n "$ENV_PORT" ] && STUDIO_PORT="$ENV_PORT"
fi
PORT="${STUDIO_PORT:-8784}"

uv run uvicorn backend.server:app --host 127.0.0.1 --port "$PORT" &
SERVER_PID=$!

for _ in $(seq 1 30); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:${PORT}/api/health" || true)
  if [ "$code" = "200" ] || [ "$code" = "401" ]; then
    break
  fi
  sleep 0.5
done

URL="http://127.0.0.1:${PORT}/auth/bootstrap?token=${TOKEN}"
if command -v open >/dev/null 2>&1; then
  open "$URL"
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL"
fi
wait "$SERVER_PID"
