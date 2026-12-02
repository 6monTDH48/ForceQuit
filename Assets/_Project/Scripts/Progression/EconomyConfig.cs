using UnityEngine;

namespace ForceQuit.Progression
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Économie", fileName = "EconomyConfig")]
    public class EconomyConfig : ScriptableObject
    {
        [Min(0)] public int startingMoneyCents;
        [Min(0.1f)] public float startingBagCapacity = 6f;
        [Min(0f)] public float startingCollectRadius = 2.2f;
        [Min(0f)] public float sellMultiplier = 1f;
        public ToolDefinition startingTool;
        public ToolDefinition[] tools;
        public UpgradeDefinition[] upgrades;
        public LootDefinition[] loot;
    }
}
