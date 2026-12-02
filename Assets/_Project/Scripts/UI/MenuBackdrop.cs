using ForceQuit.Save;
using UnityEngine;
using UnityEngine.InputSystem;

namespace ForceQuit.UI
{
    public class MenuBackdrop : MonoBehaviour
    {
        static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");
        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");

        [SerializeField] MenuBackdropTuning tuning;
        [SerializeField] Transform cameraRig;
        [SerializeField] Renderer[] leds;
        [SerializeField] Material ledOn;
        [SerializeField] Material ledOff;
        [SerializeField] Light[] neonLights;
        [SerializeField] Renderer[] neonStrips;
        [SerializeField] Renderer[] faceParts;
        [SerializeField] Transform leftEye;
        [SerializeField] Transform rightEye;
        [SerializeField] Transform mouthLeft;
        [SerializeField] Transform mouthRight;
        [SerializeField] Light screenGlow;

        float[] ledTimers;
        bool[] ledLit;
        float[] neonBase;
        float glowBase;
        Material stripMaterial;
        Color stripEmission;
        Material faceMaterial;
        Color faceColor;
        Vector3 leftEyeBase;
        Vector3 rightEyeBase;
        Vector3 eyeScale;
        float nextBlink;
        float blinkUntil;
        float mood;
        bool worried;

        public bool Worried => worried;

        public void Setup(MenuBackdropTuning values, Transform rig, Renderer[] ledRenderers, Material on, Material off, Light[] lights, Renderer[] strips, Renderer[] face, Transform eyeLeft, Transform eyeRight, Transform cornerLeft, Transform cornerRight, Light glow)
        {
            tuning = values;
            cameraRig = rig;
            leds = ledRenderers;
            ledOn = on;
            ledOff = off;
            neonLights = lights;
            neonStrips = strips;
            faceParts = face;
            leftEye = eyeLeft;
            rightEye = eyeRight;
            mouthLeft = cornerLeft;
            mouthRight = cornerRight;
            screenGlow = glow;
        }

        public void SetWorried(bool value)
        {
            worried = value;
        }

        void Start()
        {
            ledTimers = new float[leds.Length];
            ledLit = new bool[leds.Length];
            for (int i = 0; i < leds.Length; i++)
            {
                ledLit[i] = true;
                ledTimers[i] = Random.Range(0f, tuning.ledOnSeconds.y);
            }
            neonBase = new float[neonLights.Length];
            for (int i = 0; i < neonLights.Length; i++) neonBase[i] = neonLights[i].intensity;
            if (screenGlow != null) glowBase = screenGlow.intensity;
            if (neonStrips.Length > 0 && neonStrips[0] != null)
            {
                stripMaterial = new Material(neonStrips[0].sharedMaterial) { name = "Néons du menu" };
                stripEmission = stripMaterial.GetColor(EmissionId);
                foreach (Renderer strip in neonStrips) strip.sharedMaterial = stripMaterial;
            }
            if (faceParts.Length > 0 && faceParts[0] != null)
            {
                faceMaterial = new Material(faceParts[0].sharedMaterial) { name = "Visage du menu" };
                faceColor = faceMaterial.GetColor(BaseColorId);
                foreach (Renderer part in faceParts) part.sharedMaterial = faceMaterial;
            }
            leftEyeBase = leftEye.localPosition;
            rightEyeBase = rightEye.localPosition;
            eyeScale = leftEye.localScale;
            nextBlink = Time.unscaledTime + Random.Range(tuning.blinkInterval.x, tuning.blinkInterval.y);
            mood = 1f;
            UpdateCamera(Time.unscaledTime);
        }

        void OnDestroy()
        {
            if (stripMaterial != null) Destroy(stripMaterial);
            if (faceMaterial != null) Destroy(faceMaterial);
        }

        void Update()
        {
            float time = Time.unscaledTime;
            float deltaTime = Time.unscaledDeltaTime;
            bool calm = SettingsService.Current.reduceFlashes;
            UpdateCamera(time);
            UpdateLeds(deltaTime, calm);
            UpdateNeons(time);
            UpdateFace(time, deltaTime, calm);
        }

