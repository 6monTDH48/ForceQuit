using System;
using ForceQuit.Core;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace ForceQuit.UI
{
    public static class ScreenFader
    {
        static Canvas canvas;
        static Image curtain;
        static TextMeshProUGUI caption;
        static MotionHandle motion;
        static bool waitingScene;

        public static bool Busy => motion.IsActive() || waitingScene;
        public static float Alpha => curtain != null ? curtain.color.a : 0f;

        public static void LoadScene(Action load, string message = null)
        {
            Ensure();
            if (Busy) return;
            caption.text = message ?? "";
            waitingScene = true;
            FadeTo(1f, 0f, () =>
            {
                try
                {
                    load?.Invoke();
                }
                catch (Exception exception)
                {
                    Debug.LogException(exception);
                    waitingScene = false;
                    FadeTo(0f, 0f, null);
                }
            });
        }

        public static void Quit()
        {
            Ensure();
            if (Busy) return;
            caption.text = "";
            FadeTo(1f, 0f, () =>
            {
                Application.Quit();
                FadeTo(0f, 0.6f, null);
            });
        }

        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (!waitingScene || mode != LoadSceneMode.Single) return;
            waitingScene = false;
            FadeTo(0f, 0.06f, null);
        }

        static void FadeTo(float target, float delay, Action done)
        {
            if (motion.IsActive()) motion.Cancel();
            float from = curtain.color.a;
            curtain.raycastTarget = true;
            float duration = Mathf.Max(0.01f, UiTheme.Load().fadeDuration * Mathf.Abs(target - from));
            motion = LMotion.Create(from, target, duration)
                .WithDelay(delay)
                .WithEase(Ease.InOutSine)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .WithOnComplete(() =>
                {
                    motion = default;
                    if (curtain != null) curtain.raycastTarget = target > 0.01f;
                    done?.Invoke();
                })
                .Bind(SetAlpha);
        }

        static void SetAlpha(float alpha)
        {
            if (curtain == null) return;
            curtain.color = Palette.WithAlpha(Palette.Ink, alpha);
            caption.alpha = alpha;
        }

        static void Ensure()
        {
            if (canvas != null) return;
            UiTheme theme = UiTheme.Load();
            canvas = UiKit.Canvas("ScreenFader", null, 5000);
            Object.DontDestroyOnLoad(canvas.gameObject);
            curtain = UiKit.Fill("Curtain", canvas.transform, Palette.WithAlpha(Palette.Ink, 0f));
            UiKit.Stretch(curtain.rectTransform, 0f, 0f, 0f, 0f);
            curtain.raycastTarget = false;
            caption = UiKit.Text("Caption", canvas.transform, theme, "", theme.subtitleSize, Palette.Tablecloth, TextAlignmentOptions.BottomRight);
            UiKit.Place(caption.rectTransform, new Vector2(1f, 0f), new Vector2(1f, 0f), new Vector2(-64f, 56f), new Vector2(900f, 60f));
            caption.alpha = 0f;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            canvas = null;
            curtain = null;
            caption = null;
            motion = default;
            waitingScene = false;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
        }
    }
}
