# Outils du studio

État au 2026-12-02, vérifié sur la machine. Pas de Higgsfield ni de Meshy : trop chers. Leurs notes sont dans `archive/TOOLS-higgsfield-meshy.md`. Toutes les images et toute la 3D se font ici, avec Blender, des scripts et des ressources CC0.

## Synthèse

| Outil | État | Détail |
|---|---|---|
| Unity CLI | prêt, connecté | 1.1.0, `~/.unity/bin/unity` |
| Éditeur Unity | installé | 6000.6.11f1 pour Apple Silicon, avec le module Windows Build Support (Mono) |
| Licence Unity | active | Unity Personal, activée le 2026-12-02 avec l'accord de l'utilisateur |
| Skills Unity | prêtes | plugin `unity:*` dans Claude Code, copies 1.1.0 dans `~/.agents/skills/` |
| Blender | prêt | 5.2.2 LTS, `/Applications/Blender.app`, sans interface (`-b`), numpy 2.3.4 inclus |
| eSpeak NG | prêt | 1.52.0 (Homebrew), GPL v3. Sert seulement à pré-rendre la voix de RITA en fichiers audio ; jamais livré avec le jeu |
| git | prêt | 2.54.0 (Apple Git-157) |
| git-lfs | prêt | 3.8.1, `git lfs install` fait |
| ffmpeg | prêt | 9.0.2 : `loudnorm`, `silenceremove`, Opus. Pas d'encodeur Vorbis |
| oggenc | prêt | vorbis-tools 1.4.3 : encodage OGG Vorbis |
| Python 3 | prêt | 3.13.2 avec numpy 2.2.4, pour synthétiser des bruitages |
| Node.js | prêt | 22.23.4, npm 10.9.9 |
| sox | absent | inutile : numpy et ffmpeg suffisent |
| Machine | contrainte | Apple M3, 8 Go de RAM : un seul Blender à la fois (verrou dans `render.sh`), et éviter Blender pendant les gros imports Unity |
| Disque | point de vigilance | 10 Go libres après l'installation de Unity, le 2026-12-02. Surveiller avant chaque gros lot de rendus ou d'assets |

## Pipeline des ressources (sans IA générative)

| Besoin | Méthode | Licence |
|---|---|---|
| Key arts, moodboards, capsules Steam | Rendus Blender EEVEE scriptés (`Tools/Blender/kit.py`) | création maison |
| Modèles 3D | Modélisation procédurale en Python dans Blender, export FBX vers Unity | création maison |
| Modèles d'appoint | Packs CC0 (Kenney, Quaternius, Poly Haven) | CC0, téléchargement avec accord |
| Textures | Procédurales (nœuds Blender, cuites en PNG) ou CC0 (Poly Haven, ambientCG) | maison ou CC0 |
| Icônes d'interface | Lucide, en vecteurs (jamais d'emoji) | ISC |
| Polices | Google Fonts sous OFL. Déjà sur la machine : Inter (fournie avec Blender) et Fredoka (dans `Tools/Blender/fonts/` avec sa licence) | OFL |
| Bruitages | Synthèse numpy (impacts, craquements, tintements) puis ffmpeg, ou CC0 | maison ou CC0 |
| Musique | Composition procédurale ou CC0, encodée par oggenc | maison ou CC0 |
| Voix de RITA | eSpeak NG pré-rendu, puis filtres ffmpeg qui l'abîment avec son QI. Pas de voix neuronale | sortie libre d'usage, outil GPL v3 non livré |

Tout téléchargement passe par une seule demande groupée : quoi, pourquoi, source exacte, licence. Les fichiers vont dans `Assets/_Project/ThirdParty/`, avec `LICENSES.md`.

## Kit de rendu Blender

Fichiers dans `Tools/Blender/` :
- `kit.py` : scène, matériaux, primitives, lumières, ciel, brouillard, titres 3D, nuées d'objets, compositing.
- `render.sh` : lance Blender sans interface, un seul à la fois (verrou dans `$TMPDIR/forcequit-blender.lock`). Il exporte `FQ_KIT_DIR`, par lequel les scènes importent le kit.
- `test_kit.py` : scène de contrôle.
- `keyart/` : les scènes des key arts de la Phase 2.

