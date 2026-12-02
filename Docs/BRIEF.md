# Brief original

Collé par l'utilisateur le 30 novembre 2026. Le texte qui suit la ligne de séparation est reproduit tel quel.

Ce qui a changé depuis, à la demande de l'utilisateur :
- 30 novembre 2026 : pas de Higgsfield, trop cher.
- 1er décembre 2026 : pas de Meshy. Les images sont des rendus Blender faits par Claude ; la 3D est modélisée dans Blender.
- 2 décembre 2026 : concept choisi, FORCE QUIT (fiche dans `PreProd/CONCEPTS.md`, section 2).

---

Contexte
Je veux créer un jeu PC indépendant, au niveau d'un vrai jeu Steam commercial : complet, cohérent, polish. Un joueur qui tombe sur le jeu doit croire qu'il vient d'un vrai studio indé, pas d'une démo technique ni d'un projet généré à la va-vite. Traite-le comme un jeu destiné à Steam, avec la même exigence de qualité et des licences propres, mais sans intégration Steamworks pour l'instant.
Ton équipe :

* Higgsfield (MCP) : le directeur artistique et le studio créatif. Moodboards, direction artistique, logo, key art, images de production envoyées à Meshy (Nano Banana Pro), textures, UI, icônes, musique, bruitages, ambiances, voix des personnages, et plus tard les trailers. Considère que les crédits sont illimités : génère des variantes, compare-les, garde la meilleure.
* Meshy (MCP) : l'usine 3D en bout de chaîne. Modèles, retexture, remesh, rig, animations. Crédits illimités aussi.
* Unity 6 (URP) : le moteur. Tu le pilotes toi-même avec le plugin Unity pour Claude Code (ses skills) et la Unity CLI.
* Claude in Chrome : dernier recours uniquement, et toujours avec ma permission (règles plus bas).


Phase 0 : installe et vérifie tes outils (autonome)
Le dossier courant est l'espace de travail. Le projet Unity sera créé plus tard, dans un sous-dossier.

1. Installe la Unity CLI : curl -fsSL https://unity.com/install.sh | bash. Suis les instructions de l'installateur. Si une connexion à mon compte Unity est nécessaire, dis-moi exactement quoi faire et attends.
2. Vérifie que les skills du plugin Unity sont disponibles, en particulier new-unity-project, unity-cli, unity-package-management, urp-postprocessing, ui et craft-game-floors. S'il en manque, dis-le-moi.
3. Vérifie que les MCP Meshy et Higgsfield sont connectés, ainsi que git, git-lfs et ffmpeg. Installe ce qui manque avec Homebrew sans me demander.
4. Découvre tes outils au lieu de supposer ce qu'ils savent faire. Liste les modèles Higgsfield disponibles par type (image, vidéo, audio) et les voix disponibles. Vérifie le solde Meshy et la liste des animations prédéfinies. Résume tout dans PreProd/TOOLS.md : quel modèle pour quel usage.
5. Ne me signale que les vrais blocages.


Phase 1 : recherche sur la tendance
Fais des recherches sur le web (WebSearch et WebFetch, pas Chrome) sur la tendance actuelle des jeux Steam à « tâche absurde » et incrémentaux. Point de départ, à compléter avec les sorties les plus récentes de jeux de ce type.
Pour chaque jeu, note : la prémisse, la boucle de jeu, la progression, ce qui le rend « clipable » sur TikTok et Shorts, les ventes et avis si disponibles, et ce que les joueurs critiquent (ce qui ennuie). Déduis-en la recette : ce qui rend viral, et ce qui fait qu'on y joue vraiment plusieurs heures. Écris la synthèse dans PreProd/Research/tendance.md.

Phase 2 : trois propositions, puis STOP
Imagine trois concepts originaux. Pas des copies des jeux ci-dessus, mais la même énergie. Contraintes :

* compréhensible en trois secondes de clip, avec un titre court et percutant
* absurde, mais pas trop : l'idée fait sourire et la mécanique est vraiment fun
* un décalage d'échelle comique (outil minuscule face à une tâche gigantesque), avec une progression visible à l'écran
* une boucle claire : agir, récolter, vendre ou convertir, s'améliorer, agir plus fort
* un mystère ou une surprise qui donne envie d'aller au bout
* des moments faits pour être partagés
* en solo d'abord, et réalisable par toi seul dans Unity. Pas de simulation coûteuse (fluides réels, millions d'objets physiques) : on triche visuellement
* un ton de vrai jeu indé : un univers et une identité propres, sans clin d'œil à des personnes réelles, des créateurs ou des marques

