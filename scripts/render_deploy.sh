#!/usr/bin/env bash
#
# Render deployment helper script (Docker-based services)
# - Runs optional sanity checks (requirements, settings, migrations)
# - Optionally smoke-tests Docker builds for backend/frontend
# - Applies the Render blueprint (render.yaml) via the Render CLI
#

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEFAULT_BLUEPRINT="${ROOT_DIR}/render.yaml"
BLUEPRINT_PATH="${BLUEPRINT_PATH:-$DEFAULT_BLUEPRINT}"
RENDER_CLI_BIN="${RENDER_CLI_BIN:-render}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
SKIP_PRECHECK="${SKIP_PRECHECK:-false}"
SKIP_DOCKER_TEST="${SKIP_DOCKER_TEST:-false}"
DRY_RUN=false
ACTION="deploy"

usage() {
  cat <<'EOF'
Usage: scripts/render_deploy.sh [options]

Options:
  deploy (default)     Apply changes defined in render.yaml to Render services
  --launch             Launch a new environment from the blueprint
  --diff               Show the diff between render.yaml and current resources
  --blueprint <path>   Override render.yaml path (default: ./render.yaml)
  --skip-precheck      Skip backend/check_render_ready.py
  --skip-docker-test   Skip local docker build validation
  --dry-run            Print the steps without executing commands
  -h, --help           Show this help and exit

Environment variables:
  BLUEPRINT_PATH    Absolute/relative path to blueprint (render.yaml)
  RENDER_CLI_BIN    Render CLI executable name/path (default: render)
  PYTHON_BIN        Python executable for precheck (default: python3, falls back to python)
  SKIP_PRECHECK     Set to 'true' to skip the readiness check
  SKIP_DOCKER_TEST  Set to 'true' to skip docker image builds

Prerequisites:
  1. Render CLI installed and authenticated (`render login` or API key config)
  2. Docker installed and running (only if docker tests are enabled)
  3. Python available for the backend readiness script
EOF
}

log() {
  printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"
}

warn() {
  printf '[WARN] %s\n' "$*" >&2
}

fail() {
  printf '[ERR] %s\n' "$*" >&2
  exit 1
}

to_abs_path() {
  local input_path="$1"
  if [[ "$input_path" = /* ]]; then
    printf '%s\n' "$input_path"
  else
    printf '%s/%s\n' "$(cd "$(dirname "$input_path")" && pwd)" "$(basename "$input_path")"
  fi
}

ensure_cmd() {
  local cmd="$1"
  command -v "$cmd" >/dev/null 2>&1 || fail "Missing required command: $cmd"
}

run_precheck() {
  [[ "$SKIP_PRECHECK" == "true" ]] && { log "Skipping Render readiness precheck"; return; }

  local precheck_script="${ROOT_DIR}/backend/check_render_ready.py"

  if [[ ! -f "$precheck_script" ]]; then
    warn "Precheck script not found at backend/check_render_ready.py. Skipping."
    return
  fi

  if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    if command -v python >/dev/null 2>&1; then
      PYTHON_BIN="python"
    else
      warn "Python interpreter not found. Skipping precheck."
      return
    fi
  fi

  log "Running Render readiness check via backend/check_render_ready.py"
  (cd "${ROOT_DIR}/backend" && "$PYTHON_BIN" check_render_ready.py)
}

docker_smoke_tests() {
  [[ "$SKIP_DOCKER_TEST" == "true" ]] && { log "Skipping Docker build validation"; return; }

  ensure_cmd docker

  local backend_df="${ROOT_DIR}/backend/Dockerfile"
  local frontend_df="${ROOT_DIR}/frontend/Dockerfile"

  [[ -f "$backend_df" ]] || fail "Backend Dockerfile not found at backend/Dockerfile"
  [[ -f "$frontend_df" ]] || fail "Frontend Dockerfile not found at frontend/Dockerfile"

  log "Building backend image with ${backend_df}"
  DOCKER_BUILDKIT=1 docker build \
    --progress=plain \
    -t robot-backend:render-test \
    -f "$backend_df" \
    "${ROOT_DIR}/backend"

  log "Building frontend image with ${frontend_df}"
  DOCKER_BUILDKIT=1 docker build \
    --progress=plain \
    -t robot-frontend:render-test \
    -f "$frontend_df" \
    "${ROOT_DIR}/frontend"
}

verify_blueprint() {
  [[ -f "$BLUEPRINT_PATH" ]] || fail "Blueprint not found at ${BLUEPRINT_PATH}"

  if ! grep -q 'env:[[:space:]]*docker' "$BLUEPRINT_PATH"; then
    warn "Blueprint does not declare 'env: docker'; ensure Render services use Docker."
  else
    log "Blueprint confirmed to target Docker-based services"
  fi
}

render_blueprint_action() {
  ensure_cmd "$RENDER_CLI_BIN"

  local cmd=( "$RENDER_CLI_BIN" blueprint "$ACTION" "$BLUEPRINT_PATH" )

  log "Executing: ${cmd[*]}"
  [[ "$DRY_RUN" == "true" ]] && return

  "${cmd[@]}"
}

parse_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      deploy)
        ACTION="deploy"
        shift
        ;;
      --launch)
        ACTION="launch"
        shift
        ;;
      --diff)
        ACTION="diff"
        shift
        ;;
      --blueprint)
        [[ $# -lt 2 ]] && fail "--blueprint requires a path argument"
        BLUEPRINT_PATH="$(to_abs_path "$2")"
        shift 2
        ;;
      --skip-precheck)
        SKIP_PRECHECK=true
        shift
        ;;
      --skip-docker-test)
        SKIP_DOCKER_TEST=true
        shift
        ;;
      --dry-run)
        DRY_RUN=true
        shift
        ;;
      -h|--help)
        usage
        exit 0
        ;;
      *)
        fail "Unknown argument: $1"
        ;;
    esac
  done
}

main() {
  parse_args "$@"

  BLUEPRINT_PATH="$(to_abs_path "$BLUEPRINT_PATH")"

  log "Starting Render deployment helper (action: $ACTION)"
  log "Using blueprint: $BLUEPRINT_PATH"

  verify_blueprint
  run_precheck
  docker_smoke_tests
  render_blueprint_action

  log "Render $ACTION completed."
}

main "$@"

