using System;
using ForceQuit.Core;
using ForceQuit.Progression;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public class Merchant : MonoBehaviour, IInteractable
    {
        public event Action<long> Sold;

        public bool CanInteract => GameSession.Current != null && GameSession.Current.Bag.Count > 0;

        public string Prompt
        {
            get
            {
                GameSession session = GameSession.Current;
                if (session == null) return string.Empty;
                if (session.Bag.Count == 0) return "Revendeur : le sac est vide";
                return "Vendre le butin : " + Money.Format(session.BagSaleValue);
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
