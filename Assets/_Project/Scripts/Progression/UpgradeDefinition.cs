using UnityEngine;

namespace ForceQuit.Progression
{
    public enum UpgradeKind
    {
        BagCapacity,
        CollectRadius,
        SellBonus,
        Damage,
    }

    [CreateAssetMenu(menuName = "FORCE QUIT/Amélioration", fileName = "Upgrade")]
    public class UpgradeDefinition : ScriptableObject
    {
        public string id;
        public string displayName;
        [TextArea] public string description;
        public UpgradeKind kind;
        [Min(0)] public int priceCents;
        public float value;
    }
}
