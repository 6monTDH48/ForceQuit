using ForceQuit.Save;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace ForceQuit.Editor
{
    public static class QualityPresetBuilder
    {
        public const string SourceAsset = "Assets/_Project/Settings/Rendering/PC_RPAsset.asset";
        public const string SourceRenderer = "Assets/_Project/Settings/Rendering/PC_Renderer.asset";
        public const string LowAsset = "Assets/_Project/Settings/Rendering/PC_Basse_RPAsset.asset";
        public const string LowRenderer = "Assets/_Project/Settings/Rendering/PC_Basse_Renderer.asset";
        public const string SourceLevel = "PC";
        public const string LowLevel = "PC Basse";
        const string DefaultsPath = "Assets/_Project/Data/Save/Resources/SettingsDefaults.asset";

        [MenuItem("FORCE QUIT/Créer le préréglage de qualité basse")]
        static void BuildFromMenu()
        {
            Debug.Log(Build());
        }

        public static string Build()
        {
            if (AssetDatabase.LoadAssetAtPath<UniversalRendererData>(LowRenderer) == null && !AssetDatabase.CopyAsset(SourceRenderer, LowRenderer)) return "copie du renderer impossible";
            var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(LowRenderer);
            int disabled = 0;
            foreach (ScriptableRendererFeature feature in renderer.rendererFeatures)
            {
                if (feature == null || feature.GetType().Name != "ScreenSpaceAmbientOcclusion") continue;
                feature.SetActive(false);
                EditorUtility.SetDirty(feature);
                disabled++;
            }
            EditorUtility.SetDirty(renderer);

            if (AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(LowAsset) == null && !AssetDatabase.CopyAsset(SourceAsset, LowAsset)) return "copie de l'asset de rendu impossible";
            var asset = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(LowAsset);
            var pipeline = new SerializedObject(asset);
            SerializedProperty renderers = pipeline.FindProperty("m_RendererDataList");
            renderers.arraySize = 1;
            renderers.GetArrayElementAtIndex(0).objectReferenceValue = renderer;
            pipeline.FindProperty("m_DefaultRendererIndex").intValue = 0;
            pipeline.FindProperty("m_MainLightShadowmapResolution").intValue = 1024;
            pipeline.FindProperty("m_AdditionalLightsShadowmapResolution").intValue = 1024;
            pipeline.FindProperty("m_ShadowDistance").floatValue = 35f;
            pipeline.FindProperty("m_ShadowCascadeCount").intValue = 2;
            pipeline.FindProperty("m_SoftShadowQuality").intValue = 1;
            pipeline.FindProperty("m_EnableLODCrossFade").boolValue = false;
            pipeline.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(asset);

            Object quality = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0];
            var settings = new SerializedObject(quality);
            SerializedProperty levels = settings.FindProperty("m_QualitySettings");
            int source = IndexOf(levels, SourceLevel);
            if (source < 0) return "niveau de qualité " + SourceLevel + " introuvable";
            int low = IndexOf(levels, LowLevel);
            if (low < 0)
            {
                levels.InsertArrayElementAtIndex(source);
                levels.MoveArrayElement(source, levels.arraySize - 1);
                low = levels.arraySize - 1;
            }
            SerializedProperty level = levels.GetArrayElementAtIndex(low);
            level.FindPropertyRelative("name").stringValue = LowLevel;
            level.FindPropertyRelative("customRenderPipeline").objectReferenceValue = asset;
            level.FindPropertyRelative("lodBias").floatValue = 1f;
            level.FindPropertyRelative("anisotropicTextures").intValue = 1;
            level.FindPropertyRelative("enableLODCrossFade").boolValue = false;
            settings.ApplyModifiedPropertiesWithoutUndo();

            var defaults = AssetDatabase.LoadAssetAtPath<SettingsDefaults>(DefaultsPath);
            if (defaults != null)
            {
                defaults.qualityPresets = new[]
                {
                    new QualityPreset { level = LowLevel, label = "Basse" },
                    new QualityPreset { level = SourceLevel, label = "Haute" },
                };
                EditorUtility.SetDirty(defaults);
            }
            AssetDatabase.SaveAssets();
            return "niveaux " + string.Join(" / ", QualitySettings.names) + " ; SSAO coupée " + disabled + " ; courant " + QualitySettings.names[QualitySettings.GetQualityLevel()];
        }

        static int IndexOf(SerializedProperty levels, string name)
        {
            for (int i = 0; i < levels.arraySize; i++)
            {
                if (levels.GetArrayElementAtIndex(i).FindPropertyRelative("name").stringValue == name) return i;
            }
            return -1;
        }
    }
}
