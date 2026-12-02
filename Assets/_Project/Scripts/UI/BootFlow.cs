using ForceQuit.Core;
using ForceQuit.Save;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace ForceQuit.UI
{
    public class BootFlow : MonoBehaviour
    {
        UiTheme theme;
        InputAction skip;
        UiWindow notice;
        TextMeshProUGUI hint;
        MotionHandle appear;
        MotionHandle pulse;
        float shownAt;
        bool showing;
        bool leaving;

        public static bool NoticeShown { get; private set; }

        public bool ShowingNotice => showing && !leaving;

        void Awake()
        {
            skip = new InputAction("Passer", InputActionType.Button);
            skip.AddBinding("<Keyboard>/anyKey");
            skip.AddBinding("<Mouse>/leftButton");
            skip.AddBinding("<Gamepad>/buttonSouth");
            skip.AddBinding("<Gamepad>/start");
        }

        void OnEnable()
        {
            skip.Enable();
        }

        void OnDisable()
        {
            skip.Disable();
        }

        void OnDestroy()
        {
            skip.Dispose();
            UiKit.Cancel(ref appear);
            UiKit.Cancel(ref pulse);
        }

        void Start()
        {
            theme = UiTheme.Load();
            if (SettingsService.Current.bootNoticeSeen)
            {
                Leave();
                return;
            }
            BuildNotice();
            showing = true;
            NoticeShown = true;
            shownAt = Time.unscaledTime;
        }

        void BuildNotice()
        {
            Canvas canvas = UiKit.Canvas("Boot", transform, 10);
            notice = UiKit.Window(canvas.transform, theme, "Notice", "AVANT DE COMMENCER", new Vector2(1040f, 470f));
            TextMeshProUGUI text = UiKit.Text("Text", notice.Body, theme,
                "Une option réduit les flashs lumineux :\nOptions, onglet Accessibilité.\n\nUn casque est conseillé :\nla pensée de RITA se piste à l'oreille.",
                theme.bodySize, Palette.Ink, TextAlignmentOptions.Center);
            text.textWrappingMode = TextWrappingModes.Normal;
            UiKit.Stretch(text.rectTransform, 0f, 0f, 0f, 56f);
            hint = UiKit.Text("Hint", notice.Body, theme, "Appuyez sur une touche pour continuer", theme.smallSize, Palette.WithAlpha(Palette.Ink, 0.7f), TextAlignmentOptions.Bottom);
            UiKit.Stretch(hint.rectTransform, 0f, 0f, 0f, 0f);
            appear = UiKit.Appear(notice.Root, notice.Group, theme);
            TextMeshProUGUI line = hint;
            pulse = LMotion.Create(1f, 0.45f, 0.8f)
                .WithEase(Ease.InOutSine)
                .WithLoops(-1, LoopType.Yoyo)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .Bind(a => line.alpha = a);
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            NoticeShown = false;
        }

        void Update()
        {
            if (!showing || leaving) return;
            if (skip.WasPressedThisFrame() || Time.unscaledTime - shownAt >= theme.bootNoticeSeconds) Leave();
        }

        void Leave()
        {
            if (leaving) return;
            leaving = true;
            if (showing)
            {
                SettingsService.Change(s => s.bootNoticeSeen = true);
                SettingsService.Save();
            }
            ScreenFader.LoadScene(() => SceneManager.LoadScene(SaveSystem.Config.menuScene));
        }
    }
}
