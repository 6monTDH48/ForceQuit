using System.Collections.Generic;
using ForceQuit.Core;
using ForceQuit.Save;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public class MainMenuScreen : MonoBehaviour
    {
        const string Transfer = "Transfert de votre appel…";
        const string WorriedLine = "Vous partez déjà ? Puis-je faire autre chose pour vous ?";
        const string GoodbyeLine = "Au re… Puis-je faire autre chose pour vous ?";

        [SerializeField] MenuBackdrop backdrop;

        readonly List<MotionHandle> motions = new List<MotionHandle>();

        UiTheme theme;
        Canvas canvas;
        RectTransform logo;
        UiWindow menu;
        KeyButton play;
        KeyButton resume;
        KeyButton options;
        KeyButton quit;
        OptionsScreen optionsScreen;
        ConfirmDialog confirm;
        CanvasGroup subtitle;
        TextMeshProUGUI subtitleText;
        MotionHandle subtitleMotion;
        InputAction back;
        bool hasSave;
        bool leaving;
        bool pushed;

        public bool HasSave => hasSave;
        public bool Leaving => leaving;
        public OptionsScreen Options => optionsScreen;
        public ConfirmDialog Confirm => confirm;
        public string SubtitleText => subtitleText != null && subtitle.alpha > 0.01f ? subtitleText.text : "";

        public void Setup(MenuBackdrop scene)
        {
            backdrop = scene;
        }

        void Awake()
        {
            back = new InputAction("Retour", InputActionType.Button, "<Keyboard>/escape");
            back.AddBinding("<Gamepad>/buttonEast");
        }

        void OnEnable()
        {
            back.Enable();
            if (!pushed)
            {
                pushed = true;
                GameCursor.PushUi();
            }
        }

        void OnDisable()
        {
            back.Disable();
            if (pushed)
            {
                pushed = false;
                GameCursor.PopUi();
            }
        }

        void OnDestroy()
        {
            back.Dispose();
            foreach (MotionHandle handle in motions)
            {
                if (handle.IsActive()) handle.Cancel();
            }
            if (subtitleMotion.IsActive()) subtitleMotion.Cancel();
        }

        void Start()
        {
            theme = UiTheme.Load();
            hasSave = SaveSystem.TryPeek(out SaveData data);
            Build(data);
            Intro();
        }

        void Build(SaveData data)
        {
            canvas = UiKit.Canvas("MainMenu", transform, 20);
            Transform root = canvas.transform;

            Image logoImage = UiKit.Shape("Logo", root, theme.logo, Color.white);
            logoImage.preserveAspect = true;
            float aspect = theme.logo != null ? theme.logo.rect.width / Mathf.Max(1f, theme.logo.rect.height) : 2f;
            logo = UiKit.Place(logoImage.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(40f, -24f), new Vector2(780f, 780f / aspect));

            menu = UiKit.Window(root, theme, "Accueil", "ACCUEIL", new Vector2(540f, 588f));
            UiKit.Place(menu.Root, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(72f, -470f), new Vector2(540f, 588f));
            var column = menu.Body.gameObject.AddComponent<VerticalLayoutGroup>();
            column.spacing = 18f;
            column.childAlignment = TextAnchor.UpperCenter;
            column.childControlWidth = false;
            column.childControlHeight = false;
            column.childForceExpandWidth = false;
            column.childForceExpandHeight = false;

            var size = new Vector2(452f, 98f);
            play = UiKit.Key(menu.Body, theme, "Play", "Jouer", size, !hasSave, 36f);
            string detail = hasSave ? "QI " + Money.Number(data.iq.points) + " · " + Duration(data.playSeconds) : "Aucune partie";
            resume = UiKit.Key(menu.Body, theme, "Continue", "Continuer", size, hasSave, 32f, detail);
            resume.interactable = hasSave;
            options = UiKit.Key(menu.Body, theme, "Options", "Options", size, false, 36f);
            quit = UiKit.Key(menu.Body, theme, "Quit", "Quitter", size, false, 36f);

            play.onClick.AddListener(OnPlay);
            resume.onClick.AddListener(OnContinue);
            options.onClick.AddListener(OnOptions);
            quit.onClick.AddListener(OnQuit);
            quit.Focused += () => SetWorried(true);
            quit.Unfocused += () => SetWorried(false);

            TextMeshProUGUI version = UiKit.Text("Version", root, theme, "Version " + Application.version, theme.smallSize, Palette.Tablecloth, TextAlignmentOptions.BottomRight);
            UiKit.Place(version.rectTransform, new Vector2(1f, 0f), new Vector2(1f, 0f), new Vector2(-36f, 24f), new Vector2(400f, 40f));
            UiFactory.Outline(version, Palette.Ink, 0.3f);

            BuildSubtitle(root);
            optionsScreen = OptionsScreen.Create(root, theme);
            confirm = ConfirmDialog.Create(root, theme, "NOUVELLE PARTIE");
        }

        void BuildSubtitle(Transform root)
        {
            RectTransform box = UiKit.Place(UiKit.Rect("Subtitle", root), new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(180f, 96f), new Vector2(1040f, 92f));
            subtitle = box.gameObject.AddComponent<CanvasGroup>();
            subtitle.alpha = 0f;
            subtitle.blocksRaycasts = false;
            UiKit.Stretch(UiKit.Shape("Back", box, theme.roundFill, Palette.WithAlpha(Palette.Ink, 0.8f)).rectTransform, 0f, 0f, 0f, 0f);
            RectTransform tab = UiKit.Place(UiKit.Pill("Speaker", box, theme, Palette.Phosphor, 2f), new Vector2(0f, 1f), new Vector2(0f, 0f), new Vector2(24f, -10f), new Vector2(104f, 38f));
            TextMeshProUGUI speaker = UiKit.Text("Name", tab, theme, "RITA", theme.smallSize, Palette.Ink, TextAlignmentOptions.Center);
            UiKit.Stretch(speaker.rectTransform, 0f, 0f, 0f, 2f);
            subtitleText = UiKit.Text("Line", box, theme, "", theme.subtitleSize, Palette.Tablecloth, TextAlignmentOptions.Center);
            subtitleText.textWrappingMode = TextWrappingModes.Normal;
            UiKit.Stretch(subtitleText.rectTransform, 28f, 28f, 10f, 8f);
        }

        void Intro()
        {
            motions.Add(UiKit.Appear(logo, null, theme));
            motions.Add(UiKit.Appear(menu.Root, menu.Group, theme, theme.staggerDelay));
            int index = 0;
            foreach (KeyButton key in new[] { play, resume, options, quit })
            {
                var rect = (RectTransform)key.transform;
                CanvasGroup group = key.gameObject.AddComponent<CanvasGroup>();
                motions.Add(UiKit.Appear(rect, group, theme, theme.staggerDelay * (2 + index++)));
            }
            UiKit.Select(hasSave ? resume : play);
        }

        void Update()
        {
            if (leaving) return;
            if (back.WasPressedThisFrame())
            {
                if (optionsScreen.IsOpen) optionsScreen.Close();
                else if (confirm.IsOpen) confirm.Cancel();
            }
            if (!optionsScreen.gameObject.activeSelf && !confirm.gameObject.activeSelf && menu.Group.interactable && UiKit.SelectionLost(menu.Root))
            {
                UiKit.Select(hasSave ? resume : play);
            }
        }

        void SetMenuInteractable(bool value)
        {
            menu.Group.interactable = value;
        }

        void OnPlay()
        {
            if (leaving) return;
            if (!hasSave)
            {
                StartNewGame();
                return;
            }
            SetMenuInteractable(false);
            confirm.Open("Écraser la partie ?\nUne copie de secours est gardée.", "Écraser", StartNewGame, () =>
            {
                SetMenuInteractable(true);
                UiKit.Select(play);
            });
        }

        void StartNewGame()
        {
            if (leaving) return;
            leaving = true;
            SetMenuInteractable(false);
            ScreenFader.LoadScene(SaveSystem.NewGame, Transfer);
        }

        void OnContinue()
        {
            if (leaving || !hasSave) return;
            leaving = true;
            SetMenuInteractable(false);
            ScreenFader.LoadScene(SaveSystem.Continue, Transfer);
        }

        void OnOptions()
        {
            if (leaving) return;
            SetMenuInteractable(false);
            optionsScreen.Open(() =>
            {
                SetMenuInteractable(true);
                UiKit.Select(options);
            });
        }

        void OnQuit()
        {
            if (leaving) return;
            leaving = true;
            SetMenuInteractable(false);
            ShowSubtitle(GoodbyeLine);
            if (backdrop != null) backdrop.SetWorried(true);
            motions.Add(LMotion.Create(0f, 1f, theme.quitDelay)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .WithOnComplete(ScreenFader.Quit)
                .RunWithoutBinding());
        }

        void SetWorried(bool value)
        {
            if (leaving) return;
            if (backdrop != null) backdrop.SetWorried(value);
            if (value) ShowSubtitle(WorriedLine);
            else HideSubtitle();
        }

        void ShowSubtitle(string line)
        {
            subtitleText.text = line;
            FadeSubtitle(1f);
        }

        void HideSubtitle()
        {
            FadeSubtitle(0f);
        }

        void FadeSubtitle(float target)
        {
            if (subtitleMotion.IsActive()) subtitleMotion.Cancel();
            CanvasGroup group = subtitle;
            subtitleMotion = LMotion.Create(group.alpha, target, theme.appearDuration)
                .WithEase(Ease.OutCubic)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .Bind(a => group.alpha = a);
        }

        static string Duration(double seconds)
        {
            int minutes = Mathf.FloorToInt((float)(seconds / 60d));
            if (minutes < 60) return minutes + " min";
            return (minutes / 60) + " h " + (minutes % 60).ToString("00");
        }
    }
}
