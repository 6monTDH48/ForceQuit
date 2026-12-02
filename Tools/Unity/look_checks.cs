var lines = new System.Collections.Generic.List<string>();
int fails = 0;
var inv = System.Globalization.CultureInfo.InvariantCulture;
System.Action<bool, string> check = (ok, label) => { lines.Add((ok ? "   ok     " : "   ÉCHEC  ") + label); if (!ok) fails++; };
System.Func<UnityEngine.Color, string> hex = c => UnityEngine.ColorUtility.ToHtmlStringRGB(c);
System.Func<float, string> num = f => f.ToString("0.###", inv);
var palette = typeof(ForceQuit.Core.Palette);
System.Func<string, UnityEngine.Color> pal = n => (UnityEngine.Color)palette.GetField(n).GetValue(null);
System.Func<UnityEngine.Color, float> luma = c => 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;
System.Func<UnityEngine.Color, bool> greenish = c => c.g > c.r * 1.3f && c.g > c.b * 1.3f && c.g > 0.05f;
System.Func<string, UnityEngine.Material> mat = n => UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.Material>("Assets/_Project/Art/Materials/" + n + ".mat");

string bible = System.IO.File.ReadAllText(System.IO.Path.Combine(UnityEngine.Application.dataPath, "../ArtDirection/bible.md"));
var rows = new System.Text.RegularExpressions.Regex("`#([0-9A-Fa-f]{6})`\\s*\\|\\s*`(\\w+)`").Matches(bible);
var gaps = new System.Collections.Generic.List<string>();
foreach (System.Text.RegularExpressions.Match m in rows)
{
    var field = palette.GetField(m.Groups[2].Value);
    if (field == null) { gaps.Add(m.Groups[2].Value + " absente"); continue; }
    string actual = hex((UnityEngine.Color)field.GetValue(null));
    if (actual != m.Groups[1].Value.ToUpperInvariant()) gaps.Add(m.Groups[2].Value + " " + actual + " au lieu de " + m.Groups[1].Value);
}
check(rows.Count >= 32 && gaps.Count == 0, "Palette.cs = bible, section 2 : " + rows.Count + " couleurs" + (gaps.Count > 0 ? ", écarts : " + string.Join(", ", gaps) : ""));

System.Func<string, string, bool> baseIs = (n, p) => mat(n) != null && hex(mat(n).GetColor("_BaseColor")) == hex(pal(p));
check(baseIs("M_Rack", "Plastic") && baseIs("M_RackBlade", "PlasticShade") && baseIs("M_Wall", "PlasticShade") && baseIs("M_Ceiling", "PlasticShade"), "baies en beige plastique, lames, murs et plafond en beige ombré");
check(baseIs("M_Floor", "Carpet"), "sol en moquette gris-bleu");
var glass = mat("M_RackGlass").GetColor("_BaseColor");
float gh, gs, gv; UnityEngine.Color.RGBToHSV(glass, out gh, out gs, out gv);
check(glass.a <= 0.3f && gs <= 0.1f, "vitres incolores (alpha " + num(glass.a) + ", saturation " + num(gs) + ")");
var neon = mat("M_CeilingLight").GetColor("_EmissionColor").linear;
float nh, ns, nv; UnityEngine.Color.RGBToHSV(mat("M_CeilingLight").GetColor("_EmissionColor"), out nh, out ns, out nv);
check(mat("M_CeilingLight").IsKeywordEnabled("_EMISSION") && ns <= 0.1f && neon.maxColorComponent >= 2f && neon.maxColorComponent <= 3.05f, "néons blancs émissifs, intensité " + num(neon.maxColorComponent) + " (2 à 3)");
var led = mat("M_RackStatus").GetColor("_EmissionColor").linear;
check(mat("M_RackStatus").IsKeywordEnabled("_EMISSION") && greenish(led) && led.maxColorComponent < 2f, "voyants en vert phosphore sous l'intensité HDR 2 (" + num(led.maxColorComponent) + ")");
var screen = mat("M_Screen").GetColor("_EmissionColor").linear;
var thought = mat("M_Thought").GetColor("_EmissionColor").linear;
check(greenish(screen) && greenish(thought) && thought.maxColorComponent >= 4f * screen.maxColorComponent, "pensée au moins 4 fois plus lumineuse que les écrans (" + num(thought.maxColorComponent / screen.maxColorComponent) + " fois)");
check(baseIs("M_Loot_Puce", "Gold") && baseIs("M_Loot_Cuivre", "Copper") && baseIs("M_Loot_Barrette", "Circuit") && baseIs("M_Loot_GPU", "Circuit") && baseIs("M_Loot_Verre", "Reflective"), "butin en or, cuivre, vert circuit et verre incolore");
check(baseIs("M_Accueil", "Tablecloth") && baseIs("M_Merchant", "MarcoCoat") && greenish(screen), "revendeur et borne : comptoir et borne blanc nappe, revendeur brun-gris, écran phosphore");

