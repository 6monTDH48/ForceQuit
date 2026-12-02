#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
OUT="${1:-${TMPDIR:-/tmp}/forcequit-playtest}"; mkdir -p "$OUT"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
shot() { $U command capture game_view --source camera --overlay true --width 1600 --height 900 --output-path "$OUT/$1.png" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -iE "warn|error" | head -2; }
FPC='var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>();'
TH='var th = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.RitaThought>();'
KB='var kb = (UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard");'
keys() { ev "$KB UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState($1)); return \"touches\";" >/dev/null; }
THS="$TH"' return (th.Host != null ? "cachée dans " + th.Host.name : (th.IsTravelling ? "en vol" : "en attente")) + ", acculée " + th.Cornered + ", QI " + ForceQuit.Gameplay.RitaBrain.Current.Iq;'
state=$($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E "playMode" | awk '{print $2}')
if [ "$state" != "stopped" ]; then echo "Play Mode déjà actif ($state) : test annulé"; exit 1; fi
$U command console clear --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode start --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
$U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 >/dev/null 2>&1
ev 'var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.IgnoreFocus; UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>("BotKeyboard");
ForceQuit.Gameplay.Rack.AnyHit += (r, h, res) => UnityEngine.Debug.Log("[TEST] coup " + r.name + " : " + res.DamageDealt + " PV, étape " + res.Stage + (res.Critical ? ", CRITIQUE" : ""));
'"$TH"' th.Arrived += r => UnityEngine.Debug.Log("[TEST] pensée cachée dans " + r.name); th.Fled += r => UnityEngine.Debug.Log("[TEST] pensée en fuite depuis " + (r != null ? r.name : "?")); return "prêt";' >/dev/null
for i in $(seq 1 30); do sleep 0.7; s=$(ev "$THS"); case "$s" in cachée*) break;; esac; done
echo "au départ : $s"
ev "$FPC $TH"' var h = th.Host.transform.position; float dir = UnityEngine.Mathf.Sign(h.z - p.transform.position.z); p.Teleport(new UnityEngine.Vector3(0f, 0.02f, h.z - 7.5f * dir), dir > 0 ? 0f : 180f); p.SetPitch(0f); return "approche";' >/dev/null
sleep 1.5; echo "joueur à 7,5 m : $(ev "$THS")"
ev "$FPC $TH"' var h = th.Host.transform.position; float dir = UnityEngine.Mathf.Sign(h.z - p.transform.position.z); p.Teleport(new UnityEngine.Vector3(0f, 0.02f, h.z - 4.5f * dir), dir > 0 ? 0f : 180f); return "approche";' >/dev/null
sleep 1.5; echo "joueur à 4,5 m : $(ev "$THS")"
ev "$FPC $TH"' var r = th.Host; if (r == null) return "plus d hôte"; var pos = r.FrontPoint + r.FrontDirection * 0.45f; pos.y = 0.02f; var d = -r.FrontDirection; p.Teleport(pos, UnityEngine.Mathf.Atan2(d.x, d.z) * UnityEngine.Mathf.Rad2Deg); p.SetPitch(-3f); return "face";' >/dev/null
sleep 1.2; echo "joueur face à la baie : $(ev "$THS")"
shot hunt_cornered
keys "UnityEngine.InputSystem.Key.Enter"; sleep 0.9; shot hunt_crit; sleep 0.6; keys ""; sleep 2.5
echo "après le coup : $(ev "$THS")"
$U command console get --level log --tail 200 --format json --project-path "$P" --caller plugin --skill unity-cli 2>/dev/null | python3 -c "
import sys, json
d = json.load(sys.stdin); d = d.get('data', d)
lines = [e['message'].splitlines()[0].replace('[TEST] ', '') for e in d.get('entries', []) if '[TEST]' in e['message']]
print('journal :', ' / '.join(lines))
errs = [e['message'].splitlines()[0][:200] for e in d.get('entries', []) if e.get('level') == 'error']
print('erreurs console :', errs or 'aucune')"
ev 'var d = UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard"); if (d != null) UnityEngine.InputSystem.InputSystem.RemoveDevice(d); var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.PointersAndKeyboardsRespectGameViewFocus; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.ResetAndDisableNonBackgroundDevices; return "nettoyé";' >/dev/null
$U command editor.playmode stop --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
echo "Play Mode : $($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E 'playMode' | awk '{print $2}')"
