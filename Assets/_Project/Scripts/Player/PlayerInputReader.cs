using UnityEngine;
using UnityEngine.InputSystem;

namespace ForceQuit.Player
{
    public class PlayerInputReader : MonoBehaviour
    {
        [SerializeField] InputActionAsset actions;

        InputActionMap playerMap;
        InputAction move;
        InputAction look;
        InputAction jump;
        InputAction sprint;
        InputAction attack;
        InputAction interact;
        InputAction previous;
        InputAction next;

        public InputActionAsset Actions => actions;
        public Vector2 Move => move.ReadValue<Vector2>();
        public Vector2 Look => look.ReadValue<Vector2>();
        public bool LookIsPointer => look.activeControl == null || look.activeControl.device is Pointer;
        public bool SprintHeld => sprint.IsPressed();
        public bool JumpPressed => jump.WasPressedThisFrame();
        public bool AttackPressed => attack.WasPressedThisFrame();
        public bool AttackHeld => attack.IsPressed();
        public bool InteractPressed => interact.WasPressedThisFrame();
        public bool PreviousPressed => previous.WasPressedThisFrame();
        public bool NextPressed => next.WasPressedThisFrame();

        void Awake()
        {
            playerMap = actions.FindActionMap("Player", true);
            move = playerMap.FindAction("Move", true);
            look = playerMap.FindAction("Look", true);
            jump = playerMap.FindAction("Jump", true);
            sprint = playerMap.FindAction("Sprint", true);
            attack = playerMap.FindAction("Attack", true);
            interact = playerMap.FindAction("Interact", true);
            previous = playerMap.FindAction("Previous", true);
            next = playerMap.FindAction("Next", true);
        }

        void OnEnable()
        {
            playerMap.Enable();
        }

        void OnDisable()
        {
            playerMap.Disable();
        }
    }
}
