#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
OUT="${1:-${TMPDIR:-/tmp}/forcequit-save}"
mkdir -p "$OUT"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
state() { $U command script eval --file "$HERE/save_state.cs" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
shot() { $U command capture game_view --source camera --overlay true --width 1600 --height 900 --output-path "$OUT/$1.png" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -iE "warn|error" | head -2; }
SV='ForceQuit.Save.SaveSystem'
FPC='var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>();'
SES='var s = ForceQuit.Progression.GameSession.Current;'
KB='var kb = (UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard");'
FILES='var dir = '"$SV"'.FolderPath; var names = new System.Collections.Generic.List<string>(); if (System.IO.Directory.Exists(dir)) foreach (var f in System.IO.Directory.GetFiles(dir)) names.Add(System.IO.Path.GetFileName(f) + " " + new System.IO.FileInfo(f).Length + " o"); names.Sort(System.StringComparer.Ordinal); string files = names.Count == 0 ? "aucun fichier" : string.Join(", ", names);'
NOTES='var notes = new System.Collections.Generic.List<string>(); foreach (var t in UnityEngine.Object.FindObjectsByType<TMPro.TextMeshProUGUI>()) if (t.name == "Notification") notes.Add(t.text);'
CLICK='foreach (var btn in UnityEngine.Object.FindObjectsByType<UnityEngine.UI.Button>()) { var t = btn.GetComponentInChildren<TMPro.TMP_Text>(); if (t != null && t.text == LABEL) { btn.onClick.Invoke(); break; } }'
keys() { ev "$KB UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState($1)); return \"touches\";" >/dev/null; }
tap() { keys "UnityEngine.InputSystem.Key.$1"; sleep 0.35; keys ""; sleep 0.35; }
face() { r=$(ev "$FPC p.Teleport(new UnityEngine.Vector3(${1}f, 0.02f, ${2}f), ${3}f); p.SetPitch(${4:-0}f); return \"placé\";"); [ "$r" = "placé" ] || echo "téléportation ratée : $r"; sleep 0.4; }
count() { ev "return $SV.SaveCount.ToString();"; }
smash() {
  keys "UnityEngine.InputSystem.Key.Enter"
  for i in $(seq 1 30); do
    sleep 0.6
    st=$(ev "return UnityEngine.GameObject.Find(\"Hall/Baies/$1\").GetComponent<ForceQuit.Gameplay.Rack>().IsBroken ? \"oui\" : \"non\";")
    [ "$st" = "oui" ] && break
  done
  keys ""
  sleep 2.2
}
waitload() {
  for i in $(seq 1 25); do
    sleep 0.4
    l=$(ev "return $SV.LastLoad.ToString();")
    [ "$l" = "$1" ] && break
  done
  echo "$l"
}
listen() {
  ev 'var s = ForceQuit.Progression.GameSession.Current; s.Sold += v => UnityEngine.Debug.Log("[TEST] vendu " + ForceQuit.Core.Money.Format(v)); s.ToolPurchased += t => UnityEngine.Debug.Log("[TEST] outil " + t.id); s.UpgradePurchased += u => UnityEngine.Debug.Log("[TEST] amélioration " + u.id);
return "écoute";' >/dev/null
}

state0=$($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E "playMode" | awk '{print $2}')
if [ "$state0" != "stopped" ]; then echo "Play Mode déjà actif ($state0) : test annulé"; exit 1; fi
$U command console clear --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode start --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
$U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 >/dev/null 2>&1
ev 'var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.IgnoreFocus; UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>("BotKeyboard");
'"$SV"'.Saved += () => UnityEngine.Debug.Log("[TEST] sauvegarde écrite, total " + '"$SV"'.SaveCount);
ForceQuit.Gameplay.Rack.AnyBroken += r => UnityEngine.Debug.Log("[TEST] baie cassée " + r.name);
return "prêt";' >/dev/null
echo "dossier : $(ev "return $SV.FolderPath;")"

echo "A. effacer par le menu F1"
echo "   $(ev "var m = UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>(); m.Toggle(); string LABEL = \"Effacer la sauvegarde\"; $CLICK m.Toggle(); $FILES $NOTES return \"sauvegarde présente \" + $SV.HasSave + \", suspendue \" + $SV.Suspended + \", fichiers : \" + files + \", message : \" + string.Join(\" | \", notes);")"
face 0.0 -4.0 0; face 0.0 -7.0 0; sleep 1.5
echo "   après un déplacement de 3 m : $(ev "$FILES return \"sauvegarde présente \" + $SV.HasSave + \", fichiers : \" + files;")"

