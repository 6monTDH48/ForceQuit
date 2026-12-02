using System;
using System.Collections.Generic;
using UnityEngine;

namespace ForceQuit.Progression
{
    [DefaultExecutionOrder(-200)]
    public class GameSession : MonoBehaviour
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
            ResetToStart();
        }

        void OnDestroy()
        {
            if (Current == this) Current = null;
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
            return true;
        }

        public bool TryBuyUpgrade(UpgradeDefinition upgrade)
        {
            if (upgrade == null || Owns(upgrade)) return false;
            if (!Wallet.TrySpend(upgrade.priceCents)) return false;
            upgrades.Add(upgrade);
            RecomputeStats();
            UpgradePurchased?.Invoke(upgrade);
            return true;
        }

        public void GrantTool(ToolDefinition tool)
        {
            if (tool == null || Owns(tool)) return;
            ownedTools.Add(tool);
            ToolPurchased?.Invoke(tool);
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
            return value;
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
