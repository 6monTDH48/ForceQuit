using System;

namespace ForceQuit.Progression
{
    public class Wallet
    {
        public long Balance { get; private set; }
        public long LifetimeEarned { get; private set; }

        public event Action<long, long> Changed;

        public bool CanAfford(long cents) => cents >= 0 && Balance >= cents;

        public void Add(long cents)
        {
            if (cents <= 0) return;
            Balance += cents;
            LifetimeEarned += cents;
            Changed?.Invoke(Balance, cents);
        }

        public bool TrySpend(long cents)
        {
            if (!CanAfford(cents)) return false;
            Balance -= cents;
            Changed?.Invoke(Balance, -cents);
            return true;
        }

        public void Restore(long balance, long lifetimeEarned)
        {
            Balance = Math.Max(0, balance);
            LifetimeEarned = Math.Max(Balance, lifetimeEarned);
            Changed?.Invoke(Balance, 0);
        }
    }
}
