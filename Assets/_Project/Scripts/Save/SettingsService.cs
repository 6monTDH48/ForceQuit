using System;
using System.IO;
using System.Text;
using UnityEngine;
using Object = UnityEngine.Object;

namespace ForceQuit.Save
{
    public static class SettingsService
    {
        static readonly UTF8Encoding Utf8 = new UTF8Encoding(false);

        static SettingsDefaults defaults;
        static GameSettings current;
        static bool dirty;
        static int defaultQualityLevel = -1;
        static Runner runner;

        public static event Action Changed;

        public static SettingsDefaults Defaults
        {
            get
            {
                if (defaults == null) defaults = Resources.Load<SettingsDefaults>(SettingsDefaults.ResourceName);
                if (defaults == null) defaults = ScriptableObject.CreateInstance<SettingsDefaults>();
                return defaults;
            }
        }

        public static GameSettings Current
        {
            get
            {
                if (current == null) Load();
                return current;
            }
        }

        public static bool Dirty => dirty;
        public static bool LoadedFromFile { get; private set; }
        public static string FilePath => Path.Combine(SaveSystem.FolderPath, Defaults.fileName);

        public static void Load()
        {
            GameSettings settings = Defaults.CreateSettings();
            LoadedFromFile = false;
            string path = FilePath;
            try
            {
                if (File.Exists(path))
                {
                    JsonUtility.FromJsonOverwrite(File.ReadAllText(path, Utf8), settings);
                    LoadedFromFile = true;
                }
            }
            catch (Exception exception)
            {
                Debug.LogWarning("Options illisibles, valeurs par défaut : " + exception.Message);
                settings = Defaults.CreateSettings();
            }
            Defaults.Clamp(settings);
            current = settings;
            dirty = false;
        }

        public static void Change(Action<GameSettings> edit)
        {
            if (edit == null) return;
            GameSettings before = Current.Clone();
            edit(current);
            Commit(before);
        }

        public static void ResetToDefaults()
        {
            GameSettings before = Current.Clone();
            GameSettings fresh = Defaults.CreateSettings();
            fresh.bootNoticeSeen = before.bootNoticeSeen;
            current = fresh;
            Commit(before);
        }

        public static bool Save()
        {
            if (!Application.isPlaying) return false;
            string path = FilePath;
            string temp = path + ".tmp";
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                File.WriteAllText(temp, JsonUtility.ToJson(Current, true), Utf8);
                if (File.Exists(path)) File.Replace(temp, path, null);
                else File.Move(temp, path);
                dirty = false;
                return true;
            }
            catch (Exception exception)
            {
                Debug.LogWarning("Options non enregistrées : " + exception.Message);
                return false;
            }
        }

        public static void ApplyDisplay()
        {
            GameSettings settings = Current;
            int level = string.IsNullOrEmpty(settings.quality) ? defaultQualityLevel : Array.IndexOf(QualitySettings.names, settings.quality);
            if (level >= 0 && level < QualitySettings.names.Length && QualitySettings.GetQualityLevel() != level)
            {
                QualitySettings.SetQualityLevel(level, true);
            }
            if (Application.isEditor) return;
            int width = settings.resolutionWidth > 0 ? settings.resolutionWidth : Display.main.systemWidth;
            int height = settings.resolutionHeight > 0 ? settings.resolutionHeight : Display.main.systemHeight;
            FullScreenMode mode = SupportedMode(settings.displayMode);
            if (Screen.width != width || Screen.height != height || Screen.fullScreenMode != mode) Screen.SetResolution(width, height, mode);
        }

        public static FullScreenMode SupportedMode(FullScreenMode mode)
        {
            bool windows = Application.platform == RuntimePlatform.WindowsPlayer || Application.platform == RuntimePlatform.WindowsEditor;
            if (mode == FullScreenMode.ExclusiveFullScreen && !windows) return FullScreenMode.FullScreenWindow;
            if (mode == FullScreenMode.MaximizedWindow) return FullScreenMode.Windowed;
            return mode;
        }

        static void Commit(GameSettings before)
        {
            Defaults.Clamp(current);
            dirty = true;
            if (!current.SameDisplay(before)) ApplyDisplay();
            Changed?.Invoke();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            defaults = null;
            current = null;
            dirty = false;
            runner = null;
            defaultQualityLevel = -1;
            LoadedFromFile = false;
            Changed = null;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            defaultQualityLevel = QualitySettings.GetQualityLevel();
            Load();
            ApplyDisplay();
            if (runner != null) return;
            var go = new GameObject("SettingsService");
            go.hideFlags = HideFlags.HideInHierarchy;
            Object.DontDestroyOnLoad(go);
            runner = go.AddComponent<Runner>();
        }

        sealed class Runner : MonoBehaviour
        {
            void OnApplicationQuit()
            {
                if (dirty) Save();
            }
        }
    }
}
