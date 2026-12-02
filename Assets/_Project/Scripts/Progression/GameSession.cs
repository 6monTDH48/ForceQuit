using System;
using System.Collections.Generic;
using ForceQuit.Save;
using UnityEngine;

namespace ForceQuit.Progression
{
    [DefaultExecutionOrder(-200)]
    public class GameSession : MonoBehaviour, ISaveParticipant
    {
        [SerializeField] EconomyConfig economy;

        readonly List<ToolDefinition> ownedTools = new List<ToolDefinition>();
        readonly List<UpgradeDefinition> upgrades = new List<UpgradeDefinition>();

        public static GameSession Current { get; private set; }

        public EconomyConfig Economy => economy;
        public Wallet Wallet { get; } = new Wallet();
        public Bag Bag { get; } = new Bag();
        public ToolDefinition EquippedTool { get; private set; }
        public IReadOnlyList<ToolDefinition> OwnedTools => ownedTools;
        public IReadOnlyList<UpgradeDefinition> Upgrades => upgrades;
        public float CollectRadius { get; private set; }
        public float SellMultiplier { get; private set; } = 1f;
        public float DamageMultiplier { get; private set; } = 1f;

        public event Action<ToolDefinition> ToolEquipped;
        public event Action<ToolDefinition> ToolPurchased;
        public event Action<UpgradeDefinition> UpgradePurchased;
        public event Action<long> Sold;

        void Awake()
        {
            Current = this;
            Wallet.Changed += OnWalletChanged;
            Bag.Changed += SaveSystem.MarkDirty;
            ResetToStart();
        }

        void OnEnable()
        {
            SaveSystem.Register(this);
        }

        void OnDisable()
        {
            SaveSystem.Unregister(this);
        }

        void OnDestroy()
        {
            Wallet.Changed -= OnWalletChanged;
            Bag.Changed -= SaveSystem.MarkDirty;
            if (Current == this) Current = null;
        }

        static void OnWalletChanged(long balance, long delta)
        {
            SaveSystem.MarkDirty();
        }

        public void ResetToStart()
        {
            ownedTools.Clear();
            upgrades.Clear();
            Bag.Empty();
            Wallet.Restore(economy.startingMoneyCents, economy.startingMoneyCents);
            RecomputeStats();
            if (economy.startingTool != null)
            {
                ownedTools.Add(economy.startingTool);
                Equip(economy.startingTool);
            }
        }

        public bool Owns(ToolDefinition tool) => ownedTools.Contains(tool);

        public bool Owns(UpgradeDefinition upgrade) => upgrades.Contains(upgrade);

        public ToolDefinition NextTool
        {
            get
            {
                if (economy.tools == null) return null;
                foreach (ToolDefinition tool in economy.tools)
                    if (tool != null && !Owns(tool)) return tool;
                return null;
            }
        }

        public UpgradeDefinition NextUpgrade
        {
            get
            {
                if (economy.upgrades == null) return null;
                foreach (UpgradeDefinition upgrade in economy.upgrades)
                    if (upgrade != null && !Owns(upgrade)) return upgrade;
                return null;
            }
        }

        public bool TryBuyTool(ToolDefinition tool)
        {
            if (tool == null || Owns(tool)) return false;
            if (!Wallet.TrySpend(tool.priceCents)) return false;
            ownedTools.Add(tool);
            ToolPurchased?.Invoke(tool);
            Equip(tool);
            SaveSystem.RequestSave();
            return true;
        }

        public bool TryBuyUpgrade(UpgradeDefinition upgrade)
        {
            if (upgrade == null || Owns(upgrade)) return false;
            if (!Wallet.TrySpend(upgrade.priceCents)) return false;
            upgrades.Add(upgrade);
            RecomputeStats();
            UpgradePurchased?.Invoke(upgrade);
            SaveSystem.RequestSave();
            return true;
        }

        public void GrantTool(ToolDefinition tool)
        {
            if (tool == null || Owns(tool)) return;
            ownedTools.Add(tool);
            ToolPurchased?.Invoke(tool);
            SaveSystem.MarkDirty();
        }

        public void GrantUpgrade(UpgradeDefinition upgrade)
        {
            if (upgrade == null || Owns(upgrade)) return;
            upgrades.Add(upgrade);
            RecomputeStats();
            UpgradePurchased?.Invoke(upgrade);
        }

