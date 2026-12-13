#!/bin/sh
set -eu
message="$(cat)"
exec claude -p "$message" \
  --append-system-prompt "$(cat /app/operator_prompt.txt)" \
  --tools ""
