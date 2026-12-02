using UnityEngine;

namespace ForceQuit.Core
{
    public static class TimeControl
    {
        static float baseScale = 1f;
        static bool paused;
        static float hitStopUntil;
        static float hitStopScale = 0.03f;
        static Runner runner;

        public static float BaseScale
        {
            get => baseScale;
            set
            {
                baseScale = Mathf.Max(0f, value);
                Apply();
            }
        }

        public static bool Paused
        {
            get => paused;
            set
            {
                paused = value;
                Apply();
            }
        }

        public static bool InHitStop => Time.unscaledTime < hitStopUntil;

        public static void HitStop(float duration, float scale = 0.03f)
        {
            if (duration <= 0f) return;
            EnsureRunner();
            hitStopUntil = Mathf.Max(hitStopUntil, Time.unscaledTime + duration);
            hitStopScale = Mathf.Clamp01(scale);
            Apply();
        }

        static void Apply()
        {
            if (paused) Time.timeScale = 0f;
            else if (InHitStop) Time.timeScale = baseScale * hitStopScale;
            else Time.timeScale = baseScale;
        }

        static void EnsureRunner()
        {
            if (runner != null) return;
            var go = new GameObject("TimeControl");
            go.hideFlags = HideFlags.HideInHierarchy;
            Object.DontDestroyOnLoad(go);
            runner = go.AddComponent<Runner>();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            baseScale = 1f;
            paused = false;
            hitStopUntil = 0f;
            runner = null;
            Time.timeScale = 1f;
        }

        sealed class Runner : MonoBehaviour
        {
            void Update()
            {
                Apply();
            }
        }
    }
}
