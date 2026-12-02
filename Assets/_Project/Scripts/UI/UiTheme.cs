using TMPro;
using UnityEngine;

namespace ForceQuit.UI
{
    [CreateAssetMenu(menuName = "FORCE QUIT/Thème de l'interface", fileName = "UiTheme")]
    public class UiTheme : ScriptableObject
    {
        public const string ResourceName = "UiTheme";

        static UiTheme loaded;

        [Header("Polices")]
        public TMP_FontAsset font;
        public TMP_FontAsset legendFont;

        [Header("Sprites")]
        public Sprite roundFill;
        public Sprite roundRing;
        public Sprite checker;
        public Sprite dot;
        public Sprite logo;

        [Header("Panneaux")]
        public Vector2 shadowOffset = new Vector2(6f, -6f);
        [Range(0f, 1f)] public float shadowAlpha = 0.35f;
        [Min(32f)] public float titleBarHeight = 64f;
        [Min(8f)] public float padding = 32f;

        [Header("Touches")]
        [Min(2f)] public float keyDepth = 10f;
        [Min(0f)] public float keyInset = 5f;
        [Min(0f)] public float hoverRise = 2f;
        [Min(0f)] public float pressDepth = 4f;
        [Range(0f, 1f)] public float hoverLighten = 0.35f;
        [Range(0f, 1f)] public float faceHighlight = 0.18f;

        [Header("Textes")]
        [Min(22f)] public float bodySize = 28f;
        [Min(36f)] public float titleSize = 36f;
        [Min(22f)] public float buttonSize = 32f;
        [Min(22f)] public float smallSize = 22f;
        [Min(22f)] public float subtitleSize = 30f;

        [Header("Animations, en temps réel")]
        [Min(0.01f)] public float appearDuration = 0.18f;
        [Range(0.5f, 1f)] public float appearFromScale = 0.92f;
        [Min(0.01f)] public float disappearDuration = 0.12f;
        [Min(0.01f)] public float stateDuration = 0.08f;
        [Min(0.01f)] public float fadeDuration = 0.3f;
        [Min(0f)] public float staggerDelay = 0.05f;
        [Min(1f)] public float bootNoticeSeconds = 4f;
        [Min(0.1f)] public float quitDelay = 1.6f;

        public static UiTheme Load()
        {
            if (loaded == null) loaded = Resources.Load<UiTheme>(ResourceName);
            if (loaded == null) loaded = CreateInstance<UiTheme>();
            return loaded;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            loaded = null;
        }
    }
}
