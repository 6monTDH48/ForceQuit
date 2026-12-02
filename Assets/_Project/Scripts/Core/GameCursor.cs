using UnityEngine;

namespace ForceQuit.Core
{
    public static class GameCursor
    {
        static int uiRequests;

        public static bool UiOpen => uiRequests > 0;

        public static void PushUi()
        {
            uiRequests++;
            Apply();
        }

        public static void PopUi()
        {
            uiRequests = Mathf.Max(0, uiRequests - 1);
            Apply();
        }

        public static void Release()
        {
            uiRequests = 0;
            Apply();
        }

        public static void Apply()
        {
            Cursor.lockState = UiOpen ? CursorLockMode.None : CursorLockMode.Locked;
            Cursor.visible = UiOpen;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            uiRequests = 0;
        }
    }
}
