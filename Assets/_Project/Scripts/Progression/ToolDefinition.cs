using UnityEngine;

namespace ForceQuit.Progression
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Outil", fileName = "Tool")]
    public class ToolDefinition : ScriptableObject
    {
        public string id;
        public string displayName;
        [TextArea] public string description;
        [Min(0)] public int tier;
        [Min(0)] public int priceCents;
        [Header("Frappe")]
        [Min(0f)] public float damage = 10f;
        [Min(1f)] public float criticalMultiplier = 3f;
        [Min(0.05f)] public float swingInterval = 0.32f;
        [Min(0.01f)] public float impactDelay = 0.07f;
        [Min(0.5f)] public float reach = 2.3f;
        [Min(0f)] public float hitRadius = 0.22f;
        [Header("Sensations")]
        [Min(0f)] public float hitStop = 0.045f;
        [Min(0f)] public float shake = 0.35f;
        [Min(0f)] public float debrisImpulse = 3f;
        public Color accent = Color.white;
    }
}
