#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$(cd "$HERE/../.." && pwd)"
OUT="${1:-${TMPDIR:-/tmp}/forcequit-menus}"
mkdir -p "$OUT"
export UNITY_NO_BANNER=1 UNITY_NO_AGENT_HINTS=1
U=~/.unity/bin/unity
FAIL=0
ev() { $U command script eval --code "$1" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
state() { $U command script eval --file "$HERE/menu_state.cs" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -v CS0618 | tail -1; }
shot() { $U command capture game_view --source camera --overlay true --width 1920 --height 1080 --output-path "$OUT/$1.png" --project-path "$P" --caller plugin --skill unity-cli 2>&1 | grep -iE "warn|error" | head -2; }
screen() { ev "UnityEngine.ScreenCapture.CaptureScreenshot(\"$OUT/$1.png\", 2); return \"capture\";" >/dev/null; sleep 1.2; }
KB='var kb = (UnityEngine.InputSystem.Keyboard)UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard");'
CLICK='foreach (var key in UnityEngine.Object.FindObjectsByType<ForceQuit.UI.KeyButton>()) if (key.name == NAME && key.isActiveAndEnabled) { key.onClick.Invoke(); break; }'
SLIDER='foreach (var s in UnityEngine.Object.FindObjectsByType<ForceQuit.UI.OptionSlider>()) if (s.transform.parent.name == ROW) s.value = VALUE;'
tap() { ev "$KB UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState(UnityEngine.InputSystem.Key.$1)); LitMotion.LMotion.Create(0f, 1f, 0.12f).WithScheduler(LitMotion.MotionScheduler.UpdateIgnoreTimeScale).WithOnComplete(() => UnityEngine.InputSystem.InputSystem.QueueStateEvent(kb, new UnityEngine.InputSystem.LowLevel.KeyboardState())).RunWithoutBinding(); return \"touche\";" >/dev/null; sleep 0.6; }
click() { ev "string NAME = \"$1\"; $CLICK return \"clic\";" >/dev/null; sleep 0.6; }
check() {
  if echo "$2" | grep -qE "$3"; then echo "   ok   $1"; else echo "   ÉCHEC $1"; echo "        $2"; FAIL=1; fi
}
waitscene() {
  for i in $(seq 1 40); do
    sleep 0.5
    r=$(ev "return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name + (ForceQuit.UI.ScreenFader.Busy ? \" fondu\" : \"\");")
    [ "$r" = "$1" ] && break
  done
  sleep 0.6
  echo "$r"
}
playmode() {
  $U command editor.playmode "$1" --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
  $U status --until-ready --timeout 120 --project-path "$P" >/dev/null 2>&1
  if [ "$1" = "start" ]; then
    $U command job wait --project-path "$P" --caller plugin --skill unity-cli -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 10 >/dev/null 2>&1
    ev 'var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.IgnoreFocus; if (UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard") == null) UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>("BotKeyboard"); return "prêt";' >/dev/null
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

DIR=$(ev 'return ForceQuit.Save.SaveSystem.FolderPath;')
BACKUP="$OUT/sauvegarde_avant_test"
rm -rf "$BACKUP"; mkdir -p "$BACKUP"
[ -d "$DIR" ] && cp -p "$DIR"/* "$BACKUP"/ 2>/dev/null
rm -f "$DIR"/save.json "$DIR"/save.bak* "$DIR"/save.corrompu "$DIR"/save.tmp "$DIR"/settings.json "$DIR"/settings.json.tmp
echo "dossier : $DIR (copie de sûreté : $(ls "$BACKUP" | wc -l | tr -d ' ') fichier(s))"
ev 'UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/_Project/Scenes/Boot.unity"); return "Boot ouvert";' >/dev/null
$U command console clear --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor set_auto_tick --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1
$U command editor.playmode set_run_in_background --project-path "$P" --caller plugin --skill unity-cli >/dev/null 2>&1

echo "A. Boot, premier lancement"
playmode start
sleep 0.6
B0=$(ev 'var b = UnityEngine.Object.FindAnyObjectByType<ForceQuit.UI.BootFlow>(); return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name + " carton " + ForceQuit.UI.BootFlow.NoticeShown + " affiché " + (b != null && b.ShowingNotice);')
check "carton du premier lancement" "$B0" "carton True"
if echo "$B0" | grep -q "affiché True"; then shot menus_0_boot; tap Space; echo "   touche Espace envoyée"; else echo "   carton déjà passé (4 s)"; fi
check "le Boot passe au menu" "$(waitscene MainMenu)" "^MainMenu$"
S=$(state)
check "menu : curseur libre, Jouer sélectionné, Continuer grisé" "$S" "curseur=libre sélection=Play .*continuer=grisé « Aucune partie »"
check "menu : curseur déverrouillé et visible" "$S" "verrou=None/visible"
check "options lues : valeurs par défaut" "$S" "musique=0.80/-1.9dB maître=0.0dB sensibilité=1.00"

echo "B. navigation au clavier et options"
tap DownArrow
check "flèche bas : Continuer grisé sauté, Options" "$(state)" "sélection=Options"
check "musique du menu sur le groupe Music" "$(ev 'var list = new System.Collections.Generic.List<string>(); foreach (var a in UnityEngine.Object.FindObjectsByType<UnityEngine.AudioSource>()) list.Add(a.name + "->" + (a.outputAudioMixerGroup != null ? a.outputAudioMixerGroup.name : "aucun")); return string.Join(", ", list);')" "^Musique->Music$"
tap Enter
sleep 0.4
S=$(state)
check "Entrée ouvre les options, onglet Audio" "$S" "options=ouvertes .*sélection=Tab_Audio"
ev "string ROW = \"Option_Musique\"; float VALUE = 0.35f; $SLIDER return \"réglé\";" >/dev/null
sleep 0.5
check "musique à 35 % : -9,1 dB dans le mixeur" "$(state)" "musique=0.35/-9.1dB"
screen menus_1_options_audio
click "Tab_Contrôles"
ev "string ROW = \"Option_Sensibilite\"; float VALUE = 1.85f; $SLIDER return \"réglé\";" >/dev/null
sleep 0.4
check "onglet Contrôles : sensibilité à 1,85" "$(state)" "options=ouvertes .*sensibilité=1.85"
screen menus_1b_options_controles
ev 'foreach (var o in UnityEngine.Object.FindObjectsByType<ForceQuit.UI.OptionsScreen>()) o.ShowPage(1); return "graphismes";' >/dev/null
sleep 0.4
screen menus_2_options_graphismes
QUAL='string t = "?"; int n = 0; ForceQuit.UI.OptionSelector q = null; foreach (var s in UnityEngine.Object.FindObjectsByType<ForceQuit.UI.OptionSelector>()) if (s.transform.parent.name == "Option_Qualite") q = s; if (q != null) { STEP t = q.Text; n = q.Count; } return "niveau " + UnityEngine.QualitySettings.names[UnityEngine.QualitySettings.GetQualityLevel()] + " (" + UnityEngine.QualitySettings.renderPipeline.name + ") affiché " + t + " choix " + n;'
check "Qualité : Haute par défaut, deux niveaux" "$(ev "${QUAL/STEP/}")" "niveau PC \(PC_RPAsset\) affiché Haute choix 2"
check "Qualité basse : niveau et rendu changés" "$(ev "${QUAL/STEP/q.Step(-1);}")" "niveau PC Basse \(PC_Basse_RPAsset\) affiché Basse"
check "Qualité haute : retour au rendu PC" "$(ev "${QUAL/STEP/q.Step(1);}")" "niveau PC \(PC_RPAsset\) affiché Haute"
tap Escape
sleep 0.4
S=$(state)
check "Échap ferme les options, retour sur Options" "$S" "options=fermées .*sélection=Options"
check "sensibilité à 1,85" "$S" "sensibilité=1.85"
FILE=$(ev 'return ForceQuit.Save.SettingsService.FilePath;')
check "settings.json écrit" "$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print('musique %.2f sensibilité %.2f carton %s qualité %s' % (d['musicVolume'], d['mouseSensitivity'], d['bootNoticeSeen'], d['quality']))" "$FILE" 2>&1)" "musique 0.35 sensibilité 1.85 carton True qualité PC$"
screen menus_3_principal

echo "C. Jouer, puis la pause"
click Play
check "Jouer charge Game" "$(waitscene Game)" "^Game$"
S=$(state)
check "jeu : temps 1, curseur capturé, HUD visible" "$S" "pause=fermée .*temps=1 curseur=capturé .*hud=visible"
check "jeu : curseur verrouillé et caché" "$S" "verrou=Locked/caché"
check "réglages appliqués au joueur et au mixeur" "$S" "musique=0.35/-9.1dB .*sensibilité=1.85/joueur 1.85"
MONEY=$(ev 'var s = ForceQuit.Progression.GameSession.Current; s.Wallet.Add(12345); var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>(); p.Teleport(new UnityEngine.Vector3(0.2f, 0.02f, -6.1f), 12f); return s.Wallet.Balance.ToString();')
echo "   argent ajouté : $MONEY centimes"
tap Escape
sleep 0.5
S=$(state)
check "Échap ouvre la pause : temps 0, curseur libre, HUD caché, Reprendre" "$S" "pause=ouverte .*temps=0 curseur=libre sélection=Resume hud=caché"
sleep 0.4
check "son baissé de 6 dB" "$(state)" "maître=-6.0dB"
screen menus_4_pause
click Options
S=$(state)
check "options depuis la pause" "$S" "pause=ouverte options=ouvertes .*temps=0"
ev 'foreach (var o in UnityEngine.Object.FindObjectsByType<ForceQuit.UI.OptionsScreen>()) if (o.IsOpen) o.ShowPage(3); return "accessibilité";' >/dev/null
sleep 0.4
screen menus_5_options_pause
tap Escape
check "Échap ferme les options, la pause reste" "$(state)" "pause=ouverte options=fermées .*sélection=Options"
tap Escape
sleep 0.4
check "Échap reprend : temps 1, curseur capturé, HUD visible, son rétabli" "$(state)" "pause=fermée .*temps=1 curseur=capturé .*hud=visible .*maître=0.0dB"
tap Escape
click MainMenu
check "Menu principal ramène au menu" "$(waitscene MainMenu)" "^MainMenu$"
S=$(state)
check "Continuer actif avec QI et durée" "$S" "continuer=actif « QI 14.{1,3}000 .{1,3} 0.{1,3}min »"
check "retour au menu : curseur libre et visible" "$S" "curseur=libre .*verrou=None/visible"
check "sauvegarde écrite au retour au menu" "$(python3 -c "import json,sys,os; d=json.load(open(os.path.join(sys.argv[1],'save.json'))); print('argent', d['moneyCents'])" "$DIR" 2>&1)" "argent $MONEY"
check "qualité basse enregistrée pour la relance" "$(ev 'ForceQuit.Save.SettingsService.Change(s => s.quality = "PC Basse"); ForceQuit.Save.SettingsService.Save(); return UnityEngine.QualitySettings.names[UnityEngine.QualitySettings.GetQualityLevel()];')" "^PC Basse$"
console "première partie"

echo "D. relance"
playmode stop
playmode start
check "relance : pas de carton, menu direct" "$(waitscene MainMenu)" "^MainMenu$"
S=$(state)
check "options gardées après la relance" "$S" "musique=0.35/-9.1dB .*sensibilité=1.85"
check "Continuer sélectionné" "$S" "sélection=Continue"
check "qualité basse appliquée au lancement" "$(ev 'return UnityEngine.QualitySettings.names[UnityEngine.QualitySettings.GetQualityLevel()] + " / " + UnityEngine.QualitySettings.renderPipeline.name;')" "^PC Basse / PC_Basse_RPAsset$"
click Continue
check "Continuer charge Game" "$(waitscene Game)" "^Game$"
sleep 0.5
check "partie rechargée : argent et sensibilité" "$(ev 'var s = ForceQuit.Progression.GameSession.Current; var p = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>(); return "chargée " + ForceQuit.Save.SaveSystem.LastLoad + " argent " + s.Wallet.Balance + " sensibilité " + p.SensitivityMultiplier.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture) + " position " + p.transform.position.ToString("F1");')" "chargée Main argent $MONEY sensibilité 1.85 position \(0.2, -?0.0, -6.1\)"
console "après la relance"

ev 'var d = UnityEngine.InputSystem.InputSystem.GetDevice("BotKeyboard"); if (d != null) UnityEngine.InputSystem.InputSystem.RemoveDevice(d); var st = UnityEngine.InputSystem.InputSystem.settings; st.editorInputBehaviorInPlayMode = UnityEngine.InputSystem.InputSettings.EditorInputBehaviorInPlayMode.PointersAndKeyboardsRespectGameViewFocus; st.backgroundBehavior = UnityEngine.InputSystem.InputSettings.BackgroundBehavior.ResetAndDisableNonBackgroundDevices; return "nettoyé";' >/dev/null
playmode stop
rm -f "$DIR"/save.json "$DIR"/save.bak* "$DIR"/save.corrompu "$DIR"/save.tmp "$DIR"/settings.json "$DIR"/settings.json.tmp
cp -p "$BACKUP"/* "$DIR"/ 2>/dev/null
ev 'UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/_Project/Scenes/Game.unity"); return "Game rouvert";' >/dev/null
echo "fichiers du dossier remis comme avant le test : $(ls "$DIR" | tr '\n' ' ')"
if [ $FAIL -eq 0 ]; then echo "RÉSULTAT : tout est vert"; else echo "RÉSULTAT : ÉCHEC"; fi
exit $FAIL
