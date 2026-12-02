using System;
using System.IO;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using UnityEngine;

namespace ForceQuit.Save
{
    public sealed class SavePaths
    {
        public readonly string Folder;
        public readonly string Main;
        public readonly string Temp;
        public readonly string Damaged;
        public readonly string[] Backups;

        public SavePaths(string folder, string fileName, int backupCount)
        {
            string stem = Path.GetFileNameWithoutExtension(fileName);
            Folder = folder;
            Main = Path.Combine(folder, fileName);
            Temp = Path.Combine(folder, stem + ".tmp");
            Damaged = Path.Combine(folder, stem + ".corrompu");
            Backups = new string[Mathf.Max(0, backupCount)];
            for (int i = 0; i < Backups.Length; i++) Backups[i] = Path.Combine(folder, stem + ".bak" + (i + 1));
        }

        public int CandidateCount => Backups.Length + 1;

        public string Candidate(int index) => index == 0 ? Main : Backups[index - 1];
    }

    static class SaveFiles
    {
        static readonly UTF8Encoding Utf8 = new UTF8Encoding(false);
        static readonly Func<SaveData, bool>[] Migrations = new Func<SaveData, bool>[0];
        static readonly object queueGate = new object();
        static readonly object fileGate = new object();

        static string queuedJson;
        static SavePaths queuedPaths;
        static long queuedSequence;
        static int queuedGeneration;
        static bool workerRunning;
        static long nextSequence;
        static long writtenSequence;
        static int generation;
        static int completed;

        public static int Completed => Volatile.Read(ref completed);

        public static long NextSequence() => Interlocked.Increment(ref nextSequence);

        public static void Enqueue(SavePaths paths, string json, long sequence)
        {
            lock (queueGate)
            {
                queuedJson = json;
                queuedPaths = paths;
                queuedSequence = sequence;
                queuedGeneration = Volatile.Read(ref generation);
                if (workerRunning) return;
                workerRunning = true;
            }
            Task.Run(Drain);
        }

        public static bool WriteNow(SavePaths paths, string json, long sequence)
        {
            lock (queueGate)
            {
                if (queuedSequence < sequence) queuedJson = null;
            }
            return Write(paths, json, sequence, Volatile.Read(ref generation));
        }

        public static void Flush()
        {
            string json;
            SavePaths paths;
            long sequence;
            int owner;
            lock (queueGate)
            {
                json = queuedJson;
                paths = queuedPaths;
                sequence = queuedSequence;
                owner = queuedGeneration;
                queuedJson = null;
            }
            if (json != null) Write(paths, json, sequence, owner);
            lock (fileGate) { }
        }

        static void Drain()
        {
            while (true)
            {
                string json;
                SavePaths paths;
                long sequence;
                int owner;
                lock (queueGate)
                {
                    if (queuedJson == null)
                    {
                        workerRunning = false;
                        return;
                    }
                    json = queuedJson;
                    paths = queuedPaths;
                    sequence = queuedSequence;
                    owner = queuedGeneration;
                    queuedJson = null;
                }
                Write(paths, json, sequence, owner);
            }
        }

        static bool Write(SavePaths paths, string json, long sequence, int owner)
        {
            lock (fileGate)
            {
                if (owner != generation || sequence <= writtenSequence) return false;
                try
                {
                    Directory.CreateDirectory(paths.Folder);
                    byte[] bytes = Utf8.GetBytes(json);
                    using (var stream = new FileStream(paths.Temp, FileMode.Create, FileAccess.Write, FileShare.None))
                    {
                        stream.Write(bytes, 0, bytes.Length);
                        stream.Flush(true);
                    }
                    if (File.Exists(paths.Main))
                    {
                        ShiftBackups(paths);
                        File.Replace(paths.Temp, paths.Main, paths.Backups.Length > 0 ? paths.Backups[0] : null);
                    }
                    else
                    {
                        File.Move(paths.Temp, paths.Main);
                    }
                    writtenSequence = sequence;
                    Interlocked.Increment(ref completed);
                    return true;
                }
                catch (Exception exception)
                {
                    Debug.LogError("Sauvegarde impossible (" + paths.Main + ") : " + exception.Message);
                    return false;
                }
            }
        }

        static void ShiftBackups(SavePaths paths)
        {
            for (int i = paths.Backups.Length - 1; i > 0; i--)
                if (File.Exists(paths.Backups[i - 1])) File.Copy(paths.Backups[i - 1], paths.Backups[i], true);
        }

        public static int ReadNewest(SavePaths paths, out SaveData data)
        {
            lock (fileGate)
            {
                for (int i = 0; i < paths.CandidateCount; i++)
                    if (TryRead(paths.Candidate(i), out data)) return i;
            }
            data = null;
            return -1;
        }

        static bool TryRead(string path, out SaveData data)
        {
            data = null;
            try
            {
                if (!File.Exists(path)) return false;
                data = JsonUtility.FromJson<SaveData>(File.ReadAllText(path, Utf8));
            }
            catch (Exception)
            {
                data = null;
                return false;
            }
            return Upgrade(data);
        }

        static bool Upgrade(SaveData data)
        {
            if (data == null || data.game != SaveData.GameId) return false;
            if (data.version < 1 || data.version > SaveData.CurrentVersion) return false;
            while (data.version < SaveData.CurrentVersion)
            {
                int step = data.version - 1;
                if (step >= Migrations.Length || !Migrations[step](data)) return false;
                data.version++;
            }
            return data.moneyCents >= 0 && data.earnedCents >= 0 && data.playSeconds >= 0d && data.iq != null && data.tools != null && data.upgrades != null && data.bag != null && data.player != null && data.zone != null;
        }

        public static void Delete(SavePaths paths)
        {
            Cancel();
            lock (fileGate)
            {
                Interlocked.Increment(ref generation);
                Remove(paths.Main);
                Remove(paths.Temp);
                Remove(paths.Damaged);
                foreach (string backup in paths.Backups) Remove(backup);
            }
        }

        public static void Retire(SavePaths paths)
        {
            Cancel();
            lock (fileGate)
            {
                Interlocked.Increment(ref generation);
                Remove(paths.Temp);
                if (!File.Exists(paths.Main)) return;
                if (paths.Backups.Length == 0)
                {
                    Remove(paths.Main);
                    return;
                }
                try
                {
                    ShiftBackups(paths);
                    Replace(paths.Main, paths.Backups[0]);
                }
                catch (Exception exception)
                {
                    Debug.LogError("Sauvegarde : ancienne partie non archivée : " + exception.Message);
                }
            }
        }

        public static void Quarantine(SavePaths paths)
        {
            lock (fileGate)
            {
                try
                {
                    if (File.Exists(paths.Main)) Replace(paths.Main, paths.Damaged);
                }
                catch (Exception exception)
                {
                    Debug.LogError("Sauvegarde : fichier abîmé non écarté : " + exception.Message);
                }
            }
        }

        static void Cancel()
        {
            lock (queueGate)
            {
                queuedJson = null;
            }
        }

        static void Replace(string from, string to)
        {
            if (File.Exists(to)) File.Delete(to);
            File.Move(from, to);
        }

        static void Remove(string path)
        {
            try
            {
                if (File.Exists(path)) File.Delete(path);
            }
            catch (Exception exception)
            {
                Debug.LogError("Sauvegarde : suppression impossible (" + path + ") : " + exception.Message);
            }
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            Cancel();
            lock (fileGate)
            {
                nextSequence = 0;
                writtenSequence = 0;
                generation = 0;
                completed = 0;
            }
        }
    }
}
