#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"; export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1; U=~/.unity/bin/unity
S="$HERE"
$U command console clear --project-path "$P" >/dev/null 2>&1
$U command script eval --file "$S/eval_refresh.cs" --timeout 60 --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
sleep 3
for i in $(seq 1 60); do
  c=$($U command console status --format json --project-path "$P" 2>/dev/null | python3 -c "import sys,json; d=json.load(sys.stdin); g=(d.get('data') or d).get('groundTruth',{}); print(g.get('compiling'), g.get('compilationFailed'))" 2>/dev/null)
  case "$c" in "False "*) break;; esac; sleep 3
done
$U status --until-ready --timeout 180 --project-path "$P" >/dev/null 2>&1
$U command console get --level warn --tail 200 --format json --project-path "$P" 2>/dev/null | python3 -c "
import sys, json, re, collections
d = json.load(sys.stdin); d = d.get('data', d)
errs = [e['message'] for e in d.get('entries', []) if e.get('level') == 'error']
warns = [e['message'] for e in d.get('entries', []) if e.get('level') == 'warn' and 'has no scripts' not in e['message']]
seen = set()
for m in errs:
    line = m.splitlines()[0]
    if line in seen: continue
    seen.add(line); print('ERREUR', line[:300])
for m in list(dict.fromkeys(w.splitlines()[0] for w in warns))[:15]:
    print('avert.', m[:300])
print('bilan :', len(errs), 'erreurs,', len(warns), 'avertissements hors asmdef vides')
"
