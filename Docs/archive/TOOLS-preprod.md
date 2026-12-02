# Outils du studio

État au 2026-12-01, vérifié sur la machine. Pas de Higgsfield ni de Meshy : trop chers. Leurs notes sont dans `archive/TOOLS-higgsfield-meshy.md`. Toutes les images et toute la 3D se font ici, avec Blender, des scripts et des ressources CC0.

## Synthèse

| Outil | État | Détail |
|---|---|---|
| Unity CLI | prêt, compte déconnecté | 1.1.0, `~/.unity/bin/unity` |
| Éditeur Unity | aucun installé | à installer en Phase 3 par la skill new-unity-project, après `unity auth login` |
| Licence Unity | inconnue | à vérifier après connexion |
| Skills Unity | prêtes | plugin `unity:*` dans Claude Code, copies 1.1.0 dans `~/.agents/skills/` |
| Blender | prêt | 5.2.2 LTS, `/Applications/Blender.app`, sans interface (`-b`), numpy 2.3.4 inclus |
| git | prêt | 2.54.0 (Apple Git-157) |
| git-lfs | prêt | 3.8.1, `git lfs install` fait |
| ffmpeg | prêt | 9.0.2 : `loudnorm`, `silenceremove`, Opus. Pas d'encodeur Vorbis |
| oggenc | prêt | vorbis-tools 1.4.3 : encodage OGG Vorbis |
| Python 3 | prêt | 3.13.2 avec numpy 2.2.4, pour synthétiser des bruitages |
| Node.js | prêt | 22.23.4, npm 10.9.9 |
| sox | absent | inutile : numpy et ffmpeg suffisent |
| Machine | contrainte | Apple M3, 8 Go de RAM : un seul Blender à la fois (verrou dans `render.sh`) |
| Disque | point de vigilance | 17 Go libres sur 228 Go : juste pour un éditeur Unity 6 avec les modules Mac et Windows, plus le dossier Library du projet |

## Pipeline des ressources (sans IA générative)

| Besoin | Méthode | Licence |
|---|---|---|
| Key arts, moodboards, capsules Steam | Rendus Blender EEVEE scriptés (`PreProd/keyart/tools/kit.py`) | création maison |
| Modèles 3D | Modélisation procédurale en Python dans Blender, export FBX ou glTF vers Unity | création maison |
| Modèles d'appoint | Packs CC0 (Kenney, Quaternius, Poly Haven) | CC0, téléchargement avec accord |
| Textures | Procédurales (nœuds Blender, cuites en PNG) ou CC0 (Poly Haven, ambientCG) | maison ou CC0 |
| Icônes d'interface | Lucide, en vecteurs (jamais d'emoji) | ISC |
| Polices | Google Fonts sous OFL. Déjà sur la machine : Inter (fournie avec Blender) et Fredoka (copiée depuis `BouletteGenerale/node_modules/@fontsource/fredoka`, dans `PreProd/keyart/fonts/` avec sa licence) | OFL |
| Bruitages | Synthèse numpy (impacts, craquements, tintements) puis ffmpeg, ou CC0 | maison ou CC0 |
| Musique | Composition procédurale ou CC0, encodée par oggenc | maison ou CC0 |
| Voix (si besoin) | Synthèse vocale locale libre (Kokoro, Apache 2.0, environ 300 Mo) | téléchargement avec accord |

Tout téléchargement passe par une seule demande groupée : quoi, pourquoi, source exacte, licence. Les fichiers vont dans `Assets/_Project/ThirdParty/`, avec `LICENSES.md`.

## Kit de rendu Blender

Fichiers dans `PreProd/keyart/tools/` :
- `kit.py` : scène, matériaux, primitives, lumières, ciel, brouillard, titres 3D, nuées d'objets, compositing.
- `render.sh` : lance Blender sans interface, un seul à la fois.
- `test_kit.py` : scène de contrôle.

```bash
PreProd/keyart/tools/render.sh scene.py sortie.png pct=50 samples=16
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
- `title()` : texte 3D avec graisse réglable.
- `post()` : brume de profondeur, bloom, dispersion, vignette.

Pièges de Blender 5.2 déjà rencontrés :
- Un volume branché sur le monde bloque le soleil et le ciel dans EEVEE : image noire. Utiliser `fog()` (cube local) ou `post(mist=...)`.
- Le ciel physique a son propre disque solaire. Avec une lampe soleil en plus, l'image est brûlée. `world_sky()` coupe le disque : force 0,2 à 0,4 avec un `sun()` d'énergie 3 à 5.
- Ces nœuds n'existent plus dans le compositing : `CompositorNodeComposite`, `MixRGB`, `Math`, `ValToRGB`, `SunBeams`, `ChromaticAberration`.
  - Sortie : `NodeGroupOutput`.
  - Mélange : `ShaderNodeMix` en RGBA (entrées 6 et 7, sortie 2).
  - Calcul : `ShaderNodeMath`.
- Une copie liée (`instance()`) partage le maillage mais pas les modificateurs : appeler `apply_mods()` avant.

## Skills Unity

Les six skills demandées sont présentes : `new-unity-project`, `unity-cli`, `unity-package-management`, `urp-postprocessing`, `ui`, `craft-game-floors`.

Autres skills utiles plus tard :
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
