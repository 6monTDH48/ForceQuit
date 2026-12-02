using System;
using System.Collections.Generic;
using System.IO;
using ForceQuit.Core;
using ForceQuit.Gameplay;
using ForceQuit.Player;
using ForceQuit.Progression;
using ForceQuit.Save;
using ForceQuit.UI;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace ForceQuit.DebugTools
{
    public class DebugMenu : MonoBehaviour
    {
        const string DebugArgument = "-debug";

        [SerializeField] TMP_FontAsset font;

        readonly List<TextMeshProUGUI> toggleLabels = new List<TextMeshProUGUI>();
        GameObject panel;
        FirstPersonController player;
        bool pushed;
        bool fastTime;
        bool fastPlayer;

        public bool IsOpen => panel != null && panel.activeSelf;

        public static bool Allowed => Debug.isDebugBuild || Array.IndexOf(Environment.GetCommandLineArgs(), DebugArgument) >= 0;

        void Awake()
        {
            if (Allowed) return;
            enabled = false;
            Destroy(gameObject);
        }

        void Start()
        {
            player = FindAnyObjectByType<FirstPersonController>();
            Build();
            panel.SetActive(false);
        }

        void OnDisable()
        {
            if (pushed)
            {
                pushed = false;
                GameCursor.PopUi();
            }
            if (fastTime) SetFastTime(false);
            if (fastPlayer) SetFastPlayer(false);
        }

        void Update()
        {
            Keyboard keyboard = Keyboard.current;
            if (keyboard != null && keyboard.f1Key.wasPressedThisFrame) Toggle();
        }

        public void Toggle()
        {
            SetOpen(!IsOpen);
        }

        void SetOpen(bool open)
        {
            if (panel == null) return;
            panel.SetActive(open);
            if (open == pushed) return;
            pushed = open;
            if (open) GameCursor.PushUi();
            else GameCursor.PopUi();
        }

        void SetFastTime(bool value)
        {
            fastTime = value;
            TimeControl.BaseScale = value ? 10f : 1f;
        }

        void SetFastPlayer(bool value)
        {
            fastPlayer = value;
            if (player != null) player.SpeedMultiplier = value ? 10f : 1f;
        }

        void Build()
        {
            Canvas canvas = UiFactory.Canvas("DebugMenu", 100);
            canvas.transform.SetParent(transform, false);
            Image back = UiFactory.Panel("Panel", canvas.transform, Palette.WithAlpha(Palette.Ink, 0.94f), new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(40f, 0f), new Vector2(460f, 1000f));
            back.raycastTarget = true;
            panel = back.gameObject;
            var layout = panel.AddComponent<VerticalLayoutGroup>();
            layout.padding = new RectOffset(24, 24, 24, 24);
            layout.spacing = 10f;
            layout.childControlHeight = true;
            layout.childControlWidth = true;
            layout.childForceExpandHeight = false;
            TextMeshProUGUI title = UiFactory.Text("Title", panel.transform, font, 30f, Palette.PostIt, TextAlignmentOptions.Left, new Vector2(0f, 1f), new Vector2(0f, 1f), Vector2.zero, new Vector2(400f, 44f));
            title.text = "MENU DEBUG  (F1)";
            title.gameObject.AddComponent<LayoutElement>().preferredHeight = 44f;

            AddButton("+100 €", () => Session(s => s.Wallet.Add(10000)));
            AddButton("+10 000 €", () => Session(s => s.Wallet.Add(1000000)));
            AddButton("Débloquer outils et améliorations", UnlockAll);
            AddButton("RITA : −1 000 QI", () => RitaBrain.Current?.Change(-1000));
            foreach (Transform point in FindTeleports())
            {
                Transform target = point;
                AddButton("Téléporter : " + target.name.Replace("Teleport_", string.Empty), () => Teleport(target));
            }
            AddToggle("Vitesse du jeu ×10", () => fastTime, SetFastTime);
            AddToggle("Joueur ×10", () => fastPlayer, SetFastPlayer);
            AddButton("Capture d'écran HD", Screenshot);
            AddButton("Sauvegarder maintenant", () => SaveSystem.SaveNow());
            AddButton("Charger la sauvegarde", LoadSave);
            AddButton("Effacer la sauvegarde", EraseSave);
            AddButton("Recommencer la partie", Restart);
            AddButton("Fermer", Toggle);
        }

        void AddButton(string label, Action action)
        {
            Button button = UiFactory.Button("Button", panel.transform, font, label, Palette.InkSoft, Palette.Tablecloth, new Vector2(400f, 50f));
            button.onClick.AddListener(() => action());
        }

        void AddToggle(string label, Func<bool> read, Action<bool> write)
        {
            Button button = UiFactory.Button("Toggle", panel.transform, font, string.Empty, Palette.InkSoft, Palette.Tablecloth, new Vector2(400f, 50f));
            TextMeshProUGUI text = button.GetComponentInChildren<TextMeshProUGUI>();
            toggleLabels.Add(text);
            void Refresh() => text.text = label + " : " + (read() ? "OUI" : "non");
            Refresh();
            button.onClick.AddListener(() =>
            {
                write(!read());
                Refresh();
            });
        }

        static void Session(Action<GameSession> action)
        {
            if (GameSession.Current != null) action(GameSession.Current);
        }

        static void UnlockAll()
        {
            GameSession session = GameSession.Current;
            if (session == null) return;
            if (session.Economy.tools != null)
                foreach (ToolDefinition tool in session.Economy.tools) session.GrantTool(tool);
            if (session.Economy.upgrades != null)
                foreach (UpgradeDefinition upgrade in session.Economy.upgrades) session.GrantUpgrade(upgrade);
        }

        void Restart()
        {
            PrepareSceneChange();
            SaveSystem.NewGame();
        }

        void LoadSave()
        {
            PrepareSceneChange();
            SaveSystem.Continue();
        }

        void PrepareSceneChange()
        {
            SetOpen(false);
            if (fastTime) SetFastTime(false);
            if (fastPlayer) SetFastPlayer(false);
        }

        static void EraseSave()
        {
            SaveSystem.DeleteSave();
            GreyboxHud hud = FindAnyObjectByType<GreyboxHud>();
            if (hud != null) hud.Notify("Sauvegarde effacée : plus rien n'est écrit avant la prochaine partie", Palette.PostIt);
        }

        static IEnumerable<Transform> FindTeleports()
        {
            var points = new List<Transform>();
            foreach (Transform t in FindObjectsByType<Transform>())
                if (t.name.StartsWith("Teleport_", StringComparison.Ordinal)) points.Add(t);
            points.Sort((a, b) => string.CompareOrdinal(a.name, b.name));
            return points;
        }

        void Teleport(Transform target)
        {
            if (player == null) return;
            player.Teleport(target.position, target.eulerAngles.y);
        }

        static void Screenshot()
        {
            string folder = Application.isEditor
                ? Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Docs", "Screenshots"))
                : Path.Combine(Application.persistentDataPath, "Screenshots");
            Directory.CreateDirectory(folder);
            string path = Path.Combine(folder, "capture_" + DateTime.Now.ToString("yyyyMMdd_HHmmss") + ".png");
            ScreenCapture.CaptureScreenshot(path, 2);
            Debug.Log("Capture HD : " + path);
        }
    }
}
