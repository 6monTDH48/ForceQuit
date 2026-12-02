using System;
using ForceQuit.Core;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;

namespace ForceQuit.UI
{
    public class ConfirmDialog : MonoBehaviour
    {
        UiTheme theme;
        UiWindow window;
        TextMeshProUGUI message;
        KeyButton cancel;
        KeyButton confirm;
        Action onConfirm;
        Action onCancel;
        MotionHandle motion;
        bool closing;

        public bool IsOpen => gameObject.activeSelf && !closing;

        public static ConfirmDialog Create(Transform parent, UiTheme theme, string title)
        {
            UiWindow frame = UiKit.Window(parent, theme, "Confirm", title, new Vector2(860f, 400f));
            var dialog = frame.Root.gameObject.AddComponent<ConfirmDialog>();
            dialog.Build(theme, frame);
            frame.Root.gameObject.SetActive(false);
            return dialog;
        }

        void Build(UiTheme kit, UiWindow frame)
        {
            theme = kit;
            window = frame;
            message = UiKit.Text("Message", frame.Body, theme, "", theme.bodySize, Palette.Ink, TextAlignmentOptions.Center);
            message.textWrappingMode = TextWrappingModes.Normal;
            UiKit.Stretch(message.rectTransform, 0f, 0f, 0f, 96f);
            cancel = UiKit.Key(frame.Body, theme, "Cancel", "Annuler", new Vector2(300f, 76f), false);
            UiKit.Place((RectTransform)cancel.transform, Vector2.zero, Vector2.zero, Vector2.zero, new Vector2(300f, 76f));
            confirm = UiKit.Key(frame.Body, theme, "Confirm", "Confirmer", new Vector2(300f, 76f), true);
            UiKit.Place((RectTransform)confirm.transform, new Vector2(1f, 0f), new Vector2(1f, 0f), Vector2.zero, new Vector2(300f, 76f));
            cancel.onClick.AddListener(Cancel);
            confirm.onClick.AddListener(() => Close(onConfirm));
        }

        public void Open(string text, string confirmLabel, Action yes, Action no)
        {
            onConfirm = yes;
            onCancel = no;
            closing = false;
            message.text = text;
            confirm.Label.text = confirmLabel;
            gameObject.SetActive(true);
            transform.SetAsLastSibling();
            window.Group.interactable = true;
            UiKit.Cancel(ref motion);
            motion = UiKit.Appear(window.Root, window.Group, theme);
            UiKit.Select(cancel);
        }

        public void Cancel()
        {
            Close(onCancel);
        }

        void Close(Action then)
        {
            if (!IsOpen) return;
            closing = true;
            window.Group.interactable = false;
            EventSystem system = EventSystem.current;
            if (system != null) system.SetSelectedGameObject(null);
            UiKit.Cancel(ref motion);
            motion = UiKit.Disappear(window.Root, window.Group, theme, () =>
            {
                motion = default;
                closing = false;
                onConfirm = null;
                onCancel = null;
                gameObject.SetActive(false);
                then?.Invoke();
            });
        }

        void Update()
        {
            if (IsOpen && UiKit.SelectionLost(window.Root)) UiKit.Select(cancel);
        }

        void OnDisable()
        {
            UiKit.Cancel(ref motion);
            closing = false;
            if (window != null) window.Root.localScale = Vector3.one;
        }
    }
}
