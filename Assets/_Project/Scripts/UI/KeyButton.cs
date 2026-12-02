using System;
using ForceQuit.Core;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public class KeyButton : Button
    {
        UiTheme theme;
        RectTransform cap;
        Image capFill;
        Image skirt;
        Image shadow;
        TMP_Text label;
        TMP_Text detail;
        bool primary;
        bool latched;
        bool configured;
        MotionHandle motion;

        public event Action Focused;
        public event Action Unfocused;

        public bool SelectOnHover { get; set; } = true;
        public TMP_Text Label => label;
        public TMP_Text Detail => detail;

        public bool Latched
        {
            get => latched;
            set
            {
                if (latched == value) return;
                latched = value;
                Refresh(false);
            }
        }

        public bool Primary
        {
            get => primary;
            set
            {
                primary = value;
                Refresh(true);
            }
        }

        public void Configure(UiTheme kit, RectTransform keyCap, Image keyCapFill, Image keySkirt, Image keyShadow, TMP_Text keyLabel, TMP_Text keyDetail, bool isPrimary)
        {
            theme = kit;
            cap = keyCap;
            capFill = keyCapFill;
            skirt = keySkirt;
            shadow = keyShadow;
            label = keyLabel;
            detail = keyDetail;
            primary = isPrimary;
            transition = Transition.None;
            configured = true;
            Refresh(true);
        }

        public void Refresh(bool instant)
        {
            if (configured) DoStateTransition(currentSelectionState, instant);
        }

        protected override void DoStateTransition(SelectionState state, bool instant)
        {
            base.DoStateTransition(state, instant);
            if (!configured || cap == null) return;
            Color capColor = primary ? Palette.PizzeriaRed : Palette.Plastic;
            Color skirtColor = Color.Lerp(capColor, Palette.Ink, primary ? 0.35f : 0.3f);
            Color textColor = primary ? Palette.Tablecloth : Palette.Ink;
            float textAlpha = 1f;
            float shadowAlpha = theme.shadowAlpha;
            float target = 0f;
            switch (state)
            {
                case SelectionState.Highlighted:
                case SelectionState.Selected:
                    target = theme.hoverRise;
                    capColor = Color.Lerp(capColor, Palette.Tablecloth, theme.hoverLighten * (primary ? 0.35f : 1f));
                    break;
                case SelectionState.Pressed:
                    target = -theme.pressDepth;
                    capColor = Color.Lerp(capColor, Palette.Tablecloth, theme.hoverLighten * 0.5f);
                    shadowAlpha *= 0.4f;
                    break;
                case SelectionState.Disabled:
                    capColor = Palette.PlasticShade;
                    skirtColor = Color.Lerp(Palette.PlasticShade, Palette.Ink, 0.3f);
                    textColor = Palette.Ink;
                    textAlpha = 0.4f;
                    break;
            }
            if (latched && state != SelectionState.Disabled)
            {
                bool focused = state == SelectionState.Highlighted || state == SelectionState.Selected;
                target = -theme.pressDepth + (focused ? theme.hoverRise : 0f);
                capColor = Palette.Tablecloth;
                textColor = Palette.PizzeriaRed;
                shadowAlpha = theme.shadowAlpha * 0.4f;
            }
            capFill.color = capColor;
            skirt.color = skirtColor;
            if (shadow != null) shadow.color = Palette.WithAlpha(Palette.Ink, shadowAlpha);
            if (label != null) label.color = Palette.WithAlpha(textColor, textAlpha);
            if (detail != null) detail.color = Palette.WithAlpha(textColor, textAlpha * 0.8f);
            if (motion.IsActive()) motion.Cancel();
            float from = cap.anchoredPosition.y;
            if (instant || !Application.isPlaying || !isActiveAndEnabled || Mathf.Approximately(from, target))
            {
                cap.anchoredPosition = new Vector2(0f, target);
                return;
            }
            RectTransform moving = cap;
            motion = LMotion.Create(from, target, theme.stateDuration)
                .WithEase(Ease.OutCubic)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .Bind(y => moving.anchoredPosition = new Vector2(0f, y));
        }

        public override void OnPointerEnter(PointerEventData eventData)
        {
            base.OnPointerEnter(eventData);
            if (!SelectOnHover || !IsInteractable()) return;
            EventSystem system = EventSystem.current;
            if (system != null && system.currentSelectedGameObject != gameObject) system.SetSelectedGameObject(gameObject);
        }

        public override void OnSelect(BaseEventData eventData)
        {
            base.OnSelect(eventData);
            Focused?.Invoke();
        }

        public override void OnDeselect(BaseEventData eventData)
        {
            base.OnDeselect(eventData);
            Unfocused?.Invoke();
        }

        protected override void OnDisable()
        {
            if (motion.IsActive()) motion.Cancel();
            base.OnDisable();
        }

        protected override void OnDestroy()
        {
            if (motion.IsActive()) motion.Cancel();
            base.OnDestroy();
        }
    }
}
