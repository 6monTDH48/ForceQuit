using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public static class LootSpawner
    {
        public static int Layer = 7;
        public static int MaxActive = 160;

        static Mesh fallbackMesh;

        public static void Spawn(LootDefinition loot, Vector3 origin, Vector3 forward, int count)
        {
            for (int i = 0; i < count; i++)
            {
                if (LootPickup.Active.Count >= MaxActive) return;
                SpawnOne(loot, origin, forward);
            }
        }

        static void SpawnOne(LootDefinition loot, Vector3 origin, Vector3 forward)
        {
            var go = new GameObject(loot.displayName);
            go.layer = Layer;
            go.transform.SetPositionAndRotation(origin + Random.insideUnitSphere * 0.18f, Random.rotation);
            go.transform.localScale = loot.size;
            go.AddComponent<MeshFilter>().sharedMesh = loot.mesh != null ? loot.mesh : FallbackMesh();
            var renderer = go.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = loot.material;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            go.AddComponent<BoxCollider>();
            var body = go.AddComponent<Rigidbody>();
            body.mass = 0.2f;
            body.interpolation = RigidbodyInterpolation.Interpolate;
            body.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
            Vector3 direction = (forward + Random.insideUnitSphere * 0.55f + Vector3.up * 0.9f).normalized;
            body.AddForce(direction * Random.Range(1.6f, 3.6f), ForceMode.VelocityChange);
            body.AddTorque(Random.insideUnitSphere * 10f, ForceMode.VelocityChange);
            go.AddComponent<LootPickup>().Init(loot);
        }

        static Mesh FallbackMesh()
        {
            if (fallbackMesh == null) fallbackMesh = Resources.GetBuiltinResource<Mesh>("Cube.fbx");
            return fallbackMesh;
        }
    }
}
