#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
OUT="${1:-${TMPDIR:-/tmp}/forcequit-look}"; mkdir -p "$OUT"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
shot() { $U command capture game_view --source camera --width 1600 --height 900 --output-path "$OUT/$1.png" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -iE "warn|error" | head -2; }
FPC='var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>();'
KB='var kb = (UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard");'
keys() { ev "$KB UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState($1)); return \"touches\";" >/dev/null; }
face() { ev "$FPC p.Teleport(new UnityEngine.Vector3(${1}f, 0.02f, ${2}f), ${3}f); p.SetPitch(${4:-0}f); return \"placé\";" >/dev/null; sleep 0.8; }
state=$($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E "playMode" | awk '{print $2}')
if [ "$state" != "stopped" ]; then echo "Play Mode déjà actif ($state) : test annulé"; exit 1; fi

echo "1. réglages du look (mode édition)"
$U command script eval --file "$HERE/look_checks.cs" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tee "$OUT/look_checks.txt"

$U command console clear --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode start --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
$U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 >/dev/null 2>&1
ev 'var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.IgnoreFocus; UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>("BotKeyboard"); return "prêt";' >/dev/null
sleep 1

echo "2. couleurs du HUD : $(ev 'string Hex(UnityEngine.Color c) { return UnityEngine.ColorUtility.ToHtmlStringRGB(c); } var found = new System.Collections.Generic.Dictionary<string, string>(); foreach (var t in UnityEngine.Object.FindObjectsByType<TMPro.TextMeshProUGUI>()) found[t.name] = Hex(t.color); string Get(string n) { string v; return found.TryGetValue(n, out v) ? v : "absent"; } bool ok = Get("Money") == Hex(ForceQuit.Core.Palette.Gold) && Get("Iq") == Hex(ForceQuit.Core.Palette.SevenSeg) && Get("Bag") == Hex(ForceQuit.Core.Palette.Tablecloth) && Get("IqLabel") == Hex(ForceQuit.Core.Palette.Tablecloth); return (ok ? "ok" : "ÉCHEC") + " (argent #" + Get("Money") + " or, QI #" + Get("Iq") + " rouge 7 segments, sac #" + Get("Bag") + " blanc nappe)";')"

face 0 -7.5 0 0
shot look_allee
face 0.15 -5.6 90 -4
shot look_avant
ev 'ForceQuit.Core.TimeControl.BaseScale = 0.04f; return "ralenti";' >/dev/null
keys "UnityEngine.InputSystem.Key.Enter"; sleep 0.3; keys ""; sleep 2.4
shot look_impact
ev 'ForceQuit.Core.TimeControl.BaseScale = 1f; return "vitesse normale";' >/dev/null
sleep 1.5
echo "   coup donné : $(ev 'int hit = 0; foreach (var x in ForceQuit.Gameplay.Rack.All) if (x.Health < x.Definition.maxHealth) hit++; return hit + " baie(s) touchée(s)";')"

python3 - "$OUT" <<'PY'
import sys
from PIL import Image
out = sys.argv[1]
def load(name):
    im = Image.open(f"{out}/{name}.png").convert("RGB")
    return im, [(0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0 for r, g, b in im.getdata()]
def window(im, lum, x0, y0, x1, y1):
    w, h = im.size
    return [lum[y * w + x] for y in range(int(h * y0), int(h * y1)) for x in range(int(w * x0), int(w * x1))]
fails = 0
def check(ok, label):
    global fails
    print(("   ok     " if ok else "   ÉCHEC  ") + label)
    if not ok: fails += 1
im, lum = load("look_allee")
n = len(lum)
dark = sum(1 for l in lum if l < 0.2) / n * 100
black = sum(1 for l in lum if l < 0.03) / n * 100
s = sorted(lum)
green = sum(1 for r, g, b in im.getdata() if g > r * 1.25 and g > b * 1.25 and g > 90) / n * 100
print("3. valeurs de l'allée (miniature non comprise)")
check(1.0 <= dark <= 8.0, f"sombres sous 20 % de luminance : {dark:.1f} % des pixels (1 à 8 %)")
check(black < 0.05 and s[0] > 0.03, f"jamais de noir pur : {black:.2f} % sous 3 %, minimum {s[0]:.3f}")
check(s[int(n * 0.95)] < 0.9, f"fond calme, le blanc reste à la casse : 95e centile {s[int(n * 0.95)]:.2f}")
check(green < 2.0, f"vert rare, réservé à RITA : {green:.2f} % des pixels")
im, lum = load("look_avant")
before = window(im, lum, 0.25, 0.2, 0.75, 0.8)
im, lum = load("look_impact")
after = window(im, lum, 0.25, 0.2, 0.75, 0.8)
bright_before = sum(1 for l in before if l > 0.95)
bright_after = sum(1 for l in after if l > 0.95)
print("4. casse lumineuse")
check(bright_after >= 150 and bright_after >= 4 * max(1, bright_before), f"pixels presque blancs au centre : {bright_before} avant le coup, {bright_after} à l'impact")
check(max(after) > sorted(before)[int(len(before) * 0.99)], f"l'impact dépasse le décor : {max(after):.2f} contre {sorted(before)[int(len(before) * 0.99)]:.2f} (99e centile avant)")
print(f"   bilan images : {fails} échecs")
PY

$U command console get --level warn --tail 200 --format json --project-path "$P" --caller plugin --skill unity-cli 2>/dev/null | python3 -c "
import sys, json
d = json.load(sys.stdin); d = d.get('data', d)
errs = [e['message'].splitlines()[0][:200] for e in d.get('entries', []) if e.get('level') == 'error']
warns = [e['message'].splitlines()[0][:200] for e in d.get('entries', []) if e.get('level') == 'warn']
print('5. console : ' + str(len(errs)) + ' erreurs, ' + str(len(warns)) + ' avertissements', (errs + warns)[:4] or '')"
ev 'var d = UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard"); if (d != null) UnityEngine.InputSystem.InputSystem.RemoveDevice(d); var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.PointersAndKeyboardsRespectGameViewFocus; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.ResetAndDisableNonBackgroundDevices; return "nettoyé";' >/dev/null
$U command editor.playmode stop --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
echo "Play Mode : $($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E 'playMode' | awk '{print $2}')"
