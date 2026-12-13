#!/usr/bin/env bash
# Run the configured check by default. Pass --fix to apply fixes.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [ "${1:-}" = "--fix" ]; then
  exec {{LINT_FIX_INVOCATION}}
else
  exec {{LINT_CHECK_INVOCATION}}
fi