        void UpdateCamera(float time)
        {
            if (cameraRig == null) return;
            float half = tuning.roundTripSeconds * 0.5f;
            float phase = Mathf.PingPong(time / half, 1f);
            float eased = phase * phase * (3f - 2f * phase);
            cameraRig.position = Vector3.Lerp(tuning.dollyFrom, tuning.dollyTo, eased);
            Vector3 look = tuning.lookAt + Vector3.right * (Mathf.Sin(time * Mathf.PI * 2f / tuning.roundTripSeconds) * tuning.lookSway);
            cameraRig.rotation = Quaternion.LookRotation(look - cameraRig.position, Vector3.up);
        }

        void UpdateLeds(float deltaTime, bool calm)
        {
            float slowdown = calm ? tuning.reducedFlashSlowdown : 1f;
            for (int i = 0; i < leds.Length; i++)
            {
                ledTimers[i] -= deltaTime;
                if (ledTimers[i] > 0f) continue;
                ledLit[i] = !ledLit[i];
                Vector2 range = ledLit[i] ? tuning.ledOnSeconds : tuning.ledOffSeconds;
                ledTimers[i] = Random.Range(range.x, range.y) * (ledLit[i] ? slowdown : 1f) * (calm && !ledLit[i] ? 3f : 1f);
                if (leds[i] != null) leds[i].sharedMaterial = ledLit[i] ? ledOn : ledOff;
            }
        }

        void UpdateNeons(float time)
        {
            float breath = 1f - tuning.neonBreathDepth * 0.5f * (1f + Mathf.Sin(time * Mathf.PI * 2f / tuning.neonBreathSeconds));
            for (int i = 0; i < neonLights.Length; i++)
            {
                float offset = Mathf.Sin(time * 0.7f + i * 1.3f) * tuning.neonBreathDepth * 0.15f;
                neonLights[i].intensity = neonBase[i] * (breath + offset);
            }
            if (stripMaterial != null) stripMaterial.SetColor(EmissionId, stripEmission * breath);
        }

        void UpdateFace(float time, float deltaTime, bool calm)
        {
            mood = Mathf.MoveTowards(mood, worried ? -1f : 1f, tuning.moodSpeed * deltaTime);
            float worry = Mathf.InverseLerp(1f, -1f, mood);
            Vector2 look = Vector2.zero;
            Mouse mouse = Mouse.current;
            if (mouse != null && Screen.width > 0 && Screen.height > 0)
            {
                Vector2 pointer = mouse.position.ReadValue();
                look = new Vector2(pointer.x / Screen.width * 2f - 1f, pointer.y / Screen.height * 2f - 1f);
                look = Vector2.ClampMagnitude(look, 1f);
            }
            Vector3 shift = new Vector3(look.x * tuning.eyeFollow, look.y * tuning.eyeFollow * 0.6f + worry * tuning.worriedEyeLift, 0f);
            leftEye.localPosition = leftEyeBase + shift;
            rightEye.localPosition = rightEyeBase + shift;

            if (time >= nextBlink)
            {
                blinkUntil = time + tuning.blinkSeconds;
                nextBlink = time + Random.Range(tuning.blinkInterval.x, tuning.blinkInterval.y);
            }
            float open = time < blinkUntil ? 0.08f : Mathf.Lerp(1f, tuning.worriedEyeScale, worry);
            Vector3 scale = new Vector3(eyeScale.x, eyeScale.y * open, eyeScale.z);
            leftEye.localScale = scale;
            rightEye.localScale = scale;

            float angle = Mathf.Lerp(tuning.smileAngle, tuning.worriedAngle, worry);
            mouthLeft.localRotation = Quaternion.Euler(0f, 0f, -angle);
            mouthRight.localRotation = Quaternion.Euler(0f, 0f, angle);

            float flicker = calm ? 0f : tuning.flicker * (Mathf.PerlinNoise(time * 9f, 0.3f) - 0.5f) * 2f;
            if (faceMaterial != null) faceMaterial.SetColor(BaseColorId, faceColor * (1f + flicker));
            if (screenGlow != null) screenGlow.intensity = glowBase * (1f + flicker);
        }
    }
}
