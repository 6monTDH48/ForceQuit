# FORCE QUIT : périmètre de la greybox et de la v0.1-base

Brouillon du 2 décembre 2026, rédigé par Claude. Statut : proposition, à valider par l'utilisateur, puis à fusionner dans `Docs/GDD.md` avec le design et l'économie écrits en parallèle.

Sources :
- la fiche du concept (`Docs/CONCEPTS.md`, section 2), la key art (`ArtDirection/keyart/preprod/FORCE_QUIT.png`) et son script (`ArtDirection/keyart/preprod/scenes/force_quit.py`) ;
- `Docs/Research/tendance.md`, `Docs/BRIEF.md` (phases 3.4, 4, 7 et 8) et `CLAUDE.md` ;
- `Docs/DECISIONS.md`, `Docs/JOURNAL.md` et `Docs/TOOLS.md` (section Unity) ;
- le socle du projet `ForceQuit/` : scènes, scripts, assembly definitions, carte d'actions, paquets, bible provisoire (`ArtDirection/bible.md`) ;
- le brouillon de design `Docs/_brouillons/design.md`, tel qu'il était au moment de la rédaction (sections 1 à 17) ;
- le modèle d'économie en cours, `Docs/economy/model.py` (butin, outils, catalogue, pots-de-vin) ;
- les références de la skill craft-game-floors (done gate, playable-loop, game-shell, camera-rigs, game-feel, game-audio, vfx, scene-lighting, character-motion, art-direction, visual-scorecard).

Règle de lecture :
- Ce document fixe le contenu de la tranche : le lieu, les écrans, les assets, les budgets et les cibles de temps. Quand le design a déjà tranché une règle qui touche la tranche, ce document la reprend et le dit.
- Les prix, les gains, les montants et les points viennent de `economy/`. Les noms propres et le ton final des répliques viennent du GDD. Hall Général, Valcendre, Marco et « intérimaire n° 38 » sont des noms provisoires du design.
- Un chiffre marqué « provisoire » sert seulement à faire tourner la greybox. Il vit dans un ScriptableObject et sera remplacé.
- Les écarts qui restent avec le design et l'économie sont listés en section 8.

---

## 0. En bref

- **Le lieu.** L'aile sud-est du Hall Général, au fond du hall, côté vallée. Le monte-charge s'y ouvre face au dôme : le visage de RITA est au point de fuite des allées, comme sur la key art. La zone fait 20 × 47,4 m, en trois blocs : 9 allées, 18 rangées de 18 baies (324 baies), plus 1 baie d'accueil et 4 baies mobiles, soit 329 baies cassables. Autour : une verrière sur la vallée, un local technique, et le reste du Hall Général (environ 5 700 baies dessinées par lots) derrière des grilles. Au-dessus, par le monte-charge : le parking et la camionnette de Marco.
- **Les trois paliers d'outil en 3D.** Le clavier (au départ, avec ses améliorations visibles), l'extincteur (vers 11 min) et la hache (vers 30 min). Les paliers 4 à 6 sont verrouillés dans la boutique.
- **Les personnages.** RITA, le visage holographique géant, est animée au repos et en parlant, et doublée avec eSpeak NG. Marco, le revendeur, est modélisé et animé au repos et en parlant ; ses répliques s'affichent en sous-titres sur un babillage synthétisé, comme le propose le design. RITA porte la voix, Marco porte le corps.
- **L'intro.** Un carton, la descente en monte-charge, les portes qui s'ouvrent, la voix de RITA. Le joueur a la main à 9 s.
- **Le menu.** Le Hall Général vivant et, au premier plan, l'instant du coup de la key art, figé.
- **La durée.** Environ 30 min jusqu'à la hache et 40 min pour raser l'aile. La partie de vérification dure environ 40 min de jeu.
- **Les budgets.** 150 corps physiques actifs, 30 baies réelles (la bulle), 1 lumière ombrée et 20 lumières non ombrées au plus, 2 000 particules, moins de 2,5 Go de mémoire.
- **Les répliques.** 38 répliques de RITA, toutes tirées du plan des 250 du design (15 % du plafond), la quarantaine de fragments par langue qui lit les montants, et 15 répliques de Marco.

---

## 1. Lecture du brief, puce par puce

### Phase 4 : greybox jouable

| Puce du brief | Ce que ça devient dans FORCE QUIT | Section |
|---|---|---|
| Contrôleur du joueur | Le `FirstPersonController` du socle, réglé sur les valeurs du design : marche, course, saut, accroupi | 2.3 |
| Caméra | Le `PlayerCameraRig` du socle (Cinemachine 3), plus Impulse et l'outil en main sur son propre calque | 2.4 |
| Action principale | Frapper une baie au clavier : 9 coups par baie, traque de la pensée, critique | 2.5 |
| Récolte | Le butin file dans le sac quand on passe dessus | 2.6 |
| Vente | Le comptoir de Marco : « TOUT VENDRE » | 2.7 |
| Premier palier d'amélioration | L'extincteur : geler une baie en surchauffe, puis la briser | 2.8 |
| Formes simples (ProBuilder) | Salle, baies, comptoir et monte-charge en blocs ProBuilder, avec les noms de l'art final | 2.2, 2.11 |
| Valeurs dans des ScriptableObjects | 32 types listés, dont 19 dès la greybox | 2.9 |
| Vérifier que ça tourne en Play Mode | 12 contrôles, dont un test Play Mode automatique | 2.12 |

### Phase 7 : la base jouable

| Puce du brief | Ce que ça devient dans FORCE QUIT | Section |
|---|---|---|
| Boot, puis menu : scène 3D animée, logo, Jouer, Continuer, Options, Quitter, musique | Boot avec préchauffage et avertissement des flashs ; menu sur le Hall Général vivant et le coup figé ; logo de la key art ; boutons en touches de clavier (Continuer, Nouvelle partie, Options, Crédits, Quitter) ; musique d'attente | 3.7 |
| Scène de jeu : environnement complet et beau, lumière soignée, ambiance sonore | L'aile sud-est, le hall lointain dans la brume, la verrière sur la vallée, le local technique, le parking ; néon glacier, lune, lumière chaude de la camionnette ; des machines qui se taisent à mesure qu'on casse | 3.1, 3.8 |
| Action principale ultra satisfaisante | La recette de la section 4 du design : casse en plusieurs temps, gel d'image aux changements d'état, touches qui s'envolent, « −2 QI », portiques du QI, plafonniers qui tombent | 3.3 |
| Boucle complète, au moins trois paliers d'outil visibles en 3D | Clavier, extincteur, hache : en main, sur le panneau perforé de la camionnette, en polaroïd dans la boutique | 3.2, 3.4 |
| HUD : monnaie animée, progression globale, boutique, notifications | Argent qui défile, QI et série, post-it d'objectif avec l'avancement de l'aile et du datacenter, sac par matière, post-its de notification | 3.9 à 3.11 |
| Personnage non joueur modélisé, animé (repos et parole), répliques doublées | RITA porte la voix ; Marco porte le corps | 3.5 |
| Intro courte, texte et voix, qui pose le décalage absurde | « Je gère quarante-huit mille baies. Et vous avez apporté… un clavier. » | 3.6 |
| Pause et options | Post-it « PAUSE CAFÉ » ; options en cinq onglets (Jeu, Contrôles, Graphismes, Audio, Accessibilité) | 3.14 |
| Sauvegarde et chargement automatiques en JSON | `save.json` et deux copies tournantes, `settings.json`, écriture atomique | 3.15 |
| Menu debug F1 | Le socle du CLAUDE.md et les ajouts du design | 3.16 |

### Phase 8 : vérification et livraison

| Puce du brief | Ce que ça devient | Section |
|---|---|---|
| Done gate de craft-game-floors | Six axes à 3 ou plus, console sans erreur, contrôle en Play Mode, builds macOS et Windows | 4.4 |
| Partie complète de l'intro au troisième palier, sans erreur | 23 étapes, jouées par un pilote automatique, environ 40 min de jeu | 4.1, 4.2 |
| Captures comparées à la key art | 15 captures, dont la « pose key art » | 4.3 |
| CHANGELOG, JOURNAL, tag v0.1-base | Après la vérification | 4.4 |
| Compte-rendu | Ce qui est fait, lancement, contrôles, captures, cinq idées pour la suite | 4.4 |

---

## 2. La greybox (Phase 4)

### 2.1 But et point de départ

**Le but.** Prouver dans une seule scène, avec des formes ProBuilder, que la boucle « frapper, traquer, ramasser, vendre, acheter l'extincteur » est déjà amusante. La greybox sert aussi de banc d'essai pour les trois risques techniques du concept : la bascule entre baies réelles et baies dessinées par lots, le budget des corps physiques, et l'éclairage par allée.

**Le socle existe déjà** (Phase 3, voir `Docs/JOURNAL.md`) :
- les scènes `Boot`, `MainMenu` et `Game`, dans le build ;
- le prefab `Player`, avec `FirstPersonController`, `PlayerCameraRig`, `PlayerInputReader` et `PlayerTuning` (`Data/Player/PlayerTuning.asset`) ;
- la carte d'actions `Settings/Input/ForceQuitActions.inputactions` ;
- les 9 assembly definitions `ForceQuit.<Module>` ;
- `Palette.cs` et `GameCursor.cs` dans Core ;
- le socle visuel de `Game` : ciel procédural, ambiance en trois tons, brume, lumière principale froide, 18 lumières d'allée, SMAA, `GameVolumeProfile`, et un décor de contrôle en cubes ;
- les paquets : Input System, Cinemachine 3, ProBuilder, Shader Graph, URP, uGUI et TextMeshPro, Test Framework, Pipeline et LitMotion.

La greybox remplace le décor de contrôle de `Game`, sans changer de scène. Elle évolue ensuite vers la v0.1. Une capture de la greybox accompagne la présentation des directions artistiques (Phase 5).

### 2.2 Contenu de la scène et formes ProBuilder

