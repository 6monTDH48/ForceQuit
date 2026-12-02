#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
OUT="${1:-${TMPDIR:-/tmp}/forcequit-playtest}"
mkdir -p "$OUT"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
shot() { $U command capture game_view --source camera --overlay true --width 1600 --height 900 --output-path "$OUT/$1.png" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -iE "warn|error" | head -2; }
FPC='var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>();'
KB='var kb = (UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard");'
keys() { ev "$KB UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState($1)); return \"touches\";" >/dev/null; }
tap() { keys "UnityEngine.InputSystem.Key.$1"; sleep 0.35; keys ""; sleep 0.35; }
STATE='var s = ForceQuit.Progression.GameSession.Current; var b = s.Bag; return "sac " + b.Count + " objets, " + b.Weight.ToString("F2") + "/" + b.Capacity.ToString("F0") + " kg, " + ForceQuit.Core.Money.Format(s.BagSaleValue) + " | argent " + ForceQuit.Core.Money.Format(s.Wallet.Balance) + " | QI " + ForceQuit.Gameplay.RitaBrain.Current.Iq + " | outil " + s.EquippedTool.displayName + " | butin au sol " + ForceQuit.Gameplay.LootPickup.Active.Count;'
face() { r=$(ev "$FPC p.Teleport(new UnityEngine.Vector3(${1}f, 0.02f, ${2}f), ${3}f); p.SetPitch(${4:-0}f); return \"placé\";"); [ "$r" = "placé" ] || echo "téléportation ratée : $r"; sleep 0.4; }
rack() { ev "var r = UnityEngine.GameObject.Find(\"Hall/Baies/$1\").GetComponent<ForceQuit.Gameplay.Rack>(); return \"$1 : étape \" + r.Stage + \", santé \" + r.Health + (r.IsBroken ? \", cassée\" : \"\");"; }
smash() {
  keys "UnityEngine.InputSystem.Key.Enter"
  for i in $(seq 1 30); do
    sleep 0.6
    st=$(ev "return UnityEngine.GameObject.Find(\"Hall/Baies/$1\").GetComponent<ForceQuit.Gameplay.Rack>().IsBroken ? \"oui\" : \"non\";")
    [ "$i" = "${2:-0}" ] && shot "$3"
    [ "$st" = "oui" ] && break
  done
  keys ""
  sleep 2.2
  rack "$1"
}
state=$($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E "playMode" | awk '{print $2}')
if [ "$state" != "stopped" ]; then echo "Play Mode déjà actif ($state) : test annulé"; exit 1; fi
$U command console clear --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode start --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
echo "images qui avancent : $($U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 2>&1 | grep -E '^met' | awk '{print $2}')"
ev 'var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.IgnoreFocus; UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>("BotKeyboard"); UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Mouse>("BotMouse");
ForceQuit.Gameplay.Rack.AnyHit += (r, h, res) => UnityEngine.Debug.Log("[TEST] coup " + r.name + " : " + res.DamageDealt + " PV, étape " + res.Stage + (res.Critical ? ", CRITIQUE" : ""));
ForceQuit.Gameplay.Rack.AnyBroken += r => UnityEngine.Debug.Log("[TEST] baie cassée " + r.name);
var col = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.LootCollector>(); col.Collected += l => UnityEngine.Debug.Log("[TEST] ramassé " + l.id); col.BagFull += () => UnityEngine.Debug.Log("[TEST] sac plein");
var tu = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.ToolUser>(); tu.Whiffed += () => UnityEngine.Debug.Log("[TEST] coup dans le vide");
var th = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.RitaThought>(); th.Arrived += r => UnityEngine.Debug.Log("[TEST] pensée cachée dans " + r.name); th.Fled += r => UnityEngine.Debug.Log("[TEST] pensée en fuite");
var s = ForceQuit.Progression.GameSession.Current; s.Sold += v => UnityEngine.Debug.Log("[TEST] vendu " + ForceQuit.Core.Money.Format(v)); s.ToolPurchased += t => UnityEngine.Debug.Log("[TEST] outil " + t.id); s.UpgradePurchased += u => UnityEngine.Debug.Log("[TEST] amélioration " + u.id);
return "prêt";'
echo "départ : $(ev "$STATE")"
shot play_start
face 0.15 -8.05 90
smash Baie_D01_2 2 play_hit
echo "après 1 baie : $(ev "$STATE")"
shot play_after_break
face 0.15 -8.85 90; smash Baie_D01_1
face 0.15 -7.25 90; smash Baie_D01_3
face -0.15 -8.05 -90; smash Baie_G01_2
face -0.15 -8.85 -90; smash Baie_G01_1
echo "après 5 baies : $(ev "$STATE")"
face -0.2 -10.4 90
echo "revendeur : $(ev 'var i = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.Interactor>(); return i.Current == null ? "rien en vue" : i.Current.Prompt + " (possible : " + i.Current.CanInteract + ")";')"
shot play_merchant
tap E
echo "après vente : $(ev "$STATE")"
face -0.2 -10.4 -90
echo "boutique : $(ev 'var i = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.Interactor>(); return i.Current == null ? "rien en vue" : i.Current.Prompt + " (possible : " + i.Current.CanInteract + ")";')"
tap E
echo "après achat : $(ev "$STATE") | capacité $(ev 'return ForceQuit.Progression.GameSession.Current.Bag.Capacity.ToString("F0") + " kg";')"
shot play_shop
tap F1
echo "menu F1 : $(ev 'var m = UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>(); return "ouvert " + m.IsOpen + ", curseur libre " + ForceQuit.Core.GameCursor.UiOpen;')"
shot play_debug
ev 'foreach (var btn in UnityEngine.Object.FindObjectsByType<UnityEngine.UI.Button>()) { var t = btn.GetComponentInChildren<TMPro.TMP_Text>(); if (t != null && t.text == "+10 000 €") { btn.onClick.Invoke(); return "bouton +10 000 € cliqué"; } } return "bouton introuvable";'
tap F1
echo "menu fermé : $(ev 'return "ouvert " + UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>().IsOpen;') | $(ev "$STATE")"
echo "boutique : $(ev 'var i = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.Interactor>(); return i.Current == null ? "rien en vue" : i.Current.Prompt;')"
tap E
echo "après achat 2 : $(ev "$STATE")"
face 0.15 -5.6 90; smash Baie_D02_2 2 play_tool2
face -0.2 -10.4 -90; tap E
echo "après achat 3 : $(ev "$STATE") | boutique : $(ev 'var i = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.Interactor>(); return i.Current == null ? "rien en vue" : i.Current.Prompt;')"
face 0.15 -6.4 90; smash Baie_D02_1 1 play_tool3
tap Digit1
echo "outil après touche 1 : $(ev 'return ForceQuit.Progression.GameSession.Current.EquippedTool.displayName;')"
tap Digit2
echo "outil après touche 2 : $(ev 'return ForceQuit.Progression.GameSession.Current.EquippedTool.displayName;')"
echo "pensée : $(ev 'var th = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.RitaThought>(); return (th.Host != null ? "dans " + th.Host.name : "en route") + " à " + th.transform.position.ToString("F1") + ", acculée " + th.Cornered;')"
host=$(ev "$FPC"' var th = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.RitaThought>(); var r = th.Host; if (r == null) return "aucune"; var pos = r.FrontPoint + r.FrontDirection * 0.45f; pos.y = 0.02f; var d = -r.FrontDirection; p.Teleport(pos, UnityEngine.Mathf.Atan2(d.x, d.z) * UnityEngine.Mathf.Rad2Deg); p.SetPitch(-3f); return r.name;')
echo "chasse : face à $host"; sleep 0.6
shot play_thought
if [ "$host" != "aucune" ]; then
  keys "UnityEngine.InputSystem.Key.Enter"; sleep 1.0; shot play_crit; sleep 1.4; keys ""; sleep 1.5
  echo "après la chasse : $(ev 'var th = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.RitaThought>(); return (th.Host != null ? "cachée dans " + th.Host.name : "en route") + ", acculée " + th.Cornered;') | $(ev "$STATE")"
