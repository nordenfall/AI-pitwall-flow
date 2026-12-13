#!/usr/bin/env bash
# Support saved invocations that expect a single shell-escaped RUNNER_ARGS string.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [ "$#" -gt 0 ]; then
  RUNNER_ARGS="$(printf '%q ' "$@")"
else
  RUNNER_ARGS="{{TEST_DEFAULT_ARGS}}"
fi

exec {{TEST_INVOCATION}}
