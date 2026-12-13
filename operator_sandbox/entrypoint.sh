#!/bin/sh
set -eu
message="$(cat)"
exec claude -p \
  --append-system-prompt "$(cat /app/operator_prompt.txt)" \
  --tools "" \
  "$message"