fi
$U command console get --level log --tail 400 --format json --project-path "$P" --caller plugin --skill unity-cli 2>/dev/null | python3 -c "
import sys, json, collections, re
d = json.load(sys.stdin); d = d.get('data', d)
c = collections.Counter(); errs = []; warns = []; hits = []; crits = []
for e in d.get('entries', []):
    m = e['message'].splitlines()[0]
    if '[TEST]' in m:
        k = re.sub(r' Baie_\S+', '', m.replace('[TEST] ', ''))
        k = re.sub(r' : .*', '', k) if k.startswith('coup') else k
        c[k] += 1
        if m.startswith('[TEST] coup Baie_D02_') or m.startswith('[TEST] coup Baie_D01_2'): hits.append(m.replace('[TEST] coup ', ''))
        if 'CRITIQUE' in m or 'pensée' in m: crits.append(m.replace('[TEST] ', ''))
    if e.get('level') == 'error': errs.append(m[:220])
    if e.get('level') == 'warn': warns.append(m[:220])
print('événements :', dict(c))
print('coups détaillés :', ' / '.join(hits)); print('coups critiques :', [m for m in crits])
print('erreurs console :', errs or 'aucune')
print('avertissements :', list(dict.fromkeys(warns))[:6] or 'aucun')"
ev 'foreach (var n in new[] { "BotKeyboard", "BotMouse" }) { var d = UnityEngine.InputSystem.InputSystem.GetDevice(n); if (d != null) UnityEngine.InputSystem.InputSystem.RemoveDevice(d); } var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.PointersAndKeyboardsRespectGameViewFocus; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.ResetAndDisableNonBackgroundDevices; return "nettoyé";' >/dev/null
$U command editor.playmode stop --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
echo "Play Mode : $($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E 'playMode' | awk '{print $2}')"
