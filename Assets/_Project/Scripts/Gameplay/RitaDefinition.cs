using UnityEngine;

namespace ForceQuit.Gameplay
{
    [CreateAssetMenu(menuName = "FORCE QUIT/RITA", fileName = "Rita")]
    public class RitaDefinition : ScriptableObject
    {
        [Min(1)] public int startingIq = 14000;
        [Header("Pensée de RITA")]
        [Min(0.5f)] public float thoughtSpeed = 7f;
        [Min(1f)] public float panicSpeedMultiplier = 1.8f;
        [Min(0.5f)] public float fleeDistance = 5.5f;
        [Min(0f)] public float fleeCooldown = 1.1f;
        public Vector2 hideDuration = new Vector2(6f, 11f);
        [Min(0f)] public float minHop = 4f;
        [Min(1f)] public float maxHop = 18f;
        [Min(0f)] public float randomness = 3f;
        [Min(0f)] public float passMargin = 2.5f;
        public float travelHeight = 3.35f;
    }
}
