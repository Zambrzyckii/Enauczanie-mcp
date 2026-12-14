#!/bin/sh
set -eu
message="$(cat)"
notes=""
for file in /app/notes/*; do
  [ -f "$file" ] || continue
  notes="$notes
$(cat "$file")"
done
context="$(cat /app/operator_prompt.txt)"
if [ -n "$notes" ]; then
  context="$context

$notes"
fi
exec claude -p "$message" \
  --append-system-prompt "$context" \
  --model sonnet \
  --tools "WebSearch,WebFetch" \
  --allowedTools "WebSearch,WebFetch"
