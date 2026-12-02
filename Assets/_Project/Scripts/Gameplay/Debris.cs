using System.Collections.Generic;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public static class Debris
    {
        public const int MaxSimulated = 120;
        public static int Layer = 8;

        static readonly Queue<DebrisPiece> simulated = new Queue<DebrisPiece>();

        public static void Launch(Transform part, Vector3 velocity, float settleAfter)
        {
            part.SetParent(null, true);
            part.gameObject.layer = Layer;
            if (!part.TryGetComponent(out Collider _)) part.gameObject.AddComponent<BoxCollider>();
            if (!part.TryGetComponent(out Rigidbody body)) body = part.gameObject.AddComponent<Rigidbody>();
            body.isKinematic = false;
            body.mass = 1.5f;
            body.interpolation = RigidbodyInterpolation.Interpolate;
            body.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
            body.AddForce(velocity, ForceMode.VelocityChange);
            body.AddTorque(Random.insideUnitSphere * (2f + velocity.magnitude * 2f), ForceMode.VelocityChange);
            if (!part.TryGetComponent(out DebrisPiece piece)) piece = part.gameObject.AddComponent<DebrisPiece>();
            piece.Begin(body, settleAfter);
            simulated.Enqueue(piece);
            while (simulated.Count > MaxSimulated)
            {
                DebrisPiece oldest = simulated.Dequeue();
                if (oldest != null && oldest.enabled) oldest.Settle();
            }
        }

        public static void Place(Transform part, Vector3 position, Quaternion rotation)
        {
            part.SetParent(null, true);
            part.SetPositionAndRotation(position, rotation);
            part.gameObject.layer = Layer;
            if (!part.TryGetComponent(out Collider _)) part.gameObject.AddComponent<BoxCollider>();
            if (!part.TryGetComponent(out Rigidbody body)) body = part.gameObject.AddComponent<Rigidbody>();
            body.isKinematic = true;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            simulated.Clear();
        }
    }

    public class DebrisPiece : MonoBehaviour
    {
        Rigidbody body;
        float settleAt;

        public void Begin(Rigidbody rigidbody, float settleAfter)
        {
            body = rigidbody;
            settleAt = Time.time + Mathf.Max(0.5f, settleAfter);
            enabled = true;
        }

        void Update()
        {
            if (body == null)
            {
                enabled = false;
                return;
            }
            if (Time.time >= settleAt && (body.IsSleeping() || Time.time >= settleAt + 4f)) Settle();
        }

        public void Settle()
        {
            if (body != null && !body.isKinematic)
            {
                body.linearVelocity = Vector3.zero;
                body.angularVelocity = Vector3.zero;
                body.isKinematic = true;
            }
            enabled = false;
        }
    }
}
