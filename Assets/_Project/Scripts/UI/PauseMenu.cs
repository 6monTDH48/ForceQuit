using ForceQuit.Audio;
using ForceQuit.Core;
using ForceQuit.Save;
using LitMotion;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public class PauseMenu : MonoBehaviour
    {
        UiTheme theme;
        Canvas canvas;
        GameObject root;
        Image dim;
        RectTransform postIt;
        UiWindow window;
        KeyButton resume;
        KeyButton options;
        KeyButton menu;
        KeyButton quit;
        OptionsScreen optionsScreen;
        GreyboxHud hud;
        InputAction toggle;
        MotionHandle dimMotion;
        MotionHandle postItMotion;
        MotionHandle windowMotion;
        MotionHandle quitMotion;
        bool open;
        bool leaving;

        public bool IsOpen => open;
        public OptionsScreen Options => optionsScreen;

        void Awake()
        {
            toggle = new InputAction("Pause", InputActionType.Button, "<Keyboard>/escape");
            toggle.AddBinding("<Gamepad>/start");
        }

        void OnEnable()
        {
            toggle.Enable();
        }

        void OnDisable()
        {
            toggle.Disable();
            if (open) ForceClose();
        }

        void OnDestroy()
        {
            toggle.Dispose();
            CancelMotions();
            UiKit.Cancel(ref quitMotion);
        }

        void Start()
        {
            theme = UiTheme.Load();
            hud = FindAnyObjectByType<GreyboxHud>();
            Build();
            root.SetActive(false);
        }

        void Build()
        {
            canvas = UiKit.Canvas("Pause", transform, 40);
            root = UiKit.Stretch(UiKit.Rect("Root", canvas.transform), 0f, 0f, 0f, 0f).gameObject;

            dim = UiKit.Fill("Dim", root.transform, Palette.WithAlpha(Palette.Ink, 0f));
            UiKit.Stretch(dim.rectTransform, 0f, 0f, 0f, 0f);
            dim.raycastTarget = true;

            postIt = UiKit.PostIt(root.transform, theme, "PAUSE CAFÉ", new Vector2(360f, 150f), 3f);
            UiKit.Place(postIt, UiKit.Center, UiKit.Center, new Vector2(-330f, 330f), new Vector2(360f, 150f));

            window = UiKit.Window(root.transform, theme, "PauseWindow", "PAUSE", new Vector2(560f, 588f));
            UiKit.Place(window.Root, UiKit.Center, UiKit.Center, new Vector2(0f, -40f), new Vector2(560f, 588f));
            var column = window.Body.gameObject.AddComponent<VerticalLayoutGroup>();
            column.spacing = 18f;
            column.childAlignment = TextAnchor.UpperCenter;
            column.childControlWidth = false;
            column.childControlHeight = false;
            column.childForceExpandWidth = false;
            column.childForceExpandHeight = false;

            var size = new Vector2(452f, 98f);
            resume = UiKit.Key(window.Body, theme, "Resume", "Reprendre", size, true, 36f);
            options = UiKit.Key(window.Body, theme, "Options", "Options", size, false, 36f);
            menu = UiKit.Key(window.Body, theme, "MainMenu", "Menu principal", size, false, 36f);
            quit = UiKit.Key(window.Body, theme, "Quit", "Quitter le jeu", size, false, 36f);
            resume.onClick.AddListener(Resume);
            options.onClick.AddListener(OpenOptions);
            menu.onClick.AddListener(ToMenu);
            quit.onClick.AddListener(QuitGame);

            optionsScreen = OptionsScreen.Create(root.transform, theme);
        }

        void Update()
        {
            if (leaving || root == null) return;
            if (toggle.WasPressedThisFrame() && !ScreenFader.Busy)
            {
                if (optionsScreen.gameObject.activeSelf) optionsScreen.Close();
                else SetOpen(!open);
            }
            if (open && !optionsScreen.gameObject.activeSelf && window.Group.interactable && UiKit.SelectionLost(window.Root)) UiKit.Select(resume);
        }

        public void Open()
        {
            SetOpen(true);
        }

        public void Resume()
        {
            SetOpen(false);
        }

        void SetOpen(bool value)
        {
            if (open == value || leaving) return;
            open = value;
            TimeControl.Paused = value;
            if (value) GameCursor.PushUi();
            else GameCursor.PopUi();
            MixerController.Ducked = value;
            if (hud != null) hud.SetVisible(!value);
            CancelMotions();
            if (value)
            {
                root.SetActive(true);
                window.Group.interactable = true;
                Animate(0.55f);
                windowMotion = UiKit.Appear(window.Root, window.Group, theme);
                postIt.localScale = Vector3.zero;
                RectTransform note = postIt;
                postItMotion = LMotion.Create(0f, 1f, theme.appearDuration * 1.6f)
                    .WithEase(Ease.OutBack)
                    .WithDelay(theme.staggerDelay)
                    .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                    .Bind(s => note.localScale = new Vector3(s, s, 1f));
                UiKit.Select(resume);
            }
            else
            {
                if (optionsScreen.gameObject.activeSelf) optionsScreen.gameObject.SetActive(false);
                window.Group.interactable = false;
                Animate(0f);
                windowMotion = UiKit.Disappear(window.Root, window.Group, theme, () =>
                {
                    windowMotion = default;
                    if (!open && root != null) root.SetActive(false);
                });
            }
        }

        void Animate(float target)
        {
            Image overlay = dim;
            dimMotion = LMotion.Create(overlay.color.a, target, theme.fadeDuration * 0.6f)
                .WithEase(Ease.OutCubic)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .Bind(a => overlay.color = Palette.WithAlpha(Palette.Ink, a));
        }

        void OpenOptions()
        {
            if (!open || leaving) return;
            window.Group.interactable = false;
            optionsScreen.Open(() =>
            {
                if (!open) return;
                window.Group.interactable = true;
                UiKit.Select(options);
            });
        }

        void ToMenu()
        {
            if (!open || leaving) return;
            leaving = true;
            window.Group.interactable = false;
            ScreenFader.LoadScene(SaveSystem.QuitToMenu);
        }

        void QuitGame()
        {
            if (!open || leaving) return;
            leaving = true;
            window.Group.interactable = false;
            SaveSystem.SaveNow();
            SettingsService.Save();
            ScreenFader.Quit();
            quitMotion = LMotion.Create(0f, 1f, theme.fadeDuration * 2f + 0.8f)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .WithOnComplete(() =>
                {
                    quitMotion = default;
                    leaving = false;
                    window.Group.interactable = true;
                })
                .RunWithoutBinding();
        }

        void ForceClose()
        {
            open = false;
            CancelMotions();
            TimeControl.Paused = false;
            GameCursor.PopUi();
            MixerController.Ducked = false;
            if (hud != null) hud.SetVisible(true);
        }

        void CancelMotions()
        {
            UiKit.Cancel(ref dimMotion);
            UiKit.Cancel(ref postItMotion);
            UiKit.Cancel(ref windowMotion);
        }
    }
}
