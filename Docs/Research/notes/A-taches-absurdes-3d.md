# Couloir A : jeux de « tâche absurde » physiques et en 3D

> Notes de recherche du 30 novembre 2026. Outils utilisés : WebSearch et WebFetch uniquement, aucun navigateur.
>
> **Périmètre.** Le versant physique et 3D de la tendance : une corvée démesurée, le plus souvent à la première personne, avec une boucle « agir → collecter → vendre ou convertir → améliorer → agir plus fort », et souvent un mystère ou une fin. Le point de départ est *A Game About Digging A Hole* (2025) et la vague des « A Game About … ». J'y ajoute la lignée des « corvées satisfaisantes » : PowerWash, nettoyage, tonte, déneigement, coupe de bois, poussée de rocher.
>
> **Hors périmètre.** Les jeux incrémentaux, idle et clicker sont traités par le couloir B. Les toutes dernières sorties de 2026, la viralité et l'analyse de l'industrie relèvent du couloir C. Les titres de 2026 qui apparaissent ici servent seulement de points de comparaison.

---

## 0. Ce qu'il faut retenir

1. **La référence est un jeu de deux heures.** *A Game About Digging A Hole* (DoubleBee, sorti le 7 février 2025 à 4,99 $) a été bâti en environ 14 jours sur un système retiré d'un autre projet. Ses chiffres :
   - ventes : 220 000 en 5 jours, plus de 250 000 en une semaine, et plus d'un million annoncé le 1er août 2025 (la version mobile, sortie la veille, y contribue) ;
   - avis : environ 20 300 sur Steam, à 89 % positifs ;
   - affluence : 6 394 joueurs simultanés au pic (SteamCharts) ;
   - durée : 2 h pour finir l'histoire principale selon HowLongToBeat (HLTB, la référence communautaire des durées de jeu).

   Six mois après la sortie, il garde environ 4 % de la fréquentation moyenne de son mois de lancement.
