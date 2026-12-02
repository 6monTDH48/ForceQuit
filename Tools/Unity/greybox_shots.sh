#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
OUT="${1:-$P/Docs/Screenshots}"; PREFIX="${2:-greybox}"; mkdir -p "$OUT"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
FPC='var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>();'
KB='var kb = (UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard");'
keys() { ev "$KB UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState($1)); return \"touches\";" >/dev/null; }
hd() { ev "int s = UnityEngine.Mathf.Max(1, UnityEngine.Mathf.CeilToInt(1600f / UnityEngine.Screen.width)); UnityEngine.ScreenCapture.CaptureScreenshot(\"$OUT/${PREFIX}_$1.png\", s); return \"capture x\" + s;"; sleep 1.2; }
face() { ev "$FPC p.Teleport(new UnityEngine.Vector3(${1}f, 0.02f, ${2}f), ${3}f); p.SetPitch(${4:-0}f); return \"placé\";" >/dev/null; sleep 0.6; }
state=$($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E "playMode" | awk '{print $2}')
if [ "$state" != "stopped" ]; then echo "Play Mode déjà actif ($state) : annulé"; exit 1; fi
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode start --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
$U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 >/dev/null 2>&1
echo "fenêtre de jeu : $(ev 'return UnityEngine.Screen.width + " x " + UnityEngine.Screen.height;')"
ev 'var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.IgnoreFocus; UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>("BotKeyboard"); return "prêt";' >/dev/null
sleep 1; echo "1 $(hd 1_allee)"
face 0.15 -5.6 90 -4
keys "UnityEngine.InputSystem.Key.Enter"; sleep 2.0; echo "2 $(hd 2_casse)"; sleep 1.5; keys ""; sleep 2.5
face 0.15 -3.15 90 8; keys "UnityEngine.InputSystem.Key.Enter"; sleep 3.5; keys ""; sleep 2.5
face -0.2 -10.4 90 4; echo "3 $(hd 3_revendeur)"
ev "$FPC"' var th = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.RitaThought>(); for (int i = 0; i < 40 && th.Host == null; i++) { } var r = th.Host; if (r == null) return "pas d hôte"; var pos = r.FrontPoint + r.FrontDirection * 1.1f; pos.y = 0.02f; var d = -r.FrontDirection; p.Teleport(pos, UnityEngine.Mathf.Atan2(d.x, d.z) * UnityEngine.Mathf.Rad2Deg - 25f); p.SetPitch(-6f); return r.name;' >/dev/null
sleep 1.0; echo "4 $(hd 4_pensee)"
ev 'var d = UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard"); if (d != null) UnityEngine.InputSystem.InputSystem.RemoveDevice(d); var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.PointersAndKeyboardsRespectGameViewFocus; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.ResetAndDisableNonBackgroundDevices; return "nettoyé";' >/dev/null
$U command editor.playmode stop --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
ls -la "$OUT" | grep "$PREFIX"
