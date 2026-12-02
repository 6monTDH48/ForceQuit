using System;
using System.Collections.Generic;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class Rack : MonoBehaviour, IHittable
    {
        [SerializeField] RackDefinition definition;
        [SerializeField] Transform front;
        [SerializeField] Transform thoughtSocket;

        readonly List<RackPart> parts = new List<RackPart>();
        readonly List<Collider> ownColliders = new List<Collider>();
        float health;
        int stage;

        public static readonly List<Rack> All = new List<Rack>();

        public static event Action<Rack, HitInfo, HitResult> AnyHit;
        public static event Action<Rack, int> AnyStageReached;
        public static event Action<Rack> AnyBroken;

        public RackDefinition Definition => definition;
        public float Health => health;
        public float Health01 => health / definition.maxHealth;
        public int Stage => stage;
        public bool IsBroken => health <= 0f;
        public bool CanBeHit => !IsBroken;
        public bool HostsThought { get; set; }
        public Vector3 FrontPoint => front != null ? front.position : transform.position + Vector3.up;
        public Vector3 FrontDirection => front != null ? front.forward : transform.forward;
        public Vector3 ThoughtAnchor => thoughtSocket != null ? thoughtSocket.position : FrontPoint + Vector3.up * 0.45f - FrontDirection * 0.15f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            All.Clear();
            AnyHit = null;
            AnyStageReached = null;
            AnyBroken = null;
        }

        void Awake()
        {
            GetComponentsInChildren(true, parts);
            GetComponents(ownColliders);
            health = definition.maxHealth;
        }

        void OnEnable()
        {
            All.Add(this);
        }

        void OnDisable()
        {
            All.Remove(this);
        }

        public HitResult ReceiveHit(HitInfo hit)
        {
            var result = new HitResult();
            if (IsBroken || hit.Tool == null) return result;
            result.Accepted = true;
            result.Critical = HostsThought;
            float damage = hit.Damage;
            if (result.Critical) damage *= hit.Tool.criticalMultiplier * definition.thoughtDamageMultiplier;
            result.DamageDealt = Mathf.Min(damage, health);
            health = Mathf.Max(0f, health - damage);
            float fraction = health / definition.maxHealth;
            int before = stage;
            while (definition.stages != null && stage < definition.stages.Length && fraction <= definition.stages[stage].healthFraction)
            {
                stage++;
                ApplyStage(stage, hit);
            }
            result.Stage = stage;
            result.StagesReached = stage - before;
            result.Broke = IsBroken;
            AnyHit?.Invoke(this, hit, result);
            if (result.Broke) AnyBroken?.Invoke(this);
            return result;
        }

        void ApplyStage(int reached, HitInfo hit)
        {
            RackStage data = definition.stages[reached - 1];
            Vector3 side = Vector3.Cross(Vector3.up, FrontDirection);
            float lateral = UnityEngine.Random.Range(0.1f, 0.25f) * (UnityEngine.Random.value < 0.5f ? -1f : 1f);
            Vector3 outward = (FrontDirection * 0.9f - Vector3.up * 0.15f + side * lateral).normalized;
            foreach (RackPart part in parts)
            {
                if (part == null || part.stage != reached) continue;
                switch (part.reaction)
                {
                    case RackPartReaction.SwapMaterial:
                        if (part.material != null && part.TryGetComponent(out Renderer swapped)) swapped.sharedMaterial = part.material;
                        break;
                    case RackPartReaction.Hide:
                        part.gameObject.SetActive(false);
                        break;
                    case RackPartReaction.Detach:
                        Debris.Launch(part.transform, outward * part.impulse * (hit.Tool != null ? hit.Tool.debrisImpulse / 3f : 1f), part.settleAfter);
                        IgnoreOwnColliders(part);
                        break;
                }
            }
            if (data.drops != null)
            {
                foreach (LootDrop drop in data.drops)
                {
                    if (drop.loot == null || UnityEngine.Random.value > drop.chance) continue;
                    int count = UnityEngine.Random.Range(drop.min, Mathf.Max(drop.min, drop.max) + 1);
                    LootSpawner.Spawn(drop.loot, FrontPoint, FrontDirection, count);
                }
            }
            AnyStageReached?.Invoke(this, reached);
        }

        void IgnoreOwnColliders(RackPart part)
        {
            if (!part.TryGetComponent(out Collider detached)) return;
            foreach (Collider own in ownColliders)
                if (own != null) Physics.IgnoreCollision(detached, own);
        }
    }
}
