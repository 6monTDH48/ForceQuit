using System.Collections.Generic;
using System.IO;
using ForceQuit.Audio;
using ForceQuit.Core;
using ForceQuit.Gameplay;
using ForceQuit.UI;
using TMPro;
using Unity.Cinemachine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace ForceQuit.Editor
{
    public static class MenuSceneBuilder
    {
        const string GamePath = "Assets/_Project/Scenes/Game.unity";
        const string MenuPath = "Assets/_Project/Scenes/MainMenu.unity";
        const string BootPath = "Assets/_Project/Scenes/Boot.unity";
        const string GameProfilePath = "Assets/_Project/Settings/Rendering/GameVolumeProfile.asset";
        const string MenuProfilePath = "Assets/_Project/Settings/Rendering/MenuVolumeProfile.asset";
        const string TuningPath = "Assets/_Project/Data/UI/MenuBackdropTuning.asset";
        const string Materials = "Assets/_Project/Art/Materials/";
        const string SignMaterialPath = "Assets/_Project/Art/Fonts/Fredoka-Bold SDF Enseigne.mat";
        const string FontPath = "Assets/_Project/Art/Fonts/Fredoka-Bold SDF.asset";
        const float KeepUntilZ = 9f;
        const float ScreenZ = 10.4f;

        [MenuItem("FORCE QUIT/Construire le boot, le menu et la pause")]
        public static void BuildFromMenu()
        {
            Debug.Log(BuildAll());
        }

        public static string BuildAll(bool discardGameChanges = false)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return "ERREUR : Play Mode actif";
            Scene active = SceneManager.GetActiveScene();
            if (active.path == GamePath && active.isDirty && !discardGameChanges) return "ERREUR : la scène Game a des changements non enregistrés";
            Scene game = EditorSceneManager.OpenScene(GamePath, OpenSceneMode.Single);
            string menu = BuildMenu(game);
            string boot = BuildBoot(game);
            string pause = AddPause(game);
            return menu + " | " + boot + " | " + pause;
        }

        static string BuildMenu(Scene game)
        {
            var look = new LookCopy();
            Scene menu = EditorSceneManager.OpenScene(MenuPath, OpenSceneMode.Additive);
            foreach (GameObject root in menu.GetRootGameObjects()) Object.DestroyImmediate(root);

            GameObject baseline = Copy(game, "BaselineSet", menu);
            GameObject racks = Copy(game, "Hall/Baies", menu);
            GameObject sun = Copy(game, "Key Light", menu);
            Strip(baseline);
            Strip(racks);
            Trim(baseline.transform.Find("CeilingLights"));
            Trim(baseline.transform.Find("FloorMarkings"));
            Trim(baseline.transform.Find("AisleLights"));
            Trim(baseline.transform.Find("Racks"));
            Trim(racks.transform);
            int rackCount = racks.transform.childCount;

            SceneManager.SetActiveScene(menu);
            look.Apply(sun.GetComponent<Light>());

            MenuBackdropTuning tuning = Tuning();
            var cameraGo = new GameObject("Main Camera") { tag = "MainCamera" };
            var camera = cameraGo.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.Skybox;
            camera.nearClipPlane = 0.05f;
            camera.farClipPlane = 120f;
            camera.fieldOfView = 45f;
            UniversalAdditionalCameraData cameraData = camera.GetUniversalAdditionalCameraData();
            cameraData.renderPostProcessing = true;
            cameraData.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            cameraData.antialiasingQuality = AntialiasingQuality.High;
            cameraGo.AddComponent<AudioListener>();
            cameraGo.AddComponent<CinemachineBrain>().IgnoreTimeScale = true;

            var rig = new GameObject("MenuCamera");
            var virtualCamera = rig.AddComponent<CinemachineCamera>();
            LensSettings lens = virtualCamera.Lens;
            lens.FieldOfView = 45f;
            lens.NearClipPlane = 0.05f;
            lens.FarClipPlane = 120f;
            virtualCamera.Lens = lens;
            rig.transform.position = tuning.dollyFrom;
            rig.transform.rotation = Quaternion.LookRotation(tuning.lookAt - tuning.dollyFrom);

            var volume = new GameObject("Global Volume").AddComponent<Volume>();
            volume.isGlobal = true;
            volume.sharedProfile = MenuProfile(Vector3.Distance(Vector3.Lerp(tuning.dollyFrom, tuning.dollyTo, 0.5f), tuning.lookAt));

            RitaScreen screen = BuildScreen();

            var leds = new List<Renderer>();
            foreach (Transform rack in racks.transform)
            {
                Transform status = rack.Find("Status");
                if (status != null && status.TryGetComponent(out Renderer led)) leds.Add(led);
            }
            var lights = new List<Light>(baseline.transform.Find("AisleLights").GetComponentsInChildren<Light>());
            var strips = new List<Renderer>(baseline.transform.Find("CeilingLights").GetComponentsInChildren<Renderer>());

            var backdropGo = new GameObject("MenuBackdrop");
            var backdrop = backdropGo.AddComponent<MenuBackdrop>();
            backdrop.Setup(tuning, rig.transform, leds.ToArray(),
                AssetDatabase.LoadAssetAtPath<Material>(Materials + "M_RackStatus.mat"),
                AssetDatabase.LoadAssetAtPath<Material>(Materials + "M_RackStatusDead.mat"),
                lights.ToArray(), strips.ToArray(), screen.Face, screen.LeftEye, screen.RightEye, screen.MouthLeft, screen.MouthRight, screen.Glow);
            EditorUtility.SetDirty(backdrop);

            var music = new GameObject("Musique").AddComponent<AudioSource>();
            music.loop = true;
            music.playOnAwake = true;
            music.spatialBlend = 0f;
            var audioConfig = AssetDatabase.LoadAssetAtPath<AudioConfig>(MixerBuilder.ConfigPath);
            music.outputAudioMixerGroup = audioConfig != null ? audioConfig.music : null;

            var events = new GameObject("EventSystem");
            events.AddComponent<EventSystem>();
            events.AddComponent<InputSystemUIInputModule>();

            var screenGo = new GameObject("MainMenu");
            screenGo.AddComponent<MainMenuScreen>().Setup(backdrop);

            foreach (GameObject root in new[] { cameraGo, rig, volume.gameObject, screen.Root.gameObject, backdropGo, music.gameObject, events, screenGo })
            {
                if (root.scene != menu) SceneManager.MoveGameObjectToScene(root, menu);
            }

            EditorSceneManager.MarkSceneDirty(menu);
            bool saved = EditorSceneManager.SaveScene(menu);
            SceneManager.SetActiveScene(game);
            EditorSceneManager.CloseScene(menu, true);
            return "menu " + (saved ? "enregistré" : "NON ENREGISTRÉ") + " : " + rackCount + " baies, " + leds.Count + " voyants, " + lights.Count + " néons, " + strips.Count + " bandeaux";
        }

        static string BuildBoot(Scene game)
        {
            Scene boot = EditorSceneManager.OpenScene(BootPath, OpenSceneMode.Additive);
            foreach (GameObject root in boot.GetRootGameObjects()) Object.DestroyImmediate(root);
            var cameraGo = new GameObject("Camera");
            var camera = cameraGo.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Palette.Ink;
            camera.cullingMask = 0;
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;
            cameraGo.AddComponent<AudioListener>();
            var flow = new GameObject("Boot");
            flow.AddComponent<BootFlow>();
            SceneManager.MoveGameObjectToScene(cameraGo, boot);
            SceneManager.MoveGameObjectToScene(flow, boot);
            EditorSceneManager.MarkSceneDirty(boot);
            bool saved = EditorSceneManager.SaveScene(boot);
            SceneManager.SetActiveScene(game);
            EditorSceneManager.CloseScene(boot, true);
            return "boot " + (saved ? "enregistré" : "NON ENREGISTRÉ");
        }

        static string AddPause(Scene game)
        {
            GameObject systems = null;
            foreach (GameObject root in game.GetRootGameObjects())
            {
                if (root.name == "Systemes") systems = root;
            }
            if (systems == null) return "ERREUR : objet Systemes introuvable";
            Transform existing = systems.transform.Find("PauseMenu");
            if (existing == null)
            {
                var pause = new GameObject("PauseMenu");
                pause.transform.SetParent(systems.transform, false);
                pause.AddComponent<PauseMenu>();
            }
            EditorSceneManager.MarkSceneDirty(game);
            bool saved = EditorSceneManager.SaveScene(game);
            return "pause " + (existing == null ? "ajoutée" : "déjà là") + ", Game " + (saved ? "enregistrée" : "NON ENREGISTRÉE");
        }

        static GameObject Copy(Scene from, string path, Scene to)
        {
            Transform source = null;
            string[] parts = path.Split('/');
            foreach (GameObject root in from.GetRootGameObjects())
            {
                if (root.name == parts[0]) source = root.transform;
            }
            for (int i = 1; i < parts.Length && source != null; i++) source = source.Find(parts[i]);
            if (source == null) throw new FileNotFoundException("Objet introuvable dans Game : " + path);
            GameObject copy = Object.Instantiate(source.gameObject);
            copy.name = source.name;
            copy.transform.SetPositionAndRotation(source.position, source.rotation);
            SceneManager.MoveGameObjectToScene(copy, to);
            return copy;
        }

        static void Strip(GameObject root)
        {
            foreach (Rack rack in root.GetComponentsInChildren<Rack>(true)) Object.DestroyImmediate(rack);
            foreach (RackPart part in root.GetComponentsInChildren<RackPart>(true)) Object.DestroyImmediate(part);
            foreach (Rigidbody body in root.GetComponentsInChildren<Rigidbody>(true)) Object.DestroyImmediate(body);
            foreach (Collider collider in root.GetComponentsInChildren<Collider>(true)) Object.DestroyImmediate(collider);
        }

        static void Trim(Transform parent)
        {
            if (parent == null) return;
            var doomed = new List<GameObject>();
            foreach (Transform child in parent)
            {
                Renderer renderer = child.GetComponentInChildren<Renderer>();
                float z = renderer != null ? renderer.bounds.min.z : child.position.z;
                bool longPiece = renderer != null && renderer.bounds.size.z > 20f;
                if (z > KeepUntilZ && !longPiece) doomed.Add(child.gameObject);
            }
            foreach (GameObject go in doomed) Object.DestroyImmediate(go);
        }

        static MenuBackdropTuning Tuning()
        {
            var tuning = AssetDatabase.LoadAssetAtPath<MenuBackdropTuning>(TuningPath);
            if (tuning != null) return tuning;
            Directory.CreateDirectory(Path.GetDirectoryName(TuningPath));
            tuning = ScriptableObject.CreateInstance<MenuBackdropTuning>();
            AssetDatabase.CreateAsset(tuning, TuningPath);
            AssetDatabase.SaveAssets();
            return tuning;
        }

        static VolumeProfile MenuProfile(float focus)
        {
            var profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(MenuProfilePath);
            if (profile == null)
            {
                AssetDatabase.CopyAsset(GameProfilePath, MenuProfilePath);
                profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(MenuProfilePath);
            }
            if (!profile.TryGet(out DepthOfField depth))
            {
                depth = profile.Add<DepthOfField>();
                depth.name = "DepthOfField";
                AssetDatabase.AddObjectToAsset(depth, profile);
            }
            depth.active = true;
            depth.mode.Override(DepthOfFieldMode.Bokeh);
            depth.focusDistance.Override(focus);
            depth.focalLength.Override(50f);
            depth.aperture.Override(2.8f);
            EditorUtility.SetDirty(depth);
            EditorUtility.SetDirty(profile);
            AssetDatabase.SaveAssets();
            return profile;
        }

        sealed class RitaScreen
        {
            public Transform Root;
            public Renderer[] Face;
            public Transform LeftEye;
            public Transform RightEye;
            public Transform MouthLeft;
            public Transform MouthRight;
            public Light Glow;
        }

        static RitaScreen BuildScreen()
        {
            Material plastic = AssetDatabase.LoadAssetAtPath<Material>(Materials + "M_Rack.mat");
            Material wall = AssetDatabase.LoadAssetAtPath<Material>(Materials + "M_Wall.mat");
            Material tube = MakeMaterial("M_MenuTube", "Universal Render Pipeline/Lit", Palette.TubeDark, Palette.Phosphor * 0.035f, 0.7f);
            Material phosphor = MakeMaterial("M_MenuPhosphor", "Universal Render Pipeline/Unlit", Palette.Phosphor * 1.3f, Color.black, 0f);
            Material label = MakeMaterial("M_MenuLabel", "Universal Render Pipeline/Lit", Palette.PizzeriaRed, Color.black, 0.35f);

            var root = new GameObject("EcranRita").transform;
            Box("Coque", root, plastic, new Vector3(0f, 2.65f, ScreenZ + 0.5f), new Vector3(4.6f, 3.7f, 0.9f));
            Box("Socle", root, wall, new Vector3(0f, 0.4f, ScreenZ + 0.5f), new Vector3(3.8f, 0.8f, 0.8f));
            Quad("Tube", root, tube, new Vector3(0f, 2.7f, ScreenZ + 0.04f), new Vector2(3.9f, 2.8f));
            Box("Etiquette", root, label, new Vector3(0f, 1.05f, ScreenZ + 0.02f), new Vector3(1.5f, 0.38f, 0.04f));

            var signGo = new GameObject("Nom");
            signGo.transform.SetParent(root, false);
            signGo.transform.position = new Vector3(0f, 1.05f, ScreenZ - 0.005f);
            var sign = signGo.AddComponent<TextMeshPro>();
            sign.font = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(FontPath);
            Material signMaterial = AssetDatabase.LoadAssetAtPath<Material>(SignMaterialPath);
            if (signMaterial != null) sign.fontSharedMaterial = signMaterial;
            sign.text = "RITA";
            sign.fontSize = 3.2f;
            sign.color = Palette.Tablecloth;
            sign.alignment = TextAlignmentOptions.Center;
            sign.rectTransform.sizeDelta = new Vector2(1.5f, 0.38f);

            Transform face = new GameObject("Visage").transform;
            face.SetParent(root, false);
            face.position = new Vector3(0f, 2.7f, ScreenZ);
            Transform left = Quad("OeilGauche", face, phosphor, new Vector3(-0.62f, 0.3f, 0f), new Vector2(0.36f, 0.52f), true).transform;
            Transform right = Quad("OeilDroit", face, phosphor, new Vector3(0.62f, 0.3f, 0f), new Vector2(0.36f, 0.52f), true).transform;
            Renderer mouth = Quad("Bouche", face, phosphor, new Vector3(0f, -0.62f, 0f), new Vector2(0.64f, 0.12f), true);
            Transform cornerLeft = new GameObject("CoinGauche").transform;
            cornerLeft.SetParent(face, false);
            cornerLeft.localPosition = new Vector3(-0.32f, -0.62f, 0f);
            Renderer leftPiece = Quad("Trait", cornerLeft, phosphor, new Vector3(-0.12f, 0f, 0f), new Vector2(0.28f, 0.12f), true);
            Transform cornerRight = new GameObject("CoinDroit").transform;
            cornerRight.SetParent(face, false);
            cornerRight.localPosition = new Vector3(0.32f, -0.62f, 0f);
            Renderer rightPiece = Quad("Trait", cornerRight, phosphor, new Vector3(0.12f, 0f, 0f), new Vector2(0.28f, 0.12f), true);

            var glowGo = new GameObject("Lueur");
            glowGo.transform.SetParent(root, false);
            glowGo.transform.position = new Vector3(0f, 1.3f, ScreenZ - 1.6f);
            var glow = glowGo.AddComponent<Light>();
            glow.type = LightType.Point;
            glow.color = Palette.Phosphor;
            glow.intensity = 1.6f;
            glow.range = 7f;
            glow.shadows = LightShadows.None;
            glow.GetUniversalAdditionalLightData();

            return new RitaScreen
            {
                Root = root,
                Face = new[] { left.GetComponent<Renderer>(), right.GetComponent<Renderer>(), mouth, leftPiece, rightPiece },
                LeftEye = left,
                RightEye = right,
                MouthLeft = cornerLeft,
                MouthRight = cornerRight,
                Glow = glow,
            };
        }

        static Material MakeMaterial(string name, string shader, Color baseColor, Color emission, float smoothness)
        {
            string path = Materials + name + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material == null)
            {
                material = new Material(Shader.Find(shader)) { name = name };
                AssetDatabase.CreateAsset(material, path);
            }
            material.SetColor("_BaseColor", baseColor);
            if (material.HasProperty("_Smoothness")) material.SetFloat("_Smoothness", smoothness);
            if (emission.maxColorComponent > 0f)
            {
                material.EnableKeyword("_EMISSION");
                material.SetColor("_EmissionColor", emission);
                material.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            }
            EditorUtility.SetDirty(material);
            return material;
        }

        static void Box(string name, Transform parent, Material material, Vector3 center, Vector3 size)
        {
            GameObject box = GameObject.CreatePrimitive(PrimitiveType.Cube);
            box.name = name;
            Object.DestroyImmediate(box.GetComponent<Collider>());
            box.transform.SetParent(parent, false);
            box.transform.position = center;
            box.transform.localScale = size;
            box.GetComponent<Renderer>().sharedMaterial = material;
        }

        static Renderer Quad(string name, Transform parent, Material material, Vector3 position, Vector2 size, bool local = false)
        {
            GameObject quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name = name;
            Object.DestroyImmediate(quad.GetComponent<Collider>());
            quad.transform.SetParent(parent, false);
            if (local) quad.transform.localPosition = position;
            else quad.transform.position = position;
            quad.transform.localScale = new Vector3(size.x, size.y, 1f);
            var renderer = quad.GetComponent<Renderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            return renderer;
        }

        sealed class LookCopy
        {
            readonly bool fog = RenderSettings.fog;
            readonly FogMode fogMode = RenderSettings.fogMode;
            readonly float fogDensity = RenderSettings.fogDensity;
            readonly float fogStart = RenderSettings.fogStartDistance;
            readonly float fogEnd = RenderSettings.fogEndDistance;
            readonly Color fogColor = RenderSettings.fogColor;
            readonly AmbientMode ambientMode = RenderSettings.ambientMode;
            readonly Color sky = RenderSettings.ambientSkyColor;
            readonly Color equator = RenderSettings.ambientEquatorColor;
            readonly Color ground = RenderSettings.ambientGroundColor;
            readonly Color ambient = RenderSettings.ambientLight;
            readonly float ambientIntensity = RenderSettings.ambientIntensity;
            readonly Material skybox = RenderSettings.skybox;
            readonly DefaultReflectionMode reflectionMode = RenderSettings.defaultReflectionMode;
            readonly int reflectionResolution = RenderSettings.defaultReflectionResolution;
            readonly float reflectionIntensity = RenderSettings.reflectionIntensity;
            readonly int reflectionBounces = RenderSettings.reflectionBounces;
            readonly Color subtractive = RenderSettings.subtractiveShadowColor;

            public void Apply(Light sun)
            {
                RenderSettings.fog = fog;
                RenderSettings.fogMode = fogMode;
                RenderSettings.fogDensity = fogDensity;
                RenderSettings.fogStartDistance = fogStart;
                RenderSettings.fogEndDistance = fogEnd;
                RenderSettings.fogColor = fogColor;
                RenderSettings.ambientMode = ambientMode;
                RenderSettings.ambientSkyColor = sky;
                RenderSettings.ambientEquatorColor = equator;
                RenderSettings.ambientGroundColor = ground;
                RenderSettings.ambientLight = ambient;
                RenderSettings.ambientIntensity = ambientIntensity;
                RenderSettings.skybox = skybox;
                RenderSettings.defaultReflectionMode = reflectionMode;
                RenderSettings.defaultReflectionResolution = reflectionResolution;
                RenderSettings.reflectionIntensity = reflectionIntensity;
                RenderSettings.reflectionBounces = reflectionBounces;
                RenderSettings.subtractiveShadowColor = subtractive;
                RenderSettings.sun = sun;
            }
        }
    }
}
