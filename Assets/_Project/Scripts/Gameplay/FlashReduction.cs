using ForceQuit.Save;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace ForceQuit.Gameplay
{
    public static class FlashReduction
    {
        public static bool Active => SettingsService.Current.reduceFlashes;
        public static float SparkScale => Active ? SettingsService.Defaults.reducedSparkScale : 1f;

        public static void Apply()
        {
            bool active = Active;
            float scale = SettingsService.Defaults.reducedBloomScale;
            foreach (Volume volume in Object.FindObjectsByType<Volume>())
            {
                if (volume.sharedProfile == null || !volume.sharedProfile.TryGet(out Bloom source)) continue;
                if (!active && !volume.HasInstantiatedProfile()) continue;
                if (!volume.profile.TryGet(out Bloom bloom)) continue;
                bloom.intensity.value = source.intensity.value * (active ? scale : 1f);
            }
        }

        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            Apply();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
            SettingsService.Changed -= Apply;
            SettingsService.Changed += Apply;
        }
    }
}
