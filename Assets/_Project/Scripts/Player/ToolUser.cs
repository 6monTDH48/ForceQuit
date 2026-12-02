using System;
using ForceQuit.Core;
using ForceQuit.Gameplay;
using ForceQuit.Progression;
using Unity.Cinemachine;
using UnityEngine;

namespace ForceQuit.Player
{
    public class ToolUser : MonoBehaviour
    {
        [SerializeField] FirstPersonController controller;
        [SerializeField] ToolViewModel viewModel;
        [SerializeField] CinemachineImpulseSource impulse;
        [SerializeField] LayerMask hitMask = ~0;

        float nextSwingTime;
        float impactTime;
        bool impactPending;

        public event Action Swung;
        public event Action<HitInfo, HitResult, Collider> Impacted;
        public event Action Whiffed;

        public ToolDefinition Tool => GameSession.Current != null ? GameSession.Current.EquippedTool : null;

        void Update()
        {
            ToolDefinition tool = Tool;
            if (tool == null) return;
            bool controls = !controller.ControlsLocked && !GameCursor.UiOpen;
            PlayerInputReader input = controller.InputReader;
            if (controls && GameSession.Current != null)
            {
                if (input.NextPressed) GameSession.Current.EquipRelative(1);
                else if (input.PreviousPressed) GameSession.Current.EquipRelative(-1);
            }
            if (controls && input.AttackHeld && Time.time >= nextSwingTime)
            {
                nextSwingTime = Time.time + tool.swingInterval;
                impactTime = Time.time + Mathf.Min(tool.impactDelay, tool.swingInterval * 0.8f);
                impactPending = true;
                if (viewModel != null) viewModel.PlaySwing(tool.swingInterval, tool.impactDelay);
                Swung?.Invoke();
            }
            if (impactPending && Time.time >= impactTime)
            {
                impactPending = false;
                Impact(tool);
            }
        }

        void Impact(ToolDefinition tool)
        {
            Ray ray = controller.AimRay;
            Vector3 origin = ray.origin - ray.direction * tool.hitRadius;
            if (!Physics.SphereCast(origin, tool.hitRadius, ray.direction, out RaycastHit hit, tool.reach + tool.hitRadius, hitMask, QueryTriggerInteraction.Ignore))
            {
                Whiffed?.Invoke();
                return;
            }
            var info = new HitInfo
            {
                Point = hit.point,
                Normal = hit.normal,
                Direction = ray.direction,
                Damage = tool.damage * (GameSession.Current != null ? GameSession.Current.DamageMultiplier : 1f),
                Tool = tool,
                Source = gameObject,
            };
            IHittable target = hit.collider.GetComponentInParent<IHittable>();
            HitResult result = target != null && target.CanBeHit ? target.ReceiveHit(info) : default;
            float strength = result.Accepted ? (result.Critical ? 2.2f : 1f) * (result.Broke ? 1.5f : 1f) : 0.35f;
            if (result.Accepted) TimeControl.HitStop(tool.hitStop * (result.Critical ? 2f : 1f) * (result.Broke ? 1.6f : 1f));
            if (impulse != null) impulse.GenerateImpulseWithVelocity(ray.direction * tool.shake * strength);
            if (viewModel != null) viewModel.Recoil(result.Accepted ? strength : 0.4f);
            HitEffects.Play(hit.point, hit.normal, result);
            Impacted?.Invoke(info, result, hit.collider);
        }
    }
}
