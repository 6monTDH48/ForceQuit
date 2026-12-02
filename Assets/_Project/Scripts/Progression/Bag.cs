using System;
using System.Collections.Generic;

namespace ForceQuit.Progression
{
    public class Bag
    {
        readonly Dictionary<LootDefinition, int> contents = new Dictionary<LootDefinition, int>();

        public float Capacity { get; private set; }
        public float Weight { get; private set; }
        public long ValueCents { get; private set; }
        public int Count { get; private set; }
        public IReadOnlyDictionary<LootDefinition, int> Contents => contents;
        public float Fill => Capacity > 0f ? Weight / Capacity : 1f;

        public event Action Changed;

        public bool CanFit(LootDefinition loot) => loot != null && Weight + loot.weight <= Capacity + 0.0001f;

        public void SetCapacity(float capacity)
        {
            Capacity = Math.Max(0f, capacity);
            Changed?.Invoke();
        }

        public bool TryAdd(LootDefinition loot)
        {
            if (!CanFit(loot)) return false;
            contents.TryGetValue(loot, out int count);
            contents[loot] = count + 1;
            Weight += loot.weight;
            ValueCents += loot.valueCents;
            Count++;
            Changed?.Invoke();
            return true;
        }

        public void Restore(IEnumerable<KeyValuePair<LootDefinition, int>> entries)
        {
            contents.Clear();
            Weight = 0f;
            ValueCents = 0;
            Count = 0;
            foreach (KeyValuePair<LootDefinition, int> entry in entries)
            {
                if (entry.Key == null || entry.Value <= 0) continue;
                contents.TryGetValue(entry.Key, out int count);
                contents[entry.Key] = count + entry.Value;
                for (int i = 0; i < entry.Value; i++) Weight += entry.Key.weight;
                ValueCents += (long)entry.Key.valueCents * entry.Value;
                Count += entry.Value;
            }
            Changed?.Invoke();
        }

        public long Empty()
        {
            long value = ValueCents;
            contents.Clear();
            Weight = 0f;
            ValueCents = 0;
            Count = 0;
            Changed?.Invoke();
            return value;
        }
    }
}
