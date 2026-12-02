using System;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    [DefaultExecutionOrder(-150)]
    public class RitaBrain : MonoBehaviour
    {
        [SerializeField] RitaDefinition definition;

        public static RitaBrain Current { get; private set; }

        public RitaDefinition Definition => definition;
        public int Iq { get; private set; }

        public event Action<int, int, bool> IqChanged;

        void Awake()
        {
            Current = this;
            Iq = definition.startingIq;
        }

        void OnDestroy()
        {
            if (Current == this) Current = null;
        }

        void OnEnable()
        {
            Rack.AnyHit += OnRackHit;
            Rack.AnyStageReached += OnStageReached;
        }

        void OnDisable()
        {
            Rack.AnyHit -= OnRackHit;
            Rack.AnyStageReached -= OnStageReached;
        }

        void OnRackHit(Rack rack, HitInfo hit, HitResult result)
        {
            if (!result.Accepted) return;
            int loss = rack.Definition.iqPerHit + (result.Critical ? rack.Definition.iqCriticalBonus : 0);
            Change(-loss, result.Critical);
        }

        void OnStageReached(Rack rack, int stage)
        {
            Change(-rack.Definition.iqPerStage);
        }

        public void Change(int delta, bool critical = false)
        {
            int before = Iq;
            Iq = Mathf.Max(0, Iq + delta);
            if (Iq != before || critical) IqChanged?.Invoke(Iq, Iq - before, critical);
        }

        public void Restore(int iq)
        {
            Iq = Mathf.Max(0, iq);
            IqChanged?.Invoke(Iq, 0, false);
        }
    }
}
