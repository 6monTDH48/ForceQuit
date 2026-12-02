# Changelog

Toutes les modifications notables du jeu. Format inspiré de Keep a Changelog. Les versions suivent les tags git.

## [Non publié]

### Ajouté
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

### Corrigé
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
- La pré-production est rangée dans le projet : `CLAUDE.md` à la racine ; brief, concepts, recherche et GDD dans `Docs/` ; key arts de la Phase 2 dans `ArtDirection/keyart/preprod/`.
- Lames éjectées : elles glissent hors de la baie et tombent au pied du joueur (1,8, 2,3 ou 2,8 m/s selon l'outil) au lieu de partir vers la caméra.
