using System;
using System.Collections.Generic;
using UnityEngine;

namespace ForceQuit.Save
{
    [Serializable]
    public struct QualityPreset
    {
        public string level;
        public string label;
    }

    [CreateAssetMenu(menuName = "FORCE QUIT/Options par défaut", fileName = "SettingsDefaults")]
    public class SettingsDefaults : ScriptableObject
    {
        public const string ResourceName = "SettingsDefaults";

        [Header("Fichier")]
        public string fileName = "settings.json";

        [Header("Audio")]
        [Range(0f, 1f)] public float masterVolume = 1f;
        [Range(0f, 1f)] public float musicVolume = 0.8f;
        [Range(0f, 1f)] public float sfxVolume = 1f;
        [Range(0f, 1f)] public float voiceVolume = 1f;
        [Range(0f, 1f)] public float ambienceVolume = 0.8f;

        [Header("Affichage")]
        public FullScreenMode displayMode = FullScreenMode.FullScreenWindow;
        public QualityPreset[] qualityPresets =
        {
            new QualityPreset { level = "PC Basse", label = "Basse" },
            new QualityPreset { level = "PC", label = "Haute" },
        };

        [Header("Champ de vision, en degrés horizontaux")]
        public float fieldOfView = 90f;
        public float fieldOfViewMin = 75f;
        public float fieldOfViewMax = 110f;

        [Header("Souris")]
        public float mouseSensitivity = 1f;
        [Min(0.01f)] public float mouseSensitivityMin = 0.2f;
        [Min(0.01f)] public float mouseSensitivityMax = 3f;
        public bool invertY;

        [Header("Accessibilité")]
        [Range(0f, 1f)] public float cameraShake = 1f;
        public bool reduceFlashes;
        [Range(0f, 1f)] public float reducedBloomScale = 0.5f;
        [Range(0f, 1f)] public float reducedSparkScale = 0.5f;

        public GameSettings CreateSettings()
        {
            var settings = new GameSettings
            {
                masterVolume = masterVolume,
                musicVolume = musicVolume,
                sfxVolume = sfxVolume,
                voiceVolume = voiceVolume,
                ambienceVolume = ambienceVolume,
                displayMode = displayMode,
                quality = "",
                fieldOfView = fieldOfView,
                mouseSensitivity = mouseSensitivity,
                invertY = invertY,
                cameraShake = cameraShake,
                reduceFlashes = reduceFlashes,
            };
            Clamp(settings);
            return settings;
        }

        public void QualityOptions(List<string> labels, List<int> levels)
        {
            labels.Clear();
            levels.Clear();
            string[] names = QualitySettings.names;
            if (qualityPresets != null)
            {
                foreach (QualityPreset preset in qualityPresets)
                {
                    int index = Array.IndexOf(names, preset.level);
                    if (index < 0 || levels.Contains(index)) continue;
                    labels.Add(string.IsNullOrEmpty(preset.label) ? preset.level : preset.label);
                    levels.Add(index);
                }
            }
            for (int i = 0; i < names.Length; i++)
            {
                if (levels.Contains(i)) continue;
                labels.Add(names[i]);
                levels.Add(i);
            }
        }

        public void Clamp(GameSettings settings)
        {
            settings.version = GameSettings.CurrentVersion;
            settings.masterVolume = Mathf.Clamp01(settings.masterVolume);
            settings.musicVolume = Mathf.Clamp01(settings.musicVolume);
            settings.sfxVolume = Mathf.Clamp01(settings.sfxVolume);
            settings.voiceVolume = Mathf.Clamp01(settings.voiceVolume);
            settings.ambienceVolume = Mathf.Clamp01(settings.ambienceVolume);
            if (settings.resolutionWidth <= 0 || settings.resolutionHeight <= 0)
            {
                settings.resolutionWidth = 0;
                settings.resolutionHeight = 0;
            }
            if (!Enum.IsDefined(typeof(FullScreenMode), settings.displayMode)) settings.displayMode = displayMode;
            if (settings.quality == null || (settings.quality.Length > 0 && Array.IndexOf(QualitySettings.names, settings.quality) < 0)) settings.quality = "";
            settings.fieldOfView = Mathf.Clamp(Mathf.Round(settings.fieldOfView), fieldOfViewMin, fieldOfViewMax);
            settings.mouseSensitivity = Mathf.Clamp(settings.mouseSensitivity, mouseSensitivityMin, mouseSensitivityMax);
            settings.cameraShake = Mathf.Clamp01(settings.cameraShake);
            if (settings.bindingOverrides == null) settings.bindingOverrides = "";
        }
    }
}
