# Couloir B : jeux incrémentaux, idle, clicker et « number goes up » sur Steam (2023-2026)

*Notes de recherche du 30 novembre 2026. Périmètre : jeux incrémentaux, idle, clicker et « number goes up » ayant eu une vraie traction sur Steam entre 2023 et 2026. Hors périmètre : corvées absurdes en 3D (couloir A) et analyse virale/industrie des toutes dernières sorties 2026 (couloir C). Les recouvrements (One Million Coins, Bills Must Be Paid, MineMogul, Sir We Have an Orc Problem) sont signalés.*

---

## 0. Méthode, sources et fiabilité

**Sources primaires, pour chaque jeu**
- **API Steam `appdetails`** (`https://store.steampowered.com/api/appdetails?appids=<ID>&cc=us`) : développeur, éditeur, date de sortie, prix de base en USD, nombre total d'évaluations (champ `recommendations.total`, toutes langues). Non fourni pour les jeux gratuits.
- **Page magasin Steam** : pourcentage positif des évaluations **en anglais** (la page servie à mon outil n'affichait que ce filtre).
- **SteamCharts** (`https://steamcharts.com/app/<ID>`) : pic historique de joueurs simultanés (CCU) et pics mensuels. SteamDB bloque les robots (erreur 403), je ne l'ai pas utilisé directement.
- **Avis négatifs Steam** : les 10 avis négatifs en anglais classés « les plus utiles » (`https://steamcommunity.com/app/<ID>/negativereviews/?browsefilter=toprated`), plus les titres de discussions pour 3 jeux. Échantillon petit : je ne garde que les thèmes qui reviennent.

**Estimations tierces, toujours signalées comme telles**
- **Raijin.gg** : ventes et revenu brut estimés, confiance « moyenne », datés du 30/11/2026. Quand un chiffre déclaré existe, Raijin est **en dessous** : Rusty's Retirement 319 k estimés contre 550 k déclarés dès juillet 2025 ; Feeding A Black Hole 87 k estimés contre 100 k déclarés le 4 janvier 2026. À lire comme un plancher.
- **SteamSpy** : fourchette de propriétaires (inutilisable pour les jeux sortis après juin 2025 : le site annonce une reconstruction de ses données et affiche « 0-20 000 ») et **médiane de temps de jeu** (échantillon, ordre de grandeur seulement).
- **Durée** : HowLongToBeat refuse l'accès à mes outils. J'utilise **cubiq.ru** (base russe de durées communautaires) comme substitut. Pour Gnorp, cubiq donne 15 h 45 pour l'histoire principale ; un avis publié sur Medium cite environ 16 h sur HLTB (vu dans un résumé de recherche, page non ouverte). La correspondance cubiq/HLTB n'est pas garantie.
- Gamalytic (403) et VG Insights (redirigé vers Sensor Tower, connexion requise) : inaccessibles, non utilisés.
- **TikTok / Shorts** : aucune donnée de vues accessible avec mes outils. La partie « clipabilité » s'appuie sur la presse quand elle existe ; sinon c'est une déduction de ma part, marquée **[inférence]**.

---

## 1. Sélection et tableau récapitulatif

Douze jeux retenus pour leur traction (avis, ventes, CCU) et leur pertinence pour un incrémental commercial sur PC. Huit autres sont notés brièvement en §3.

| Jeu | Sortie Steam | Prix de base | Type | Évaluations (toutes langues) | % positif | Pic CCU (SteamCharts) | Ventes / joueurs | Durée principale |
|---|---|---|---|---|---|---|---|---|
| (the) Gnorp Apologue | 14/12/2023 | 6,99 $ | hybride | 9 712 | 95 % (Raijin) | 5 395 (déc. 2023) | >100 k déclarés au 6/1/2024 ; >120 k en un mois (GameDiscoverCo) ; 235 k estimés | ~16 h |
| Nodebuster | 13/08/2024 | 2,99 $ | actif puis automatisé | 13 989 | 97 % | 1 808 (oct. 2024) | 338 k estimés | ~3,5 h |
| Digseum | 09/12/2024 | 2,99 $ | hybride | 8 144 | 98 % (Raijin) | 606 (janv. 2025) | 185 k estimés | ~2,5 h (annoncé) |
| Banana | 23/04/2024 | gratuit | idle à drops | ~97 000 (Raijin) | 82 % (Raijin) | 890 713 (juin 2024, surtout des bots) | 222 k « propriétaires » estimés | sans fin |
| Rusty's Retirement | 26/04/2024 | 6,99 $ | idle de fond | 13 996 | 97 % (Raijin) | 20 876 (mai 2024) | 550 k déclarés (juillet 2025) | ~20-30 h |
| Bongo Cat | 05/03/2025 | gratuit + DLC | compagnon idle | ~113 000 (Raijin) | 97 % (Raijin) | ~207 000 (nov. 2026) | 5,7 M de joueurs (fév. 2026) | sans fin |
| Tower Wizard | 19/06/2025 | 2,99 $ | hybride | 9 268 | 97 % (Raijin) | 5 751 (juin 2025) | 204 k estimés | ~5 h |
| Cast n Chill | 16/06/2025 | 14,99 $ | hybride actif/passif | 8 750 | 95 % (Raijin) | 4 425 (juin 2025) | 195 k estimés | ~20 h |
| BALL x PIT | 15/10/2025 | 14,99 $ | actif (roguelite) | 26 018 | 95 % (Raijin) | 35 278 (oct. 2025) | >2 M déclarés, toutes plateformes (août 2026) | ~20 h |
| A Game About Feeding A Black Hole | 15/12/2025 | 6,99 $ | actif, runs chronométrés | 3 844 | 88-89 % (Raijin) | 747 (déc. 2025) | 100 k déclarés au 4/1/2026 | ~2 h |
| Bills Must Be Paid | 29/07/2026 | 6,99 $ | actif, runs + prestige forcé | 15 516 | 97 % (Raijin) | 8 039 (août 2026) | 330 k en 20 jours (rapporté, source non précisée) ; 336 k estimés | ~3,5 h |
| One Million Coins | 13/10/2026 | 2,49 $ | actif, 3D vue subjective | 2 231 | 92 % (anglais) | 3 798 (oct. 2026, Raijin) | pas d'estimation fiable | ~2 h (annoncé) |

Note de lecture : « estimés » = Raijin.gg (confiance moyenne, 30/11/2026) ; « déclarés » = développeur ou éditeur. Les durées viennent de cubiq.ru, du développeur ou de la médiane SteamSpy (détail dans chaque fiche).

---

## 2. Fiches détaillées

### 2.1 (the) Gnorp Apologue (2023)

**Prémisse.** Guider de petites créatures, les gnorps, vers l'accumulation de richesses en cassant un rocher pour en tirer des éclats (shards).

**Fiche.** Développeur et éditeur : Myco (développeur solo norvégien d'une vingtaine d'années, environ 3,5 ans de développement par intermittence, selon GameDiscoverCo). Sortie : 14 décembre 2023. Prix : 6,99 $. Windows uniquement, anglais uniquement.

**Boucle (hybride).** Cliquer le rocher central → ramasser et transporter les éclats à la main → acheter et améliorer bâtiments et gnorps → les gnorps automatisent (minage, transport, attaque) → accumuler → réinitialiser contre des points permanents (type « ascension ») → relancer plus fort. Actif au début, semi-idle ensuite, avec beaucoup de planification de builds.

**Progression.**
- Gnorps spécialisés (coups de tête, flèches, fusils, fleurs, pouvoirs psychiques, roquettes, drones), statuts, ressource rare Zybellium, pierre des talents (talents débloqués par paliers de points).
- Couche de prestige : les réinitialisations rapportent des points de talent ; les guides communautaires parlent de niveaux de « compression » jusqu'à 10 pour atteindre la fin (ex. guide kosgames « Compression 10 End »).
- Changement visible : le terrain se peuple de gnorps et de structures ; selon Myco, le jardin de jus est entièrement simulé (fleurs, cubes, pressage, ébullition, tri). Le pitch Steam promet des visuels qui suivent les chiffres.
- Durée : cubiq.ru 15 h 45 pour l'histoire principale (rapide 10 h 11, lent 25 h 14), 27 h 33 en complétionniste ; médiane SteamSpy 12 h 49.
- Fin : oui. Les avis signalent peu de contenu après la fin. Une mise à jour « hard mode » était prévue en janvier 2024 (Automaton).

**Clipabilité.** GameDiscoverCo : la découverte est venue presque entièrement de vidéos YouTube puis des surfaces Steam (New & Trending, file de découverte), parce que le jeu est amusant à regarder en stream et donne envie d'y jouer. Le passage d'un travail manuel à des systèmes automatisés des milliers de fois plus rapides fournit du contenu aux YouTubeurs. Myco estime que les gnorps eux-mêmes (de la personnalité en très peu de pixels) sont l'accroche principale. Moments partageables [inférence] : la masse de gnorps qui martèle le rocher, les builds absurdes.

**Ventes et avis.**
- 9 712 évaluations (API Steam) ; 95 % positives sur 10 020 (Raijin). Au 23/01/2024 : 96 % de 2 724 (Automaton).
- Pic CCU : 5 395 (décembre 2023). Encore 100-260 joueurs simultanés en pic mensuel fin 2026.
- Ventes déclarées : plus de 100 000 annoncés par Myco le 6 janvier 2024 (Automaton). Plus de 120 000 en un mois (GameDiscoverCo), 4e nouveauté Steam de décembre 2023 en copies vendues. Taux de remboursement 3,1 %. Environ 1 700 wishlists seulement le jour de la sortie. Ventes : 51 % États-Unis.
- Estimations : Raijin 235 300 exemplaires et 1,3 M$ brut ; SteamSpy 200 000 à 500 000 propriétaires.
- Un chiffre de 200 000 exemplaires circule (post « Gnorp News » indexé par SteamDB, non daté) : je n'ai pas pu l'ouvrir, **non vérifié**.

**Critiques récurrentes.** Choix irréversibles : un mauvais build ou talent fait perdre des heures et force à recommencer. Mécaniques opaques, chiffres cachés. Progression qui cale après quelques heures, longues attentes d'idle. Prestige jugé peu rentable, peu de builds viables. Contenu plus mince que ne le suggèrent les temps de jeu. Bouton de suppression de sauvegarde placé à côté de « quitter ». Les avis négatifs saluent souvent l'art et l'ambition.

**Sources.**
- https://store.steampowered.com/app/1473350/ et https://store.steampowered.com/api/appdetails?appids=1473350&cc=us
- https://steamcharts.com/app/1473350
- https://raijin.gg/app/1473350/the_Gnorp_Apologue
- https://steamspy.com/app/1473350
- https://newsletter.gamediscover.co/p/how-this-solo-dev-incremental-game
- https://automaton-media.com/articles/newsjp/20240123-279838/
- https://cubiq.ru/gametime/the-gnorp-apologue/
- https://kosgames.com/the-gnorp-apologue-compression-10-end-guide-17-talents-51133/
- https://steamcommunity.com/app/1473350/negativereviews/?browsefilter=toprated

---

### 2.2 Nodebuster (2024)

**Prémisse.** Jeu incrémental court et « expérimental » : détruire des nœuds avec son curseur pour acheter des améliorations et finir par devenir un dieu qui détruit la réalité.

**Fiche.** Développeur et éditeur : Goblobin. Sortie : 13 août 2024. Prix : 2,99 $. 100 Mo.

**Boucle (actif, puis de plus en plus automatisé).** Lancer une session (« breach ») → déplacer le curseur sur les ennemis (dégâts périodiques) → ramasser bits et nœuds → la session se termine (mort du curseur, ou boss violet qui donne un « core ») → dépenser dans l'arbre de compétences → relancer.

**Progression.**
- Grand arbre de compétences. Trois monnaies : bits (ennemis rouges), nœuds (ennemis bleus), netcoin (bits convertis dans une mine crypto, accélérée par les processeurs des ennemis jaunes).
- Nouveaux onglets au fil du jeu : jalons, mine crypto, laboratoire.
- Les cores des boss font monter un niveau de prestige : ennemis plus forts, mais plus de ressources et un nouveau boss.
- Capacités offensives (drones autonomes, éclairs en chaîne, balles) débloquées vers la mi-partie (Laura Michet).
- Fin : déployer le « godvirus » dans le labo pour 1 000 netcoins, puis générique.
- Durée : cubiq.ru 3 h 39 (rapide 3 h 02, lent 4 h 31), 4 h 14 en complétionniste ; médiane SteamSpy 3 h 20 ; environ 3 h (Laura Michet), un peu plus de 4 h (The Mancunion).

**Clipabilité.** [inférence] Écran minimaliste qui se remplit d'effets (éclairs, drones) ; montée en puissance très lisible ; fantasme « devenir dieu ». Le pic d'audience d'octobre 2024 (1 808 joueurs simultanés, contre 755 en septembre) a une cause que je n'ai pas identifiée. Effet de genre documenté : les discussions Steam contiennent des développeurs qui annoncent des jeux inspirés de Nodebuster et des joueurs qui cherchent des jeux similaires. How To Market A Game qualifie Bills Must Be Paid d'incrémental « à la Nodebuster ».

**Ventes et avis.**
- 13 989 évaluations (API Steam) ; 97 % positives sur 10 751 évaluations en anglais ; Raijin : 14 121 évaluations, 97 %.
- Pic CCU : 1 808 (octobre 2024). Un jeu court a naturellement un CCU faible : à ne pas lire comme un échec.
- Estimations : Raijin 338 300 exemplaires et 809 200 $ brut ; SteamSpy 200 000 à 500 000 propriétaires. Aucun chiffre officiel trouvé.

**Critiques récurrentes.** Fin de partie passive : l'action du joueur ne compte plus, la dernière heure se résume à cliquer jusqu'au générique ; Laura Michet note que les 45 dernières minutes deviennent une corvée et qu'il faut rejouer le dernier niveau pour réunir la monnaie qui débloque la fin. Peu de mécaniques et de vrais choix. Lisibilité (curseur, effets) ; flashs et tremblements d'écran (un avis signale une crise malgré l'option de désactivation). Pour certains, le jeu devient un idle ennuyeux ; d'autres le trouvent trop long sur la fin. Discussions : le 2e fil le plus actif porte sur le temps nécessaire pour atteindre le godvirus (61 réponses) ; un fil se plaint des copies.

**Sources.**
- https://store.steampowered.com/app/3107330/ et https://store.steampowered.com/api/appdetails?appids=3107330&cc=us
- https://steamcharts.com/app/3107330
- https://raijin.gg/app/3107330/Nodebuster
- https://steamspy.com/app/3107330
- https://cubiq.ru/gametime/nodebuster/
- https://blog.lauramichet.com/played-nodebuster/
- https://mancunion.com/2025/05/08/nodebuster-review-a-short-and-sweet-incremental-game/
- https://steamcommunity.com/app/3107330/negativereviews/?browsefilter=toprated
- https://steamcommunity.com/app/3107330/discussions/

---

### 2.3 Digseum (2024)

**Prémisse.** Court incrémental : fouiller des sites archéologiques pour déterrer des reliques et bâtir le plus grand musée.

**Fiche.** Développeur et éditeur : Rat Monthly (premier jeu Steam du studio selon GamesRadar). Sortie : 9 décembre 2024. Prix : 2,99 $. Musique lofi de Loyalty Freak Music.

**Boucle (hybride).** Choisir un site → cliquer des cases d'une grille pour creuser (limité par l'endurance ; la fouille s'arrête quand tout est trouvé ou l'endurance épuisée) → exposer les reliques au musée → les visiteurs rapportent de l'argent en continu → améliorer endurance, pioche, zone de fouille, visiteurs par heure → débloquer de nouveaux sites. Les sites et les reliques montent de niveau quand on les refait.

**Progression.**
- Plus de 12 sites, plus de 50 reliques, arbre de compétences.
- Couche de prestige (des « fragments de rêve » gagnés par la fouille manuelle, selon un avis négatif).
- Changement visible : le musée se remplit.
- Durée : environ 2,5 h annoncées par le développeur. Présence d'une séquence de fin : non vérifiée.

**Clipabilité.** La presse a surtout relayé le rapport prix/plaisir (titre GamesRadar sur un jeu à 3 $ offrant 3 heures de plaisir, avec 98 % d'avis positifs). [inférence] La fouille case par case et la découverte d'un objet rare forment un micro-suspense facile à filmer.

**Ventes et avis.**
- 8 144 évaluations (API Steam) ; 98 % positives sur 8 229 (Raijin). Mi-décembre 2024 : environ 560 avis à 98 % (Automaton).
- Pic CCU : 606 seulement (janvier 2025), alors que Raijin estime 184 700 exemplaires et 441 900 $ brut. Bon exemple du décalage CCU/ventes pour un jeu court.

**Critiques récurrentes.** Progression qui s'emballe en fin de partie (tout se finit en une demi-heure) ou qui exige des prestiges répétés ; prestige trop rentable qui réduit le jeu à une boucle fouille-prestige de deux minutes. Clics répétitifs. Arbre trop simple, peu de choix. Trop court pour certains. Animations et transitions impossibles à passer. L'habillage (style, musique) est salué même par les avis négatifs.

**Sources.**
- https://store.steampowered.com/app/3361470/ et https://store.steampowered.com/api/appdetails?appids=3361470&cc=us
- https://steamcharts.com/app/3361470
- https://raijin.gg/app/3361470/Digseum
- https://automaton-media.com/articles/newsjp/digseum-20241216-322005/
- https://gamesradar.com/games/puzzle/this-devs-first-steam-release-a-usd3-banger-with-3-hours-of-fun-is-now-one-of-the-highest-rated-games-of-the-past-month-at-1-639-reviews-averaging-98-percent-positive (titre seulement)
- https://steamcommunity.com/app/3361470/negativereviews/?browsefilter=toprated

---

### 2.4 Banana (2024)

**Prémisse.** Clicker gratuit où l'on clique sur une banane ; toutes les 3 heures, une banane cosmétique tombe dans l'inventaire Steam et peut être revendue sur le Marché communautaire.

**Fiche.** Développeurs : Sky, AestheticSpartan, Banana Game ; éditeur : Banana Game. Sortie : 23 avril 2024 (explosion de fréquentation en juin 2024). Gratuit. 76 succès. Designs de bananes proposés par la communauté sur Discord.

**Boucle (idle à drops).** Lancer le jeu, cliquer si l'on veut → recevoir un objet toutes les 3 heures → le garder, l'échanger ou le vendre sur le Marché. Aucune progression de jeu au sens propre.

**Progression.** Seulement la rareté des objets : normal 70 %, commun 25 %, peu commun 4,89 %, rare 0,1 %, épique 0,01 %, ultra-rare 1 sur 400 000, légendaire 1 sur 10 000 000 (page Steam, « sujet à changement »). Pas de fin.

**Clipabilité.** L'histoire, plus que le gameplay : un jeu où cliquer une banane rapporte de l'argent réel, des records de joueurs simultanés et des objets revendus à des prix extrêmes (plus de 1 000 $ pour les plus chers selon Insider Gaming, la plupart à quelques centimes). La presse a couvert l'entrée dans le top 10 des jeux les plus joués (titre PC Gamer). Des clones ont suivi (ex. Cats, GamingOnLinux, juin 2024).

**Ventes et avis.**
- Environ 97 080 évaluations, 82 % positives (Raijin) ; 78 % positives sur 21 764 en anglais.
- Pic CCU : 890 713 (juin 2024). Selon le développeur (interview Polygon rapportée par Insider Gaming), quand le compteur affichait 141 000 joueurs, un tiers seulement étaient réels ; le reste, des bots. Il a lui-même parlé de faille légale d'argent infini.
- Fin 2026 : pic mensuel autour de 5 000 à 10 000 joueurs.
- Raijin : 221 600 « propriétaires » estimés, revenu de base nul (gratuit). Aucun revenu public. Des joueurs affirment que le développeur prélève une part sur chaque vente du Marché (non vérifié).

**Critiques récurrentes.** Marché inondé, objets sans valeur, soupçons de manipulation par le développeur ; comparaison avec les jeux d'argent ; consommation CPU et ventilateur ; absence totale de gameplay. Beaucoup d'avis sont des blagues.

**Sources.**
- https://store.steampowered.com/app/2923300/ et https://store.steampowered.com/api/appdetails?appids=2923300&cc=us
- https://steamcharts.com/app/2923300
- https://raijin.gg/app/2923300/Banana
- https://insider-gaming.com/banana-steam-make-money/
- https://www.gamingonlinux.com/2024/06/cats-is-another-idle-clicker-item-farming-game-like-banana-rising-up-the-steam-player-counts
- https://steamcommunity.com/app/2923300/negativereviews/?browsefilter=toprated

---

### 2.5 Rusty's Retirement (2024)

**Prémisse.** Simulateur de ferme idle qui occupe une bande en bas de l'écran pendant qu'on fait autre chose : on aide le robot Rusty à cultiver.

**Fiche.** Développeur et éditeur : Mister Morris Games (Jordan Morris, auteur de Haiku the Robot). Sortie : 26 avril 2024. Prix : 6,99 $ (choisi entre les prix des idle, 0-5 $, et des jeux de ferme, 10-15 $, selon GameDiscoverCo). 11 langues au lancement. 71 succès.

**Boucle (idle de fond).** Planter → les robots arrosent et récoltent → transformer les récoltes en biocarburant → vendre ou échanger → acheter robots, améliorations, décorations → débloquer cultures, habitants, nouvelles fermes (marais, désert, forêt).

**Progression.**
- Automatisation par robots personnalisables ; mode vertical (bande sur le côté) ; mode concentration (production ralentie) ; intégration Twitch (les spectateurs plantent avec des commandes de chat).
- Changement visible : la bande se remplit de cultures, robots et bâtiments.
- Durée : cubiq.ru 31 h 48 en moyenne pour l'histoire principale (rapide 18 h 38) ; médiane SteamSpy 16 h 16 ; plusieurs avis négatifs disent avoir tout vu en 20 à 25 h, ou en quelques jours de jeu en fond.
- Fin : aucune fin marquée documentée ; c'est un plafond de contenu.

**Clipabilité.** Concept compris en une image : une ferme Stardew-like en bas de votre bureau (le nom de fichier interne était « Idle Valley », selon GamesRadar). Le développeur a posté sur X et Instagram Reels, avec relais sur TikTok ; le streamer Pirate Software l'a recommandé sur X ; des streams en catégorie « Just Chatting » le faisaient tourner en fond (GameDiscoverCo). GamesRadar décrit un nouveau genre de jeux qui tournent en bas de l'écran.

**Ventes et avis.**
- 13 996 évaluations (API Steam) ; 97 % positives sur 14 926 (Raijin).
- Pic CCU : 20 876 (mai 2024).
- Ventes déclarées : plus de 100 000 la première semaine (GamesRadar, 3 mai 2024) ; près de 330 000 sur Steam environ quatre mois après la sortie (GameDiscoverCo, rythme d'environ 1 800 $ par jour à ce moment-là) ; 550 000 en juillet 2025 (Morris via GamesRadar, 25/07/2025, repris par Wikipédia).
- Supporter Pack : 36 000 unités (environ 11 % de taux d'attache), 111 000 $ selon Morris. Environ 140 000 wishlists avant la sortie, lancement calé juste avant le Farming Fest de Steam.
- Répartition : Chine 26 %, Japon 10 %, Corée 6 %, Taïwan 4 % (GameDiscoverCo).
- Estimations : Raijin 318 600 exemplaires et 1,78 M$ brut (nettement sous le chiffre déclaré) ; SteamSpy 500 000 à 1 000 000.

**Critiques récurrentes.** Plus rien à faire après 20-25 h, pas d'endgame ni de New Game+, les nouvelles fermes ne changent que le décor. Minuteurs et temps de recharge (mise à jour d'hiver) qui obligent à revenir souvent, ce qui contredit le principe idle ; succès de grind (250 000 récoltes). Placements irréversibles (animaux, bâtiments). Trop envahissant pour un jeu de fond, pas de mode fenêtré.

**Sources.**
- https://store.steampowered.com/app/2666510/ et https://store.steampowered.com/api/appdetails?appids=2666510&cc=us
- https://steamcharts.com/app/2666510
- https://raijin.gg/app/2666510/Rustys_Retirement
- https://steamspy.com/app/2666510
- https://newsletter.gamediscover.co/p/how-rustys-retirement-idle-farmed
- https://en.wikipedia.org/wiki/Rusty%27s_Retirement
- https://gamesradar.com/games/simulation/after-selling-100000-copies-of-its-idle-stardew-valley-like-rustys-retirement-dev-celebrates-spawning-a-genre-of-games-that-run-at-the-bottom-of-your-screen (titre)
- https://cubiq.ru/gametime/rusty-s-retirement/
- https://steamcommunity.com/app/2666510/negativereviews/?browsefilter=toprated

---

### 2.6 Bongo Cat (2025)

**Prémisse.** Compagnon de bureau gratuit : un chat (le mème Bongo Cat) tape sur la barre des tâches à chaque frappe ou clic ; on gagne des points et des chapeaux cosmétiques.

**Fiche.** Développeur et éditeur : Irox Games (PDG : Marcel Zurawka). Sortie : 5 mars 2025. Gratuit, avec 5 packs cosmétiques payants et, en 2026, un « Paw Pass » mensuel payant (évoqué par des avis Steam et un article indonésien de novembre 2026 ; pas d'annonce officielle consultée). 28 succès. Selon Automaton, le projet est né vers décembre 2024 d'une expérience autour du Marché Steam (d'abord un jeu de forage de pierres, avant l'idée du chat).

**Boucle (idle « actif malgré soi »).** Taper ou cliquer dans sa vie normale (travail, jeu) → points → coffres et chapeaux (commun 90 %, peu commun 9,5 %, rare 0,49 %, épique 0,01 %, légendaire 1 sur 500 000) → équiper, échanger ou vendre. Votre activité ordinaire est l'action de jeu.

**Progression.** Succès « Bongo Beat » de 1 à 10 000, paliers argent, or, platine, améthyste, émeraude ; personnalisation du chat ; multijoueur jusqu'à 100 chats sur l'écran (août 2025, Automaton) ; événements et objets limités. Pas de fin.

**Clipabilité.** Mème déjà connu ; un chat qui réagit en direct à votre frappe, visible en permanence sur l'écran (PC Gamer le décrit en titre comme un chat à chapeau qui frappe la barre des tâches comme un bongo). [inférence] Très présent dans les captures de streams et de bureaux.

**Ventes et avis.**
- Environ 113 076 évaluations, 97 % positives (Raijin) ; 96 % de 32 251 en anglais.
- Pic CCU : environ 207 000 (SteamCharts : 206 663 sur les 30 jours précédant le 30/11/2026 ; Raijin : 207 640). En mai 2026, Gamingbible donnait encore 194 508 comme record. Moyenne mensuelle d'environ 120 000 à 160 000 joueurs simultanés en 2026 (SteamCharts).
- Joueurs : environ 5,7 millions (gamesmarket, 24 février 2026).
- Bots : en juin 2025, le PDG estimait qu'environ la moitié des joueurs simultanés (alors environ 170 000 en pic quotidien) étaient des bots qui farment des objets pour le Marché.
- Revenu : environ 3 000 $ net par mois (achats d'objets et frais sur les échanges), insuffisant pour payer un salaire, donc **en perte** selon le PDG (interview Eurogamer rapportée par Automaton, 27/06/2025). Il y voit un succès stratégique : des récompenses en jeu contre des wishlists du prochain jeu du studio, OKU (plus de 50 000 wishlists, bande-annonce à plus de 140 000 vues), et des éditeurs qui le contactent désormais. Raijin affiche 511 k « unités », chiffre non pertinent pour un jeu gratuit.

**Critiques récurrentes.** Monétisation et peur de rater quelque chose (Paw Pass payant, objets d'événement jamais réédités) ; inventaire Steam encombré ; craintes d'enregistreur de frappe et trafic réseau inexpliqué (accusations non étayées) ; CPU élevé après une longue inactivité ; succès impossibles ; pas de Linux. Fatigue : le jeu demande d'être lancé en permanence.

**Sources.**
- https://store.steampowered.com/app/3419430/ et https://store.steampowered.com/api/appdetails?appids=3419430&cc=us
- https://steamcharts.com/app/3419430
- https://raijin.gg/app/3419430/Bongo_Cat
- https://automaton-media.com/articles/newsjp/bongo-cat-20250627-346431/
- https://automaton-media.com/articles/newsjp/bongo-cat-20250812-353043/ (multijoueur, via résumé de recherche)
- https://www.gamesmarket.global/bongo-cat-is-on-its-way-to-6-million-players/
- https://gamingbible.com/news/platform/steam/steam-free-game-wild-player-count-974196-20260511 (via résumé de recherche)
- https://www.industry.co.id/read/158901/bongo-cat-tembus-170-ribu-pemain-di-steam-apa-menariknya-game-ini (Paw Pass, via résumé de recherche)
- https://www.pcgamer.com/games/life-sim/one-of-the-biggest-games-on-steam-right-now-is-bongo-cat-a-cat-with-a-hat-who-smacks-your-windows-taskbar-like-a-bongo-drum-when-you-type (titre)
- https://steamcommunity.com/app/3419430/negativereviews/?browsefilter=toprated

---

### 2.7 Tower Wizard (2025)

**Prémisse.** Aider un sorcier à construire et améliorer la plus grande tour de sorcier possible.

**Fiche.** Développeur et éditeur : Barribob (Godot). Sortie : 19 juin 2025. Prix : 2,99 $. Origine : prototype gratuit sur itch.io (4,6/5 sur 784 notes), passage annoncé vers Steam en décembre 2024, playtest Steam en janvier 2025, version complète aussi vendue sur itch au même prix. 12 succès.

**Boucle (hybride).** Récolter de la magie → invoquer des esprits qui récoltent → construire des bâtiments avec les ressources → débloquer de nouvelles mécaniques → prestige pour accélérer la partie suivante → fin. Bonus de clic, mais jouable en fond.

**Progression.**
- Nombreuses améliorations et mécaniques ; prestige explicitement conçu pour rejouer plus vite.
- Fin définie, annoncée sur la page Steam ; possibilité de continuer après (commentaire itch).
- Durée : cubiq.ru 5 h 21 (rapide 2 h 57, lent 8 h 07), 8 h 32 en complétionniste ; médiane SteamSpy 5 h 21.
- [inférence] La tour qui monte sert de jauge visuelle de progression.

**Clipabilité.** [inférence] Pixel art coloré, petits esprits au travail, tour qui grandit. Aucune couverture presse trouvée sur sa viralité ; le prototype jouable gratuitement dans le navigateur a constitué une base de joueurs avant Steam.

**Ventes et avis.**
- 9 268 évaluations (API Steam) ; 97 % sur 9 110 (Raijin) ; 96 % de 7 460 en anglais.
- Pic CCU : 5 751 (juin 2025). Regain en novembre 2026 (pic de 1 419 sur 30 jours, 277 avis récents) dont je n'ai pas identifié la cause.
- Estimations : Raijin 204 200 exemplaires et 488 400 $ brut. SteamSpy inutilisable (sortie après juin 2025).

**Critiques récurrentes.** Les chiffres montent si vite que les choix ne comptent pas ; améliorations répétitives de type « +100 % » ; trois ressources seulement ; rien de neuf pour un habitué du genre ; plus court que prévu (mais un joueur à 22 h le trouve au contraire très lent en fin de partie) ; gestion et interface fastidieuses ; manque de personnalité (musique générique).

**Sources.**
- https://store.steampowered.com/app/3372980/ et https://store.steampowered.com/api/appdetails?appids=3372980&cc=us
- https://steamcharts.com/app/3372980
- https://raijin.gg/app/3372980/Tower_Wizard
- https://steamspy.com/app/3372980
- https://cubiq.ru/gametime/tower-wizard/
- https://barribob.itch.io/tower-wizard et https://barribob.itch.io/tower-wizard/devlog
- https://steamcommunity.com/app/3372980/negativereviews/?browsefilter=toprated

---

### 2.8 Cast n Chill (2025)

**Prémisse.** Pêche relaxante en pixel art, avec un mode actif et un mode passif où le jeu pêche tout seul (éventuellement sur un second écran).

**Fiche.** Développeur et éditeur : Wombat Brawler. Sortie : 16 juin 2025. Prix : 14,99 $ (–20 % au lancement). Coop à deux. Portages Switch et Switch 2 ; suite « Wild n Chill » annoncée. 38 succès.

**Boucle (hybride actif/passif).** Lancer, ferrer et remonter (actif) ou laisser pêcher (passif) → vendre les prises → acheter cannes, moulinets, appâts → débloquer de nouveaux spots → traquer les poissons rares et légendaires ; restaurer un chalet, peupler un étang, accrocher des répliques.

**Progression.**
- 16 spots, plus de 50 poissons, des poissons légendaires (16 selon la page Steam, 13 selon NoobFeed : désaccord non résolu).
- Pas de fin : l'objectif à long terme est de compléter le carnet.
- Durée : cubiq.ru 22 h 17 pour l'histoire principale ; un critique annonce près de 40 h pour presque tous les succès ; des avis négatifs estiment le contenu à 6-8 h. La médiane SteamSpy (4 h 12) me paraît peu fiable pour un jeu qui tourne en fond.

**Clipabilité.** Pixel art très soigné et ambiance cosy : la presse l'a présenté comme l'une des vedettes du festival Steam de la pêche de juin 2025 (GamePressure). Démo gratuite. [inférence] Décor animé sur second écran, prise d'un légendaire.

**Ventes et avis.**
- 8 750 évaluations (API Steam) ; 95 % sur 8 898 (Raijin). OpenCritic : environ 8,5/10.
- Pic CCU : 4 425 (juin 2025), rebonds à environ 2 000 en décembre 2025 (mise à jour d'hiver accompagnée de soldes, selon un résumé de recherche) et en août 2026 (cause non identifiée).
- Aucun chiffre officiel. Estimation Raijin : 195 000 exemplaires et environ 1,75 M$ brut.

**Critiques récurrentes.** Le mode passif pêche plus vite que le joueur, ce qui rend la pêche active inutile. Progression perçue comme cosmétique ; mini-jeu de pêche trop simple, retour visuel flou. Trop mince pour 15 $, rien de nouveau au fil des heures ; le côté cosy ne suffit pas.

**Sources.**
- https://store.steampowered.com/app/3483740/ et https://store.steampowered.com/api/appdetails?appids=3483740&cc=us
- https://steamcharts.com/app/3483740
- https://raijin.gg/app/3483740/Cast_n_Chill
- https://cubiq.ru/gametime/cast-n-chill/
- https://www.gamepressure.com/newsroom/beautiful-relaxing-cast-n-chill-is-one-of-the-stars-of-new-steam/z980a0 (titre)
- https://noobfeed.com/reviews/cast-n-chill-review et https://www.well-played.com.au/cast-n-chill-review (via résumé de recherche)
- https://steamcommunity.com/app/3483740/negativereviews/?browsefilter=toprated

---

### 2.9 BALL x PIT (2025)

**Prémisse.** Roguelite casse-briques : des héros tirent des balles qui ricochent en descendant un puits sans fond ; entre deux descentes, on reconstruit la ville de New Ballbylon.

**Fiche.** Développeur : Kenny Sun and Friends ; éditeur : Devolver Digital. Sortie : 15 octobre 2025 (PC, PS5, Xbox, Switch ; Switch 2 le 28 octobre ; Game Pass). Prix : 14,99 $. 82 succès.

**Boucle (actif, méta-progression semi-idle).** Descendre → tirer et faire ricocher → ramasser trésors et XP → fusionner des balles → boss → remonter → construire et récolter en ville (héros affectés à des tâches automatisées) → débloquer héros et bonus → redescendre.

**Progression.**
- Plus de 60 balles fusionnables, plus de 70 bâtiments, héros recrutés, biomes avec boss.
- Mode infini ajouté par la mise à jour Regal (janvier 2026), puis mises à jour gratuites Shadow (avril) et Naturalist (juillet 2026).
- Durée : cubiq.ru 19 h 30 pour l'histoire principale, 36 h en complétionniste ; médiane SteamSpy 14 h 25.
- Fin : boss finaux, puis mode infini.

**Clipabilité.** Écran saturé de balles et de réactions en chaîne ; Push Square le résume en « usine à dopamine ». [inférence] Chaque run fournit un moment où tout l'écran explose ; les fusions absurdes se partagent bien.

**Ventes et avis.**
- 26 018 évaluations (API Steam) ; 95 % sur 27 718 (Raijin).
- Pic CCU : 35 278 (octobre 2025).
- Ventes déclarées, toutes plateformes : 100 000 en 24 h et 300 000 en 5 jours (TechRaptor, 21/10/2025, d'après un communiqué) ; plus d'un million au 2 décembre 2025 (Gematsu) ; plus de deux millions au 6 août 2026 (Push Square, d'après Devolver).
- Estimation Raijin, Steam seul : 1,15 M d'exemplaires et 10,3 M$ brut.

**Critiques récurrentes.** Grind de méta-progression (on gagne par les statistiques plus que par l'habileté) ; ferme et ville jugées fastidieuses et déconnectées du cœur du jeu ; cartes et runs répétitifs ; l'intérêt retombe après 6-7 h ; peu de risque, impression d'un grind vers une victoire assurée.

**Sources.**
- https://store.steampowered.com/app/2062430/ et https://store.steampowered.com/api/appdetails?appids=2062430&cc=us
- https://steamcharts.com/app/2062430
- https://raijin.gg/app/2062430/BALL_x_PIT
- https://steamspy.com/app/2062430
- https://cubiq.ru/gametime/ball-x-pit/
- https://opencritic.com/news/22382/ball-x-pit-is-a-breakout-hit-with-300k-copies-sold-techraptor
- https://www.gematsu.com/2025/12/ball-x-pit-sales-top-one-million-three-free-content-updates-set-for-2026
- https://www.pushsquare.com/news/2026/08/devolvers-brilliant-roguelite-dopamine-factory-ball-x-pit-is-a-smash-hit-at-2-million-sales
- https://steamcommunity.com/app/2062430/negativereviews/?browsefilter=toprated

---

### 2.10 A Game About Feeding A Black Hole (2025)

**Prémisse.** Court incrémental : nourrir un trou noir en détruisant astéroïdes, planètes et étoiles.

**Fiche.** Développeurs : Aarimous et Thornity ; éditeur : Aarimous and Thornity. Sortie : 15 décembre 2025 (16 décembre heure japonaise). Prix : 6,99 $. 37 succès. [inférence] Le titre « A Game About… » reprend la formule de A Game About Digging A Hole (couloir A).

**Boucle (actif, runs chronométrés).** Déplacer le trou noir à la souris, sans cliquer → briser des astéroïdes et aspirer la matière dans un temps limité → fonds → arbre d'améliorations → grossir → s'attaquer à des planètes puis à des étoiles.

**Progression.**
- Arbre de compétences (jugé linéaire). Mode Zen : sans chrono ni améliorations, détruire 1 000 astéroïdes. Mode roguelite (choix d'une amélioration parmi trois) en test en janvier 2026.
- Fin : une campagne principale d'environ 2 h, suivie d'un épilogue (mentionné par un avis).
- Durée : cubiq.ru 2 h 08 pour l'histoire principale, 4 h 31 en complétionniste ; médiane SteamSpy 4 h 12.

**Clipabilité.** [inférence] Un trou noir qui grossit et avale des planètes se comprend en une image ; le titre « A Game About… » profite de l'élan de la série.

**Ventes et avis.**
- 3 844 évaluations (API Steam) ; 88 % sur 3 612 (Raijin) ; 91 % sur 1 686 début janvier 2026 (Automaton).
- Pic CCU : 747 (décembre 2025).
- Ventes déclarées : 100 000 au 4 janvier 2026, moins d'un mois après la sortie (développeur, via Automaton).
- Estimation Raijin : 86 800 exemplaires et 485 400 $ brut, sous le chiffre déclaré.

**Critiques récurrentes.** Progression linéaire et imposée (les choix ne comptent pas, un simple bouton « suivant » suffirait). Pas d'explosion de chiffres satisfaisante. Moins de 2 h de campagne pour 7 $ (un avis ne le conseille qu'à moitié prix). Modes annexes faibles ou encore annoncés comme « à venir ». Publicités pour les autres jeux du développeur ajoutées après l'achat (masquables ensuite). C'est le score le plus bas de la sélection.

**Sources.**
- https://store.steampowered.com/app/3694480/ et https://store.steampowered.com/api/appdetails?appids=3694480&cc=us
- https://steamcharts.com/app/3694480
- https://raijin.gg/app/3694480/A_Game_About_Feeding_A_Black_Hole
- https://steamspy.com/app/3694480
- https://cubiq.ru/gametime/a-game-about-feeding-a-black-hole/
- https://automaton-media.com/articles/newsjp/20260108-400882/
- https://steamcommunity.com/app/3694480/negativereviews/?browsefilter=toprated

---

### 2.11 Bills Must Be Paid (2026) — recouvrement avec les couloirs A et C

**Prémisse.** Fauché, on casse des tirelires au marteau pour payer ses factures : un incrémental actif et court, en 3D.

**Fiche.** Développeur et éditeur : Rike Games (studio allemand de deux personnes, Roxy et Mike ; 7 mois de développement de janvier à juillet 2026 selon How To Market A Game). Sortie : 29 juillet 2026. Prix : 6,99 $ (4,89 $ avec la remise de lancement de 30 %). Démo gratuite. Versions mobiles (iOS, Android) et version web sur CrazyGames. 27 succès.

**Boucle (actif, avec prestige forcé).**
- Frapper des tirelires : chaque coup consomme de l'endurance, la main fatigue et le run s'arrête.
- Argent et butin → arbre de compétences (poigne, caféine, gym, poignet, chance, pluie de rochers, marteau électrifié) et choix de marteaux (critique, zone, vitesse, dégâts).
- Factures à échéance : les payer donne des points d'héritage et des avantages ; ne pas payer mène à la faillite.
- La faillite remet tout à zéro sauf bagues, bracelets et collection de pièces (prestige forcé). Prêts d'un usurier, paris « double or nothing » et pile ou face.

**Progression.**
- Types de tirelires (fuyardes, immobiles, riches) et boss King Piggy. Après lui, une dernière facture d'impôts ; la payer débloque la liberté (fin), avec option de continuer (guide whisperofthehouse).
- Durée : médiane SteamSpy 3 h 27 ; environ 3 h selon gaming.net.

**Clipabilité.** Geste physique (un marteau qui fait éclater des tirelires en 3D) et situation que tout le monde comprend (les factures). Pour How To Market A Game, ses visuels 3D et son « game feel » l'ont distingué des incrémentaux en pixel art ; Mike dit avoir voulu, avec les factures, donner aux joueurs plus que des chiffres qui montent. Démo : médiane de 36 min et 340 joueurs simultanés dès sa sortie, le vrai tournant. Mike (Rike Games) insiste : l'idée, le fantasme du joueur et le « pourquoi je fais ça » comptent plus que le polish ou le marketing.

**Ventes et avis.**
- 15 516 évaluations (API Steam) ; 97 % (Raijin, sur 12 934 : écart de décompte non expliqué).
- Pic CCU : 8 039 (août 2026).
- How To Market A Game (Chris Zukowski) rapporte 163 842 $ en 24 h, 330 000 unités en 20 jours et un classement « Bronze » des meilleures ventes Steam de juillet 2026, **sans citer de source** ; plus de 61 000 wishlists au lancement (528 seulement 65 jours après l'annonce de la page).
- Estimation Raijin : 336 500 exemplaires et 1,9 M$ brut.

**Critiques récurrentes.** Trop court pour le prix : un fil « presque la durée de la démo » ; certains finissent en 2 h. Répétitif après 20 min à 1 h. Améliorations du type « plus de dégâts / plus de butin » à coûts exponentiels. Méta-progression qui rend la victoire inévitable, peu de raisons de rejouer après la fin. Choix de cartes après paiement souvent faibles ; paris jugés truqués (le fil « Double or nothing » est le plus actif, 101 réponses). Visée des tirelires imprécise. Trop actif pour un idle, pas assez profond pour un jeu d'action.

**Sources.**
- https://store.steampowered.com/app/4421010/ et https://store.steampowered.com/api/appdetails?appids=4421010&cc=us
- https://steamcharts.com/app/4421010
- https://raijin.gg/app/4421010/Bills_Must_Be_Paid
- https://steamspy.com/app/4421010
- https://howtomarketagame.com/2026/08/20/part-2-the-week-of-the-golden-age/
- https://www.whisperofthehouse.com/bills-must-be-paid/bills-loans-bankruptcy
- https://www.gaming.net/reviews/bills-must-be-paid-review-pc/ (via résumé de recherche)
- https://www.crazygames.com/game/bills-must-be-paid et https://www.pocketgamer.com/bills-must-be-paid/out-now/
- https://steamcommunity.com/app/4421010/negativereviews/?browsefilter=toprated et https://steamcommunity.com/app/4421010/discussions/

---

### 2.12 One Million Coins (2026) — recouvrement avec les couloirs A et C

**Prémisse.** Court incrémental minier en vue subjective : vider un coffre-fort qui contient exactement 1 000 000 de pièces.

**Fiche.** Développeur et éditeur selon Steam : OYU Games. D'autres sites créditent « ShoXx » comme développeur et « Oyen & Umi Games » comme éditeur (wasdland, gaminghq) : à clarifier. Sortie : 13 octobre 2026. Prix : 2,49 $. Vendu en lots avec d'autres incrémentaux (Dirt Clicker, SHRED A BILLION, Can 'Em All). 16 succès.

**Boucle (actif, automatisation partielle).** Ramasser l'or à mains nues puis avec des outils → le porter à une station de dépôt → dépenser en améliorations (outils, sacs, capacité) → restaurer l'infrastructure du bunker (stations de dépôt, monte-charges, convoyeurs) → collecter plus vite → vider le coffre.

**Progression.**
- Arbre de plus de 250 nœuds sur 7 branches (déplacement, portée, vitesse de collecte, force des outils, capacité, vitesse de dépôt).
- Objectif fini et visible : le tas de pièces diminue jusqu'à zéro.
- Durée : environ 2 h annoncées ; médiane SteamSpy 2 h 48. Les speedrunneurs visent moins de 15 min ; d'après un fil de discussion, un trophée demande de finir en moins de 60 min.
- Fin : coffre vide. Elle est jugée abrupte : pas de dernière pièce mise en scène ni d'écran de fin (gaminghq ; avis).

**Clipabilité.** [inférence] Une montagne de pièces qui fond à vue d'œil et un compteur qui descend de 1 000 000 à 0 : l'objectif et la progression se comprennent en une seconde, et une course contre la montre se partage bien. Le speedrun est déjà installé : le fil des stratégies sous 15 min compte 38 réponses, celui des meilleurs temps 22.

**Ventes et avis.**
- 2 231 évaluations en environ 7 semaines (API Steam) ; 92 % positives sur 1 064 en anglais ; 92 % sur 1 235 avis des 30 derniers jours.
- Pic CCU : 3 798 (octobre 2026, Raijin ; SteamCharts ne suit pas encore le jeu).
- Aucune estimation de ventes fiable : Raijin (15 800 exemplaires) repose sur un relevé périmé de 471 avis, et SteamSpy (50 000 à 100 000) est marqué « périmé ». Un calcul de ma part selon la méthode Boxleiter (30 à 60 ventes par évaluation) donnerait environ 65 000 à 135 000 ventes, **très incertain**.

**Critiques récurrentes.** Trop court : le fil le plus actif (88 réponses) porte là-dessus, certains finissent en moins d'une heure. Pas de fin marquée, ni de remise à zéro ou de mode infini (fils « que faire après ? » et demande d'un mode infini). Progression lente pour d'autres, arbre déséquilibré (l'aimant domine). Soupçons de génération par IA, triche au classement, saccades, succès bloqués. Clones déjà signalés, dont une copie quasi identique sur la plateforme de mini-jeux de Bilibili.

**Sources.**
- https://store.steampowered.com/app/5258340/ et https://store.steampowered.com/api/appdetails?appids=5258340&cc=us
- https://raijin.gg/app/5258340/One_Million_Coins
- https://steamspy.com/app/5258340
- https://gaminghq.eu/2026/10/19/one-million-coins-review/
- https://www.wasdland.com/game/one-million-coins-5258340/ (via résumé de recherche)
- https://steamcommunity.com/app/5258340/negativereviews/?browsefilter=toprated et https://steamcommunity.com/app/5258340/discussions/

---

## 3. Autres titres repérés (données courtes)

| Jeu | Sortie | Prix | Évaluations | % positif | Pic CCU | Ventes | Pourquoi pas en fiche |
|---|---|---|---|---|---|---|---|
| Cookie Clicker (version Steam) | 01/09/2021 | 4,99 $ | 89 528 (API) | 96 % (Raijin) | 67 806 (sept. 2021) ; encore 11 714 en oct. 2026 | 2,6 M estimés, 10,2 M$ brut (Raijin) ; SteamSpy 2 à 5 M | Sortie Steam en 2021 ; référence historique du prestige infini (médiane SteamSpy 70 h ; 637 succès). Critiques : payer un jeu gratuit sur le web, bugs propres à Steam, fin de partie dépendante du hasard (cookies dorés) et des temps de recharge (morceaux de sucre). |
| Nubby's Number Factory | 07/03/2025 | 4,99 $ | 18 584 (API) | 97 % (Raijin) | 4 833 (mars 2025) | 489 k estimés, 2 M$ brut (Raijin) | Roguelike de type plinko « number goes up » plutôt qu'incrémental (MogDogBlog Productions). |
| Sir, We Have an Orc Problem | 28/07/2026 | 9,99 $ | 5 273 (API) | 86 % (Raijin) | non suivi | 361 657 $ en 24 h (tweet et Reddit du développeur, cités par How To Market A Game) ; 200 000 en 20 jours (rapporté, sans source) ; 132 k estimés (Raijin) | Tower defense incrémental de Mumpitz Games (2 devs, environ 4 mois selon le développeur), 150 000 wishlists au lancement (rapporté, sans source), sortie 2026 (couloir C). |
| Unnamed Space Idle | 27/07/2023 (accès anticipé) | gratuit | 3 083 en anglais | 92 % (anglais) | 6 309 (fév. 2025) ; 3 400 à 4 000 en moyenne fin 2026 | — | Idle long gratuit (Sylv / Jdog Corp), plus de 10 systèmes, 360 succès ; audience très stable, peu d'avis. |
| MineMogul | 04/12/2025 (accès anticipé) | 14,99 $ | 4 549 (Raijin) | 96 % | 3 594 (fév. 2026) | 143 k estimés, 1,3 M$ brut (Raijin) | Automatisation minière 3D (NoodleForge) : relève plutôt du couloir A. |
| Dome Keeper | 27/09/2022 | 17,99 $ | 19 534 (API) | 92 % (Raijin) | 6 487 | 512 k estimés (Raijin) | Roguelike de minage et défense (Bippinbits / Raw Fury), sorti en 2022. |
| Idle Slayer | 21/12/2020 (accès anticipé 07/2020) | gratuit | 4 417 en anglais | 78 % (anglais) | 2 034 (juil. 2024) ; environ 1 100 en moyenne en oct. 2026 | — | Antérieur à la période ; hybride actif/idle gratuit (Pablo Leban). |
| Bore Blasters | 08/03/2024 | 9,99 $ | 721 (API) | non relevé | non relevé | — | Écarté : traction modeste. Shooter-mineur roguelite (8BitSkull) ; PC Gamer 68/100, perte d'élan en fin de partie (via résumé de recherche). |

**Sources §3.** API `appdetails`, SteamCharts et Raijin pour chaque ID (1454400, 3191030, 4594150, 2471100, 3846120, 1637320, 1353300, 2398170) ; https://howtomarketagame.com/2026/08/18/the-week-of-the-golden-age ; https://store.steampowered.com/app/2471100/ ; https://store.steampowered.com/app/1353300/ ; https://steamcommunity.com/app/1454400/negativereviews/?browsefilter=toprated

---

## 4. Analyse transversale : le design de la rétention

### 4.1 Trois modèles qui marchent, à ne pas confondre
1. **L'incrémental premium court, avec une fin** : Nodebuster, Digseum, Tower Wizard, Black Hole, Bills Must Be Paid, One Million Coins ; Gnorp en version longue. Prix de 2,49 à 6,99 $, 2 à 16 h, 88 à 98 % d'avis positifs, 85 000 à 340 000 ventes estimées ou déclarées. Depuis Nodebuster, la structure dominante est le **run court borné** (santé, endurance ou chrono) suivi d'un **passage par l'arbre de compétences** : Nodebuster, Digseum, Black Hole, Bills Must Be Paid.
2. **L'idle de fond**, qui vit à côté d'une autre activité : Rusty's Retirement et Cast n Chill (payants), Bongo Cat et Banana (gratuits, avec objets Steam). On mesure leur succès à leur présence à l'écran, pas à l'attention qu'ils captent.
3. **L'hybride roguelite** « number goes up » : BALL x PIT, Nubby's Number Factory. Les plus gros chiffres (BALL x PIT : plus de 2 millions toutes plateformes), mais un jeu d'action complet, plus long et plus cher à produire.

### 4.2 Le rythme des améliorations
- **Chaque run doit finir sur un gain.** Un run de 30 s à 2 min, borné par une ressource, découpe la partie en micro-objectifs. L'arbre de compétences, toujours visible, sert de carte de progression (plus de 250 nœuds dans One Million Coins).
- **Apporter du neuf régulièrement.** Nodebuster ouvre des onglets en cours de partie (jalons, mine crypto, labo) et débloque ses capacités offensives vers la mi-partie ; Gnorp ajoute de nouveaux types de gnorps ; Bills Must Be Paid empile factures, prêts et tirelires spéciales. Quand il n'y a que des multiplicateurs, les avis disent « +100 % répétitifs » (Tower Wizard) ou « arbre linéaire, pas d'explosion des chiffres » (Black Hole).
- **Ni trop vite, ni trop lent.** Trop vite, les choix ne comptent plus (Tower Wizard, Digseum). Trop lent ou opaque, on perd des heures (Gnorp).
- **Automatiser sans retirer le verbe principal.** L'automatisation est une récompense, mais si l'action du joueur cesse de compter, l'ennui arrive : la fin de Nodebuster, le mode passif de Cast n Chill qui pêche mieux que le joueur, le grind de BALL x PIT.

### 4.3 Comment ils évitent (ou non) le mur de grind
- **Être court.** La plupart des incrémentaux premium les mieux notés se terminent avant que le mur n'arrive (2 à 5 h).
- **Pas de péage final.** Les deux plaintes les plus nettes : la dernière monnaie à farmer avant le bouton de fin (Nodebuster) et les succès ou minuteurs qui obligent à revenir (Rusty's : 250 000 récoltes, temps de recharge).
- **Un prestige lisible et dosé.** Gnorp montre le coût d'un prestige opaque et punitif, Digseum l'excès inverse (prestige si rentable qu'il réduit le jeu à une boucle de deux minutes).
- **Un prestige mis en scène.** Bills Must Be Paid transforme la remise à zéro en événement de récit : on fait faillite faute d'avoir payé. Le reset devient une conséquence, pas un menu.
- **Des à-côtés plutôt qu'un grind.** Modes alternatifs (Zen et roguelite dans Black Hole, mode infini dans BALL x PIT), succès de temps et speedrun (One Million Coins), option de continuer après la fin (Tower Wizard, Bills Must Be Paid).

### 4.4 Prestige ou vraie fin ?
- Dans cet échantillon, **tous les incrémentaux premium courts ont une fin** (ou un objectif fini) : godvirus, tour terminée, impôts payés, coffre vide, campagne et épilogue. Le prestige y sert le **rythme** (une ou deux couches), pas une boucle infinie.
- **Les jeux sans fin qui durent sont gratuits ou historiques** : Bongo Cat, Banana, Unnamed Space Idle, Idle Slayer, Cookie Clicker (médiane SteamSpy 70 h).
- **Une fin ratée coûte cher en avis** : One Million Coins (pas de dernière pièce mise en scène, demandes de suite et de mode infini), Nodebuster (grind avant la fin), Rusty's (contenu épuisé sans conclusion).
- Conclusion : une vraie fin, spectaculaire, plus un après-jeu facultatif (continuer, succès, speedrun, mode infini).

### 4.5 Durée et prix
Prix par heure de jeu principal (calcul de ma part, à partir des prix de base et des durées ci-dessus) :

| Jeu | Prix | Durée principale | $/h | % positif |
|---|---|---|---|---|
| Tower Wizard | 2,99 $ | 5,35 h | 0,56 | 97 % |
| Nodebuster | 2,99 $ | 3,65 h | 0,82 | 97 % |
| Digseum | 2,99 $ | ~2,5 h | ~1,20 | 98 % |
| One Million Coins | 2,49 $ | ~2 h | ~1,25 | 92 % (anglais) |
| Bills Must Be Paid | 6,99 $ | ~3,45 h (médiane) | ~2,0 | 97 % |
| Feeding A Black Hole | 6,99 $ | 2,13 h | 3,28 | 88 % |
| Gnorp | 6,99 $ | 15,75 h | 0,44 | 95 % |
| BALL x PIT | 14,99 $ | 19,5 h | 0,77 | 95 % |
| Cast n Chill | 14,99 $ | 22,3 h | 0,67 | 95 % |

- Le prix d'appel de 2,49 à 2,99 $ pour 2 à 5 h donne les meilleurs scores. Le jeu le plus cher à l'heure (Black Hole) a le score le plus bas, avec des plaintes explicites sur le rapport prix/durée. Bills Must Be Paid tient 97 % à environ 2 $/h, mais « trop court pour le prix » reste sa première critique.
- « Trop court » est la **plainte numéro un** des jeux courts, sans pour autant les faire passer sous 88 %.
- Échantillon de 9 jeux : c'est une corrélation observée, pas une loi.

### 4.6 Ce qui rend le « number goes up » satisfaisant
1. **Les visuels suivent les chiffres** (c'est le pitch même de Gnorp) : le trou noir grossit, le tas de pièces fond, la tour monte, l'écran se remplit de gnorps ou de balles, la ferme s'étend.
2. **Des sauts d'échelle** : passer du travail manuel à des systèmes des milliers de fois plus rapides fournit du contenu YouTube (GameDiscoverCo sur Gnorp) ; ramasser à la main puis avec des convoyeurs (One Million Coins).
3. **Un retour physique** : la 3D et le « game feel » de Bills Must Be Paid (marteau, tirelires qui éclatent) sont cités comme différenciants par How To Market A Game.
4. **Un pourquoi** : payer ses factures, devenir un dieu, bâtir le plus grand musée. Le développeur de Bills Must Be Paid place le fantasme du joueur avant le polish.
5. **Des choix qui comptent** : les avis négatifs sanctionnent les choix illusoires (Tower Wizard, Black Hole) comme les choix trop punitifs (Gnorp).
6. **Un objectif fini et lisible** : [inférence] un compteur qui descend (1 000 000 → 0) motive autant qu'un compteur qui monte, à condition que l'arrivée soit mise en scène.

### 4.7 Indicateurs trompeurs et risques
- **Le pic CCU ne mesure pas le succès d'un jeu court** : Digseum (pic 606) a environ 185 000 ventes estimées ; Black Hole (pic 747) a annoncé 100 000 ventes en trois semaines. Mieux vaut suivre le nombre d'avis.
- **CCU gonflé par les bots** dans les jeux gratuits à objets Steam : Banana (deux tiers de bots à 141 000 joueurs, selon le développeur), Bongo Cat (environ la moitié, selon le PDG).
- **Le gratuit à objets rapporte peu** : Bongo Cat, environ 3 000 $ par mois malgré plus de 150 000 joueurs simultanés. Il sert de vitrine marketing (wishlists d'OKU), pas de modèle économique.
- **Copies rapides** : plaintes sur les copies de Nodebuster, clone quasi identique de One Million Coins sur Bilibili ; un titre de PC Gamer (date non vérifiée) parlait de 54 jeux idle sortis en une semaine sur Steam, souvent très semblables.
- **Estimations tierces conservatrices** : Raijin sous-estime nettement quand on peut comparer (Rusty's, Black Hole).

### 4.8 Ce que j'en tire pour le studio (opinion, pas un fait sourcé)
- **Cible** : incrémental premium court, 2 à 4 h de parcours principal plus 2 à 4 h facultatives (succès, chrono, mode infini), vendu 2,99 à 4,99 $ ; 6,99 $ seulement avec 5 h et plus ou une 3D très soignée.
- **Structure** : runs courts bornés (30 à 120 s) → arbre lisible (100 à 250 nœuds) → une nouvelle mécanique toutes les 15 à 20 min environ (rythme à tester, aucune donnée directe) → une seule couche de prestige, justifiée par le récit → fin spectaculaire plus option « continuer ».
- **Règles** : chaque achat doit changer quelque chose à l'écran ; le verbe principal reste utile jusqu'au bout ; aucun péage final ; mettre en scène la dernière pièce, le dernier bloc, le dernier étage.
- **Démo** : environ 30 à 40 min suffisent (médiane de la démo de Bills Must Be Paid : 36 min ; 1 h 26 pour Orc Problem).

---

## 5. Incertitudes et limites
- HowLongToBeat, SteamDB, Gamalytic et VG Insights sont inaccessibles à mes outils ; les durées viennent de cubiq.ru, des développeurs ou de SteamSpy.
- SteamSpy ne donne pas de fourchette de propriétaires exploitable pour les jeux sortis après juin 2025.
- Raijin (confiance moyenne) semble sous-estimer ; ses nombres d'avis diffèrent parfois de l'API Steam (Bills Must Be Paid : 12 934 contre 15 516).
- Les ventes de Bills Must Be Paid (330 000 en 20 jours) et d'Orc Problem (200 000 en 20 jours) viennent d'un blog qui ne cite pas sa source.
- Le chiffre de 200 000 ventes de Gnorp n'est pas vérifié. Le Paw Pass de Bongo Cat et son multijoueur sont documentés par des sources secondaires.
- Plusieurs articles (PC Gamer, GamesRadar, Tom's Guide) étaient tronqués : je n'ai utilisé que leurs titres.
- Les critiques reposent sur 10 avis négatifs en anglais par jeu, plus les titres de discussions pour Nodebuster, Bills Must Be Paid et One Million Coins.
- Aucune mesure directe de vues TikTok ou Shorts.
- Le crédit développeur de One Million Coins est ambigu (OYU Games ou ShoXx / Oyen & Umi Games).
