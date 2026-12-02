#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
FPC='var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>();'
TH='var th = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.RitaThought>();'
TU='var tu = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.ToolUser>();'
SES='var s = ForceQuit.Progression.GameSession.Current;'
KB='var kb = (UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard");'
HIT='ForceQuit.Gameplay.HitInfo Hit(ForceQuit.Gameplay.Rack r, float damage, int tool) { return new ForceQuit.Gameplay.HitInfo { Point = r.FrontPoint, Normal = r.FrontDirection, Direction = -r.FrontDirection, Damage = damage, Tool = ForceQuit.Progression.GameSession.Current.Economy.tools[tool] }; }'
keys() { ev "$KB UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState($1)); return \"touches\";" >/dev/null; }
THS="$TH"' return th.Host != null ? "cachée dans " + th.Host.name : (th.IsTravelling ? "en vol" : "en attente");'
SWINGS='var list = (System.Collections.Generic.List<float>)System.AppDomain.CurrentDomain.GetData("fq_swings");'
waithost() { for i in $(seq 1 ${1:-20}); do sleep 0.6; s=$(ev "$THS"); case "$s" in cachée*) break;; esac; done; echo "$s"; }
state=$($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E "playMode" | awk '{print $2}')
if [ "$state" != "stopped" ]; then echo "Play Mode déjà actif ($state) : test annulé"; exit 1; fi
$U command console clear --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode start --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
$U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 >/dev/null 2>&1
ev 'var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.IgnoreFocus; UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>("BotKeyboard");
ForceQuit.Gameplay.RitaBrain.Current.IqChanged += (v, d, c) => UnityEngine.Debug.Log("[TEST] QI " + d + (c ? " critique" : ""));
'"$TU"' System.AppDomain.CurrentDomain.SetData("fq_swings", new System.Collections.Generic.List<float>()); System.AppDomain.CurrentDomain.SetData("fq_whiffs", 0);
tu.Swung += () => ((System.Collections.Generic.List<float>)System.AppDomain.CurrentDomain.GetData("fq_swings")).Add(UnityEngine.Time.time);
tu.Whiffed += () => System.AppDomain.CurrentDomain.SetData("fq_whiffs", (int)System.AppDomain.CurrentDomain.GetData("fq_whiffs") + 1);
return "prêt";' >/dev/null

ev "$FPC"' p.Teleport(new UnityEngine.Vector3(0f, 0.02f, -7.5f), 0f); p.SetPitch(0f); return "allée";' >/dev/null
sleep 0.6
keys "UnityEngine.InputSystem.Key.Enter"; sleep 4.5; keys ""; sleep 0.8
echo "1. cadence du clavier : $(ev "$SWINGS"' if (list.Count < 3) return list.Count + " élans"; float sum = 0f, min = 99f, max = 0f; for (int i = 1; i < list.Count; i++) { float d = list[i] - list[i - 1]; sum += d; min = UnityEngine.Mathf.Min(min, d); max = UnityEngine.Mathf.Max(max, d); } return list.Count + " élans, " + (int)System.AppDomain.CurrentDomain.GetData("fq_whiffs") + " impacts dans le vide, écart moyen " + (sum / (list.Count - 1)).ToString("F3") + " s (min " + min.ToString("F3") + ", max " + max.ToString("F3") + ")";')"

