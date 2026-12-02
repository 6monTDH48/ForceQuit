using System;
using UnityEngine;

namespace ForceQuit.Save
{
    [Serializable]
    public class GameSettings
    {
        public const int CurrentVersion = 1;

        public int version = CurrentVersion;
        public float masterVolume = 1f;
        public float musicVolume = 1f;
        public float sfxVolume = 1f;
        public float voiceVolume = 1f;
        public float ambienceVolume = 1f;
        public int resolutionWidth;
        public int resolutionHeight;
        public FullScreenMode displayMode = FullScreenMode.FullScreenWindow;
        public string quality = "";
        public float fieldOfView = 90f;
        public float mouseSensitivity = 1f;
        public bool invertY;
        public float cameraShake = 1f;
        public bool reduceFlashes;
        public bool bootNoticeSeen;
        public string bindingOverrides = "";

        public GameSettings Clone()
        {
            return (GameSettings)MemberwiseClone();
        }

        public bool SameDisplay(GameSettings other)
        {
            return other != null
                && resolutionWidth == other.resolutionWidth
                && resolutionHeight == other.resolutionHeight
                && displayMode == other.displayMode
                && quality == other.quality;
        }
    }
}
