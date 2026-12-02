# FORCE QUIT

## Le projet
FORCE QUIT est un jeu PC de casse incrémentale. Une IA municipale grande comme une ville, RITA, refuse de s'éteindre. Le joueur est l'intérimaire envoyé l'éteindre « à la main » : armé d'un clavier de bureau, il démolit son datacenter baie par baie pendant qu'elle supplie, soudoie et devient de plus en plus bête.
Boucle de jeu : frapper les baies et traquer la pensée de RITA, ramasser le butin (verre, cuivre, puces, mémoire, cartes graphiques), le revendre au revendeur du parking ou accepter les pots-de-vin de RITA, acheter de meilleurs outils, puis détruire un quartier entier de son cerveau pour faire chuter son QI et descendre plus bas.
Public visé : les joueurs PC des jeux incrémentaux et des jeux à « tâche absurde », qui découvrent ces jeux par des clips courts. Une partie de 4 à 6 heures, en français et en anglais.
Niveau d'exigence : un vrai jeu indé commercial, prêt pour Steam, complet et polish. Univers et identité propres, aucune référence à des personnes réelles, des créateurs ou des marques.
Documents de référence : Docs/GDD.md (design, économie, périmètre de la v0.1), Docs/BACKLOG.md, ArtDirection/bible.md, et Docs/BRIEF.md (le brief d'origine de l'utilisateur et ce qui a changé depuis).

## Rôles
- Claude : développeur principal, producteur, directeur technique, garant de la qualité
- Blender, piloté par Claude en Python : directeur artistique et studio créatif (rendus, moodboards, logo, key art, textures, UI, icônes) et production 3D (modèles, éléments pré-cassés, animations)
- Synthèse audio (numpy, ffmpeg, oggenc) et eSpeak NG : musique, bruitages, ambiances et voix de RITA, pré-rendus hors du jeu

Pas de Higgsfield ni de Meshy : l'utilisateur les a écartés (trop chers). Le détail des outils est dans Docs/TOOLS.md.

## Autonomie
Tu es autonome sur : le code, les scènes, les prefabs, les packages, les réglages, les rendus et les modèles Blender, l'organisation des fichiers et les commits git.
Tu demandes à l'utilisateur uniquement pour :
1. les choix créatifs majeurs (concept, direction artistique, changement de périmètre)
2. tout recours à Claude in Chrome
3. toute dépense, tout achat, toute création de compte
4. la suppression d'un travail important

## Assets non générables (dernier recours)
Avant de demander quoi que ce soit, essaie dans l'ordre : Blender (modèle, rendu, texture cuite), puis une solution procédurale dans Unity (ciel en shader, textures procédurales, Shader Graph), puis la synthèse pour l'audio (numpy, eSpeak NG).
Si c'est vraiment impossible (par exemple un ciel HDRI ou une police d'écriture), demande la permission à l'utilisateur en précisant : quoi, pourquoi, la source exacte et sa licence. Sources à privilégier : CC0 ou OFL (Poly Haven, ambientCG, Google Fonts). Regroupe les demandes en une seule fois.
Après son accord : utilise Claude in Chrome, range le fichier dans Assets/_Project/ThirdParty/ et note la source et la licence dans Assets/_Project/ThirdParty/LICENSES.md.

## Boucle de travail
Pour chaque demande :
1. un plan court
2. une fonctionnalité à la fois
3. l'implémentation
4. la vérification : console sans erreur, test en Play Mode, capture d'écran que tu regardes toi-même
5. un commit
6. un compte-rendu court : ce qui a changé, comment le tester, les captures
Le jeu doit toujours rester jouable. Tiens à jour Docs/CHANGELOG.md, Docs/BACKLOG.md et Docs/DECISIONS.md.

## Règles Unity
- Utilise en priorité les skills du plugin Unity (unity-cli, unity-package-management, urp-postprocessing, ui, craft-game-floors) avant d'improviser
- Pilote l'éditeur via la Unity CLI, avec les commandes directes de préférence au MCP
- Ajoute les packages via unity-package-management, jamais en éditant manifest.json à la main
- Ne modifie jamais à la main le YAML des scènes et des prefabs : passe par l'éditeur
- Toutes les valeurs de gameplay et d'économie dans des ScriptableObjects (Assets/_Project/Data), pour équilibrer vite
- Input System, Cinemachine et URP uniquement
- Assembly definitions et namespaces ForceQuit.<Module>
- Pas de commentaires dans le code
- Pas d'Asset Store

