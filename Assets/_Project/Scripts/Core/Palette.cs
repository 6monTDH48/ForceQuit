using UnityEngine;

namespace ForceQuit.Core
{
    public static class Palette
    {
        public static readonly Color Floor = Hex(0x4C5566);
        public static readonly Color Rack = Hex(0x3A4456);
        public static readonly Color Hologram = Hex(0xBFEFFF);
        public static readonly Color RitaPanel = Hex(0x1E5A78);
        public static readonly Color Office = Hex(0xE8E2D2);
        public static readonly Color Shadow = Hex(0x0B0F16);
        public static readonly Color Glacier = Hex(0x7FD3FF);
        public static readonly Color Spark = Hex(0xFFB347);
        public static readonly Color KeyLight = Hex(0xBFD2E6);
        public static readonly Color AmbientSky = Hex(0x35506B);
        public static readonly Color AmbientEquator = Hex(0x2E3A4C);
        public static readonly Color AmbientGround = Hex(0x1E1B18);
        public static readonly Color Fog = Hex(0x2C3B4F);
        public static readonly Color Vision = Hex(0x3DDC84);
        public static readonly Color Memory = Hex(0xFFB000);
        public static readonly Color Cooling = Hex(0x9EE7FF);
        public static readonly Color Power = Hex(0xA66BFF);
        public static readonly Color Voice = Hex(0xFF4757);

        static Color Hex(int rgb)
        {
            return new Color(((rgb >> 16) & 0xFF) / 255f, ((rgb >> 8) & 0xFF) / 255f, (rgb & 0xFF) / 255f, 1f);
        }
    }
}