var greens = new System.Collections.Generic.List<string>();
var darks = new System.Collections.Generic.List<string>();
var allowed = new System.Collections.Generic.HashSet<string> { "M_RackStatus", "M_Screen", "M_Thought" };
foreach (var guid in UnityEditor.AssetDatabase.FindAssets("t:Material", new[] { "Assets/_Project/Art/Materials" }))
{
    var m = UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.Material>(UnityEditor.AssetDatabase.GUIDToAssetPath(guid));
    if (m.HasProperty("_EmissionColor") && m.IsKeywordEnabled("_EMISSION") && greenish(m.GetColor("_EmissionColor")) && !allowed.Contains(m.name)) greens.Add(m.name);
    if (m.HasProperty("_BaseColor") && m.shader.name == "Universal Render Pipeline/Lit" && luma(m.GetColor("_BaseColor")) < luma(pal("Ink")) - 0.005f && hex(m.GetColor("_BaseColor")) != hex(pal("TubeDark"))) darks.Add(m.name);
}
check(greens.Count == 0, "vert lumineux réservé à RITA : voyants, écrans, pensée" + (greens.Count > 0 ? " ; aussi : " + string.Join(", ", greens) : ""));
check(darks.Count == 0, "aucune matière plus sombre que l'encre, hors fond de tube cathodique TubeDark (bible, section 2)" + (darks.Count > 0 ? " : " + string.Join(", ", darks) : ""));

var profile = UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.VolumeProfile>("Assets/_Project/Settings/Rendering/GameVolumeProfile.asset");
UnityEngine.Rendering.Universal.Tonemapping tm; profile.TryGet(out tm);
UnityEngine.Rendering.Universal.Bloom bloom; profile.TryGet(out bloom);
UnityEngine.Rendering.Universal.ColorAdjustments ca; profile.TryGet(out ca);
UnityEngine.Rendering.Universal.WhiteBalance wb; profile.TryGet(out wb);
UnityEngine.Rendering.Universal.Vignette vig; profile.TryGet(out vig);
check(tm != null && tm.active && tm.mode.overrideState && tm.mode.value == UnityEngine.Rendering.Universal.TonemappingMode.Neutral, "tonemapping Neutral");
check(bloom != null && bloom.active && bloom.threshold.overrideState && UnityEngine.Mathf.Approximately(bloom.threshold.value, 1f) && UnityEngine.Mathf.Approximately(bloom.intensity.value, 0.45f) && UnityEngine.Mathf.Approximately(bloom.scatter.value, 0.65f) && bloom.tint.value == UnityEngine.Color.white, "bloom : seuil 1, intensité 0,45, dispersion 0,65, teinte blanche");
check(ca != null && ca.active && ca.contrast.overrideState && UnityEngine.Mathf.Approximately(ca.contrast.value, 10f) && UnityEngine.Mathf.Approximately(ca.saturation.value, 6f) && UnityEngine.Mathf.Approximately(ca.postExposure.value, 0f), "Color Adjustments : exposition 0, contraste +10, saturation +6");
check(wb != null && wb.active && wb.temperature.overrideState && UnityEngine.Mathf.Approximately(wb.temperature.value, 6f) && UnityEngine.Mathf.Approximately(wb.tint.value, -3f), "White Balance : température +6, teinte −3");
check(vig != null && vig.active && UnityEngine.Mathf.Approximately(vig.intensity.value, 0.22f) && UnityEngine.Mathf.Approximately(vig.smoothness.value, 0.45f) && hex(vig.color.value) == hex(pal("Ink")), "vignette 0,22 / 0,45 couleur encre, jamais noire");

