# Changelog

Toutes les modifications notables du jeu. Format inspiré de Keep a Changelog. Les versions suivent les tags git.

## [Non publié]

### Ajouté
- Appli macOS (Apple Silicon, Mono) construite dans `Builds/macOS/FORCE QUIT.app`, hors de git.
- Test `Tools/Unity/playtest_review.sh` : nouvelle partie écrite tout de suite, sortie du jeu qui sauvegarde même sans changement. `playtest_menus.sh` vérifie aussi le vrai verrou du curseur, en jeu et au retour au menu.
- Démarrage (scène Boot) : lecture et application des options, puis fondu vers le menu. Au premier lancement, un carton « Avant de commencer » (option de réduction des flashs, casque conseillé) reste 4 s ou jusqu'à une touche.
- Menu principal (scène MainMenu) sur une allée du hall copiée de la scène Game : baies, néons qui respirent, voyants qui clignotent, profondeur de champ, caméra Cinemachine qui avance et recule lentement. Au fond, l'écran de RITA : visage vert phosphore qui suit la souris, cligne des yeux et s'inquiète quand on survole « Quitter ». Logo provisoire (`Art/UI/Logo/Logo.png`, remplaçable sous le même nom). Boutons Jouer, Continuer (grisé sans sauvegarde, sinon QI et temps de jeu), Options et Quitter ; confirmation avant d'écraser une partie ; un mot de RITA en quittant.
- Pause sur Échap (Start à la manette) dans la scène Game : Reprendre, Options, Menu principal, Quitter le jeu, sous un post-it « PAUSE CAFÉ ». Le temps s'arrête, le curseur est libéré, le HUD se cache et le son baisse de 6 dB. La partie est sauvegardée avant le retour au menu et avant de quitter.
- Options en quatre onglets. Audio : volume général, musique, effets, voix, ambiance. Graphismes : résolution, affichage, qualité (Basse ou Haute), champ de vision (75 à 110° horizontaux). Contrôles : sensibilité (0,2 à 3), inversion verticale. Accessibilité : secousses de caméra (0 à 100 %), réduction des flashs (halo plafonné, moitié moins d'étincelles, pas de pulsation rapide de la pensée). Enregistrées à part dans `settings.json` et appliquées au lancement ; valeurs par défaut et bornes dans `Data/Save/Resources/SettingsDefaults.asset` ; bouton « Valeurs par défaut ».
- Kit d'interface de la bible (section 9), construit en code d'après `Data/UI/Resources/UiTheme.asset` : fenêtres beiges arrondies cernées d'encre, ombre portée, barre de titre en nappe à carreaux ; boutons en touches de clavier qui s'enfoncent ; curseurs, sélecteurs, post-it ; animations LitMotion hors du temps de jeu ; navigation à la souris, au clavier et à la manette. Sprites cuits par « FORCE QUIT > Cuire le kit d'interface ».
- Fondu au noir de 0,3 s entre les scènes, avec « Transfert de votre appel… ».
- AudioMixer `Audio/Mixers/Main.mixer` : groupes Music, SFX, Voice et Ambience sous Master, volumes exposés `MasterVol`, `MusicVol`, `SFXVol`, `VoiceVol`, `AmbienceVol` (« FORCE QUIT > Créer le mixeur audio »). Source de musique du menu en boucle sur Music, sans morceau pour l'instant.
- Niveau de qualité « PC Basse » : ombres de 1024 px sur 35 m en 2 cascades, ombres douces basses, sans SSAO ni fondu des LOD (« FORCE QUIT > Créer le préréglage de qualité basse »).
- Test `Tools/Unity/playtest_menus.sh` : démarrage, menu, options, pause, relance.
- Sauvegarde et chargement automatiques en local, en JSON (`save.json`, avec deux copies tournantes `save.bak1` et `save.bak2`) : argent, sac, outils et améliorations achetés, outil en main, QI de RITA, état de chaque baie (vie et étape), position et regard du joueur, temps de jeu, version du format. Écriture hors du thread principal dans un fichier temporaire, puis remplacement d'un coup. Un fichier abîmé retombe sur la copie de secours la plus récente, avec le message « Partie restaurée depuis la copie de secours ».
- Déclencheurs : toutes les 60 s si quelque chose a changé, juste après une vente ou un achat, à l'ouverture de la pause, quand la fenêtre perd le focus, en quittant et en revenant au menu.
- Au chargement, les lames éjectées sont reposées en tas au pied de leur baie, toujours de la même façon, et RITA dit « Rebonjour. » (en notification, en attendant sa voix).
- Signal de sauvegarde : une touche de clavier « S » tourne 1 s en bas à droite du HUD.
- API pour le menu principal : `SaveSystem.HasSave`, `TryPeek`, `NewGame`, `Continue`, `QuitToMenu`.
- Menu debug (F1) : Sauvegarder maintenant, Charger la sauvegarde, Effacer la sauvegarde.
- Réglages de la sauvegarde (nom du fichier, nombre de copies, intervalle, seuil de déplacement, scènes, durée du signal) dans `Data/Save/Resources/SaveConfig.asset`. Dans l'éditeur, les fichiers vont dans un sous-dossier `Editeur`, et rien n'est écrit hors du Play Mode.
- Test `Tools/Unity/playtest_save.sh` : partie jouée, sauvegardée, rechargée à l'identique ; déclencheurs ; fichier principal tronqué qui retombe sur la copie de secours ; aucune écriture hors du Play Mode.
- Greybox aux couleurs et à la lumière de la direction « Beige 1998 » : baies en beige plastique, lames et murs en beige ombré, moquette gris-bleu, vitres incolores, néons blancs, voyants et écrans en vert phosphore (le seul vert du hall), étiquettes et enseignes en rouge pizzeria, butin en or, cuivre et vert circuit, revendeur et borne en blanc nappe.
- Façades des lames redessinées (512 px) : baies de lecteurs, lecteur de disquette, grille d'aération, colonne de voyants verts, étiquette à bande rouge.
- Lumière et post-traitement de la scène Game selon la bible : tonemapping Neutral, bloom, Color Adjustments, White Balance, vignette couleur encre, SSAO réglée, brouillard exponentiel au carré couleur Brume, ambiance chaude, néons d'allée blancs tournés vers le sol, ombres en 3 cascades sur 60 m.
- Outil d'éditeur « FORCE QUIT > Appliquer le look Beige 1998 » (`BeigeLook.cs`), qui pose ces valeurs de départ.
- Test `Tools/Unity/playtest_look.sh` : 22 réglages comparés à la bible, valeurs de l'image (sombres, pas de noir pur, fond calme, vert rare), casse lumineuse à l'impact, couleurs du HUD.
- Direction artistique « Beige 1998 » : bible artistique définitive, six images d'ancrage provisoires et la liste de leurs corrections.
- GDD assemblé, avec l'économie simulée et le périmètre de la v0.1, et ses quatre critiques adverses.
- Projet Unity 6000.6.11f1 (URP), pour macOS et Windows, sans service en ligne.
- Arborescence du projet, assembly definitions `ForceQuit.<Module>`, scènes Boot, MainMenu et Game.
- Palette unique (`Palette.cs`) et bible artistique provisoire.
- Socle visuel de la scène Game : ciel procédural, brume, lumière froide, lumières d'allée, post-traitement (ACES, bloom, vignette), anti-aliasing SMAA.
- Décor de contrôle en cubes, façades de baies à voyants en textures procédurales.
- Documents : GDD, décisions, journal, outils.
- Contrôleur à la première personne : marche, course, saut, balancement de tête, champ de vision dynamique.
- Greybox jouable : 150 baies cassables en 6 étapes, débris physiques, butin (verre, cuivre, puces, barrettes, cartes graphiques) ramassé dans un sac limité en kg.
- Revendeur et borne de boutique : vente du butin, Sac cabas, Extincteur (palier 2), Hache d'incendie (palier 3), changement d'outil avec 1 et 2.
- Pensée de RITA qui se cache dans les baies, fuit et se laisse acculer ; coup critique sur sa baie ; QI de RITA.
- Sensations d'impact : étincelles, éclats de verre, micro-pause, secousse de caméra, recul du clavier.
- HUD : argent animé, sac, QI de RITA, invite d'interaction, notifications.
- Menu debug (F1) : argent, tout débloquer, téléportation, vitesse ×10, capture d'écran HD, recommencer.
- Polices Inter et Fredoka (OFL).

### Modifié
- Champ de vision réglé en degrés horizontaux (90° par défaut, comme le GDD), converti en vertical selon le format de l'écran : 58,7° verticaux en 16:9, contre 62° avant. `PlayerTuning.baseFieldOfView` retiré.
- Les secousses de caméra suivent l'option d'accessibilité ; le HUD se cache pendant la pause.
- « Recommencer la partie » (F1) passe par `SaveSystem.NewGame()` : la partie en cours devient la première copie de secours au lieu d'être réécrite par la suivante.

### Corrigé
- Quitter le jeu sauvegarde toujours la partie en cours, comme le demande le GDD : avant, rien n'était écrit si rien n'avait changé, et le temps de jeu et les petits déplacements étaient perdus.
- Après « Nouvelle partie », quitter aussitôt ne fait plus revenir l'ancienne partie par « Continuer » avec le message « Partie restaurée depuis la copie de secours » : la nouvelle partie est écrite dès son chargement, l'ancienne reste la première copie de secours.
- « Quitter le jeu » dans la pause n'écrit plus la partie deux fois de suite, ce qui poussait une copie de secours utile hors de la rotation.
- `playtest_look.sh` était rouge depuis l'ajout du menu : le fond du tube cathodique (`TubeDark` `#0E1A10`, prescrit par la bible) était compté comme une matière plus sombre que l'encre.
- Les 21 matériaux de `Art/Materials` (arrondis de `_Color`), les atlas dynamiques des quatre polices (vidés par la construction, regarnis en jeu) et le préfiltrage des shaders recalculé par URP à la construction sont enregistrés : l'arbre de travail est de nouveau propre.
- `playtest_fixes.sh`, étape 2 : la touche est relâchée dès le premier élan. Le relâchement dépendait de la latence de `script eval` (environ 1 s) et laissait partir un second coup.
- Changer d'outil pendant un coup n'applique plus les dégâts du nouvel outil : le coup garde l'outil qui l'a lancé. Cadence des coups stable quel que soit le nombre d'images par seconde.
- Les coups critiques affichent bien « CRITIQUE » : le HUD reçoit l'information au lieu de la deviner d'après la perte de QI.
- La pensée de RITA ne reste plus bloquée dans une baie cassée quand aucune baie n'est à bonne distance.
- Le butin n'est plus perdu au-delà de 160 objets au sol : le plus ancien encore en vol est figé.
- Plus d'avertissements physiques au-delà de 120 débris.
- « Recommencer la partie » recharge vraiment la scène : baies, QI, butin au sol, curseur et vitesse du jeu.
- Le menu debug n'existe plus dans le jeu final : il reste dans l'éditeur, dans les builds de développement et avec l'option de lancement `-debug`.
- Secousse de caméra dans la bonne direction (recul), qui continue pendant la micro-pause d'impact.
- Regard à la manette normal pendant la micro-pause, plus de fausse réception de saut après une pause.
- Mémoire : matériaux de contour du texte partagés, animations du HUD liées à leurs objets, abonnements retirés à la destruction, textes d'interaction mis en cache.

### Modifié
- `Palette.cs` reprend la palette définitive de la bible (section 2), plus le cuivre du butin et le manteau du revendeur.
- HUD aux couleurs de la bible : argent en or, QI en rouge 7 segments, textes en blanc nappe à contour d'encre épaissi, pertes de QI et alertes en rouge pizzeria, touche d'action en jaune post-it. Menu debug en encre et blanc nappe.
- La pré-production est rangée dans le projet : `CLAUDE.md` à la racine ; brief, concepts, recherche et GDD dans `Docs/` ; key arts de la Phase 2 dans `ArtDirection/keyart/preprod/`.
- Lames éjectées : elles glissent hors de la baie et tombent au pied du joueur (1,8, 2,3 ou 2,8 m/s selon l'outil) au lieu de partir vers la caméra.