Pour chaque proposition, donne :

* le titre et le pitch en une phrase
* la boucle de jeu
* les 5 ou 6 paliers d'outils ou d'améliorations
* ce qui change visuellement dans le monde au fil de la progression
* le mystère
* trois moments marquants à partager
* pourquoi c'est fun au-delà de la blague
* les risques techniques
* l'intention artistique en deux lignes

Génère avec Higgsfield une key art par proposition, dans PreProd/keyart/, pour que je puisse visualiser.
Ensuite, arrête-toi et attends mon choix.

Phase 3 : création du projet et fondations (dès que j'ai choisi)
3.1 Créer le projet avec la skill new-unity-project
Utilise la skill new-unity-project en mode paved (par défaut), en lui donnant directement toutes les réponses pour qu'elle n'ait pas à me poser de questions :

* nom : le titre du concept choisi
* genre et intention artistique : ceux de la proposition retenue
* 3D, template URP
* plateformes : desktop (macOS et Windows)
* monétisation : aucune
* aucun service en ligne : pas de comptes joueurs, pas de classements en ligne, sauvegarde locale uniquement
* craft floors activés
* chemin : ./<NomDuJeu> dans l'espace de travail

Vérifie le manifeste qu'elle affiche. S'il correspond à ces choix, continue sans me demander. Laisse la skill aller jusqu'au bout : git, packages, socle visuel (post-processing, caméra, lumière, UI) et premier commit.
Ensuite, déplace le contenu de PreProd/ dans le projet : TOOLS.md et Research/ vers Docs/, et les key arts vers ArtDirection/keyart/.
3.2 Compléter les réglages
En plus de ce que la skill a fait :

* Git LFS pour les binaires (fbx, glb, png, psd, wav, ogg, mp4, exr, hdr)
* vérifier Asset Serialization en Force Text, Visible Meta Files et Color Space en Linear
* ajouter les packages manquants, toujours via unity-package-management : Input System, ProBuilder (pour la greybox), Shader Graph, et une bibliothèque de tweens installable sans Asset Store (OpenUPM ou URL git). Jamais d'Asset Store
* des Assembly Definitions pour accélérer les compilations
* trois scènes : Boot, MainMenu, Game

3.3 Structure de dossiers
Crée cette arborescence à la racine du projet Unity. Les sources lourdes (moodboards, fiches, marketing) restent hors de Assets/ pour que Unity ne les importe pas.
CLAUDE.md
Docs/
  GDD.md
  BACKLOG.md
  CHANGELOG.md
  DECISIONS.md
  JOURNAL.md
  TOOLS.md
  Research/
  Screenshots/
ArtDirection/
  bible.md
  assets.md
  moodboard/
  anchors/
  keyart/
  logo/
  sheets/
Marketing/
  trailer/
  capsules/
Assets/
  _Project/
    Art/
      Models/
      Materials/
      Textures/
      Shaders/
      VFX/
      Animations/
      UI/
      Skybox/
      Fonts/
    Audio/
      Music/
      SFX/
      Voice/
      Ambience/
      Mixers/
    Data/
    Prefabs/
    Scenes/
    Scripts/
      Core/
      Player/
      Gameplay/
      Progression/
      UI/
      Audio/
      Save/
      DebugTools/
      Editor/
    Settings/
      Rendering/
      Input/
    ThirdParty/
3.4 Le CLAUDE.md
La skill new-unity-project a ajouté une note dans CLAUDE.md qui renvoie vers craft-game-floors : garde-la. Complète le fichier en l'adaptant au jeu choisi. Il doit contenir au minimum les sections ci-dessous. Les règles écrites ici sont à reprendre telles quelles.
# <Nom du jeu>

## Le projet
Pitch, boucle de jeu, public visé. Niveau d'exigence : un vrai jeu indé commercial, prêt pour Steam, complet et polish. Univers et identité propres, aucune référence à des personnes réelles, des créateurs ou des marques.

## Rôles
- Claude : développeur principal, producteur, directeur technique, garant de la qualité
- Higgsfield : directeur artistique et studio créatif (images, logo, textures, UI, audio, voix, vidéo)
- Meshy : production 3D en bout de chaîne (modèles, rig, animations)

## Autonomie
Tu es autonome sur : le code, les scènes, les prefabs, les packages, les réglages, les générations Higgsfield et Meshy (crédits illimités), l'organisation des fichiers et les commits git.
Tu demandes à l'utilisateur uniquement pour :
1. les choix créatifs majeurs (concept, direction artistique, changement de périmètre)
2. tout recours à Claude in Chrome
3. toute dépense hors crédits Higgsfield et Meshy, tout achat, toute création de compte
4. la suppression d'un travail important

## Assets non générables (dernier recours)
Avant de demander quoi que ce soit, essaie dans l'ordre : Higgsfield, Meshy, puis une solution procédurale dans Unity (ciel en shader, textures procédurales, Shader Graph).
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
- Assembly definitions et namespaces <Jeu>.<Module>
- Pas de commentaires dans le code
- Pas d'Asset Store

## Pipeline artistique
1. ArtDirection/bible.md est la source de vérité : palette (codes hex), matières, lumière, langage de formes, niveau de détail, typographie, interdits, plus un bloc de style à coller dans chaque prompt Higgsfield.
2. Toute image part des images d'ancrage (ArtDirection/anchors), données en références à Nano Banana Pro. Soul ID pour tout visage humain récurrent.
3. Fiches de production pour Meshy : un seul objet, fond blanc uni, lumière neutre et plate, centré, haute résolution. Vues de face, de côté et de dos, la face en premier. Personnages en T-pose. Génère la planche multi-vues en une seule image pour la cohérence, puis découpe-la en fichiers séparés dans ArtDirection/sheets/<asset>/.
4. Meshy multi-image-to-3D avec : image_enhancement false, enable_pbr true, pose_mode t-pose pour les personnages, format fbx, et target_polycount selon le budget (personnages environ 30k, objets 5 à 10k, décor lointain 1 à 3k). Compare les multi_view_thumbnails à la fiche. Si c'est raté, corrige la fiche avant de relancer.
5. Personnages : meshy_rig, puis meshy_animate (animations prédéfinies) ou meshy_text_to_motion pour une animation sur mesure. Import dans Unity en Rig Humanoid.
6. Variantes (paliers d'outils, couleurs, usure) : retexture Meshy avec une image de style générée par Higgsfield.
7. Textures répétables (sol, murs, terrain), ciel, UI, icônes et sprites d'effets : de Higgsfield directement à Unity, sans passer par Meshy.
8. Logo et key art : Higgsfield, avec suppression de l'arrière-plan pour obtenir un fond transparent.
9. Suivi dans ArtDirection/assets.md : asset, puis statut (concept, fiche validée, modèle, rig et animation, intégré au jeu).

## Audio
- Musique, ambiances et bruitages : modèles audio Higgsfield (vérifie dans Docs/TOOLS.md lesquels savent faire musique et effets)
- Voix des personnages : une voix fixe par personnage, voice_id noté dans bible.md
- Post-traitement avec ffmpeg : couper les silences, normaliser, faire boucler la musique et les ambiances sans coupure. Bruitages courts en WAV, musique en OGG
- 3 à 5 variantes par bruitage fréquent, avec variation de hauteur et de volume
- Un AudioMixer avec les groupes Music, SFX, Voice et Ambience

## Qualité visuelle
Suis les floors de craft-game-floors (look, caméra, lumière, feedback, audio, shell) et leur done gate. En complément :
- Rendu : Linear, HDR, URP en qualité haute, anti-aliasing (TAA ou SMAA)
- Lumière : directional light aux ombres douces bien réglées, ambiance tirée du ciel, reflection probes, Adaptive Probe Volumes pour le décor statique
- Global Volume : tonemapping, bloom léger, Color Adjustments et White Balance au service de la DA, vignette discrète, SSAO (renderer feature), profondeur de champ dans le menu
- Brouillard et perspective atmosphérique pour donner de la profondeur
- Ciel cohérent avec la DA : shader procédural ou panorama Higgsfield, HDRI seulement en dernier recours
- Sensations : tweens sur l'UI, squash and stretch, Cinemachine Impulse, micro-pause à l'impact, particules sur chaque action, decals URP, compteurs qui défilent
- Cohérence : chaque asset respecte bible.md. Compare régulièrement tes captures à la key art
- Performance : 60 fps visés sur le pc de l'utilisateur
En cas de conflit entre craft-game-floors et cette liste, applique la règle la plus exigeante.

## Outils de debug
Menu debug sur F1 : ajouter de l'argent, débloquer les améliorations, se téléporter, vitesse x10, capture d'écran HD. Indispensable pour itérer et tester vite.

## Journal de développement
Docs/JOURNAL.md, horodaté : étapes franchies, nombre de générations Higgsfield et Meshy, problèmes rencontrés et solutions trouvées. Sois précis et honnête.
3.5 Game design

* Docs/GDD.md : pitch, boucle, progression, économie (tableau des améliorations avec leurs coûts), mystère, et ce qui fait partie de la base ou viendra plus tard
* Docs/BACKLOG.md : les tâches, par ordre de priorité


Phase 4 : greybox jouable (pendant que tu travailles la DA)
La skill new-unity-project ne crée pas de code de gameplay : c'est à toi. Code la mécanique principale avec des formes simples (ProBuilder) : contrôleur du joueur, caméra, action principale, récolte, vente et premier palier d'amélioration. Toutes les valeurs dans des ScriptableObjects. Vérifie que ça tourne en Play Mode.

Phase 5 : direction artistique avec Higgsfield, puis STOP

1. Rédige ArtDirection/bible.md.
2. Moodboard : trois directions artistiques nettement différentes, de 6 à 8 images chacune, dans ArtDirection/moodboard/. Chaque direction doit servir le concept et rester réalisable avec Meshy.
3. Logo : trois ou quatre pistes par direction (Nano Banana Pro ou GPT Image, qui gèrent bien le texte).
4. Montre-moi les trois directions avec ta recommandation argumentée, ainsi que l'état de la greybox (capture ou courte description).

Attends ma validation. Si je te réponds « choisis », tu choisis toi-même et tu continues.
Une fois la direction validée : sélectionne 4 à 6 images d'ancrage dans ArtDirection/anchors/, finalise le logo et la key art, et dresse la liste complète des assets dans ArtDirection/assets.md.

Phase 6 : production des assets
Applique le pipeline artistique et le pipeline audio du CLAUDE.md : 3D via les fiches Higgsfield vers Meshy, textures et UI directement de Higgsfield, audio et voix via Higgsfield. Produis tout ce dont la base jouable a besoin, et rien de plus.

Phase 7 : la base jouable
Ce que la base doit contenir :

* Boot puis menu principal : une scène 3D animée en fond, le logo, les boutons Jouer, Continuer, Options et Quitter, avec la musique
* Scène de jeu : un environnement complet et beau autour de la zone de jeu (pas un plan vide), une lumière soignée et une ambiance sonore
* L'action principale, ultra satisfaisante : animation, particules, sons variés, légère secousse de caméra et retour visuel de la progression
* La boucle complète : récolter, vendre, puis acheter au moins trois paliers d'outil, visibles en 3D grâce aux modèles Meshy
* HUD : monnaie animée et progression globale, boutique, notifications
* Un personnage non joueur (marchand ou narrateur) modélisé et animé (au repos et en train de parler), avec des répliques doublées
* Une intro courte qui pose le décalage absurde, en texte et en voix
* Pause et options : volume musique / effets / voix, résolution, plein écran, qualité, sensibilité, champ de vision
* Sauvegarde et chargement automatiques en local, en JSON
* Le menu debug sur F1


Phase 8 : vérification et livraison

1. Passe le done gate de craft-game-floors.
2. Joue une partie complète en Play Mode, de l'intro jusqu'au troisième palier, sans aucune erreur dans la console.
3. Fais des captures (menu, gameplay, boutique, personnage) dans Docs/Screenshots/. Compare-les à la key art et corrige les écarts.
4. Mets à jour CHANGELOG.md et JOURNAL.md, puis fais un commit avec le tag v0.1-base.
5. Fais-moi un compte-rendu : ce qui est fait, comment lancer le jeu, les contrôles, les captures, et cinq idées prioritaires pour la suite. Rappelle-moi de relancer Claude Code depuis le dossier du projet pour les prochaines sessions, afin que le CLAUDE.md soit chargé.


Commence par la Phase 0, puis enchaîne jusqu'à la fin de la Phase 2.
