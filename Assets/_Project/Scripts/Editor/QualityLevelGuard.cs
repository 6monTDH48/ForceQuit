using UnityEditor;
using UnityEngine;

namespace ForceQuit.Editor
{
    [InitializeOnLoad]
    static class QualityLevelGuard
    {
        const string Key = "ForceQuit.QualityLevelBeforePlay";

        static QualityLevelGuard()
        {
            EditorApplication.playModeStateChanged -= OnPlayModeChanged;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
        }

        static void OnPlayModeChanged(PlayModeStateChange change)
        {
            if (change == PlayModeStateChange.ExitingEditMode)
            {
                SessionState.SetInt(Key, QualitySettings.GetQualityLevel());
                return;
            }
            if (change != PlayModeStateChange.EnteredEditMode) return;
            int level = SessionState.GetInt(Key, -1);
            if (level >= 0 && level < QualitySettings.names.Length && level != QualitySettings.GetQualityLevel()) QualitySettings.SetQualityLevel(level, true);
        }
    }
}
