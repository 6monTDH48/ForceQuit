using UnityEngine;

namespace ForceQuit.Progression
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Butin", fileName = "Loot")]
    public class LootDefinition : ScriptableObject
    {
        public string id;
        public string displayName;
        [Min(0)] public int valueCents = 10;
        [Min(0f)] public float weight = 0.1f;
        public Vector3 size = new Vector3(0.08f, 0.02f, 0.08f);
        public Mesh mesh;
        public Material material;
    }
}
