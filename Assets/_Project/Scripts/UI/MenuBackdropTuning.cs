using UnityEngine;

namespace ForceQuit.UI
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Décor du menu", fileName = "MenuBackdropTuning")]
    public class MenuBackdropTuning : ScriptableObject
    {
        [Header("Caméra")]
        public Vector3 dollyFrom = new Vector3(-0.3f, 1.5f, -7.2f);
        public Vector3 dollyTo = new Vector3(0.3f, 1.68f, -4.4f);
        public Vector3 lookAt = new Vector3(0f, 2.55f, 10.4f);
        [Min(1f)] public float roundTripSeconds = 30f;
        [Min(0f)] public float lookSway = 0.35f;

        [Header("Voyants")]
        public Vector2 ledOnSeconds = new Vector2(0.4f, 3.2f);
        public Vector2 ledOffSeconds = new Vector2(0.05f, 0.22f);
        [Min(1f)] public float reducedFlashSlowdown = 4f;

        [Header("Néons")]
        [Min(0.5f)] public float neonBreathSeconds = 5.5f;
        [Range(0f, 1f)] public float neonBreathDepth = 0.18f;

        [Header("Visage de RITA")]
        public Vector2 blinkInterval = new Vector2(2.5f, 6f);
        [Min(0.02f)] public float blinkSeconds = 0.14f;
        [Min(0f)] public float eyeFollow = 0.12f;
        [Range(0f, 0.5f)] public float flicker = 0.06f;
        [Min(1f)] public float moodSpeed = 6f;
        public float smileAngle = 24f;
        public float worriedAngle = -20f;
        [Range(0.1f, 1f)] public float worriedEyeScale = 0.72f;
        public float worriedEyeLift = 0.08f;
    }
}
