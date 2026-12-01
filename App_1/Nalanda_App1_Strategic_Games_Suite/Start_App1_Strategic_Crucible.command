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
PORT="${STUDIO_PORT:-8781}"

if command -v uv >/dev/null 2>&1; then
  uv run uvicorn backend.server:app --host 127.0.0.1 --port "$PORT" &
else
  python3 -m uvicorn backend.server:app --host 127.0.0.1 --port "$PORT" &
fi
SERVER_PID=$!

for _ in $(seq 1 30); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:${PORT}/api/health" || true)
  if [ "$code" = "200" ] || [ "$code" = "401" ]; then
    break
  fi
  sleep 0.5
done

URL="http://127.0.0.1:${PORT}/auth/bootstrap?token=${TOKEN}"
if [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ]; then
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --app="$URL" >/dev/null 2>&1 &
elif command -v google-chrome >/dev/null 2>&1; then
  google-chrome --app="$URL" >/dev/null 2>&1 &
elif command -v open >/dev/null 2>&1; then
  open -a "Google Chrome" "$URL" 2>/dev/null || open "$URL"
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL"
fi
wait "$SERVER_PID"
