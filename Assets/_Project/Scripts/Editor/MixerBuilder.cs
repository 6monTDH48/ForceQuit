using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using ForceQuit.Audio;
using UnityEditor;
using UnityEngine;
using UnityEngine.Audio;

namespace ForceQuit.Editor
{
    public static class MixerBuilder
    {
        public const string MixerPath = "Assets/_Project/Audio/Mixers/Main.mixer";
        public const string ConfigPath = "Assets/_Project/Data/Audio/Resources/AudioConfig.asset";

        const BindingFlags Any = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static;

        [MenuItem("FORCE QUIT/Créer le mixeur audio")]
        public static string Build()
        {
            Assembly editor = typeof(UnityEditor.Editor).Assembly;
            Type controllerType = editor.GetType("UnityEditor.Audio.AudioMixerController");
            Type groupType = editor.GetType("UnityEditor.Audio.AudioMixerGroupController");
            Type pathType = editor.GetType("UnityEditor.Audio.AudioGroupParameterPath");
            if (controllerType == null || groupType == null || pathType == null) return "ERREUR : API interne du mixeur introuvable";

            var mixer = AssetDatabase.LoadAssetAtPath<AudioMixer>(MixerPath);
            if (mixer == null)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(MixerPath));
                mixer = (AudioMixer)Call(controllerType, null, "CreateMixerControllerAtPath", MixerPath);
                if (mixer == null) return "ERREUR : création du mixeur refusée";
            }
            object master = controllerType.GetProperty("masterGroup", Any).GetValue(mixer);
            EnsureView(editor, controllerType, groupType, mixer);

            var groups = new Dictionary<string, AudioMixerGroup> { { "Master", (AudioMixerGroup)master } };
            foreach (string name in new[] { "Music", "SFX", "Voice", "Ambience" })
            {
                AudioMixerGroup group = Find(mixer, name);
                if (group == null)
                {
                    object created = Call(controllerType, mixer, "CreateNewGroup", name, false);
                    Call(controllerType, mixer, "AddChildToParent", created, master);
                    Call(controllerType, mixer, "AddGroupToCurrentView", created);
                    group = (AudioMixerGroup)created;
                }
                groups[name] = group;
            }

            var exposed = new List<string>();
            Expose(mixer, controllerType, groupType, pathType, groups["Master"], "MasterVol", exposed);
            Expose(mixer, controllerType, groupType, pathType, groups["Music"], "MusicVol", exposed);
            Expose(mixer, controllerType, groupType, pathType, groups["SFX"], "SFXVol", exposed);
            Expose(mixer, controllerType, groupType, pathType, groups["Voice"], "VoiceVol", exposed);
            Expose(mixer, controllerType, groupType, pathType, groups["Ambience"], "AmbienceVol", exposed);
            EditorUtility.SetDirty(mixer);

            var config = AssetDatabase.LoadAssetAtPath<AudioConfig>(ConfigPath);
            if (config == null)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(ConfigPath));
                config = ScriptableObject.CreateInstance<AudioConfig>();
                AssetDatabase.CreateAsset(config, ConfigPath);
            }
            config.mixer = mixer;
            config.music = groups["Music"];
            config.sfx = groups["SFX"];
            config.voice = groups["Voice"];
            config.ambience = groups["Ambience"];
            EditorUtility.SetDirty(config);
            AssetDatabase.SaveAssets();

            var check = new List<string>();
            foreach (string parameter in new[] { "MasterVol", "MusicVol", "SFXVol", "VoiceVol", "AmbienceVol" })
            {
                check.Add(parameter + (mixer.GetFloat(parameter, out float value) ? "=" + value.ToString("0.#") : " ABSENT"));
            }
            return "mixeur " + MixerPath + " ; groupes " + string.Join(", ", groups.Keys) + " ; exposés " + string.Join(", ", check);
        }

        static void EnsureView(Assembly editor, Type controllerType, Type groupType, AudioMixer mixer)
        {
            PropertyInfo viewsProperty = controllerType.GetProperty("views", Any);
            var views = (Array)viewsProperty.GetValue(mixer);
            if (views != null && views.Length > 0) return;
            Type viewType = editor.GetType("UnityEditor.Audio.MixerGroupView");
            AudioMixerGroup[] groups = mixer.FindMatchingGroups(string.Empty);
            var guids = new GUID[groups.Length];
            PropertyInfo groupId = groupType.GetProperty("groupID", Any);
            for (int i = 0; i < groups.Length; i++) guids[i] = (GUID)groupId.GetValue(groups[i]);
            object view = Activator.CreateInstance(viewType);
            viewType.GetField("guids", Any).SetValue(view, guids);
            viewType.GetField("name", Any).SetValue(view, "View");
            Array created = Array.CreateInstance(viewType, 1);
            created.SetValue(view, 0);
            viewsProperty.SetValue(mixer, created);
            controllerType.GetProperty("currentViewIndex", Any).SetValue(mixer, 0);
        }

        static AudioMixerGroup Find(AudioMixer mixer, string name)
        {
            foreach (AudioMixerGroup group in mixer.FindMatchingGroups(string.Empty))
            {
                if (group.name == name) return group;
            }
            return null;
        }

        static void Expose(AudioMixer mixer, Type controllerType, Type groupType, Type pathType, AudioMixerGroup group, string parameter, List<string> done)
        {
            object guid = Call(groupType, group, "GetGUIDForVolume");
            bool known = (bool)Call(controllerType, mixer, "ContainsExposedParameter", guid);
            if (!known)
            {
                object path = Activator.CreateInstance(pathType, group, guid);
                Call(controllerType, mixer, "AddExposedParameter", path);
            }
            PropertyInfo property = controllerType.GetProperty("exposedParameters", Any);
            var array = (Array)property.GetValue(mixer);
            for (int i = 0; i < array.Length; i++)
            {
                object entry = array.GetValue(i);
                FieldInfo guidField = entry.GetType().GetField("guid", Any);
                FieldInfo nameField = entry.GetType().GetField("name", Any);
                if (!guidField.GetValue(entry).Equals(guid)) continue;
                nameField.SetValue(entry, parameter);
                array.SetValue(entry, i);
            }
            property.SetValue(mixer, array);
            MethodInfo changed = controllerType.GetMethod("OnChangedExposedParameter", Any);
            if (changed != null) changed.Invoke(mixer, null);
            done.Add(parameter);
        }

        static object Call(Type type, object target, string method, params object[] arguments)
        {
            foreach (MethodInfo info in type.GetMethods(Any))
            {
                if (info.Name != method || info.GetParameters().Length != arguments.Length) continue;
                return info.Invoke(target, arguments);
            }
            throw new MissingMethodException(type.Name, method);
        }
    }
}
