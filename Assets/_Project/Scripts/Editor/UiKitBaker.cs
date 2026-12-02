using System.IO;
using ForceQuit.Core;
using ForceQuit.UI;
using TMPro;
using UnityEditor;
using UnityEngine;

namespace ForceQuit.Editor
{
    public static class UiKitBaker
    {
        public const string KitFolder = "Assets/_Project/Art/UI/Kit";
        public const string LogoPath = "Assets/_Project/Art/UI/Logo/Logo.png";
        public const string LogoSource = "ArtDirection/logo/B_beige-1998/logo_1.png";
        public const string ThemePath = "Assets/_Project/Data/UI/Resources/UiTheme.asset";
        const string FontPath = "Assets/_Project/Art/Fonts/Fredoka-Bold SDF.asset";
        const string LegendFontPath = "Assets/_Project/Art/Fonts/Inter-SemiBold SDF.asset";
        const int RoundSize = 64;
        const float Radius = 16f;
        const float RingWidth = 3f;
        const int Border = 20;

        [MenuItem("FORCE QUIT/Cuire le kit d'interface")]
        public static string Build()
        {
            Directory.CreateDirectory(KitFolder);
            Directory.CreateDirectory(Path.GetDirectoryName(LogoPath));
            Directory.CreateDirectory(Path.GetDirectoryName(ThemePath));

            string fill = Write("ui_round_fill.png", Round(RoundSize, Radius, 0f));
            string ring = Write("ui_round_ring.png", Round(RoundSize, Radius, RingWidth));
            string checker = Write("ui_checker.png", Checker(32, 16));
            string dot = Write("ui_dot.png", Disc(32));
            bool copiedLogo = false;
            if (!File.Exists(LogoPath))
            {
                File.Copy(LogoSource, LogoPath);
                copiedLogo = true;
            }
            AssetDatabase.Refresh();

            Configure(fill, Border, TextureWrapMode.Clamp, false, 64);
            Configure(ring, Border, TextureWrapMode.Clamp, false, 64);
            Configure(checker, 0, TextureWrapMode.Repeat, false, 32);
            Configure(dot, 0, TextureWrapMode.Clamp, false, 32);
            Configure(LogoPath, 0, TextureWrapMode.Clamp, true, 2048);

            var theme = AssetDatabase.LoadAssetAtPath<UiTheme>(ThemePath);
            if (theme == null)
            {
                theme = ScriptableObject.CreateInstance<UiTheme>();
                AssetDatabase.CreateAsset(theme, ThemePath);
            }
            theme.font = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(FontPath);
            theme.legendFont = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(LegendFontPath);
            theme.roundFill = AssetDatabase.LoadAssetAtPath<Sprite>(fill);
            theme.roundRing = AssetDatabase.LoadAssetAtPath<Sprite>(ring);
            theme.checker = AssetDatabase.LoadAssetAtPath<Sprite>(checker);
            theme.dot = AssetDatabase.LoadAssetAtPath<Sprite>(dot);
            theme.logo = AssetDatabase.LoadAssetAtPath<Sprite>(LogoPath);
            EditorUtility.SetDirty(theme);
            AssetDatabase.SaveAssets();
            return "kit " + KitFolder + ", logo " + (copiedLogo ? "copié" : "déjà présent") + " (" + (theme.logo != null ? theme.logo.rect.size.ToString() : "absent") + "), thème " + ThemePath + ", police " + (theme.font != null ? theme.font.name : "absente");
        }

        static string Write(string name, Texture2D texture)
        {
            string path = KitFolder + "/" + name;
            File.WriteAllBytes(path, texture.EncodeToPNG());
            Object.DestroyImmediate(texture);
            return path;
        }

        static void Configure(string path, int border, TextureWrapMode wrap, bool mipmaps, int maxSize)
        {
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = SpriteImportMode.Single;
            importer.spritePixelsPerUnit = 100f;
            importer.spriteBorder = new Vector4(border, border, border, border);
            importer.mipmapEnabled = mipmaps;
            importer.alphaIsTransparency = true;
            importer.wrapMode = wrap;
            importer.filterMode = mipmaps ? FilterMode.Trilinear : FilterMode.Bilinear;
            importer.maxTextureSize = maxSize;
            importer.textureCompression = mipmaps ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Uncompressed;
            importer.sRGBTexture = true;
            importer.SaveAndReimport();
        }

        static Texture2D Round(int size, float radius, float ring)
        {
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            var pixels = new Color32[size * size];
            float half = size * 0.5f;
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float px = Mathf.Abs(x + 0.5f - half) - (half - radius);
                    float py = Mathf.Abs(y + 0.5f - half) - (half - radius);
                    float outside = new Vector2(Mathf.Max(px, 0f), Mathf.Max(py, 0f)).magnitude;
                    float distance = outside + Mathf.Min(Mathf.Max(px, py), 0f) - radius;
                    float alpha = Mathf.Clamp01(0.5f - distance);
                    if (ring > 0f) alpha *= Mathf.Clamp01(0.5f + distance + ring);
                    pixels[y * size + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(alpha * 255f));
                }
            }
            texture.SetPixels32(pixels);
            texture.Apply();
            return texture;
        }

        static Texture2D Checker(int size, int cell)
        {
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            Color red = Palette.PizzeriaRed;
            Color white = Palette.Tablecloth;
            Color mixed = Color.Lerp(red, white, 0.5f);
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    bool column = (x / cell) % 2 == 0;
                    bool row = (y / cell) % 2 == 0;
                    texture.SetPixel(x, y, column && row ? red : column || row ? mixed : white);
                }
            }
            texture.Apply();
            return texture;
        }

        static Texture2D Disc(int size)
        {
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
            float half = size * 0.5f;
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float distance = new Vector2(x + 0.5f - half, y + 0.5f - half).magnitude - (half - 1f);
                    texture.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.Clamp01(0.5f - distance)));
                }
            }
            texture.Apply();
            return texture;
        }
    }
}
