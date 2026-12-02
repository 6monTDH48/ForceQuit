using UnityEngine;

namespace ForceQuit.Core
{
    public static class Palette
    {
        public static readonly Color Plastic = Hex(0xD8CFB8);
        public static readonly Color PlasticAged = Hex(0xCFC3A2);
        public static readonly Color PlasticShade = Hex(0xA89F88);
        public static readonly Color Carpet = Hex(0x5C6B7A);
        public static readonly Color Tablecloth = Hex(0xF4F1EA);
        public static readonly Color Ink = Hex(0x2A2723);
        public static readonly Color InkSoft = Hex(0x3F3B34);
        public static readonly Color PizzeriaRed = Hex(0xD7263D);
        public static readonly Color Phosphor = Hex(0x7CFF6B);
        public static readonly Color TubeDark = Hex(0x0E1A10);
        public static readonly Color SevenSeg = Hex(0xFF2A1A);
        public static readonly Color Lcd = Hex(0xB5BE9C);
        public static readonly Color Gold = Hex(0xF2B33D);
        public static readonly Color PostIt = Hex(0xFFE066);
        public static readonly Color Spark = Hex(0xFFD27A);
        public static readonly Color Neon = Hex(0xF4F7E8);
        public static readonly Color Bounce = Hex(0xB4AD9B);
        public static readonly Color Haze = Hex(0xDCD3BD);
        public static readonly Color Circuit = Hex(0x2E5B3A);
        public static readonly Color Copper = Hex(0xC8763E);
        public static readonly Color Workwear = Hex(0x33476A);
        public static readonly Color Reflective = Hex(0xE6E2D3);
        public static readonly Color MarcoCoat = Hex(0x6E6252);

        public static readonly Color Vision = Hex(0x2FD6A0);
        public static readonly Color Memory = Hex(0xFFB000);
        public static readonly Color Cooling = Hex(0x8FD8FF);
        public static readonly Color Power = Hex(0xB07CFF);
        public static readonly Color Voice = Hex(0xFF5A7A);

        public static readonly Color SkyZenith = Hex(0x3E3160);
        public static readonly Color SkyMid = Hex(0x8A5C86);
        public static readonly Color SkyHorizon = Hex(0xF0A27E);
        public static readonly Color Sodium = Hex(0xFFB25E);
        public static readonly Color Steam = Hex(0xE9B8B0);
        public static readonly Color HazeOutdoor = Hex(0x9C7A96);

        public static Color WithAlpha(Color color, float alpha)
        {
            return new Color(color.r, color.g, color.b, alpha);
        }

        public static string Tag(Color color)
        {
            return "#" + ColorUtility.ToHtmlStringRGB(color);
        }

        static Color Hex(int rgb)
        {
            return new Color(((rgb >> 16) & 0xFF) / 255f, ((rgb >> 8) & 0xFF) / 255f, (rgb & 0xFF) / 255f, 1f);
        }
    }
}
