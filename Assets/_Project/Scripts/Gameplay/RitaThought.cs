using System;
using System.Collections.Generic;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class RitaThought : MonoBehaviour
    {
        enum State
        {
            Waiting,
            Hiding,
            Travelling,
        }

        [SerializeField] RitaDefinition definition;
        [SerializeField] Transform player;
        [SerializeField] Light glow;
        [SerializeField] Transform visual;

        readonly List<Vector3> path = new List<Vector3>();
        State state;
        Rack host;
        Rack destination;
        int pathIndex;
        float speed;
        float hideUntil;
        float fleeLockUntil;
        float baseIntensity;
        bool placed;

        public Rack Host => host;
        public bool Cornered { get; private set; }
        public bool IsTravelling => state == State.Travelling;

        public event Action<Rack> Arrived;
        public event Action<Rack> Fled;

        void Awake()
        {
            if (glow != null) baseIntensity = glow.intensity;
        }

        void OnEnable()
        {
            Rack.AnyHit += OnRackHit;
            Rack.AnyBroken += OnRackBroken;
        }

        void OnDisable()
        {
            Rack.AnyHit -= OnRackHit;
            Rack.AnyBroken -= OnRackBroken;
            if (host != null) host.HostsThought = false;
        }

        void Update()
        {
            if (state == State.Waiting) TryStart();
            else if (state == State.Travelling) Travel(Time.deltaTime);
            else UpdateHiding();
            UpdateVisual();
        }

        void TryStart()
        {
            Rack next = PickNext(true);
            if (next == null) next = Nearest();
            if (next == null) return;
            if (placed) TravelTo(next, true);
            else Enter(next);
        }

        void UpdateHiding()
        {
            if (host == null || host.IsBroken)
            {
                Flee(true);
                return;
            }
            if (Time.time < fleeLockUntil) return;
            bool threatened = player != null && Vector3.Distance(player.position, host.transform.position) < definition.fleeDistance;
            if (threatened || Time.time >= hideUntil) Flee(false);
        }

        void Flee(bool panic)
        {
            bool hostAlive = host != null && !host.IsBroken;
            Rack next = PickNext(panic);
            if (next == null && !hostAlive) next = Nearest();
            if (next == null)
            {
                Cornered = hostAlive;
                hideUntil = Time.time + definition.hideDuration.y;
                fleeLockUntil = Time.time + definition.fleeCooldown;
                if (!hostAlive)
                {
                    ReleaseHost();
                    state = State.Waiting;
                }
                return;
            }
            Cornered = false;
            Rack previous = host;
            ReleaseHost();
            TravelTo(next, panic);
            Fled?.Invoke(previous);
        }

        void ReleaseHost()
        {
            if (host != null) host.HostsThought = false;
            host = null;
        }

        void TravelTo(Rack target, bool panic)
        {
            destination = target;
            BuildPath(target);
            speed = definition.thoughtSpeed * (panic ? definition.panicSpeedMultiplier : 1f);
            state = State.Travelling;
        }

        Rack PickNext(bool panic)
        {
            Vector3 from = host != null ? host.transform.position : transform.position;
            Vector3 threat = player != null ? player.position : from;
            float currentDistance = Vector3.Distance(threat, from);
            float maxHop = panic ? definition.maxHop * 2f : definition.maxHop;
            Rack best = null;
            float bestScore = float.NegativeInfinity;
            foreach (Rack rack in Rack.All)
            {
                if (rack == host || rack.IsBroken) continue;
                float hop = Vector3.Distance(from, rack.transform.position);
                if (hop < definition.minHop || hop > maxHop) continue;
                float toThreat = Vector3.Distance(threat, rack.transform.position);
                if (!panic && toThreat < currentDistance + 0.5f) continue;
                if (!panic && player != null && DistanceToSegmentXZ(threat, from, rack.transform.position) < definition.passMargin) continue;
                float score = toThreat + UnityEngine.Random.Range(0f, definition.randomness);
                if (score > bestScore)
                {
                    bestScore = score;
                    best = rack;
                }
            }
            return best;
        }

        Rack Nearest()
        {
            Vector3 from = transform.position;
            Rack best = null;
            float bestDistance = float.PositiveInfinity;
            foreach (Rack rack in Rack.All)
            {
                if (rack == host || rack.IsBroken) continue;
                float distance = (rack.transform.position - from).sqrMagnitude;
                if (distance >= bestDistance) continue;
                bestDistance = distance;
                best = rack;
            }
            return best;
        }

        static float DistanceToSegmentXZ(Vector3 point, Vector3 start, Vector3 end)
        {
            var p = new Vector2(point.x, point.z);
            var a = new Vector2(start.x, start.z);
            Vector2 d = new Vector2(end.x, end.z) - a;
            float t = d.sqrMagnitude > 0.0001f ? Mathf.Clamp01(Vector2.Dot(p - a, d) / d.sqrMagnitude) : 0f;
            return Vector2.Distance(p, a + d * t);
        }

        void BuildPath(Rack target)
        {
            path.Clear();
            Vector3 start = transform.position;
            Vector3 end = target.ThoughtAnchor;
            path.Add(new Vector3(start.x, definition.travelHeight, start.z));
            path.Add(new Vector3(end.x, definition.travelHeight, end.z));
            path.Add(end);
            pathIndex = 0;
        }

        void Travel(float dt)
        {
            if (destination == null || destination.IsBroken)
            {
                Rack next = PickNext(true);
                if (next == null) next = Nearest();
                if (next == null)
                {
                    destination = null;
                    state = State.Waiting;
                    return;
                }
                destination = next;
                BuildPath(next);
            }
            Vector3 goal = path[pathIndex];
            transform.position = Vector3.MoveTowards(transform.position, goal, speed * dt);
            if ((transform.position - goal).sqrMagnitude > 0.0004f) return;
            pathIndex++;
            if (pathIndex >= path.Count) Enter(destination);
        }

        void Enter(Rack rack)
        {
            host = rack;
            destination = null;
            placed = true;
            host.HostsThought = true;
            transform.position = rack.ThoughtAnchor;
            state = State.Hiding;
            hideUntil = Time.time + UnityEngine.Random.Range(definition.hideDuration.x, definition.hideDuration.y);
            fleeLockUntil = Time.time + definition.fleeCooldown;
            Arrived?.Invoke(rack);
        }

        void OnRackHit(Rack rack, HitInfo hit, HitResult result)
        {
            if (rack != host || !result.Critical || rack.IsBroken) return;
            fleeLockUntil = 0f;
            Flee(true);
        }

        void OnRackBroken(Rack rack)
        {
            if (rack == host) Flee(true);
        }

        void UpdateVisual()
        {
            bool fast = state == State.Travelling && !FlashReduction.Active;
            float pulse = 0.65f + 0.35f * Mathf.Sin(Time.time * (fast ? 22f : 7f));
            if (glow != null) glow.intensity = baseIntensity * pulse * (fast ? 1.4f : 1f);
            if (visual != null) visual.localScale = Vector3.one * (0.16f + 0.06f * pulse);
        }
    }
}
