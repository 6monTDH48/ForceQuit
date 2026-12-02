using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using ForceQuit.Core;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace ForceQuit.Save
{
    public enum SaveLoadSource
    {
        None,
        Main,
        Backup,
    }

    public static class SaveSystem
    {
        static readonly List<ISaveParticipant> participants = new List<ISaveParticipant>();

        static SaveConfig config;
        static SavePaths paths;
        static Runner runner;
        static bool pendingLoad;
        static bool pendingFresh;
        static bool dirty;
        static bool requested;
        static bool suspended;
        static bool wasPaused;
        static double playSeconds;
        static float lastSaveTime;
        static int seenWrites;

        public static event Action Saved;

        public static SaveConfig Config
        {
            get
            {
                if (config == null) Configure(null);
                return config;
            }
        }

        public static string FolderPath => Paths.Folder;
        public static string MainPath => Paths.Main;
        public static bool SessionActive => participants.Count > 0;
        public static bool Suspended => suspended;
        public static bool Dirty => dirty;
        public static double PlaySeconds => playSeconds;
        public static int SaveCount => SaveFiles.Completed;
        public static SaveLoadSource LastLoad { get; private set; }
        public static bool HasSave => TryPeek(out _);

        static SavePaths Paths
        {
            get
            {
                if (paths == null) Configure(config);
                return paths;
            }
        }

        static bool CanWrite => Application.isPlaying && SessionActive && !suspended;

        public static void Configure(SaveConfig custom)
        {
            config = custom != null ? custom : Resources.Load<SaveConfig>(SaveConfig.ResourceName);
            if (config == null) config = ScriptableObject.CreateInstance<SaveConfig>();
            string folder = Application.persistentDataPath;
            if (Application.isEditor && !string.IsNullOrEmpty(config.editorFolder)) folder = Path.Combine(folder, config.editorFolder);
            paths = new SavePaths(folder, config.fileName, config.backupCount);
        }

        public static void Register(ISaveParticipant participant)
        {
            if (participant != null && !participants.Contains(participant)) participants.Add(participant);
        }

        public static void Unregister(ISaveParticipant participant)
        {
            participants.Remove(participant);
        }

        public static void MarkDirty()
        {
            dirty = true;
        }

        public static void RequestSave()
        {
            dirty = true;
            requested = true;
        }

        public static bool TryPeek(out SaveData data)
        {
            return SaveFiles.ReadNewest(Paths, out data) >= 0;
        }

        public static bool SaveNow()
        {
            if (!Application.isPlaying || !SessionActive) return false;
            suspended = false;
            bool written = SaveFiles.WriteNow(Paths, Capture(out long sequence), sequence);
            if (written) AnnounceWrites();
            return written;
        }

        public static void NewGame()
        {
            if (!Application.isPlaying) return;
            SaveFiles.Retire(Paths);
            pendingLoad = false;
            pendingFresh = true;
            OpenScene(Config.gameScene);
        }

        public static void Continue()
        {
            if (!Application.isPlaying) return;
            pendingLoad = true;
            pendingFresh = false;
            OpenScene(Config.gameScene);
        }

        public static void QuitToMenu()
        {
            if (!Application.isPlaying) return;
            if (CanWrite) SaveNow();
            SaveFiles.Flush();
            pendingLoad = false;
            pendingFresh = false;
            OpenScene(Config.menuScene);
        }

        public static void DeleteSave()
        {
            if (!Application.isPlaying) return;
            SaveFiles.Delete(Paths);
            suspended = true;
            dirty = false;
            requested = false;
        }

        static void OpenScene(string scene)
        {
            TimeControl.Paused = false;
            GameCursor.Release();
            SceneManager.LoadScene(scene);
        }

        static string Capture(out long sequence)
        {
            var data = new SaveData
            {
                game = SaveData.GameId,
                version = SaveData.CurrentVersion,
                savedUtc = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ", CultureInfo.InvariantCulture),
                playSeconds = Math.Round(playSeconds, 2),
            };
            foreach (ISaveParticipant participant in participants) participant.Capture(data);
            dirty = false;
            requested = false;
            lastSaveTime = Time.unscaledTime;
            sequence = SaveFiles.NextSequence();
            return JsonUtility.ToJson(data, true);
        }

        static void SaveInBackground()
        {
            requested = false;
            if (!CanWrite) return;
            string json = Capture(out long sequence);
            SaveFiles.Enqueue(Paths, json, sequence);
        }

        static void AnnounceWrites()
        {
            int written = SaveFiles.Completed;
            if (written == seenWrites) return;
            seenWrites = written;
            Saved?.Invoke();
        }

        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (mode != LoadSceneMode.Single) return;
            LastLoad = SaveLoadSource.None;
            suspended = false;
            playSeconds = 0d;
            bool load = pendingLoad;
            bool fresh = pendingFresh;
            pendingLoad = false;
            pendingFresh = false;
            if (load && SessionActive) Load();
            dirty = false;
            requested = fresh && SessionActive;
            wasPaused = TimeControl.Paused;
            lastSaveTime = Time.unscaledTime;
        }

        static void Load()
        {
            int source = SaveFiles.ReadNewest(Paths, out SaveData data);
            if (source < 0) return;
            if (source > 0) SaveFiles.Quarantine(Paths);
            playSeconds = data.playSeconds;
            foreach (ISaveParticipant participant in participants.ToArray())
            {
                try
                {
                    participant.Restore(data);
                }
                catch (Exception exception)
                {
                    Debug.LogException(exception);
                }
            }
            LastLoad = source == 0 ? SaveLoadSource.Main : SaveLoadSource.Backup;
        }

        static void Tick()
        {
            bool paused = TimeControl.Paused;
            if (SessionActive && !paused) playSeconds += Time.unscaledDeltaTime;
            if (paused && !wasPaused && dirty) requested = true;
            wasPaused = paused;
            if (dirty && Time.unscaledTime - lastSaveTime >= Config.autosaveInterval) requested = true;
            AnnounceWrites();
        }

        static void LateTick()
        {
            if (requested) SaveInBackground();
        }

        static void FocusLost()
        {
            if (dirty || requested) SaveInBackground();
        }

        static void Quit()
        {
            if (CanWrite) SaveNow();
            SaveFiles.Flush();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            participants.Clear();
            config = null;
            paths = null;
            runner = null;
            pendingLoad = false;
            pendingFresh = false;
            dirty = false;
            requested = false;
            suspended = false;
            wasPaused = false;
            playSeconds = 0d;
            lastSaveTime = 0f;
            seenWrites = 0;
            LastLoad = SaveLoadSource.None;
            Saved = null;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
            if (runner != null) return;
            var go = new GameObject("SaveSystem");
            go.hideFlags = HideFlags.HideInHierarchy;
            Object.DontDestroyOnLoad(go);
            runner = go.AddComponent<Runner>();
        }

        sealed class Runner : MonoBehaviour
        {
            void Update()
            {
                Tick();
            }

            void LateUpdate()
            {
                LateTick();
            }

            void OnApplicationFocus(bool focus)
            {
                if (!focus) FocusLost();
            }

            void OnApplicationQuit()
            {
                Quit();
            }

            void OnDestroy()
            {
                SceneManager.sceneLoaded -= OnSceneLoaded;
            }
        }
    }
}
