using System;
using System.Collections.Generic;
using UnityEngine;

namespace ForceQuit.Save
{
    [Serializable]
    public class SaveData
    {
        public const string GameId = "FORCE QUIT";
        public const int CurrentVersion = 1;

        public string game;
        public int version;
        public string savedUtc;
        public double playSeconds;
        public long moneyCents;
        public long earnedCents;
        public IqState iq = new IqState();
        public ToolState tools = new ToolState();
        public List<string> upgrades = new List<string>();
        public List<BagEntry> bag = new List<BagEntry>();
        public PlayerState player = new PlayerState();
        public ZoneState zone = new ZoneState();
    }

    [Serializable]
    public class IqState
    {
        public int milestone;
        public int points;
    }

    [Serializable]
    public class ToolState
    {
        public List<string> owned = new List<string>();
        public string equipped;
    }

    [Serializable]
    public class BagEntry
    {
        public string item;
        public int count;
    }

    [Serializable]
    public class PlayerState
    {
        public bool saved;
        public Vector3 position;
        public float yaw;
        public float pitch;
    }

    [Serializable]
    public class ZoneState
    {
        public string id;
        public string layout;
        public int bayCount;
        public string bays;
    }

    public interface ISaveParticipant
    {
        void Capture(SaveData data);
        void Restore(SaveData data);
    }
}