```bash
Tools/Blender/render.sh scene.py sortie.png pct=50 samples=16
```

Mesures : 1280×720 en 32 échantillons, de 4 à 8 secondes, moins de 1 Go de RAM.

Fonctions principales de `kit.py` :
- `setup()` : AgX Punchy, EEVEE avec raytracing.
- `mat()`, `noise_mat()` : matériaux.
- `cube()`, `sphere()`, `cylinder()`, `cone()`, `plane()`, `torus()` : primitives.
- `chunk()` : gravat ou roche irrégulière.
- `heap_points()`, `box_points()` : répartitions de points.
- `scatter()` : des milliers de copies par Geometry Nodes.
- `sun()`, `area()`, `point()` : lumières.
- `world_sky()`, `world_gradient()` : ciel.
- `fog()` : brouillard local en cube de volume.
- `title()`, `title_overlay()`, `render_keyart()` : titres 3D ou en surimpression.
- `post()` : brume de profondeur, bloom, dispersion, vignette.

Pièges de Blender 5.2 déjà rencontrés :
- Un volume branché sur le monde bloque le soleil et le ciel dans EEVEE : image noire. Utiliser `fog()` (cube local) ou `post(mist=...)`.
- Le ciel physique a son propre disque solaire. Avec une lampe soleil en plus, l'image est brûlée. `world_sky()` coupe le disque : force 0,2 à 0,4 avec un `sun()` d'énergie 3 à 5.
- Ces nœuds n'existent plus dans le compositing : `CompositorNodeComposite`, `MixRGB`, `Math`, `ValToRGB`, `SunBeams`, `ChromaticAberration`.
  - Sortie : `NodeGroupOutput`.
  - Mélange : `ShaderNodeMix` en RGBA (entrées 6 et 7, sortie 2).
  - Calcul : `ShaderNodeMath`.
- Une copie liée (`instance()`) partage le maillage mais pas les modificateurs : appeler `apply_mods()` avant.

## Unity

