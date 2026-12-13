#!/usr/bin/env bash
# Run the full suite by default. Explicit arguments replace the defaults.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [ "$#" -eq 0 ]; then
  set -- {{TEST_DEFAULT_ARGS}}
fi

exec {{TEST_INVOCATION}}
