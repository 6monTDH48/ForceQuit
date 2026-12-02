using UnityEngine;

namespace ForceQuit.Gameplay
{
    public enum RackPartReaction
    {
        SwapMaterial,
        Hide,
        Detach,
    }

    public class RackPart : MonoBehaviour
    {
        [Min(1)] public int stage = 1;
        public RackPartReaction reaction;
        public Material material;
        [Min(0f)] public float impulse = 3f;
        [Min(0f)] public float settleAfter = 6f;
    }
}
