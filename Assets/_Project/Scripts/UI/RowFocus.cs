using System;
using ForceQuit.Core;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public static class RowFocus
    {
        public static void Show(Image highlight, bool visible)
        {
            if (highlight != null) highlight.color = Palette.WithAlpha(Palette.Tablecloth, visible ? 0.75f : 0f);
        }

        public static void SelectOnHover(Selectable selectable)
        {
            if (selectable == null || !selectable.IsInteractable()) return;
            EventSystem system = EventSystem.current;
            if (system != null && system.currentSelectedGameObject != selectable.gameObject) system.SetSelectedGameObject(selectable.gameObject);
        }
    }
}