echo "B. nouvelle partie, puis jeu : casse, ramassage, vente, achats"
ev "$SV.NewGame(); return \"nouvelle partie\";" >/dev/null
sleep 2.5; $U status --until-ready --timeout 60 --project-path "$P" >/dev/null 2>&1
listen
echo "   départ : $(state)"
face 0.15 -8.05 90; smash Baie_D01_2
face 0.15 -8.85 90; smash Baie_D01_1
n0=$(count)
face -0.2 -10.4 90; tap E; sleep 0.6
echo "   vente : sauvegardes $n0 -> $(count)"
ev "$SES s.Wallet.Add(10000); return \"+100 €\";" >/dev/null
n1=$(count)
face -0.2 -10.4 -90; tap E; tap E; sleep 0.6
echo "   deux achats : sauvegardes $n1 -> $(count)"
face 0.15 -7.25 90; smash Baie_D01_3
echo "   coups partiels : $(ev 'var tool = ForceQuit.Progression.GameSession.Current.Economy.tools[0]; var a = UnityEngine.GameObject.Find("Hall/Baies/Baie_G01_2").GetComponent<ForceQuit.Gameplay.Rack>(); var b = UnityEngine.GameObject.Find("Hall/Baies/Baie_G01_1").GetComponent<ForceQuit.Gameplay.Rack>(); a.ReceiveHit(new ForceQuit.Gameplay.HitInfo { Point = a.FrontPoint, Normal = a.FrontDirection, Direction = -a.FrontDirection, Damage = 1.5f, Tool = tool }); b.ReceiveHit(new ForceQuit.Gameplay.HitInfo { Point = b.FrontPoint, Normal = b.FrontDirection, Direction = -b.FrontDirection, Damage = 2.5f, Tool = tool }); return a.name + " " + a.Health + " PV, " + b.name + " " + b.Health + " PV";')"
face -0.55 -8.3 82.5 14.75; sleep 1.5
shot save_1_avant

echo "C. sauvegarde"
S1=$(state)
echo "   état : $S1"
echo "   $(ev "bool ok = $SV.SaveNow(); UnityEngine.ScreenCapture.CaptureScreenshot(\"$OUT/save_2_signal_hud.png\", 2); return \"écrite \" + ok + \", total \" + $SV.SaveCount + \", temps de jeu \" + $SV.PlaySeconds.ToString(\"F1\") + \" s\";")"
MAIN=$(ev "return $SV.MainPath;")
python3 - "$MAIN" <<'PY'
import json, os, sys
path = sys.argv[1]
d = json.load(open(path, encoding='utf-8'))
size = os.path.getsize(path)
print("   fichier %s : %.1f Ko, version %s, %s, %.1f s, argent %s c, QI %s, outils %s (en main %s), améliorations %s, sac %s, baies %s (%d caractères), joueur %s" % (
    os.path.basename(path), size / 1024, d['version'], d['savedUtc'], d['playSeconds'], d['moneyCents'], d['iq']['points'],
    d['tools']['owned'], d['tools']['equipped'], d['upgrades'], [(b['item'], b['count']) for b in d['bag']],
    d['zone']['bayCount'], len(d['zone']['bays']), d['player']['position']))
print("   moins de 30 Ko :", "oui" if size < 30 * 1024 else "NON")
PY

echo "D. rechargement par Continuer"
ev "$SV.Continue(); return \"continuer\";" >/dev/null
echo "   chargé depuis : $(waitload Main)"
echo "   $(ev "$NOTES UnityEngine.ScreenCapture.CaptureScreenshot(\"$OUT/save_3_charge_hud.png\", 2); return \"messages : \" + string.Join(\" | \", notes) + \", temps de jeu repris à \" + $SV.PlaySeconds.ToString(\"F1\") + \" s\";")"
$U status --until-ready --timeout 60 --project-path "$P" >/dev/null 2>&1
sleep 1.0
S2=$(state)
if [ "$S1" = "$S2" ]; then echo "   identique après rechargement : oui"; else echo "   identique après rechargement : NON"; echo "   avant : $S1"; echo "   après : $S2"; fi
shot save_4_apres

