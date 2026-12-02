using System;
using ForceQuit.Core;
using ForceQuit.Save;
using UnityEngine;

namespace ForceQuit.Player
{
    [RequireComponent(typeof(CharacterController))]
    public class FirstPersonController : MonoBehaviour, ISaveParticipant
    {
        const float HalfPi = Mathf.PI * 0.5f;
        const float MaxStep = 0.1f;

        [SerializeField] PlayerTuning tuning;
        [SerializeField] PlayerInputReader input;
        [SerializeField] Transform cameraPivot;

        CharacterController body;
        Vector3 planarVelocity;
        float verticalVelocity;
        float yaw;
        float pitch;
        float lastGroundedTime = float.NegativeInfinity;
        float lastJumpPressTime = float.NegativeInfinity;
        float bobPhase;
        float bobWeight;
        float landingOffset;
        float landingVelocity;
        float currentFieldOfView;
        bool wasGrounded;
        Vector3 savedPosition;
        float saveMoveThreshold;

        public event Action Footstep;
        public event Action Jumped;
        public event Action<float> Landed;

        public PlayerTuning Tuning => tuning;
        public PlayerInputReader InputReader => input;
        public Transform CameraPivot => cameraPivot;
        public Vector3 Velocity => planarVelocity + Vector3.up * verticalVelocity;
        public float PlanarSpeed => planarVelocity.magnitude;
        public bool IsGrounded => body != null && body.isGrounded;
        public bool IsSprinting { get; private set; }
        public bool ControlsLocked { get; set; }
        public float SpeedMultiplier { get; set; } = 1f;
        public float SensitivityMultiplier { get; set; } = 1f;
        public bool InvertY { get; set; }
        public float HorizontalFieldOfView { get; set; } = 90f;
        public float FieldOfViewSetting => Camera.HorizontalToVerticalFieldOfView(HorizontalFieldOfView, (float)Screen.width / Mathf.Max(1, Screen.height));
        public float CurrentFieldOfView => currentFieldOfView;
        public float Yaw => yaw;
        public float Pitch => pitch;
        public Ray AimRay => new Ray(cameraPivot.position, cameraPivot.forward);

        void Awake()
        {
            body = GetComponent<CharacterController>();
            yaw = transform.eulerAngles.y;
            ApplySettings();
            currentFieldOfView = FieldOfViewSetting;
        }

        void OnEnable()
        {
            GameCursor.Apply();
            savedPosition = transform.position;
            saveMoveThreshold = SaveSystem.Config.moveThreshold;
            SaveSystem.Register(this);
            SettingsService.Changed += ApplySettings;
            ApplySettings();
        }

        void OnDisable()
        {
            SaveSystem.Unregister(this);
            SettingsService.Changed -= ApplySettings;
        }

