var inv = System.Globalization.CultureInfo.InvariantCulture;
var sb = new System.Text.StringBuilder();
var es = UnityEngine.EventSystems.EventSystem.current;
string selected = es != null && es.currentSelectedGameObject != null ? es.currentSelectedGameObject.name : "aucune";
var settings = ForceQuit.Save.SettingsService.Current;
float music;
float master;
bool hasMusic = ForceQuit.Audio.MixerController.TryGetDecibels(ForceQuit.Audio.AudioChannel.Music, out music);
ForceQuit.Audio.MixerController.TryGetDecibels(ForceQuit.Audio.AudioChannel.Master, out master);
var pause = UnityEngine.Object.FindAnyObjectByType<ForceQuit.UI.PauseMenu>();
var menu = UnityEngine.Object.FindAnyObjectByType<ForceQuit.UI.MainMenuScreen>();
var player = UnityEngine.Object.FindAnyObjectByType<ForceQuit.Player.FirstPersonController>();
var hud = UnityEngine.Object.FindAnyObjectByType<ForceQuit.UI.GreyboxHud>();
bool optionsOpen = (pause != null && pause.Options != null && pause.Options.IsOpen) || (menu != null && menu.Options != null && menu.Options.IsOpen);
sb.Append("scène=" + UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
sb.Append(" fondu=" + (ForceQuit.UI.ScreenFader.Busy ? "en cours" : "fini"));
sb.Append(" pause=" + (pause != null && pause.IsOpen ? "ouverte" : "fermée"));
sb.Append(" options=" + (optionsOpen ? "ouvertes" : "fermées"));
sb.Append(" temps=" + UnityEngine.Time.timeScale.ToString("0.##", inv));
sb.Append(" curseur=" + (ForceQuit.Core.GameCursor.UiOpen ? "libre" : "capturé"));
sb.Append(" sélection=" + selected);
sb.Append(" hud=" + (hud == null ? "-" : hud.Visible ? "visible" : "caché"));
sb.Append(" musique=" + settings.musicVolume.ToString("0.00", inv) + "/" + (hasMusic ? music.ToString("0.0", inv) + "dB" : "absent"));
sb.Append(" maître=" + master.ToString("0.0", inv) + "dB");
sb.Append(" sensibilité=" + settings.mouseSensitivity.ToString("0.00", inv) + (player != null ? "/joueur " + player.SensitivityMultiplier.ToString("0.00", inv) : ""));
foreach (var key in UnityEngine.Object.FindObjectsByType<ForceQuit.UI.KeyButton>())
{
    if (key.name != "Continue") continue;
    sb.Append(" continuer=" + (key.interactable ? "actif" : "grisé") + " « " + (key.Detail != null ? key.Detail.text : "") + " »");
}
sb.Append(" verrou=" + UnityEngine.Cursor.lockState + (UnityEngine.Cursor.visible ? "/visible" : "/caché"));
return sb.ToString();
