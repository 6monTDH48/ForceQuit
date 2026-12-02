using System;
using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class LootCollector : MonoBehaviour
    {
        [SerializeField] Transform anchor;

        float lastFullWarning = float.NegativeInfinity;

        public event Action<LootDefinition> Collected;
        public event Action BagFull;

        void Update()
        {
            GameSession session = GameSession.Current;
            if (session == null || anchor == null) return;
            float radius = session.CollectRadius;
            float radiusSquared = radius * radius;
            Vector3 origin = anchor.position;
            bool full = false;
            for (int i = LootPickup.Active.Count - 1; i >= 0; i--)
            {
                LootPickup pickup = LootPickup.Active[i];
                if (pickup == null || !pickup.Collectable) continue;
                Vector3 offset = pickup.transform.position - origin;
                offset.y *= 0.5f;
                if (offset.sqrMagnitude > radiusSquared) continue;
                if (!session.Bag.TryAdd(pickup.Loot))
                {
                    full = true;
                    continue;
                }
                pickup.BeginCollect(anchor);
                Collected?.Invoke(pickup.Loot);
            }
            if (full && Time.time - lastFullWarning > 2.5f)
            {
                lastFullWarning = Time.time;
                BagFull?.Invoke();
            }
        }
    }
}
