using System;
using ForceQuit.Core;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public class OptionSlider : Slider
    {
        Image highlight;
        TMP_Text valueLabel;
        Func<float, string> format;

        public void Bind(Image rowHighlight, TMP_Text value, Func<float, string> formatter)
        {
            highlight = rowHighlight;
            valueLabel = value;
            format = formatter;
            onValueChanged.AddListener(ShowValue);
            ShowValue(this.value);
        }

        public void SetSilently(float newValue)
        {
            SetValueWithoutNotify(newValue);
            ShowValue(value);
        }

        void ShowValue(float newValue)
        {
            if (valueLabel != null) valueLabel.text = format != null ? format(newValue) : newValue.ToString("0.##");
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
            RowFocus.Show(highlight, false);
            base.OnDisable();
        }
    }
}