ev "$SES"' foreach (var t in s.Economy.tools) s.GrantTool(t); s.Equip(s.Economy.tools[0]); System.AppDomain.CurrentDomain.SetData("fq_switch", "on");
ForceQuit.Gameplay.Rack.AnyHit += (r, h, res) => { if (r.name == "Baie_D01_2") UnityEngine.Debug.Log("[TEST] coup " + h.Tool.displayName + " " + res.DamageDealt + (res.Critical ? " critique" : "")); };
'"$TU"' tu.Swung += () => { if (System.AppDomain.CurrentDomain.GetData("fq_switch") == null) return; var ss = ForceQuit.Progression.GameSession.Current; if (ss.EquippedTool == ss.Economy.tools[0]) ss.Equip(ss.Economy.tools[2]); UnityEngine.InputSystem.InputSystem.QueueStateEvent((UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard"), new UnityEngine.InputSystem.LowLevel.KeyboardState()); };
'"$FPC"' p.Teleport(new UnityEngine.Vector3(0.15f, 0.02f, -8.05f), 90f); p.SetPitch(0f); return "prêt";' >/dev/null
sleep 0.6
keys "UnityEngine.InputSystem.Key.Enter"; sleep 0.25; keys ""; sleep 1.2
echo "2. changement d'outil pendant le coup : $(ev 'System.AppDomain.CurrentDomain.SetData("fq_switch", null); var r = UnityEngine.GameObject.Find("Hall/Baies/Baie_D01_2").GetComponent<ForceQuit.Gameplay.Rack>(); return "Baie_D01_2 à " + r.Health + " PV sur " + r.Definition.maxHealth + " (attendu 5, ou 3 si la pensée y était), outil en main " + ForceQuit.Progression.GameSession.Current.EquippedTool.displayName;')"

echo "   pensée : $(waithost 25)"
echo "3. coup critique : $(ev "$TH"' var r = th.Host; if (r == null) return "pas d hôte"; var res = r.ReceiveHit(new ForceQuit.Gameplay.HitInfo { Point = r.FrontPoint, Normal = r.FrontDirection, Direction = -r.FrontDirection, Damage = 1f, Tool = ForceQuit.Progression.GameSession.Current.Economy.tools[0] }); var texts = new System.Collections.Generic.List<string>(); foreach (var t in UnityEngine.Object.FindObjectsByType<TMPro.TextMeshProUGUI>()) if (t.name == "Popup") texts.Add(t.text); return "critique " + res.Critical + ", textes affichés : " + string.Join(" | ", texts);')"

OUTL='int outlines = 0; foreach (var mat in UnityEngine.Resources.FindObjectsOfTypeAll<UnityEngine.Material>()) if (mat.name.EndsWith(" Outline")) outlines++;'
echo "4. textes d'interaction : $(ev "$SES"' var loot = UnityEngine.GameObject.Find("Hall/Baies/Baie_D01_1").GetComponent<ForceQuit.Gameplay.Rack>().Definition.stages[2].drops[0].loot; s.Bag.TryAdd(loot); var m = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.Merchant>(); var b = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Gameplay.ShopTerminal>(); '"$OUTL"' return "revendeur, même chaîne d une image à l autre : " + object.ReferenceEquals(m.Prompt, m.Prompt) + " (" + m.Prompt + "), boutique : " + object.ReferenceEquals(b.Prompt, b.Prompt) + " (" + b.Prompt + "), matériaux de contour " + outlines;')"

ev "$FPC"' p.Landed += v => UnityEngine.Debug.Log("[TEST] atterrissage " + v); ForceQuit.Core.TimeControl.Paused = true; return "pause";' >/dev/null
sleep 1.2; ev 'ForceQuit.Core.TimeControl.Paused = false; return "reprise";' >/dev/null; sleep 1.0
echo "5. pause puis reprise : $(ev "$FPC"' return "au sol " + p.IsGrounded;') (atterrissages : voir le journal)"

echo "6. pensée sans refuge"
echo "   départ : $(waithost 25)"
host=$(ev "$TH"' var h = th.Host; if (h == null) return "aucune"; var all = new System.Collections.Generic.List<ForceQuit.Gameplay.Rack>(ForceQuit.Gameplay.Rack.All); int off = 0; foreach (var r in all) if (UnityEngine.Vector3.Distance(r.transform.position, h.transform.position) > 3.9f) { r.gameObject.SetActive(false); off++; } return h.name + " (" + off + " baies éteintes, " + ForceQuit.Gameplay.Rack.All.Count + " restantes)";')
echo "   hôte $host"
echo "   $(ev "$TH $HIT"' var h = th.Host; if (h == null) return "pas d hôte au moment de casser"; h.ReceiveHit(Hit(h, 100f, 2)); return "hôte " + h.name + " cassé";')"
sleep 3.0; echo "   après la casse de l'hôte : $(ev "$THS")"
ev "$HIT"' var all = new System.Collections.Generic.List<ForceQuit.Gameplay.Rack>(ForceQuit.Gameplay.Rack.All); foreach (var r in all) if (!r.IsBroken) r.ReceiveHit(Hit(r, 100f, 2)); return "voisines cassées";' >/dev/null
sleep 1.5; echo "   plus aucune baie : $(ev "$THS")"
ev 'foreach (UnityEngine.Transform c in UnityEngine.GameObject.Find("Hall/Baies").transform) c.gameObject.SetActive(true); return "rallumées";' >/dev/null
echo "   baies rallumées : $(waithost 25)"

echo "7. plafonds des débris et du butin"
for batch in 1 2 3 4; do
  ev "$HIT"' int n = 0; var all = new System.Collections.Generic.List<ForceQuit.Gameplay.Rack>(ForceQuit.Gameplay.Rack.All); foreach (var r in all) { if (n >= 8) break; if (r.IsBroken || r.HostsThought) continue; r.ReceiveHit(Hit(r, 100f, 2)); n++; } return n + " baies";' >/dev/null
  sleep 1.0
done
sleep 7.0
ev "$HIT"' int n = 0; var all = new System.Collections.Generic.List<ForceQuit.Gameplay.Rack>(ForceQuit.Gameplay.Rack.All); foreach (var r in all) { if (n >= 6) break; if (r.IsBroken || r.HostsThought) continue; r.ReceiveHit(Hit(r, 100f, 2)); n++; } return n + " baies";' >/dev/null
sleep 2.0
echo "   $(ev 'int broken = 0; foreach (var r in ForceQuit.Gameplay.Rack.All) if (r.IsBroken) broken++; int kinematic = 0, flying = 0; foreach (var l in ForceQuit.Gameplay.LootPickup.Active) { var b = l.GetComponent<UnityEngine.Rigidbody>(); if (b.isKinematic) kinematic++; else if (!b.IsSleeping()) flying++; } return broken + " baies cassées, butin au sol " + ForceQuit.Gameplay.LootPickup.Active.Count + " (dont " + kinematic + " figés, " + flying + " encore en mouvement), images/s " + (1f / UnityEngine.Time.smoothDeltaTime).ToString("F0");')"
echo "   matériaux de contour après tous ces coups : $(ev "$OUTL"' return outlines.ToString();')"

ev 'var m = UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>(); m.Toggle(); foreach (var btn in UnityEngine.Object.FindObjectsByType<UnityEngine.UI.Button>()) { var t = btn.GetComponentInChildren<TMPro.TMP_Text>(); if (t != null && t.text.StartsWith("Vitesse du jeu")) btn.onClick.Invoke(); } return "ok";' >/dev/null
echo "8. menu ouvert avant relance : $(ev 'return "curseur libre " + ForceQuit.Core.GameCursor.UiOpen + ", vitesse " + ForceQuit.Core.TimeControl.BaseScale;')"
ev 'foreach (var btn in UnityEngine.Object.FindObjectsByType<UnityEngine.UI.Button>()) { var t = btn.GetComponentInChildren<TMPro.TMP_Text>(); if (t != null && t.text == "Recommencer la partie") { btn.onClick.Invoke(); return "relancé"; } } return "bouton introuvable";' >/dev/null
sleep 4.0
echo "   après relance : $(ev 'int broken = 0; foreach (var r in ForceQuit.Gameplay.Rack.All) if (r.IsBroken) broken++; var m = UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>(); return ForceQuit.Gameplay.Rack.All.Count + " baies dont " + broken + " cassées, QI " + ForceQuit.Gameplay.RitaBrain.Current.Iq + ", butin au sol " + ForceQuit.Gameplay.LootPickup.Active.Count + ", curseur libre " + ForceQuit.Core.GameCursor.UiOpen + ", vitesse " + ForceQuit.Core.TimeControl.BaseScale + " (temps " + UnityEngine.Time.timeScale + "), menu ouvert " + m.IsOpen + ", argent " + ForceQuit.Core.Money.Format(ForceQuit.Progression.GameSession.Current.Wallet.Balance) + ", outil " + ForceQuit.Progression.GameSession.Current.EquippedTool.displayName;')"
ev "$TU"' System.AppDomain.CurrentDomain.SetData("fq_swings", new System.Collections.Generic.List<float>()); tu.Swung += () => ((System.Collections.Generic.List<float>)System.AppDomain.CurrentDomain.GetData("fq_swings")).Add(UnityEngine.Time.time); '"$FPC"' p.Teleport(new UnityEngine.Vector3(0f, 0.02f, -7.5f), 0f); return "prêt";' >/dev/null
sleep 0.5; keys "UnityEngine.InputSystem.Key.Enter"; sleep 1.5; keys ""; sleep 0.5
echo "   commandes après relance : $(ev "$SWINGS"' return list.Count + " élans en 1,5 s";')"

ev 'var m = UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>(); m.Toggle(); foreach (var btn in UnityEngine.Object.FindObjectsByType<UnityEngine.UI.Button>()) { var t = btn.GetComponentInChildren<TMPro.TMP_Text>(); if (t != null && t.text.StartsWith("Vitesse du jeu")) btn.onClick.Invoke(); } return "ok";' >/dev/null
echo "9. menu debug détruit alors qu'il est ouvert, avant : $(ev 'return "curseur libre " + ForceQuit.Core.GameCursor.UiOpen + ", vitesse " + ForceQuit.Core.TimeControl.BaseScale;')"
ev 'UnityEngine.Object.Destroy(UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>().gameObject); return "détruit";' >/dev/null
sleep 0.5
echo "   après : $(ev 'return "curseur libre " + ForceQuit.Core.GameCursor.UiOpen + ", vitesse " + ForceQuit.Core.TimeControl.BaseScale + ", menu encore là " + (UnityEngine.Object.FindAnyObjectByType<ForceQuit.DebugTools.DebugMenu>() != null);')"
echo "10. contours du texte : $(ev 'int on = 0, all = 0; foreach (var mat in UnityEngine.Resources.FindObjectsOfTypeAll<UnityEngine.Material>()) if (mat.name.EndsWith(" Outline")) { all++; if (mat.IsKeywordEnabled("OUTLINE_ON")) on++; } return on + " matériaux sur " + all + " avec le contour actif";')"

$U command console get --level log --tail 400 --format json --project-path "$P" --caller plugin --skill unity-cli 2>/dev/null | python3 -c "
import sys, json
d = json.load(sys.stdin); d = d.get('data', d)
entries = d.get('entries', [])
lines = [e['message'].splitlines()[0].replace('[TEST] ', '') for e in entries if '[TEST]' in e['message']]
print('coups sur Baie_D01_2 :', [l for l in lines if l.startswith('coup')])
print('journal QI :', [l for l in lines if l.startswith('QI')][:8])
print('atterrissages :', [l for l in lines if l.startswith('atterrissage')] or 'aucun')
errs = [e['message'].splitlines()[0][:200] for e in entries if e.get('level') == 'error']
warns = [e['message'].splitlines()[0][:200] for e in entries if e.get('level') == 'warn']
print('erreurs console :', list(dict.fromkeys(errs))[:8] or 'aucune', '(' + str(len(errs)) + ')')
print('avertissements :', list(dict.fromkeys(warns))[:8] or 'aucun', '(' + str(len(warns)) + ')')"
ev 'var d = UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard"); if (d != null) UnityEngine.InputSystem.InputSystem.RemoveDevice(d); var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.PointersAndKeyboardsRespectGameViewFocus; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.ResetAndDisableNonBackgroundDevices; System.AppDomain.CurrentDomain.SetData("fq_swings", null); System.AppDomain.CurrentDomain.SetData("fq_whiffs", null); return "nettoyé";' >/dev/null
$U command editor.playmode stop --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
echo "Play Mode : $($U command editor status --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -E 'playMode' | awk '{print $2}')"