echo "E. déclencheurs"
listen
ev "var c = UnityEngine.Object.Instantiate($SV.Config); c.name = \"SaveConfig (test)\"; c.autosaveInterval = 2f; $SV.Configure(c); return \"intervalle 2 s\";" >/dev/null
n2=$(ev "$SV.SaveNow(); $FPC p.Teleport(p.transform.position + new UnityEngine.Vector3(0f, 0f, 2f), p.Yaw); return $SV.SaveCount.ToString();")
sleep 0.2; n3=$(count); sleep 2.6; n4=$(count)
echo "   intervalle : $n2 juste après, $n3 avant 2 s, $n4 après 2 s (attendu : une sauvegarde de plus)"
ev "$SV.Configure(null); foreach (var c in UnityEngine.Resources.FindObjectsOfTypeAll<ForceQuit.Save.SaveConfig>()) if (c.name == \"SaveConfig (test)\") UnityEngine.Object.Destroy(c); return $SV.Config.autosaveInterval.ToString();" >/dev/null
n5=$(ev "$FPC p.Teleport(p.transform.position + new UnityEngine.Vector3(0f, 0f, -2f), p.Yaw); return $SV.SaveCount.ToString();")
ev 'ForceQuit.Core.TimeControl.Paused = true; return "pause";' >/dev/null; sleep 0.8
n6=$(count); ev 'ForceQuit.Core.TimeControl.Paused = false; return "reprise";' >/dev/null
echo "   ouverture de la pause : $n5 -> $n6"

echo "F. fichier principal abîmé"
ev "$SV.SaveNow(); return \"ok\";" >/dev/null
S3=$(state)
echo "   $(ev "$SES s.Wallet.Add(123); bool ok = $SV.SaveNow(); var path = $SV.MainPath; var text = System.IO.File.ReadAllText(path); System.IO.File.WriteAllText(path, text.Substring(0, text.Length / 3)); $SV.Continue(); return \"+1,23 € sauvegardés (\" + ok + \"), puis fichier principal tronqué au tiers\";")"
echo "   chargé depuis : $(waitload Backup)"
echo "   $(ev "$NOTES $FILES UnityEngine.ScreenCapture.CaptureScreenshot(\"$OUT/save_5_secours_hud.png\", 2); return \"messages : \" + string.Join(\" | \", notes) + \" ; fichiers : \" + files;")"
$U status --until-ready --timeout 60 --project-path "$P" >/dev/null 2>&1
sleep 1.0
S4=$(state)
if [ "$S3" = "$S4" ]; then echo "   état de la copie de secours (sans les 1,23 €) : oui"; else echo "   état de la copie de secours : NON"; echo "   attendu : $S3"; echo "   obtenu  : $S4"; fi

$U command console get --level log --tail 400 --format json --project-path "$P" --caller plugin --skill unity-cli 2>/dev/null | python3 -c "
import sys, json, collections
d = json.load(sys.stdin); d = d.get('data', d)
entries = d.get('entries', [])
c = collections.Counter()
for e in entries:
    m = e['message'].splitlines()[0]
    if '[TEST]' in m:
        k = m.replace('[TEST] ', '')
        k = k.split(',')[0] if k.startswith('sauvegarde') else (k.split(' Baie')[0] if k.startswith('baie') else k)
        c[k] += 1
print('événements :', dict(c))
errs = [e['message'].splitlines()[0][:220] for e in entries if e.get('level') == 'error']
warns = [e['message'].splitlines()[0][:220] for e in entries if e.get('level') == 'warn']
print('erreurs console :', list(dict.fromkeys(errs))[:8] or 'aucune', '(' + str(len(errs)) + ')')
print('avertissements :', list(dict.fromkeys(warns))[:8] or 'aucun', '(' + str(len(warns)) + ')')"
ev 'var d = UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard"); if (d != null) UnityEngine.InputSystem.InputSystem.RemoveDevice(d); var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.PointersAndKeyboardsRespectGameViewFocus; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.ResetAndDisableNonBackgroundDevices; return "nettoyé";' >/dev/null
$U command editor.playmode stop --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
echo "Play Mode : $($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E 'playMode' | awk '{print $2}')"

echo "G. hors Play Mode"
DIR=$(ev "return $SV.FolderPath;")
before=$(ls -lT "$DIR" 2>/dev/null | tail -n +2)
echo "   $(ev "bool ok = $SV.SaveNow(); $SV.DeleteSave(); $SV.NewGame(); $SV.Continue(); $SV.QuitToMenu(); return \"SaveNow \" + ok + \", sauvegarde lisible \" + $SV.HasSave + \", scène \" + UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;")"
after=$(ls -lT "$DIR" 2>/dev/null | tail -n +2)
if [ "$before" = "$after" ]; then echo "   fichiers inchangés : oui"; else echo "   fichiers inchangés : NON"; echo "$before"; echo "$after"; fi
echo "   console : $($U command console get --level warn --tail 50 --format json --project-path "$P" --caller plugin --skill unity-cli 2>/dev/null | python3 -c "
import sys, json
d = json.load(sys.stdin); d = d.get('data', d)
e = [x for x in d.get('entries', []) if x.get('level') in ('error', 'warn')]
print(len(e), 'erreur(s) ou avertissement(s)', [x['message'].splitlines()[0][:160] for x in e][:4])")"
