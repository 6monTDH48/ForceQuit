using System;
using ForceQuit.Core;
using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class Merchant : MonoBehaviour, IInteractable
    {
        const string EmptyPrompt = "Revendeur : le sac est vide";

        string cachedPrompt;
        long cachedValue = -1;

        public event Action<long> Sold;

        public bool CanInteract => GameSession.Current != null && GameSession.Current.Bag.Count > 0;

        public string Prompt
        {
            get
            {
                GameSession session = GameSession.Current;
                if (session == null) return string.Empty;
                if (session.Bag.Count == 0) return EmptyPrompt;
                long value = session.BagSaleValue;
                if (cachedPrompt == null || value != cachedValue)
                {
                    cachedValue = value;
                    cachedPrompt = "Vendre le butin : " + Money.Format(value);
                }
                return cachedPrompt;
            }
        }

        public void Interact(GameObject interactor)
        {
            if (!CanInteract) return;
            long value = GameSession.Current.SellBag();
            Sold?.Invoke(value);
        }
    }
}
