using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public static class UiFactory
    {
        static readonly int OutlineColorId = Shader.PropertyToID("_OutlineColor");
        static readonly int OutlineWidthId = Shader.PropertyToID("_OutlineWidth");
        static readonly Dictionary<(Material, int, float), Material> outlines = new Dictionary<(Material, int, float), Material>();

        public static Canvas Canvas(string name, int sortingOrder)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = sortingOrder;
            var scaler = go.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920f, 1080f);
            scaler.matchWidthOrHeight = 0.5f;
            go.AddComponent<GraphicRaycaster>();
            return canvas;
        }

        public static RectTransform Rect(string name, Transform parent, Vector2 anchor, Vector2 pivot, Vector2 position, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var rect = (RectTransform)go.transform;
            rect.SetParent(parent, false);
            rect.anchorMin = anchor;
            rect.anchorMax = anchor;
            rect.pivot = pivot;
            rect.anchoredPosition = position;
            rect.sizeDelta = size;
            return rect;
        }

        public static TextMeshProUGUI Text(string name, Transform parent, TMP_FontAsset font, float size, Color color, TextAlignmentOptions alignment, Vector2 anchor, Vector2 pivot, Vector2 position, Vector2 box)
        {
            RectTransform rect = Rect(name, parent, anchor, pivot, position, box);
            var text = rect.gameObject.AddComponent<TextMeshProUGUI>();
            if (font != null) text.font = font;
            text.fontSize = size;
            text.color = color;
            text.alignment = alignment;
            text.textWrappingMode = TextWrappingModes.NoWrap;
            text.raycastTarget = false;
            return text;
        }

        public static Image Panel(string name, Transform parent, Color color, Vector2 anchor, Vector2 pivot, Vector2 position, Vector2 size)
        {
            RectTransform rect = Rect(name, parent, anchor, pivot, position, size);
            var image = rect.gameObject.AddComponent<Image>();
            image.color = color;
            image.raycastTarget = false;
            return image;
        }

        public static Button Button(string name, Transform parent, TMP_FontAsset font, string label, Color background, Color textColor, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var rect = (RectTransform)go.transform;
            rect.SetParent(parent, false);
            rect.sizeDelta = size;
            var image = go.AddComponent<Image>();
            image.color = background;
            var button = go.AddComponent<Button>();
            ColorBlock colors = button.colors;
            colors.highlightedColor = new Color(1.25f, 1.25f, 1.25f, 1f);
            colors.pressedColor = new Color(0.8f, 0.8f, 0.8f, 1f);
            button.colors = colors;
            var element = go.AddComponent<LayoutElement>();
            element.preferredHeight = size.y;
            element.preferredWidth = size.x;
            TextMeshProUGUI text = Text("Label", rect, font, 24f, textColor, TextAlignmentOptions.Center, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, size);
            text.text = label;
            return button;
        }

        public static void Outline(TMP_Text text, Color color, float width)
        {
            Material source = text.font != null ? text.font.material : null;
            if (source == null) return;
            Color32 packed = color;
            var key = (source, (packed.r << 24) | (packed.g << 16) | (packed.b << 8) | packed.a, width);
            if (!outlines.TryGetValue(key, out Material material) || material == null)
            {
                material = new Material(source) { name = source.name + " Outline" };
                material.SetColor(OutlineColorId, color);
                material.SetFloat(OutlineWidthId, Mathf.Clamp01(width));
                material.EnableKeyword(ShaderUtilities.Keyword_Outline);
                outlines[key] = material;
            }
            text.fontSharedMaterial = material;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetState()
        {
            outlines.Clear();
        }
    }
}
