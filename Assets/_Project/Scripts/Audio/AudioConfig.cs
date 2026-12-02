using UnityEngine;
using UnityEngine.Audio;

namespace ForceQuit.Audio
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Audio", fileName = "AudioConfig")]
    public class AudioConfig : ScriptableObject
    {
        public const string ResourceName = "AudioConfig";

        [Header("Mixeur")]
        public AudioMixer mixer;
        public AudioMixerGroup music;
        public AudioMixerGroup sfx;
        public AudioMixerGroup voice;
        public AudioMixerGroup ambience;

        [Header("Paramètres exposés")]
        public string masterParameter = "MasterVol";
        public string musicParameter = "MusicVol";
        public string sfxParameter = "SFXVol";
        public string voiceParameter = "VoiceVol";
        public string ambienceParameter = "AmbienceVol";

        [Header("Volumes")]
        public float minDecibels = -80f;
        public float pauseDuckDecibels = -6f;
        [Min(1f)] public float duckSpeed = 30f;
    }
}
