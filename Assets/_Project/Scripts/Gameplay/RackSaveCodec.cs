using System;
using System.Collections.Generic;
using ForceQuit.Save;
using UnityEngine;

namespace ForceQuit.Gameplay
{
    public static class RackSaveCodec
    {
        const int BytesPerBay = 5;

        public static void Capture(ZoneState zone, string zoneId)
        {
            List<Rack> racks = Sorted();
            var bytes = new byte[racks.Count * BytesPerBay];
            for (int i = 0; i < racks.Count; i++)
            {
                int offset = i * BytesPerBay;
                bytes[offset] = (byte)Mathf.Clamp(racks[i].Stage, 0, 255);
                WriteSingle(bytes, offset + 1, racks[i].Health);
            }
            zone.id = zoneId;
            zone.layout = Layout(racks);
            zone.bayCount = racks.Count;
            zone.bays = Convert.ToBase64String(bytes);
        }

        public static bool Restore(ZoneState zone)
        {
            if (zone == null || string.IsNullOrEmpty(zone.bays)) return false;
            List<Rack> racks = Sorted();
            if (zone.bayCount != racks.Count || zone.layout != Layout(racks))
            {
                Debug.LogWarning("Sauvegarde : les baies enregistrées (" + zone.bayCount + ", plan " + zone.layout + ") ne correspondent pas à la scène (" + racks.Count + ", plan " + Layout(racks) + ") : baies laissées intactes.");
                return false;
            }
            byte[] bytes;
            try
            {
                bytes = Convert.FromBase64String(zone.bays);
            }
            catch (FormatException)
            {
                return false;
            }
            if (bytes.Length != racks.Count * BytesPerBay) return false;
            for (int i = 0; i < racks.Count; i++)
            {
                int offset = i * BytesPerBay;
                racks[i].Restore(ReadSingle(bytes, offset + 1), bytes[offset]);
            }
            return true;
        }

        static List<Rack> Sorted()
        {
            var racks = new List<Rack>(Rack.All);
            racks.Sort((a, b) => string.CompareOrdinal(a.name, b.name));
            return racks;
        }

        static string Layout(List<Rack> racks)
        {
            unchecked
            {
                uint hash = 2166136261;
                foreach (Rack rack in racks)
                {
                    foreach (char c in rack.name) hash = (hash ^ c) * 16777619;
                    hash = (hash ^ '\n') * 16777619;
                }
                return hash.ToString("x8");
            }
        }

        static void WriteSingle(byte[] buffer, int offset, float value)
        {
            byte[] raw = BitConverter.GetBytes(value);
            if (!BitConverter.IsLittleEndian) Array.Reverse(raw);
            Buffer.BlockCopy(raw, 0, buffer, offset, 4);
        }

        static float ReadSingle(byte[] buffer, int offset)
        {
            var raw = new byte[4];
            Buffer.BlockCopy(buffer, offset, raw, 0, 4);
            if (!BitConverter.IsLittleEndian) Array.Reverse(raw);
            return BitConverter.ToSingle(raw, 0);
        }
    }
}
