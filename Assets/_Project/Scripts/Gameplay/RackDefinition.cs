using System;
using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    [Serializable]
    public struct LootDrop
    {
        public LootDefinition loot;
        [Min(0)] public int min;
        [Min(0)] public int max;
        [Range(0f, 1f)] public float chance;
    }

    [Serializable]
    public struct RackStage
    {
        public string name;
        [Range(0f, 1f)] public float healthFraction;
        public LootDrop[] drops;
    }

    [CreateAssetMenu(menuName = "FORCE QUIT/Baie", fileName = "Rack")]
    public class RackDefinition : ScriptableObject
    {
        [Min(1f)] public float maxHealth = 60f;
        public RackStage[] stages;
        [Header("QI de RITA")]
        [Min(0)] public int iqPerHit = 2;
        [Min(0)] public int iqPerStage = 10;
        [Min(0)] public int iqCriticalBonus = 25;
        [Min(1f)] public float thoughtDamageMultiplier = 1f;
    }
}
