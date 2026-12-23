#!/usr/bin/env bash
# run-e2e.sh
# Drives end-to-end tests: optionally brings up a docker-compose.test.yml stack,
# runs the detected E2E runner (Playwright or Cypress) against it, and tears down
# the stack if this run started it.
# Runs the full suite against a local target only; any other host takes 'smoke'.
#
# Usage:
#   bash run-e2e.sh up              # stack only, no tests
#   bash run-e2e.sh down            # teardown
#   bash run-e2e.sh test [pattern]  # run suite (default: full)
#   bash run-e2e.sh smoke           # run tests tagged @smoke
#
# Run from the project root.
set -euo pipefail

CMD="${1:-test}"
PATTERN="${2:-}"

COMPOSE_FILE=""
for f in docker-compose.test.yml docker-compose.test.yaml compose.test.yml; do
  [[ -f "$f" ]] && COMPOSE_FILE="$f" && break
done

has_dep() {
  bun -e '
    const p = require("./package.json");
    const all = { ...(p.dependencies||{}), ...(p.devDependencies||{}) };
    process.exit(all["'"$1"'"] ? 0 : 1);
  '
}

compose_up() {
  [[ -z "$COMPOSE_FILE" ]] && {
    echo ">> no compose file; assuming stack is already up"
    return
  }
  echo ">> bringing up stack from $COMPOSE_FILE"
  docker compose -f "$COMPOSE_FILE" up -d --wait
}

compose_down() {
  [[ -z "$COMPOSE_FILE" ]] && return
  echo ">> tearing down stack from $COMPOSE_FILE"
  docker compose -f "$COMPOSE_FILE" down -v
}

# The base URLs written out in the runner's own config, one per line.
# less-code: reads the baseURL lines only; a URL built elsewhere, or set in a .env file, is not seen.
config_urls() {
  cat playwright.config.* cypress.config.* 2>/dev/null |
    grep -E 'base(URL|Url)' | grep -vE '^[[:space:]]*//' |
    grep -oE "https?://[^\"'\`[:space:],;)]+" || true
}

# Safety rail: the full suite writes data, so it runs only against a local target: localhost or
# 127.0.0.1. A compose file does not make a URL local, because the tests go to the URL. Any other
# host takes 'smoke'.
guard_target() {
  [[ "$CMD" == "smoke" ]] && return 0
  if [[ "${NODE_ENV:-}" == "production" ]]; then
    echo "ERROR: NODE_ENV=production allows only 'smoke'" >&2
    exit 3
  fi
  local url urls="${E2E_BASE_URL:-${BASE_URL:-}}"
  [[ -n "$urls" ]] || urls="$(config_urls)"
  while read -r url; do
    if [[ -n "$url" && ! "$url" =~ ^https?://(localhost|127\.0\.0\.1)(:[0-9]+)?(/|$) ]]; then
      echo "ERROR: refusing to run the full E2E suite against a non-local URL: $url" >&2
      echo "       set E2E_BASE_URL to a local URL, or run 'smoke' against this one." >&2
      exit 3
    fi
  done <<<"$urls"
}

run_tests() {
  local extra=()
  if has_dep "@playwright/test" || has_dep playwright; then
    echo ">> running Playwright${PATTERN:+ — $PATTERN}"
    if [[ "$CMD" == "smoke" ]]; then
      extra+=(--grep "@smoke")
    fi
    bunx playwright test ${extra[@]+"${extra[@]}"} ${PATTERN:+"$PATTERN"}
  elif has_dep cypress; then
    echo ">> running Cypress${PATTERN:+ — $PATTERN}"
    if [[ "$CMD" == "smoke" ]]; then
      bunx cypress run --env grepTags=@smoke ${PATTERN:+--spec "$PATTERN"}
    else
      bunx cypress run ${PATTERN:+--spec "$PATTERN"}
    fi
  else
    echo "ERROR: no E2E runner found (expected @playwright/test or cypress)" >&2
    exit 2
  fi
}

case "$CMD" in
up) compose_up ;;
down) compose_down ;;
test | smoke)
  guard_target
  if [[ -n "$COMPOSE_FILE" ]]; then
    # Tear down only a stack this run starts: `down -v` deletes the volumes of one that was there.
    # The trap comes before the start, so a start that fails halfway is torn down too.
    existing="$(docker compose -f "$COMPOSE_FILE" ps -aq)"
    if [[ -z "$existing" ]]; then
      trap compose_down EXIT
    else
      echo ">> the stack was there before this run; it stays up afterwards"
    fi
    compose_up
  fi
  run_tests
  ;;
*)
  echo "Usage: $0 {up|down|test [pattern]|smoke}" >&2
  exit 2
  ;;
esac
