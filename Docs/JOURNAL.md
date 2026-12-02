# Journal de développement

Horodaté, le plus ancien en haut. Les comptes de rendus et de modèles Blender sont tenus à chaque étape.

## 2026-11-30 — Phases 0 et 1
- Outils vérifiés sur le Mac : Unity CLI 1.1.0, Blender 5.2.2, git 2.54, git-lfs 3.8.1, ffmpeg 9.0.2, Python 3.13 avec numpy, Node 22.
- Higgsfield écarté par l'utilisateur (trop cher).
- Recherche sur la tendance des jeux à « tâche absurde » et incrémentaux : `Docs/Research/tendance.md`.
- Première série de trois concepts (SHEAR MOUNTAIN, HAUL AWAY, SUNJAR), refusée par l'utilisateur : pas assez fun à jouer, univers qui ne lui plaisait pas.

## 2026-12-01 — Phase 2
- Meshy écarté par l'utilisateur. Toutes les images seront des rendus Blender.
- Kit de rendu Blender écrit (EEVEE, nuées d'objets par Geometry Nodes, brouillard local, titres en surimpression) : `Tools/Blender/kit.py`.
- 24 concepts écrits sous six angles, 10 gardés après notation, 3 présentés : STOMPWAY, FORCE QUIT, NOISE COMPLAINT. Voisins sur Steam vérifiés et corrigés.
- Rendus Blender : 10 images finales (3 key arts avec titre, leurs 3 versions sans titre, 1 planche, 3 capsules) et 503 rendus de travail (essais, critiques, finitions). Modèles Blender : aucun exporté.
- Problèmes et solutions :
  - image noire : un volume branché sur le monde bloque le soleil et le ciel dans EEVEE. Solution : brouillard en cube local, ou brume par la passe Mist ;
  - image brûlée : le disque solaire du ciel s'ajoutait à la lampe soleil. Solution : disque coupé, ciel à faible intensité ;
  - nœuds de compositing disparus dans Blender 5.2 (Composite, MixRGB, Math...). Solution : `NodeGroupOutput`, `ShaderNodeMix`, `ShaderNodeMath`.

## 2026-12-02 — Choix du concept et Phase 3
- FORCE QUIT choisi par l'utilisateur, dans la nuit.
- Session Unity rétablie (connexion de l'utilisateur dans le navigateur), licence Unity Personal activée.
- eSpeak NG 1.52.0 installé avec Homebrew, avec l'accord de l'utilisateur.
- Installation de l'éditeur Unity 6000.6.11f1 lancée.
- GDD, économie simulée et backlog : écriture lancée en parallèle (trois brouillons, un assemblage, quatre critiques adverses, une révision).

## 2026-12-02 — Projet Unity et socle visuel
- Éditeur Unity 6000.6.11f1 installé, puis le module Windows Build Support (Mono). Il reste 10 Go libres sur le disque.
- Projet créé par `unity projects create` (modèle URP 3D, sans Unity Cloud) dans `Jeu Claude/ForceQuit`. Dépôt git local, git-lfs, `.gitignore` Unity complété.
- Première ouverture bloquée par la fenêtre des conditions d'utilisation de l'éditeur. Elle a été acceptée sur le Mac, puis l'éditeur a démarré.
- Paquets ajoutés par la CLI. PrimeTween impossible à installer par URL git, remplacé par LitMotion. Deux erreurs passagères du rechargement de domaine après les installations, puis console propre.
- Arborescence du brief, 9 assembly definitions `ForceQuit.<Module>`, réglages (Force Text, méta visibles, Linear, nom affiché FORCE QUIT), scènes Boot, MainMenu et Game dans le build.
- Incident : un script a enregistré la scène active alors qu'elle n'avait pas encore de fichier. L'éditeur a ouvert la fenêtre « Enregistrer sous » de macOS et s'est figé 3 minutes. Diagnostic par capture d'écran et liste des fenêtres. Solution : fermeture forcée de l'éditeur par la CLI (aucun travail perdu), réouverture, puis enregistrement seulement si la scène a déjà un chemin.
- Socle visuel de la scène Game, en 5 captures comparées à la key art :
  - ciel procédural, ambiance en trois tons, brume, lumière principale froide, 18 lumières d'allée, anti-aliasing SMAA, Global Volume (ACES, bloom, vignette, contraste, balance des blancs) ;
  - décor de contrôle en cubes : sol, plafond, 104 blocs de baies, chemins de câbles, marquages au sol ;
  - textures procédurales des façades (126 voyants), générées dans Unity ;
  - trois défauts trouvés en regardant les captures et en mesurant leur luminosité : brume trop noire, matières trop sombres, et profil de post-traitement appliqué deux fois.
- Le changement d'un script hors de l'éditeur n'est recompilé qu'après `AssetDatabase.Refresh()`. La commande `script recompile` seule ne voit pas le fichier modifié.
- Console : 0 erreur. 32 avertissements, tous dus aux assembly definitions encore vides.
- Rendus Blender : aucun à cette étape. Modèles Blender : aucun.

## 2026-12-02 — Contrôleur et greybox jouable (Phase 4)
- Contrôleur à la première personne (Input System, Cinemachine 3) : marche, course, saut, balancement de tête, réception, champ de vision dynamique. Vérifié par un joueur virtuel (clavier et souris ajoutés par l'Input System).
- Bug trouvé au test : saut de 0,17 m au lieu de 1 m. Cause : l'éditeur en arrière-plan tourne à 20-30 images/s avec des pas de temps irréguliers. Solution : intégration exacte de la gravité et pas de temps plafonné à 0,1 s ; saut mesuré à 1,00 m.
- Polices Inter et Fredoka converties en TTF sans installation (module brotli remplacé par le binaire Homebrew), ressources essentielles de TextMeshPro importées.
- Code de la boucle : baies à étapes, débris physiques, butin, sac en kg, revendeur, borne de boutique, outils et améliorations en ScriptableObjects, QI de RITA, pensée qui se cache et fuit, effets d'impact (étincelles, éclats, micro-pause, secousse), HUD et menu debug F1.
- Scène Game : les 52 blocs de façade remplacés par 150 baies cassables (prefab ProBuilder), revendeur et boutique à l'accueil, points de téléportation, clavier en main sur caméra superposée.
- Test automatique de la boucle complète (`Tools/Unity/playtest_greybox.sh`) : 5 baies cassées au clavier en 6 coups chacune, sac plein à 19,85 kg sur 20, vente de 4,82 €, achat du Sac cabas puis de l'Extincteur et de la Hache (4 et 10 PV par coup), menu F1, chasse puis coup critique sur la pensée acculée. Console : 0 erreur, 0 avertissement.
- Problèmes trouvés en regardant les captures, et solutions :
  - voyants affichés sous les lames : `EditorUtility.CopySerialized` ne met pas à jour le maillage sur la carte graphique. Solution : écrire le maillage par l'API `Mesh` ;
  - tous les coups dans le vide au premier test : nombres décimaux sans `f` dans le script de test, téléportation jamais faite ;
  - revendeur invisible pour le regard : collision de 1 m de haut sous la ligne des yeux. Solution : collision à hauteur du personnage ;
  - pensée de RITA impossible à coincer : elle fuyait en survolant le joueur. Solution : règle de marge de 2,5 m ;
  - lames éjectées droit dans la caméra : départ sur les côtés et vers le bas ;
  - notifications de butin empilées : regroupées par type (« Puce ×4 ») ;
  - abonnements de test conservés d'une session à l'autre (rechargement de domaine désactivé). Solution : remise à zéro des événements statiques.
- Relecture adverse du code lancée (quatre relecteurs, un sceptique par zone).
- Rendus Blender : aucun à cette étape (les directions artistiques tournent en parallèle). Modèles : 9 maillages ProBuilder (baie, porte, lame, voyant, clavier et touches, comptoir, borne, écran).

## 2026-12-02 — Relecture adverse et corrections
- Relecture adverse du code de la greybox (8 agents) : 21 anomalies confirmées, 1 rejetée, aucune bloquante. Toutes corrigées dans 15 scripts.
- Nouveau test `Tools/Unity/playtest_fixes.sh`, 10 vérifications, toutes réussies : cadence du clavier 0,400 s, changement d'outil en plein coup → 1 PV au lieu de 10, « CRITIQUE −17 QI » affiché, pensée qui se replie puis repart, 52 baies et 978 objets au sol sans avertissement, relance propre, menu debug détruit ouvert sans bloquer le joueur. Tests complets rejoués : 0 erreur, 0 avertissement.
- Contre-relecture des corrections (9 agents) : 2 points mineurs confirmés et corrigés. Les contours du texte du HUD ne s'affichaient jamais (mot-clé OUTLINE_ON absent, défaut antérieur) ; une petite fuite inutile due à `AddTo(this)`. Variante de shader du contour ajoutée aux shaders préchargés.
- Lames éjectées : elles glissent hors de la baie et basculent vers le bas (1,8, 2,3 ou 2,8 m/s selon l'outil). Dernier réglage compilé sans erreur, rafale de captures au ralenti prise mais pas encore regardée.
- Rendus Blender : aucun. Modèles : aucun nouveau.


## 2026-12-02 20:30 — Phase 5 : bible et ancrages, arrêt des agents
- Directions artistiques et pistes de logo commitées (`ff5d98c`). Les quatre pistes de B montrées à l'utilisateur.
- Fin du workflow du GDD relancée : l'assemblage est fini (section 23 « Arbitrages ») et les quatre critiques adverses sont faites, avec 9 points bloquants, 42 importants et 33 mineurs. Elles sont gardées dans `Docs/_brouillons/critiques-gdd.md`.
- Workflow de la Phase 5 relancé pour B : la critique de la direction est écrite (`ArtDirection/moodboard/B_beige-1998/CRITIQUE.md`), avec six ancrages et leurs corrections.
- Les deux workflows ont été arrêtés à la demande de l'utilisateur, qui approche de sa limite d'usage hebdomadaire. Pas encore faits : la révision du GDD, le backlog, les nouveaux rendus des ancrages, le logo final, la key art B, `ArtDirection/assets.md`.
- Claude a écrit lui-même la bible définitive, à partir de la fiche B et de la critique, et a copié six planches du moodboard comme ancrages provisoires, avec la liste de leurs corrections.
- Pré-production rangée dans le projet. `Docs/economy/model.py` relancé depuis son nouveau dossier : sans erreur.
- Rendus Blender : aucun à cette étape. Modèles : aucun nouveau.

## 2026-12-02 22:00 — Look « Beige 1998 » sur la greybox
- `Palette.cs` remplacée par la palette de la bible (33 couleurs, noms de la section 2). Ajouts : `Copper` (`#C8763E`, le cuivre du butin n'avait pas de code) et `MarcoCoat` (`#6E6252`, section 8), notés dans la bible. HUD et menu debug passés aux nouvelles couleurs.
- Nouvel outil d'éditeur `BeigeLook` : 26 matériaux recolorés, dont 2 de particules et 2 nouveaux (`M_Wall` pour les murs et dos de baies, `M_Accueil` pour le comptoir et la borne), façades des lames redessinées par script, volume, SSAO, ombres, brouillard, ambiance, lumières, particules, enseignes. Tout passe par l'API de l'éditeur ; la scène Game est enregistrée par `EditorSceneManager.SaveScene`.
- Réglages faits en regardant les captures, et mesurés (luminance par Python) :
  - plafond en beige ombré : brun olive ; en encre douce : un trou noir (11,9 % de l'image sous 20 % de luminance). Solution : beige ombré, chemins de câbles en encre douce, lumière d'ambiance du bas plus neutre. 3,1 % de sombres, comme le demande la bible (les ancrages en ont 1,2 %) ;
  - néons d'allée en lumières ponctuelles : taches brûlées au plafond à 60 cm. Solution : projecteurs de 160° tournés vers le sol ;
  - étincelles blanches et laiteuses : couleur jaune étincelle seule, intensité 1,8 au lieu de 2,2. Vitre fêlée trop opaque (0,55) : 0,32. Éclats de verre gris : blancs ;
  - HUD illisible sur un fond clair : texte d'encre à contour clair essayé, effacé par le contour de TextMeshPro sur Inter SemiBold. Retenu : textes clairs, contour d'encre opaque de 0,28 à 0,34 ;
  - mur d'accueil éblouissant derrière le revendeur : mur en beige ombré, lampes d'accueil à 0,8 ;
  - clavier tenu en main trop blanc : la caméra superposée n'a pas de post-traitement (pas de tonemapping). Compensé par des matières plus sombres (beige jauni et beige plastique).
- Comparaison aux ancrages par échantillons de pixels : baie `#B2AC8E` contre `#AFAD88`, plafond `#554F3A` contre `#635E44`, moquette `#747D7B` contre `#7D978F`. Il manque surtout les grands néons et l'écran de RITA, qui donnent aux ancrages leurs blancs.
- `playtest_fixes.sh` échouait à l'étape 2 (deux coups au lieu d'un), sans lien avec les couleurs : `script eval` met environ 1 s ici, la touche restait enfoncée 0,99 s pour une cadence de 0,4 s (mesuré). La touche est maintenant relâchée au premier élan.
- À l'enregistrement, URP a remis `PC_Renderer.asset` à son format 3, et la scène contenait des hauteurs d'enseignes (2,2 m) jamais enregistrées depuis l'incrément précédent : elles sont enregistrées.
- Tests : compile.sh 0 erreur, 0 avertissement ; `playtest_greybox.sh`, `playtest_hunt.sh` et `playtest_fixes.sh` verts, console vide ; nouveau `playtest_look.sh` : 22 réglages et 6 contrôles d'image réussis.
- Captures : `Docs/Screenshots/2026-12-02_beige_{allee,casse,revendeur,pensee,impact}.png`.
- Rendus Blender : aucun. Modèles : aucun nouveau. Une texture procédurale (façade des lames) redessinée par script dans Unity.

## 2026-12-02 22:35 — Phase 7 : sauvegarde et chargement automatiques
- Départ propre : arbre git sans changement, compilation sans erreur ni avertissement.
- Module `ForceQuit.Save` écrit (4 fichiers) : format `SaveData` (version 1, calqué sur l'exemple réduit du GDD), réglages `SaveConfig`, fichiers `SaveFiles` (fichier temporaire puis `File.Replace`, deux copies tournantes, mise de côté du fichier abîmé), et `SaveSystem` (déclencheurs, chargement, API du menu). Le GDD range Save sous Progression : chaque module inscrit sa part par `ISaveParticipant` (`GameSession`, `RitaBrain`, `FirstPersonController`), voir `DECISIONS.md`. Aucune scène modifiée.
- Ajouts dans les autres modules : `Rack.Restore` (étapes rejouées sans butin ni événement, lames reposées en tas par `Debris.Place`), `RackSaveCodec` (5 octets par baie en base64), `Bag.Restore`, `EconomyConfig.loot` (rempli par l'API de l'éditeur), touche « S » qui tourne 1 s et messages de chargement dans le HUD, trois boutons de sauvegarde dans le menu F1.
- Problème : la scène Game était marquée modifiée dans l'éditeur. Pour savoir ce qui ne serait pas enregistré, j'en ai enregistré une copie dans `Temp/` (`SaveScene` en copie) : identique au fichier commité. Mais cet enregistrement a aussi écrit 21 matériaux de `Art/Materials` restés modifiés en mémoire ; la seule différence est un arrondi de la couleur héritée `_Color` (sixième ou septième décimale). Leur remise à l'état commité (`git checkout`) a été refusée par le contrôle des permissions : ils restent modifiés dans l'arbre de travail, hors du commit. Sans effet visible ; à annuler ou à commiter tels quels.
- Problème : les tas de lames régénérés au chargement étaient trop alignés (première capture). Décalages et rotations aléatoires élargis (déterministes) ; encore propres comparés à une vraie chute, suffisant pour la greybox.
- Le test de sauvegarde est passé du premier coup ; rien à corriger dans les écritures (`File.Replace` sous Mono sur macOS, copie de secours écrasée à la troisième écriture).
- Tests : compile.sh 0 erreur, 0 avertissement ; `playtest_greybox.sh`, `playtest_hunt.sh` et `playtest_fixes.sh` verts, console vide (le menu F1 « Recommencer » passe maintenant par `SaveSystem.NewGame()`) ; nouveau `playtest_save.sh` vert : état identique après rechargement (argent, sac, outils, amélioration, outil en main, QI, 5 baies abîmées dont 2 à vie fractionnaire, 12 lames au sol, position et regard), sauvegardes après la vente (0 → 1), après deux achats (1 → 3), par intervalle (réduit à 2 s pour le test) et à la pause ; fichier de 2,0 Ko ; `save.json` tronqué au tiers : chargement de `save.bak1` sans les 1,23 € ajoutés ensuite, message affiché, aucune erreur ni aucun avertissement ; hors du Play Mode, aucun fichier touché.
- Captures : `Docs/Screenshots/2026-12-02_sauvegarde_{1_signal,2_avant,3_apres,4_secours}.png`.
- Rendus Blender : aucun. Modèles : aucun nouveau.

## 2026-12-02 23:40 — Phase 7 : démarrage, menu principal, pause et options
- Départ : le commit de la sauvegarde ; les 21 matériaux de `Art/Materials` aux arrondis de `_Color` (voir l'entrée précédente) sont toujours modifiés, laissés hors du commit. Rien n'a été mis de côté dans `inacheve`.
- Écrit : options (`GameSettings`, `SettingsDefaults`, `SettingsService`), mixeur (`AudioConfig`, `MixerController`), réduction des flashs (`FlashReduction`), kit d'interface (`UiTheme`, `UiKit`, `KeyButton`, `OptionSlider`, `OptionSelector`, `RowFocus`), écrans (`ScreenFader`, `BootFlow`, `MainMenuScreen`, `MenuBackdrop`, `OptionsScreen`, `ConfirmDialog`, `PauseMenu`) et cinq outils d'éditeur (`MixerBuilder`, `UiKitBaker`, `MenuSceneBuilder`, `QualityPresetBuilder`, `QualityLevelGuard`). Scènes Boot et MainMenu reconstruites par `MenuSceneBuilder`, pause ajoutée à Game (45 lignes de plus dans la scène, rien d'autre).
- Problème : un mixeur neuf n'a aucune vue et `AddGroupToCurrentView` levait `IndexOutOfRangeException`. Solution : créer d'abord une `MixerGroupView` par réflexion. Groupes et paramètres exposés créés sans toucher au YAML.
- Problème : `MenuSceneBuilder` refusait de partir, la scène Game étant marquée modifiée. Une copie enregistrée dans `Temp/` était identique au fichier commité : le marqueur était faux, `BuildAll(true)` l'ignore.
- Problème : sur la vue Game de l'éditeur (format 2:1), la fenêtre du menu sortait de l'image. Solution : mise à l'échelle sur la hauteur.
- Problème : le test laissait les touches enfoncées environ 1 s (latence de `script eval`), la navigation se répétait et finissait sur « Quitter ». Solution : relâcher la touche 0,12 s après, dans le même appel.
- Problème : un reflet vert vif sur la vitre de l'écran de RITA. Solution : vitre moins lisse (0,7), lueur baissée.
- Problème : fermer les options perdait la suite (la fenêtre était désactivée avant l'appel) ; deux fondus enchaînés se bloquaient. Corrigés dans `OptionsScreen` et `ScreenFader`.
- Problème : le sélecteur de qualité affichait « Basse » alors que le jeu tournait en « PC ». Cause : en Play Mode, Unity retire les niveaux exclus de la plateforme (« Mobile »), et « PC » devient le niveau 0. Solution : qualité enregistrée par nom, libellés associés aux noms, et un vrai niveau « PC Basse » (copies de `PC_RPAsset` et `PC_Renderer`, SSAO coupée, ombres réduites). Le test vérifie le niveau et l'asset de rendu à chaque changement et après la relance.
- Retouches après les captures : onglet actif peu visible (texte rouge sur touche claire enfoncée), flèches des sélecteurs trop petites (« < » et « > » en 38 px).
- Tests : compile.sh 0 erreur, 0 avertissement ; nouveau `playtest_menus.sh` vert (33 vérifications et 2 contrôles de console, vides) ; `playtest_greybox.sh`, `playtest_hunt.sh`, `playtest_fixes.sh` et `playtest_save.sh` verts, console vide. `playtest_look.sh` n'a pas été relancé (il ne lit ni le champ de vision ni la qualité).
- Non vérifié : la manette (aucune n'est branchée), la résolution et le plein écran (appliqués seulement dans un build), les performances du niveau « PC Basse ».
- Captures : `Docs/Screenshots/2026-12-02_menu_{principal,options,options_graphismes,pause,pause_options}.png`.
- Rendus Blender : aucun. Modèles : aucun nouveau. Quatre sprites d'interface cuits par script dans Unity (coins arrondis plein et contour, carreaux de nappe, point).

