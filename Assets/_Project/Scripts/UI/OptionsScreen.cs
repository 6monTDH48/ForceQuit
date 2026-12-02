using System;
using System.Collections.Generic;
using System.Globalization;
using ForceQuit.Save;
using LitMotion;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public class OptionsScreen : MonoBehaviour
    {
        static readonly string[] TabNames = { "Audio", "Graphismes", "Contrôles", "Accessibilité" };
        static readonly string[] YesNo = { "Non", "Oui" };
        static readonly CultureInfo French = CultureInfo.GetCultureInfo("fr-FR");

        readonly List<GameObject> pages = new List<GameObject>();
        readonly List<KeyButton> tabs = new List<KeyButton>();
        readonly List<Vector2Int> resolutionValues = new List<Vector2Int>();
        readonly List<FullScreenMode> displayValues = new List<FullScreenMode>();

        UiTheme theme;
        UiWindow window;
        OptionSlider master;
        OptionSlider music;
        OptionSlider sfx;
        OptionSlider voice;
        OptionSlider ambience;
        OptionSlider fieldOfView;
        OptionSlider sensitivity;
        OptionSlider shake;
        OptionSelector resolution;
        OptionSelector display;
        OptionSelector quality;
        readonly List<string> qualityLabels = new List<string>();
        readonly List<int> qualityLevels = new List<int>();
        OptionSelector invert;
        OptionSelector flashes;
        KeyButton reset;
        KeyButton back;
        Action closed;
        MotionHandle motion;
        bool closing;
        int page;

        public bool IsOpen => gameObject.activeSelf && !closing;
        public int Page => page;

        public static OptionsScreen Create(Transform parent, UiTheme theme)
        {
            UiWindow frame = UiKit.Window(parent, theme, "Options", "OPTIONS", new Vector2(1180f, 820f));
            var screen = frame.Root.gameObject.AddComponent<OptionsScreen>();
            screen.Build(theme, frame);
            frame.Root.gameObject.SetActive(false);
            return screen;
        }

        void Build(UiTheme kit, UiWindow frame)
        {
            theme = kit;
            window = frame;
            RectTransform body = frame.Body;

            RectTransform tabRow = UiKit.TopBand(UiKit.Rect("Tabs", body), 0f, 66f);
            var tabLayout = tabRow.gameObject.AddComponent<HorizontalLayoutGroup>();
            tabLayout.spacing = 14f;
            tabLayout.childAlignment = TextAnchor.MiddleLeft;
            tabLayout.childControlWidth = false;
            tabLayout.childControlHeight = false;
            tabLayout.childForceExpandWidth = false;
            tabLayout.childForceExpandHeight = false;
            for (int i = 0; i < TabNames.Length; i++)
            {
                int index = i;
                KeyButton tab = UiKit.Key(tabRow, theme, "Tab_" + TabNames[i], TabNames[i], new Vector2(256f, 62f), false, 28f);
                tab.onClick.AddListener(() => ShowPage(index));
                tabs.Add(tab);
            }

            RectTransform pageArea = UiKit.Stretch(UiKit.Rect("Pages", body), 0f, 0f, 90f, 100f);
            RectTransform audioPage = AddPage(pageArea, "Page_Audio");
            master = UiKit.Slider(audioPage, theme, "Option_General", "Volume général", 0f, 1f, UiKit.Percent);
            music = UiKit.Slider(audioPage, theme, "Option_Musique", "Musique", 0f, 1f, UiKit.Percent);
            sfx = UiKit.Slider(audioPage, theme, "Option_Effets", "Effets", 0f, 1f, UiKit.Percent);
            voice = UiKit.Slider(audioPage, theme, "Option_Voix", "Voix", 0f, 1f, UiKit.Percent);
            ambience = UiKit.Slider(audioPage, theme, "Option_Ambiance", "Ambiance", 0f, 1f, UiKit.Percent);

            SettingsDefaults defaults = SettingsService.Defaults;
            RectTransform graphicsPage = AddPage(pageArea, "Page_Graphismes");
            resolution = UiKit.Selector(graphicsPage, theme, "Option_Resolution", "Résolution");
            display = UiKit.Selector(graphicsPage, theme, "Option_Affichage", "Affichage");
            quality = UiKit.Selector(graphicsPage, theme, "Option_Qualite", "Qualité");
            fieldOfView = UiKit.Slider(graphicsPage, theme, "Option_ChampDeVision", "Champ de vision", defaults.fieldOfViewMin, defaults.fieldOfViewMax, v => Mathf.RoundToInt(v) + "°");

            RectTransform controlsPage = AddPage(pageArea, "Page_Controles");
            sensitivity = UiKit.Slider(controlsPage, theme, "Option_Sensibilite", "Sensibilité de la souris", defaults.mouseSensitivityMin, defaults.mouseSensitivityMax, v => v.ToString("0.00", French));
            invert = UiKit.Selector(controlsPage, theme, "Option_Inversion", "Inverser l'axe vertical");

            RectTransform comfortPage = AddPage(pageArea, "Page_Accessibilite");
            shake = UiKit.Slider(comfortPage, theme, "Option_Secousses", "Secousses de caméra", 0f, 1f, UiKit.Percent);
            flashes = UiKit.Selector(comfortPage, theme, "Option_Flashs", "Réduire les flashs");

            master.onValueChanged.AddListener(v => SettingsService.Change(s => s.masterVolume = v));
            music.onValueChanged.AddListener(v => SettingsService.Change(s => s.musicVolume = v));
            sfx.onValueChanged.AddListener(v => SettingsService.Change(s => s.sfxVolume = v));
            voice.onValueChanged.AddListener(v => SettingsService.Change(s => s.voiceVolume = v));
            ambience.onValueChanged.AddListener(v => SettingsService.Change(s => s.ambienceVolume = v));
            fieldOfView.onValueChanged.AddListener(v => SettingsService.Change(s => s.fieldOfView = Mathf.Round(v)));
            sensitivity.onValueChanged.AddListener(v => SettingsService.Change(s => s.mouseSensitivity = v));
            shake.onValueChanged.AddListener(v => SettingsService.Change(s => s.cameraShake = v));
            resolution.Changed += i => SettingsService.Change(s =>
            {
                s.resolutionWidth = resolutionValues[i].x;
                s.resolutionHeight = resolutionValues[i].y;
            });
            display.Changed += i => SettingsService.Change(s => s.displayMode = displayValues[i]);
            quality.Changed += i =>
            {
                if (i < 0 || i >= qualityLevels.Count) return;
                string level = QualitySettings.names[qualityLevels[i]];
                SettingsService.Change(s => s.quality = level);
            };
            invert.Changed += i => SettingsService.Change(s => s.invertY = i == 1);
            flashes.Changed += i => SettingsService.Change(s => s.reduceFlashes = i == 1);

            RectTransform footer = UiKit.Rect("Footer", body);
            footer.anchorMin = Vector2.zero;
            footer.anchorMax = new Vector2(1f, 0f);
            footer.pivot = new Vector2(0.5f, 0f);
            footer.sizeDelta = new Vector2(0f, 80f);
            reset = UiKit.Key(footer, theme, "Defaults", "Valeurs par défaut", new Vector2(400f, 76f), false, 28f);
            UiKit.Place((RectTransform)reset.transform, Vector2.zero, Vector2.zero, Vector2.zero, new Vector2(400f, 76f));
            back = UiKit.Key(footer, theme, "Back", "Retour", new Vector2(300f, 76f), true);
            UiKit.Place((RectTransform)back.transform, new Vector2(1f, 0f), new Vector2(1f, 0f), Vector2.zero, new Vector2(300f, 76f));
            reset.onClick.AddListener(() =>
            {
                SettingsService.ResetToDefaults();
                Refresh();
            });
            back.onClick.AddListener(Close);
        }

        RectTransform AddPage(RectTransform area, string name)
        {
            RectTransform rect = UiKit.Stretch(UiKit.Rect(name, area), 0f, 0f, 0f, 0f);
            var layout = rect.gameObject.AddComponent<VerticalLayoutGroup>();
            layout.spacing = 8f;
            layout.childAlignment = TextAnchor.UpperCenter;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = true;
            layout.childForceExpandHeight = false;
            pages.Add(rect.gameObject);
            return rect;
        }

        public void Open(Action onClosed)
        {
            closed = onClosed;
            closing = false;
            gameObject.SetActive(true);
            transform.SetAsLastSibling();
            Refresh();
            ShowPage(0);
            UiKit.Cancel(ref motion);
            motion = UiKit.Appear(window.Root, window.Group, theme);
            window.Group.interactable = true;
            UiKit.Select(tabs[0]);
        }

        public void Close()
        {
            if (!IsOpen) return;
            closing = true;
            window.Group.interactable = false;
            SettingsService.Save();
            EventSystem system = EventSystem.current;
            if (system != null) system.SetSelectedGameObject(null);
            UiKit.Cancel(ref motion);
            motion = UiKit.Disappear(window.Root, window.Group, theme, Finish);
        }

        void Finish()
        {
            motion = default;
            Action callback = closed;
            closed = null;
            closing = false;
            gameObject.SetActive(false);
            callback?.Invoke();
        }

        public void ShowPage(int index)
        {
            page = Mathf.Clamp(index, 0, pages.Count - 1);
            for (int i = 0; i < pages.Count; i++)
            {
                pages[i].SetActive(i == page);
                tabs[i].Latched = i == page;
            }
        }

        public void Refresh()
        {
            GameSettings s = SettingsService.Current;
            SettingsDefaults defaults = SettingsService.Defaults;
            master.SetSilently(s.masterVolume);
            music.SetSilently(s.musicVolume);
            sfx.SetSilently(s.sfxVolume);
            voice.SetSilently(s.voiceVolume);
            ambience.SetSilently(s.ambienceVolume);
            fieldOfView.SetSilently(s.fieldOfView);
            sensitivity.SetSilently(s.mouseSensitivity);
            shake.SetSilently(s.cameraShake);

            resolutionValues.Clear();
            var labels = new List<string>();
            resolutionValues.Add(Vector2Int.zero);
            labels.Add("Écran (" + Display.main.systemWidth + " × " + Display.main.systemHeight + ")");
            int resolutionIndex = 0;
            foreach (Resolution r in Screen.resolutions)
            {
                var size = new Vector2Int(r.width, r.height);
                if (size.x < 960 || resolutionValues.Contains(size)) continue;
                resolutionValues.Add(size);
                labels.Add(size.x + " × " + size.y);
            }
            for (int i = 1; i < resolutionValues.Count; i++)
            {
                if (resolutionValues[i].x == s.resolutionWidth && resolutionValues[i].y == s.resolutionHeight) resolutionIndex = i;
            }
            resolution.SetOptions(labels.ToArray(), resolutionIndex);

            displayValues.Clear();
            var displayLabels = new List<string>();
            if (SettingsService.SupportedMode(FullScreenMode.ExclusiveFullScreen) == FullScreenMode.ExclusiveFullScreen)
            {
                displayValues.Add(FullScreenMode.ExclusiveFullScreen);
                displayLabels.Add("Plein écran");
                displayValues.Add(FullScreenMode.FullScreenWindow);
                displayLabels.Add("Plein écran fenêtré");
            }
            else
            {
                displayValues.Add(FullScreenMode.FullScreenWindow);
                displayLabels.Add("Plein écran");
            }
            displayValues.Add(FullScreenMode.Windowed);
            displayLabels.Add("Fenêtré");
            display.SetOptions(displayLabels.ToArray(), Mathf.Max(0, displayValues.IndexOf(SettingsService.SupportedMode(s.displayMode))));

            defaults.QualityOptions(qualityLabels, qualityLevels);
            quality.SetOptions(qualityLabels.ToArray(), Mathf.Max(0, qualityLevels.IndexOf(QualitySettings.GetQualityLevel())));

            invert.SetOptions(YesNo, s.invertY ? 1 : 0);
            flashes.SetOptions(YesNo, s.reduceFlashes ? 1 : 0);
        }

        void Update()
        {
            if (!IsOpen) return;
            if (UiKit.SelectionLost(window.Root)) UiKit.Select(tabs[page]);
        }

        void OnDisable()
        {
            UiKit.Cancel(ref motion);
            closing = false;
            closed = null;
            if (window != null) window.Root.localScale = Vector3.one;
        }
    }
}
