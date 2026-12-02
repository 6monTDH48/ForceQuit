using System.Collections.Generic;
using ForceQuit.Core;
using ForceQuit.Gameplay;
using ForceQuit.Player;
using ForceQuit.Progression;
using ForceQuit.Save;
using LitMotion;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ForceQuit.UI
{
    public class GreyboxHud : MonoBehaviour
    {
        const int MaxNotifications = 5;
        const float NotificationLife = 2.6f;
        static readonly string KeyPrefix = "<color=" + Palette.Tag(Palette.PostIt) + ">[E]</color>  ";
        static readonly string TierPrefix = "<size=20><color=" + Palette.Tag(Palette.Plastic) + ">PALIER ";
        static readonly System.Globalization.CultureInfo French = System.Globalization.CultureInfo.GetCultureInfo("fr-FR");

        [SerializeField] TMP_FontAsset bodyFont;
        [SerializeField] TMP_FontAsset boldFont;

        readonly List<Notification> notifications = new List<Notification>();

        Canvas hudCanvas;
        GameSession session;
        RitaBrain brain;
        Interactor interactor;
        LootCollector collector;
        TextMeshProUGUI money;
        TextMeshProUGUI bag;
        Image bagFill;
        TextMeshProUGUI iq;
        TextMeshProUGUI tool;
        TextMeshProUGUI prompt;
        Image promptBack;
        RectTransform notificationRoot;
        RectTransform popupRoot;
        long shownMoney;
        MotionHandle moneyMotion;
        MotionHandle moneyPunch;
        MotionHandle iqPunch;
        MotionHandle saveSpin;
        RectTransform saveKey;
        string shownPromptSource;
        bool shownPromptInteract;

        void Start()
        {
            session = GameSession.Current;
            brain = RitaBrain.Current;
            interactor = FindAnyObjectByType<Interactor>();
            collector = FindAnyObjectByType<LootCollector>();
            Build();
            if (session != null)
            {
                session.Wallet.Changed += OnMoney;
                session.Bag.Changed += RefreshBag;
                session.ToolEquipped += OnTool;
                session.ToolPurchased += OnToolPurchased;
                session.UpgradePurchased += OnUpgradePurchased;
                session.Sold += OnSold;
                shownMoney = session.Wallet.Balance;
                money.text = Money.Format(shownMoney);
                RefreshBag();
                OnTool(session.EquippedTool);
            }
            if (brain != null)
            {
                brain.IqChanged += OnIq;
                iq.text = Money.Number(brain.Iq);
            }
            if (collector != null)
            {
                collector.Collected += OnCollected;
                collector.BagFull += OnBagFull;
            }
            SaveSystem.Saved += OnSaved;
            if (SaveSystem.LastLoad == SaveLoadSource.Backup) Notify("Partie restaurée depuis la copie de secours", Palette.PostIt);
            if (SaveSystem.LastLoad != SaveLoadSource.None) Notify("RITA : « Rebonjour. »", Palette.Phosphor);
        }

        public bool Visible => hudCanvas == null || hudCanvas.enabled;

        public void SetVisible(bool visible)
        {
            if (hudCanvas != null) hudCanvas.enabled = visible;
        }

        void OnDestroy()
        {
            if (moneyMotion.IsActive()) moneyMotion.Cancel();
            if (moneyPunch.IsActive()) moneyPunch.Cancel();
            if (iqPunch.IsActive()) iqPunch.Cancel();
            if (saveSpin.IsActive()) saveSpin.Cancel();
            SaveSystem.Saved -= OnSaved;
            if (session != null)
            {
                session.Wallet.Changed -= OnMoney;
                session.Bag.Changed -= RefreshBag;
                session.ToolEquipped -= OnTool;
                session.ToolPurchased -= OnToolPurchased;
                session.UpgradePurchased -= OnUpgradePurchased;
                session.Sold -= OnSold;
            }
            if (brain != null) brain.IqChanged -= OnIq;
            if (collector != null)
            {
                collector.Collected -= OnCollected;
                collector.BagFull -= OnBagFull;
            }
        }

        void Build()
        {
            Canvas canvas = UiFactory.Canvas("HUD", 10);
            canvas.transform.SetParent(transform, false);
            hudCanvas = canvas;
            Transform root = canvas.transform;
            Color shadow = Palette.Ink;

            money = UiFactory.Text("Money", root, boldFont, 58f, Palette.Gold, TextAlignmentOptions.TopLeft, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(48f, -36f), new Vector2(700f, 70f));
            UiFactory.Outline(money, shadow, 0.28f);
            bag = UiFactory.Text("Bag", root, bodyFont, 26f, Palette.Tablecloth, TextAlignmentOptions.TopLeft, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(50f, -104f), new Vector2(700f, 36f));
            UiFactory.Outline(bag, shadow, 0.34f);
            UiFactory.Panel("BagTrack", root, Palette.WithAlpha(Palette.Ink, 0.45f), new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(50f, -146f), new Vector2(320f, 8f));
            bagFill = UiFactory.Panel("BagFill", root, Palette.Tablecloth, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(50f, -146f), new Vector2(0f, 8f));

            TextMeshProUGUI iqLabel = UiFactory.Text("IqLabel", root, bodyFont, 20f, Palette.Tablecloth, TextAlignmentOptions.Top, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -28f), new Vector2(400f, 28f));
            iqLabel.text = "QI DE RITA";
            iqLabel.characterSpacing = 12f;
            UiFactory.Outline(iqLabel, shadow, 0.34f);
            iq = UiFactory.Text("Iq", root, boldFont, 46f, Palette.SevenSeg, TextAlignmentOptions.Top, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -54f), new Vector2(400f, 60f));
            UiFactory.Outline(iq, shadow, 0.3f);

            tool = UiFactory.Text("Tool", root, bodyFont, 26f, Palette.Tablecloth, TextAlignmentOptions.BottomLeft, new Vector2(0f, 0f), new Vector2(0f, 0f), new Vector2(50f, 44f), new Vector2(700f, 70f));
            UiFactory.Outline(tool, shadow, 0.34f);

            TextMeshProUGUI crosshair = UiFactory.Text("Crosshair", root, boldFont, 30f, Palette.WithAlpha(Palette.Tablecloth, 0.9f), TextAlignmentOptions.Center, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(40f, 40f));
            crosshair.text = "·";
            UiFactory.Outline(crosshair, shadow, 0.3f);

            promptBack = UiFactory.Panel("PromptBack", root, Palette.WithAlpha(Palette.Ink, 0.8f), new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 190f), new Vector2(760f, 56f));
            promptBack.enabled = false;
            prompt = UiFactory.Text("Prompt", root, bodyFont, 28f, Palette.Tablecloth, TextAlignmentOptions.Center, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 190f), new Vector2(760f, 56f));
            shownPromptSource = string.Empty;

            notificationRoot = UiFactory.Rect("Notifications", root, new Vector2(1f, 1f), new Vector2(1f, 1f), new Vector2(-48f, -40f), new Vector2(620f, 300f));
            popupRoot = UiFactory.Rect("Popups", root, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 60f), new Vector2(600f, 200f));

            saveKey = UiFactory.Panel("SaveKey", root, Palette.Ink, new Vector2(1f, 0f), new Vector2(0.5f, 0.5f), new Vector2(-72f, 72f), new Vector2(52f, 52f)).rectTransform;
            UiFactory.Panel("Face", saveKey, Palette.Plastic, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 2f), new Vector2(44f, 42f));
            TextMeshProUGUI keyLabel = UiFactory.Text("Label", saveKey, boldFont, 26f, Palette.Ink, TextAlignmentOptions.Center, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 3f), new Vector2(44f, 40f));
            keyLabel.text = "S";
            saveKey.gameObject.SetActive(false);
        }

        void OnSaved()
        {
            if (saveKey == null) return;
            if (saveSpin.IsActive()) saveSpin.Cancel();
            RectTransform key = saveKey;
            key.gameObject.SetActive(true);
            key.localEulerAngles = Vector3.zero;
            saveSpin = LMotion.Create(0f, 360f, SaveSystem.Config.signalDuration)
                .WithEase(Ease.InOutCubic)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .WithOnComplete(() => key.gameObject.SetActive(false))
                .Bind(angle => key.localEulerAngles = new Vector3(0f, 0f, -angle));
        }

        void Update()
        {
            UpdatePrompt();
            UpdateNotifications();
        }

        void UpdatePrompt()
        {
            IInteractable current = interactor != null ? interactor.Current : null;
            string text = current != null ? current.Prompt : string.Empty;
            bool canInteract = current != null && current.CanInteract;
            if (ReferenceEquals(text, shownPromptSource) && canInteract == shownPromptInteract) return;
            shownPromptSource = text;
            shownPromptInteract = canInteract;
            bool visible = !string.IsNullOrEmpty(text);
            prompt.text = visible ? (canInteract ? KeyPrefix : string.Empty) + text : string.Empty;
            promptBack.enabled = visible;
        }

        void OnMoney(long balance, long delta)
        {
            if (moneyMotion.IsActive()) moneyMotion.Cancel();
            long from = shownMoney;
            moneyMotion = LMotion.Create((float)from, (float)balance, 0.45f)
                .WithEase(Ease.OutCubic)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .WithOnComplete(() =>
                {
                    shownMoney = balance;
                    money.text = Money.Format(balance);
                })
                .Bind(v =>
                {
                    shownMoney = (long)v;
                    money.text = Money.Format(shownMoney);
                });
            if (delta <= 0) return;
            if (moneyPunch.IsActive()) moneyPunch.Cancel();
            moneyPunch = Punch(money.rectTransform, 0.12f);
        }

        void RefreshBag()
        {
            if (session == null || bag == null) return;
            Bag b = session.Bag;
            bag.text = "Sac  " + b.Weight.ToString("0.0", French) + " / " + b.Capacity.ToString("0", French) + " kg   ·   " + Money.Format(session.BagSaleValue);
            bagFill.rectTransform.sizeDelta = new Vector2(320f * Mathf.Clamp01(b.Fill), 8f);
            bagFill.color = b.Fill >= 0.999f ? Palette.PizzeriaRed : Palette.Tablecloth;
        }

        void OnTool(ToolDefinition equipped)
        {
            if (tool == null) return;
            tool.text = equipped == null ? string.Empty : TierPrefix + equipped.tier + "</color></size>\n" + equipped.displayName;
        }

        void OnToolPurchased(ToolDefinition purchased) => Notify("Nouvel outil : " + purchased.displayName, Palette.Tablecloth);

        void OnUpgradePurchased(UpgradeDefinition purchased) => Notify("Amélioration : " + purchased.displayName, Palette.Tablecloth);

        void OnSold(long value) => Notify("Vendu : " + Money.FormatSigned(value), Palette.Gold);

        void OnBagFull() => Notify("Sac plein : va voir le revendeur", Palette.PizzeriaRed);

        void OnIq(int value, int delta, bool critical)
        {
            iq.text = Money.Number(value);
            if (delta >= 0 && !critical) return;
            if (iqPunch.IsActive()) iqPunch.Cancel();
            iqPunch = Punch(iq.rectTransform, critical ? 0.22f : 0.08f);
            Popup(delta, critical);
        }

        MotionHandle Punch(RectTransform target, float amount)
        {
            target.localScale = Vector3.one;
            return LMotion.Create(1f + amount, 1f, 0.25f)
                .WithEase(Ease.OutBack)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .Bind(s => target.localScale = new Vector3(s, s, 1f));
        }

        void Popup(int delta, bool critical)
        {
            TextMeshProUGUI text = UiFactory.Text("Popup", popupRoot, boldFont, critical ? 46f : 32f, Palette.PizzeriaRed, TextAlignmentOptions.Center, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(Random.Range(-60f, 60f), 0f), new Vector2(500f, 60f));
            string loss = delta < 0 ? "−" + Money.Number(-delta) + " QI" : string.Empty;
            text.text = critical ? (loss.Length > 0 ? "CRITIQUE  " + loss : "CRITIQUE") : loss;
            UiFactory.Outline(text, Palette.Ink, 0.25f);
            RectTransform rect = text.rectTransform;
            Vector2 start = rect.anchoredPosition;
            LMotion.Create(0f, 1f, critical ? 1.1f : 0.75f)
                .WithEase(Ease.OutCubic)
                .WithScheduler(MotionScheduler.UpdateIgnoreTimeScale)
                .WithOnComplete(() => Destroy(text.gameObject))
                .Bind(t =>
                {
                    rect.anchoredPosition = start + new Vector2(0f, 90f * t);
                    text.alpha = 1f - t * t;
                })
                .AddTo(text);
        }

        void OnCollected(LootDefinition loot)
        {
            foreach (Notification existing in notifications)
            {
                if (existing.Key != loot.id || existing.Text == null) continue;
                existing.Count++;
                existing.Value += loot.valueCents;
                existing.Born = Time.unscaledTime;
                existing.Text.text = LootLine(loot, existing.Count, existing.Value);
                return;
            }
            Notification created = Notify(LootLine(loot, 1, loot.valueCents), Palette.Gold);
            if (created == null) return;
            created.Key = loot.id;
            created.Count = 1;
            created.Value = loot.valueCents;
        }

        static string LootLine(LootDefinition loot, int count, long value)
        {
            return "+" + Money.Format(value) + "  " + loot.displayName + (count > 1 ? "  ×" + count : string.Empty);
        }

        public Notification Notify(string message, Color color)
        {
            if (notificationRoot == null) return null;
            TextMeshProUGUI text = UiFactory.Text("Notification", notificationRoot, bodyFont, 26f, color, TextAlignmentOptions.TopRight, new Vector2(1f, 1f), new Vector2(1f, 1f), new Vector2(0f, 40f), new Vector2(620f, 36f));
            text.text = message;
            UiFactory.Outline(text, Palette.Ink, 0.34f);
            var notification = new Notification { Text = text, Born = Time.unscaledTime };
            notifications.Insert(0, notification);
            while (notifications.Count > MaxNotifications)
            {
                int last = notifications.Count - 1;
                if (notifications[last].Text != null) Destroy(notifications[last].Text.gameObject);
                notifications.RemoveAt(last);
            }
            return notification;
        }

        void UpdateNotifications()
        {
            float blend = 1f - Mathf.Exp(-14f * Time.unscaledDeltaTime);
            for (int i = notifications.Count - 1; i >= 0; i--)
            {
                Notification notification = notifications[i];
                float age = Time.unscaledTime - notification.Born;
                if (notification.Text == null || age > NotificationLife)
                {
                    if (notification.Text != null) Destroy(notification.Text.gameObject);
                    notifications.RemoveAt(i);
                    continue;
                }
                RectTransform rect = notification.Text.rectTransform;
                rect.anchoredPosition = Vector2.Lerp(rect.anchoredPosition, new Vector2(0f, -40f * i), blend);
                notification.Text.alpha = Mathf.Clamp01((NotificationLife - age) / 0.5f);
            }
        }

        public sealed class Notification
        {
            public TextMeshProUGUI Text;
            public float Born;
            public string Key;
            public int Count;
            public long Value;
        }
    }
}