var rendererData = UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.Universal.UniversalRendererData>("Assets/_Project/Settings/Rendering/PC_Renderer.asset");
string ssao = "absente";
foreach (var feature in rendererData.rendererFeatures)
{
    if (feature == null || feature.GetType().Name != "ScreenSpaceAmbientOcclusion") continue;
    var so = new UnityEditor.SerializedObject(feature);
    ssao = (feature.isActive ? "active" : "inactive") + ", intensité " + num(so.FindProperty("m_Settings.Intensity").floatValue) + ", rayon " + num(so.FindProperty("m_Settings.Radius").floatValue) + ", lumière directe " + num(so.FindProperty("m_Settings.DirectLightingStrength").floatValue);
}
check(ssao == "active, intensité 0.6, rayon 0.35, lumière directe 0.25", "SSAO : " + ssao);

var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
if (scene.path != "Assets/_Project/Scenes/Game.unity") { check(false, "la scène Game doit être ouverte (scène active : " + scene.path + ")"); }
else
{
    check(UnityEngine.RenderSettings.fog && UnityEngine.RenderSettings.fogMode == UnityEngine.FogMode.ExponentialSquared && UnityEngine.Mathf.Approximately(UnityEngine.RenderSettings.fogDensity, 0.006f) && hex(UnityEngine.RenderSettings.fogColor) == hex(pal("Haze")), "brouillard exponentiel au carré, couleur Brume, densité " + num(UnityEngine.RenderSettings.fogDensity));
    var sky = UnityEngine.RenderSettings.ambientSkyColor; var eq = UnityEngine.RenderSettings.ambientEquatorColor;
    check(UnityEngine.RenderSettings.ambientMode == UnityEngine.Rendering.AmbientMode.Trilight && sky.r > sky.b && eq.r > eq.b, "ambiance chaude (ciel #" + hex(sky) + ", horizon #" + hex(eq) + ")");
    int aisle = 0, aisleNeon = 0;
    var greenLights = new System.Collections.Generic.List<string>();
    foreach (var l in UnityEngine.Object.FindObjectsByType<UnityEngine.Light>(UnityEngine.FindObjectsInactive.Include))
    {
        bool fromThought = l.GetComponentInParent<ForceQuit.Gameplay.RitaThought>(true) != null;
        if (greenish(l.color) != fromThought) greenLights.Add(l.name);
        if (l.transform.parent == null || l.transform.parent.name != "AisleLights") continue;
        aisle++;
        if (hex(l.color) == hex(pal("Neon")) && l.type == UnityEngine.LightType.Spot) aisleNeon++;
    }
    check(aisle > 0 && aisleNeon == aisle, "néons d'allée blancs, tournés vers le sol : " + aisleNeon + " sur " + aisle);
    check(greenLights.Count == 0, "seule la pensée éclaire en vert" + (greenLights.Count > 0 ? " ; écarts : " + string.Join(", ", greenLights) : ""));
    int signs = 0, redSigns = 0;
    foreach (var t in UnityEngine.Object.FindObjectsByType<TMPro.TextMeshPro>(UnityEngine.FindObjectsInactive.Include)) { signs++; if (hex(t.color) == hex(pal("PizzeriaRed"))) redSigns++; }
    check(signs > 0 && redSigns == signs, "enseignes en rouge pizzeria : " + redSigns + " sur " + signs);
}
return string.Join("\n", lines) + "\n   bilan édition : " + lines.Count + " vérifications, " + fails + " échecs";