        public void Equip(ToolDefinition tool)
        {
            if (tool == null || !Owns(tool)) return;
            EquippedTool = tool;
            ToolEquipped?.Invoke(tool);
            SaveSystem.MarkDirty();
        }

        public void EquipRelative(int step)
        {
            if (ownedTools.Count == 0) return;
            int index = Mathf.Max(0, ownedTools.IndexOf(EquippedTool));
            index = (index + step % ownedTools.Count + ownedTools.Count) % ownedTools.Count;
            Equip(ownedTools[index]);
        }

        public long SellBag()
        {
            long raw = Bag.Empty();
            long value = (long)Math.Round(raw * (double)SellMultiplier);
            Wallet.Add(value);
            Sold?.Invoke(value);
            SaveSystem.RequestSave();
            return value;
        }

        public void Capture(SaveData data)
        {
            data.moneyCents = Wallet.Balance;
            data.earnedCents = Wallet.LifetimeEarned;
            data.tools.owned.Clear();
            foreach (ToolDefinition tool in ownedTools) data.tools.owned.Add(tool.id);
            data.tools.equipped = EquippedTool != null ? EquippedTool.id : string.Empty;
            data.upgrades.Clear();
            foreach (UpgradeDefinition upgrade in upgrades) data.upgrades.Add(upgrade.id);
            data.bag.Clear();
            foreach (KeyValuePair<LootDefinition, int> entry in Bag.Contents) data.bag.Add(new BagEntry { item = entry.Key.id, count = entry.Value });
            data.bag.Sort((a, b) => string.CompareOrdinal(a.item, b.item));
        }

        public void Restore(SaveData data)
        {
            ownedTools.Clear();
            upgrades.Clear();
            if (economy.startingTool != null) ownedTools.Add(economy.startingTool);
            foreach (string id in data.tools.owned)
            {
                ToolDefinition tool = economy.startingTool != null && id == economy.startingTool.id ? economy.startingTool : Find(economy.tools, t => t.id, id, "outil");
                if (tool != null && !Owns(tool)) ownedTools.Add(tool);
            }
            foreach (string id in data.upgrades)
            {
                UpgradeDefinition upgrade = Find(economy.upgrades, u => u.id, id, "amélioration");
                if (upgrade != null && !Owns(upgrade)) upgrades.Add(upgrade);
            }
            RecomputeStats();
            var contents = new List<KeyValuePair<LootDefinition, int>>();
            foreach (BagEntry entry in data.bag)
            {
                LootDefinition loot = Find(economy.loot, l => l.id, entry.item, "butin");
                if (loot != null) contents.Add(new KeyValuePair<LootDefinition, int>(loot, entry.count));
            }
            Bag.Restore(contents);
            Wallet.Restore(data.moneyCents, data.earnedCents);
            ToolDefinition equipped = ownedTools.Find(t => t.id == data.tools.equipped);
            if (equipped == null && ownedTools.Count > 0) equipped = ownedTools[0];
            EquippedTool = null;
            if (equipped != null) Equip(equipped);
        }

        static T Find<T>(T[] items, Func<T, string> id, string wanted, string kind) where T : UnityEngine.Object
        {
            if (string.IsNullOrEmpty(wanted)) return null;
            if (items != null)
                foreach (T item in items)
                    if (item != null && id(item) == wanted) return item;
            Debug.LogWarning("Sauvegarde : " + kind + " inconnu « " + wanted + " », ignoré.");
            return null;
        }

        public long BagSaleValue => (long)Math.Round(Bag.ValueCents * (double)SellMultiplier);

        void RecomputeStats()
        {
            float capacity = economy.startingBagCapacity;
            CollectRadius = economy.startingCollectRadius;
            SellMultiplier = economy.sellMultiplier;
            DamageMultiplier = 1f;
            foreach (UpgradeDefinition upgrade in upgrades)
            {
                switch (upgrade.kind)
                {
                    case UpgradeKind.BagCapacity:
                        capacity += upgrade.value;
                        break;
                    case UpgradeKind.CollectRadius:
                        CollectRadius += upgrade.value;
                        break;
                    case UpgradeKind.SellBonus:
                        SellMultiplier += upgrade.value;
                        break;
                    case UpgradeKind.Damage:
                        DamageMultiplier += upgrade.value;
                        break;
                }
            }
            Bag.SetCapacity(capacity);
        }
    }
}