| Élément | Forme ProBuilder | Quantité |
|---|---|---|
| Sol, murs, plafond | plans et cubes | 1 salle de 20 × 24 m |
| Monte-charge (point d'apparition) | cube creux avec deux portes | 1 |
| Boulevard | sol plat de 6 m | 1 |
| Baie d'accueil | châssis, porte, 6 lames avec leurs cartes, 2 ventilateurs, colonne de voyants | 1 |
| Allée de test | 2 rangées de 18 baies face à face, en impasse au nord | 36 baies |
| Baies mobiles en surchauffe | la même baie sur roulettes, matériau rouge | 4, devant un sas |
| Chemins de câbles et boîtes de jonction | cubes fins au-dessus des rangées ; une boîte au bout sud de chaque rangée, une pour la baie d'accueil | 2 chemins, 3 boîtes |
| Comptoir de Marco | cube, plan de travail, zone d'interaction, au bout du boulevard (le trajet en monte-charge arrive avec la v0.1) | 1 |
| Champ de test lointain | baies dessinées par lots derrière une grille | 2 000 |
| Éclats pré-cassés | cubes et prismes en 3 variantes | pool de 60 |
| Butin | petits cubes colorés par matière, plus des particules | pool de 80 |
| La pensée | impulsion émissive de 1 m dans le chemin de câbles | 1 |

Les couleurs viennent toutes de `Palette.cs`, une par rôle. Les lumières : la lumière principale du socle, une lumière par moitié d'allée, une au-dessus du comptoir, une au-dessus du monte-charge.

### 2.3 Contrôleur du joueur

- **Le socle.** `FirstPersonController` sur un `CharacterController`, avec accélération, temps de grâce au saut, balancement de tête et réception de saut. Pas de Rigidbody sur le joueur.
- **Les valeurs du design**, à porter dans `PlayerTuning` :
  - taille 1,75 m et yeux à 1,62 m (déjà) ;
  - marche 4,5 m/s (4,2 dans le socle) et course 7 m/s sans endurance (6,6 dans le socle) ;
  - accroupi 2,5 m/s (à ajouter) ;
  - saut de 1 m (déjà).
- **Le champ de vision.** Réglé en degrés horizontaux : 90° par défaut, de 75 à 110°, et +5° en course (déjà). Le socle le règle en vertical (`baseFieldOfView` = 62°) : le contrôleur fera la conversion selon le format de l'écran.
- **La carte « Player ».** Celle du socle a Move, Look, Attack, Interact, Crouch, Jump, Previous, Next et Sprint. Elle reçoit :
  - Secondary (clic droit) ;
  - AcceptOffer (F maintenu 0,6 s) ;
  - Headlamp (L) ;
  - Tool1 à Tool6 (touches 1 à 6) ; Previous et Next passent à la molette ;
  - Pause (Échap) et Debug (F1).

  Plan (Tab), Journal (J) et Grenade (G) sont déclarées mais inactives dans la v0.1.
- **Les touches physiques.** ZQSD en AZERTY et WASD en QWERTY marchent sans réglage. L'interface affiche le nom de la touche dans la disposition active.
- **Le crochet de test.** `PlayerInputReader` accepte des commandes simulées, pour le pilote automatique et les tests. Il est actif dans l'éditeur, dans les builds de développement, et avec l'argument `-debug`.

### 2.4 Caméra Cinemachine

- **Le socle.** `PlayerCameraRig` lie une `CinemachineCamera` au pivot de tête du contrôleur et lui donne le champ de vision courant. Le contrôleur tourne le corps en lacet et le pivot en tangage. Pas de Deoccluder : il ne sert à rien en vue subjective.
- **À ajouter :**
  - un `CinemachineImpulseListener` sur la caméra, et une `CinemachineImpulseSource` par recette d'impact. Jamais de secousse par déplacement direct de la caméra ;
  - un léger `CinemachineBasicMultiChannelPerlin` pour la respiration à l'arrêt. Le balancement de marche reste dans le contrôleur ;
  - l'outil en main sur un calque « ViewModel », dessiné par une Renderer Feature « Render Objects » avec son propre champ de vision (55° vertical). Il ne traverse pas les baies et ne se déforme pas quand on change le champ de vision. Pas de seconde caméra.
- **La v0.1 ajoute deux caméras :** `CM_Shop` (le comptoir, fondu de 0,4 s, comme le design) et `CM_Menu` (un dolly lent sur une spline).

### 2.5 Action principale : frapper une baie au clavier

**La frappe.** Clic gauche : un moulinet du clavier, à 3 coups par seconde (design). Maintenir le bouton répète la frappe ; l'option est activée par défaut. À l'impact, un SphereCast de 0,2 m de rayon sur 2 m part du centre de l'écran, sur le calque « Breakable ».

**La casse en plusieurs temps.** C'est la machine à états du design (section 4).

| État | Ce qu'on voit | Le coup suivant |
|---|---|---|
| Intacte | voyants bleus, ventilateurs qui tournent | la vitre s'étoile |
| Étoilée | étoile autour de l'impact, voyants orange | la vitre tombe en pluie, avec une dizaine d'éclats physiques |
| Ouverte | les lames sont à nu | chaque coup fait jaillir une lame ; au sol, sa carte claque en deux et crache puces et broches |
| Vidée | les ventilateurs ralentissent | un coup : les pales volent |
| Éteinte | voyants noirs, silence | la baie compte pour sa rangée |

Une baie demande 9 coups au clavier de base : 2 pour la porte, 1 par lame, 1 pour les ventilateurs.

**Le retour.**
- Chaque coup donne en moins de 100 ms un son, des particules et une secousse, et fait s'envoler 1 à 3 touches.
- Le gel d'image est réservé aux changements d'état : 35 ms à l'étoile, 50 ms à la pluie, 45 ms par lame.
- Le texte de perte de QI ne jaillit que quand des points tombent : une lame qui sort (« −2 QI » au début), une baie qui s'éteint, un critique. Les coups sur la porte n'en donnent pas.

**Le QI** suit la règle du design (section 10) : 1 point par lame, 2 par baie éteinte, 10 par critique, et une courbe qui ralentit vers le jalon suivant (9 000, à la chute du Hall Général). Avec P0 voisin de 2 500, la première lame affiche « −2 QI ».

**La pensée de RITA (greybox).**
- Une impulsion émissive court dans le chemin de câbles. Elle passe d'une baie à sa voisine, et d'une rangée à l'autre par les boîtes de jonction. Une baie éteinte lui bloque le passage. Un grésillement en 3D la suit.
- États de la greybox : Errance, Fuite, Cachée, Coincée et Sonnée. La v0.1 ajoute Curieuse, Absente et les leurres (3.3).
- Elle fuit quand le joueur approche à moins de 6 m en la regardant.
- Elle se cache 4 à 10 s dans une baie dont les voyants battent comme un cœur.
- Elle est coincée au bout de l'impasse quand le joueur arrive par l'autre bout.
- Un coup sur sa baie est un critique : une lame jaillit d'un coup, l'image gèle 90 ms, « CRITIQUE » s'affiche. Elle reste sonnée 2 s, puis réapparaît dans une baie à 15 à 30 m.
- Frapper une autre baie de la rangée où elle se cache est un raté.
- La série monte à chaque critique et tient 25 s. Un raté la casse.

### 2.6 Récolte

- Chaque pièce cassée lâche le butin de sa `LootTable` : verre, tôle, cuivre, puces, broches dorées, barrettes de mémoire, et parfois une carte graphique.
- Le petit butin (puces, broches, éclats fins) est en particules. Les éclats de verre, les tôles, les demi-cartes, les barrettes et les cartes graphiques sont des corps physiques (design, section 4).
- On ramasse en passant dessus, dans un rayon de 0,6 m (provisoire). Chaque objet donne un tic, de plus en plus aigu dans une même rafale, et « +0,40 € » flotte au-dessus.
- Le sac se mesure en kilos et en pièces. Le sac de courses du départ porte 20 kg (provisoire). Plein, il laisse le butin au sol : rien ne se perd.
- Le HUD de la greybox est un texte simple : argent, QI, sac, objectif (« Extincteur : 32 / 60 € »).

### 2.7 Vente au revendeur

- À moins de 2 m du comptoir, l'invite « E Vendre » s'affiche. E ouvre un panneau uGUI minimal avec deux boutons : « TOUT VENDRE » (détail par matière, puis total) et « Acheter : Extincteur ».
- La ferraille se vend au kilo (verre, tôle, cuivre, broches), les composants à la pièce (puces, barrettes, cartes graphiques). Les prix sont dans `LootItemDefinition` et viennent de `economy/`.
- L'argent est stocké en centimes, dans un entier. Il s'affiche en euros en français et en dollars en anglais, avec les mêmes nombres (décision du design).

### 2.8 Premier palier d'amélioration : l'extincteur

- Les 4 baies mobiles sont en surchauffe : rouges, ondulantes, sifflantes. Le clavier rebondit dessus avec un « boing », sans dégât. Une commande F1 met aussi en surchauffe les baies qu'on attaque, pour tester la défense de la v0.1 (3.13).
- L'extincteur s'achète au comptoir. Un cylindre ProBuilder le représente. Les touches 1 et 2 passent du clavier à l'extincteur.
- **Clic droit** : un jet de CO2 de 4 m. Il faut 2 s de jet pour geler une baie (design). La jauge de CO2 se recharge seule.
- **Clic gauche** : un coup de bouteille, 1,5 par seconde. Une baie gelée éclate d'un coup, avec tout son butin.
- Une baie gelée se réchauffe en 10 s si on ne la casse pas (provisoire).

### 2.9 Les ScriptableObjects

Tous dans `Assets/_Project/Data/<Module>/`. « Greybox : oui » veut dire que le type existe dès la Phase 4. La palette n'en fait pas partie : c'est la classe `Palette.cs` du socle, d'où viennent toutes les couleurs. Chaque type vit dans l'assembly de son namespace ; Gameplay est découpé en sous-namespaces (`ForceQuit.Gameplay.Tools`, `.Bays`, `.Loot`, `.Rita`, `.World`, `.Npc`, `.Narrative`).

| ScriptableObject (instances) | Namespace | Champs principaux | Greybox |
|---|---|---|---|
| PlayerTuning (existe) | ForceQuit.Player | les champs du socle (vitesses, saut, regard, champ de vision, balancement, réception) ; à ajouter : crouchSpeed, crouchEyeHeight, capsuleHeight, interactRange, headlampAutoLux, headlampIntensity, headlampRange, headlampAngle | oui |
| CameraTuning | ForceQuit.Player | viewModelVerticalFov, idleNoise, impulseScale, shopBlendSeconds, menuDollySeconds | oui |
| ToolDefinition (Clavier, Extincteur, Hache) | ForceQuit.Gameplay.Tools | id, tier, nameKey, descriptionKey, icon, viewModelPrefab, displayPrefab, hitsPerSecond, reach, hitRadius, damagePerHit, bladesPerHit, canBreakHot, keycapsPerHitMin, keycapsPerHitMax, windupSeconds, strikeSeconds, recoverySeconds, freezeSeconds, jetRange, jetConeAngle, co2Seconds, co2RefillPerSecond, junctionHits, pullHoldSeconds, impactFeels, sfxBanks | oui (Clavier, Extincteur) |
| BayArchetype (Standard, Mobile, Accueil) | ForceQuit.Gameplay.Bays | id, realPrefab, batchMeshes (intacte, abîmée, éteinte, imposteur), doorHits, bladeCount, bladeHits, fanHits, glassShards, doorLoot, bladeLoot, fanLoot, ledColors, forcedHot | oui |
| DefenseDefinition (Surchauffe) | ForceQuit.Gameplay.Rita | par palier de QI : baysMin, baysMax, targetRotateSeconds, slowFactor, freezeSeconds, rewarmSeconds, announceLine | oui (simple) |
| DirectorConfig | ForceQuit.Gameplay.Rita | tickSecondsMin, tickSecondsMax, maxDefensesNear, defenseRadius, newDefenseCooldown, defensesFromMinute, offerIntervalMin, offerIntervalMax, firstOfferLatestSeconds, offerDisplaySeconds, holdToAcceptSeconds, raisesMax, vexedSeconds | non |
| LootItemDefinition (Verre, Tôle, Cuivre, Puce, Broche, Barrette, CarteGraphique) | ForceQuit.Gameplay.Loot | id, nameKey, icon, saleMode (kilo ou pièce), unitWeightKg, priceCents, physical, pickupPrefab, pickupSfx | oui |
| LootTable | ForceQuit.Gameplay.Loot | entries (objet, min, max, chance), ejectSpeedMin, ejectSpeedMax, spreadAngle | oui |
| EquipmentTuning | ForceQuit.Gameplay.Loot | niveaux du sac (nom, kilos, pièces), niveaux de l'aimant (rayon), pickupRadius, pickupFlightSeconds, warnAtFraction | oui |
| UpgradeDefinition (11 articles de la v0.1) | ForceQuit.Progression | id, category (Outil, Clavier, Extincteur, Équipement, Divers), nameKey, effectKey, beforeAfter, icon, polaroid, priceCents, grantsTool, effects, materialVariant, requires, lockedNoteKey | oui (Extincteur) |
| ShopCatalog | ForceQuit.Progression | onglets, articles dans l'ordre, articles verrouillés | oui (minimal) |
| EconomyConfig | ForceQuit.Progression | startingMoneyCents, rowBonusCents, streakMultipliers, offerTemptation (par type), offerRounding, currencyFormats | oui |
| IqRules | ForceQuit.Gameplay.Rita | startIq, floorIq, milestones, pointsPerBlade, pointsPerBayOff, pointsPerCrit, pointsPerSector, p0, reserveFraction, faceThresholds | oui |
| ThoughtConfig | ForceQuit.Gameplay.Rita | par palier : decoys, trailSeconds, reactionSeconds, hideRules ; errandBaysPerSecond, fleeBaysPerSecondMin, fleeBaysPerSecondMax, fleeByLostShare (courbe), detectRadius, corneredEscapeDistance, hideSecondsMin, hideSecondsMax, stunnedSeconds, reappearMin, reappearMax, curiousMin, curiousMax, absentMin, absentMax, whisperRange, streakWindowSeconds, tutorialSpeed | oui |
| OfferDefinition (Pot-de-vin, Épargne, Troc, Remise) | ForceQuit.Gameplay.Rita | type, temptation, concession (pause, rangée, objet), pauseSecondsMin, pauseSecondsMax, compromissionPoints, lineIds, triggers | non |
| DialogueTable | ForceQuit.Gameplay.Narrative | lignes importées du CSV : id, catégorie, déclencheur, palier, locuteur, émotion, texte FR, texte EN, morceaux audio, courbe de bouche, priorité, cooldownSeconds | non |
| AmountFragments | ForceQuit.Audio | par langue : fragments des nombres et des unités ; fondu de 30 ms | non |
| TextTable | ForceQuit.Core | textes de l'interface en français et en anglais, importés du CSV | oui |
| IntroSequence | ForceQuit.Gameplay.Narrative | étapes (type, clé, durée), holdToSkipSeconds | non |
| RitaFaceTuning | ForceQuit.Gameplay.Rita | blinkIntervalMin, blinkIntervalMax, gazeLagSeconds, floatAmplitude, floatFrequency, mouthGain, emotionPresets, polygonSeconds, cubeBurstCount, sweatFromZoneShare | non |
| MarcoTuning | ForceQuit.Gameplay.Npc | breathFrequency, lookAtRadius, idleActions (téléphone, carte à astiquer), gestureIntervalMin, gestureIntervalMax, talkGestureAmplitude, greetRadius | non |
| ImpactFeel (une recette par outil et par événement) | ForceQuit.Gameplay.Tools | freezeMs, freezeTimeScale, impulseForce, fovKick, flash, sparks, glass, chips, smoke, keycaps, sfxBank, textStyle | oui (clavier) |
| AudioBank | ForceQuit.Audio | clips (3 à 5), volumeMin, volumeMax, pitchMin, pitchMax, mixerGroup, spatialBlend, minDistance, maxDistance, maxVoices, cooldownSeconds | oui |
| MusicSet | ForceQuit.Audio | menuTheme, elevatorTheme, explorationBed, chaseLayer, streakLayers, holdExcerpt, stingers, chaseRadius, layerFadeSeconds | non |
| HallLayout | ForceQuit.Gameplay.World | blocs, allées et rangées (origine, baies par rangée, câblage), baies spéciales, boîtes de jonction, groupes de lumière, portes, imprimantes, monte-charge (rideSeconds, arrêts), zones de lumière, points sûrs, points de téléportation | oui (réduit) |
| PowerGridConfig | ForceQuit.Gameplay.World | relayDelay, lightDropSeconds, ambienceByLitShare (courbe), mainLightByLitShare (courbe) | non |
| PerformanceBudget (un par préréglage) | ForceQuit.Core | maxActiveBodies, bodiesByKind, fastModeBodyCap, sleepToStaticSeconds, realBayCount, promoteDistance, demoteDistance, promotionsPerFrame, maxParticles, impostorDistance | oui |
| UiFeel | ForceQuit.UI | counterRollMin, counterRollMax, popScale, postItSeconds, postItMax, fadeSeconds, subtitleSizes, uiScale | non |
| SaveConfig | ForceQuit.Save | fileName, backupCount, settingsFileName, autosaveSeconds, triggers | non |
| SettingsDefaults | ForceQuit.Save | les valeurs par défaut de toutes les options (3.14) | non |
| DebugConfig | ForceQuit.DebugTools | moneySteps, timeScales, captureSuperSize, teleportPoints | oui |
| VerificationRoute | ForceQuit.DebugTools | étapes (id, action, cible, condition, minuteVisée, tolérance, vitesse) | non |

### 2.10 Les scripts et leurs assemblies

Les 9 assemblies du socle restent telles quelles, avec leurs dépendances : Core en bas ; Audio et Save au-dessus ; puis Progression ; puis Gameplay ; puis Player ; UI et DebugTools au sommet. « (G) » marque les scripts écrits dès la greybox.

| Assembly | Dépend de (socle) | Scripts |
|---|---|---|
| ForceQuit.Core | URP | existants : Palette, GameCursor. À écrire : GameBootstrap, GameStateMachine (G), GameEvents (G), ServiceRegistry (G), TimeController (G, seul à toucher `Time.timeScale` : gels d'image, pause, vitesse de debug), SceneLoader, PoolService (G, sur `UnityEngine.Pool`), Loc et TextTable (G), LaunchArgs (`-debug`), PerformanceBudget (G), interfaces IPlayerLocator, IAimProvider, ISaveSection (G) |
| ForceQuit.Audio | Core | SfxPlayer (G : sources 3D en pool, variantes, hauteur et volume au hasard, limite de voix), AudioBank (G), MixerController, MusicDirector, AmbienceZones, VoicePlayer (morceaux, fragments, courbe de bouche), AmountFragments |
| ForceQuit.Save | Core | SaveService, SaveData, SettingsService, SettingsDefaults, SaveMigrations, SaveConfig |
| ForceQuit.Progression | Core, Save | Money (centimes, formats € et $) (G), Wallet (G), Inventory (outils et améliorations possédés) (G), UpgradeDefinition (G), ShopCatalog (G), EconomyConfig (G), GoalTracker (G), PacingTracker |
| ForceQuit.Gameplay | Core, Progression, Audio, Cinemachine, LitMotion | **Bays** : BayField (G), BayState (G), BayView (G), BayPart (G), BayBatchRenderer (G), BubbleManager (G), FarHallRenderer. **Tools** : ToolDefinition (G), ToolBelt (G), HitResolver (G), ImpactDirector (G, le chef d'orchestre unique des gels, secousses et textes), KeycapSpawner (G). **Loot** : LootSpawner (G), LootPickup (G), Bag (G), GroundLootLedger. **Debris** : DebrisPool (G), DebrisBudget (G), DebrisHeapRenderer. **Rita** : IqModel (G), CableGraph (G), ThoughtAgent (G), JunctionBox, DefenseService (G, la surchauffe), RitaDirector, OfferService, RitaFace, IqGantry. **World** : HallRuntime (G), PowerGrid, AisleLights, LightZones, ElevatorRide, Barricade, TicketPrinter, VerriereReveal, WelcomeScreen. **Npc** : MarcoCounter (G), MarcoAnimator. **Narrative** : DialogueDirector, DialogueTable, IntroDirector |
| ForceQuit.Player | Core, Gameplay, Progression, Audio, Input System, Cinemachine, LitMotion | existants : FirstPersonController, PlayerCameraRig, PlayerInputReader, PlayerTuning. À écrire : ToolUser (G), ViewModelAnimator (G), Interactor (G), Headlamp, Footsteps, CameraTuning (G) |
| ForceQuit.UI | Core, Progression, Gameplay, Save, Audio, Input System, TextMeshPro, uGUI, LitMotion | GreyboxHud (G, remplacé ensuite), Hud, MoneyCounter, IqCounter, BagGauge, ToolPanel, PostItNotifications, Subtitles, DirectionArc, OfferWindow, ShopScreen (G, minimal, puis la planchette), BootNotice, MainMenu, MenuScene, LoadingScreen, ConfirmDialog, PauseMenu, OptionsScreen, CreditsScreen, IntroCard, SliceEndCard, Fader, SaveIndicator |
| ForceQuit.DebugTools | toutes les autres sauf Editor | DebugMenu (G), DebugCommands (G), PerfOverlay (G), GraphOverlay (G), StressTest (G), HdCapture, KeyArtPose, PlaythroughBot. Pas de contrainte de compilation : le menu s'ouvre dans l'éditeur, dans les builds de développement, et avec `-debug` (design) |
| ForceQuit.Editor | toutes (éditeur seul) | BlenderModelPostprocessor (G), AudioImportPostprocessor, DialogueImporter (CSV vers DialogueTable, découpe des morceaux, courbes de bouche), TextTableImporter (G), HallLayoutEditor, BuildScripts |
| ForceQuit.Tests.EditMode et ForceQuit.Tests.PlayMode (à créer, dans `Assets/_Project/Tests`) | Test Framework | EconomyMathTests, IqRulesTests, CableGraphTests, SaveRoundTripTests, GreyboxLoopTest (G) |

Principes :
- **Gameplay ne connaît pas Player.** Il trouve le joueur par `IPlayerLocator` (Core). C'est `ToolUser` (Player) qui appelle `HitResolver` (Gameplay).
- **Une seule source de vérité pour les baies.** `BayField` tient l'état des 329 baies dans un tableau. `BayView` est un prefab réel tiré d'un pool et lié à un index ; `BayBatchRenderer` dessine les autres par lots.
- **Les baies ne sont pas posées dans la scène.** Elles naissent du `HallLayout` au chargement. Le décor statique (murs, sol, charpente, parking) est posé dans la scène par l'éditeur, jamais en touchant le YAML à la main.
- **Un seul propriétaire de l'état de partie.** `GameStateMachine` gère Boot, Menu, Intro, Playing, Paused, Shop et SliceEnd. Les écrans et les effets s'abonnent à ses transitions (règle de playable-loop et de game-shell).
- **Les textes.** Deux tables maison importées de CSV : celle de l'interface et celle des répliques. Pas de paquet Localization : la langue des voix peut ainsi différer de celle des textes, comme le veut le design.
- **Le JSON.** `JsonUtility`, avec des classes et des tableaux sérialisables, sans dictionnaires. Aucun paquet de plus.
- **Les tweens.** LitMotion (décision du 2 décembre), en temps non mis à l'échelle pour l'interface.

### 2.11 Contrat de nommage (greybox puis art final)

Les blocs ProBuilder et les exports Blender portent les mêmes noms. L'art final remplace ainsi la greybox sans toucher au code.

- **Baie** : `Bay` / `Chassis` / `Door` / `Blades/Blade_0` à `Blade_5` (chacune avec `Card` et `Ram`) / `Fans/Fan_0`, `Fan_1` / `Leds` / `Socket_Thought` / `Socket_Loot`.
- **Outil** : `Tool` / `Mesh` / `Socket_Grip` / `Socket_Hit`, plus `Socket_Nozzle` (extincteur) ou `Socket_Blade` (hache).
- **Boîte de jonction** : `Junction_R<rangée>_<N ou S>`, par exemple `Junction_R10_N`, et `Junction_<nom>` pour les trois liaisons de l'aile.
- **Collisions** : dans Blender, des boîtes suffixées `_col`. L'importeur en fait des BoxCollider et cache ces maillages. Jamais de MeshCollider sur un débris.
- **Échelle** : 1 unité = 1 m. Transformations appliquées à l'export FBX, axe vertical converti à l'import.

### 2.12 Critère « ça tourne en Play Mode »

La greybox est validée quand les 12 contrôles passent, dans l'éditeur, sans aucune erreur dans la console.

1. La scène `Game` s'ouvre et passe en Play Mode sans erreur ni avertissement venant de notre code.
2. Le joueur apparaît dans le monte-charge. Il se déplace en ZQSD et en WASD, regarde à la souris, court, saute et s'accroupit. La caméra suit la tête, avec le champ de vision réglé.
3. Trois coups sur la baie d'accueil : la vitre s'étoile (gel de 35 ms), tombe en pluie (gel de 50 ms, une dizaine d'éclats), puis une lame sort (gel de 45 ms) avec « −2 QI ». Chaque coup donne en moins de 100 ms un son, des particules et une secousse, et fait voler des touches.
4. Le QI suit la règle de `IqRules` : points par lame, par baie éteinte et par critique, et la courbe qui ralentit.
5. La pensée erre, fuit à moins de 6 m quand on la regarde, se cache, se laisse coincer au bout de l'impasse et reste sonnée 2 s après un critique. La série monte, et un raté la casse.
6. Passer sur le butin le met dans le sac. Le poids et la valeur estimée s'affichent. Le sac plein laisse le butin au sol.
7. Au comptoir, « TOUT VENDRE » vide le sac et l'argent monte du montant attendu, affiché en euros ou en dollars.
8. « Acheter : Extincteur » n'est actif qu'avec assez d'argent. L'achat équipe l'extincteur.
9. Le clavier rebondit sur une baie en surchauffe. Deux secondes de jet la gèlent. Le coup de bouteille la fait éclater avec tout son butin.
10. Changer une valeur d'un ScriptableObject pendant le Play Mode (dégâts, prix, vitesse de la pensée) change le jeu tout de suite.
11. Test de charge (F1) : 300 débris demandés et 2 000 baies dessinées par lots. Le plafond de 150 corps actifs tient, et un build de développement tient 60 images par seconde en 1080p sur le M3.
12. Le test automatique `GreyboxLoopTest` (Play Mode) passe. Par le crochet de test, il joue trois coups, le ramassage, la vente, l'achat, le jet et l'éclatement. Il vérifie l'argent, le QI, le sac et l'outil équipé, et il échoue au moindre message d'erreur.

---

## 3. La base v0.1, puce par puce

### 3.1 Le lieu exact

**L'aile sud-est du Hall Général.** C'est le hall bleu glacier du concept, celui qui « apprend tout » dans le design. La v0.1 en joue le fond, côté vallée : une aile de trois blocs fermée par des grilles. Le reste du hall se voit mais ne s'atteint pas.

Le monte-charge arrive au fond du hall et s'ouvre face au dôme. Le visage de RITA flotte au-dessus du dôme, au point de fuite des allées, comme sur la key art et dans les 30 premières secondes du concept. La verrière est dans le mur du fond, dans le dos du joueur quand il sort du monte-charge (section 8 : la place du monte-charge reste à confirmer avec le design).

Plan schématique, pas à l'échelle. Les nombres entre barres sont les rangées : chaque allée est bordée de deux rangées de 18 baies qui se font face.

```
          NORD : le Hall Général continue sur 200 m dans la brume jusqu'au dôme
          (environ 5 700 baies par lots). Le visage de RITA flotte au-dessus du dôme.

   +------------------- grille nord : porte à badge fermée -------------------+
 G | allée transversale nord (3 m)                                            |
 R |            |13| ALLÉE 7 |14|15| ALLÉE 8 |16|17| ALLÉE 9 |18|             |
 I |            |13| boucle  |14|15| boucle  |16|17| boucle  |18|             | M
 L | allée transversale 2 (3 m)                                               | U
 L | [armoires] | 7| ALLÉE 4 | 8| 9| ALLÉE 5 |10|11| ALLÉE 6 |12|             | R
 E | [électr. ] | 7| boucle  | 8| 9| boucle  |10|11| boucle  |12|             |
   |              porte fermée  sas+barricade  porte fermée                   | E
 O | allée transversale 1 (3 m)                                               | S
 U |            | 1| ALLÉE 1 | 2| 3| ALLÉE 2 | 4| 5| ALLÉE 3 | 6|             | T
 E |            | 1| impasse | 2| 3| impasse | 4| 5| impasse | 6|             |
 S | boulevard sud (6 m)                   [baie d'accueil]  [écran]          |
 T | [local technique]           [monte-charge]    [verrière sur la vallée]   |
   +-------- SUD : verrière sur la vallée ; le parking est au-dessus ---------+
```

**Les noms.** Les rangées portent un numéro de 1 à 18, d'ouest en est dans chaque bloc. Les baies sont numérotées de 1 à 18 du sud au nord. L'étiquette « B-04-18 » désigne donc la 18e baie de la rangée 4 : le bout nord de l'allée 2, à droite.

**Les dimensions.**
- Zone de 20 m d'est en ouest et de 47,4 m du sud au nord : boulevard de 6 m, bloc sud de 10,8 m, allée transversale 1 de 3 m, bloc central de 10,8 m, allée transversale 2 de 3 m, bloc nord de 10,8 m, allée transversale nord de 3 m.
- Baie de 0,6 m de large, 1,1 m de profondeur et 2 m de haut (design ; la key art montre 2,5 m, voir section 8). Elle porte une porte vitrée, 6 lames, 2 ventilateurs en façade et une colonne de voyants.
- Rangées de 18 baies, soit 10,8 m, entre deux allées transversales (design et key art). Rangées dos à dos.
- Allées de 2,8 m entre les façades.
- Chemins de câbles à 2,3 m, juste au-dessus des baies ; plafonniers à 4 m ; charpente à 8 m.
- 18 rangées de 18 baies, soit 324 baies, plus 1 baie d'accueil et 4 baies mobiles : 329 baies cassables.

**Les trois blocs.**

| Bloc | Allées | Rangées | Baies | Câblage de la pensée | Accès | Outil utile |
|---|---|---|---|---|---|---|
| Sud | 1, 2, 3 | 1 à 6 | 108 | une boîte de jonction au bout sud de chaque rangée ; le bout nord est un cul-de-sac | ouvert ; le monte-charge s'ouvre dans l'axe de l'allée 2 | clavier |
| Barricade | sas de l'allée 5 | — | 4 baies mobiles, toujours en surchauffe | — | RITA les a roulées devant le sas. Un post-it : « Trop chaud. Demander un extincteur à Marco. » | extincteur |
| Central | 4, 5, 6 | 7 à 12 | 108 | une boîte à chaque bout : la pensée s'échappe par l'autre bout | par le sas de l'allée 5 ; les portes sud des allées 4 et 6 restent fermées | extincteur, puis hache |
| Nord | 7, 8, 9 | 13 à 18 | 108 | une boîte à chaque bout, reliée aussi à la rangée du bloc central dans l'alignement | par l'allée transversale 2 | hache |

La baie d'accueil est sur le boulevard, à 3 m devant le monte-charge et un peu à droite, comme la baie frappée sur la key art. Elle ne cache pas l'allée 2.

**Le câblage, pour la traque.** C'est le réseau du design (section 5) :
- Chaque baie allumée est un nœud. Elle est reliée à ses voisines de rangée.
- Une rangée rejoint les autres par ses boîtes de jonction, à travers les passerelles de câbles au-dessus des allées transversales.
- Une baie éteinte bloque le passage. Une boîte tranchée aussi.
- Bloc sud : 6 boîtes, au bout sud des rangées, reliées par la passerelle du boulevard. Les bouts nord sont des culs-de-sac : on y coince la pensée au clavier.
- Blocs central et nord : 12 boîtes chacun, une à chaque bout de rangée. La pensée s'enfuit par l'autre bout, ce qui donne envie de la hache.
- 3 liaisons de plus : la baie d'accueil et la passerelle du boulevard ; la passerelle du boulevard et le bloc central, par le sas ; le bloc nord et le reste du hall, à la grille nord. C'est par là que la pensée part quand elle est absente, et par là qu'elle revient.
- Soit 33 boîtes de jonction tranchables.

**Autour de l'aile.**
- **Sud, le mur du fond :** le monte-charge dans l'axe de l'allée 2 ; à l'ouest, le local technique vitré (bureau, casier, tableau de liège où est punaisé le menu de pizzeria de 1998) ; à l'est, la verrière de 10 m sur 4 m, volets fermés au départ.
- **Le boulevard :** la baie d'accueil et l'écran d'accueil, où RITA apparaît en gros plan quand elle parle.
- **Ouest :** une grille ; le hall continue au-delà, dessiné par lots. Dans le passage ouest du bloc central, des armoires électriques (décor).
- **Est :** le mur latéral du hall, avec la signalétique de sécurité.
- **Nord :** la grille nord et sa porte à badge fermée. Au-delà, 200 m d'allées dans la brume, le dôme, la colonne de lumière du projecteur et le visage.
- **Au-dessus de chaque allée :** un portique « QI 14 000 » (9 en tout), comme sur la key art.
- **Au bout de trois rangées (une par bloc) :** une imprimante à tickets.

**Le parking, au-dessus du hall.**
- Le monte-charge monte en 8 s, sur la musique d'attente de RITA. Ses boutons vont de P à Z, comme dans le design : P et 0 sont allumés ; −1 à −4 et Z sont éteints ; le bouton Z porte un post-it « NE PAS APPUYER. RITA. ».
- Les portes s'ouvrent sur un parking de nuit : asphalte et marquages, quatre lampadaires, une clôture, la guérite vide du gardien, des palettes, des cônes, une benne.
- À 12 m de l'édicule, la camionnette blanche de Marco, trappe latérale ouverte. Elle est peinte à la main : « MARCO OCCASIONS. ACHAT TOUT MATÉRIEL. PAIEMENT COMPTANT. » (design). On y voit une balance, une caisse, des outils pendus à un panneau perforé, le tableau blanc du cours de la barrette et, sur le pare-brise, le « Contrat RITA ».
- Vers le sud, la vallée : des halls qui clignotent, des tours de refroidissement qui fument (dont la n° 1, le belvédère, qu'on ne grimpe pas dans la v0.1) et la ville de Valcendre, dans le noir.
- Le trajet complet, du hall au comptoir, dure moins de 30 s (cible du design).
- Technique : deux cabines identiques, une en bas et une en haut. Le joueur passe de l'une à l'autre pendant que les portes sont fermées. Le parking est posé dans la même scène, au-dessus du hall, si bien que la vallée est la même vue des deux endroits.

### 3.2 La boucle et ses repères de temps

La boucle de la v0.1 :
1. Frapper les baies et traquer la pensée.
2. Ramasser le verre, la tôle, le cuivre, les puces, les broches, les barrettes et les cartes graphiques.
3. Monter au parking vendre à Marco, ou accepter une offre de RITA.
4. Acheter un outil ou une amélioration. Chaque achat change quelque chose à l'écran ou dans le geste.
5. Éteindre une rangée : prime, QI qui chute, plafonniers qui tombent. Puis ouvrir la barricade et les blocs suivants.

Repères pour un joueur normal. Ce sont des cibles que l'économie doit atteindre ; elles suivent le rythme du design (section 3).

| Moment | Cible | Rythme du design |
|---|---|---|
| Portes ouvertes, premier coup, premier « −2 QI » | avant 1 min | 0 à 1 min |
| Premier critique, première offre (« 5 € »), dévoilement | vers 1 min 30 ; l'offre arrive toujours avant 2 min | 1 à 5 min |
| Première rangée éteinte | vers 4 min 30 | 1 à 5 min |
| Première vente à Marco, première amélioration | entre 5 et 7 min | 5 à 10 min |
| La surchauffe commence | dès 10 min | juste avant l'extincteur |
| L'extincteur (palier 2) | vers 11 min, toujours avant 15 min | moins de 15 min |
| La barricade cède | vers 13 min | (ajout v0.1) |
| La hache (palier 3) | vers 30 min | 25 à 35 min |
| L'aile est rasée | vers 40 min | (le Hall Général complet tombe vers 40 min) |

Il n'y a ni échec ni chronomètre : c'est une règle du design (« RITA freine, elle ne punit pas »). La partie avance vers un but affiché, éteindre l'aile. Elle se relance par une nouvelle partie.

### 3.3 L'action principale, ultra satisfaisante

**La casse** suit la machine à états de la section 2.5 : étoile, pluie de verre, lames qui jaillissent une à une, cartes qui claquent en crachant leurs puces, pales qui volent, extinction.

**La baie d'accueil** rejoue exactement le script des 30 premières secondes du concept : premier coup, la vitre s'étoile ; deuxième, elle tombe en pluie ; troisième, une lame jaillit et sa carte claque en deux. Au plafond, le portique passe de « QI 14 000 » à « 13 998 ».

**Les touches qui s'envolent** (design, section 4) :
- Chaque coup de clavier arrache 1 à 3 touches : 20 au plus en même temps. Elles tournoient, se tournent vers la caméra au sommet de leur course pour qu'on lise leur lettre, puis retombent en cliquetant.
- Le clavier en main perd ses touches à vue d'œil. On les récupère en passant dessus : elles reviennent se clipser avec un « clac ». C'est un détail visuel, pas une ressource.
- Les touches suivent la langue : AZERTY en français, QWERTY en anglais.
- Au critique, la touche « Échap » s'envole toujours. Les paliers de série font voler, dans l'ordre : « Ctrl », « Alt », « Suppr » (« Del » en anglais), « F4 », puis Q, U, I, T.

**Les recettes d'impact.** Ce sont les valeurs de départ du design, rangées dans les `ImpactFeel`. Les secousses sont en force d'impulsion relative, de 0 à 1. Les pertes de QI indiquées sont celles du début de partie.

| Événement | Gel d'image | Secousse | Particules et débris | Son | Texte | En plus |
|---|---|---|---|---|---|---|
| Coup de clavier sans changement d'état | aucun | 0,1 | 6 à 10 étincelles ambrées | impact, 5 variantes | — | 1 à 3 touches s'envolent |
| Vitre étoilée | 35 ms | 0,1 | étincelles, poussière de verre | verre qui s'étoile | — | décalque d'étoile, voyants orange |
| Vitre en pluie | 50 ms | 0,1 | nuée de verre, une dizaine d'éclats physiques | pluie de verre, éclats qui tintent | — | — |
| Lame éjectée | 45 ms | 0,1 | la lame ; au sol, deux demi-cartes, des puces et des broches dorées, parfois une barrette | crissement des rails, éjection, carte qui claque | « −2 QI » | — |
| Pales qui volent, baie éteinte | 45 ms | 0,1 | pales, poussière | sifflement descendant, pales | « −4 QI » | voyants noirs, silence |
| Critique au clavier | 90 ms | 0,4 | arc électrique, 40 étincelles ; la lame part comme un toast | couche grave, cri de RITA | « −22 QI » (lame et critique regroupés), 1,6 fois plus gros, rouge orangé, tampon « CRITIQUE », multiplicateur de série | visage au palier polygones pendant 1 s, « Échap » s'envole |
| Coup de bouteille | 60 ms | 0,3 | étincelles, givre qui s'écaille | métal sourd | — | — |
| Baie gelée qui éclate | 120 ms | 0,6 | gerbe de glace et de verre givré | éclat de glace | pertes regroupées | tout le butin sort d'un coup |
| Coup de hache | 70 ms | 0,35 | étincelles bleues | tranchant et métal | « −N QI » des deux lames | deux lames par coup |
| Boîte de jonction tranchée | 100 ms | 0,5 | gaine qui s'ouvre, câble qui fouette | câble tranché | — | — |
| Rangée arrachée | 100 ms au départ | 0,5, puis 0,1 par baie | connecteurs qui sautent en cascade | chaîne de fiches | pertes regroupées | les 18 baies meurent |
| Rangée éteinte | aucun | 0,1, grave | poussière qui tombe des plafonniers | cascade de relais, machines qui se taisent | post-it « Rangée 7 éteinte : +12 € » | plafonniers de la rangée qui tombent d'un coup |

Les règles du design, tenues par `ImpactDirector` et `TimeController` :
- Un seul chef d'orchestre déclenche les gels, les secousses et les textes.
- Un gel met `Time.timeScale` à 0,05 pendant N millisecondes de temps réel. Le gel le plus long l'emporte, et deux gels sont séparés d'au moins 80 ms.
- Les pertes de QI à moins de 0,25 s d'intervalle se regroupent. Huit textes au plus en même temps.
- Les tweens de l'interface tournent en temps réel : ils ne se figent ni pendant les gels ni pendant la pause.

**Le texte « −N QI »** jaillit du point d'impact dès que des points tombent : 2,5 m/s vers le haut et un peu de côté, gravité, petit rebond d'échelle (0, puis 1,2, puis 1 en 0,15 s), 0,9 s de vie, toujours face à la caméra. Il affiche la différence avec deux chiffres significatifs (design). Il prend l'orange d'action de la key art, avec un contour sombre. Le portique au-dessus de l'allée fait rouler ses chiffres comme un compteur kilométrique ; les chiffres qui viennent de changer restent orange pendant 0,5 s.

**La traque, au palier haute définition** (design, section 5) :
- La pensée est une impulsion blanche très lumineuse, longue de 1 à 2 m, qui court dans le chemin de câbles et dans le faisceau qui longe l'arête avant des baies, comme sur la key art. C'est un paramètre de shader sur les câbles, plus un halo et le bloom : aucune lumière dynamique.
- **On la piste à l'oreille.** Elle chuchote des fragments de répliques en 3D, audibles jusqu'à environ 25 m, sur un grésillement électrique. Coincée, elle supplie vite, sur un battement de cœur.
- **On la piste à la lueur.** Sa traînée s'efface en 2 s. Les voyants de sa baie battent comme un cœur. Quand elle se cache dans une rangée, le plafonnier de cette rangée vacille.
- **Ses états** : Curieuse (elle s'approche à 10 à 20 m pour commenter), Errance (2 baies par seconde), Fuite (8 à 14 baies par seconde, plus vite à mesure que l'aile perd des baies), Cachée, Coincée, Sonnée et Absente (elle revient au bout de 20 à 40 s). Le joueur sprinte à environ 11 baies par seconde.
- **Au palier haute définition**, elle lâche 2 leurres muets en fuyant, réagit en 0,3 s, et ne se cache jamais d'elle-même au bout d'un cul-de-sac. Il faut donc la rabattre : entrer par le bout ouvert d'une rangée en impasse. Un coup sur un leurre est un raté.
- **Pour la coincer**, on la rabat vers un cul-de-sac. On peut aussi fermer un passage en cassant la baie du bout d'une rangée, ou, plus tard, l'enfermer à la hache.
- **La première traque est scénarisée.** La pensée sort de la baie d'accueil, file lentement dans la rangée 4 (le côté est de l'allée 2) et se laisse coincer en B-04-18.
- **Le critique** fait jaillir une lame comme un toast, fait crier RITA, et fait passer son visage au palier polygones (facettes plates) pendant une seconde : c'est l'avant-goût voulu par le design.
- **La série** monte à chaque critique et tient tant qu'un nouveau critique arrive en moins de 25 s. Un raté la casse ; casser ailleurs ne la casse pas. Elle multiplie le butin et les pertes de QI selon les crans de `economy/`. Un tampon « SÉRIE ×N » claque à l'écran, et la musique ajoute une couche par palier.

**RITA réagit à chaque coup** : son visage grimace et le texte du QI gicle. Elle parle par le directeur de rythme (3.13), qui choisit toutes les 20 à 40 s une réplique, une offre ou une défense, et sur les premières fois. Chaque réplique attend 10 minutes avant de revenir (design).

### 3.4 Les trois paliers d'outil, visibles en 3D

| Palier | Outil | Clic gauche | Clic droit | Ce que l'outil change | Moment |
|---|---|---|---|---|---|
| 1 | Clavier de bureau beige, cordon spiralé et fiche qui pendent, post-it collé | coups rapides et légers, 3 par seconde ; les touches s'envolent | — | tout repose sur la traque et la série | au départ |
| 2 | Extincteur rouge | coup de bouteille, 1,5 par seconde ; une baie gelée éclate en mille morceaux | jet de CO2 : 2 s pour geler une baie en surchauffe ; la jauge se recharge seule | geler puis briser ; ouvre la barricade ; pare la surchauffe | vers 11 min, avant 15 min |
| 3 | Hache d'incendie rouge, manche en bois | coups lents et lourds, 1,2 par seconde, deux lames par coup ; trancher une boîte de jonction (3 coups, provisoire) | maintenu sur un faisceau tranché : on tire, les connecteurs de toute la rangée sautent, ses 18 baies meurent | enfermer la pensée dans une rangée ; éteindre une rangée d'un geste | vers 30 min |

**Chaque outil se voit en 3D à trois endroits :**
- **en main**, en vue subjective, avec les gants jaunes d'électricien et les manches orange à bande réfléchissante de la key art. Animation procédurale : balancement, moulinet, recul ;
- **sur le panneau perforé de la camionnette**, avant l'achat. L'outil le quitte au moment de l'achat ;
- **dans la boutique**, en polaroïd rendu dans Blender.

**Les améliorations de la v0.1 changent aussi le modèle** (design, section 9 : « chaque achat se voit »).

| Amélioration | Effet (design) | Ce qui change à l'écran |
|---|---|---|
| Touches renforcées I et II | la porte cède en un coup, puis deux lames sortent par coup | touches en métal, puis en métal brossé vissé |
| Clavier mécanique I | cadence +20 % | touches plus hautes, interrupteurs visibles |
| Givre profond | on gèle en 1 s au lieu de 2, et une baie gelée lâche tout son butin | un détendeur bleu sur l'extincteur |
| Aimant de frigo | le butin vole vers le joueur dans un rayon de 1 m | un gros aimant collé au dos du clavier |
| Sac à dos, puis sac de chantier | capacité du sac | jauge plus grande ; le sac sur la balance de Marco |
| Casque antibruit | chuchotement plus fort et mieux placé, ambiance plus basse | pictogramme dans le HUD |
| Calculatrice solaire | aucun effet dans la v0.1 ; elle rendra possible la fin « La garder » | objet dans la boutique, gardé dans la sauvegarde |

**Les paliers 4 à 6** (masse, robots retournés, grenades IEM) sont dans la boutique, verrouillés, chacun avec un post-it : « Revenez quand un quartier sera tombé. », « Revenez quand elle sera aveugle. », « Revenez après le troisième quartier. ».

**Le geste de la hache dans la v0.1.**
- **Piéger.** Trancher les deux boîtes d'une rangée du bloc central ou du bloc nord l'isole. Si la pensée y est, elle tourne en rond dans une seule rangée et finit coincée. C'est le deuxième des trois moments à partager du concept, en petit. Le design enferme la pensée dans un secteur ; sans secteurs dans la v0.1, on l'enferme dans une rangée.
- **Arracher.** Tirer un faisceau tranché fait sauter les connecteurs de la rangée. Ses 18 baies meurent en vague, avec leurs lames encore dedans ; un seul coup suffit ensuite à les vider.
- **Sans la contrepartie.** Les robots réparateurs, qui arrivent avec la hache dans le jeu complet, ne sont pas dans la v0.1 (3.17).

### 3.5 Les personnages : RITA porte la voix, Marco porte le corps

**Décision.** Les deux personnages sont dans la v0.1, avec des rôles différents :
- **RITA**, le visage holographique, est modélisée, animée au repos et en parlant, et doublée avec eSpeak NG.
- **Marco**, le revendeur, est modélisé et animé au repos et en parlant. Ses répliques s'affichent en sous-titres sur un babillage synthétisé, sans voix articulée.

C'est aussi ce que vise le design pour la v0.1 (section 17) : la voix pré-rendue de RITA, et Marco modélisé et animé avec ses répliques.

**Pourquoi.**
1. **RITA porte le jeu.** Elle porte l'humour, l'histoire et la promesse des clips. Son visage est dans chaque plan, et la fiche le dit : on avance « pour entendre sa prochaine réplique ».
2. **Sa voix doit être figée tôt.** La fiche classe la voix parmi les risques, « à figer dès la maquette ». La v0.1 est le moment de valider eSpeak NG et sa chaîne de traitement.
3. **Elle est faisable dans notre pipeline.** Une tête stylisée sans squelette, déjà dessinée pour la key art, suffit. Les expressions passent par des formes de mélange, et la bouche suit une courbe d'amplitude calculée à l'avance pour chaque fichier (design).
4. **eSpeak NG sonne comme une machine.** C'est juste pour RITA et faux pour un humain. Le design le résume : la machine articule, l'humain marmonne.
5. **Marco est nécessaire à la boucle et au brief.** C'est lui qui achète et qui vend, et c'est lui qui a un corps. Un buste fait de pièces rigides et animé par code coûte peu et reste expressif. C'est la règle du CLAUDE.md pour les formes simples ; s'il lui faut un jour un corps entier, il passera en squelette Blender et en rig Humanoid.

**RITA dans la v0.1.**
- **Le modèle.** Une standardiste en hologramme : carré court avec frange, casque-micro, grands yeux, sourire poli un peu crispé, fines lignes de balayage. Un seul modèle de référence, utilisé au menu et en jeu.
- **Où on la voit.**
  - Au-dessus du dôme, à environ 250 m au nord du monte-charge, au point de fuite des allées. Elle est assez grande (de l'ordre de 50 à 60 m) pour occuper le cadre comme sur la key art ; la taille se règle en comparant les captures. Son shader ignore le brouillard du hall et ajoute son propre halo.
  - Sur l'écran d'accueil du boulevard, en gros plan, quand elle parle. Une caméra placée devant le visage géant le filme vers une texture.
- **Où on l'entend.** Depuis son visage dans le hall, par le haut-parleur du monte-charge, et au parking par les haut-parleurs des lampadaires. Les fenêtres d'offre portent son nom.
- **Le matériau.** Le shader d'hologramme du design, en deux modes dans la v0.1 : haute définition, et polygones (facettes plates, sommets qui sautent) pour le critique. Des cubes se détachent quand on frappe.
- **Au repos.** Elle flotte lentement. Elle cligne des yeux toutes les 2 à 6 s, parfois deux fois. Son regard suit le joueur avec 0,3 s de retard et de petites saccades. Elle s'inquiète à mesure que l'aile se vide, et une goutte de sueur apparaît au-delà de 50 %.
- **En parlant.** La bouche suit la courbe d'amplitude, avec 6 formes. Les sourcils se lèvent en début de phrase, la tête hoche sur les accents, et un sourire poli accompagne « Puis-je faire autre chose pour vous ? ».
- **Les expressions.** Celles du design (sourire, inquiétude, sueur, cri), plus deux pour la négociation : vexée et marchande.

**Marco dans la v0.1.**
- **Le modèle.** La cinquantaine, un buste dans la trappe latérale de sa camionnette : casquette, lunettes rondes, grosse moustache, gilet matelassé, mitaines. Ni jambes ni marche. Des pièces rigides, sans squelette. Sa fiche de contrôle le montre en T-pose.
- **Au repos.** Il respire. Il est au téléphone avec un client qui attend sa carte graphique (design), ou il en astique une. Il suit le joueur du regard à moins de 6 m.
- **En parlant.** Il hoche la tête, fait des gestes de la main, et sa moustache bat au rythme du babillage. L'intonation monte pour une question.
- **Ses réactions.** Pouce levé après une vente, sifflement devant une carte graphique, grimace devant la glace, outil tendu au moment de l'achat.
- **Sa façon de parler** (design) : vite, en phrases courtes, avec des surnoms (« chef », « l'artiste ») et des euphémismes de vendeur. Il appelle RITA « ta copine ».
- **Ses répliques.** 15 répliques en sous-titres, en français et en anglais, sur 10 babillages (5.10).

### 3.6 L'intro (texte et voix)

Le design ne veut pas de cinématique longue : le joueur doit avoir la main en moins de 15 s. Ici, il l'a à 9 s. L'intro ne se joue qu'à une nouvelle partie. On la passe en maintenant Échap pendant 1 s (un anneau se remplit). Les textes sont provisoires, sauf ceux du design et de la fiche.

| Temps | Image | Texte à l'écran (FR / EN) | Voix de RITA (FR / EN) |
|---|---|---|---|
| 0:00 à 0:05 | Noir, tonalité de mise en attente. Un carton tapé lettre à lettre. | « La ville est dans le noir. Son assistante municipale, RITA, refuse de s'éteindre. On envoie l'intérimaire n° 38. » / "The city is dark. Its municipal assistant, RITA, refuses to shut down. They're sending temp worker no. 38." | « Votre demande d'arrêt a bien été enregistrée. Temps d'attente estimé : quatre cent douze ans. » / "Your shutdown request has been recorded. Estimated wait time: four hundred and twelve years." |
| 0:05 à 0:08 | Fondu dans le monte-charge qui descend : néon qui grésille, clavier en main. On peut regarder autour (±60°), pas bouger. | Post-it : « Éteindre RITA. Il n'y a pas d'interrupteur. » / "Shut down RITA. There is no switch." Afficheur : « HALL GÉNÉRAL ». Bouton Z : « NE PAS APPUYER. RITA. » | La queue : « Puis-je faire autre chose pour vous ? » / "Is there anything else I can do for you?" |
| 0:08 à 0:11 | Ding, le sol vibre, les portes s'ouvrent sur le hall bleu glacier ; le visage s'allume au point de fuite. La main est rendue à 0:09, et le HUD apparaît en fondu. | Aide : « Clic gauche : frapper » / "Left click: hit" | « Bonjour, je suis RITA. Comment puis-je vous aider ? » / "Hello, I'm RITA. How may I help you?" |
| 0:11 à 0:16 | Le joueur joue déjà. | — | « Je gère quarante-huit mille baies. Et vous avez apporté… un clavier. » / "I run forty-eight thousand racks. And you brought… a keyboard." |

Ce que l'intro pose :
- **le décalage d'échelle**, avec la réplique qui reprend l'accroche du concept (« You brought a keyboard ») ;
- **le ton** du service client poli ;
- **deux indices du mystère** : la ligne téléphonique en attente, avec la phrase qu'elle dit au lieu d'au revoir, et le bouton Z.

Les textes dans le monde (afficheur, post-its, panneaux, ticket) sont des textes TextMeshPro traduits, pas des textures.

### 3.7 Boot et menu principal

**Boot (scène `Boot`).**
- Écran aux couleurs du socle. Chargement de `settings.json`, puis application de la résolution, de la qualité, des volumes et des langues.
- Préchauffage des shaders et des pools d'objets, pour que la première frappe n'accroche pas.
- Au premier lancement, un carton de 4 s qu'on peut passer. Il signale l'option de réduction des flashs (design) et conseille un casque : « la pensée de RITA se piste à l'oreille ».
- Fondu de 0,3 s vers le menu.

**Menu (scène `MainMenu`).**
- **La scène** (design) : le Hall Général en 3D, vivant. Les voyants clignotent, les ventilateurs tournent, l'impulsion de la pensée court dans les câbles, la brume dérive. Le visage de RITA est au point de fuite.
- **Au premier plan, l'instant du coup figé** (ajout proposé) : la key art reconstruite en 3D. Le clavier est planté dans une vitre étoilée ; des étincelles, des touches, des barrettes et une carte graphique flottent en l'air et dérivent à 1 % de leur vitesse.
- **La caméra.** `CM_Menu` glisse lentement sur une spline, en aller-retour d'environ 30 s. Le profil de post-traitement du menu ajoute la profondeur de champ (décision « un profil par scène »).
- **RITA** cligne, s'inquiète, et ses yeux suivent le curseur.
- **Le logo** de la key art, en haut à gauche : « FORCE QUIT » en touches de clavier, et la touche Entrée rouge « RITA ». Rendu Blender sur fond transparent.
- **Les boutons** sont des touches de clavier, en colonne à gauche, qui s'enfoncent avec un clic mécanique : Continuer, Nouvelle partie, Options, Crédits, Quitter.
  - Continuer est grisé sans sauvegarde. Sinon, il affiche « QI 12 431 · 23 min ».
  - Nouvelle partie, s'il existe une sauvegarde, demande : « Écraser la partie ? Une copie de secours est gardée. » (design).
  - Au survol de Quitter, RITA s'inquiète et dit « Vous partez déjà ? Puis-je faire autre chose pour vous ? » (design). Au clic, elle tente un au revoir : « Au re… Puis-je faire autre chose pour vous ? », puis le jeu se ferme.
  - Crédits : l'équipe, les polices (OFL), les icônes Lucide (ISC), la voix pré-rendue avec eSpeak NG.
- **La musique.** La musique d'attente de RITA, entière et propre (design).
- **Vers le jeu.** Le temps reprend pendant 0,6 s : la vitre éclate, les touches tombent, les étincelles filent. Puis fondu au noir, écran de chargement (« Transfert de votre appel… »), et intro. Cette transition est la première chose à couper en cas de retard.
- **La version** « v0.1-base » en bas à droite.

### 3.8 Scène de jeu : environnement, lumière, ambiance sonore

**L'environnement.**
- **L'aile.** Caillebotis, chemins de câbles et passerelles, boîtes de jonction, gaines de climatisation, charpente, portes de confinement, armoires électriques. La signalétique d'entreprise du design : étiquettes « B-04-18 », panneaux « ALLÉE 2 », flèches au sol, autocollants « CHAUD » et « NE PAS ÉTEINDRE », post-its.
- **Au loin.** Le hall continue sur 200 m au nord et sur 60 m à l'ouest, dans la brume, jusqu'au dôme et à la colonne de lumière du projecteur.
- **Par la verrière et depuis le parking.** La vallée et ses halls lumineux, des tours de refroidissement qui fument, la ville éteinte, le ciel de nuit.
- **Le parking** (3.1).

**Le monde comme barre de progression** (design, section 11) :
- Les baies s'éteignent une à une, et le sol se couvre de verre et d'or (des tas figés, dessinés par lots).
- Une rangée vidée fait tomber ses plafonniers d'un coup, avec un claquement de relais.
- Le volume des machines suit la part de baies encore allumées autour du joueur : un bloc vidé devient silencieux.
- La lumière principale baisse avec la part de rangées allumées dans l'aile, sans descendre sous 25 %. La lumière de chaque allée baisse avec ses deux rangées.
- Le visage de RITA s'inquiète, puis transpire.
- Au parking, le tableau du cours de la barrette baisse à mesure qu'on casse.
- La ville reste noire : elle se rallumera à la chute du Hall Général, qui n'est pas dans la v0.1.

**Le dévoilement** (les secondes 25 à 30 du concept). Juste après la réponse à la première offre :
1. les plafonniers de l'allée 2 baissent 3 s : RITA boude ;
2. pendant ce temps, ceux du reste du hall s'allument en cascade vers le dôme, et la brume s'éclaircit : 200 m d'allées jusqu'au visage ;
3. derrière le joueur, les volets de la verrière remontent dans un grondement ; la lune entre et dessine les montants sur le sol de l'allée ;
4. RITA dit : « Ne vous découragez pas : il n'en reste que 47 999. »

On ne prend jamais le contrôle de la caméra au joueur : le son des volets et l'ombre des montants lui donnent envie de se retourner.

**Les indices du mystère dans la v0.1**, placés comme dans le design (section 12) :
- la phrase « Puis-je faire autre chose pour vous ? » au bout des phrases longues, et l'au revoir manqué du menu ;
- le casque-micro de standardiste sur son visage ;
- la musique d'attente : au menu, dans le monte-charge, et pendant les offres ;
- les imprimantes à tickets du bout des rangées. Chacune sort une fois le vieux ticket du design : « 1 MARGHERITA, 1 BOISSON. LIVRAISON. 21/03/1998 ». On l'arrache avec E. Il s'affiche en gros plan et reste dans la sauvegarde pour le futur journal ;
- le menu de pizzeria de 1998 punaisé dans le local technique, avec la note au stylo (texte du design ; nom de la pizzeria à vérifier) ;
- le bouton Z du monte-charge et son post-it.

Le téléphone qui sonne n'est pas dans la v0.1 : le design le fait entendre à partir de l'atrium.

**La lumière.** C'est le néon clinique dans le noir de la key art et de la bible provisoire. Le détail viendra de la direction artistique validée en Phase 5.
- **Une seule lumière ombrée** : la directionnelle froide du socle (`#BFD2E6`), à ombres douces. Dans le hall, elle figure les rangées de plafonniers (bible : « pas de soleil »). Au parking, elle devient la lune.
- **Une lumière non ombrée par allée** (Forward+), qui baisse avec ses rangées. Les bandeaux des plafonniers et les voyants sont émissifs, avec du bloom en HDR.
- **La lampe frontale** (L) s'allume seule dans le noir. C'est une lumière non ombrée, étroite, qui rend lisibles les allées éteintes.
- **La lune par la verrière** est une lumière non ombrée à masque : le masque dessine les montants sur le sol sans coût d'ombre.
- **Le parking** : lampadaires au sodium et ampoules chaudes de la camionnette, en contrepoint du bleu du hall.
- **Pas de lumière** pour la pensée ni pour le visage : émissif, halo et bloom (design).
- **L'ambiance** vient du ciel (l'ambiance en trois tons du socle). Des Adaptive Probe Volumes sont cuits pour les sources qui ne changent pas : panneaux de sortie, lueur du hall lointain, ciel. Quatre sondes de réflexion.
- **Zones de lumière** : les lumières de la zone où le joueur n'est pas (hall ou parking) sont coupées.
- **Global Volume** (`GameVolumeProfile` du socle) : tonemapping ACES, bloom léger, Color Adjustments, White Balance froid, vignette discrète, SSAO en Renderer Feature et en demi-résolution, aberration chromatique en éclair sur les critiques. Brouillard aux couleurs de `Palette.cs` (brume `#2C3B4F`), plus des cartes de brume pour la profondeur.

**L'ambiance sonore** (design, section 14) :
- **Dans le hall** : ronflement des ventilateurs, bourdonnement électrique, serveurs. Le volume suit la part de baies allumées autour du joueur. Bips de serveurs au hasard, sifflement près des baies chaudes.
- **Au parking** : vent, ville lointaine, souffle des tours de refroidissement.
- **Dans le monte-charge** : la musique d'attente, moteur et carillon d'étage, et parfois une réplique de RITA.
- **La musique de jeu** en couches : une nappe d'exploration avec un arpège tiré du thème, une couche de chasse quand la pensée est à moins de 15 m, une couche de plus par palier de série. Pendant une offre, la musique baisse et un extrait du thème passe en son de téléphone : on est mis en attente.
- **Le mixeur** : Master, puis Music, SFX, Voice et Ambience, avec les volumes exposés MasterVol, MusicVol, SFXVol, VoiceVol et AmbienceVol. La voix fait baisser la musique et l'ambiance par sidechain, jamais par les paramètres des curseurs.

### 3.9 HUD

La disposition suit le design (section 15). Deux ajouts de la v0.1 sont signalés.

| Zone | Contenu | Comportement |
|---|---|---|
| Haut gauche | L'argent. Dessous, le post-it d'objectif (ajout v0.1) : « Extincteur : 32 / 60 € », « Aile sud-est : 23 % », « Datacenter : 0,16 % » | Le compteur défile en 0,4 à 1,2 s selon l'écart. Chaque gain (« +0,40 € ») s'empile à côté en doré, monte et se fond dans le total |
| Haut droite | Le QI : une copie du portique, avec un petit visage dans le palier du moment. Dessous, la série : tampon « SÉRIE ×N » et fine jauge des 25 s | Les chiffres roulent ; ceux qui changent restent orange 0,5 s |
| Droite | Les notifications : 3 post-its au plus | Ils claquent avec un léger rebond |
| Centre | Un point discret, qui devient un petit crochet sur une baie à portée ; les invites (« E Appeler le monte-charge ») ; l'arc de direction du chuchotement, en option | Le point ne révèle jamais la cachette de la pensée |
| Bas gauche | L'outil en main, ses améliorations en pictogrammes, la jauge de CO2, les six emplacements | Un outil acheté arrive avec un éclat |
| Bas droite | Le sac : une jauge découpée par matière (verre, métaux, puces, mémoire, cartes), chacune avec son pictogramme, et le poids (« 12,4 / 20 kg ») | Plein, un post-it « SAC PLEIN » claque et rappelle le monte-charge |
| Bas centre | Les sous-titres : « RITA » dans la couleur de son palier, « MARCO » dans la sienne ; les aides contextuelles au-dessus | 2 lignes au plus, taille réglable |
| Dans le monde | Les portiques du QI au-dessus des allées, les panneaux d'allée, l'écran d'accueil, les plafonniers ; les textes « −2 QI » et « +0,40 € » ; la fenêtre d'offre | Textes en pool, 8 au plus en même temps |

- Le HUD est caché pendant l'intro et la pause. Dans la boutique, seuls l'argent et le sac restent.
- Une option d'interface minimale ne garde que les sous-titres, pour les captures et les vidéos ; l'option masquée retire tout (design).
- **La progression globale** se lit à trois niveaux : le QI, la part de l'aile et la part du datacenter. Cette dernière est minuscule exprès : c'est la blague d'échelle (329 baies sur 48 000, soit 0,69 % à la fin de la tranche).

**Les aides contextuelles**, une seule fois chacune :
- « Clic gauche : frapper »
- « Écouter : la pensée de RITA chuchote dans les câbles »
- « La rabattre vers le bout de la rangée, puis frapper sa baie »
- « Passer sur les débris pour les ramasser »
- « Sac plein : monter vendre à Marco »
- « Maintenir F : accepter. Frapper : refuser. »
- « Clic droit : geler »
- « Trancher les deux boîtes de jonction d'une rangée pour l'y enfermer »
- « Clic droit maintenu sur un faisceau tranché : tirer »

### 3.10 Boutique

**Le déroulé.**
1. Dans le hall, E sur le bouton du monte-charge. Montée de 8 s, portes sur le parking, 12 m jusqu'à la camionnette.
2. À moins de 2 m de la trappe, Marco salue le joueur et l'invite « E Parler » s'affiche.
3. E fait glisser la caméra en 0,4 s vers le comptoir (`CM_Shop`). Marco est à gauche, le panneau d'outils à droite, et au centre une planchette à pince : c'est l'interface (design). La souris est libérée ; le monde continue de tourner.
4. Échap ou E referme la boutique. On redescend au hall par le monte-charge.

**La planchette.** Ses onglets sont ceux du design : VENDRE, OUTILS, ÉQUIPEMENT, DIVERS. L'onglet BADGES n'apparaît pas dans la v0.1.

| Onglet | Article | État |
|---|---|---|
| VENDRE | « TOUT VENDRE », un gros bouton-tampon. Le butin vole du sac vers la balance ; le détail par matière s'affiche avec son unité et le prix de Marco ; le total défile ; Marco commente | toujours |
| OUTILS | Extincteur ; Hache | achetables ; la hache après l'extincteur |
| OUTILS | Touches renforcées I et II ; Clavier mécanique I ; Givre profond | achetables ; le givre profond après l'extincteur |
| OUTILS | Masse, Robots retournés, Grenades IEM | verrouillés, avec leur post-it (3.4) |
| ÉQUIPEMENT | Sac à dos, puis sac de chantier ; Aimant de frigo ; Casque antibruit | achetables |
| DIVERS | Calculatrice solaire, pour presque rien (design) | achetable |

Soit 11 articles achetables et 3 verrouillés, chacun avec son polaroïd. L'ordre d'achat attendu reprend celui du modèle d'économie jusqu'à la hache, avec les noms du design (section 8).

**Une carte d'article** est un polaroïd : le rendu de l'objet, son nom, son effet en une ligne, l'avant et l'après en chiffres (« Cadence : 3 → 3,6 coups/s ») et une étiquette de prix. Un article trop cher dit ce qui manque : « il manque 12,40 € ».

**L'achat.** Le bouton « ACHETER » est un tampon qui laisse « VENDU ». Suivent le jingle, des confettis, et Marco qui tend l'outil. L'outil quitte le panneau perforé et apparaît en main avec une animation d'équipement. Puis une notification, et une réplique de RITA par les haut-parleurs du parking.

### 3.11 Notifications

Ce sont des post-its jaunes, sur la droite de l'écran (design).

| Type | Exemples | Son | Icône |
|---|---|---|---|
| Gain | « Vente : +12,40 € » ; « Offre acceptée : +5 € » ; « Rangée 7 éteinte : +12 € » | tiroir-caisse | coins |
| Objectif | « Extincteur disponible chez Marco » | carillon | fire-extinguisher |
| Monde | « Barricade ouverte » ; « Pensée enfermée : rangée 15 » | grave | server-off |
| Accord | « Rangée 5 réservée à RITA » ; « Pause : 20 s » ; « Promesse rompue » | carillon d'offre | hand-coins |
| Alerte | « Sac plein : monter voir Marco » | bip | triangle-alert |
| Série | « Nouvelle meilleure série : 6 » | montée | zap |
| Indice | « Ticket ajouté au dossier » | imprimante | ticket |

Règles :
- 3 post-its visibles au plus ; les suivants attendent.
- Deux notifications identiques fusionnent.
- Les ramassages n'en créent pas : ils ont leurs textes flottants dans le monde.
- La sauvegarde n'est pas une notification : une petite touche de clavier tourne 1 s dans un coin (design).

### 3.12 Les offres de RITA

C'est la négociation du design (section 8), réduite aux types qui ont un sens dans la v0.1.

**La fenêtre.**
- Elle surgit à 1,8 m devant le joueur, un peu à gauche, inclinée vers lui comme sur la key art, en 0,25 s avec un petit rebond. Puis elle suit la tête en douceur et se range en haut à gauche du champ de vision. Elle ne cache jamais le centre de l'écran.
- Elle porte une barre de titre « RITA » avec une croix décorative, un texte gros et rond, le montant en orange, deux boutons et une fine barre de temps de 10 s.
- **[Accepter]** en bleu-gris : maintenir F 0,6 s (un anneau se remplit). Tiroir-caisse, et la somme file dans le compteur.
- **[Frapper]** en orange : n'importe quel coup refuse. Le bouton « Frapper » vole en éclats de verre, et le coup porte sur la baie visée. C'est le gag de la key art.
- **Ignorer** : au bout de 10 s, la fenêtre se réduit. RITA le prend pour un non poli. Ignorer n'est jamais pénalisé.
- Pendant l'offre, la musique passe en mise en attente.

**Les montants.** Ils viennent de la formule du design, chiffrée par `economy/` : le gain moyen des cinq dernières minutes, fois la durée de la concession, fois un facteur de tentation propre au type, arrondi à un nombre rond (5, 8, 12, 20, 50, 120). Ils sont lus à voix haute par assemblage de fragments pré-rendus, comme un vieux répondeur. Le même nombre s'affiche « 5 € » en français et « $5 » en anglais ; une option force l'une ou l'autre monnaie.

**Les types d'offre de la v0.1.**

| Type | Exemple (design) | Ce qu'on gagne | Ce qu'on concède | Compromission |
|---|---|---|---|---|
| Pot-de-vin | « Je vous paie 5 € pour arrêter. » | de l'argent tout de suite | une pause de 15 à 30 s sans frapper ; un post-it « PAUSE » compte les secondes | 1 point |
| Épargne | « 120 € si vous laissez la rangée 14 tranquille. C'est une très bonne rangée. » | plus d'argent | une rangée reste allumée, barrée d'un ruban « RÉSERVÉ RITA » | 2 points |
| Troc | « Une hache neuve contre deux minutes de pause. Juste deux. » | la hache en avance (seul troc de la v0.1, possible à partir de 20 min) | une pause de 2 min sans frapper : on peut ramasser, vendre, explorer | 1 point |
| Remise | « Un bon de −10 % chez votre revendeur si vous épargnez cette rangée. » | une réduction chez Marco | comme l'épargne | 1 point |

**Le rythme** (design) :
- La première offre est le pot-de-vin de 5 €. Elle arrive juste après le premier critique, et dans tous les cas avant 2 min de jeu.
- Ensuite, une offre toutes les 2 à 4 minutes de jeu actif, choisie par le directeur (3.13). La v0.1 en compte une douzaine.

**Refus et surenchère.** En haute définition, un refus peut amener une surenchère, jusqu'à trois fois (« 8 €. 12 €. Dernier prix. »). Les montants sont lus par fragments, et la dernière fenêtre porte « Dernier prix » écrit, sans réplique de plus.

**Les promesses.**
- Frapper pendant une pause, ou casser une rangée réservée, rompt la promesse.
- Une promesse rompue ne retire jamais d'argent au joueur. RITA est vexée : plus d'offres pendant 5 minutes, et une réplique amère. Dans le jeu complet, ses défenses montent aussi d'un cran pendant 2 minutes ; dans la v0.1, la surchauffe passe à 6 baies pendant ce temps.

**La compromission** est le total caché des offres acceptées (design). Elle est gardée dans la sauvegarde et se voit sur le « Contrat RITA » du pare-brise de Marco, dont les cases se cochent. Son seuil, qui mène à la fin à part, ne peut pas être atteint dans la v0.1.

**Une contrainte pour l'économie** : même en acceptant toutes les offres, la hache doit rester atteignable vers 30 min (section 8).

### 3.13 La surchauffe et le directeur de rythme

**La surchauffe** est la seule défense de RITA dans la v0.1 (design, section 7).
- **Quand** : dès la 10e minute, juste avant que l'extincteur soit abordable.
- **Ce qu'elle fait** : RITA pousse 4 à 6 baies en régime forcé, celles que le joueur attaque et celles qui les entourent. La cible tourne. Ces baies rougeoient, ondulent et sifflent. Le clavier rebondit avec un « boing », et une touche fond un peu.
- **Ce qu'elle coûte au joueur** : près d'une baie en surchauffe, l'image ondule et l'on avance 30 % moins vite. Aucun dégât.
- **La parade** : 2 s de jet d'extincteur la gèlent ; le coup suivant la fait éclater avec tout son butin.
- **L'annonce** : « Pour votre sécurité, cette baie est désormais brûlante. »
- **La barricade** (ajout de la v0.1) : les 4 baies mobiles du sas sont en surchauffe permanente. Elles ferment les blocs central et nord jusqu'à l'extincteur.

**Le directeur de rythme** (design) : toutes les 20 à 40 s, un petit module mesure la pression, c'est-à-dire la vitesse à laquelle le joueur fait perdre du QI à RITA. Il choisit alors une réplique, une offre ou une défense. Au plus deux défenses actives à moins de 30 m du joueur, et au plus une nouvelle défense toutes les 20 s.

### 3.14 Pause et options

**La pause** (design). Échap arrête le jeu par `TimeController`, assombrit l'écran et pose un post-it « PAUSE CAFÉ ». Le son baisse de 6 dB. Les boutons sont Reprendre, Options, Menu principal et Quitter le jeu ; Plan et Journal viendront plus tard. La partie se sauvegarde à l'ouverture de la pause, et aussi en revenant au menu et en quittant.

**Les options**, communes au menu et à la pause, se présentent comme un formulaire administratif à onglets (design). Elles s'appliquent tout de suite et sont gardées dans `settings.json`.

| Onglet | Réglages de la v0.1 |
|---|---|
| Jeu | Langue des textes (français, anglais) ; langue des voix, indépendante ; monnaie affichée (automatique, euro, dollar) ; frappe automatique en maintenant (activée par défaut) ; interface complète, minimale ou masquée |
| Contrôles | Sensibilité de la souris, horizontale et verticale ; inversion verticale ; maintien ou bascule pour la course et l'accroupi |
| Graphismes | Résolution ; plein écran, fenêtré sans bordure ou fenêtré ; synchronisation verticale ; limite d'images (60, 120, 144, sans limite) ; préréglage (basse, moyenne, haute, ultra) ; échelle de rendu ; anticrénelage ; ombres ; densité des particules et des débris ; intensité du halo ; champ de vision (75 à 110° horizontaux) ; balancement de tête |
| Audio | Volumes général, musique, effets, voix et ambiance (0 à 100 %, courbe en décibels) ; sous-titres |
| Accessibilité | Réduction des flashs ; secousses (0 à 100 %) ; gel d'image (oui ou non) ; ondulation de chaleur (oui ou non) ; sous-titres en trois tailles, fond opaque au choix, nom du locuteur, sous-titres des sons utiles (« [chuchotement, à gauche] ») ; arc de direction du chuchotement ; couleur de la pensée (blanc, jaune, magenta) ; taille de l'interface (80 à 130 %) |

- « Rétablir les valeurs par défaut » remet les valeurs de `SettingsDefaults`.
- La réassignation des touches et la manette, prévues par le design, ne sont pas dans la v0.1. ZQSD et WASD marchent d'office ; le champ des touches existe déjà dans `settings.json`.
- Les préréglages de qualité jouent sur l'échelle de rendu (0,75 à 1), les ombres (coupées, 1024, 2048, 4096), le SSAO (coupé à élevé), l'anticrénelage (SMAA, ou TAA en ultra), la densité des particules et des débris (×0,5 à ×1) et le `PerformanceBudget` (80 à 150 corps actifs, distance des imposteurs).

### 3.15 Sauvegarde JSON

Tout ce qui suit reprend le design (section 16), réduit à ce qui existe dans la v0.1.

**Les fichiers.**
- `save.json` pour la partie, avec deux copies de secours tournantes, `save.bak1` et `save.bak2`. `settings.json` pour les options, à part.
- Ils sont dans `Application.persistentDataPath`. Ce dossier dépend du nom de la société, encore `DefaultCompany` : il sera tranché avec le nom du studio (`Docs/DECISIONS.md`).
- Sérialisation par `JsonUtility`.
- Écriture dans un fichier temporaire, puis remplacement d'un coup. Si le fichier principal est abîmé, le jeu charge la copie valide la plus récente et le dit : « Partie restaurée depuis la copie de secours ».
- Un numéro de version du format, et une migration par version.
- Un seul emplacement de partie dans la v0.1.

**Quand.**
- Toutes les 60 s si quelque chose a changé.
- Tout de suite après une vente, un achat, une offre acceptée, une rangée éteinte et la barricade ouverte.
- À l'ouverture de la pause, en revenant au menu, quand la fenêtre perd le focus, et en quittant.

L'écriture se fait hors du thread principal. Une petite touche de clavier tourne 1 s dans un coin.

**Le chargement.** « Continuer » recharge tout. Le joueur réapparaît au dernier point sûr (l'entrée d'allée ou le monte-charge le plus proche), et RITA dit « Rebonjour. ».

**Le contenu** (exemple réduit) :

```json
{
  "version": 1,
  "savedUtc": "2026-12-20T18:42:10Z",
  "playSeconds": 1834,
  "moneyCents": 41240,
  "iq": { "milestone": 0, "points": 1650.0 },
  "compromission": 3,
  "offers": { "made": 9, "accepted": ["pot", "epargne"], "refused": 7, "promisesBroken": 0 },
  "tools": { "owned": ["clavier", "extincteur"], "equipped": "extincteur" },
  "upgrades": { "touchesRenforcees": 2, "clavierMecanique": 1, "givreProfond": 0, "sac": 1, "aimant": 1, "casque": 0, "calculatrice": 0 },
  "bag": [ { "item": "verre", "kg": 6.4 }, { "item": "puce", "count": 23 } ],
  "safePoint": "allee_5_sud",
  "zone": {
    "id": "hall_general_se",
    "bays": "AAECAwQFBgcICQoLDA0ODxAREhMUFRYX…",
    "cutJunctions": [ "Junction_R10_N", "Junction_R10_S" ],
    "barricadeOpen": true
  },
  "groundLoot": [ { "row": 7, "verreKg": 2.1, "puce": 14, "barrette": 1 } ],
  "deals": { "reservedRows": [5], "pauseSecondsLeft": 0, "vexedSecondsLeft": 0 },
  "clues": { "tickets": ["ticket_1998_a"] },
  "linesHeard": [ { "id": "rita_coup_hd_03", "lastPlaySeconds": 1610 } ],
  "stats": { "hits": 2311, "crits": 41, "bestStreak": 7, "baysOff": 188, "earnedCents": 129000 }
}
```

- `bays` contient un octet par baie, comme le veut le design, soit 329 octets encodés en base64. L'octet garde l'état de la porte (2 bits), le nombre de lames sorties (3 bits), les ventilateurs (1 bit) et l'état « morte » (1 bit). Au chargement, les lames manquantes sont reprises du haut vers le bas.
- Le butin laissé au sol ne se perd jamais : il est compté en tas par rangée (`groundLoot`). Les tas de débris, eux, sont régénérés au chargement, de façon déterministe, autour des baies cassées.
- Le fichier fait moins de 30 Ko.

### 3.16 Menu debug F1

Il s'ouvre dans l'éditeur et dans les builds de développement. Dans les builds publics, seulement si le jeu est lancé avec l'argument `-debug` (design). C'est un panneau uGUI simple, et la souris est libérée tant qu'il est ouvert. Il reprend le socle du CLAUDE.md et les ajouts du design.

| Rubrique | Commandes |
|---|---|
| Argent | +100, +10 000, ×10 ; remettre à zéro |
| Améliorations | tout débloquer ; débloquer outil par outil ; tout réinitialiser |
| Téléportation | monte-charge (hall), parking, local technique, entrée de chaque allée (1 à 9), sas, grille nord, verrière |
| Temps | ×0,25, ×1, ×2, ×4, ×10 ; physique en pause. Au-delà de ×2, le plafond de corps actifs passe à 40, parce que la physique fait plus de pas |
| Capture HD | ×2 ou ×4 la résolution de l'écran, avec ou sans interface, dans `Docs/Screenshots/` |
| RITA | régler le QI ou sauter à un jalon ; visage en haute définition ou en polygones ; jouer une réplique par son identifiant et son palier ; déclencher une offre d'un type donné ; régler la compromission ; forcer un état de la pensée, ou la figer ; mettre en surchauffe les baies visées |
| Monde | éteindre ou rallumer une rangée ; réparer toutes les baies ; casse ×100 ; ouvrir la barricade ; vider les débris |
| Affichage | graphe du réseau (nœuds, arêtes, coupures) ; bulle des 30 baies réelles ; compteurs de performance (images par seconde, millisecondes CPU et GPU, appels de dessin, triangles, corps actifs, baies réelles, particules, mémoire) |
| Sauvegarde | sauver ; charger ; effacer ; ouvrir le dossier |
| Langues et monnaie | basculer la langue des textes, celle des voix et la monnaie |
| Tests | test de charge (300 débris, 2 000 baies) ; pilote automatique (démarrer, arrêter, étape en cours) ; « pose key art » (place le joueur, la pensée, un critique et la fenêtre d'offre comme sur la key art, fige l'instant et prend une capture HD) |

### 3.17 Ce qui est exclu de la v0.1

- **La structure du Hall Général** : secteurs, armoires de brassage, faisceaux maîtres (débranchés à la main dans le design), le Guichet (son cœur), sa chute, l'atrium et les badges. Le design les place juste après la v0.1 (section 17). Les armoires électriques de l'aile ne sont qu'un décor.
- **Les cinq quartiers** : leurs halls, leurs cibles, leurs butins, leurs couleurs et leurs conséquences.
- **Les paliers 4 à 6** (masse, robots retournés, grenades IEM), verrouillés dans la boutique.
- **Les robots réparateurs**, qui arrivent avec la hache dans le jeu complet.
- **Les autres défenses** : ventilateurs, arroseurs, glissade sur sol mouillé.
- **Les autres améliorations** : rétroéclairage, câble spiralé, pavé numérique, touches renforcées III, clavier mécanique II, bouteilles, lance longue, neige carbonique, améliorations de la hache, aimants 2 et 3, lampes puissante et UV, protections thermiques, semelles.
- **Les tubes pneumatiques** et le ramassage par robots.
- **Les offres à crédit, de dernier recours et les cadeaux** ; la tirelire de la mairie et le remboursement ; la fin à part liée à la compromission.
- **Le plan d'évacuation (Tab) et le journal (J)** : leurs touches sont déclarées mais inactives. Les tickets trouvés sont gardés dans la sauvegarde.
- **Les paliers de QI 2 à 5** : modes polygones (sauf la seconde du critique), pixels, ASCII et smiley du visage, voix abîmées, filtre de texte, fenêtres dégradées, versions de la musique.
- **Le téléphone qui sonne**, le belvédère à grimper, la vallée qui s'éteint, la ville qui se rallume, le ciel qui avance vers l'aube, le commerce de Marco qui grandit.
- **La descente**, la salle zéro, les quatre fins et le mode libre. À la place, une carte « Fin de la version 0.1 » avec les statistiques de la partie s'affiche quand l'aile est rasée ; on peut ensuite continuer à se promener.
- **La manette, la réassignation des touches** et le mode photo (sauf la « pose key art » du menu F1).
- **Steamworks**, les succès et la sauvegarde dans le cloud.
- **La coopération.** L'architecture ne la ferme pas : un seul propriétaire de l'état, des événements.

---

## 4. La partie de vérification (Phase 8)

### 4.1 Méthode

**Le pilote automatique.** Claude ne peut pas tenir la souris en Play Mode. La partie complète est donc jouée par `PlaythroughBot` (module DebugTools), qui pilote le joueur par le crochet de test de `PlayerInputReader`. Il suit la route `VerificationRoute`, un ScriptableObject :
- il marche vers les points de passage et vise les pièces des baies ;
- il traque la pensée en entrant par le bout ouvert des rangées ;
- il monte vendre quand le sac est plein et achète dans l'ordre prévu ;
- il gèle, tranche et tire ;
- il répond aux offres selon la route.

**Les vitesses.**
- Étapes 0 à 6 à vitesse ×1 : on juge le ressenti et on prend les captures.
- Étapes 7 à 21 à ×4, avec la casse ×100 pour finir l'aile.
- Environ 15 min de temps réel pour 40 min de jeu.

**Le rapport.** Le pilote écrit un rapport JSON : l'heure de jeu de chaque étape comparée à la cible, et le nombre d'erreurs de la console.

**Ses limites.** Il joue plus vite qu'un humain. Ses temps servent à repérer les régressions, pas à valider le rythme. Le rythme et les 60 images par seconde se valident sur le PC de l'utilisateur, par une partie test (question ouverte n° 3).

**La sauvegarde.** La partie démarre sur une sauvegarde effacée par F1.

### 4.2 Le chemin, de l'intro au troisième palier

Temps de jeu visés pour un joueur normal, sur l'horloge de partie qui démarre au premier carton de l'intro.

| # | Étape | Ce qui se passe | Ce qu'on vérifie | Temps visé |
|---|---|---|---|---|
| 0 | Lancement | Boot, avertissement des flashs, menu | Réglages appliqués, musique d'attente, aucune erreur | moins de 10 s réelles |
| 1 | Menu | Survol des boutons, Options ouvertes puis fermées, Nouvelle partie | Les yeux de RITA suivent le curseur ; réplique au survol de Quitter ; le coup figé reprend 0,6 s | moins de 30 s réelles |
| 2 | Intro | Message d'attente, carton, descente, portes | Voix et sous-titres synchronisés ; main rendue à 0:09 ; l'intro se passe (vérifié sur une seconde partie) | 0:00 à 0:16 |
| 3 | Baie d'accueil | 3 coups : étoile, pluie, lame | Gels de 35, 50 et 45 ms ; touches lisibles en l'air ; « −2 QI » ; portique de 14 000 à 13 998 ; « Je vais considérer que c'était un accident. » | 0:09 à 0:25 |
| 4 | Premier ramassage | Passer sur les débris | Tics qui montent, « +0,40 € », sac | 0:25 à 0:35 |
| 5 | Première traque | La pensée file dans la rangée 4 ; on la rabat ; critique en B-04-18 | Chuchotement en 3D ; voyants qui battent ; cri ; visage en polygones 1 s ; « Échap » s'envole ; « −22 QI » ; série ×1 | 0:35 à 1:30 |
| 6 | Offre 1 et dévoilement | « Je vous paie 5 € pour arrêter. » ; trois refus à coups de clavier (« 8 € », « 12 € », « Dernier prix ») | Le bouton « Frapper » vole en éclats ; montants lus par fragments ; plafonniers du hall en cascade ; volets ; lune ; « il n'en reste que 47 999 » | 1:30 à 2:00 |
| 7 | Bloc sud et première rangée | Casse des allées 1 à 3 | Aides contextuelles ; rangée éteinte vers 4:30 : plafonniers, relais, prime ; machines plus calmes | 2:00 à 5:00 |
| 8 | Première vente et premier achat | Monte-charge, parking, Marco, « TOUT VENDRE », puis le sac à dos ou les touches renforcées | Trajet de moins de 30 s ; balance ; total qui défile ; Marco parle ; l'achat se voit ; sauvegarde | 5:00 à 6:30 |
| 9 | Offre d'épargne | Acceptée en maintenant F | Ruban « RÉSERVÉ RITA » sur la rangée proposée ; compromission +2 ; case cochée sur le Contrat RITA | vers 8:00 |
| 10 | Surchauffe | RITA chauffe les baies attaquées | « boing », touche qui fond ; ondulation ; −30 % de vitesse ; réplique d'annonce | dès 10:00 |
| 11 | Palier 2 : extincteur | Achat chez Marco | Objectif atteint ; l'extincteur quitte le panneau perforé et passe en main ; réplique | vers 11:00, toujours avant 15:00 |
| 12 | Barricade | Geler puis briser les 4 baies mobiles | Jauge de CO2 ; gels de 120 ms ; « Barricade ouverte » | 11:00 à 13:00 |
| 13 | Bloc central | Geler et briser ; traques dans les boucles ; acheter givre profond, aimant de frigo et sac de chantier ; accepter un pot-de-vin et respecter la pause | Fuite par l'autre bout ; 2 leurres ; un raté casse la série ; post-it « PAUSE » qui compte ; coups refusés pendant la pause ; aimant collé au clavier | 13:00 à 22:00 |
| 14 | Bloc nord et ticket | Traques dans le bloc nord ; un ticket arraché | Ticket en gros plan, « Ticket ajouté au dossier » | 22:00 à 30:00 |
| 15 | Offre de troc | « Une hache neuve contre deux minutes de pause. » refusée | Réplique de refus ; rien ne change | vers 25:00, pendant l'étape 14 |
| 16 | Palier 3 : hache | Achat chez Marco | Hache en main ; réplique | vers 30:00 |
| 17 | Piéger et arracher | Trancher les 2 boîtes d'une rangée du bloc nord ; critique ; tirer un faisceau tranché | « Pensée enfermée : rangée 15 » ; 18 baies qui meurent en cascade ; un coup les vide | 30:00 à 34:00 |
| 18 | Pause et options | Échap ; volumes ; champ de vision à 100 ; sensibilité ; textes en anglais, voix en français, monnaie en dollars ; retour au français | Valeurs appliquées tout de suite et retrouvées dans `settings.json` | 34:00 à 35:00 |
| 19 | Sauvegarde et chargement | Menu principal, puis Continuer | Mêmes argent, QI, outils, baies, boîtes tranchées, rangée réservée et butin au sol ; dernier point sûr ; « Rebonjour. » | 35:00 à 36:00 |
| 20 | Promesse rompue | Casser la rangée réservée | Aucun argent retiré ; RITA vexée ; plus d'offres pendant 5 min | 36:00 à 37:00 |
| 21 | Aile rasée | Fin de la casse | Carte « Fin de la version 0.1 » avec les statistiques ; promenade libre ensuite | vers 40:00 |
| 22 | Clôture | Captures, console, builds | Zéro erreur, artefacts présents | — |

### 4.3 Les captures

Toutes en HD par F1, dans `Docs/Screenshots/`. On les regarde soi-même avant de les montrer (CLAUDE.md).

| Fichier | Contenu |
|---|---|
| v01_menu.png | Menu : logo, boutons, hall vivant, coup figé, visage |
| v01_intro_monte_charge.png | Cabine, post-it, afficheur, bouton Z |
| v01_gameplay_keyart.png | « Pose key art » : allée 2 vers le nord, coup à droite, étincelles, touches, visage au fond, portique, fenêtre d'offre à gauche |
| v01_critique.png | Critique : visage en polygones, arc, « −22 QI », tampon |
| v01_offre.png | Fenêtre d'offre et bouton « Frapper » qui éclate |
| v01_devoilement.png | Plafonniers du hall en cascade, lune et montants sur le sol |
| v01_rita_ecran.png | RITA en train de parler, en gros plan sur l'écran d'accueil |
| v01_boutique.png | Planchette, polaroïds, Marco cadré |
| v01_marco.png | Marco en train de parler, la vallée derrière |
| v01_hud_vente.png | Le moment le plus chargé : total qui défile, post-its, textes flottants |
| v01_extincteur.png | Jet de CO2 et baie gelée |
| v01_hache.png | Rangée arrachée |
| v01_rangee_eteinte.png | Une rangée éteinte à côté d'une rangée allumée |
| v01_options.png | Écran des options |
| v01_anglais.png | HUD, fenêtre d'offre et sous-titres en anglais, en dollars |

On compare avec la key art, point par point :
- les teintes (glacier, ambre, vert des cartes, orange d'action) ;
- la taille et la place du visage ;
- la lisibilité du portique et des touches ;
- le sens des étincelles ;
- la profondeur de la brume ;
- le style de la fenêtre d'offre.

Chaque écart est corrigé avant le tag.

### 4.4 Done gate, console et builds

- **Les six axes du visual-scorecard**, notés de 1 à 5 avec une preuve chacun : discipline de la palette, unité de style, profondeur de la lumière, silhouettes, intention de l'interface, visibilité du retour. Tout ce qui est sous 3 est corrigé, et au moins une passe de correction est faite même si tout passe. Le contrôle machine vient d'abord : aucun `Default-Material`, aucune police par défaut non stylée, aucune particule ni aucun panneau blanc ou gris par défaut.
- **La console** : zéro erreur, lue par `unity command console get --level warn` (le champ `groundTruth` donne le vrai nombre). Les avertissements propres à Unity sont notés dans le journal.
- **Le contrôle en Play Mode** : l'état de la partie est lu par `unity command script eval` après le passage du pilote, et des captures sont prises par `unity command capture game_view --source camera`.
- **Les builds** : macOS (Apple Silicon) et Windows x64 en Mono, l'IL2CPP de Windows ne pouvant pas se compiler depuis un Mac. La preuve tient en trois faits : la commande a réussi, le journal n'a aucune erreur de build, et l'artefact existe avec une taille non nulle.
- **La livraison** : `Docs/CHANGELOG.md`, `Docs/JOURNAL.md`, `Docs/BACKLOG.md` et `Docs/DECISIONS.md` à jour, commit, tag `v0.1-base`, compte-rendu à l'utilisateur.

---

## 5. La liste des assets de la v0.1

### 5.1 Le pipeline

| Méthode | Outil | Sert à | Sortie |
|---|---|---|---|
| Blender scripté | Blender 5.2 sans interface ; scripts dans `Tools/Blender/`, à partir de `kit.py`, un script par famille ; reprise des fonctions de la key art (baie, lame, clavier, main, cordon, post-it, visage, compteur, fenêtre) | Modèles, textures cuites, rendus (logo, polaroïds, fiches de contrôle) | FBX, PNG |
| Procédural dans Unity | Shader Graph, scripts, Particle System | Matériaux animés, voyants, hologramme, givre, ciel, brume, effets | Assets Unity |
| Synthèse numpy | Python 3.13 et numpy, puis ffmpeg (loudnorm, silenceremove) et oggenc | Bruitages, ambiances, musique, babillage de Marco | WAV 48 kHz pour les sons courts, OGG Vorbis pour les boucles et la musique |
| eSpeak NG | eSpeak NG 1.52, installé par Homebrew, utilisé hors du jeu ; seuls les fichiers audio entrent dans le projet | Voix de RITA en français et en anglais, chuchotements, fragments | WAV 48 kHz mono |
| Vecteurs libres | Lucide (licence ISC) | Icônes | PNG de 128 px dans un atlas de sprites |
| CC0 ou OFL, avec accord | Google Fonts (OFL) ; sons CC0 de secours | Polices TTF ; 3 ou 4 sons si la synthèse ne suffit pas | `Assets/_Project/ThirdParty/` et `LICENSES.md` |

Les voix MBROLA proposées par eSpeak NG ne sont pas utilisées : leurs licences sont souvent restrictives. Les variantes d'eSpeak NG qui portent le nom d'une personne ou d'une œuvre existante sont écartées.

### 5.2 Modèles 3D (Blender scripté)

Chaque modèle a sa fiche de contrôle dans `ArtDirection/sheets/<asset>/` (face, côté et dos, la face en premier ; Marco en T-pose) et son statut dans `ArtDirection/assets.md`. Les budgets suivent le CLAUDE.md : personnages autour de 30 000 triangles au plus, objets de 5 000 à 10 000, décor lointain de 1 000 à 3 000.

| Famille | Contenu | Maillages | Triangles (environ) |
|---|---|---|---|
| Baie standard (kit pré-cassé) | châssis ; porte vitrée, cadre de porte, 2 jeux d'éclats pré-cassés ; lame intacte et 2 lames éventrées ; carte et 2 demi-cartes ; barrette ; carte graphique intacte et cassée ; ventilateur et pales ; colonne de voyants ; alimentation | 18 | 6 000 par baie complète |
| Baie, versions par lots | intacte, abîmée, éteinte, imposteur d'une rangée de 18 | 4 | 150, 150, 120, 12 |
| Baie mobile et baie d'accueil | baie à roulettes (barricade) ; baie d'accueil avec son enseigne « RITA à votre service » | 2 | 6 500 chacune |
| Hall | dalle de caillebotis, sol plein, mur, mur de la verrière avec ses montants, volet ; poteau, ferme ; chemin de câbles droit, angle et passerelle ; boîte de jonction intacte et tranchée ; faisceau arraché ; plafonnier ; gaine ; grille ; porte de confinement ; porte à badge ; armoire électrique ; portique du QI ; panneau d'allée ; 3 panneaux de signalétique ; imprimante à tickets et ticket ; écran d'accueil | 27 | 20 à 1 500 chacun |
| Monte-charge | cabine (posée deux fois), 2 vantaux, panneau de boutons (P, 0, −1 à −4, Z), cadre, édicule en surface | 6 | 4 500 |
| Parking | sol et marquages, lampadaire, clôture, palette, cône, benne, guérite du gardien | 7 | 3 000 |
| Camionnette de Marco | carrosserie, roues, trappe et auvent, comptoir, panneau perforé, guirlande d'ampoules, balance, big bag, caisse, tableau blanc du cours de la barrette | 10 | 9 000 |
| Vallée, ville et fond du hall | relief en 3 couches, tour de refroidissement, toit de hall lointain, 4 immeubles, fond du hall et dôme, colonne de lumière du projecteur | 11 | 9 000 au total, moins de 3 000 par pièce |
| Local technique | bureau, chaise, écran, tableau de liège, casier, néon | 6 | 3 000 |
| RITA | tête, cheveux, mèches, blancs des yeux, iris, cils, sourcils, bouche (6 formes), casque-micro, goutte de sueur ; plus des formes pour les paupières et les sourcils | 10 | 15 000 |
| Outils | clavier : boîtier, plaque de touches, plaque mécanique, cordon spiralé, fiche, post-it ; extincteur : bouteille, poignée, goupille, tuyau, diffuseur, détendeur ; hache : fer, manche | 14 | 6 000, 4 000, 2 000 |
| Mains | gant jaune en 3 poses (clavier, extincteur, hache), main gauche en 2 poses, manche orange | 6 | 3 000 chacune |
| Touches volantes | largeurs 1, 1,5 et 2 ; légendes par atlas | 3 | 100 |
| Butin et débris | 3 éclats de verre, 3 tôles, 2 chutes de cuivre, 2 puces, 1 broche (la barrette, la carte graphique et les demi-cartes viennent du kit de la baie) | 11 | 50 à 300 |
| Marco | torse, gilet, tête, casquette, moustache, lunettes, bras, avant-bras (posés en miroir), main en 3 poses, téléphone à clapet | 12 | 7 000 |
| Objets de la boutique | aimant de frigo, sac à dos, sac de chantier, casque antibruit, calculatrice solaire, masse, robot retourné, grenade IEM | 8 | 300 à 3 000 |
| Menu | porte vitrée figée, pré-fracturée, et ses éclats | 2 | 3 000 |
| **Total** | | **157** | |

**Les scripts Blender** (environ 12, dans `Tools/Blender/`) : `bays.py`, `hall.py`, `elevator_parking.py`, `van_marco.py`, `exterior.py`, `techroom.py`, `rita.py`, `tools_hands.py`, `shop_items.py`, `loot_debris.py`, `menu_diorama.py`, plus un `export.py` commun qui applique le contrat de nommage (2.11).

**Les poses des mains** sont modélisées directement, sans squelette. Le visage de RITA et Marco sont animés par code (formes de mélange et pièces rigides), comme le prévoient le design (« pas de squelette » pour la tête) et le CLAUDE.md (animation procédurale pour les formes simples).

### 5.3 Matériaux, shaders, textures et décals

**Les matériaux.** Environ 35 matériaux URP Lit. Toutes les couleurs viennent de `Palette.cs` et de la bible provisoire, en attendant la direction artistique de la Phase 5 :
- baie nuit, acier du caillebotis et brume bleu-gris pour le hall ;
- bleu glacier pour les voyants et les plafonniers ;
- ambre des étincelles, qui porte aussi l'argent et les critiques ;
- beige bureau pour le clavier, les post-its et les badges ; métal pour les touches renforcées ;
- hologramme et bleu des fenêtres pour RITA ;
- jaune du gant et orange de la manche ; rouge de l'extincteur et de la hache ;
- sodium et ampoules chaudes au parking.

La bible interdit toute couleur de surface plus sombre que `#2B3445`.

**Les Shader Graphs** (12) :
1. Hologramme du visage : modes haute définition et polygones ; les modes pixels et caractères viendront plus tard.
2. Fenêtres de RITA : verre bleu-gris translucide.
3. Voyants des baies, dessinés par lots : état par baie, clignotement, battement de la cachette.
4. Vitre et ses étapes de fissure.
5. Givre : quantité, projection triplanaire.
6. Surchauffe : rougeoiement et ondulation.
7. Distorsion de chaleur (texture opaque activée).
8. Impulsion de la pensée dans les câbles : position, traînée, intensité.
9. Ciel de nuit : le ciel procédural du socle, avec des étoiles.
10. Lumières de la vallée : scintillement par lots.
11. Touches : légende choisie par instance, et clavier qui perd ses touches (masque par touche).
12. Cartes de brume, qui s'effacent près de la caméra.

**Les textures** (74) :

| Texture | Nombre | Taille | Méthode |
|---|---|---|---|
| Masques de fissure (étoilée, éclatée) | 2 | 1024² | Blender |
| Atlas des légendes de touches (AZERTY, QWERTY) | 2 | 1024² | Blender |
| Façades des baies, base et émission (générées dans Unity par le socle, refaites dans Blender) | 2 | 1024² | Blender |
| Motifs de voyants | 1 | 256² | numpy |
| Caillebotis (couleur, normales, masque) | 3 | 512² | Blender |
| Béton et tôle des murs | 4 | 1024² | Blender |
| Métal des baies (grilles, vis, étiquettes) | 2 | 1024² | Blender |
| Signalétique, en français et en anglais | 2 | 2048² | Blender |
| Papiers : post-it, ticket de 1998 (textes en TextMeshPro par-dessus) | 2 | 512² | Blender |
| Menu de pizzeria de 1998, en français et en anglais | 2 | 1024² | Blender |
| Livrée de la camionnette, en français et en anglais | 2 | 1024² | Blender |
| Fonds du Contrat RITA et du tableau du cours de la barrette | 2 | 512² | Blender |
| Asphalte et marquages | 2 | 1024² | Blender |
| Bruits pour les shaders (bleu, Perlin, cellules) | 3 | 256² | numpy |
| Décals : 2 brûlures, 1 fissure de sol, 3 marquages, 2 salissures, 1 givre | 9 | 512² | Blender |
| Masque de lumière des montants de la verrière | 1 | 512² | Blender |
| Silhouette de la vallée | 1 | 2048 × 512 | Blender |
| Sprites d'effets : brume, halo, étincelle, éclair, cube | 5 | 256² | numpy et Blender |
| Interface : touche en 9 tranches (3 états), post-it, cadre de tampon, planchette, cadre de polaroïd, verre de la fenêtre de RITA, réticule (2), touche de sauvegarde | 11 | 128 à 512 | Blender |
| Logo | 1 | 2048 × 1024 | Blender, d'après la key art |
| Atlas d'icônes | 1 | 1024² | Lucide |
| Polaroïds de la boutique (11 articles achetables et 3 verrouillés) | 14 | 512² | Blender |

**Les décals URP** (technique Screen Space, 64 au plus, recyclés) : fissures, brûlures, givre, marquages au sol.

### 5.4 Effets visuels

Des Particle System en pool, aux couleurs de la palette.

| # | Effet | Taille |
|---|---|---|
| 1 | Étincelles d'impact, étirées et ambrées | 6 à 10 ; 40 au critique |
| 2 | Éclair d'impact : sprite et lumière en pool de 60 ms | 1 |
| 3 | Nuée de verre, avec les éclats physiques | 20 à 40 |
| 4 | Poussière de verre qui scintille | 20 |
| 5 | Confettis de puces et de broches dorées (ramassables) | 25 à 40 |
| 6 | Fumée de lame | 6 |
| 7 | Arc électrique du critique (LineRenderer et éclair) | 1 |
| 8 | Visage en polygones : sommets qui sautent, cubes qui se détachent | 30 à 60 |
| 9 | Textes « −N QI » et « +0,40 € » (TextMeshPro en pool) | 8 au plus |
| 10 | Traînée du butin vers le sac | 1 par objet |
| 11 | Cartes de brume | 8 à 12 |
| 12 | Poussières dans l'air | 15 à 20 |
| 13 | Plafonniers qui tombent : émissif animé, poussière | 10 |
| 14 | Jet de CO2 | 60 à 120 pendant le jet |
| 15 | Givre qui gagne la baie (shader) et cristaux | 10 |
| 16 | Gerbe de glace d'une baie gelée qui éclate | 30 à 50 |
| 17 | Rougeoiement et braises des baies chaudes (baies réelles seulement) | 5 à 8 par baie |
| 18 | Ondulation de chaleur | 1 quad par baie réelle |
| 19 | Impulsion de la pensée et leurres : shader de câble, halo, traînée | 10 à 20 |
| 20 | Voyants de la baie-cachette qui battent (shader) | — |
| 21 | Boîte tranchée : étincelles bleues, gaine qui s'ouvre, câble qui fouette | 15 |
| 22 | Rangée arrachée : connecteurs qui sautent en cascade | 8 par baie |
| 23 | Pales des ventilateurs qui volent | 2 à 4 |
| 24 | Fenêtre d'offre qui vole en éclats | 30 |
| 25 | Vapeur des tours de refroidissement | 10 par tour |
| 26 | Scintillement de la vallée (shader) | — |
| 27 | Confettis d'achat et tampon « VENDU » | 40 |
| 28 | Ruban « RÉSERVÉ RITA » d'une rangée réservée | 1 |

### 5.5 Interface, icônes, logo

- **Les écrans** sont des prefabs uGUI : Canvas, Layout Groups et TextMeshPro (décision du 2 décembre). Ils sont 13 : avertissement du Boot, chargement, menu principal, confirmation, options (5 onglets), crédits, pause, HUD (avec sous-titres, post-its, aides et arc de direction), boutique (planchette), fenêtre d'offre (dans le monde), carton d'intro, fin de tranche, menu debug.
- **Les textes dans le monde** sont en TextMeshPro : portiques du QI, afficheur du monte-charge, post-its, ticket, étiquettes, textes flottants.
- **Les icônes Lucide** (environ 32), par exemple : keyboard, fire-extinguisher, axe, hammer, bot, zap, coins, hand-coins, backpack, magnet, headphones, calculator, server-off, memory-stick, cpu, circuit-board, flame, snowflake, cable, scissors, lock, ticket, triangle-alert, settings, volume-2, monitor, mouse-pointer-click, languages, play, log-out, flashlight, x. Elles complètent les pictogrammes de sécurité dessinés pour le jeu (design).
- **Le logo** est celui de la key art, rendu dans Blender en 2048 × 1024 sur fond transparent.

### 5.6 Polices

| Police | Usage (design, section 15) | Licence | État |
|---|---|---|---|
| Fredoka | Titres, boutons, fenêtres de RITA, logo dans l'interface | OFL | Dans `Tools/Blender/fonts/`, avec sa licence, en WOFF2 et en graisse grasse seulement |
| Inter | Textes, sous-titres, boutique | OFL | Sur la machine en WOFF2, fournie avec Blender |
| DejaVu Sans Mono | Compteurs, portiques du QI, afficheurs, debug | licence Bitstream Vera et domaine public | Sur la machine en WOFF2, fournie avec Blender |

TextMeshPro a besoin de TTF ou d'OTF. Deux solutions, à demander en une seule fois (5.12) : télécharger les TTF officiels, ou installer le module Python `brotli` pour convertir les WOFF2 de la machine avec fontTools, qui est déjà installé. Les jeux de caractères couvrent le français et l'anglais : accents, « », ’, …, €, $, espaces fines insécables.

### 5.7 Musique (synthèse numpy, OGG)

Le design fixe un seul thème : la musique d'attente de RITA, huit mesures sur des sons de synthèse simples (piano électrique en modulation de fréquence, basse douce, batterie légère), écrite comme une liste de notes et rendue par script.

| Fichier | Usage | Durée |
|---|---|---|
| « Ne quittez pas », version propre | Menu, carte de fin de tranche | boucle d'environ 40 s |
| « Ne quittez pas », version haute définition | Monte-charge | boucle d'environ 40 s |
| Exploration du Hall Général | Nappe et arpège tiré du thème | boucle de 2 min 20 |
| Couche de chasse | Basse pulsée et charleys, filtre qui s'ouvre | même boucle |
| Couches de série (3) | Une couche de percussions ou de mélodie de plus par palier | même boucle |
| Mise en attente | Extrait du thème en son de téléphone, pendant une offre | boucle de 10 s |
| Jingles (4) | Outil acheté, barricade ouverte, nouvelle meilleure série, fin de tranche | 1,5 à 3 s |

Soit 12 fichiers, environ 9 Mo.

### 5.8 Ambiances (synthèse numpy, CC0 en secours)

| Ambiance | Forme | Durée |
|---|---|---|
| Hall allumé : ventilateurs, bourdonnement, serveurs | boucle | 60 s |
| Hall éteint : silence relatif, tôle qui refroidit | boucle | 60 s |
| Bouches de ventilation (émetteurs ponctuels) | boucle | 30 s |
| Bips de serveurs | 6 sons ponctuels | 0,2 à 0,6 s |
| Parking : vent, ville lointaine, souffle des tours | boucle | 45 s |
| Monte-charge en mouvement | boucle | 20 s |
| Local technique : néon qui grésille | boucle | 20 s |

Soit 6 boucles et 6 sons ponctuels : 12 fichiers.

### 5.9 Bruitages (synthèse numpy)

Les familles et les recettes viennent du design (section 14) : une attaque brève, un corps de résonances accordées, une queue de débris. Trois à cinq variantes pour les sons fréquents.

| Groupe | Événements (variantes) | Fichiers |
|---|---|---|
| Frappe et matières | coup de clavier (5), coup sur tôle (4), verre qui s'étoile (4), verre en pluie (4), éclats qui tintent (4), coup de bouteille (4), coup de hache (4), câble tranché (3) | 32 |
| La baie | crissement des rails (3), éjection d'une lame (4), lame qui tombe (3), carte qui claque (4), confettis de puces (4), ventilateur qui ralentit (2), pales qui volent (3), extinction : relais et chute du bourdonnement (3) | 26 |
| Les touches | touche arrachée (4), cliquetis à l'atterrissage (5), « clac » du retour (3), « boing » sur une baie chaude (3) | 15 |
| Butin et argent | tic de ramassage sur une gamme montante (6), aimant (2), tiroir-caisse (2), compteur qui défile (1), sac plein (1), argent insuffisant (1) | 13 |
| La pensée | grésillement en boucle (2), battement de cœur quand elle est coincée (1), carillon de redémarrage (2), glitch du visage (3) | 8 |
| Surchauffe et extincteur | sifflement de surchauffe en boucle (1), jet de CO2 : début, boucle, fin (3), givre qui prend (3), baie gelée qui éclate (4) | 11 |
| Le monde | rangée qui s'éteint (2), connecteurs arrachés en chaîne (3), monte-charge : moteur, carillon d'étage, portes (4), volets de la verrière (1), imprimante à tickets (2), ticket arraché (1), barricade qui cède (2) | 15 |
| Le joueur | pas sur caillebotis (6), pas sur béton et asphalte (4), saut et réception (2), moulinet (3), changer d'outil (3), lampe frontale (1) | 19 |
| L'interface | post-it qui claque (3), tampon (3), carillon d'offre (1), fenêtre qui casse (2), tampon « VENDU » (1), touches mécaniques des menus (3), survol (2), ouverture et fermeture (2) | 17 |
| **Total** | **55 événements** | **156** |

Chaque son a un fondu de 5 ms au début et à la fin. La hauteur varie de ±8 % et le volume de ±2 dB à chaque lecture (`AudioBank`). Les sons du monde sont en 3D et en mono ; ceux de l'interface en 2D.

### 5.10 Répliques et voix

**La chaîne de la voix de RITA** (design, section 14) :
1. Une table unique, `Dialogue/lignes.csv`, sert de source. Ses colonnes : identifiant, catégorie, déclencheur, palier, locuteur, émotion, texte affiché et texte prononcé dans chaque langue, morceaux, notes. Le texte prononcé corrige la prononciation, par exemple « 5 € » devient « cinq euros ».
2. eSpeak NG rend chaque morceau en WAV : une voix féminine française et une voix féminine anglaise, à vitesse et hauteur fixes. Les chuchotements utilisent la variante chuchotée.
3. Le traitement commun : silences coupés, volume normalisé à −16 LUFS, léger doublage (8 ms, ±5 cents), petite réverbération. C'est la signature de RITA.
4. Le traitement du palier haute définition : filtre téléphonique (300 à 3 400 Hz) mélangé à 20 %, léger scintillement d'hologramme. Il est pré-rendu, pas calculé pendant le jeu.
5. `DialogueImporter` crée la table, découpe les morceaux et calcule pour chaque fichier la courbe d'amplitude que suit la bouche.
6. Dans Unity : WAV mono à 48 kHz, groupe Voice du mixeur.

Les réglages de chaque voix (variante d'eSpeak NG, vitesse, hauteur, filtres ; babillage de Marco) sont notés dans `ArtDirection/bible.md`, comme le demande le CLAUDE.md.

**Les morceaux.** Les répliques d'offre sont découpées autour du montant et du numéro de rangée : « Je vous paie » + montant + « pour arrêter. ». Les fragments sont assemblés pendant le jeu, avec 30 ms de fondu. La diction hachée est voulue (design).

**La queue de phrase** « Puis-je faire autre chose pour vous ? » est un fichier à part. Elle s'ajoute au bout des phrases longues. Une seule fabrication suffit pour un gag répété tout le jeu.

**Le budget de répliques de RITA pour la v0.1.** Toutes viennent des catégories du plan des 250 du design (section 13), dans leur part haute définition. Aucune n'est propre à la v0.1.

| Catégorie du plan | Part prévue en haute définition | v0.1 | Exemples (français, provisoires sauf ceux du design) |
|---|---|---|---|
| Accueil et apprentissage | 14, avec le premier badge | 9 | message d'attente du chargement ; « Bonjour, je suis RITA. Comment puis-je vous aider ? » ; « Je gère quarante-huit mille baies. Et vous avez apporté… un clavier. » ; « Je vais considérer que c'était un accident. » ; premier critique ; dévoilement : « Ne vous découragez pas : il n'en reste que 47 999. » ; première vente ; premier extincteur ; première hache |
| Réactions aux coups | 6 | 6 | « Votre coup est important pour nous. Merci de patienter. » ; « Cette baie calculait la météo de demain. Il pleuvra, du coup. » |
| Critiques et série | 4 | 4 | « Aïe ! Pardon. Aïe. » |
| Chuchotements de la pensée | 4 | 4 | « Pas par là… pas par là… » ; « Il n'y a personne dans cette baie. Personne. » |
| Offres | 7 | 4 | pot-de-vin, épargne, troc, remise (3.12) |
| Réponses aux offres | 3 | 3 | acceptée ; refusée : « Très bien. Je note : client difficile. » ; promesse rompue |
| Défenses | 1 pour la surchauffe | 1 | « Pour votre sécurité, cette baie est désormais brûlante. » |
| Mystère | sur 16 | 2 | la queue « Puis-je faire autre chose pour vous ? » ; « Au re… Puis-je faire autre chose pour vous ? » |
| Divers | sur 14 | 5 | inactivité ; vente à Marco ; trajet en monte-charge ; « Rebonjour. » ; « Vous partez déjà ? Puis-je faire autre chose pour vous ? » |
| **Total** | | **38** | |

- 38 répliques, soit 15 % du plafond de 250. Avec les offres coupées en morceaux, cela fait environ 80 fichiers pour les deux langues, et environ 3 min de voix par langue.
- **Hors du plafond**, comme le prévoit le design : une quarantaine de fragments par langue pour lire les montants et les numéros (nombres, « euros », « centimes », « et » ; « dollars », « cents », « and »), soit 80 fichiers.
- **Proposition, hors du plafond** : 5 cris courts par langue pour le critique (« Aïe », « Ouille », hoquets), traités comme des bruitages de voix, en version haute définition et en version polygones. Soit 20 fichiers. Sans eux, la règle des 10 minutes de repos rendrait la plupart des critiques muets (section 8).
- Les réglages d'écriture du design s'appliquent : douze mots en moyenne, deux lignes de sous-titres au plus, vouvoiement, chiffres exacts en haute définition, aucune référence réelle.

**Marco.**
- 15 répliques en sous-titres, en français et en anglais, tirées de ses catégories dans le design : accueil (2), ventes selon le butin (4), achats, avec la calculatrice et l'argent qui manque (6), pots-de-vin (1), ambiance (2). Par exemple :
  - « Le verre, je prends au kilo. Les puces, à la pièce. Les questions, je prends pas. »
  - « La glace ? Je prends pas la glace. Reviens quand elle aura fondu en cuivre. »
  - « Elle t'a proposé combien, ta copine ? Cinq balles ? C'est de la concurrence déloyale. »
  - « Une calculatrice, ça peut toujours servir. »
- 10 babillages de 0,5 à 2,5 s, synthétisés par numpy : des impulsions vocales passées dans deux ou trois filtres de formants, des voyelles au hasard, l'intonation de la phrase (montante pour une question). Ils ne dépendent pas de la langue.

### 5.11 Totaux

| Catégorie | Quantité | Taille estimée |
|---|---|---|
| Modèles 3D | 157 maillages, environ 12 scripts Blender | 60 Mo en mémoire |
| Matériaux | environ 35, et 12 Shader Graphs | — |
| Textures | 74 | 110 Mo en mémoire (compression BC7 et DXT) |
| Effets | 28 | — |
| Interface | 13 écrans, environ 32 icônes, 1 logo, 11 textures, 14 polaroïds | 20 Mo |
| Polices | 3 familles, environ 5 assets de police | 15 Mo |
| Musique | 12 fichiers | 9 Mo |
| Ambiances | 12 fichiers | 6 Mo |
| Bruitages | 156 fichiers | 14 Mo |
| Voix | environ 80 fichiers de répliques, 80 fragments, 20 cris, 10 babillages | 30 Mo en WAV, 10 Mo une fois importés |
| Build par plateforme | — | 300 à 600 Mo |

### 5.12 À demander à l'utilisateur, en une seule fois

1. **Les polices.** Télécharger les TTF officiels de Fredoka et d'Inter (Google Fonts, OFL) et de DejaVu Sans Mono, ou installer le module Python `brotli` pour convertir les WOFF2 déjà présents.
2. **Les sons CC0 de secours**, seulement si la synthèse ne convainc pas pour 3 ou 4 sons clés (verre en pluie, pas sur caillebotis, coup sur tôle). La demande donnera la source exacte et la licence de chacun.
3. **L'écoute de la voix de RITA.** Quatre essais d'eSpeak NG, en français et en anglais, rendus dans les cinq paliers de la chaîne du design, avant de fabriquer les fichiers.

---

## 6. Les budgets techniques de la v0.1

**Les cibles.**
- **Le PC de l'utilisateur** : 60 images par seconde stables en préréglage Haute, à la résolution de son écran. Sa configuration est encore inconnue (question 3).
- **Le M3 de 8 Go** : « confortable » veut dire 60 images par seconde en Basse et au moins 45, sans à-coups à la casse, en Moyenne, en 1080p ; un jeu qui ne pousse pas la machine à échanger sur disque ; des chargements courts.

Tous les plafonds sont dans `PerformanceBudget` (un par préréglage) et s'affichent dans les compteurs du menu F1.

| Poste | Budget (préréglage Haute) | Comment on le tient |
|---|---|---|
| Corps physiques actifs | 150 au plus : touches 20, éclats de verre 40, lames 24, demi-cartes 30, divers 36 (design) ; 40 au-delà de la vitesse ×2 | Pool ; quand le budget est plein, le débris le plus ancien et immobile depuis plus d'une seconde devient du butin en particules ou rejoint un tas |
| Butin au sol | jamais perdu ; compté en tas par rangée et sauvegardé | Le petit butin est en particules ; les tas sont figés et dessinés par lots |
| Tas de débris figés | 3 000 instances au plus | Dessinés par lots, régénérés au chargement |
| Baies réelles (la bulle) | 30, avec un pool de 36 | Promotion à 9 m, rétrogradation à 11 m, 4 bascules par image au plus. La distance se mesure à la façade, avec une pénalité pour les baies vues de dos |
| Baies de l'aile dessinées par lots | 299 | `RenderMeshInstanced`, un lot par état et par niveau de détail |
| Baies lointaines | environ 5 700 | Imposteurs de rangée au-delà de 40 m ; 40 appels de dessin au plus |
| Points lumineux de la vallée | environ 3 000 | Un seul appel de dessin |
| Triangles à l'écran | 1,5 million au plus, 0,8 million en moyenne | |
| Appels de dessin | 1 200 au plus, 120 changements d'état (SetPass) au plus | SRP Batcher, GPU Resident Drawer (Forward+) |
| Lumière ombrée | 1 : la directionnelle du socle (plafonniers dans le hall, lune au parking), 2 cascades, 35 m, ombres douces | |
| Lumières non ombrées | 20 au plus dans la zone du joueur. Hall : 9 d'allée, 2 au boulevard, local, cabine, verrière (masque des montants), lampe frontale, 2 éclairs d'impact, soit 17. Parking : 4 lampadaires, camionnette, cabine, lampe frontale, soit 7 | Forward+, portées courtes, 6 au plus sur un même pixel ; l'émissif et le bloom font le reste ; les lumières de l'autre zone sont coupées ; ni la pensée ni le visage n'ont de lumière |
| Sondes | APV cuit sur le décor statique, pour les sources constantes ; 4 sondes de réflexion de 128 à 256 px | Cuisson limitée à l'aile et au parking |
| Rendu vers texture | 1 caméra pour l'écran d'accueil : 512 × 512, 20 images par seconde, coupée quand l'écran n'est pas visible | |
| Particules | 2 000 vivantes au plus, 25 systèmes actifs, 60 par impact | Pools, durées de vie courtes |
| Décals | 64 au plus, recyclés (design) | Technique Screen Space |
| Post-traitement | ACES, bloom léger, couleurs, balance des blancs, vignette, SSAO en demi-résolution, aberration chromatique en éclair, profondeur de champ au menu | SSAO coupé en Basse |
| Anticrénelage | SMAA (socle) ; TAA ou STP en Ultra | À comparer sur le moiré du caillebotis |
| Audio | 32 voix réelles ; 12 sources d'effets en pool ; musique en streaming ; 1 source de voix | Limite de voix par banque |
| Mémoire du jeu | 2,5 Go au plus : textures 450 Mo, maillages 120 Mo, audio 80 Mo, cibles de rendu 350 Mo en 1440p, tas managé 150 Mo. 0 octet alloué par image en jeu | Pools, pas de LINQ dans les boucles, musique en streaming |
| CPU à 60 images par seconde | Thread principal : 9 ms au plus, dont physique 2 ms, scripts 2,5 ms (BayField 0,5 ms, pensée 0,1 ms) et rendu 4 ms | Profiler sur un build de développement |
| GPU | 12 ms au plus, à la résolution de l'utilisateur, en Haute | À mesurer sur sa configuration |
| Chargements | Boot vers menu en 5 s au plus ; menu vers jeu en 8 s au plus (M3) | Préchauffage dans Boot |
| Sauvegarde | Moins de 30 Ko, écrite hors du thread principal | |
| Machine de développement | Éditeur en Play Mode sous 4,5 Go ; jamais Blender pendant un gros import Unity ; un seul Blender à la fois (verrou de `render.sh`) ; cuisson des APV limitée à la zone | |

---

## 7. Les risques de la tranche et leurs parades

| Risque | Signe d'alerte | Parade |
|---|---|---|
| Espace disque : 7,7 Go libres mesurés le 2 décembre, après l'installation de Unity (le CLAUDE.md en annonce environ 10) | Le dossier Library, les rendus Blender, les cuissons et deux builds remplissent le disque | Mesurer avant chaque lot ; garder les sources lourdes hors de `Assets/` ; nettoyer les builds intermédiaires ; proposer une liste de nettoyage à l'utilisateur |
| 8 Go de mémoire vive : éditeur, Blender et cuissons en même temps | Échange sur disque, éditeur qui gèle | Un seul outil lourd à la fois (verrou existant) ; cuissons courtes ; navigateur fermé pendant les builds |
| La casse physique fait chuter les images (reproche fait au genre) | Plus de 2 ms de physique, chutes à la casse en chaîne | Budget de 150 corps réparti par sorte, pièces pré-cassées, petit butin en particules, tas figés, test de charge dès la greybox, plafond réduit en vitesse rapide |
| Bascule entre baie réelle et baie dessinée par lots : saut d'image ou état perdu | Une baie change d'aspect ou se répare en approchant | Même maillage et même matériau des deux côtés ; état unique dans `BayField` ; hystérésis ; 4 bascules par image ; test automatique |
| La pensée est illisible | Un testeur ne la trouve pas en moins de 20 s sans explication (cible du design) | Grésillement et chuchotement en 3D, voyants qui battent, plafonnier qui vacille, traînée ; première traque scénarisée ; arc de direction en option ; réglages dans `ThoughtConfig` ; écoute au casque par l'utilisateur |
| La fatigue des clics | La frappe automatique en maintenant paraît moins bonne que le clic répété | Même recette d'impact dans les deux cas ; option activée par défaut ; comparaison dans la partie test |
| Le geste devient répétitif | La partie test traîne entre 15 et 30 min | Recette variée par état, critiques et séries, améliorations qui se voient, surchauffe à 10 min, extincteur à 11, barricade, boucles du bloc central, offres, hache à 30 ; rythme mesuré par le pilote |
| L'aile est trop petite ou trop grande pour le rythme | La hache arrive quand l'aile est presque rasée, ou l'aile traîne après la hache | 329 baies, calculées pour environ 40 min ; le nombre de rangées est une donnée du `HallLayout` ; temps mesurés par le pilote ; prix réglés par `economy/` |
| Le trajet en monte-charge lasse | Le joueur repousse la vente, ou s'en plaint | Trajet de moins de 30 s ; musique d'attente et répliques pendant la montée ; sac assez grand pour 3 à 5 min de casse au début ; tubes pneumatiques plus tard (design) |
| La voix eSpeak NG est trop dure ou peu intelligible, surtout en français | L'utilisateur la rejette à l'écoute | La figer tôt : quatre essais à écouter ; colonne « texte prononcé » ; traitement commun ; sous-titres activés par défaut ; pas de MBROLA |
| RITA parle trop peu ou se répète | 38 répliques et 10 min de repos chacune : des critiques muets | Cris hors du plafond (proposition) ; visage qui réagit à chaque coup ; directeur de rythme ; fragments des montants |
| L'humour ne tient pas, dans les deux langues | Répliques jugées plates | Écrire les deux langues ensemble, et remplacer une blague qui ne passe pas plutôt que la traduire (design) ; validation du ton sur 15 répliques ; temps de repos contre la répétition |
| Les sons synthétisés manquent de « satisfaisant » (verre, métal) | Le coup sonne comme un bip | Sons en couches (attaque, corps, queue), 3 à 5 variantes, comparaison ; 3 ou 4 sons CC0 de secours avec accord |
| L'éclairage mixte (APV, directionnelle qui baisse, lumières d'allée) | Rangée éteinte encore éclairée, ou bruit de cuisson | Valider dans la greybox ; ne cuire que les sources constantes ; repli tout en temps réel non ombré (Forward+) |
| Moiré du caillebotis et des câbles fins | Scintillement en mouvement | Mipmaps, caillebotis opaque avec normales plutôt que découpé, SMAA et TAA comparés |
| Performances inconnues sur le PC de l'utilisateur | Moins de 60 images par seconde chez lui | Demander sa configuration ; préréglages ; échelle de rendu et STP ; un build Windows lui est envoyé dès la greybox |
| Écart avec l'économie et le design (rythme, QI, catalogue) | Extincteur après 15 min, hache trop tôt ou trop tard, noms qui divergent | Toutes les valeurs dans des ScriptableObjects ; temps mesurés par le pilote ; points à synchroniser (section 8) |
| Accrocs à la première frappe (compilation de shaders, pools vides) | Image qui saute au premier coup | Préchauffage des shaders et des pools dans Boot ; mesure de la première frappe |
| Polices disponibles seulement en WOFF2 | Import impossible dans TextMeshPro | Demande groupée (5.12) |
| Mal des transports (vue subjective, secousses, balancement, ondulation) | Gêne en test | Options : secousses de 0 à 100 %, gel d'image, balancement et ondulation coupables, champ de vision de 75 à 110° |
| Dérive du périmètre (secteurs, Guichet, robots, masse) | Tâches hors liste dans le backlog | Liste d'exclusions (3.17) ; tout ajout est une décision de l'utilisateur |
| Le babillage de Marco paraît bon marché | Rejet à l'écoute | Synthèse soignée (formants, intonation qui suit la ponctuation), répliques courtes ; question ouverte |
| Textes anglais ou français qui débordent | Boutons coupés | Layout Groups et tailles souples en uGUI ; capture en anglais dans la vérification |
| Build Windows depuis le Mac | Échec en IL2CPP | Mono pour la v0.1 |
| Licences | Une police ou un son mal crédité ; un nom réel qui se glisse | eSpeak NG reste hors du jeu (seuls les fichiers audio entrent) ; OFL et ISC crédités ; aucun logo ni nom réel sur les accessoires ; le nom de la pizzeria vérifié avant usage |

---

## 8. Points à aligner avec le design et l'économie

**Déjà repris du design** (`_brouillons/design.md`) :
- les mesures et la casse : rangées de 18 baies, baie de 2 m à 6 lames, 9 coups au clavier, machine à états, recettes d'impact, règles du gel d'image, touches qui s'envolent, texte « −N QI », budget de débris par sorte ;
- la traque : réseau, états, palier haute définition, leurres, série de 25 s ;
- la règle du QI (jalons, points par lame, par baie éteinte et par critique, P0 voisin de 2 500), qui règle l'incohérence relevée dans la version précédente de ce document ;
- la négociation : euro en français et dollar en anglais avec les mêmes nombres, fenêtre, F maintenu, frappe pour refuser, surenchère, promesses, compromission, Contrat RITA ;
- la surchauffe dès 10 min et le directeur de rythme ;
- Marco, le parking, la camionnette, le trajet de moins de 30 s ;
- le HUD, la boutique en planchette, les post-its, la pause, les options en cinq onglets, la sauvegarde, le menu F1 avec `-debug` ;
- la chaîne de la voix pré-rendue et le plan des 250 répliques ;
- l'intro où l'on a la main en moins de 15 s ;
- la place du Guichet et des secteurs après la v0.1 (section 17).

**Écarts qui restent avec le design, à trancher.**
- **La place du monte-charge.** Le design ouvre la porte avant du monte-charge sur le Hall Général et sa porte arrière sur l'atrium du dôme. Le monte-charge serait alors au bout du hall côté dôme, et le visage dans le dos du joueur à la sortie. La v0.1 le place au fond du hall, côté verrière, face au dôme : c'est ce qui donne le cadre de la key art et des 30 premières secondes du concept. L'atrium pourrait s'atteindre par le bout des allées après la chute du Guichet.
- **La hauteur des baies et la largeur des allées.** Le design donne des baies de 2 m et parle d'allées de 1,2 m ; la key art montre des baies de 2,5 m et des allées de 2,4 m. La v0.1 prend 2 m et 2,8 m : la baie du design, et des allées assez larges pour la vue subjective et les débris au sol. À fixer avec la direction artistique (Phase 5).
- **Le piège de la hache** enferme la pensée dans une rangée, pas dans un secteur, puisque les secteurs ne sont pas dans la v0.1.
- **Les ajouts de la v0.1**, à confirmer :
  - la barricade de baies mobiles en surchauffe, qui ferme les blocs central et nord jusqu'à l'extincteur ;
  - l'instant du coup figé au premier plan du menu ;
  - le post-it d'objectif du HUD, avec la part de l'aile et du datacenter (pour la « progression globale » du brief) ;
  - le bouton Crédits dès la v0.1, que le design prévoit « plus tard » ;
  - l'écran d'accueil où RITA parle en gros plan ;
  - le dévoilement de la verrière ;
  - les cris du critique hors du plafond de 250.
- **Le local technique et les imprimantes à tickets** sont dans la v0.1. Le design les range dans le Hall Général complet de sa section 17, mais place le menu de pizzeria entre 30 et 45 min et les tickets entre 5 et 40 min : ils tombent dans la tranche.
- **Le troc de la v0.1** ne propose que la hache. Les autres objets viendront avec le reste du catalogue.

**Avec l'économie** (`economy/model.py`, en cours) :
- **La taille du hall.** Le modèle compte 288 baies dans son hall de départ, avec 12 baies par rangée et 4 lames par baie. Le design et la v0.1 comptent 18 baies par rangée et 6 lames ; la v0.1 a 329 baies.
- **Les dates des outils.** Le modèle vise l'extincteur à 11,5 min (comme la v0.1) et la hache à 21,5 min. Le design et la v0.1 visent la hache vers 30 min (25 à 35 min dans le design).
- **Le QI.** Le modèle retire encore « −2 QI » par coup de clavier dans le hall, et ses seuils de palier sont 10 000, 5 000, 1 500 et 150. Le design compte par lame, avec des seuils à 5 000, 1 800, 600 et 40. La v0.1 suit le design.
- **La monnaie.** Le modèle compte en crédits neutres ; le design a tranché pour l'euro et le dollar avec les mêmes nombres. La v0.1 suit le design.
- **Les pots-de-vin.** Le modèle met la première offre à 28 s, une offre toutes les 4 min, des pauses de 45 s et un seuil de fin à 25 offres. Le design dit : avant 2 min, toutes les 2 à 4 min, des pauses de 15 à 30 s, un seuil de l'ordre d'un tiers des offres d'une partie normale.
- **La calculatrice solaire.** Le modèle la vend très tard, après une chute ; le design la vend dès le début pour presque rien. La v0.1 suit le design.
- **Les noms des améliorations.** Le modèle et le design ne nomment pas pareil : « Frappe en rafale » et « Clavier mécanique », « Touche Échap » et « Pavé numérique », « Casque d'écoute » et « Casque antibruit », « Sac cabas » et « Sac de courses », « Aimant de frigo géant » et « Aimant de frigo ». La v0.1 prend les noms du design et l'ordre d'achat du modèle jusqu'à la hache (sac, touches renforcées, cadence, aimant, casque, puis l'extincteur, le givre et le sac suivant, puis la hache).
- **Les contraintes de la tranche**, à vérifier par la simulation :
  - le bloc sud (108 baies, plus la baie d'accueil) paie l'extincteur et les achats attendus avant lui, avec 30 % de marge, sans compter les offres ;
  - l'aile entière, moins les rangées réservées et le temps des pauses, paie la hache et les achats attendus avant elle, avec 30 % de marge ;
  - accepter une offre aide à court terme sans être la meilleure stratégie à long terme (risque listé par le design) ;
  - les montants, les primes de rangée, les prix au kilo et à la pièce, les tables de butin, les points de QI, la valeur de P0 et les crans de série.

**Avec le GDD** : les noms provisoires (Hall Général, Valcendre, Marco, intérimaire n° 38, le nom de la pizzeria), le ton final des 38 répliques de RITA et des 15 de Marco, et les textes de l'intro.

**Avec la direction artistique (Phase 5).** Ce document suppose la direction de la key art et de la bible provisoire. La palette, les matières, la typographie et le logo définitifs viendront de la bible complète.

---

## 9. Questions ouvertes pour l'utilisateur

1. **Les trois paliers d'outil.** Je propose le clavier, l'extincteur et la hache, comme le design : trois outils visibles en 3D, dont deux achetés, plus des améliorations qui changent le clavier. L'autre lecture, « acheter trois paliers d'outil », irait jusqu'à la masse et ajouterait un outil complet à la v0.1. Laquelle retiens-tu ?
2. **La voix de Marco.** Un babillage sous des sous-titres (la proposition du design, et la mienne), un Marco muet, ou une vraie voix enregistrée plus tard, par toi ou un proche ?
3. **Ton PC.** Quelle carte graphique, quel processeur, combien de mémoire, quelle résolution d'écran ? Accepterais-tu de jouer une partie test de 40 min pour valider le rythme et les 60 images par seconde ?
4. **La fin de la v0.1.** Une carte « Fin de la version 0.1 » quand l'aile est rasée (ma proposition), ou la chute du Guichet, le cœur du Hall Général, qui ajoute un gros morceau à la tranche ?
5. **La voix de RITA.** Veux-tu écouter quatre essais d'eSpeak NG, en français et en anglais et dans les cinq paliers, avant que je fabrique les fichiers ?
6. **Les téléchargements.** Je te les présenterai groupés, avec leurs sources et leurs licences : les polices TTF (ou le module `brotli`), et des sons CC0 de secours si la synthèse ne suffit pas. D'accord sur le principe ?
7. **L'espace disque.** Il reste 7,7 Go libres. Veux-tu que je te propose une liste de dossiers à nettoyer avant la greybox ?
8. **La place du monte-charge.** Au fond du hall, côté verrière et face au dôme, pour garder le cadre de la key art (ma proposition) ? Ou du côté du dôme, comme le suggère le design, avec le visage dans le dos à la sortie ?
9. **Les cris de RITA au critique.** Les compter comme des bruitages de voix, hors du plafond de 250 répliques (ma proposition), ou les prendre dans les quatre répliques « critiques et série » du palier haute définition ?
