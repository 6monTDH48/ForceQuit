using ForceQuit.Save;
using UnityEngine;
using UnityEngine.Audio;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace ForceQuit.Audio
{
    public enum AudioChannel
    {
        Master,
        Music,
        Sfx,
        Voice,
        Ambience,
    }

    public static class MixerController
    {
        static AudioConfig config;
        static Runner runner;
        static bool ducked;
        static float duck;
        static bool pending;

        public static AudioConfig Config
        {
            get
            {
                if (config == null) config = Resources.Load<AudioConfig>(AudioConfig.ResourceName);
                return config;
            }
        }

        public static AudioMixer Mixer => Config != null ? Config.mixer : null;
        public static float DuckDecibels => duck;

        public static bool Ducked
        {
            get => ducked;
            set => ducked = value;
        }

        public static AudioMixerGroup Group(AudioChannel channel)
        {
            AudioConfig c = Config;
            if (c == null) return null;
            switch (channel)
            {
                case AudioChannel.Music: return c.music;
                case AudioChannel.Sfx: return c.sfx;
                case AudioChannel.Voice: return c.voice;
                case AudioChannel.Ambience: return c.ambience;
                default: return c.mixer != null ? c.mixer.outputAudioMixerGroup : null;
            }
        }

        public static string Parameter(AudioChannel channel)
        {
            AudioConfig c = Config;
            if (c == null) return null;
            switch (channel)
            {
                case AudioChannel.Music: return c.musicParameter;
                case AudioChannel.Sfx: return c.sfxParameter;
                case AudioChannel.Voice: return c.voiceParameter;
                case AudioChannel.Ambience: return c.ambienceParameter;
                default: return c.masterParameter;
            }
        }

        public static float Volume(GameSettings settings, AudioChannel channel)
        {
            switch (channel)
            {
                case AudioChannel.Music: return settings.musicVolume;
                case AudioChannel.Sfx: return settings.sfxVolume;
                case AudioChannel.Voice: return settings.voiceVolume;
                case AudioChannel.Ambience: return settings.ambienceVolume;
                default: return settings.masterVolume;
            }
        }

        public static float ToDecibels(float linear)
        {
            float floor = Config != null ? Config.minDecibels : -80f;
            if (linear <= 0.0001f) return floor;
            return Mathf.Max(floor, 20f * Mathf.Log10(linear));
        }

        public static bool TryGetDecibels(AudioChannel channel, out float decibels)
        {
            decibels = 0f;
            AudioMixer mixer = Mixer;
            return mixer != null && mixer.GetFloat(Parameter(channel), out decibels);
        }

        public static void Apply()
        {
            pending = false;
            AudioMixer mixer = Mixer;
            if (mixer == null) return;
            GameSettings settings = SettingsService.Current;
            float floor = Config.minDecibels;
            for (var channel = AudioChannel.Master; channel <= AudioChannel.Ambience; channel++)
            {
                string parameter = Parameter(channel);
                if (string.IsNullOrEmpty(parameter)) continue;
                float decibels = ToDecibels(Volume(settings, channel));
                if (channel == AudioChannel.Master) decibels = Mathf.Max(floor, decibels + duck);
                mixer.SetFloat(parameter, decibels);
            }
        }

        static void OnSettingsChanged()
        {
            pending = true;
        }

        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            pending = true;
        }

        static void Tick(float deltaTime)
        {
            AudioConfig c = Config;
            float target = ducked && c != null ? c.pauseDuckDecibels : 0f;
            if (!Mathf.Approximately(duck, target))
            {
                duck = Mathf.MoveTowards(duck, target, (c != null ? c.duckSpeed : 30f) * deltaTime);
                pending = true;
            }
            if (pending) Apply();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            config = null;
            runner = null;
            ducked = false;
            duck = 0f;
            pending = false;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            SettingsService.Changed -= OnSettingsChanged;
            SettingsService.Changed += OnSettingsChanged;
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
            pending = true;
            if (runner != null) return;
            var go = new GameObject("MixerController");
            go.hideFlags = HideFlags.HideInHierarchy;
            Object.DontDestroyOnLoad(go);
            runner = go.AddComponent<Runner>();
        }

        sealed class Runner : MonoBehaviour
        {
            void Start()
            {
                Apply();
            }

            void Update()
            {
                Tick(Time.unscaledDeltaTime);
            }

            void OnDestroy()
            {
                SceneManager.sceneLoaded -= OnSceneLoaded;
                SettingsService.Changed -= OnSettingsChanged;
            }
        }
    }
}
