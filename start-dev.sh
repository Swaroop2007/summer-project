#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────
# CustomerHub – quick dev startup script
# Starts the Flask backend and Angular dev server in parallel.
# ──────────────────────────────────────────────────────────────
set -e

# ── Colours ──────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; CYAN='\033[0;36m'; NC='\033[0m'

info()  { echo -e "${CYAN}[INFO]${NC}  $*"; }
ok()    { echo -e "${GREEN}[OK]${NC}    $*"; }
err()   { echo -e "${RED}[ERROR]${NC} $*" >&2; exit 1; }

ROOT="$(cd "$(dirname "$0")" && pwd)"

# ── Check prerequisites ───────────────────────────────────────
command -v python3  >/dev/null 2>&1 || err "python3 not found"
command -v node     >/dev/null 2>&1 || err "node not found"
command -v npm      >/dev/null 2>&1 || err "npm not found"
command -v ng       >/dev/null 2>&1 || err "Angular CLI (ng) not found. Run: npm install -g @angular/cli@17"

# ── Backend ───────────────────────────────────────────────────
info "Starting Flask backend on :5000 …"
cd "$ROOT/backend"

if [ ! -d ".venv" ]; then
    info "Creating Python virtual environment …"
    python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r requirements.txt

MYSQL_HOST="${MYSQL_HOST:-localhost}" \
MYSQL_PORT="${MYSQL_PORT:-3306}" \
MYSQL_USER="${MYSQL_USER:-root}" \
MYSQL_PASSWORD="${MYSQL_PASSWORD:-password}" \
MYSQL_DB="${MYSQL_DB:-customer_db}" \
python app.py &

BACKEND_PID=$!
ok "Flask PID: $BACKEND_PID"

# ── Frontend ──────────────────────────────────────────────────
info "Starting Angular dev server on :4200 (proxying /api → :5000) …"
cd "$ROOT/frontend"
npm install --silent
ng serve --proxy-config proxy.conf.json --open &

FRONTEND_PID=$!
ok "Angular PID: $FRONTEND_PID"

# ── Cleanup on exit ───────────────────────────────────────────
cleanup() {
    info "Stopping servers …"
    kill "$BACKEND_PID"  2>/dev/null || true
    kill "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

ok "Both servers are running."
echo ""
echo "  Frontend → http://localhost:4200"
echo "  Backend  → http://localhost:5000/api/health"
echo ""
echo "Press Ctrl+C to stop all servers."
wait