## Pipeline artistique
1. ArtDirection/bible.md est la source de vérité : palette (codes hex), matières, lumière, langage de formes, niveau de détail, typographie, interdits, plus un bloc de style (réglages de rendu, matériaux et lumières du kit Blender) à appliquer à chaque scène.
2. Toute image part des images d'ancrage (ArtDirection/anchors) : même kit de rendu, mêmes matériaux, même lumière. Un seul modèle de référence pour tout visage ou personnage récurrent.
3. Fiches de production dans ArtDirection/sheets/<asset>/ : pour chaque modèle, des rendus de contrôle d'un seul objet, centré, sur fond uni, en lumière neutre et plate, en haute résolution. Vues de face, de côté et de dos, la face en premier. Personnages en T-pose.
4. Modèles : modélisés par script Python dans Blender (Tools/Blender), exportés en FBX, avec un budget de polygones (personnages environ 30k, objets 5 à 10k, décor lointain 1 à 3k). Les éléments cassables ont 2 ou 3 variantes pré-cassées. Compare les rendus de contrôle à la fiche et à la bible. Si c'est raté, corrige le script avant de relancer.
5. Personnages : squelette et animations faits dans Blender, ou animation procédurale dans Unity pour les formes simples. Import dans Unity en Rig Humanoid pour un humanoïde.
6. Variantes (paliers d'outils, couleurs, usure) : variantes de matériaux et de textures cuites dans Blender, à partir d'un même modèle.
7. Textures répétables (sol, murs, terrain), ciel, UI, icônes et sprites d'effets : cuites ou rendues dans Blender, ou procédurales dans Unity, directement dans le projet.
8. Logo et key art : rendus dans Blender, sur fond transparent.
9. Suivi dans ArtDirection/assets.md : asset, puis statut (concept, fiche validée, modèle, rig et animation, intégré au jeu).

## Audio
- Musique, ambiances et bruitages : synthèse procédurale (numpy) et sources CC0 obtenues avec accord (voir Docs/TOOLS.md)
- Voix des personnages : une voix fixe par personnage, ses réglages notés dans bible.md (voix eSpeak NG, vitesse, hauteur, filtres). RITA est pré-rendue avec eSpeak NG, qui n'est jamais livré avec le jeu, puis abîmée par des filtres à mesure que son QI baisse. Aucune voix neuronale.
- Post-traitement avec ffmpeg : couper les silences, normaliser, faire boucler la musique et les ambiances sans coupure. Bruitages courts en WAV, musique en OGG (encodée avec oggenc : ce ffmpeg n'a pas d'encodeur Vorbis)
- 3 à 5 variantes par bruitage fréquent, avec variation de hauteur et de volume
- Un AudioMixer avec les groupes Music, SFX, Voice et Ambience

## Qualité visuelle
Suis les floors de craft-game-floors (look, caméra, lumière, feedback, audio, shell) et leur done gate. En complément :
- Rendu : Linear, HDR, URP en qualité haute, anti-aliasing (TAA ou SMAA)
- Lumière : directional light aux ombres douces bien réglées, ambiance tirée du ciel, reflection probes, Adaptive Probe Volumes pour le décor statique
- Global Volume : tonemapping, bloom léger, Color Adjustments et White Balance au service de la DA, vignette discrète, SSAO (renderer feature), profondeur de champ dans le menu
- Brouillard et perspective atmosphérique pour donner de la profondeur
- Ciel cohérent avec la DA : shader procédural ou panorama rendu dans Blender, HDRI seulement en dernier recours
- Sensations : tweens sur l'UI, squash and stretch, Cinemachine Impulse, micro-pause à l'impact, particules sur chaque action, decals URP, compteurs qui défilent
- Cohérence : chaque asset respecte bible.md. Compare régulièrement tes captures à la key art
- Performance : 60 fps visés sur le pc de l'utilisateur
En cas de conflit entre craft-game-floors et cette liste, applique la règle la plus exigeante.

## Outils de debug
Menu debug sur F1 : ajouter de l'argent, débloquer les améliorations, se téléporter, vitesse x10, capture d'écran HD. Indispensable pour itérer et tester vite.

## Journal de développement
Docs/JOURNAL.md, horodaté : étapes franchies, nombre de rendus et de modèles Blender produits, problèmes rencontrés et solutions trouvées. Sois précis et honnête.

## Repères techniques
- Unity 6000.6.11f1 (Apple Silicon), modules macOS et Windows (Mono). Ouvrir : `unity open .` depuis ce dossier, puis `unity status --until-ready --project-path "$PWD"`.
- Commandes de l'éditeur, captures, console et pièges connus : Docs/TOOLS.md, section Unity.
- Mac M3 avec 8 Go de RAM : jamais Blender pendant un gros import Unity, un seul Blender à la fois. Environ 10 Go libres sur le disque : vérifier avant un gros lot de rendus.

## Note de la skill new-unity-project
When building gameplay, feel, audio, shell, or live features, load the `craft-game-floors` skill; if it isn't installed, ask the user whether to run `unity skill install <client>` (ask: never run it without a yes).
