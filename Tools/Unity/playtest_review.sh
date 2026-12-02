#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
OUT="${1:-${TMPDIR:-/tmp}/forcequit-review}"
mkdir -p "$OUT"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
FAIL=0
SV='ForceQuit.Save.SaveSystem'
SES='var s = ForceQuit.Progression.GameSession.Current;'
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
check() {
  if echo "$2" | grep -qE "$3"; then echo "   ok   $1"; else echo "   ÉCHEC $1"; echo "        $2"; FAIL=1; fi
}
files() {
  python3 - "$DIR" <<'PY'
import json, os, sys
d = sys.argv[1]
out = []
for name in ("save.json", "save.bak1", "save.bak2"):
    path = os.path.join(d, name)
    if not os.path.exists(path):
        out.append(name + " absent")
        continue
    try:
        j = json.load(open(path, encoding="utf-8"))
        out.append("%s argent %d temps %.2f" % (name, j["moneyCents"], j["playSeconds"]))
    except Exception as e:
        out.append(name + " illisible")
print(" ; ".join(out))
PY
}
seconds() { python3 -c "import json,sys,os; print(json.load(open(os.path.join(sys.argv[1],'save.json')))['playSeconds'])" "$DIR" 2>/dev/null || echo "-1"; }
playmode() {
  $U command editor.playmode "$1" --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
  $U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
  if [ "$1" = "start" ]; then
    $U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 >/dev/null 2>&1
  fi
}
console() {
  $U command console get --level log --tail 400 --format json --project-path "$P" --caller plugin --skill unity-cli 2>/dev/null | python3 -c "
import sys, json
d = json.load(sys.stdin); d = d.get('data', d)
entries = d.get('entries', [])
errs = [e['message'].splitlines()[0][:220] for e in entries if e.get('level') == 'error']
warns = [e['message'].splitlines()[0][:220] for e in entries if e.get('level') == 'warn']
print('   console $1 :', len(errs), 'erreur(s),', len(warns), 'avertissement(s)', list(dict.fromkeys(errs + warns))[:6])
sys.exit(1 if errs or warns else 0)" || FAIL=1
}

state0=$($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E "playMode" | awk '{print $2}')
if [ "$state0" != "stopped" ]; then echo "Play Mode déjà actif ($state0) : test annulé"; exit 1; fi

DIR=$(ev "return $SV.FolderPath;")
BACKUP="$OUT/sauvegarde_avant_test"
rm -rf "$BACKUP"; mkdir -p "$BACKUP"
[ -d "$DIR" ] && cp -p "$DIR"/* "$BACKUP"/ 2>/dev/null
rm -f "$DIR"/save.json "$DIR"/save.bak* "$DIR"/save.corrompu "$DIR"/save.tmp
echo "dossier : $DIR (copie de sûreté : $(ls "$BACKUP" | wc -l | tr -d ' ') fichier(s))"
SCENE=$(ev 'return UnityEngine.SceneManagement.SceneManager.GetActiveScene().path;')
[ "$SCENE" != "Assets/_Project/Scenes/Game.unity" ] && ev 'UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/_Project/Scenes/Game.unity"); return "Game ouvert";' >/dev/null
$U command console clear --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1

echo "A. une partie sauvegardée, puis Nouvelle partie"
playmode start
sleep 0.5
check "ancienne partie : 7,77 € sauvegardés" "$(ev "$SES s.Wallet.Add(777); bool ok = $SV.SaveNow(); return \"écrite \" + ok + \" argent \" + s.Wallet.Balance;") ; $(files)" "écrite True argent 777 ; save.json argent 777"
ID=$(ev "return ForceQuit.Progression.GameSession.Current.GetInstanceID().ToString();")
ev "$SV.NewGame(); return \"nouvelle partie\";" >/dev/null
for i in $(seq 1 30); do
  sleep 0.4
  r=$(ev "var s = ForceQuit.Progression.GameSession.Current; return s != null && s.GetInstanceID().ToString() != \"$ID\" ? \"rechargée\" : \"attente\";")
  [ "$r" = "rechargée" ] && break
done
sleep 1.2
S=$(ev "$SES ForceQuit.Save.SaveData d; bool peek = $SV.TryPeek(out d); return \"chargée \" + $SV.LastLoad + \" argent \" + s.Wallet.Balance + \" lue \" + peek + \" argent lu \" + (peek ? d.moneyCents.ToString() : \"-\");")
check "nouvelle partie : rien de chargé, argent 0" "$S" "chargée None argent 0 "
check "Continuer lirait la nouvelle partie, pas l'ancienne" "$S" "lue True argent lu 0$"
check "nouvelle partie écrite tout de suite, l'ancienne en copie" "$(files)" "save.json argent 0 .*save.bak1 argent 777"

echo "B. quitter sans rien changer"
T1=$(seconds)
DIRTY=$(ev "return \"modifiée \" + $SV.Dirty;")
echo "   temps de jeu enregistré : $T1 s ; $DIRTY"
sleep 2.5
console "avant de quitter"
playmode stop
T2=$(seconds)
check "la sortie écrit la partie même sans changement (temps de jeu $T1 -> $T2 s)" "$(python3 -c "import sys; a=float(sys.argv[1]); b=float(sys.argv[2]); print('avancé' if b >= a + 2.0 else 'inchangé')" "$T1" "$T2")" "^avancé$"
check "après la sortie : nouvelle partie en tête, ancienne en copie" "$(files)" "save.json argent 0 .*save.bak1 argent 0 .*save.bak2 argent 777"
console "après la sortie"

rm -f "$DIR"/save.json "$DIR"/save.bak* "$DIR"/save.corrompu "$DIR"/save.tmp
cp -p "$BACKUP"/* "$DIR"/ 2>/dev/null
echo "fichiers du dossier remis comme avant le test : $(ls "$DIR" | tr '\n' ' ')"
if [ $FAIL -eq 0 ]; then echo "RÉSULTAT : tout est vert"; else echo "RÉSULTAT : ÉCHEC"; fi
exit $FAIL
