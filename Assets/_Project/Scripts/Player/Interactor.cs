using System;
using ForceQuit.Core;
using ForceQuit.Gameplay;
using UnityEngine;

namespace ForceQuit.Player
{
    public class Interactor : MonoBehaviour
    {
        [SerializeField] FirstPersonController controller;
        [SerializeField] LayerMask mask = ~0;

        public IInteractable Current { get; private set; }

        public event Action<IInteractable> Interacted;

        void Update()
        {
            Current = null;
            PlayerTuning tuning = controller.Tuning;
            Ray ray = controller.AimRay;
            if (Physics.SphereCast(ray, tuning.interactRadius, out RaycastHit hit, tuning.interactReach, mask, QueryTriggerInteraction.Collide))
                Current = hit.collider.GetComponentInParent<IInteractable>();
            if (Current == null || controller.ControlsLocked || GameCursor.UiOpen) return;
            if (!controller.InputReader.InteractPressed || !Current.CanInteract) return;
            Current.Interact(gameObject);
            Interacted?.Invoke(Current);
        }
    }
}
