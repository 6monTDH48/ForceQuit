#!/bin/bash
SCENE="$1"; OUT="$2"; shift 2
LOCK="/private/tmp/claude-501/-Users-simonpaterlo-Downloads-Jeu-Claude/bd4e2763-dbbd-4b3d-98d6-973867736567/scratchpad/blender.lock"
mkdir -p "$(dirname "$LOCK")" "$(dirname "$OUT")"
while ! mkdir "$LOCK" 2>/dev/null; do
  if [ -n "$(find "$LOCK" -maxdepth 0 -mmin +20 2>/dev/null)" ]; then rmdir "$LOCK" 2>/dev/null; fi
  sleep 2
done
trap 'rmdir "$LOCK" 2>/dev/null' EXIT
START=$(date +%s)
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P "$SCENE" -- "$OUT" "$@" 2>&1 | grep -v -E "^(Fra:|Blender quit|Read prefs)" | tail -40
CODE=${PIPESTATUS[0]}
echo "render.sh: exit=$CODE in $(( $(date +%s) - START ))s -> $OUT"
exit $CODE