- Ouvrir le projet : `unity open .` depuis le dossier du projet, puis attendre `unity status --until-ready --project-path "$PWD"`.
- Piloter l'éditeur ouvert : `unity command ... --caller plugin --skill <skill>` (le package `com.unity.pipeline` est installé dans le projet).
- Packages : toujours par `unity command package add`, jamais en éditant `Packages/manifest.json` à la main.
- Paquets du projet : Input System, Cinemachine 3, ProBuilder, Shader Graph, URP, uGUI avec TextMeshPro, Test Framework, Pipeline, et LitMotion 2.0.2 (tweens, licence MIT, installé par URL git). Le détail et les raisons sont dans `Docs/DECISIONS.md`.
- Exécuter du C# dans l'éditeur : `unity command script eval --file script.cs`. Le fichier est un bloc d'instructions : pas de `using`, types écrits en entier, `return` d'une chaîne.
- Captures : `unity command capture game_view --source camera --output-path capture.png` (le post-traitement est inclus).
- Console : `unity command console get --level warn`. Le champ `groundTruth` donne le vrai nombre d'erreurs.
- Après avoir modifié un script hors de l'éditeur : lancer `UnityEditor.AssetDatabase.Refresh()` par `script eval`, puis attendre `unity status --until-ready`.
- Ne jamais enregistrer par script une scène qui n'a pas encore de fichier : macOS ouvre « Enregistrer sous » et l'éditeur se fige.
- Scripts de vérification dans `Tools/Unity/` :
  - `compile.sh` : rafraîchit les fichiers, attend la fin de la compilation, liste erreurs et avertissements ;
  - `playtest_greybox.sh <dossier>` : un joueur virtuel joue la boucle complète (casse, ramassage, vente, achats, menu F1, chasse) et dépose les captures dans le dossier ;
  - `playtest_hunt.sh <dossier>` : chasse et coup critique sur la pensée de RITA.
  - `playtest_look.sh <dossier>` : le look « Beige 1998 » : 22 réglages comparés à la bible et à `Palette.cs` (`look_checks.cs`), couleurs du HUD, valeurs d'une capture de l'allée (sombres, noir pur, vert), casse lumineuse à l'impact (ralenti à 0,04) ;
  - `playtest_fixes.sh` : 8 vérifications ciblées issues de la relecture du code (cadence des coups, changement d'outil en plein coup, affichage du critique, textes d'interaction, pause, pensée sans refuge, plafonds des débris et du butin, relance de la partie).
  - `playtest_save.sh <dossier>` : la sauvegarde. Efface par le menu F1, joue (casse, ramassage, vente, deux achats, coups partiels), sauvegarde, recharge par `SaveSystem.Continue()` et compare l'état avant et après (`save_state.cs`) ; vérifie les déclencheurs (vente, achat, intervalle réduit à 2 s, pause), puis tronque `save.json` et vérifie le retour sur la copie de secours ; enfin, hors du Play Mode, vérifie qu'aucun appel n'écrit de fichier. Sauvegardes de l'éditeur : `~/Library/Application Support/DefaultCompany/FORCE QUIT/Editeur/`.
  - `playtest_menus.sh <dossier>` : démarrage, menu, options et pause. Part de zéro (sauvegarde et options mises de côté, puis remises à la fin), passe le carton du premier lancement, navigue au clavier, règle la musique (vérifiée en dB dans le mixeur), la sensibilité et la qualité (niveau et asset de rendu), ouvre la pause (temps, curseur, HUD, baisse du son), revient au menu (curseur de nouveau libre et visible : `Cursor.lockState` est lu, pas seulement `GameCursor`), puis relance le Play Mode et vérifie les options gardées, la qualité appliquée au lancement et « Continuer ». État lu par `menu_state.cs`. Les touches sont pressées puis relâchées 0,12 s plus tard dans le même `script eval` : un appel prend environ 1 s, et une touche tenue aussi longtemps répète la navigation de l'interface.
  - `playtest_review.sh <dossier>` : corrections de la relecture adverse. Une partie sauvegardée, puis `SaveSystem.NewGame()` : la nouvelle partie est écrite tout de suite (l'ancienne en `save.bak1`) et c'est elle que « Continuer » lirait ; puis sortie du Play Mode sans rien changer : la partie est quand même écrite (le temps de jeu avance). Le dossier de sauvegarde de l'éditeur est remis comme avant.
  Ils ajoutent un clavier virtuel (`InputSystem.AddDevice<Keyboard>("BotKeyboard")`), envoient les touches par `InputSystem.QueueStateEvent`, lisent l'état par `script eval`, puis rendent les réglages d'entrée d'origine. L'éditeur doit être arrêté (pas en Play Mode) au lancement.
- Le rechargement de domaine est désactivé en Play Mode : tout état statique (listes, événements, singletons) se remet à zéro dans une méthode `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]`.
- Dans `script eval`, un nombre décimal sans `f` est un `double` : `new Vector3(0.15, 0f, 0f)` ne compile pas, et l'appel échoue sans bruit si la sortie est masquée.
- Maillages enregistrés en `.asset` : pour les modifier, passer par l'API `Mesh` (`Clear`, `SetVertices`, `SetTriangles`...). `EditorUtility.CopySerialized` laisse l'ancien tampon de sommets sur la carte graphique : les faces s'affichent mélangées.
- ProBuilder par script : `ShapeGenerator.GenerateCube(PivotLocation.Center, taille)`. Pour un matériau par face, régler `face.submeshIndex` après avoir donné au `MeshRenderer` autant de matériaux que de sous-maillages, sinon ProBuilder ramène tout au sous-maillage 0. Les formes sont copiées en maillages `.asset` partagés (`Art/Models/Greybox`).
- Outils d'éditeur du menu « FORCE QUIT » : « Créer le mixeur audio » (`MixerBuilder`), « Cuire le kit d'interface » (`UiKitBaker` : sprites de l'interface, logo provisoire, `UiTheme`), « Créer le préréglage de qualité basse » (`QualityPresetBuilder`) et « Construire le boot, le menu et la pause » (`MenuSceneBuilder` : reconstruit MainMenu et Boot, ajoute la pause à Game ; refuse de partir si Game a des modifications non enregistrées, `BuildAll(true)` les abandonne).
- Captures des menus : `ScreenCapture.CaptureScreenshot(chemin, 2)`. La capture `--source camera --overlay true` dessine l'interface à la taille de la vue Game puis l'agrandit (floue), et dans Game elle perd l'interface à cause de la pile de caméras.
- Captures en Play Mode : `--source camera` est net et inclut la caméra superposée du clavier, mais pas le HUD ; `--source screen` inclut le HUD mais suit la taille de la fenêtre Game, floue si elle est petite. Image HD avec le HUD : `ScreenCapture.CaptureScreenshot(chemin, 2)` (bouton « Capture d'écran HD » du menu F1).
- `script eval` met environ 1 s par appel : ne jamais doser la durée d'une touche avec `sleep`. Relâcher la touche depuis l'événement attendu (par exemple `ToolUser.Swung`).
- La caméra superposée du clavier n'a pas de post-traitement : le clavier n'est ni tonemappé ni étalonné. Activer le post-traitement sur elle le rejouerait sur toute l'image.
- Look de la greybox : menu « FORCE QUIT > Appliquer le look Beige 1998 », ou `ForceQuit.Editor.BeigeLook.Apply()` par `script eval`. Il remet les valeurs de départ de la bible.
- Appli macOS : `BuildPipeline.BuildPlayer` lancé depuis l'éditeur ouvert par `script eval`, dans un `EditorApplication.delayCall` qui écrit le résumé du rapport dans un fichier : l'appel rend la main tout de suite, et l'éditeur reste occupé pendant la construction (ne pas l'interroger, attendre le fichier). Cible `StandaloneOSX`, Apple Silicon (`OSXStandalone.UserBuildSettings.architecture` = ARM64), Mono, version normale (F1 seulement avec `-debug`), sortie `Builds/macOS/FORCE QUIT.app` (`Builds/` est ignoré par git). Essai sans fenêtre : `"Builds/macOS/FORCE QUIT.app/Contents/MacOS/FORCE QUIT" -batchmode -nographics -logFile <fichier>`, puis arrêter ce seul processus. L'appli écrit ses options et ses sauvegardes dans `~/Library/Application Support/DefaultCompany/FORCE QUIT/` : noter ce qui y existait avant l'essai.
- Polices : conversion WOFF2 → TTF avec fontTools. Sans le module Python `brotli`, un petit module de remplacement qui appelle le binaire Homebrew `brotli` suffit (rien à installer).

Skills Unity présentes : `new-unity-project`, `unity-cli`, `unity-package-management`, `urp-postprocessing`, `ui`, `craft-game-floors`. Autres skills utiles plus tard :
- `ui-uitk`, `ui-ugui`
- `audio-setup-mixers`, `optimize-audio`
- `optimize-text-mesh-pro`
- `shader-graph-create-custom-node`
- `physics-3d-collision`

Si la version du plugin et celle de la CLI divergent, lire le `SKILL.md` de `~/.agents/skills/<skill>/`, plus récent.

## Pipeline audio vérifié

```bash
ffmpeg -i source.wav -af "silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 propre.wav
ffmpeg -i propre.wav -f wav - | oggenc -Q -q 6 -o musique.ogg -
```

Bruitages courts en WAV, musique et ambiances en OGG Vorbis. La chaîne ffmpeg puis oggenc produit bien un flux `vorbis`.

Voix de RITA :

```bash
espeak-ng -v fr -s 150 -p 60 -w replique.wav "Bonjour, je suis RITA. Comment puis-je vous aider ?"
```

Les réglages définitifs (voix, vitesse, hauteur, filtres par palier de QI) seront notés dans `ArtDirection/bible.md`.
