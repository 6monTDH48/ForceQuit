using UnityEngine;

namespace ForceQuit.Save
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Sauvegarde", fileName = "SaveConfig")]
    public class SaveConfig : ScriptableObject
    {
        public const string ResourceName = "SaveConfig";

        [Header("Fichiers")]
        public string fileName = "save.json";
        [Range(0, 5)] public int backupCount = 2;
        public string editorFolder = "Editeur";

        [Header("Déclencheurs")]
        [Min(1f)] public float autosaveInterval = 60f;
        [Min(0.1f)] public float moveThreshold = 1f;

        [Header("Scènes")]
        public string gameScene = "Game";
        public string menuScene = "MainMenu";

        [Header("Signal")]
        [Min(0.1f)] public float signalDuration = 1f;
    }
}
