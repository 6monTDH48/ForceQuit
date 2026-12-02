using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class HitEffects : MonoBehaviour
    {
        [SerializeField] ParticleSystem sparks;
        [SerializeField] ParticleSystem shards;
        [SerializeField] int sparksPerHit = 16;
        [SerializeField] int sparksPerCritical = 48;
        [SerializeField] int sparksOnSurface = 5;
        [SerializeField] int shardsPerStage = 26;

        public static HitEffects Instance { get; private set; }

        void Awake()
        {
            Instance = this;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        public static void Play(Vector3 point, Vector3 normal, HitResult result)
        {
            if (Instance != null) Instance.Emit(point, normal, result);
        }

        void Emit(Vector3 point, Vector3 normal, HitResult result)
        {
            int count = !result.Accepted ? sparksOnSurface : result.Critical ? sparksPerCritical : sparksPerHit;
            Burst(sparks, point, normal, Mathf.CeilToInt(count * FlashReduction.SparkScale));
            if (result.StagesReached > 0) Burst(shards, point, normal, shardsPerStage * result.StagesReached);
        }

        static void Burst(ParticleSystem system, Vector3 point, Vector3 normal, int count)
        {
            if (system == null || count <= 0) return;
            system.transform.SetPositionAndRotation(point, Quaternion.LookRotation(normal.sqrMagnitude > 0.001f ? normal : Vector3.up));
            system.Emit(count);
        }
    }
}
