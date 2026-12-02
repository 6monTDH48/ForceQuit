using UnityEngine;

namespace ForceQuit.Player
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Réglages du joueur", fileName = "PlayerTuning")]
    public class PlayerTuning : ScriptableObject
    {
        [Header("Déplacement")]
        [Min(0f)] public float walkSpeed = 4.2f;
        [Min(0f)] public float sprintSpeed = 6.6f;
        [Min(0f)] public float groundAcceleration = 40f;
        [Min(0f)] public float groundDeceleration = 34f;
        [Min(0f)] public float airAcceleration = 10f;
        public float gravity = -24f;
        [Min(0f)] public float jumpHeight = 1f;
        [Min(0f)] public float coyoteTime = 0.12f;
        [Min(0f)] public float jumpBuffer = 0.12f;
        [Min(0f)] public float maxFallSpeed = 40f;

        [Header("Regard")]
        [Min(0f)] public float mouseSensitivity = 0.08f;
        [Min(0f)] public float gamepadLookSpeed = 170f;
        [Range(10f, 89f)] public float pitchLimit = 85f;

        [Header("Interaction")]
        [Min(0.5f)] public float interactReach = 2.8f;
        [Min(0f)] public float interactRadius = 0.2f;

        [Header("Caméra")]
        [Min(0.5f)] public float eyeHeight = 1.62f;
        [Range(40f, 100f)] public float baseFieldOfView = 62f;
        [Min(0f)] public float sprintFieldOfViewBonus = 5f;
        [Min(0.1f)] public float fieldOfViewSharpness = 8f;

        [Header("Balancement de la tête")]
        [Min(0f)] public float stepsPerSecond = 1.9f;
        [Min(1f)] public float sprintStepScale = 1.3f;
        [Min(0f)] public float bobVertical = 0.035f;
        [Min(0f)] public float bobLateral = 0.022f;
        [Min(0f)] public float bobRoll = 0.5f;

        [Header("Frappe")]
        [Min(0f)] public float hitKickMax = 0.22f;

        [Header("Réception de saut")]
        [Min(0f)] public float landingDipPerSpeed = 0.012f;
        [Min(0f)] public float landingDipMax = 0.14f;
        [Min(1f)] public float landingSpring = 80f;
        [Min(0f)] public float landingDamping = 13f;
    }
}
