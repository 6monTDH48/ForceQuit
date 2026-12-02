using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public struct HitInfo
    {
        public Vector3 Point;
        public Vector3 Normal;
        public Vector3 Direction;
        public float Damage;
        public ToolDefinition Tool;
        public GameObject Source;
    }

    public struct HitResult
    {
        public bool Accepted;
        public bool Critical;
        public bool Broke;
        public int Stage;
        public int StagesReached;
        public float DamageDealt;
    }

    public interface IHittable
    {
        bool CanBeHit { get; }
        HitResult ReceiveHit(HitInfo hit);
    }

    public interface IInteractable
    {
        string Prompt { get; }
        bool CanInteract { get; }
        void Interact(GameObject interactor);
    }
}