        void ApplySettings()
        {
            GameSettings settings = SettingsService.Current;
            SensitivityMultiplier = settings.mouseSensitivity;
            InvertY = settings.invertY;
            HorizontalFieldOfView = settings.fieldOfView;
        }

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, MaxStep);
            bool controls = !ControlsLocked && !GameCursor.UiOpen;
            UpdateLook(controls, Mathf.Min(Time.unscaledDeltaTime, MaxStep));
            if (dt <= 0f)
            {
                UpdatePivot(0f);
                return;
            }
            UpdateMovement(controls, dt);
            UpdatePivot(dt);
            if ((transform.position - savedPosition).sqrMagnitude > saveMoveThreshold * saveMoveThreshold) SaveSystem.MarkDirty();
        }

        void UpdateLook(bool controls, float lookDt)
        {
            if (controls)
            {
                Vector2 delta = input.Look;
                float scale = (input.LookIsPointer ? tuning.mouseSensitivity : tuning.gamepadLookSpeed * lookDt) * SensitivityMultiplier;
                yaw = Mathf.Repeat(yaw + delta.x * scale, 360f);
                pitch = Mathf.Clamp(pitch - delta.y * scale * (InvertY ? -1f : 1f), -tuning.pitchLimit, tuning.pitchLimit);
            }
            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
        }

        void UpdateMovement(bool controls, float dt)
        {
            float now = Time.time;
            bool grounded = body.isGrounded;
            if (grounded)
            {
                lastGroundedTime = now;
                if (verticalVelocity < 0f) verticalVelocity = -2f;
            }

            Vector2 move = controls ? Vector2.ClampMagnitude(input.Move, 1f) : Vector2.zero;
            IsSprinting = controls && input.SprintHeld && move.y > 0.1f;
            float targetSpeed = (IsSprinting ? tuning.sprintSpeed : tuning.walkSpeed) * SpeedMultiplier;
            Vector3 wish = (transform.forward * move.y + transform.right * move.x) * targetSpeed;
            float rate = !grounded ? tuning.airAcceleration : wish.sqrMagnitude > 0.0001f ? tuning.groundAcceleration : tuning.groundDeceleration;
            planarVelocity = Vector3.MoveTowards(planarVelocity, wish, rate * SpeedMultiplier * dt);

            if (controls && input.JumpPressed) lastJumpPressTime = now;
            if (now - lastJumpPressTime <= tuning.jumpBuffer && now - lastGroundedTime <= tuning.coyoteTime)
            {
                verticalVelocity = Mathf.Sqrt(2f * tuning.jumpHeight * -tuning.gravity);
                lastJumpPressTime = float.NegativeInfinity;
                lastGroundedTime = float.NegativeInfinity;
                Jumped?.Invoke();
            }

            float previousVertical = verticalVelocity;
            verticalVelocity = Mathf.Max(verticalVelocity + tuning.gravity * dt, -tuning.maxFallSpeed);
            float verticalStep = (previousVertical + verticalVelocity) * 0.5f * dt;
            float impactSpeed = -verticalVelocity;
            CollisionFlags flags = body.Move(planarVelocity * dt + Vector3.up * verticalStep);
            if ((flags & CollisionFlags.Sides) != 0)
            {
                Vector3 actual = body.velocity;
                planarVelocity = new Vector3(actual.x, 0f, actual.z);
            }
            if ((flags & CollisionFlags.Above) != 0 && verticalVelocity > 0f) verticalVelocity = 0f;

            bool nowGrounded = body.isGrounded;
            if (nowGrounded && !wasGrounded && impactSpeed > 2.5f)
            {
                float dip = Mathf.Min(impactSpeed * tuning.landingDipPerSpeed, tuning.landingDipMax);
                landingVelocity -= dip * Mathf.Sqrt(tuning.landingSpring);
                Landed?.Invoke(impactSpeed);
            }
            wasGrounded = nowGrounded;
        }

        void UpdatePivot(float dt)
        {
            float reference = Mathf.Max(0.01f, tuning.walkSpeed * SpeedMultiplier);
            float speed01 = IsGrounded ? Mathf.Clamp01(planarVelocity.magnitude / reference) : 0f;
            bobWeight = Mathf.MoveTowards(bobWeight, speed01, dt * 5f);

            if (bobWeight > 0.01f)
            {
                float steps = tuning.stepsPerSecond * (IsSprinting ? tuning.sprintStepScale : 1f);
                float before = bobPhase;
                bobPhase += Mathf.PI * steps * dt;
                if (bobWeight > 0.4f && Mathf.Floor((before - HalfPi) / Mathf.PI) != Mathf.Floor((bobPhase - HalfPi) / Mathf.PI)) Footstep?.Invoke();
                bobPhase = Mathf.Repeat(bobPhase, Mathf.PI * 2f);
            }

            float springDt = Mathf.Min(dt, 1f / 30f);
            float springAcceleration = -tuning.landingSpring * landingOffset - tuning.landingDamping * landingVelocity;
            landingVelocity += springAcceleration * springDt;
            landingOffset += landingVelocity * springDt;

            float lateral = Mathf.Sin(bobPhase) * tuning.bobLateral * bobWeight;
            float vertical = (Mathf.Cos(2f * bobPhase) - 1f) * 0.5f * tuning.bobVertical * bobWeight;
            float roll = Mathf.Sin(bobPhase) * tuning.bobRoll * bobWeight;
            cameraPivot.localPosition = new Vector3(lateral, tuning.eyeHeight + vertical + landingOffset, 0f);
            cameraPivot.localRotation = Quaternion.Euler(pitch, 0f, roll);

            bool moving = planarVelocity.sqrMagnitude > 1f;
            float targetFieldOfView = FieldOfViewSetting + (IsSprinting && moving ? tuning.sprintFieldOfViewBonus : 0f);
            currentFieldOfView = Mathf.Lerp(currentFieldOfView, targetFieldOfView, 1f - Mathf.Exp(-tuning.fieldOfViewSharpness * dt));
        }

        public void Teleport(Vector3 position, float newYaw)
        {
            body.enabled = false;
            transform.SetPositionAndRotation(position, Quaternion.Euler(0f, newYaw, 0f));
            body.enabled = true;
            yaw = newYaw;
            planarVelocity = Vector3.zero;
            verticalVelocity = 0f;
        }

        public void SetPitch(float value)
        {
            pitch = Mathf.Clamp(value, -tuning.pitchLimit, tuning.pitchLimit);
        }

        public void Capture(SaveData data)
        {
            savedPosition = transform.position;
            data.player.saved = true;
            data.player.position = savedPosition;
            data.player.yaw = yaw;
            data.player.pitch = pitch;
        }

        public void Restore(SaveData data)
        {
            if (!data.player.saved) return;
            Teleport(data.player.position, data.player.yaw);
            SetPitch(data.player.pitch);
            savedPosition = transform.position;
        }
    }
}
