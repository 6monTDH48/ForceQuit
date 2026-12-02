using System.IO;
using System.Text;
using ForceQuit.Core;
using ForceQuit.Progression;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace ForceQuit.Editor
{
    public static class BeigeLook
    {
        const string MaterialFolder = "Assets/_Project/Art/Materials/";
        const string TextureFolder = "Assets/_Project/Art/Textures/";
        const string GameScenePath = "Assets/_Project/Scenes/Game.unity";
        const string ProfilePath = "Assets/_Project/Settings/Rendering/GameVolumeProfile.asset";
        const string RendererPath = "Assets/_Project/Settings/Rendering/PC_Renderer.asset";
        const string PipelinePath = "Assets/_Project/Settings/Rendering/PC_RPAsset.asset";
        const string FontPath = "Assets/_Project/Art/Fonts/Fredoka-Bold SDF.asset";
        const string SignMaterialPath = "Assets/_Project/Art/Fonts/Fredoka-Bold SDF Enseigne.mat";
        const int FrontSize = 512;
        const float FrontLeft = 0.16f;
        const float FrontBottom = 0.28f;
        const float FrontWidth = 0.68f;
        const float FrontHeight = 0.44f;

        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
        static readonly int ColorId = Shader.PropertyToID("_Color");
        static readonly int BaseMapId = Shader.PropertyToID("_BaseMap");
        static readonly int MainTexId = Shader.PropertyToID("_MainTex");
        static readonly int SmoothnessId = Shader.PropertyToID("_Smoothness");
        static readonly int MetallicId = Shader.PropertyToID("_Metallic");
        static readonly int EmissionColorId = Shader.PropertyToID("_EmissionColor");
        static readonly int EmissionMapId = Shader.PropertyToID("_EmissionMap");
        static readonly int OutlineColorId = Shader.PropertyToID("_OutlineColor");
        static readonly int OutlineWidthId = Shader.PropertyToID("_OutlineWidth");

        [MenuItem("FORCE QUIT/Appliquer le look Beige 1998 (valeurs de départ)")]
        static void ApplyFromMenu()
        {
            Debug.Log(Apply());
        }

        public static string Apply()
        {
            var report = new StringBuilder();
            report.AppendLine(ApplyMaterials());
            report.AppendLine(ApplyRenderer());
            report.AppendLine(ApplyVolume());
            report.AppendLine(ApplyData());
            report.AppendLine(ApplyScene());
            AssetDatabase.SaveAssets();
            return report.ToString().TrimEnd();
        }

        public static string ApplyMaterials()
        {
            WriteRackFront();
            Surface("M_Rack", Palette.Plastic, 0.3f);
            Surface("M_Wall", Palette.PlasticShade, 0.25f);
            Surface("M_RackBlade", Palette.PlasticShade, 0.3f);
            Material front = Surface("M_RackFront", Color.white, 0.3f, 0f, Color.white, 1.6f);
            front.SetTexture(BaseMapId, Load<Texture2D>(TextureFolder + "T_RackFront_Base.png"));
            front.SetTexture(MainTexId, Load<Texture2D>(TextureFolder + "T_RackFront_Base.png"));
            front.SetTexture(EmissionMapId, Load<Texture2D>(TextureFolder + "T_RackFront_Emission.png"));
            Glass("M_RackGlass", Palette.Reflective, 0.14f, 0.92f);
            Glass("M_RackGlassCracked", Palette.Tablecloth, 0.32f, 0.6f);
            Surface("M_RackStatus", Palette.InkSoft, 0.5f, 0f, Palette.Phosphor, 1.6f);
            Surface("M_RackStatusDead", Palette.InkSoft, 0.4f);
            Surface("M_Floor", Palette.Carpet, 0.05f);
            Surface("M_FloorMarking", Color.Lerp(Palette.Carpet, Palette.Ink, 0.12f), 0.05f);
            Surface("M_Ceiling", Palette.PlasticShade, 0.15f);
            Surface("M_CeilingLight", Palette.Neon, 0.2f, 0f, Palette.Neon, 3f);
            Surface("M_CableTray", Palette.InkSoft, 0.35f);
            Surface("M_Office", Palette.PlasticAged, 0.3f);
            Surface("M_OfficeKeys", Palette.Plastic, 0.3f);
            Surface("M_Accueil", Palette.Tablecloth, 0.3f);
            Surface("M_Merchant", Palette.MarcoCoat, 0.2f);
            Surface("M_Screen", Palette.InkSoft, 0.95f, 0f, Palette.Phosphor, 1.2f);
            Surface("M_Thought", Palette.Tablecloth, 0.9f, 0f, Palette.Phosphor, 7f);
            Surface("M_Loot_Verre", Palette.Reflective, 0.95f, 0f, Palette.Reflective, 0.12f);
            Surface("M_Loot_Cuivre", Palette.Copper, 0.75f, 0.85f, Palette.Copper, 0.15f);
            Surface("M_Loot_Puce", Palette.Gold, 0.8f, 0.9f, Palette.Gold, 0.2f);
            Surface("M_Loot_Barrette", Palette.Circuit, 0.8f, 0.2f, Palette.Gold, 0.12f);
            Surface("M_Loot_GPU", Palette.Circuit, 0.8f, 0.3f, Palette.Gold, 0.3f);
            Material sparks = Load<Material>(MaterialFolder + "FX/M_FX_Sparks.mat");
            sparks.SetColor(BaseColorId, Hdr(Color.white, 1.8f));
            EditorUtility.SetDirty(sparks);
            Material shards = Load<Material>(MaterialFolder + "FX/M_FX_Shards.mat");
            shards.SetColor(BaseColorId, new Color(1f, 1f, 1f, 0.85f));
            EditorUtility.SetDirty(shards);
            return "matériaux : 26 recolorés avec la palette, façade des lames redessinée en " + FrontSize + " px";
        }

        public static string ApplyRenderer()
        {
            var data = Load<UniversalRendererData>(RendererPath);
            string ssao = "absente";
            foreach (ScriptableRendererFeature feature in data.rendererFeatures)
            {
                if (feature == null || feature.GetType().Name != "ScreenSpaceAmbientOcclusion") continue;
                var serialized = new SerializedObject(feature);
                serialized.FindProperty("m_Settings.Intensity").floatValue = 0.6f;
                serialized.FindProperty("m_Settings.Radius").floatValue = 0.35f;
                serialized.FindProperty("m_Settings.DirectLightingStrength").floatValue = 0.25f;
                serialized.ApplyModifiedPropertiesWithoutUndo();
                feature.SetActive(true);
                EditorUtility.SetDirty(feature);
                ssao = "intensité 0,6, rayon 0,35, lumière directe 0,25";
            }
            EditorUtility.SetDirty(data);
            var pipeline = Load<UniversalRenderPipelineAsset>(PipelinePath);
            pipeline.shadowCascadeCount = 3;
            pipeline.shadowDistance = 60f;
            EditorUtility.SetDirty(pipeline);
            return "rendu : SSAO " + ssao + " ; ombres " + pipeline.mainLightShadowmapResolution + ", 3 cascades, 60 m";
        }

        public static string ApplyVolume()
        {
            var profile = Load<VolumeProfile>(ProfilePath);
            var tonemapping = Override<Tonemapping>(profile);
            Set(tonemapping.mode, TonemappingMode.Neutral);
            var bloom = Override<Bloom>(profile);
            Set(bloom.threshold, 1f);
            Set(bloom.intensity, 0.45f);
            Set(bloom.scatter, 0.65f);
            Set(bloom.tint, Color.white);
            var adjustments = Override<ColorAdjustments>(profile);
            Set(adjustments.postExposure, 0f);
            Set(adjustments.contrast, 10f);
            Set(adjustments.saturation, 6f);
            var balance = Override<WhiteBalance>(profile);
            Set(balance.temperature, 6f);
            Set(balance.tint, -3f);
            var vignette = Override<Vignette>(profile);
            Set(vignette.color, Palette.Ink);
            Set(vignette.intensity, 0.22f);
            Set(vignette.smoothness, 0.45f);
            EditorUtility.SetDirty(profile);
            return "volume : Neutral, bloom 1 / 0,45 / 0,65, contraste +10, saturation +6, balance +6 / −3, vignette 0,22 / 0,45";
        }

        public static string ApplyData()
        {
            int count = 0;
            foreach (string guid in AssetDatabase.FindAssets("t:ToolDefinition"))
            {
                var tool = Load<ToolDefinition>(AssetDatabase.GUIDToAssetPath(guid));
                tool.accent = tool.tier <= 1 ? Palette.Plastic : Palette.PizzeriaRed;
                EditorUtility.SetDirty(tool);
                count++;
            }
            return "outils : " + count + " couleurs d'accent";
        }

        public static string ApplyScene()
        {
            Scene scene = SceneManager.GetActiveScene();
            if (scene.path != GameScenePath) return "scène : Game n'est pas la scène active, rien changé";
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogColor = Palette.Haze;
            RenderSettings.fogDensity = 0.006f;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = Palette.Bounce;
            RenderSettings.ambientEquatorColor = Color.Lerp(Palette.InkSoft, Palette.Bounce, 0.85f);
            RenderSettings.ambientGroundColor = Color.Lerp(Palette.InkSoft, Color.Lerp(Palette.Carpet, Palette.Bounce, 0.5f), 0.7f);
            Material sky = RenderSettings.skybox;
            if (sky != null)
            {
                sky.SetColor("_SkyTint", Palette.Bounce);
                sky.SetColor("_GroundColor", Palette.InkSoft);
                sky.SetFloat("_AtmosphereThickness", 0.6f);
                sky.SetFloat("_Exposure", 0.7f);
                EditorUtility.SetDirty(sky);
            }
            int aisle = 0;
            foreach (Light light in Object.FindObjectsByType<Light>(FindObjectsInactive.Include))
            {
                Undo.RecordObject(light, "Look Beige 1998");
                Transform parent = light.transform.parent;
                if (light.type == LightType.Directional)
                {
                    light.color = Palette.Tablecloth;
                    light.intensity = 1f;
                    light.shadows = LightShadows.Soft;
                    light.shadowStrength = 0.8f;
                }
                else if (parent != null && parent.name == "AisleLights")
                {
                    Undo.RecordObject(light.transform, "Look Beige 1998");
                    light.type = LightType.Spot;
                    light.transform.rotation = Quaternion.Euler(90f, 0f, 0f);
                    light.spotAngle = 160f;
                    light.innerSpotAngle = 80f;
                    light.range = 9f;
                    light.intensity = 7f;
                    light.color = Palette.Neon;
                    aisle++;
                }
                else if (parent != null && parent.GetComponent<ForceQuit.Gameplay.RitaThought>() != null)
                {
                    light.color = Palette.Phosphor;
                }
                else
                {
                    light.color = Palette.Neon;
                    light.intensity = 0.8f;
                }
                EditorUtility.SetDirty(light);
            }
            foreach (ParticleSystem system in Object.FindObjectsByType<ParticleSystem>(FindObjectsInactive.Include))
            {
                Undo.RecordObject(system, "Look Beige 1998");
                ParticleSystem.MainModule main = system.main;
                main.startColor = system.name == "Etincelles"
                    ? new ParticleSystem.MinMaxGradient(Palette.Spark)
                    : new ParticleSystem.MinMaxGradient(Palette.WithAlpha(Palette.Tablecloth, 0.9f));
                EditorUtility.SetDirty(system);
            }
            Material sign = SignMaterial();
            foreach (TextMeshPro text in Object.FindObjectsByType<TextMeshPro>(FindObjectsInactive.Include))
            {
                Undo.RecordObject(text, "Look Beige 1998");
                text.color = Palette.PizzeriaRed;
                text.fontSharedMaterial = sign;
                EditorUtility.SetDirty(text);
            }
            Material wall = Load<Material>(MaterialFolder + "M_Wall.mat");
            Material accueil = Load<Material>(MaterialFolder + "M_Accueil.mat");
            int walls = AssignChildren("BaselineSet/Shell", "Wall", wall) + AssignChildren("BaselineSet/Racks", "RackBack", wall);
            Assign(GameObject.Find("Hall/Accueil/Revendeur/Comptoir"), accueil);
            Assign(GameObject.Find("Hall/Accueil/Boutique/Borne"), accueil);
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            return "scène : brouillard Brume 0,006, ambiance chaude, " + aisle + " néons d'allée blancs, " + walls + " murs et dos de baies, accueil en blanc nappe, enseignes rouges";
        }

        static int AssignChildren(string path, string prefix, Material material)
        {
            GameObject root = GameObject.Find(path);
            if (root == null) return 0;
            int count = 0;
            foreach (Transform child in root.transform)
            {
                if (!child.name.StartsWith(prefix)) continue;
                Assign(child.gameObject, material);
                count++;
            }
            return count;
        }

        static void Assign(GameObject target, Material material)
        {
            if (target == null || !target.TryGetComponent(out MeshRenderer renderer)) return;
            Undo.RecordObject(renderer, "Look Beige 1998");
            renderer.sharedMaterial = material;
            EditorUtility.SetDirty(renderer);
        }

        static Material SignMaterial()
        {
            var material = AssetDatabase.LoadAssetAtPath<Material>(SignMaterialPath);
            if (material == null)
            {
                material = new Material(Load<TMP_FontAsset>(FontPath).material);
                AssetDatabase.CreateAsset(material, SignMaterialPath);
            }
            material.SetColor(OutlineColorId, Palette.Tablecloth);
            material.SetFloat(OutlineWidthId, 0.22f);
            material.EnableKeyword(ShaderUtilities.Keyword_Outline);
            EditorUtility.SetDirty(material);
            return material;
        }

        static Material Surface(string name, Color color, float smoothness, float metallic = 0f, Color emission = default, float intensity = 0f)
        {
            string path = MaterialFolder + name + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material == null)
            {
                material = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(material, path);
            }
            material.SetColor(BaseColorId, color);
            material.SetColor(ColorId, color);
            material.SetFloat(SmoothnessId, smoothness);
            material.SetFloat(MetallicId, metallic);
            bool emissive = intensity > 0f;
            material.SetColor(EmissionColorId, emissive ? Hdr(emission, intensity) : Color.black);
            if (emissive) material.EnableKeyword("_EMISSION");
            else material.DisableKeyword("_EMISSION");
            material.globalIlluminationFlags = emissive ? MaterialGlobalIlluminationFlags.BakedEmissive : MaterialGlobalIlluminationFlags.EmissiveIsBlack;
            EditorUtility.SetDirty(material);
            return material;
        }

        static void Glass(string name, Color color, float alpha, float smoothness)
        {
            Surface(name, Palette.WithAlpha(color, alpha), smoothness);
        }

        static Color Hdr(Color color, float intensity)
        {
            Color linear = color.linear * intensity;
            return new Color(Mathf.LinearToGammaSpace(linear.r), Mathf.LinearToGammaSpace(linear.g), Mathf.LinearToGammaSpace(linear.b), 1f);
        }

        static void Set<T>(VolumeParameter<T> parameter, T value)
        {
            parameter.overrideState = true;
            parameter.value = value;
        }

        static T Override<T>(VolumeProfile profile) where T : VolumeComponent
        {
            if (!profile.TryGet(out T component))
            {
                component = profile.Add<T>();
                component.name = typeof(T).Name;
                component.hideFlags = HideFlags.HideInInspector | HideFlags.HideInHierarchy;
                AssetDatabase.AddObjectToAsset(component, profile);
            }
            component.active = true;
            EditorUtility.SetDirty(component);
            return component;
        }

        static T Load<T>(string path) where T : Object
        {
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            if (asset == null) throw new FileNotFoundException("Asset introuvable : " + path);
            return asset;
        }

        static void WriteRackFront()
        {
            var albedo = new Color32[FrontSize * FrontSize];
            var glow = new Color32[FrontSize * FrontSize];
            Fill(albedo, 0f, 0f, 1f, 1f, Palette.Plastic);
            Fill(glow, 0f, 0f, 1f, 1f, Color.black);
            Face(albedo, 0f, 0f, FrontWidth, FrontHeight, Palette.InkSoft);
            Face(albedo, 0.006f, 0.006f, FrontWidth - 0.012f, FrontHeight - 0.012f, Palette.PlasticShade);
            Face(albedo, 0.02f, 0.02f, FrontWidth - 0.04f, FrontHeight - 0.04f, Palette.Plastic);
            for (int i = 0; i < 2; i++)
            {
                float y = FrontHeight - 0.1f - i * 0.075f;
                Face(albedo, 0.05f, y, 0.24f, 0.058f, Palette.PlasticShade);
                Face(albedo, 0.054f, y + 0.004f, 0.232f, 0.05f, Palette.PlasticAged);
                Face(albedo, 0.08f, y + 0.022f, 0.15f, 0.008f, Palette.InkSoft);
                Face(albedo, 0.25f, y + 0.017f, 0.022f, 0.016f, Palette.PlasticShade);
            }
            Face(albedo, 0.05f, 0.15f, 0.14f, 0.04f, Palette.PlasticShade);
            Face(albedo, 0.054f, 0.154f, 0.132f, 0.032f, Palette.PlasticAged);
            Face(albedo, 0.07f, 0.167f, 0.1f, 0.006f, Palette.InkSoft);
            Face(albedo, 0.05f, 0.05f, 0.1f, 0.05f, Palette.Tablecloth);
            Face(albedo, 0.05f, 0.088f, 0.1f, 0.012f, Palette.PizzeriaRed);
            Face(albedo, 0.06f, 0.065f, 0.06f, 0.005f, Palette.InkSoft);
            for (int i = 0; i < 9; i++) Face(albedo, 0.34f, 0.07f + i * 0.033f, 0.22f, 0.013f, Palette.InkSoft);
            for (int i = 0; i < 4; i++)
            {
                float y = 0.3f - i * 0.038f;
                Face(albedo, 0.6f, y, 0.022f, 0.022f, Palette.InkSoft);
                if (i == 2) continue;
                Face(glow, 0.604f, y + 0.004f, 0.014f, 0.014f, Palette.Phosphor);
                Face(albedo, 0.604f, y + 0.004f, 0.014f, 0.014f, Palette.Lcd);
            }
            Face(albedo, 0.596f, 0.06f, 0.03f, 0.03f, Palette.PlasticShade);
            Face(albedo, 0.601f, 0.065f, 0.02f, 0.02f, Palette.InkSoft);
            WritePng(TextureFolder + "T_RackFront_Base.png", albedo);
            WritePng(TextureFolder + "T_RackFront_Emission.png", glow);
        }

        static void Face(Color32[] pixels, float x, float y, float width, float height, Color color)
        {
            Fill(pixels, FrontLeft + x, FrontBottom + y, width, height, color);
        }

        static void Fill(Color32[] pixels, float x, float y, float width, float height, Color color)
        {
            Color32 packed = color;
            int x0 = Mathf.Clamp(Mathf.RoundToInt(x * FrontSize), 0, FrontSize);
            int y0 = Mathf.Clamp(Mathf.RoundToInt(y * FrontSize), 0, FrontSize);
            int x1 = Mathf.Clamp(Mathf.RoundToInt((x + width) * FrontSize), 0, FrontSize);
            int y1 = Mathf.Clamp(Mathf.RoundToInt((y + height) * FrontSize), 0, FrontSize);
            for (int row = y0; row < y1; row++)
                for (int column = x0; column < x1; column++)
                    pixels[row * FrontSize + column] = packed;
        }

        static void WritePng(string path, Color32[] pixels)
        {
            var texture = new Texture2D(FrontSize, FrontSize, TextureFormat.RGBA32, false);
            texture.SetPixels32(pixels);
            texture.Apply();
            File.WriteAllBytes(path, texture.EncodeToPNG());
            Object.DestroyImmediate(texture);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            if (AssetImporter.GetAtPath(path) is TextureImporter importer)
            {
                importer.sRGBTexture = true;
                importer.mipmapEnabled = true;
                importer.anisoLevel = 8;
                importer.maxTextureSize = FrontSize;
                importer.SaveAndReimport();
            }
        }
    }
}
