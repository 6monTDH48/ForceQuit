using System;
using ForceQuit.Core;
using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class ShopTerminal : MonoBehaviour, IInteractable
    {
        const string SoldOutPrompt = "Boutique : tout est acheté";

        string cachedPrompt;
        ScriptableObject cachedOffer;
        long cachedPrice;
        bool cachedAffordable;

        public event Action<string> Purchased;

        public bool CanInteract
        {
            get
            {
                GameSession session = GameSession.Current;
                return session != null && PickOffer(session, out _, out _, out string _, out long price) && session.Wallet.CanAfford(price);
            }
        }

        public string Prompt
        {
            get
            {
                GameSession session = GameSession.Current;
                if (session == null) return string.Empty;
                if (!PickOffer(session, out ToolDefinition tool, out UpgradeDefinition upgrade, out string name, out long price)) return SoldOutPrompt;
                ScriptableObject offer = tool != null ? tool : upgrade;
                bool affordable = session.Wallet.CanAfford(price);
                if (cachedPrompt == null || offer != cachedOffer || price != cachedPrice || affordable != cachedAffordable)
                {
                    cachedOffer = offer;
                    cachedPrice = price;
                    cachedAffordable = affordable;
                    cachedPrompt = (affordable ? "Acheter " : "Trop cher : ") + name + " (" + Money.Format(price) + ")";
                }
                return cachedPrompt;
            }
        }

        public void Interact(GameObject interactor)
        {
            GameSession session = GameSession.Current;
            if (session == null || !PickOffer(session, out ToolDefinition tool, out UpgradeDefinition upgrade, out string name, out _)) return;
            bool bought = tool != null ? session.TryBuyTool(tool) : session.TryBuyUpgrade(upgrade);
            if (bought) Purchased?.Invoke(name);
        }

        static bool PickOffer(GameSession session, out ToolDefinition tool, out UpgradeDefinition upgrade, out string name, out long price)
        {
            tool = session.NextTool;
            upgrade = session.NextUpgrade;
            if (tool != null && upgrade != null)
            {
                if (upgrade.priceCents <= tool.priceCents) tool = null;
                else upgrade = null;
            }
            name = tool != null ? tool.displayName : upgrade != null ? upgrade.displayName : string.Empty;
            price = tool != null ? tool.priceCents : upgrade != null ? upgrade.priceCents : 0;
            return tool != null || upgrade != null;
        }
    }
}
