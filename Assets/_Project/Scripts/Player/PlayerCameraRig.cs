using Unity.Cinemachine;
using UnityEngine;

namespace ForceQuit.Player
{
    [DefaultExecutionOrder(-50)]
    [RequireComponent(typeof(CinemachineCamera))]
    public class PlayerCameraRig : MonoBehaviour
    {
        [SerializeField] FirstPersonController controller;

        CinemachineCamera virtualCamera;

        public FirstPersonController Controller => controller;

        void Awake()
        {
            virtualCamera = GetComponent<CinemachineCamera>();
            if (controller != null) Bind(controller);
        }

        public void Bind(FirstPersonController target)
        {
            controller = target;
            if (virtualCamera == null) virtualCamera = GetComponent<CinemachineCamera>();
            virtualCamera.Follow = target.CameraPivot;
        }

        void LateUpdate()
        {
            if (controller == null) return;
            LensSettings lens = virtualCamera.Lens;
            lens.FieldOfView = controller.CurrentFieldOfView;
            virtualCamera.Lens = lens;
        }
    }
}
