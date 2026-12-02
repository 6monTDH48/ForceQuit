using System;
using ForceQuit.Core;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public sealed class UiWindow
    {
        public RectTransform Root;
        public RectTransform Body;
        public CanvasGroup Group;
        public TextMeshProUGUI Title;
    }

    public static class UiKit
    {
        public static readonly Vector2 Center = new Vector2(0.5f, 0.5f);

        public static Canvas Canvas(string name, Transform parent, int sortingOrder)
        {
            Canvas canvas = UiFactory.Canvas(name, sortingOrder);
            canvas.GetComponent<CanvasScaler>().matchWidthOrHeight = 1f;
            if (parent != null) canvas.transform.SetParent(parent, false);
            return canvas;
        }

        public static RectTransform Rect(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var rect = (RectTransform)go.transform;
            rect.SetParent(parent, false);
            return rect;
        }

        public static RectTransform Place(RectTransform rect, Vector2 anchor, Vector2 pivot, Vector2 position, Vector2 size)
        {
            rect.anchorMin = anchor;
            rect.anchorMax = anchor;
            rect.pivot = pivot;
            rect.anchoredPosition = position;
            rect.sizeDelta = size;
            return rect;
        }

        public static RectTransform Stretch(RectTransform rect, float left, float right, float top, float bottom)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.pivot = Center;
            rect.offsetMin = new Vector2(left, bottom);
            rect.offsetMax = new Vector2(-right, -top);
            return rect;
        }

        public static RectTransform TopBand(RectTransform rect, float top, float height)
        {
            rect.anchorMin = new Vector2(0f, 1f);
            rect.anchorMax = new Vector2(1f, 1f);
            rect.pivot = new Vector2(0.5f, 1f);
            rect.anchoredPosition = new Vector2(0f, -top);
            rect.sizeDelta = new Vector2(0f, height);
            return rect;
        }

        public static Image Shape(string name, Transform parent, Sprite sprite, Color color, float cornerScale = 1f)
        {
            RectTransform rect = Rect(name, parent);
            var image = rect.gameObject.AddComponent<Image>();
            image.sprite = sprite;
            image.type = sprite != null && sprite.border.sqrMagnitude > 0f ? Image.Type.Sliced : Image.Type.Simple;
            image.pixelsPerUnitMultiplier = cornerScale;
            image.color = color;
            image.raycastTarget = false;
            return image;
        }

        public static Image Fill(string name, Transform parent, Color color)
        {
            RectTransform rect = Rect(name, parent);
            var image = rect.gameObject.AddComponent<Image>();
            image.color = color;
            image.raycastTarget = false;
            return image;
        }

        public static TextMeshProUGUI Text(string name, Transform parent, UiTheme theme, string text, float size, Color color, TextAlignmentOptions alignment)
        {
            RectTransform rect = Rect(name, parent);
            var label = rect.gameObject.AddComponent<TextMeshProUGUI>();
            if (theme.font != null) label.font = theme.font;
            label.fontSize = size;
            label.color = color;
            label.alignment = alignment;
            label.textWrappingMode = TextWrappingModes.NoWrap;
            label.overflowMode = TextOverflowModes.Overflow;
            label.raycastTarget = false;
            label.text = text;
            return label;
        }

        public static RectTransform Pill(string name, Transform parent, UiTheme theme, Color color, float cornerScale = 1.5f)
        {
            RectTransform rect = Rect(name, parent);
            Stretch(Shape("Fill", rect, theme.roundFill, color, cornerScale).rectTransform, 0f, 0f, 0f, 0f);
            Stretch(Shape("Ring", rect, theme.roundRing, Palette.Ink, cornerScale).rectTransform, 0f, 0f, 0f, 0f);
            return rect;
        }

        public static UiWindow Window(Transform parent, UiTheme theme, string name, string title, Vector2 size)
        {
            RectTransform root = Place(Rect(name, parent), Center, Center, Vector2.zero, size);
            CanvasGroup group = root.gameObject.AddComponent<CanvasGroup>();

            Image shadow = Shape("Shadow", root, theme.roundFill, Palette.WithAlpha(Palette.Ink, theme.shadowAlpha));
            Stretch(shadow.rectTransform, 0f, 0f, 0f, 0f);
            shadow.rectTransform.anchoredPosition = theme.shadowOffset;

            Image fill = Shape("Fill", root, theme.roundFill, Palette.Plastic);
            Stretch(fill.rectTransform, 0f, 0f, 0f, 0f);
            fill.raycastTarget = true;
            fill.gameObject.AddComponent<Mask>().showMaskGraphic = true;

            Image bar = Shape("TitleBar", fill.transform, theme.checker, Color.white);
            bar.type = Image.Type.Tiled;
            TopBand(bar.rectTransform, 0f, theme.titleBarHeight);
            TopBand(Fill("TitleLine", fill.transform, Palette.Ink).rectTransform, theme.titleBarHeight, 3f);

            TextMeshProUGUI label = Text("Title", fill.transform, theme, title, theme.titleSize, Palette.Ink, TextAlignmentOptions.Center);
            float labelWidth = label.GetPreferredValues(title).x + 40f;
            RectTransform tag = Place(Pill("TitleTag", fill.transform, theme, Palette.Tablecloth), new Vector2(0f, 1f), new Vector2(0f, 0.5f), new Vector2(18f, -theme.titleBarHeight * 0.5f), new Vector2(labelWidth, theme.titleBarHeight - 16f));
            label.rectTransform.SetParent(tag, false);
            Stretch(label.rectTransform, 0f, 0f, 0f, 2f);

            RectTransform online = Place(Pill("Online", fill.transform, theme, Palette.Tablecloth), new Vector2(1f, 1f), new Vector2(1f, 0.5f), new Vector2(-18f, -theme.titleBarHeight * 0.5f), new Vector2(178f, 40f));
            Image lamp = Shape("Lamp", online, theme.dot, Palette.Phosphor);
            Place(lamp.rectTransform, new Vector2(0f, 0.5f), Center, new Vector2(24f, 0f), new Vector2(18f, 18f));
            Image lampRing = Shape("LampRing", online, theme.dot, Palette.Ink);
            Place(lampRing.rectTransform, new Vector2(0f, 0.5f), Center, new Vector2(24f, 0f), new Vector2(24f, 24f));
            lampRing.transform.SetSiblingIndex(lamp.transform.GetSiblingIndex());
            TextMeshProUGUI onlineLabel = Text("Label", online, theme, "EN LIGNE", theme.smallSize, Palette.Ink, TextAlignmentOptions.Center);
            Stretch(onlineLabel.rectTransform, 38f, 8f, 0f, 2f);

            RectTransform body = Rect("Body", fill.transform);
            Stretch(body, theme.padding, theme.padding, theme.titleBarHeight + 3f + theme.padding * 0.75f, theme.padding * 0.75f);

            Image ring = Shape("Ring", root, theme.roundRing, Palette.Ink);
            Stretch(ring.rectTransform, 0f, 0f, 0f, 0f);

            return new UiWindow { Root = root, Body = body, Group = group, Title = label };
        }

        public static KeyButton Key(Transform parent, UiTheme theme, string name, string label, Vector2 size, bool primary, float fontSize = 0f, string detail = null)
        {
            RectTransform root = Rect(name, parent);
            root.sizeDelta = size;
            var element = root.gameObject.AddComponent<LayoutElement>();
            element.preferredWidth = size.x;
            element.preferredHeight = size.y;
            element.minHeight = size.y;

            var hit = root.gameObject.AddComponent<Image>();
            hit.color = Color.clear;

            Image shadow = Shape("Shadow", root, theme.roundFill, Palette.WithAlpha(Palette.Ink, theme.shadowAlpha));
            Stretch(shadow.rectTransform, 0f, 0f, 0f, 0f);
            shadow.rectTransform.anchoredPosition = new Vector2(theme.shadowOffset.x * 0.66f, theme.shadowOffset.y * 0.66f);
            Image skirt = Shape("Skirt", root, theme.roundFill, Palette.PlasticShade);
            Stretch(skirt.rectTransform, 0f, 0f, 0f, 0f);
            Stretch(Shape("SkirtRing", root, theme.roundRing, Palette.Ink).rectTransform, 0f, 0f, 0f, 0f);

            RectTransform cap = Rect("Cap", root);
            Stretch(cap, theme.keyInset, theme.keyInset, 3f, theme.keyDepth);
            Image capFill = Shape("Fill", cap, theme.roundFill, Palette.Plastic);
            Stretch(capFill.rectTransform, 0f, 0f, 0f, 0f);
            Image face = Shape("Face", cap, theme.roundFill, Palette.WithAlpha(Color.white, theme.faceHighlight), 1.4f);
            Stretch(face.rectTransform, 8f, 8f, 5f, 12f);
            Stretch(Shape("Ring", cap, theme.roundRing, Palette.WithAlpha(Palette.Ink, 0.9f)).rectTransform, 0f, 0f, 0f, 0f);

            float size0 = fontSize > 0f ? fontSize : theme.buttonSize;
            TextMeshProUGUI text = Text("Label", cap, theme, label, size0, Palette.Ink, TextAlignmentOptions.Center);
            TextMeshProUGUI sub = null;
            if (detail != null)
            {
                Stretch(text.rectTransform, 12f, 12f, 6f, size.y * 0.42f);
                text.alignment = TextAlignmentOptions.Bottom;
                sub = Text("Detail", cap, theme, detail, theme.smallSize, Palette.Ink, TextAlignmentOptions.Top);
                Stretch(sub.rectTransform, 12f, 12f, size.y * 0.55f, 4f);
            }
            else
            {
                Stretch(text.rectTransform, 10f, 10f, 2f, 4f);
            }

            var button = root.gameObject.AddComponent<KeyButton>();
            button.targetGraphic = hit;
            button.Configure(theme, cap, capFill, skirt, shadow, text, sub, primary);
            return button;
        }

        public static Image RowHighlight(RectTransform row, UiTheme theme)
        {
            Image highlight = Shape("Focus", row, theme.roundFill, Palette.WithAlpha(Palette.Tablecloth, 0f), 1.5f);
            Stretch(highlight.rectTransform, 0f, 0f, 0f, 0f);
            highlight.transform.SetAsFirstSibling();
            return highlight;
        }

        public static RectTransform Row(Transform parent, UiTheme theme, string name, string label, float height)
        {
            RectTransform row = Rect(name, parent);
            var element = row.gameObject.AddComponent<LayoutElement>();
            element.preferredHeight = height;
            element.minHeight = height;
            TextMeshProUGUI text = Text("Label", row, theme, label, theme.bodySize, Palette.Ink, TextAlignmentOptions.MidlineLeft);
            Place(text.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(24f, 0f), new Vector2(420f, height));
            return row;
        }

        public static OptionSlider Slider(Transform parent, UiTheme theme, string name, string label, float min, float max, Func<float, string> format, float height = 72f)
        {
            RectTransform row = Row(parent, theme, name, label, height);
            Image highlight = RowHighlight(row, theme);

            RectTransform area = Place(Rect("Slider", row), new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-150f, 0f), new Vector2(430f, 46f));
            var hit = area.gameObject.AddComponent<Image>();
            hit.color = Color.clear;

            RectTransform track = Rect("Track", area);
            track.anchorMin = new Vector2(0f, 0.5f);
            track.anchorMax = new Vector2(1f, 0.5f);
            track.sizeDelta = new Vector2(0f, 16f);
            Stretch(Shape("Fill", track, theme.roundFill, Palette.PlasticShade, 3f).rectTransform, 0f, 0f, 0f, 0f);

            RectTransform fillArea = Rect("FillArea", track);
            Stretch(fillArea, 0f, 0f, 0f, 0f);
            Image fill = Shape("Fill", fillArea, theme.roundFill, Palette.Ink, 3f);
            Stretch(fill.rectTransform, 0f, 0f, 0f, 0f);
            Stretch(Shape("Ring", track, theme.roundRing, Palette.Ink, 3f).rectTransform, 0f, 0f, 0f, 0f);

            RectTransform slide = Rect("HandleArea", area);
            Stretch(slide, 14f, 14f, 0f, 0f);
            RectTransform handle = Rect("Handle", slide);
            handle.sizeDelta = new Vector2(28f, 0f);
            Image handleSkirt = Shape("Skirt", handle, theme.roundFill, Palette.PlasticShade, 2f);
            Stretch(handleSkirt.rectTransform, 0f, 0f, 0f, 0f);
            Image handleCap = Shape("Cap", handle, theme.roundFill, Palette.Plastic, 2f);
            Stretch(handleCap.rectTransform, 3f, 3f, 2f, 7f);
            Stretch(Shape("Ring", handle, theme.roundRing, Palette.Ink, 2f).rectTransform, 0f, 0f, 0f, 0f);

            TextMeshProUGUI value = Text("Value", row, theme, "", theme.bodySize, Palette.Ink, TextAlignmentOptions.MidlineRight);
            Place(value.rectTransform, new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-24f, 0f), new Vector2(110f, height));

            var slider = area.gameObject.AddComponent<OptionSlider>();
            slider.transition = Selectable.Transition.None;
            slider.targetGraphic = handleCap;
            slider.fillRect = fill.rectTransform;
            slider.handleRect = handle;
            slider.direction = UnityEngine.UI.Slider.Direction.LeftToRight;
            slider.minValue = min;
            slider.maxValue = max;
            slider.wholeNumbers = false;
            slider.Bind(highlight, value, format);
            return slider;
        }

        public static OptionSelector Selector(Transform parent, UiTheme theme, string name, string label, float height = 72f)
        {
            RectTransform row = Row(parent, theme, name, label, height);
            Image highlight = RowHighlight(row, theme);

            RectTransform area = Place(Rect("Selector", row), new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-24f, 0f), new Vector2(556f, 52f));
            var hit = area.gameObject.AddComponent<Image>();
            hit.color = Color.clear;

            KeyButton previous = Key(area, theme, "Previous", "<", new Vector2(56f, 52f), false, 38f);
            Place((RectTransform)previous.transform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), Vector2.zero, new Vector2(56f, 52f));
            KeyButton next = Key(area, theme, "Next", ">", new Vector2(56f, 52f), false, 38f);
            Place((RectTransform)next.transform, new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), Vector2.zero, new Vector2(56f, 52f));
            foreach (KeyButton arrow in new[] { previous, next })
            {
                arrow.SelectOnHover = false;
                arrow.navigation = new Navigation { mode = Navigation.Mode.None };
            }

            RectTransform field = Place(Pill("Field", area, theme, Palette.Tablecloth, 2f), Center, Center, new Vector2(0f, 2f), new Vector2(420f, 44f));
            TextMeshProUGUI value = Text("Value", field, theme, "", theme.bodySize, Palette.Ink, TextAlignmentOptions.Center);
            Stretch(value.rectTransform, 8f, 8f, 0f, 2f);

            var selector = area.gameObject.AddComponent<OptionSelector>();
            selector.transition = Selectable.Transition.None;
            selector.targetGraphic = hit;
            selector.Bind(highlight, value, previous, next);
            return selector;
        }

        public static RectTransform PostIt(Transform parent, UiTheme theme, string text, Vector2 size, float angle)
        {
            RectTransform root = Rect("PostIt", parent);
            root.sizeDelta = size;
            root.localEulerAngles = new Vector3(0f, 0f, angle);
            Image shadow = Shape("Shadow", root, theme.roundFill, Palette.WithAlpha(Palette.Ink, theme.shadowAlpha), 4f);
            Stretch(shadow.rectTransform, 0f, 0f, 0f, 0f);
            shadow.rectTransform.anchoredPosition = theme.shadowOffset;
            Stretch(Shape("Paper", root, theme.roundFill, Palette.PostIt, 4f).rectTransform, 0f, 0f, 0f, 0f);
            Image tape = Fill("Fold", root, Palette.WithAlpha(Palette.Ink, 0.08f));
            TopBand(tape.rectTransform, 0f, 18f);
            Stretch(Shape("Ring", root, theme.roundRing, Palette.Ink, 4f).rectTransform, 0f, 0f, 0f, 0f);
            TextMeshProUGUI label = Text("Text", root, theme, text, 46f, Palette.Ink, TextAlignmentOptions.Center);
            Stretch(label.rectTransform, 16f, 16f, 18f, 8f);
            return root;
        }

        public static void Select(Selectable selectable)
        {
            EventSystem system = EventSystem.current;
            if (system == null || selectable == null || !selectable.isActiveAndEnabled || !selectable.IsInteractable()) return;
            system.SetSelectedGameObject(null);
            system.SetSelectedGameObject(selectable.gameObject);
        }

        public static bool SelectionLost(RectTransform scope)
        {
            EventSystem system = EventSystem.current;
            if (system == null) return false;
            GameObject selected = system.currentSelectedGameObject;
            if (selected == null || !selected.activeInHierarchy) return true;
            var selectable = selected.GetComponent<Selectable>();
            if (selectable == null || !selectable.IsInteractable()) return true;
            return scope != null && !selected.transform.IsChildOf(scope);
        }

        public static MotionHandle Appear(RectTransform target, CanvasGroup group, UiTheme theme, float delay = 0f)
        {
            target.localScale = Vector3.one * theme.appearFromScale;
            if (group != null) group.alpha = 0f;
            return LMotion.Create(0f, 1f, theme.appearDuration)
                .WithEase(Ease.OutBack)
                .WithDelay(delay)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .Bind(t =>
                {
                    float scale = Mathf.LerpUnclamped(theme.appearFromScale, 1f, t);
                    target.localScale = new Vector3(scale, scale, 1f);
                    if (group != null) group.alpha = Mathf.Clamp01(t * 1.6f);
                });
        }

        public static MotionHandle Disappear(RectTransform target, CanvasGroup group, UiTheme theme, Action done)
        {
            float from = target.localScale.x;
            return LMotion.Create(0f, 1f, theme.disappearDuration)
                .WithEase(Ease.InCubic)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .WithOnComplete(done)
                .Bind(t =>
                {
                    float scale = Mathf.Lerp(from, theme.appearFromScale, t);
                    target.localScale = new Vector3(scale, scale, 1f);
                    if (group != null) group.alpha = 1f - t;
                });
        }

        public static void Cancel(ref MotionHandle handle)
        {
            if (handle.IsActive()) handle.Cancel();
            handle = default;
        }

        public static string Percent(float value)
        {
            return Mathf.RoundToInt(value * 100f) + " %";
        }
    }
}
