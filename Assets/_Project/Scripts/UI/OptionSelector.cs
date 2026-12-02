using System;
using ForceQuit.Core;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public class OptionSelector : Selectable, ISubmitHandler
    {
        Image highlight;
        TMP_Text valueLabel;
        string[] options = Array.Empty<string>();
        int index;
        MotionHandle punch;

        public event Action<int> Changed;

        public int Index => index;
        public int Count => options.Length;
        public string Text => index >= 0 && index < options.Length ? options[index] : "";

        public void Bind(Image rowHighlight, TMP_Text value, KeyButton previous, KeyButton next)
        {
            highlight = rowHighlight;
            valueLabel = value;
            previous.onClick.AddListener(() => StepFromPointer(-1));
            next.onClick.AddListener(() => StepFromPointer(1));
        }

        public void SetOptions(string[] values, int selected)
        {
            options = values ?? Array.Empty<string>();
            index = Mathf.Clamp(selected, 0, Mathf.Max(0, options.Length - 1));
            Show();
        }

        public void Step(int delta)
        {
            int count = options.Length;
            if (count <= 1) return;
            int next = count == 2 ? (index + delta + count) % count : Mathf.Clamp(index + delta, 0, count - 1);
            if (next == index) return;
            index = next;
            Show();
            Punch();
            Changed?.Invoke(index);
        }

        void StepFromPointer(int delta)
        {
            Step(delta);
            RowFocus.SelectOnHover(this);
        }

        void Show()
        {
            if (valueLabel != null) valueLabel.text = Text;
        }

        void Punch()
        {
            if (valueLabel == null || !Application.isPlaying) return;
            if (punch.IsActive()) punch.Cancel();
            Transform target = valueLabel.transform;
            punch = LMotion.Create(1.12f, 1f, 0.16f)
                .WithEase(Ease.OutBack)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .Bind(s => target.localScale = new Vector3(s, s, 1f));
        }

        public override void OnMove(AxisEventData eventData)
        {
            if (eventData.moveDir == MoveDirection.Left)
            {
                Step(-1);
                eventData.Use();
                return;
            }
            if (eventData.moveDir == MoveDirection.Right)
            {
                Step(1);
                eventData.Use();
                return;
            }
            base.OnMove(eventData);
        }

        public void OnSubmit(BaseEventData eventData)
        {
            Step(1);
        }

        public override void OnPointerEnter(PointerEventData eventData)
        {
            base.OnPointerEnter(eventData);
            RowFocus.SelectOnHover(this);
        }

        public override void OnSelect(BaseEventData eventData)
        {
            base.OnSelect(eventData);
            RowFocus.Show(highlight, true);
        }

        public override void OnDeselect(BaseEventData eventData)
        {
            base.OnDeselect(eventData);
            RowFocus.Show(highlight, false);
        }

        protected override void OnDisable()
        {
            if (punch.IsActive()) punch.Cancel();
            if (valueLabel != null) valueLabel.transform.localScale = Vector3.one;
            RowFocus.Show(highlight, false);
            base.OnDisable();
        }

        protected override void OnDestroy()
        {
            if (punch.IsActive()) punch.Cancel();
            base.OnDestroy();
        }
    }
}
