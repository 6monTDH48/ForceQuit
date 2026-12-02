using System.Collections.Generic;
using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class LootPickup : MonoBehaviour
    {
        enum State
        {
            Flying,
            Resting,
            Collecting,
        }

        public const int MaxFlying = 120;

        const float MinFlightTime = 0.45f;
        const float CollectDuration = 0.28f;

        public static readonly List<LootPickup> Active = new List<LootPickup>();

        static readonly Queue<LootPickup> recent = new Queue<LootPickup>();

        Rigidbody body;
        Collider ownCollider;
        State state;
        float spawnTime;
        float collectStart;
        Vector3 collectFrom;
        Vector3 startScale;
        Transform collectTarget;

        public LootDefinition Loot { get; private set; }
        public bool Collectable => state != State.Collecting && Time.time - spawnTime >= MinFlightTime;

        public void Init(LootDefinition loot)
        {
            Loot = loot;
            body = GetComponent<Rigidbody>();
            ownCollider = GetComponent<Collider>();
            spawnTime = Time.time;
            state = State.Flying;
            recent.Enqueue(this);
            while (recent.Count > MaxFlying)
            {
                LootPickup oldest = recent.Dequeue();
                if (oldest != null && oldest.state == State.Flying) oldest.Rest();
            }
        }

        void OnEnable()
        {
            Active.Add(this);
        }

        void OnDisable()
        {
            Active.Remove(this);
        }

        void Update()
        {
            if (state == State.Flying && Time.time - spawnTime > 1.5f && body != null && body.IsSleeping()) state = State.Resting;
            if (state != State.Collecting) return;
            float t = Mathf.Clamp01((Time.time - collectStart) / CollectDuration);
            float eased = t * t;
            Vector3 goal = collectTarget != null ? collectTarget.position : collectFrom;
            transform.position = Vector3.LerpUnclamped(collectFrom, goal, eased) + Vector3.up * Mathf.Sin(t * Mathf.PI) * 0.35f;
            transform.localScale = Vector3.Lerp(startScale, startScale * 0.35f, t);
            if (t >= 1f) Destroy(gameObject);
        }

        void Rest()
        {
            state = State.Resting;
            if (body == null || body.isKinematic) return;
            body.linearVelocity = Vector3.zero;
            body.angularVelocity = Vector3.zero;
            body.isKinematic = true;
        }

        public void BeginCollect(Transform target)
        {
            if (state == State.Collecting) return;
            state = State.Collecting;
            collectTarget = target;
            collectStart = Time.time;
            collectFrom = transform.position;
            startScale = transform.localScale;
            if (body != null) body.isKinematic = true;
            if (ownCollider != null) ownCollider.enabled = false;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            Active.Clear();
            recent.Clear();
        }
    }
}