2. **La viralité a été préparée avant la sortie.** Environ 21,7 millions de vues sur TikTok, YouTube Shorts et Instagram Reels avant le lancement (chiffres de l'éditeur), et 140 000 wishlists en 8 semaines.
3. **La lignée « corvée satisfaisante » vend davantage et garde ses joueurs bien plus longtemps.**
   - *Crime Scene Cleaner* : plus de 500 000 ventes en moins de 4 mois, 98 % positifs sur environ 34 900 avis.
   - *House Flipper 2* : 1 million d'exemplaires vendus sur Steam.
   - *PowerWash Simulator* : 17 millions de joueurs toutes plateformes, Game Pass compris.
   - *Cash Cleaner Simulator* : 100 000 ventes en une semaine avec seulement 42 000 wishlists.

   Leur durée HLTB va de 12 à 40 h. Ils conservent 13 à 23 % de leur fréquentation à six mois.
4. **Les imitateurs directs échouent presque tous.** Les clones de creusage, de coupe ou de tonte récoltent 5 à 19 avis et environ 250 ventes estimées. Selon GameDiscoverCo, sur 38 jeux « Simulator » sortis en août 2025, un seul a dépassé 70 000 $ de recettes brutes.

   La seule variante qui a percé est le jeu en coopération. *Keep Digging* a même dépassé le pic d'affluence de l'original (8 348 joueurs simultanés). Mais il plafonne à 79 % d'avis positifs et perd ses joueurs aussi vite.
5. **Les plaintes reviennent d'un jeu à l'autre.**
   - Jeux à 5 $ : trop courts, fin décevante.
   - Simulations : corvée jamais automatisée, argent qui ne sert plus à rien en fin de partie.
   - Technique : objets physiques qui font chuter les images par seconde.
   - Coopération mal intégrée, suites trop semblables au premier épisode.
   - Monétisation : succès réservés aux DLC payants.
   - Signal faible : accusations d'art généré par IA.

---

## 1. Méthode et fiabilité des chiffres

| Donnée | Source retenue | Limites |
|---|---|---|
| Nombre d'avis Steam (toutes langues) et % positifs | Raijin (raijin.gg), données du 30/11/2026 tirées des API Steam, recoupées avec le compteur anglais de la page Steam | Via WebFetch, la page Steam n'affiche que le nombre d'avis en anglais. Raijin arrondit parfois autrement (89 % au lieu de 90 %). |
| Pic de joueurs simultanés (CCU) | SteamCharts (historique complet) | SteamDB refuse les accès automatisés (erreur 403). SteamCharts relève les compteurs moins souvent, donc ses pics sont un peu plus bas. Exemple pour *A Game About Digging A Hole* : 6 394 sur SteamCharts, « près de 7 500 » selon GamePressure, probablement d'après SteamDB. L'historique des pics de Raijin est tronqué : il n'est utilisé que pour les jeux de 2026. |
| Ventes | D'abord les déclarations officielles (développeur, éditeur, PDG). Ensuite les **estimations** Raijin, qui se déclarent elles-mêmes de « confiance moyenne ». | Raijin semble prudent, voire trop bas : 527 000 exemplaires estimés pour *House Flipper 2*, contre 1 million annoncé officiellement sur Steam dès février 2026. SteamSpy est cassé pour les sorties de 2025 et après (0 avis et « 0 à 20 000 propriétaires » pour *PowerWash Simulator 2*) ; ses fourchettes de propriétaires ne servent que pour les jeux plus anciens. |
| Durée de jeu | HLTB, lu sur le site Deku Deals qui en reprend les chiffres (howlongtobeat.com bloque WebFetch). Temps médian SteamSpy, à titre indicatif. | La méthode de SteamSpy est opaque : à lire comme un ordre de grandeur. |
| Rétention à 6 mois | **Calcul maison** : moyenne mensuelle SteamCharts du 6e mois après la sortie, divisée par la moyenne du mois de sortie | Le mois de sortie est incomplet. Soldes, week-ends gratuits et Game Pass faussent les comparaisons. |
| Critiques des joueurs | Avis négatifs Steam en anglais, triés par « les plus utiles » (10 par jeu). En plus, le tri « les plus récents » pour *A Game About Digging A Hole* et *Crime Scene Cleaner*, les titres des fils de discussion, et la presse. | Les échantillons sont petits : ils dégagent des tendances, pas des proportions représentatives. Le nombre d'heures indiqué est celui des auteurs d'avis négatifs. |

Abréviations utilisées dans la suite :

- **CCU** : nombre de joueurs connectés en même temps.
- **HLTB** : HowLongToBeat. Les trois durées données sont, dans l'ordre, l'histoire principale, l'histoire plus les extras, et le 100 %.
- **AA** : accès anticipé (Early Access).
- **NG+** : « nouvelle partie + », une nouvelle partie qui conserve une partie de la progression.
- **GDCo** : GameDiscoverCo, une lettre d'analyse du marché Steam.
- **GWO** : Game World Observer, un site d'actualité économique du jeu vidéo.
- **AGADAH** : *A Game About Digging A Hole*, le jeu de référence.

---

## 2. Tableau de synthèse

| Jeu | Sortie | Prix de base | Avis (toutes langues) | % positifs | Pic CCU (SteamCharts) | Ventes officielles | Ventes estimées (Raijin) | HLTB (histoire / 100 %) |
|---|---|---|---|---|---|---|---|---|
| A Game About Digging A Hole | 07/02/2025 | 4,99 $ | 20 331 | 89 % | 6 394 (février 2025) | Plus d'1 M au 01/08/2025, mobile probablement inclus | 434 000 | 2 h / 4,5 h |
| Keep Digging | 11/09/2025 | 6,99 $ | 3 302 | 79 % | 8 348 (septembre 2025) | Aucune | 68 000 | Environ 2 à 3 h (sources faibles) |
| A Game About Chopping Trees | 15/07/2026 | 7,99 $ | 1 287 | 85 % | 1 153 (chiffre Raijin) | Aucune | 33 000 | Environ 2,5 à 3,5 h (Vaporlens) |
| Cash Cleaner Simulator | 08/05/2025 | 19,99 $ | 8 140 | 92 % | 10 747 (mai 2025) | Plus de 100 000 en 1 semaine | 170 000 | 12 h / 25,5 h |
| Crime Scene Cleaner | 14/08/2024 | 29,99 $ | 34 861 | 98 % | 13 490 (août 2024) | Plus de 500 000 au 03/12/2024 | 750 000 | 12,5 h / 18,5 h |
| PowerWash Simulator 2 | 23/10/2025 | 24,99 $ | 12 100 | 91 % | 20 859 (octobre 2025) | Plus d'1 M de joueurs la 1re semaine, toutes plateformes, Game Pass inclus | 399 000 | 35,5 h / 42 h |
| PowerWash Simulator (lignée) | AA le 19/05/2021, version finale le 14/07/2022 | 24,99 $ | 58 945 | 96 % | 14 178 (octobre 2024) | 17 M de joueurs en mars 2025, toutes plateformes, Game Pass inclus | 1,17 M | 40 h / 66,5 h |
| House Flipper 2 | 14/12/2023 | 39,99 $ | 20 345 | 87 % | 21 829 (mai 2025, week-end gratuit) | 1 M sur Steam au 13/02/2026 | 527 000 | 14,5 h / 40,5 h |
| MineMogul (accès anticipé) | 04/12/2025 | 14,99 $ | 4 549 | 96 % | 3 594 (février 2026) | Aucune | 143 000 | Non disponible |
| A Difficult Game About Climbing (jeu voisin) | 06/03/2024 | 9,99 $ | 5 734 | 87 % | 1 578 (mars 2024) | Aucune | 157 000 | Environ 7 h (chiffre HLTB relayé par IsThereAnyDeal) |

**Rétention approximative à 6 mois** (calcul maison sur les moyennes SteamCharts) :

| Jeu | Rétention |
|---|---|
| A Game About Digging A Hole | 4 % |
| Keep Digging | 4 % |
| Cash Cleaner Simulator | 13 % |
| PowerWash Simulator 2 | 17 % |
| Crime Scene Cleaner | 23 % |
| MineMogul | 25 % |
| House Flipper 2 (calculé sur les pics) | Environ 20 % |
| A Difficult Game About Climbing (calculé sur les pics) | Environ 3 % |

**Temps de jeu médian selon SteamSpy** (indicatif) :

| Jeu | Temps médian |
|---|---|
| A Game About Digging A Hole | 2 h 38 |
| Keep Digging | 2 h 39 |
| House Flipper 2 | 9 h 40 |
| Crime Scene Cleaner | 12 h 55 |
| MineMogul | 20 h 08 |
| PowerWash Simulator | 22 h 38 |
| Cash Cleaner Simulator | 22 h 57 |
| PowerWash Simulator 2 | 26 h 31 |

---

## 3. Fiches détaillées

### 3.1 A Game About Digging A Hole™ (la référence)

**Le pitch.** On vient d'acheter une maison dont le jardin cacherait un trésor. On creuse, toujours plus profond.

**Développeur et éditeur.**
- Développeur : DoubleBee, anciennement Cyberwave. Le jeu est l'œuvre de « Ben », artiste qui travaille aussi sur *Solarpunk* (850 000 wishlists selon GamesMarket).
- Éditeurs : rokaplay (sous les noms Bou·tique et label « select ») et Drillhounds.
- Mobile : coédité avec Headup.

**Sortie et prix.**
- PC le 7 février 2025, iOS et Android le 31 juillet 2025, Switch, PS5 et Xbox le 9 décembre 2025 (Deku Deals).
- 4,99 $, 4,99 € ou 3,99 £.
- Un seul DLC : le roman officiel, *A Tale About Digging a Hole* (4,99 €).

**Origine.** Le jeu réutilise un système retiré d'un autre projet en cours.
- Le cœur du jeu a été terminé en 14 jours (Automaton).
- PCGamesN parle de « deux semaines de vacances ».
- GamesMarket parle de 3 à 4 semaines.

**La boucle.**
1. Creuser, par clics puis en maintenant le bouton une fois l'amélioration achetée.
2. Ramasser minerais et objets.
3. Remonter en jetpack.
4. Vendre au garage, qui sert aussi de point de sauvegarde.
5. Acheter des améliorations.
6. Creuser plus profond et plus vite.

Une batterie alimente à la fois la pelle et le jetpack. La recharger coûte de l'or, et tomber en panne fait perdre la cargaison (TheXboxHub).

**La progression.**
- Quatre axes d'amélioration :
  - la pelle, dont le rayon s'élargit avant qu'elle ne devienne une foreuse ;
  - la batterie ;
  - l'inventaire ;
  - le jetpack.
- Des achats ponctuels : projecteurs, et dynamite pour la roche dure et le magma.
- Les minerais, du moins au plus précieux : cuivre, argent, or, platine, diamant.
- Le monde change à vue d'œil : le jardin devient un puits, puis on traverse de vieilles galeries et des cavités, jusqu'au magma.

Le mystère :
- on trouve des sacs d'argent et des clés de coffre dans d'anciennes mines ;
- le « trésor ultime » est vide ;
- des taupes géantes rôdent ;
- un camionneur arborant un logo de taupe tient le compte de ses « victimes ».

La fin bascule en course-poursuite où l'on ne creuse plus (GamePressure et avis Steam). Un mode « nouvelle partie + » se débloque ensuite.

Durée HLTB : 2 h pour l'histoire, 3 h avec les extras, 4,5 h pour le 100 %.

**Ce qui se partage en vidéo.**
- *L'accroche des trois premières secondes (analyse)* :
  - le titre suffit à lui seul ;
  - puis un coup de pelle qui arrache un bloc de terre en voxels ;
  - puis une plongée dans un trou déjà vertigineux.
- *Les moments partagés* :
  - la percée dans une cavité cachée (« tout peut arriver », écrit TheXboxHub) ;
  - la taupe géante ;
  - la fin ;
  - la théorie d'une « fin secrète » par le téléporteur, que GamePressure dément.
- *Les preuves chiffrées* :
  - avant la sortie : environ 5 millions de vues sur TikTok, 2,2 millions sur YouTube Shorts et 14,5 millions sur Instagram Reels (communiqué de l'éditeur ; GamesMarket parle de « près de 17 millions » sur Instagram) ;
  - 140 000 wishlists dans les 8 semaines précédant la sortie ;
  - 4e des tendances Steam au lancement (Game*Spark) ;
  - mis en avant sur la page d'accueil de Steam (communiqué).

**Ventes et avis.**
- Ventes officielles :
  - 220 000 en 5 jours (GamesMarket) ;
  - plus de 250 000 en une semaine (communiqué de l'éditeur) ;
  - plus d'un million annoncé le 1er août 2025 par rokaplay et Drillhounds (Automaton, confirmé par PCGamesN le 3 août). Automaton attribue une partie de ce chiffre à la version mobile, donc il couvre probablement plusieurs plateformes.
- Estimations :
  - 434 000 exemplaires sur Steam et 1,73 M$ de recettes brutes (Raijin, confiance moyenne) ;
  - SteamSpy : entre 1 et 2 millions de propriétaires.
- Avis :
  - 20 331 avis à 89 % positifs (Raijin) ;
  - 90 % sur 11 575 avis en anglais (Steam) ;
  - avis récents : 65 % positifs sur les 97 des 30 derniers jours.
- Affluence :
  - pic de 6 394 joueurs simultanés (SteamCharts, février 2025) ;
  - moyenne mensuelle : 3 333 en février 2025, 1 170 en mars, 449 en avril, puis 67 sur les 30 derniers jours.

**Ce que les joueurs critiquent et ce qui lasse.**
- Avis négatifs les plus utiles, sur un échantillon de 10 (leurs auteurs ont joué 1,9 h en médiane) :

  | Reproche | Avis sur 10 |
  |---|---|
  | Trop court | 9 |
  | Fin abrupte ou décevante | 8 |
  | Améliorations trop limitées | 7 |
  | Déçu, attendait un simulateur sans fin | 3 |
  | Trop cher pour le contenu | 3 |

- Avis négatifs les plus récents, sur un échantillon de 10 (1,95 h de jeu en médiane) :

  | Reproche | Avis sur 10 |
  |---|---|
  | Trop court | 5 |
  | Fin décevante | 5 |
  | Contenu limité | 4 |
  | Trop cher pour le contenu | 3 |

  D'autres reproches reviennent dans ces avis :
  - « la bande-annonce montrait déjà tout » ;
  - cliquer sur chaque tas de terre est fastidieux tant qu'on n'a pas l'amélioration « maintenir pour creuser » ;
  - les succès ne se débloquent que sur une deuxième partie, avec une seule sauvegarde.
- Forum : en dehors des fils épinglés, le plus actif est « why people hate so much the ending? » (72 réponses). Suivent « Beating the Mole » (39) et « When do we get Digging a Hole 2 » (9).
- Presse :
  - GamePressure relève peu d'outils, pas de variété de biomes et peu de raisons de rejouer.
  - TheXboxHub (4/5) trouve que la chute ne fait pas tout à fait mouche.
- Ce qui lasse : une fois toutes les améliorations achetées, l'argent ne sert plus à rien.

**La suite.** *A Game About Digging A Hole Together* sort le 4 décembre 2026 (Inven Global).
- Coopération à 4 joueurs.
- Développé par Mipumi Games (Vienne) avec le développeur d'origine, et édité par rokaplay.
- Plateformes : PC, PS5, Xbox Series et Switch 2, avec le Game Pass.
- Code entièrement refait, plus de terrain, d'outils et de secrets, et des changements « tirés des avis ».

Il n'est pas encore sorti à la date de ces notes : il relève du couloir C.

**Sources.**
- https://store.steampowered.com/app/3244220/
- https://raijin.gg/app/3244220/A_Game_About_Digging_A_Hole
- https://steamcharts.com/app/3244220
- https://steamspy.com/api.php?request=appdetails&appid=3244220
- https://gamespress.com/The-World-Just-Wants-to-Dig-Over-250000-Copies-of-A-Game-About-Digging
- https://www.gamesmarket.global/games-and-products/viral-hit-a-game-about-digging-a-hole-tops-one-million-sales-82fed80996941736a1a54c31381ab20b
- https://automaton-media.com/articles/newsjp/a-game-about-digging-a-hole-20250804-352074/
- https://www.pcgamesn.com/a-game-about-digging-a-hole/one-million-sales
- https://www.gamepressure.com/newsroom/a-game-about-digging-a-hole-hits-four-thousand-players-on-steam/z77916
- https://www.gamepressure.com/newsroom/is-there-a-second-ending-in-a-game-about-digging-a-hole-many-play/z5792c
- https://www.gamespark.jp/article/2025/02/10/149307.html (titre seulement : 4e des tendances Steam)
- https://www.thexboxhub.com/a-game-about-digging-a-hole-review/
- https://progameguides.com/other-games/a-game-about-digging-a-hole-beginners-guide/
- https://www.dekudeals.com/items/a-game-about-digging-a-hole?platform=all
- https://steamcommunity.com/app/3244220/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://steamcommunity.com/app/3244220/negativereviews/?browsefilter=mostrecent&filterLanguage=english
- https://steamcommunity.com/app/3244220/discussions/0/
- https://www.invenglobal.com/articles/27425/a-game-about-digging-a-hole-together-launches-december-4th-with-xbox-game-pass

### 3.2 Keep Digging (la variante en coopération, septembre 2025)

**Le pitch.** Creuser le plus profond possible dans un sous-sol généré de 5 000 m, jusqu'à 8 joueurs.

**Développeur et éditeur.** Wild Dog, studio présenté comme japonais. Le jeu est vendu en lot avec *Gamble With Your Friends*.

**Sortie et prix.** Sorti le 11 septembre 2025.
- Aujourd'hui : 6,99 $ (Raijin) ou 7,19 € (Steam France, novembre 2026).
- Au lancement, PCGamesN indiquait 4,49 $ avec une remise de 10 %.
- Le prix a donc probablement augmenté après la sortie, sans confirmation.

**La boucle.**
1. Creuser.
2. Rapporter les matériaux à la base.
3. Fondre le minerai en lingots.
4. Forger son équipement à partir de plans.
5. L'enchanter avec des orbes de gemmes aux effets aléatoires et cumulables.
6. Creuser plus vite et plus profond.

Autres éléments du jeu (PCGamesN, page Steam) :
- plus de 350 objets ;
- vol d'objets entre joueurs ;
- compagnons pilotés par l'IA qui continuent de miner hors connexion ;
- création de personnage.

**La progression.**
- Des niveaux de qualité pour les équipements, les plans et les orbes, et une profondeur maximale de 5 000 m.
- Durée : environ 3 h en moyenne selon RAWG. Un avis négatif affirme qu'on peut creuser tout droit et finir en moins d'une heure.
- Aucun chiffre HLTB fiable n'existe.

**Ce qui se partage en vidéo (analyse).** Huit mineurs costauds torse nu dans le même trou. PC Gamer s'amuse de leurs mains qui gonflent quand ils se font des doigts d'honneur. S'y ajoute le vol entre amis.

Le pic de lancement (8 348 joueurs simultanés) dépasse celui d'AGADAH : la coopération attire les groupes d'amis et les streamers.

**Ventes et avis.**
- Avis : 3 302 à 79 % positifs (Raijin), 77 % sur 1 198 avis en anglais (Steam).
- Estimation : 67 600 exemplaires et 378 000 $ de recettes brutes (Raijin).
- Affluence : pic de 8 348 en septembre 2025. La moyenne passe de 1 443 en septembre à 274 en octobre, puis tombe entre 30 et 100 joueurs. Des rebonds à 1 660 et 1 485 apparaissent en avril et mai 2026 (cause non vérifiée).

**Ce que les joueurs critiquent.** Avis négatifs les plus utiles, sur un échantillon de 10 (3,0 h de jeu en médiane) :

| Reproche | Avis sur 10 |
|---|---|
| Performances : ralentissements, chutes d'images, compilation des shaders | 6 |
| Trop court, peu rejouable | 4 |
| Grind et allers-retours sans totems de téléportation | 2 |
| Interface | 2 |
| Copie d'AGADAH avec des assets achetés | 2 |
| Progression non partagée en coop (argent, plans) | 1 |

PCGamesN relève aussi un mauvais système d'invitation.

**Sources.**
- https://store.steampowered.com/app/3585800/Keep_Digging/
- https://raijin.gg/app/3585800/Keep_Digging
- https://steamcharts.com/app/3585800
- https://www.pcgamesn.com/keep-digging/steam-launch
- https://www.pcgamer.com/games/inevitably-someone-has-made-a-cooperative-take-on-a-game-about-digging-a-hole-where-you-play-as-burly-shirtless-men-whose-hands-swell-up-when-they-flip-each-other-off (titre seulement)
- https://steamcommunity.com/app/3585800/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://rawg.io/games/keep-digging (durée moyenne, vue dans un extrait de recherche)

### 3.3 A Game About Chopping Trees (juillet 2026, un imitateur qui marche un peu)

**Le pitch.** Abattre des arbres dans une forêt paisible, seul ou à deux.

**Développeur et éditeur.** Space Raccoon Game Studio, édité par Spaghetti Cat.

**Sortie et prix.** Sorti le 15 juillet 2026 à 7,99 $ (7,19 $ au lancement avec la remise de 10 %), soit 8,15 € sur Steam France.

**La boucle.**
1. Couper des arbres.
2. Gagner de l'argent.
3. Améliorer son matériel : hache plus tranchante, coup plus puissant, équipement.
4. Partir en draisine à bras vers une nouvelle forêt.
5. Replanter les jeunes arbres.

Il n'y a ni chronomètre ni ennemis (CogConnected).

**La progression.** Environ 2,5 à 3,5 h de jeu, selon Vaporlens. C'est un résumé d'avis généré par IA, daté du lendemain de la sortie.

**Ce qui se partage en vidéo (analyse).** L'arbre qui tombe avec sa physique, la forêt rasée puis replantée, la partie à deux. Aucune donnée sur sa viralité n'a été trouvée.

**Ventes et avis.**
- Avis : 1 287 à 85 % positifs (Raijin), ou 85 % sur 1 420 selon la page Steam.
- Estimation : 32 900 exemplaires et 210 000 $ de recettes brutes. Pic de 1 153 joueurs simultanés (Raijin).

**Ce que les joueurs critiquent.** Selon Vaporlens :

| Plainte | Nombre de mentions |
|---|---|
| Trop court | 81 |
| Bugs qui bloquent la progression | 61 |
| Manque de variété | 58 |
| Système d'endurance | 46 |
| Améliorations mal conçues | 40 |

| Point fort | Nombre de mentions |
|---|---|
| Ambiance cosy | 69 |
| Visuels | 46 |
| Progression par les améliorations | 41 |
| Coopération | 22 |

Le testeur de Gaming.net le trouve monotone mais plaisant.

**Pourquoi il est ici.** C'est un titre de 2026, donc le couloir C l'analyse en détail. Il montre qu'un imitateur soigné peut dépasser les 1 000 avis tout en restant à environ 15 fois moins d'avis que l'original.

**Sources.**
- https://store.steampowered.com/app/4512570/
- https://raijin.gg/app/4512570/A_Game_About_Chopping_Trees
- https://cogconnected.com/2026/07/a-game-about-chopping-trees-cuts-through-on-steam-today/
- https://vaporlens.app/app/4512570/a_game_about_chopping_trees
- https://www.gaming.net/reviews/a-game-about-chopping-trees-review-pc/ (vu dans un extrait de recherche)

### 3.4 Cash Cleaner Simulator

**Le pitch.** On incarne un petit criminel qui blanchit, au sens propre, l'argent sale de la pègre.

**Développeur et éditeur.** Mind Control Games, une équipe d'environ 5 développeurs expérimentés. Édité par Forklift Interactive, un petit éditeur indépendant, et Gamersky Games.

**Sortie et prix.**
- Sortie directe en version finale le 8 mai 2025, sans accès anticipé. PS5 et Xbox Series le 11 février 2026.
- Prix de base actuel : 19,99 $ (SteamSpy) ou 19,50 €. GameDiscoverCo évoquait environ 15 $ au lancement ; l'écart n'est pas résolu.
- DLC :
  - LOUD & LOADED (9,75 €) ;
  - Luxury Loadout (4,99 €) ;
  - Slay the Look (4,99 €) ;
  - la bande originale.

**La boucle.**
1. Recevoir une commande par téléphone.
2. Ouvrir sacs, cartons et matelas.
3. Repérer la saleté, le sang, les faux billets et les billets marqués, à la lumière noire.
4. Laver, sécher, compter, trier et emballer.
5. Livrer aux commanditaires, en gardant éventuellement une part.
6. Commander outils et machines, et agrandir le laboratoire.

**La progression.**
- Des machines de plus en plus nombreuses : lave-linge, sèche-linge, compteuses, trieuses.
- Des zones du laboratoire à acheter.
- Une histoire et les secrets du laboratoire : la page Steam demande « pourquoi ne peux-tu pas partir ? ».
- Plusieurs fins, selon l'étiquette Steam.
- Durée HLTB : 12 h pour l'histoire, 20 h avec les extras, 25,5 h pour le 100 %.

**Ce qui se partage en vidéo.**
- *L'accroche (analyse)* : des liasses sales ou ensanglantées sortent d'un matelas puis passent à la machine à laver. Puis la compteuse qui crépite, et des montagnes de billets.
- Selon GameDiscoverCo, ce sont les créateurs « jouant les blanchisseurs » qui ont rendu les vidéos virales. Sur TikTok, l'effet a été « bon mais pas énorme » : certaines vidéos ont fait des centaines de milliers de vues, aucune n'a dépassé le million.

**Le marketing (GameDiscoverCo).**
- Six mois de marketing serré.
- La démo de Noël « Santa's Stash » (décembre 2024) a déclenché le premier afflux régulier de wishlists venues d'elles-mêmes.
- La démo du Steam Next Fest de février 2025 est entrée dans le top 50 des démos les plus jouées.
- Des playtests Steam avec une forte durée de jeu médiane.
- Seulement 42 000 wishlists au lancement.
- L'équipe avait d'abord écarté l'idée d'une simple laverie, jugée « pas drôle ».

**Ventes et avis.**
- Ventes officielles :
  - plus de 100 000 en une semaine (PDG de Forklift, cité par GameDiscoverCo) ;
  - 2e nouveauté de mai 2025 en unités vendues à la date de l'article, derrière *DOOM: The Dark Ages* ;
  - environ 1 M$ de recettes nettes après deux semaines ;
  - GameDiscoverCo projette plus de 5 M$ nets à terme (projection, pas un résultat).
- Avis : 8 140 à 92 % positifs (Raijin), 91 % sur 3 980 avis en anglais.
- Estimation : 170 000 exemplaires et environ 2,0 M$ bruts (Raijin). C'est bas au regard des 100 000 ventes de la première semaine.
- Affluence : pic de 10 747 joueurs simultanés (SteamCharts, mai 2025). PC Gamer cite 10 029 sur un week-end.
- Temps de jeu médian de 8 h 22 deux semaines après la sortie, environ trois fois la prévision de l'équipe (GameDiscoverCo).

**Ce que les joueurs critiquent.** Avis négatifs les plus utiles, sur un échantillon de 10. Ce sont des joueurs investis, avec 19,2 h de jeu en médiane.

| Reproche | Avis sur 10 |
|---|---|
| Répétitif, travail manuel | 8 |
| Pas d'automatisation (emballage, tri) | 6 |
| Impression d'inachevé | 5 |
| Tri par devise, coupure et billet marqué fastidieux | 5 |
| Grind de fin de partie, améliorations peu gratifiantes | 4 |
| Interface et manipulation des objets | 4 |
| Bugs et blocages | 3 |
| Performances (objets physiques) | 2 |

Ce qu'on lit ailleurs :
- Sur le forum : une astuce contre les plantages d'Unreal (55 réponses), le fil « I have too much money » (7), et des demandes de DLC, de coopération et de mods.
- Dans la presse :
  - la fin de partie est jugée répétitive ;
  - Final Weapon dit avoir « tout vu » en deux heures ;
  - 3rd-Strike trouve la progression lente.

**Sources.**
- https://store.steampowered.com/app/2488370/Cash_Cleaner_Simulator/
- https://raijin.gg/app/2488370/Cash_Cleaner_Simulator
- https://steamcharts.com/app/2488370
- https://steamspy.com/api.php?request=appdetails&appid=2488370
- https://newsletter.gamediscover.co/p/how-cash-cleaner-simulator-hit-100k
- https://wnhub.io/news/investment/item-47855
- https://www.dekudeals.com/items/cash-cleaner-simulator
- https://steamcommunity.com/app/2488370/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://steamcommunity.com/app/2488370/discussions/0/
- https://finalweapon.net/2025/05/07/cash-cleaner-simulator-review-get-out-the-mop-and-bucket/ (vu dans un extrait de recherche)
- https://3rd-strike.com/cash-cleaner-simulator-review/ (vu dans un extrait de recherche)
- https://www.thumbculture.co.uk/?p=79507 (vu dans un extrait de recherche)

### 3.5 Crime Scene Cleaner

**Le pitch.** Un concierge fauché nettoie des scènes de crime pour la mafia, afin de payer les soins de sa fille que l'assurance refuse de couvrir.

**Développeur et éditeur.** President Studio, un studio polonais dont PlayWay détient 67,5 %. Coédité par President Studio et PlayWay S.A.

**Sortie et prix.** Sorti le 14 août 2024, puis sur Xbox Series le 17 avril 2025 et sur PS5 le 13 juin 2025. Prix : 29,99 $ ou 29,99 €.

**La boucle.**
1. Arriver sur la scène.
2. Nettoyer avec la serpillière, l'éponge, l'ozoniseur et le nettoyeur haute pression.
3. Faire disparaître preuves et corps.
4. Voler des objets de valeur pour sa collection.
5. Passer à la mission suivante.

Avant chaque mission, on choisit des bonus. Les lampes s'améliorent pour mieux voir.

**La progression.**
- Des scènes de plus en plus grandes.
- Des mises à jour :
  - « Nightmare » : versions sombres des lieux déjà connus ;
  - « True Cleaner's Mode » : un mode sans aides ;
  - « Communiti Update » : des cartes annexes.
- Un DLC « Biohazard » est annoncé.
- Durée HLTB : 12,5 h pour l'histoire, 14 h avec les extras, 18,5 h pour le 100 %.

**Ce qui se partage en vidéo.**
- *L'accroche (analyse)* : une flaque de sang attaquée au nettoyeur haute pression.
- PC Gamer a résumé le jeu par « PowerWash Simulator rencontre Pulp Fiction » et, à propos de la démo gratuite, a trouvé le nettoyage de meurtres « bizarrement satisfaisant ».
- Le prologue gratuit a culminé à 2 324 joueurs simultanés en avril 2024.

**Ventes et avis.**
- Avant la sortie : 580 682 wishlists, avec la Chine, les États-Unis et l'Allemagne en tête.
- Selon le PDG de PlayWay : 103 000 ventes en 72 heures, soit 1,4 M$ bruts, déjà plus que le budget de 1,4 million de zlotys (environ 362 000 $).
- Paliers suivants :
  - 200 000 ventes en moins de deux semaines ;
  - 355 000 ventes et 5,44 M$ bruts sur Steam après deux mois ;
  - plus de 500 000 ventes le 3 décembre 2024, selon Karol Konieczko, directeur du studio.
- Estimations : 750 000 exemplaires et 13,5 M$ bruts (Raijin), 1 à 2 millions de propriétaires (SteamSpy).
- Avis : 34 861 à 98 % positifs (Raijin), 98 % sur 16 039 avis en anglais.
- Affluence :
  - pic de 13 490 joueurs simultanés (SteamCharts ; 13 577 selon SteamDB, cité par GWO) ;
  - la moyenne reste stable entre 1 000 et 1 600 joueurs pendant deux ans ;
  - rebonds à 7 210 en juillet 2025 et 11 014 en mars 2026 (cause non vérifiée).
- Temps de jeu médian de 5 h 29 au lancement (GWO).

**Ce que les joueurs critiquent.**
- Avis négatifs les plus utiles, sur un échantillon de 10 :

  | Reproche | Avis sur 10 |
  |---|---|
  | Plantages au lancement | 4 |
  | Bugs qui bloquent la progression | 4 |
  | Progression perdue ou redémarrage forcé | 3 |

- Avis négatifs les plus récents, sur un échantillon de 10 (12 h de jeu en médiane) :

  | Reproche | Avis sur 10 |
  |---|---|
  | Plantages | 2 |
  | Répétitif | 2 |
  | Écriture et ton | 2 |
  | Art supposément généré par IA, non déclaré | 2 |
  | Recherche des dernières taches | 1 |
  | Transport des déchets | 1 |
  | Installation de plus de 50 Go | 1 |

- Un critique relevé sur OpenCritic regrette qu'il reste peu à faire après la campagne.

**Sources.**
- https://store.steampowered.com/app/1040200/
- https://raijin.gg/app/1040200/Crime_Scene_Cleaner
- https://steamcharts.com/app/1040200
- https://steamcharts.com/app/2540100 (prologue)
- https://steamspy.com/api.php?request=appdetails&appid=1040200
- https://gameworldobserver.com/2024/08/19/crime-scene-cleaner-sales-103k-copies-gross-revenue
- https://wnhub.io/news/investment/item-46383
- https://wnhub.io/news/stores-and-publishing/item-45767
- https://www.dekudeals.com/items/crime-scene-cleaner
- https://steamcommunity.com/app/1040200/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://steamcommunity.com/app/1040200/negativereviews/?browsefilter=mostrecent&filterLanguage=english
- https://www.pcgamer.com/games/sim/powerwash-simulator-meets-pulp-fiction-in-this-first-person-scrubber-where-you-clean-up-after-horrific-murders (titre seulement)
- https://www.pcgamer.com/cleaning-up-grisly-murders-is-weirdly-satisfying-in-this-free-demo (titre seulement)
- https://www.gamespew.com/2024/08/crime-scene-cleaner-review/ (vu dans un extrait de recherche)
- https://opencritic.com/game/17636/crime-scene-cleaner (vu dans un extrait de recherche)

### 3.6 PowerWash Simulator 2

**Le pitch.** Retour à Muckingham pour tout laver au nettoyeur haute pression, cette fois avec de nouveaux outils et en coopération.

**Développeur et éditeur.** FuturLab, qui édite lui-même le jeu.

**Sortie et prix.**
- Sorti le 23 octobre 2025 sur Steam, Epic, Xbox Series, Windows Store, PS5 et Switch 2.
- Dans le Game Pass dès le premier jour (Ultimate et PC Game Pass).
- Prix : 24,99 $, 24,99 € ou 19,99 £.
- DLC :
  - Star Wars (9,99 €) ;
  - Adventure Time (7,99 €) ;
  - Barbie.

**La boucle.**
1. Accepter un chantier.
2. Choisir la buse, la rallonge et le savon.
3. Laver chaque objet jusqu'à 100 %.
4. Être payé.
5. Acheter des outils et décorer sa base.

**La progression.**
- De nouveaux lieux : Sponge Valley, Power Falls, Lubri City.
- Des chantiers en plusieurs étapes : intérieur des véhicules, pièces successives.
- De nouveaux outils : harnais de rappel, nacelle élévatrice, nettoyeur de surface.
- Une base à décorer (meubles, bibelots, chats) et un savon qui adhère aux taches.
- Une campagne qui creuse les mystères de Muckingham.
- La coopération : en ligne avec progression partagée, et en écran partagé.
- Prévu pour 2026 : 3 DLC payants et 3 chantiers gratuits « Caldera Chronicles ».
- Durée HLTB : 35,5 h pour l'histoire, 41 h avec les extras, 42 h pour le 100 %.

**Ce qui se partage en vidéo (analyse).** L'avant et l'après d'une surface crasseuse, avec le son de fin. La coopération. Les licences connues (Star Wars, Barbie).

**Ventes et avis.**
- Plus d'un million de joueurs la première semaine, toutes plateformes et Game Pass compris (FuturLab, 1er décembre 2025).
- « 4 millions de joueurs » au 6 octobre 2026 selon GameWith. C'est une source secondaire unique, non vérifiée.
- Estimation Steam : 399 000 exemplaires et 6,0 M$ bruts (Raijin).
- Avis : 12 100 à 91 % positifs (Raijin), 92 % sur 7 688 avis en anglais.
- Affluence :
  - pic de 20 859 joueurs simultanés (SteamCharts ; 21 150 selon Steambase) ;
  - environ 17 244 au lancement, soit à peu près 3 000 de plus que le premier épisode (iXBT).
- Deux nominations aux BAFTA Games Awards (BBC).

**Ce que les joueurs critiquent.** Avis négatifs les plus utiles, sur un échantillon de 10 (28 h de jeu en médiane) :

| Reproche | Avis sur 10 |
|---|---|
| Coopération : déconnexions, désynchronisation | 5 |
| Touches impossibles à réassigner | 3 |
| Trop proche du premier épisode | 3 |
| Prix et DLC (succès liés aux DLC pour atteindre 100 %) | 3 |
| Interface et tutoriel envahissants | 3 |
| Bugs | 3 |
| Histoire | 2 |
| Savon mal expliqué | 1 |

**Sources.**
- https://store.steampowered.com/app/2968420/
- https://raijin.gg/app/2968420/PowerWash_Simulator_2
- https://steamcharts.com/app/2968420
- https://www.futurlab.co.uk/news/remarkably-satisfying-one-month-of-powerwash-simulator-2
- https://www.futurlab.co.uk/news/powerwash-simulator-2-making-a-splash-at-gamescom-with-xbox-game-pass-day-one-confirmed (vu dans un extrait de recherche)
- https://gamewith.jp/gamedb/13072/articles/64055 (vu dans un extrait de recherche)
- https://ixbt.games/en/news/2025/10/26/prodolzenie-powerwash-simulator-pobilo-rekordy-originala.html (vu dans un extrait de recherche)
- https://www.dekudeals.com/items/powerwash-simulator-2
- https://steamcommunity.com/app/2968420/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://www.aol.com/articles/power-washing-pool-cleaning-mowing-000348067.html (article de la BBC republié)

### 3.7 PowerWash Simulator (la lignée, hors période étudiée)

**Le pitch.** Laver au nettoyeur haute pression véhicules, maisons et monuments, « sans chronomètre ni score final ».

**Développeur et éditeur.** FuturLab. Le jeu était édité à l'origine par Square Enix (communiqué sur le Game Pass de 2022) ; la page Steam indique aujourd'hui FuturLab.

**Sortie et prix.**
- Accès anticipé le 19 mai 2021.
- Version finale et Game Pass PC et console le 14 juillet 2022.
- PS4, PS5 et Switch le 31 janvier 2023.
- Prix : 24,99 $.

**La boucle.**
1. Accepter un chantier.
2. Nettoyer surface par surface, avec une jauge de pourcentage par objet.
3. Être payé.
4. Acheter de nouveaux nettoyeurs, buses, rallonges et savons.
5. Passer à des chantiers plus grands.

**La progression.**
- Un mode carrière à Muckingham, avec une histoire en fil rouge.
- Un mode libre et la coopération, jusqu'à 6 joueurs en ligne.
- Des défis chronométrés ou à eau limitée.
- 15 contenus additionnels :
  - des chapitres gratuits « Muckingham Files » ;
  - des packs sous licence : Wallace & Gromit, Shrek, Alice, Warhammer 40,000, Retour vers le futur, Bob l'éponge.
- Durée HLTB : 40 h pour l'histoire, 53 h avec les extras, 66,5 h pour le 100 %.

**Les choix de conception (Kotaku, 2021).**
- « Satisfying » est le mot qui revient le plus dans les retours des joueurs.
- Les ennemis et les limites de temps sont absents à dessein.
- La richesse vient ailleurs :
  - la taille et la puissance des buses ;
  - le détergent adapté à chaque surface ;
  - des couches de saleté plus ou moins résistantes.
- Une position accroupie a été ajoutée pour repérer les saletés basses.

**Ce qui se partage en vidéo.**
- L'avant et l'après, dans la veine des vidéos « oddly satisfying ».
- Un jeu calme qui laisse le streamer discuter avec son public (BBC).
- Une vidéo de Markiplier de 2021 dépasse 9 millions de vues (BBC).
- La BBC cite aussi une étude d'Oxford de mars 2023 : sur plus de 8 600 joueurs, 72 % ont vu leur humeur s'améliorer.

**Ventes et avis.**
- Joueurs :
  - 3 millions en septembre 2022, Game Pass compris (Game Developer) ;
  - 17 millions toutes plateformes (FuturLab, 27 mars 2025).

  La BBC parle de « 17 millions d'exemplaires vendus » : je ne retiens pas cette formulation, car FuturLab parle de joueurs.
- Estimations : 1,17 million d'exemplaires sur Steam et 17,5 M$ bruts (Raijin), 1 à 2 millions de propriétaires (SteamSpy).
- Avis : 58 945 à 96 % positifs (Raijin), 97 % sur 38 677 avis en anglais.
- Affluence : pic de 14 178 joueurs simultanés en octobre 2024 (cause non vérifiée), contre 10 503 le mois de la version finale.

**Ce que les joueurs critiquent.**
- Avis négatifs les plus utiles, sur un échantillon de 10 (42 h de jeu en médiane) :

  | Reproche | Avis sur 10 |
  |---|---|
  | Succès réservés aux DLC payants | 8 |
  | Politique de données et consentement | 2 |
  | Le cœur du jeu | 0 |

- Ce qui lasse : trouver le dernier pourcentage de saleté. GameSpot compare cela à chercher une aiguille dans une botte de foin.
- La réponse de FuturLab :
  - une surbrillance des saletés restantes ;
  - une liste des tâches à l'écran ;
  - une surbrillance des objets qui ne sont pas encore propres ;
  - une page d'aide « bloqué à 99 % ».

**Sources.**
- https://store.steampowered.com/app/1290000/
- https://raijin.gg/app/1290000/PowerWash_Simulator
- https://steamcharts.com/app/1290000
- https://steamspy.com/api.php?request=appdetails&appid=1290000
- https://www.futurlab.co.uk/news/thank-you-for-17-million-powerwash-simulator-players
- https://www.vgchartz.com/article/464291/powerwash-simulator-tops-17-million-players/
- https://gamedeveloper.com/business/powerwash-simulator-has-topped-3-million-players
- https://gamedeveloper.com/press-release/powerwash-simulator-washes-up-on-game-pass-july-14 (vu dans un extrait de recherche)
- https://kotaku.com/powerwash-sim-devs-on-making-cleaning-fun-advanced-cro-1847319502
- https://gamespot.com/reviews/powerwash-simulator-review-filthy-rich/1900-6417923/ (vu dans un extrait de recherche)
- https://futurlab.freshdesk.com/support/solutions/articles/204000077179-stuck-on-99-and-can-t-finish-the-job (vu dans un extrait de recherche)
- https://www.dekudeals.com/items/powerwash-simulator
- https://steamcommunity.com/app/1290000/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://www.aol.com/articles/power-washing-pool-cleaning-mowing-000348067.html (BBC)

### 3.8 House Flipper 2

**Le pitch.** Racheter des maisons sales et délabrées pour les nettoyer, les réparer, les repeindre, les meubler, puis les revendre.

**Développeur et éditeur.** Frozen District, qui fait partie du catalogue de PlayWay.

**Sortie et prix.** Sorti le 14 décembre 2023, puis sur PS5 et Xbox le 10 avril 2024 et sur Switch 2 le 15 octobre 2026. Prix : 39,99 $ (le premier épisode coûtait 25 $).

**La boucle.**
1. Prendre un chantier en mode histoire, ou acheter une maison.
2. Ramasser les déchets et nettoyer.
3. Réparer, abattre ou monter des murs.
4. Peindre et carreler.
5. Meubler.
6. Vendre, puis acheter plus grand.

Un mode bac à sable s'ajoute au mode histoire.

**La progression.** Des maisons de plus en plus grandes. Le mode histoire est court (environ 10 h selon un avis), puis on passe au bac à sable. Durée HLTB : 14,5 h pour l'histoire, 24 h avec les extras, 40,5 h pour le 100 %.

**Ce qui se partage en vidéo.** Le passage du taudis à la maison propre, et la masse qui abat un mur. La démo du Steam Next Fest a été l'une des plus jouées : environ 2 800 joueurs simultanés selon GameDiscoverCo, et la plus jouée selon PC Gamer.

**Ventes et avis.**
- Lancement (GameDiscoverCo) :
  - 850 000 wishlists ;
  - 131 000 ventes en 3 jours, avec 4 % de remboursements ;
  - 2,6 M$ nets en 3 jours, et environ 9 M$ bruts sur décembre (estimation GDCo) ;
  - environ 2 M$ de développement et 330 000 $ de publicité, remboursés en 3 jours.
- Un million d'exemplaires vendus sur Steam (communiqué du 13 février 2026). L'estimation de Raijin, 527 000, est donc nettement trop basse.
- Avis : 20 345 à 87 % positifs (Raijin).
- Affluence :
  - pic de 21 829 joueurs simultanés en mai 2025, pendant un week-end gratuit (SteamDB : 21 945 le 18 mai 2025) ;
  - 18 120 en décembre 2023, dont environ 15 500 dans les premières 24 heures (GWO).

**Ce que les joueurs critiquent.** Avis négatifs les plus utiles, sur un échantillon de 10 (28 h de jeu en médiane) :

| Reproche | Avis sur 10 |
|---|---|
| Moins bien que le premier, fonctions disparues (mini-carte, avis des acheteurs) | 9 |
| Catalogue d'objets trop réduit | 6 |
| Peinture des murs et des sols fastidieuse | 6 |
| Commandes et interface | 5 |
| DLC | 5 |
| Impression d'inachevé | 5 |
| Bac à sable sans but ni avis des acheteurs | 5 |
| Disparition des photos avant/après | 4 |
| Nettoyage répétitif | 2 |

GameDiscoverCo note aussi quelques plantages et un manque de contenu.

**Sources.**
- https://raijin.gg/app/1190970/House_Flipper_2
- https://steamcharts.com/app/1190970
- https://steamspy.com/api.php?request=appdetails&appid=1190970
- https://newsletter.gamediscover.co/p/house-flipper-2-how-the-sequel-cleaned
- https://www.gamespress.com/House-Flipper-2-1-million-copies-sold-on-Steam-a-brand-new-Japanese-DL
- https://gameworldobserver.com/2023/12/15/house-flipper-2-hits-15k-concurrent-players-steam-playway (vu dans un extrait de recherche)
- https://steamdb.info/app/1190970/charts (vu dans un extrait de recherche, page bloquée en lecture directe)
- https://pcgamer.com/youd-better-believe-house-flipper-2-was-the-most-played-steam-next-fest-demo (titre seulement)
- https://www.dekudeals.com/items/house-flipper-2
- https://steamcommunity.com/app/1190970/negativereviews/?browsefilter=toprated&filterLanguage=english

### 3.9 MineMogul (la variante « système », en accès anticipé)

**Le pitch.** Devenir magnat de la mine : creuser une caverne, puis y automatiser une usine souterraine à convoyeurs, le tout en physique.

**Développeur et éditeur.** NoodleForge (Gvarados et Diomonder).

**Sortie et prix.** En accès anticipé depuis le 4 décembre 2025, pour 6 à 18 mois prévus. Prix : 14,99 $ ou 14,79 €.

**La boucle.**
1. Miner.
2. Transporter sur des convoyeurs.
3. Transformer dans des machines.
4. Vendre.
5. Acheter des machines et agrandir l'installation.
6. Automatiser.

**La progression.** On passe de la pioche à l'usine automatisée. Un avis cité dans les résultats de recherche le juge supérieur à *Hydroneer*. Aucun chiffre HLTB ; la médiane SteamSpy est d'environ 20 h.

**Ce qui se partage en vidéo (analyse).** Le chaos physique des minerais sur les convoyeurs : « gérer le chaos » fait partie du pitch. Aucune donnée sur sa viralité n'a été trouvée. Le pic de février 2026 dépasse celui du lancement, ce qui laisse penser à un bouche-à-oreille (hypothèse).

**Ventes et avis.**
- Avis : 4 549 à 96 % positifs (Raijin), 96 % sur 3 541 avis en anglais, et 99 % sur les avis récents.
- Estimations : 143 000 exemplaires et 1,28 M$ bruts selon Raijin, ou 217 000 exemplaires et 3,25 M$ selon Vaporlens.
- Pic de 3 594 joueurs simultanés en février 2026.

**Ce que les joueurs critiquent.** Avis négatifs les plus utiles, sur un échantillon de 10 (10,6 h de jeu en médiane) :

| Reproche | Avis sur 10 |
|---|---|
| Grind, longues attentes sans rien faire, ressources tirées au hasard | 4 |
| Contenu mince | 4 |
| Interface (pose des convoyeurs) | 2 |
| Bugs | 2 |

Plusieurs joueurs doivent aussi tout reconstruire, faute de place dans la caverne.

**Sources.**
- https://store.steampowered.com/app/3846120/MineMogul/
- https://raijin.gg/app/3846120/MineMogul
- https://steamcharts.com/app/3846120
- https://steamcommunity.com/app/3846120/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://opencritic.com/news/25096/steams-latest-10-10-hit-is-a-fusion-of-minecraft-and-factorio
- https://vaporlens.app/app/3846120/mine_mogul.md (estimation, vue dans un extrait de recherche)

### 3.10 A Difficult Game About Climbing (jeu voisin : même famille de titre, sans boucle d'amélioration)

**Le pitch.** Se hisser au sommet d'une montagne à la seule force des bras, à la souris.

**Développeur et éditeur.** Pontypants.

**Sortie et prix.** Sorti le 6 mars 2024 à 9,99 $. Il est aussi vendu dans le lot « Rage Game Starter Pack » avec *Getting Over It*.

**Le format.** Un jeu de rage en 2,5D, vu de côté. Il compte 7 zones, plus un « Chapter 2 » gratuit de 9 zones. Durée HLTB : environ 7 h (relayée par IsThereAnyDeal).

**Ce qui se partage en vidéo.** La chute qui fait perdre des minutes de progression, et la réaction du streamer.

**Ventes et avis.**
- Avis : 5 734 à 87 % positifs (Raijin), 87 % sur 3 352 avis en anglais, et 73 % sur les avis récents.
- Estimation : 157 000 exemplaires et 1,26 M$ (Raijin).
- Pic de 1 578 joueurs simultanés en mars 2024.

**Ce que les joueurs critiquent.** Avis négatifs les plus utiles, sur un échantillon de 10 (7,2 h de jeu en médiane) :

| Reproche | Avis sur 10 |
|---|---|
| Commandes imprévisibles, fatigue de la main | 5 |
| Difficulté injuste | 5 |
| Moins bon que *Getting Over It* | 4 |
| Progression perdue | 3 |

**Pourquoi il est ici.** Il montre que la formule de titre « A … Game About … » existait avant AGADAH. Il montre aussi qu'une tâche physique absurde sans boucle d'amélioration vit surtout de la rage filmée, avec une rétention très faible (environ 3 % à six mois).

**Sources.**
- https://store.steampowered.com/app/2497920/
- https://raijin.gg/app/2497920/A_Difficult_Game_About_Climbing
- https://steamcharts.com/app/2497920
- https://steamcommunity.com/app/2497920/negativereviews/?browsefilter=toprated&filterLanguage=english
- https://isthereanydeal.com/game/a-difficult-game-about-climbing/history/ (durée HLTB, vue dans un extrait de recherche)

---

## 4. Imitateurs et corvées sans succès (2021 à 2026)

| Jeu (studio) | Corvée | Sortie | Prix | Avis | % positifs | Ventes estimées (Raijin) | Remarque |
|---|---|---|---|---|---|---|---|
| A Game About Mowing Your Lawn (Micester) | Tondre | 24/03/2025 | 4,99 € | 5 | Pas de note | Non disponible | Une partie dure 15 à 30 min (page Steam) |
| A Game About Cutting A Tree (Limey Studio) | Couper | 14/09/2025 | 5,99 $ | 12 | 42 % | Environ 250 | |
| I Am Busy Digging A Hole (DIG Games) | Creuser | 11/05/2025 | 4,99 $ | 19 | 58 % | Environ 270 | Gaming.net le décrit comme une copie d'AGADAH, en moins bien |
| We Are Busy Digging A Hole (DIG Games) | Creuser en coop | 17/06/2025 | 4,99 $ | 16 | 31 % | Environ 250 | |
| Just Keep Digging (Relt) | Creuser avec un quota à atteindre | 11/07/2025 | 9,99 $ | Environ 17 | Environ 88 % | Non disponible | Les joueurs se plaignent du grind |
| Laundering Simulator (Ritual Interactive) | Blanchir de l'argent | 04/11/2025 | 12,99 $ | 441 | 81 % | Environ 11 700 | Suiveur de *Cash Cleaner* |
| Cleaning Simulator (Damaged Games / RockGame) | Nettoyer | 28/01/2026 | 7,99 $ | 147 | 69 % | Environ 3 200 | |
| Lawn Care Simulator (Moonlighter Games) | Tondre | 25/06/2026 | 19,99 $ | 77 | 91 % | Environ 2 000 | |
| Snow Plowing Simulator (FreeMind / PlayWay) | Déneiger | AA en juin 2024, version finale le 16/06/2025 | 15,99 $ | 427 | 70 % | Environ 7 400 | |
| Pushing It! With Sisyphus (ManliestDev) | Pousser un rocher | 10/09/2024 | 3,99 $ | 106 | 65 % | Environ 4 200 | |
| Pushing It! Together – Sisyphus Co-op (ManliestDev) | Pousser un rocher en coop | 09/04/2025 | 3,99 $ | 565 | 50 % | Environ 11 500 | |
| Lawn Mowing Simulator (Skyhook / Headup), lignée | Tondre | 10/08/2021 | 19,99 $ | 3 056 | 70 % | Environ 48 700 | Une suite est en préparation (Kickstarter) |

**Contexte.**
- **PC Gamer** (extrait de recherche) : les jeux-blagues engendrent des clones « sans la blague ». AGADAH en a eu « d'innombrables », comme *Banana*.
- **rokaplay** (GamesMarket) : il existe désormais « des dizaines » de jeux sur le thème du trou. DoubleBee a signalé des applications mobiles copiées qui utilisaient ses propres vidéos (PCGamesN).
- **GameDiscoverCo** (23 septembre 2025) :
  - 38 jeux avec « Simulator » dans le titre sont sortis en août 2025, et un seul, *Waterpark Simulator*, a dépassé 70 000 $ bruts ;
  - les ventes durables sont difficiles dans ce genre, car les joueurs passent d'un jeu similaire à l'autre ;
  - la branche « simulation de métier » à la première personne atteint une autre échelle : *Supermarket Simulator* a fait environ 27 M$ sur Steam en 2024. Elle relève toutefois de la gestion et n'est pas détaillée ici.
- **Pour mémoire, couloir C** : *Needle In A Haystack Simulator*, pas encore sorti. Sa vidéo a dépassé 50 millions de vues, et au moins 9 copies sont apparues sur Steam en quelques jours, plus 14 sur Roblox en 48 heures (Dexerto, 23 septembre 2026).

**Sources.**
- https://store.steampowered.com/app/3553880/A_Game_About_Mowing_Your_Lawn
- https://raijin.gg/app/3556760/A_Game_About_Cutting_A_Tree
- https://raijin.gg/app/3639230/I_Am_Busy_Digging_A_Hole
- https://raijin.gg/app/3639240/We_Are_Busy_Digging_A_Hole
- https://store.steampowered.com/app/2974660 (*Just Keep Digging*, vu dans un extrait de recherche)
- https://raijin.gg/app/3432750/Laundering_Simulator_Clean_Cash_and_Laundry
- https://raijin.gg/app/3537950/Cleaning_Simulator
- https://raijin.gg/app/3859750/Lawn_Care_Simulator
- https://raijin.gg/app/2096030/Snow_Plowing_Simulator
- https://raijin.gg/app/2899090/Pushing_It_With_Sisyphus
- https://raijin.gg/app/3298460/Pushing_it_Together_Sisyphus_Coop
- https://raijin.gg/app/1480560/Lawn_Mowing_Simulator
- https://www.gaming.net/reviews/i-am-busy-digging-a-hole-review-pc/ (vu dans un extrait de recherche)
- https://newsletter.gamediscover.co/p/the-rise-of-the-first-person-sim
- https://www.pcgamer.com/gaming-industry/steam-week-in-review-great-haystack-slop-is-a-thing-now/ (vu dans un extrait de recherche)
- https://www.dexerto.com/gaming/needle-in-a-haystack-simulator-dev-apologizes-to-steam-for-the-flood-of-rip-offs-his-game-inspired-3411907/
- https://www.pcgamer.com/games/sim/lawn-mowing-simulator-2-takes-to-kickstarter-with-the-lushest-virtual-grass-ive-ever-seen (titre seulement)

---

## 5. Analyse transversale

### 5.1 Ce qui rend ces jeux viraux

1. **Le concept tient dans le titre et dans une image.**
   - Le titre d'AGADAH *est* son pitch.
   - Les succès de la lignée « corvée » ajoutent un décalage :
     - le crime pour *Crime Scene Cleaner*, « PowerWash rencontre Pulp Fiction » ;
     - l'argent sale pour *Cash Cleaner* : l'équipe avait écarté la simple laverie, jugée « pas drôle » ;
     - les taupes géantes et le faux trésor pour AGADAH.
   - *Lecture* : la corvée seule détend, c'est le décalage qui donne envie de partager.
2. **Le progrès se voit sans interface.**
   - Un trou toujours plus profond, une surface qui passe de crasseuse à propre, un taudis devenu maison.
   - « Satisfying » est le mot le plus fréquent dans les retours des joueurs de PowerWash.
   - Dans *House Flipper 2*, 4 avis négatifs sur 10 regrettent la disparition des photos avant/après : l'avant/après fait partie du produit.
3. **Le format convient aux créateurs de contenu.**
   - Le jeu est calme, le streamer peut parler à son public (BBC).
   - Une partie complète d'AGADAH, environ 2 h, tient dans une seule vidéo.
   - La vidéo PowerWash de Markiplier dépasse 9 millions de vues.
   - Les gros créateurs font décoller les simulations à la première personne : *Waterpark Simulator* a profité des séries de Caylus et de CaseOh (GDCo).
   - La coopération ajoute le chaos à plusieurs : *Keep Digging* a dépassé le pic d'AGADAH (8 348 contre 6 394), et la suite d'AGADAH passe en coop à 4.
4. **La viralité se prépare avant la sortie.**

   | Jeu | Leviers d'avant sortie | Résultat |
   |---|---|---|
   | AGADAH | Environ 21,7 M de vues en formats courts | 140 000 wishlists en 8 semaines |
   | *Crime Scene Cleaner* | Prologue gratuit (pic de 2 324 joueurs) | 580 682 wishlists |
   | *House Flipper 2* | Démo Next Fest (environ 2 800 joueurs) et bannière dans le premier jeu | 850 000 wishlists |
   | *Cash Cleaner* | Démo de Noël, top 50 du Next Fest, playtests | 100 000 ventes en une semaine avec 42 000 wishlists, soit 6,5 fois la médiane du rapport entre intérêt et ventes (GDCo) |

5. **TikTok n'est pas toujours le moteur.** Pour *Cash Cleaner*, aucune vidéo TikTok n'a dépassé le million de vues. Ce sont les démos, les playtests et les vidéos de créateurs qui ont fait la différence (GDCo).
6. **Un prix d'impulsion pour un format court.** À 4,99 $, AGADAH a vendu 220 000 exemplaires en 5 jours. Mais un prix bas ne protège pas du reproche « trop court » (voir 5.3).

### 5.2 Ce qui fait jouer plusieurs heures

Les ordres de grandeur sont au §2 : temps médian SteamSpy, durées HLTB et rétention à six mois.

1. **Une série de chantiers plutôt qu'une seule corvée.**

   | Format | Exemples | Durée HLTB | Rétention à 6 mois |
   |---|---|---|---|
   | Une corvée qu'on approfondit | AGADAH, *Keep Digging*, *Chopping Trees* | 2 à 3 h | Environ 4 % (AGADAH et *Keep Digging* ; *Chopping Trees* est trop récent) |
   | Une corvée déclinée en chantiers | PowerWash, *Crime Scene Cleaner*, *House Flipper 2*, *Cash Cleaner* | 12 à 40 h | 13 à 23 % |

2. **Un objectif fermé par chantier.** Un pourcentage par objet, une liste de tâches ou une livraison : on enchaîne « encore un chantier ».
3. **Des améliorations qui changent le geste, pas seulement les chiffres.**
   - Pelle, puis foreuse et jetpack, dans AGADAH.
   - Nacelle, rappel et nettoyeur de surface dans PowerWash 2.
   - Machines, puis automatisation, dans *Cash Cleaner* et *MineMogul*.

   Quand l'automatisation n'arrive pas, la corvée redevient une corvée : 6 avis négatifs sur 10 de *Cash Cleaner* la réclament, après environ 19 h de jeu.
4. **Une destination : un mystère ou une histoire qui se termine.**
   - Le trésor et les taupes d'AGADAH.
   - Le « pourquoi ne peux-tu pas partir ? » et les fins multiples de *Cash Cleaner*.
   - La fille malade et la mafia de *Crime Scene Cleaner*.
   - L'histoire de Muckingham dans PowerWash.

   La fin est le premier sujet de discussion d'AGADAH (72 réponses).
5. **Ni échec ni chronomètre.** FuturLab a écarté ennemis et limites de temps à dessein, et sa PDG parle de « méditation » (BBC).
6. **Du contenu et des événements après la sortie.**
   - Chapitres gratuits et packs sous licence pour PowerWash.
   - Mises à jour gratuites (« Nightmare », mode sans aides, cartes annexes) et rebonds d'affluence (jusqu'à 11 014 en mars 2026, cause non vérifiée) pour *Crime Scene Cleaner*.
   - Week-end gratuit pour *House Flipper 2* (21 945 joueurs simultanés).
7. **La profondeur des systèmes nourrit le bouche-à-oreille.** *MineMogul* a atteint son pic deux mois après sa sortie, avec 96 % d'avis positifs.

### 5.3 Où échouent les imitateurs

1. **Ils copient le titre et la corvée, pas l'exécution.** Les clones de creusage et de coupe plafonnent entre 12 et 19 avis et autour de 250 ventes estimées. Gaming.net décrit *I Am Busy Digging A Hole* comme une copie d'AGADAH en moins bien.
2. **Ils arrivent tard sur un marché saturé.**
   - Il existe déjà « des dizaines » de jeux de trou (rokaplay).
   - Sur 38 « Simulator » sortis en août 2025, un seul a dépassé 70 000 $.
   - Les copies mobiles et Roblox apparaissent en quelques jours.
3. **La corvée choisie n'a ni révélation ni décalage** (hypothèse).
   - Tonte, déneigement et poussée de rocher n'ont produit aucun succès sur la période. Le meilleur score reste *Lawn Mowing Simulator* (2021) : 3 056 avis à 70 %.
   - Rien n'apparaît sous la surface, il n'y a pas de mystère, et le geste est souvent passif (on conduit un engin).
4. **Trop court, avec une fin ratée.**
   - Même l'original perd des avis sur ce point : 9 et 8 avis négatifs sur 10.
   - C'est aussi la première plainte contre *Chopping Trees*.
   - La fin d'AGADAH change de genre (une poursuite où l'on ne creuse plus) et divise les joueurs.
5. **L'économie n'a plus de débouché.**
   - Dans AGADAH, l'argent ne sert plus à rien une fois tout acheté.
   - Sur le forum de *Cash Cleaner*, un fil s'intitule « I have too much money ».
6. **La corvée devient pénible et le jeu ne la soulage pas.**
   - Le dernier pourcentage de saleté introuvable dans PowerWash : FuturLab a dû ajouter surbrillance et liste de tâches.
   - Surveiller les machines en permanence dans *Cash Cleaner*.
   - La peinture fastidieuse de *House Flipper 2*.
   - Les longues attentes sans rien faire de *MineMogul*.
   - Cliquer sur chaque tas de terre avant la bonne amélioration dans AGADAH.
7. **La physique coûte cher en performances.**
   - Les chutes d'images par seconde reviennent pour *Cash Cleaner*, *Keep Digging* et *MineMogul*.
   - *Crime Scene Cleaner* a souffert de plantages au lancement.
8. **La coopération est greffée après coup.** Progression non partagée, invitations difficiles, désynchronisation : c'est le cas de *Keep Digging*, et 5 avis négatifs sur 10 de PowerWash 2 en parlent.
9. **La suite ressemble trop au premier ou perd des fonctions.** 3 avis négatifs sur 10 pour PowerWash 2, 9 sur 10 pour *House Flipper 2* (« moins bien que le premier »).
10. **La confiance s'érode.**
    - Succès réservés aux DLC : 8 avis négatifs sur 10 pour PowerWash 1.
    - Collecte de données : 2 sur 10.
    - Art supposément généré par IA, non déclaré : 2 sur 10 parmi les avis négatifs récents de *Crime Scene Cleaner*.
    - Reproche d'utiliser des assets achetés : *Keep Digging*.

### 5.4 Anatomie comparée

| Jeu | Corvée | Progrès visible | Secret ou histoire | Fin | Durée (HLTB) | Prix | Coop |
|---|---|---|---|---|---|---|---|
| AGADAH | Creuser | Profondeur du trou | Trésor, taupes, camionneur | Oui, une poursuite qui divise | 2 h | 4,99 $ | Non (la suite passe à 4) |
| Keep Digging | Creuser, forger | Profondeur jusqu'à 5 000 m | Faible | Oui, selon des résumés d'avis | 2 à 3 h | 6,99 $ | 8 joueurs |
| Chopping Trees | Abattre, replanter | Forêt rasée puis replantée | Aucun mentionné | Non disponible | Environ 3 h | 7,99 $ | 2 joueurs |
| Cash Cleaner | Laver, compter, trier l'argent | Labo qui s'agrandit, piles de billets | Labo mystérieux, plusieurs fins | Oui | 12 h | 19,99 $ | Non (demandée par les joueurs) |
| Crime Scene Cleaner | Nettoyer, faire disparaître | Pourcentage de propreté par scène | Mafia, fille malade | Oui | 12,5 h | 29,99 $ | Non |
| PowerWash 2 | Laver à haute pression | Pourcentage par objet, avant/après | Muckingham | Campagne | 35,5 h | 24,99 $ | En ligne et écran partagé |
| PowerWash 1 | Laver à haute pression | Pourcentage par objet, avant/après | Muckingham | Campagne | 40 h | 24,99 $ | En ligne, jusqu'à 6 |
| House Flipper 2 | Nettoyer, rénover | Maison avant/après | Mode histoire court | Ensuite bac à sable | 14,5 h | 39,99 $ | Non vérifié |
| MineMogul | Miner, automatiser | Usine qui grandit | Aucun | Non (bac à sable en AA) | Non disponible (médiane SteamSpy d'environ 20 h) | 14,99 $ | Non vérifié |
| A Difficult Game About Climbing | Grimper | Altitude atteinte | Ton philosophique | Oui, le sommet | Environ 7 h | 9,99 $ | Non |

### 5.5 Pistes pour un studio solo assisté par l'IA (à discuter)

- **Le geste.** Choisir une corvée physique qui révèle quelque chose : un objet sous la terre, sous la crasse, derrière un mur. Y ajouter un décalage comique ou transgressif qui tienne dans le titre.
- **Le marketing avant la sortie.**
  - Des vidéos courtes centrées sur le geste.
  - Une démo ou un prologue gratuit, et le Steam Next Fest.
  - Pour repère, AGADAH a réuni 140 000 wishlists en 8 semaines ; *Cash Cleaner* s'est lancé avec 42 000, mais grâce à des démos très efficaces.
- **Le prix et la durée.**
  - À 5 $, on peut assumer 2 à 3 h de jeu, à condition de soigner la fin (pas de rupture de genre punitive) et d'offrir une raison de rejouer.
  - Au-delà, il faut une série de chantiers pour viser 10 h ou plus.
- **Le rythme.**
  - Renouveler le geste régulièrement par de nouveaux outils.
  - Automatiser ce qui devient répétitif avant que les joueurs ne le réclament.
  - Garder un usage pour l'argent jusqu'à la fin.
  - Prévoir une aide pour retrouver les derniers éléments à nettoyer ou à trouver.
- **La technique.** Fixer un budget de performance pour les objets physiques dès le prototype.
- **L'IA.**
  - Déclarer son usage sur Steam.
  - Éviter le rendu « assets achetés ».

  Les deux reproches apparaissent déjà dans les avis négatifs.
- **La coopération.** Ne la proposer qu'avec une progression partagée et un réseau solide, sinon elle devient la première source de plaintes. C'est pourtant la direction prise par la suite d'AGADAH comme par *Keep Digging*.

### 5.6 Incertitudes ouvertes

- **Le million d'AGADAH.** On ne sait pas s'il couvre Steam seul ou aussi le mobile (Automaton crédite le mobile). Les sources ne s'accordent pas non plus sur la date : Automaton et PCGamesN donnent le 1er août 2025, la page GamesMarket une date antérieure.
- **Les ventes estimées.**
  - Raijin paraît prudent : son estimation de *House Flipper 2* fait environ la moitié du chiffre officiel.
  - SteamSpy est inutilisable pour les propriétaires des jeux de 2025 et après.
- **Les pics d'affluence.** SteamDB n'a pas pu être lu directement, et les pics de SteamCharts sont un peu sous-estimés.
- **Les plaintes.**
  - Les échantillons d'avis négatifs sont petits : 10 avis en anglais par jeu, 20 pour AGADAH et *Crime Scene Cleaner*.
  - Pour *Chopping Trees*, Vaporlens est un résumé IA daté du lendemain de la sortie.
- **Les prix de lancement.** Ceux de *Keep Digging* et *Cash Cleaner* présentent des écarts non résolus.
- **Les « 4 millions de joueurs » de PowerWash 2.** Une seule source secondaire.
- **Les causes des rebonds d'affluence tardifs**, non vérifiées :
  - PowerWash 1 en octobre 2024 ;
  - *Crime Scene Cleaner* en mars 2026 ;
  - *Keep Digging* en avril et mai 2026 ;
  - *Cash Cleaner* en mai 2026.
- **Les articles de PC Gamer.** Leur texte n'a pas pu être lu (page tronquée) : seuls les titres et des extraits de recherche ont servi.

---

## 6. Sources transversales

- BBC, republié par AOL (4 avril 2026). Sur les jeux de corvées : PowerWash, *Lawn Mowing Simulator*, streamers, étude d'Oxford.
  https://www.aol.com/articles/power-washing-pool-cleaning-mowing-000348067.html
- Kotaku (2021). FuturLab sur la façon de rendre le nettoyage amusant.
  https://kotaku.com/powerwash-sim-devs-on-making-cleaning-fun-advanced-cro-1847319502
- GameDiscoverCo, « The rise of the first-person sim » (23 septembre 2025).
  https://newsletter.gamediscover.co/p/the-rise-of-the-first-person-sim
- GameDiscoverCo, *Cash Cleaner Simulator*.
  https://newsletter.gamediscover.co/p/how-cash-cleaner-simulator-hit-100k
- GameDiscoverCo, *House Flipper 2*.
  https://newsletter.gamediscover.co/p/house-flipper-2-how-the-sequel-cleaned
- Les sources propres à chaque jeu figurent à la fin de chaque fiche (§3) et du tableau des imitateurs (§4).
