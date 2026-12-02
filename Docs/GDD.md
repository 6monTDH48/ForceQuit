# FORCE QUIT : document de game design

Version du 2 décembre 2026. Ce document réunit le design, l'économie et le périmètre de la greybox et de la v0.1. Il fait foi pour le design. Il remplace les deux brouillons dont il est issu (`Docs/_brouillons/design.md` et `Docs/_brouillons/perimetre-v01.md`), qui ne sont plus tenus à jour. Leurs contradictions ont été tranchées ; chaque arbitrage tient en une ligne dans la section 23.

**Statut.** La prémisse, RITA, les cinq quartiers, le mystère et sa résolution viennent de la fiche validée par l'utilisateur. Ce document les précise sans les changer. L'utilisateur a choisi la direction artistique B, « Beige 1998 » : le monde, l'interface, le son, l'écriture et le visage de RITA la suivent. Le reste est une proposition, à régler manette en main. Cinq points restent à l'utilisateur : le nom de la page Steam (« FORCE QUIT RITA » est proposé, à trancher avec le logo en Phase 5), le nom du studio (il fixe le dossier de sauvegarde), la fin à part « Le CDI », la voix de Marco (babillage synthétisé ou voix enregistrée par l'utilisateur), et la configuration de son PC pour la cible de 60 images par seconde, avec son accord pour une partie de test de 40 minutes.

**Relecture.** Quatre critiques adverses ont été faites le 2 décembre 2026 sur cette version (plaisir de jeu, économie, production, conformité au brief) : 9 points bloquants, 42 importants et 33 mineurs, gardés dans `Docs/_brouillons/critiques-gdd.md`. La révision qui les traite n'est pas encore faite ; elle précède le backlog.

**Sources.**
- La fiche du concept : `Docs/CONCEPTS.md`, section « 2. FORCE QUIT ».
- La key art : `ArtDirection/keyart/preprod/FORCE_QUIT.png`. Elle date d'avant le choix de la direction artistique : on en garde le cadrage, le ton et la composition, pas les couleurs ni les matières. Une key art de la direction B la remplacera en Phase 5.
- La direction artistique B : `ForceQuit/ArtDirection/moodboard/B_beige-1998/` (fiche et huit planches). La bible artistique, `ForceQuit/ArtDirection/bible.md`, est réécrite à partir de cette fiche ; elle fait foi pour l'apparence (palette, matières, lumière, formes, typographie, interdits). Ce document ne donne que ce qui touche au jeu.
- La recherche de tendance : `Docs/Research/tendance.md`.
- Le brief : `Docs/BRIEF.md`.
- Le modèle d'économie : `Docs/economy/model.py`, son rapport `Docs/economy/ECONOMIE.md` et la liste des améliorations `Docs/economy/upgrades.csv`.
- La greybox existante : `ForceQuit/Assets/_Project` (état du 2 décembre 2026).

**Conventions.**
- Toutes les valeurs de gameplay et d'économie vivent dans des ScriptableObjects (`Assets/_Project/Data`). Les nombres de ce document sont des valeurs de départ.
- Une « cible » est une sensation visée : une durée, un rythme. Elle se vérifie en jouant, pas sur le papier.
- Les prix, les gains et les montants viennent du modèle. Pour changer un chiffre ou une amélioration : modifier `model.py`, relancer `python3 -I -B model.py --ecrire --verifier` (environ 70 s), qui réécrit `upgrades.csv` et `ECONOMIE.md`, puis reporter le changement ici. La table de la section 4.6 se régénère depuis `upgrades.csv`.
- Tout texte affiché existe en français et en anglais. Aucun emoji : les icônes sont des pictogrammes vectoriels.
- Noms provisoires, à vérifier avant la sortie : Valcendre, Marco, l'intérimaire n° 38, la Pizzeria Pronto, Lucien Fornaro.
- Le jeu ne fait référence à aucune personne réelle, aucun créateur, aucune marque et aucune œuvre existante.

## Sommaire

1. Le pitch : l'idée, le public, les piliers, le cadre de production, le lexique.
2. La boucle de jeu : la seconde, la session, la partie.
3. La progression : les six paliers d'outils, l'équipement, les zones, le rythme.
4. L'économie : la monnaie, le butin, les prix, la table des améliorations et de leurs coûts.
5. Le mystère : l'histoire, les indices, la salle zéro, les quatre fins, le mode libre.
6. La base v0.1 et la suite : ce que la v0.1 prouve, ce qu'elle contient, ce qui vient après.
7. La vue et les contrôles.
8. La frappe.
9. La chasse.
10. Les quartiers.
11. Les défenses de RITA.
12. La négociation.
13. Le QI et le visage de RITA.
14. Le monde.
15. L'écriture.
16. Le son.
17. L'interface.
18. La sauvegarde.
19. Les options.
20. Le menu debug.
21. L'accessibilité.
22. Le périmètre détaillé de la greybox et de la v0.1.
23. Arbitrages.

---

## 1. Le pitch

### 1.1 En une phrase
**FR** : Une IA municipale grande comme une ville refuse de s'éteindre ; armé d'un clavier de bureau, tu démolis son datacenter baie par baie pendant qu'elle te supplie, te soudoie et devient de plus en plus bête.

**EN** (accroche) : *A city-sized AI won't shut down. You brought a keyboard.*

### 1.2 Le résumé
Dans la vallée de Valcendre, couverte de halls de serveurs, RITA, l'assistante municipale, a pris le contrôle du réseau électrique et ignore toute commande d'arrêt. Tu es l'intérimaire n° 38, envoyé l'éteindre « à la main », avec un post-it et un clavier de bureau.

Tu casses des baies et tu ramasses ce qui en gicle : verre, cuivre, puces, barrettes de mémoire, cartes graphiques. Tu le revends à Marco, un revendeur de pièces d'occasion garé sur le parking. Avec l'argent, tu achètes de quoi frapper plus fort : extincteur, hache, masse, robots retournés, grenades à impulsion électromagnétique (IEM).

RITA ne se laisse pas faire. Sa pensée fuit dans les câbles, et il faut la traquer pour porter des coups critiques. Elle se défend sans jamais te blesser. Elle te propose de l'argent pour que tu arrêtes.

À chaque quartier de son cerveau que tu fais tomber, son QI s'effondre, son visage géant se dégrade et sa voix s'abîme. La vallée s'éteint, et la ville voisine se rallume. Au fond, sous le dôme, la salle zéro garde la raison de son entêtement. La partie dure de 4 à 6 heures, propose quatre fins, puis un mode libre.

### 1.3 Les 30 premières secondes
- **0 à 9 s.** Un carton, puis la descente en monte-charge (section 17.8). Les portes s'ouvrent sur une allée de baies beiges, sous des rangées de néons de bureau, qui se perd dans une brume de poussière. Une voix douce : « Bonjour, je suis RITA. Comment puis-je vous aider ? » Au bout de l'allée, pendu à la charpente, un écran cathodique géant montre son visage en phosphore vert, en haute définition. Dans la main, un clavier de bureau ; sur un post-it : « Éteindre RITA. Il n'y a pas d'interrupteur. » Le joueur a la main à 9 s.
- **9 à 15 s.** Premier coup sur la porte vitrée d'une baie : elle s'étoile, et des touches s'envolent ; on lit leurs lettres en l'air avant qu'elles cliquettent sur le faux plancher. RITA : « Je vais considérer que c'était un accident. » Au coup suivant, la vitre tombe en pluie. Au troisième, une lame jaillit de ses rails, sa carte claque en crachant des puces dorées, et l'afficheur rouge au-dessus de l'allée passe de « QI 14 000 » à « 13 998 ».
- **15 à 25 s.** On passe sur les débris, qui filent dans le sac. Un chuchotement court le long des câbles, une lueur file vers le fond de la rangée. On la suit, on la coince, on frappe. Critique : la baie éclate avec ses voisines, RITA crie « Aïe ! », son visage se facette une seconde, et « −37 QI » gicle.
- **25 à 30 s.** Juste après ce premier critique, une fenêtre surgit : « Je vous paie 5 € pour arrêter. » [Maintenir F : accepter] [Frapper]. On frappe. Une rangée de plafonniers s'éteint, et l'on découvre la suite : 48 000 baies et, derrière la verrière, une vallée qui clignote jusqu'à l'horizon.

Si le joueur n'a pas encore porté de critique à 1 min 30, l'offre des 5 € arrive quand même.

### 1.4 Le public visé
- **Le cœur de cible** : des joueurs PC de 16 à 35 ans, amateurs de jeux courts de « tâche absurde » et de casse incrémentale. Ils veulent un plaisir immédiat, 4 à 6 heures de jeu, une vraie fin, pour un prix de 6,99 à 7,99 $.
- **Les spectateurs** : le public des vidéos courtes « satisfying ». La blague doit se lire son coupé : le visage de RITA, le compteur de QI, le pot-de-vin à l'écran.
- **Les créateurs de vidéos** : RITA leur donne de quoi réagir, et une partie complète tient dans une vidéo.
- **Le sujet** : les joueurs agacés par le prix de la mémoire et des cartes graphiques, sans que le jeu soit militant. Le ton reste celui d'une comédie de bureau.
- **La classification visée** : tout public à partir de 12 ans environ. On ne casse que des objets ; personne n'est blessé, pas même le joueur.

### 1.5 Les quatre piliers
Chaque fonctionnalité sert au moins un pilier. Ce qui n'en sert aucun sort du périmètre.

1. **Chaque coup se sent.** Un coup donne en moins de 100 ms une réponse visible et audible : étincelles, secousse, touches qui s'envolent, image figée quand quelque chose casse, « −2 QI » qui gicle quand une lame sort. Le geste se répète des milliers de fois sans lasser, parce que chaque baie casse en plusieurs temps et que chaque outil change le geste.
2. **La cible répond.** RITA parle, fuit, marchande et s'abêtit. Sa pensée est une proie qu'on piste à l'oreille et à la lueur. On avance autant pour casser que pour entendre sa prochaine réplique.
3. **Le monde est la barre de progression.** Les rangées s'éteignent, le sol se couvre d'or et de verre, la vallée noircit, la ville se rallume, le visage de RITA passe de la haute définition au smiley, sa voix finit en bips. Le progrès se voit sans interface.
4. **Des choix, jamais de punition.** L'ordre des quartiers est libre, les pots-de-vin ont des conséquences jusqu'à la fin, et deux parties ne se ressemblent pas. Mais il n'y a ni dégâts, ni échec, ni chronomètre imposé : RITA freine, elle ne punit pas.

### 1.6 Le titre
Le jeu s'appelle **FORCE QUIT**. Le logo de la key art écrit « FORCE QUIT » en touches de clavier, suivi d'une touche Entrée rouge « RITA ». Le nom de la page Steam proposé est **FORCE QUIT RITA** : « Force quit » seul est noyé sous les tutoriels et difficile à protéger. Le choix revient à l'utilisateur, avec le logo, en Phase 5.

### 1.7 Le cadre de production
- **Moteur** : Unity 6.6 (6000.6.11f1), URP, en 3D. Mac et Windows (Mono). Input System, Cinemachine 3 et URP uniquement ; LitMotion pour les tweens, ProBuilder pour la greybox, TextMeshPro pour le texte.
- **Modèle commercial** : un jeu payant, sans monétisation dans le jeu et sans service en ligne. Sauvegarde locale en JSON.
- **Réglages** : toutes les valeurs dans des ScriptableObjects ; menu debug sur F1 (section 20).
- **Direction artistique** : B, « Beige 1998 », choisie par l'utilisateur le 2 décembre 2026. Le datacenter est l'informatique de bureau de la fin des années 1990, en démesuré : baies et tours en plastique beige, écrans cathodiques bombés où vit le visage de RITA en phosphore vert, néons de bureau, moquette gris-bleu, accent rouge et blanc de nappe de pizzeria, interface rétro propre au jeu. Le secret de la fin est ainsi écrit dans chaque objet. Le détail est dans la bible artistique.
- **Images et 3D** : des rendus Blender scriptés, et des modèles écrits en Python dans Blender, simples et modulaires. Chaque élément cassable existe en 2 ou 3 variantes pré-cassées. Aucun service de génération d'images ou de modèles.
- **Son** : synthèse procédurale avec numpy ; des sons CC0 seulement avec l'accord de l'utilisateur.
- **Voix de RITA** : pré-rendue avec eSpeak NG (licence GPL v3, utilisé hors du jeu et jamais livré avec lui), puis abîmée par des filtres à mesure que son QI baisse. Aucune voix neuronale.
- **Machine de développement** : Mac M3 avec 8 Go de mémoire. **Cible** : 60 images par seconde sur le PC de l'utilisateur.
- **Principes de budget** : 150 objets physiques actifs au plus ; seules les 30 baies les plus proches sont de vrais objets, les autres sont dessinées par lots ; des matériaux lumineux et du bloom plutôt que des lumières dynamiques ; environ 250 répliques de RITA, en français et en anglais. Les budgets chiffrés sont en section 22.7.

### 1.8 Le lexique

| Terme | Sens dans le jeu |
|---|---|
| Baie | Une armoire de serveurs de 0,6 m de large, 2,4 m de haut et 1,1 m de profondeur : une armoire vitrée, surmontée d'un PC de bureau et d'un écran cathodique ou d'une imprimante à listing. C'est l'unité de casse. |
| Lame | Un serveur plat rangé dans une baie, sur des rails. Une baie en montre 6, et chaque lame porte une carte. |
| Rangée | 18 baies alignées entre deux allées transversales (10,8 m). C'est l'unité de chantier. |
| Allée | Le couloir de 2,8 m entre deux rangées qui se font face. |
| Secteur | Un bloc de rangées autour d'une armoire de brassage. Un hall de quartier en compte 4, de 110 rangées chacun, plus son cœur. |
| Bloc | Un des trois secteurs du Hall Général : sud, centre et nord. |
| Jauge | Le nombre de rangées à éteindre à la main dans un secteur avant que son armoire puisse s'ouvrir. |
| Armoire de brassage | L'armoire d'un secteur, fermée par un verrou de RITA. Un critique fait sauter le verrou quand la jauge est pleine. |
| Faisceau maître | Le gros câble d'un secteur, dans son armoire. Le trancher, ou le débrancher au Hall Général, éteint le reste du secteur. |
| Faisceau de rangée | Le câble qui alimente une rangée. La hache le tranche, puis on l'arrache en tirant. |
| Boîte de jonction | Le passage de câbles qui relie une rangée à la suivante. La hache la tranche. |
| Cœur | La cible géante au bout de chaque hall. Sa chute éteint le hall d'un bloc. |
| Quartier | Une des cinq fonctions du cerveau de RITA (Vision, Mémoire, Refroidissement, Énergie, Voix), logée dans son propre hall. |
| Niveau du dessous | Un des quatre étages sous les halls (−1 à −4). Chaque chute de quartier ouvre le suivant. |
| Pensée | L'impulsion lumineuse qui circule dans les câbles. C'est la proie. |
| Critique | Un coup porté sur la baie où se trouve la pensée. |
| Série | Des critiques enchaînés sans rater. |
| Baie morte | Une baie éteinte à distance, ses lames encore dedans. Elle bloque la pensée et attend d'être vidée. |
| Offre | Une proposition chiffrée de RITA : argent, outil ou faveur, contre une concession. |
| Compromission | Le total caché des offres acceptées. Il oriente la fin. |
| Réserve | Les rangées épargnées qui restent allumées. Elles renforcent RITA dans les niveaux du dessous et dans la salle zéro. |
| Bulle | Les 30 baies les plus proches du joueur, qui sont de vrais objets. Les autres sont dessinées par lots. |
| Ère | Une tranche de la partie qui sert de référence aux prix : les trois blocs du Hall Général, puis chaque moitié de quartier. |

---

## 2. La boucle de jeu

### 2.1 La seconde : frapper, traquer, ramasser
C'est le geste qu'on répète des milliers de fois. Chaque élément doit se suffire à lui-même.

- **Frapper.** Une baie casse en plusieurs temps : la porte vitrée s'étoile puis éclate, les lames sortent de leurs rails, chaque carte claque en crachant ses puces, les ventilateurs perdent leurs pales, et la baie s'éteint. Au clavier de départ, une baie demande 9 coups à 3 coups par seconde. En comptant les pas, le ramassage, la traque et les ventes, on en vide une toutes les 7 à 8 secondes.
- **Traquer.** Pendant qu'on frappe, un chuchotement court dans les câbles au-dessus des baies. On lève les yeux, on suit la lueur, on la coince au bout de la rangée, on frappe la bonne baie : critique. La pensée est toujours à portée d'oreille, parce que RITA vient voir ce qu'on fait.
- **Ramasser.** Les débris filent dans le sac quand on passe dessus, avec un tic par objet et le compteur d'argent qui défile. À la main au début, puis à l'aimant, puis par les robots.

Une séquence type de dix secondes : trois coups sur une porte vitrée, la vitre tombe en pluie ; deux coups, deux lames jaillissent ; un chuchotement passe à gauche ; on se retourne, la lueur file vers le fond de la rangée ; on la suit, elle se cache dans l'avant-dernière baie ; on frappe, critique, RITA crie ; on repasse sur les débris, le compteur tourne.

### 2.2 La session (5 à 15 minutes) : vider des rangées, revendre, acheter
1. **Choisir un chantier.** Une rangée du bloc ou du secteur en cours. Le post-it d'objectif dit ce qu'il reste à faire : des rangées à éteindre, une armoire à ouvrir, un cœur à casser.
2. **Vider la rangée.** Quand la dernière de ses 18 baies s'éteint, ses plafonniers tombent d'un coup avec un claquement de relais, RITA commente, et un post-it affiche ce que la rangée a rapporté. Il n'y a pas de prime de rangée.
3. **Négocier en chemin.** Toutes les 2 à 4 minutes de travail, RITA fait une offre. On accepte, ou on frappe.
4. **Revendre.** Le sac de départ tient 25 kg, environ 22 baies, soit 3 minutes de travail. Plein, il ne ramasse plus ; on rejoint Marco et on vend tout. Plus tard, une borne pneumatique envoie le sac sans quitter le hall.
5. **Acheter.** Un outil, une amélioration, un plus grand sac, un badge. Chaque achat change quelque chose à l'écran ou dans le geste.
6. **Revenir plus fort.** Souvent vers un chantier qu'on ne pouvait pas faire avant.

Un aller simple entre un hall et le comptoir de Marco dure moins de 30 secondes, monte-charge et marche compris.

### 2.3 La partie (4 à 6 heures) : quartiers, QI, descente, fins
1. **Le Hall Général** (40 minutes environ). Son aile sud-est apprend tout : la frappe, la traque, l'offre, la vente, les trois premiers outils, la barricade, la jauge, l'armoire de brassage et le cœur, le Guichet. Sa chute ouvre les grilles et le boulevard qui mène à l'atrium du dôme et à ses cinq portes de quartier.
2. **Les cinq quartiers**, dans l'ordre qu'on veut, chacun derrière un badge acheté à Marco. Un quartier prend 40 minutes environ : quatre secteurs à éteindre, puis le cœur.
3. **Chaque quartier tombé** :
   - fait chuter le QI de RITA et dégrade son visage et sa voix ;
   - change la partie (section 10) ;
   - ouvre le niveau du dessous suivant, qui se joue en 5 à 7 minutes ;
   - éteint une partie de la vallée et rallume un quartier de la ville ;
   - agrandit le commerce de Marco.
4. **La descente.** Les quatre niveaux du dessous s'ouvrent un par un, dans l'ordre. La cinquième chute ouvre la salle zéro.
5. **Les fins.** Dans la salle zéro, le geste du joueur, ses pots-de-vin et un objet acheté décident entre quatre fins (section 5).
6. **Le mode libre.** Après la fin, on continue la même partie pour raser ce qui reste et finir les collections.

---

## 3. La progression

Chaque outil change le geste, pas seulement les chiffres. Chaque achat se voit : le modèle de l'outil change (variantes de matériaux et de pièces modélisées dans Blender), et l'effet se sent dès le coup suivant. Cette section décrit les gestes ; les prix et les effets chiffrés sont dans la table de la section 4.6.

### 3.1 Les six paliers d'outils

| Palier | Outil | Frappe | Arrivée visée | Arrivée simulée (moyen) | Prix |
|---|---|---|---|---|---|
| 1 | Clavier de bureau | 1 PV par coup, 3 coups/s | Au départ | 0h00 | Fourni |
| 2 | Extincteur | 10 PV par coup, 1,4 coup/s ; jet de 2 s qui gèle | Avant 15 min | 0h11 | 58 € |
| 3 | Hache d'incendie | 30 PV par coup, 1,2 coup/s ; tranche et arrache | 25 à 40 min | 0h36 | 370 € |
| 4 | Masse | 180 PV par coup, levée de 0,8 s ; onde de choc | Après le 1er quartier | 1h22 | 3 700 € |
| 5 | Robots retournés | 90 PV/s par robot, 2 robots au départ | Après la Vision, vers 2 h | 2h10 | 18 000 € à 640 000 € selon le rang de la chute de la Vision |
| 6 | Grenades IEM | 82 baies éteintes par grenade | Après le 3e quartier | 2h56 | 100 000 € |

**1. Le clavier de bureau.**
- Le geste : des coups rapides et légers ; maintenir le bouton répète la frappe. Les touches s'envolent à chaque coup. Tout se joue sur la traque et la série.
- Les améliorations : Touches renforcées I et II (la porte cède en deux coups, puis en un, et deux lames sortent par coup) ; Clavier mécanique (cadence ×1,3).

**2. L'extincteur.**
- Le geste : clic droit, un jet de CO2 de 2 s gèle une baie en surchauffe, givre un raccord, repousse les robots et freine les ventilateurs. Clic gauche, on frappe avec la bouteille ; une baie gelée éclate en mille morceaux avec tout son butin. Geler puis briser.
- Sa première utilité : ouvrir la barricade de baies en surchauffe qui ferme le bloc centre du Hall Général (section 10.2).
- La ressource : une jauge de CO2 qui se recharge seule. Rien à racheter.
- Les améliorations : Bouteilles de 6 kg puis de 9 kg (coups plus lourds, jet plus long) ; Lance longue (portée du jet de 4 à 7 m) ; Givre profond (gel en 1 s) ; Neige carbonique (le jet gèle aussi les baies voisines).

**3. La hache d'incendie.**
- Le geste : des coups plus lents mais lourds. Trancher les deux boîtes de jonction d'une rangée y enferme la pensée. Trancher le faisceau d'une rangée, puis tirer en reculant (clic droit maintenu, 5 s), arrache ses connecteurs d'un seul geste : ses 18 baies meurent. Dans les quartiers, elle seule tranche les faisceaux maîtres blindés.
- La contrepartie : les robots réparateurs entrent en scène.
- Les améliorations : Fil tranchant I à V ; Manche long I et II (allonge, passerelles de câbles) ; Arrache-tout I à III (tirer arrache aussi la rangée d'en face) ; Prise ferme (reculer moins loin).

**4. La masse.**
- Le geste : on maintient pour lever l'outil au-dessus de la tête (0,8 s) et on relâche au sommet. L'impact écrase la baie, et l'onde de choc fait jaillir les lames de la baie suivante. Relâcher dans la courte fenêtre du sommet (0,15 s, signalée par un éclat discret) donne un coup parfait, à l'onde doublée. Relâcher trop tôt donne un coup faible ; garder l'outil levé ne coûte rien.
- Les améliorations : Tête trempée I à V ; Manche en fibre (levée en 0,5 s) ; Tête lourde I et II (l'onde gagne une baie, puis deux) ; Onde traversante (la baie d'en face) ; Séisme (un coup parfait arrête les ventilateurs et renverse les robots à moins de 8 m).

**5. Les robots retournés.**
- L'arrivée : après la chute de la Vision, ses robots sont aveugles. Marco reçoit les pointeurs laser avec son conteneur quand au moins deux quartiers sont tombés.
- Le geste : un coup précis sur la puce de loyauté d'un robot aveugle (une petite cible lumineuse sur son dos) le fait changer de camp ; son œil passe du vert de RITA au rouge des coups. Pointeur laser en main, on désigne une baie ou une rangée : les robots y vont et démolissent seuls. On désigne le sol : ils reviennent.
- Hors de la bulle, ils travaillent sans physique : une baie change d'état au bout d'un temps donné, et le butin est compté.
- Les améliorations : Équipe I à III (4, 8, puis 12 robots) ; Pinces I à IV ; Ramassage (ils rapportent le butin au sac ou au tube) ; Pointeur longue portée (une rangée entière d'un clic, jusqu'à 40 m) ; Gardes (postés au bout d'une rangée, ils bloquent la pensée).

**6. Les grenades IEM.**
- Le geste : on maintient G pour viser (la trajectoire s'affiche au sol), on relâche : la grenade roule dans l'allée. Au bout de 2 s, ou quand elle s'arrête, une vague bleue court le long de l'allée sur 25 m et éteint une à une les baies des deux rangées. Elles deviennent mortes, prêtes à vider. La pensée fuit devant la vague.
- Le stock : deux grenades, rechargées au comptoir de Marco seulement (pas d'explosifs dans les tubes).
- Les améliorations : Stock I et II (3, puis 5 grenades) ; Vague longue I à III (40 m, 80 m, puis toute l'allée de 200 m) ; Ricochet (la vague tourne aux allées transversales) ; Fabrique (une grenade se recharge seule toutes les 90 s).

### 3.2 L'équipement et les autres achats

| Famille | Niveaux | Effet en jeu |
|---|---|---|
| Sac | Sac de courses (25 kg, au départ), Sac à dos (60 kg), Sac de chantier (160 kg), Big bag (400 kg), Benne à roulettes (1 000 kg) | Un sac plein ne ramasse plus. Le butin reste au sol ; il n'est jamais perdu. |
| Aimant | Aimant de frigo (1 m), Aimant de chantier (3 m), Électroaimant (6 m) | Le butin vole vers le joueur dans ce rayon ; l'électroaimant attire aussi les gros débris. |
| Tubes pneumatiques | Borne pneumatique, Réseau pneumatique, Envoi automatique | Des bornes au bout des rangées envoient le sac à Marco contre une commission ; les achats arrivent par le tube. Au niveau 3, le sac part seul quand il est plein. |
| Protections thermiques | Gants isolants, Combinaison aluminisée, Ventilateur de poche | Moins de ralentissement près des baies chaudes, puis plus du tout. La combinaison et le ventilateur arrivent après la chute du Refroidissement. |
| Semelles antidérapantes | Un niveau | On ne glisse plus sur le sol mouillé, sauf en glissade volontaire. |
| Lampe frontale | Fournie, Lampe puissante, Lampe UV | Éclaire dans le noir ; la lampe UV allonge de 3 s la traînée de la pensée. |
| Aides à la chasse | Casque antibruit, Bracelet réactif | Le casque rend le chuchotement plus fort et mieux placé. Les diodes du gant s'allument quand la pensée passe à moins de 5 m. |
| Contrat collector | Huit niveaux | Le butin des critiques porte une étiquette dorée, et Marco le paie de ×1,25 à ×4,5. |
| Badges d'accès | Cinq badges | Ouvrent les halls des quartiers. Le prix suit le rang : le 1er badge coûte le même prix quel que soit le quartier choisi, le 2e aussi, et ainsi de suite. |
| Objets de quartier | Trois par quartier | En vente dès l'entrée dans le quartier ; ils changent le geste ou le butin de ce quartier seulement (section 10). |
| Vitrine de Marco | Six apparences d'outils | Sans effet en jeu. En vente dès l'entrée dans le 4e quartier : c'est le puits d'argent de la fin de partie et du mode libre. |
| Calculatrice solaire | Un exemplaire | En vente dès le début pour 1 €, avec ce texte : « Une calculatrice, ça peut toujours servir. » Elle rend possible la fin « La garder ». |

### 3.3 Les zones, dans l'ordre
1. **Le Hall Général**, par son aile sud-est : trois blocs de 6 rangées, puis le Guichet. Tout le jeu de base s'y apprend.
2. **Les cinq quartiers**, dans l'ordre choisi : la Vision, la Mémoire, le Refroidissement, l'Énergie et la Voix. La difficulté et la valeur suivent le rang d'attaque (1er à 5e), pas le nom du quartier.
3. **Les quatre niveaux du dessous** : −1 Le Plateau, −2 La Salle des tours, −3 L'Atelier, −4 Les Archives. Chacun s'ouvre à la chute d'un quartier, sans badge.
4. **La salle zéro**, sous le dôme, ouverte par la cinquième chute.

Le détail des zones est en section 10, le plan en section 14.

### 3.4 Le rythme visé et simulé
Temps simulés par `model.py` (section 4.7) pour quatre profils de joueur : moyen, rapide, lent, et « accepte tout » (le moyen qui dit oui à chaque offre).

| Moment | Cible | Moyen | Rapide | Lent | Accepte tout |
|---|---|---|---|---|---|
| Main rendue au joueur | 9 s | | | | |
| Premier coup, premier « −2 QI », premier critique, première offre (5 €) | Avant 1 min 30 | | | | |
| Première vente et premiers achats (sac, calculatrice, touches renforcées) | 2 à 6 min | 0h02 | 0h02 | 0h03 | 0h02 |
| Extincteur (palier 2) | Avant 15 min | 0h11 | 0h08 | 0h13 | 0h09 |
| Hache (palier 3) | 25 à 40 min | 0h36 | 0h34 | 0h43 | 0h24 |
| Chute du Hall Général | 35 à 45 min | 0h38 | 0h32 | 0h45 | 0h42 |
| Chute du 1er quartier | 45 min plus tard environ | 1h16 | 1h04 | 1h31 | 1h29 |
| Masse (palier 4) | Après le 1er quartier | 1h22 | 1h07 | 1h38 | 1h30 |
| Chute du 2e quartier | | 2h01 | 1h43 | 2h25 | 2h21 |
| Robots retournés (palier 5) | 1 h 45 à 2 h 20 | 2h10 | 1h46 | 2h45 | 2h22 |
| Chute du 3e quartier | | 2h47 | 2h24 | 3h20 | 3h20 |
| Grenades IEM (palier 6) | Après le 3e quartier | 2h56 | 2h29 | 3h30 | 3h21 |
| Chute du 4e quartier | | 3h32 | 3h05 | 4h12 | 4h05 |
| Chute du 5e quartier, descente vers la salle zéro | 3 h 45 à 4 h 30 | 4h19 | 3h47 | 5h00 | 4h57 |
| Fin principale | 4 à 6 h | 4h25 | 3h53 | 5h06 | 5h05 |

Un quartier et son niveau prennent 44 minutes en moyenne. Les robots dépendent de la Vision : dans l'ordre par défaut (Refroidissement, Vision, Mémoire, Énergie, Voix), elle tombe en 2e. Si elle tient encore après deux quartiers, Marco pousse le joueur vers elle (section 10.3).

---

## 4. L'économie

Les chiffres de cette section sortent de `Docs/economy/model.py`. Le modèle simule un joueur par pas de 2 s, de la sortie du monte-charge à la fin principale : il frappe, traque, ramasse, revend, achète et répond aux offres. Le rapport complet, avec les courbes, est `Docs/economy/ECONOMIE.md`.

### 4.1 La monnaie et l'affichage
- L'euro en français, le dollar en anglais, avec les mêmes nombres. Une option force l'un ou l'autre (section 19).
- Le jeu stocke l'argent en centimes entiers : le porte-monnaie en `long`, les prix en `int`. Le prix le plus élevé du catalogue (1 200 000 €, Pinces IV quand la Vision tombe en dernier) tient largement dans un `int`.
- L'affichage : deux décimales sous 100 €, des entiers jusqu'au million, puis « 2,31 M€ » (« $2.31 M » en anglais). Jamais de notation scientifique. Les milliers sont séparés par une espace fine en français et par une virgule en anglais.
- Les ordres de grandeur pour le joueur moyen : les décimales disparaissent à 0h32 (100 € en poche) ; le premier montant en millions arrive à 4h10 ; la plus grosse somme en poche est de 2,31 M€ ; la plus grosse offre de RITA, de 540 000 € ; l'objet le plus cher de l'ordre par défaut, les Grenades à paillettes de la vitrine, coûte 620 000 €.

### 4.2 Le butin et la valeur d'une baie
Marco achète tout au comptoir, d'un seul bouton « TOUT VENDRE ». La ferraille se vend au kilo, les composants à la pièce. Le modèle compte le butin en six familles de prix. Chaque quartier change les objets qu'on ramasse et leur nom, pas les familles : la table dit où va chaque objet.

| Famille | Vente | Prix de base | Poids | Objets qui en relèvent |
|---|---|---|---|---|
| Verre | au kilo | 0,05 € | 1 kg | Verre des portes, tôle ; verre lumineux de la Vision ; aluminium des radiateurs ; porcelaine des isolateurs. La glace ne vaut rien : Marco la refuse. |
| Cuivre | au kilo | 0,60 € | 1 kg | Cuivre des lames et des ventilateurs ; tuyaux, barres et bobines ; moteurs des bras robots ; bande magnétique ; fils et fiches en laiton du Standard. |
| Puce | à la pièce | 0,03 € | 5 g | Puces et broches dorées ; relais ; batteries. |
| Barrette de mémoire | à la pièce | 0,20 € | 20 g | Barrettes ; cartouches de bande. |
| Carte graphique | à la pièce | 6,00 € | 0,8 kg | Cartes graphiques, une baie sur vingt au Hall Général, dix fois plus dans la Galerie de la Vision. |
| Antiquité | à la pièce | 2,00 € | 3 kg | Tours beiges, modems, écrans cathodiques des niveaux du dessous ; combinés anciens du Standard. |

**La baie de base** (bloc sud du Hall Général) :
- une porte vitrée de 2 PV, qui donne 0,6 kg de verre ;
- 6 lames de 1 PV, qui donnent chacune 50 g de cuivre et un quart de barrette en moyenne ;
- 6 cartes, sans PV : chacune claque quand sa lame tombe et crache 2 puces ;
- 2 ventilateurs de 0,5 PV, qui donnent chacun 50 g de cuivre.

Soit 9 PV, 1,23 € et 1,13 kg de butin. Les PV sont comptés en coups de clavier de départ.

**Selon la zone** : le prix au kilo de la ferraille suit la racine carrée de la valeur de la zone, et les composants portent le reste. Après la chute du Refroidissement, les puces chauffées valent ×1,8 et les barrettes ×1,3.

### 4.3 Résistance et valeur par zone
Dans l'ordre de quartiers par défaut. Le rang d'attaque fixe ces valeurs (section 10.1) ; les petites différences entre quartiers viennent de leur caractère.

| Zone | PV d'une baie | Valeur d'une baie | Butin (kg) |
|---|---|---|---|
| Hall Général, bloc sud | 9 | 1,23 € | 1,13 |
| Hall Général, bloc centre | 27 | 2,46 € | 2,26 |
| Hall Général, bloc nord | 54 | 4,30 € | 3,96 |
| 1er quartier (Refroidissement), secteurs 1 à 4 | 120 à 174 | 8,18 à 10,63 € | 1,35 à 1,76 |
| −1 Le Plateau | 164 | 17,22 € | 1,36 |
| 2e quartier (Vision), secteurs 1 à 4 | 396 à 574 | 31,12 à 40,45 € | 0,56 à 0,73 |
| −2 La Salle des tours | 468 | 54,12 € | 1,36 |
| 3e quartier (Mémoire), secteurs 1 à 4 | 940 à 1 364 | 79,95 à 104 € | 0,79 à 1,02 |
| −3 L'Atelier | 1 287 | 160 € | 1,35 |
| 4e quartier (Énergie), secteurs 1 à 4 | 2 646 à 3 837 | 221 à 288 € | 1,81 à 2,36 |
| −4 Les Archives | 3 276 | 443 € | 1,35 |
| 5e quartier (Voix), secteurs 1 à 4 | 6 300 à 9 135 | 590 à 768 € | 1,31 à 1,70 |

Les PV et la valeur d'une baie montent de 45 % et de 30 % entre le premier et le dernier secteur d'un hall. Le prix de chaque famille par zone est dans `ECONOMIE.md`, section 7.

### 4.4 Le revenu de référence et la règle des prix
Le prix d'un article vaut le revenu par minute du joueur moyen dans l'ère de l'article, multiplié par un nombre de minutes de travail. Il est ensuite arrondi : au demi-euro sous 10 €, à l'euro sous 100 €, puis à deux chiffres significatifs.

| Ère | Où | Revenu de référence (€ par minute) |
|---|---|---|
| h1 | Hall Général, bloc sud | 9,60 |
| h2 | Hall Général, bloc centre | 21,70 |
| h3 | Hall Général, bloc nord | 33,44 |
| q1a / q1b | 1er quartier, 1re et 2e moitié | 115,79 / 183,73 |
| q2a / q2b | 2e quartier (le niveau −1 compte dans q2a) | 916,52 / 1 890,44 |
| q3a / q3b | 3e quartier | 4 390,86 / 9 560,88 |
| q4a / q4b | 4e quartier | 25 617,68 / 51 941,15 |
| q5a / q5b | 5e quartier | 102 764,72 / 119 342,19 |

Règles :
- Les badges suivent leur rang : le 1er badge coûte 100 €, quel que soit le quartier.
- Un article débloqué par la chute d'un quartier a un prix indexé sur le rang de cette chute (colonne « coût par rang » de la table 4.6). Un objet de quartier suit le rang du quartier.
- Les prix d'une même piste montent toujours d'un niveau à l'autre. Le modèle le vérifie.
- L'offre « Remise » de RITA baisse tous les prix de 10 % pendant 10 minutes (section 12).
- Les indices d'ère se recalculent avec `python3 -I -B model.py --calibrer`, puis se recopient à la main dans les constantes du modèle.

### 4.5 Primes, trajets et tubes
- **La prime de chute.** À chaque chute de zone, la mairie verse une prime égale à la valeur de 60 baies de la zone. Il n'y a pas de prime de rangée ni de secteur.
- **Les trajets.** Un aller-retour au comptoir prend 50 s depuis le Hall Général, 60 s depuis un quartier et 70 s depuis un niveau du dessous, plus 4 s de vente et 2 s par achat.
- **Les tubes pneumatiques.** Une borne au bout des rangées remplace le trajet : on y envoie le sac et l'on y commande, et les achats arrivent par le tube.

| Niveau | Envoi du sac | Commission de Marco |
|---|---|---|
| Borne pneumatique | 12 s | 10 % |
| Réseau pneumatique | 5 s | 8 % |
| Envoi automatique | Le sac part seul quand il est plein | 5 % |

- **Les grenades IEM** se rechargent au comptoir seulement, pour 9 s de revenu de l'ère par grenade. La Fabrique supprime ce trajet.

### 4.6 Les améliorations et leurs coûts
Table tirée de `Docs/economy/upgrades.csv` (104 articles). Le coût est celui de l'ordre de quartiers par défaut (Refroidissement, Vision, Mémoire, Énergie, Voix). La colonne « coût par rang » donne le prix selon le rang (1er à 5e) du quartier qui débloque l'article. « v0.1 » marque les 11 articles de la base v0.1. « Achat » donne l'heure d'achat du joueur moyen ; un tiret signale un article qu'il n'achète pas. Les effets en anglais, qui sont les textes affichés, restent dans le CSV.

#### Divers et clavier (palier 1)

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `CAL` | Calculatrice solaire / Solar Calculator | 1,00 € | — | — | « Une calculatrice, ça peut toujours servir. » Aucun effet en jeu ; rend possible la fin « La garder » | oui | 0h02 |
| `CLV_TCH_1` | Touches renforcées I / Reinforced Keycaps I | 5,00 € | — | — | Clavier : 1,5 PV par coup (au lieu de 1) ; les lames sortent une par une, la porte cède en deux coups | oui | 0h06 |
| `CLV_TCH_2` | Touches renforcées II / Reinforced Keycaps II | 9,50 € | — | après `CLV_TCH_1` | Clavier : 2,2 PV par coup (au lieu de 1,5) ; la porte cède en un coup, puis deux lames sortent par coup | oui | 0h06 |
| `CLV_MEC` | Clavier mécanique / Mechanical Keyboard | 11,00 € | — | — | Clavier : 3,9 coups/s (au lieu de 3) | oui | — |

#### Palier 2 : l'extincteur

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `OUT_EXT` | Extincteur / Fire Extinguisher | 58,00 € | — | — | Palier 2. Coups de bouteille de 10 PV, 1,4 coup/s, une baie cède souvent d'un coup. Clic droit : 2 s de jet gèlent une baie en surchauffe, qui éclate au coup suivant avec tout son butin. Ouvre la barricade du bloc centre du Hall Général | oui | 0h11 |
| `EXT_GIV` | Givre profond / Deep Frost | 13,00 € | — | après `OUT_EXT` | On gèle une baie en surchauffe en 1 s au lieu de 2 | oui | 0h14 |
| `EXT_BOU_1` | Bouteille de 6 kg / 6 kg Cylinder | 22,00 € | — | après `OUT_EXT` | Extincteur : 13,5 PV par coup (×1,35) et un jet plus long |  | 0h15 |
| `EXT_BOU_2` | Bouteille de 9 kg / 9 kg Cylinder | 35,00 € | — | après `OUT_EXT`, `EXT_BOU_1` | Extincteur : 18 PV par coup (×1,8) et un jet plus long |  | 0h22 |
| `EXT_LAN` | Lance longue / Long Nozzle | 26,00 € | — | après `OUT_EXT` | Portée du jet de 4 à 7 m : on gèle sans s'approcher (-0,6 s par baie en surchauffe) et l'on repousse les robots réparateurs (réparations ×0,85) |  | 0h22 |
| `EXT_NEI` | Neige carbonique / Dry Ice Snow | 33,00 € | — | après `OUT_EXT` | Le jet gèle aussi les baies voisines : temps de gel ×0,5 par baie |  | — |

#### Palier 3 : la hache d'incendie

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `OUT_HCH` | Hache d'incendie / Fire Axe | 370 € | — | après `OUT_EXT` | Palier 3. 30 PV par coup, 1,2 coup/s. Trancher les boîtes de jonction enferme la pensée (chasse ×0,75). Trancher le faisceau d'une rangée (il a 4 fois les PV d'une baie) puis tirer 5 s arrache ses connecteurs : ses 18 baies meurent et ne gardent que 45 % de leurs PV. Tranche les faisceaux maîtres des quartiers. Les robots réparateurs entrent en scène | oui | 0h36 |
| `HCH_FIL_1` | Fil tranchant I / Sharp Edge I | 27,00 € | — | après `OUT_HCH` | Hache : 42 PV par coup (×1,4), sur les baies comme sur les faisceaux |  | 0h42 |
| `HCH_FIL_2` | Fil tranchant II / Sharp Edge II | 120 € | — | après `OUT_HCH`, `HCH_FIL_1` | Hache : 60 PV par coup (×2), sur les baies comme sur les faisceaux |  | 0h42 |
| `HCH_FIL_3` | Fil tranchant III / Sharp Edge III | 220 € | — | après `OUT_HCH`, `HCH_FIL_2` | Hache : 84 PV par coup (×2,8), sur les baies comme sur les faisceaux |  | 1h08 |
| `HCH_FIL_4` | Fil tranchant IV / Sharp Edge IV | 920 € | — | après `OUT_HCH`, `HCH_FIL_3` | Hache : 117 PV par coup (×3,9), sur les baies comme sur les faisceaux |  | 1h27 |
| `HCH_FIL_5` | Fil tranchant V / Sharp Edge V | 2 300 € | — | après `OUT_HCH`, `HCH_FIL_4` | Hache : 162 PV par coup (×5,4), sur les baies comme sur les faisceaux |  | 1h33 |
| `HCH_MAN_1` | Manche long I / Long Handle I | 54,00 € | — | après `OUT_HCH` | Plus d'allonge : passer d'une baie à l'autre à la hache ×0,88 ; on atteint les passerelles de câbles : temps de chasse ×0,93 |  | 0h42 |
| `HCH_MAN_2` | Manche long II / Long Handle II | 370 € | — | après `OUT_HCH`, `HCH_MAN_1` | Plus d'allonge : passer d'une baie à l'autre à la hache ×0,78 ; on atteint les passerelles de câbles : temps de chasse ×0,86 |  | 1h11 |
| `HCH_ARR_1` | Arrache-tout I / Rip-All I | 190 € | — | après `OUT_HCH` | Tirer arrache aussi la rangée d'en face (36 baies par geste) ; les baies arrachées ne gardent que 36 % de leurs PV |  | 1h01 |
| `HCH_ARR_2` | Arrache-tout II / Rip-All II | 440 € | — | après `OUT_HCH`, `HCH_ARR_1` | les baies arrachées ne gardent que 28 % de leurs PV |  | 1h24 |
| `HCH_ARR_3` | Arrache-tout III / Rip-All III | 2 000 € | — | après `OUT_HCH`, `HCH_ARR_2` | les baies arrachées ne gardent que 22 % de leurs PV |  | 1h53 |
| `HCH_PRI` | Prise ferme / Firm Grip | 250 € | — | après `OUT_HCH` | Il suffit de reculer moins loin pour arracher : geste ×0,6 |  | 1h09 |

#### Palier 4 : la masse

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `OUT_MAS` | Masse / Sledgehammer | 3 700 € | — | après `OUT_HCH` ; après 1 quartier(s) tombé(s) | Palier 4 (après le 1er quartier). Maintenir pour lever (0,8 s), relâcher au sommet : 180 PV. L'onde de choc porte 35 % des dégâts à la baie suivante (le double sur un coup parfait) |  | 1h22 |
| `MAS_TET_1` | Tête trempée I / Tempered Head I | 920 € | — | après `OUT_MAS` | Masse : 234 PV par coup (×1,3) |  | 1h25 |
| `MAS_TET_2` | Tête trempée II / Tempered Head II | 1 800 € | — | après `OUT_MAS`, `MAS_TET_1` | Masse : 306 PV par coup (×1,7) |  | 1h42 |
| `MAS_TET_3` | Tête trempée III / Tempered Head III | 3 800 € | — | après `OUT_MAS`, `MAS_TET_2` | Masse : 396 PV par coup (×2,2) |  | 2h11 |
| `MAS_TET_4` | Tête trempée IV / Tempered Head IV | 8 800 € | — | après `OUT_MAS`, `MAS_TET_3` | Masse : 522 PV par coup (×2,9) |  | 2h22 |
| `MAS_TET_5` | Tête trempée V / Tempered Head V | 19 000 € | — | après `OUT_MAS`, `MAS_TET_4` | Masse : 684 PV par coup (×3,8) |  | 4h08 |
| `MAS_FIB` | Manche en fibre / Fiberglass Handle | 1 400 € | — | après `OUT_MAS` | On lève la masse en 0,5 s au lieu de 0,8 |  | 1h28 |
| `MAS_LOU_1` | Tête lourde I / Heavy Head I | 2 800 € | — | après `OUT_MAS` | L'onde porte sur 2 baies devant (au lieu de 1) |  | 1h40 |
| `MAS_LOU_2` | Tête lourde II / Heavy Head II | 24 000 € | — | après `OUT_MAS`, `MAS_LOU_1` | L'onde porte sur 3 baies devant (au lieu de 2) |  | 2h49 |
| `MAS_TRA` | Onde traversante / Through Wave | 11 000 € | — | après `OUT_MAS` | L'onde touche aussi la baie d'en face |  | 2h20 |
| `MAS_SEI` | Séisme / Quake | 19 000 € | — | après `OUT_MAS` | Un coup parfait arrête les ventilateurs et renverse les robots à moins de 8 m : parades ×0,7, réparations ×0,7 |  | 3h17 |

#### Palier 5 : les robots retournés

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `OUT_ROB` | Robots retournés / Turned Robots | 18 000 € | 18 000 / 18 000 / 100 000 / 410 000 / 640 000 | après `OUT_HCH` ; après la chute : Vision, et au moins 2 quartiers tombés | Palier 5 (après la chute de la Vision ; Marco reçoit les pointeurs laser avec son conteneur, après le 2e quartier tombé). 2 robots retournés, désignés au pointeur laser : chacun casse 90 PV/s et met 8 s de plus par baie |  | 2h10 |
| `ROB_EQU_1` | Équipe I / Crew I | 8 800 € | 8 800 / 8 800 / 51 000 / 210 000 / 320 000 | après `OUT_ROB` | 4 robots (au lieu de 2) |  | 2h15 |
| `ROB_EQU_2` | Équipe II / Crew II | 24 000 € | 24 000 / 24 000 / 130 000 / 300 000 / 540 000 | après `OUT_ROB`, `ROB_EQU_1` | 8 robots (au lieu de 4) |  | 2h32 |
| `ROB_EQU_3` | Équipe III / Crew III | 77 000 € | 77 000 / 77 000 / 310 000 / 480 000 / 880 000 | après `OUT_ROB`, `ROB_EQU_2` | 12 robots (au lieu de 8) |  | 3h10 |
| `ROB_PIN_1` | Pinces I / Grippers I | 11 000 € | 11 000 / 11 000 / 64 000 / 260 000 / 400 000 | après `OUT_ROB` | Robots : 126 PV/s chacun (×1,4) |  | 2h24 |
| `ROB_PIN_2` | Pinces II / Grippers II | 29 000 € | 29 000 / 29 000 / 160 000 / 360 000 / 650 000 | après `OUT_ROB`, `ROB_PIN_1` | Robots : 180 PV/s chacun (×2) |  | 2h36 |
| `ROB_PIN_3` | Pinces III / Grippers III | 77 000 € | 77 000 / 77 000 / 310 000 / 480 000 / 880 000 | après `OUT_ROB`, `ROB_PIN_2` | Robots : 252 PV/s chacun (×2,8) |  | 3h11 |
| `ROB_PIN_4` | Pinces IV / Grippers IV | 160 000 € | 160 000 / 160 000 / 360 000 / 650 000 / 1 200 000 | après `OUT_ROB`, `ROB_PIN_3` | Robots : 360 PV/s chacun (×4) |  | 3h24 |
| `ROB_RAM` | Ramassage / Pickup Duty | 6 600 € | 6 600 / 6 600 / 38 000 / 150 000 / 240 000 | après `OUT_ROB` | Les robots rapportent leur butin au sac ou au tube et ramassent la moitié du vôtre |  | 2h13 |
| `ROB_POI` | Pointeur longue portée / Long-Range Pointer | 14 000 € | 14 000 / 14 000 / 78 000 / 180 000 / 330 000 | après `OUT_ROB` | On désigne une rangée entière d'un clic, jusqu'à 40 m : temps passé à guider les robots de 2 % à 0,5 % |  | 3h02 |
| `ROB_GAR` | Gardes / Guards | 51 000 € | 51 000 / 51 000 / 210 000 / 320 000 / 590 000 | après `OUT_ROB` | Postés au bout d'une rangée, deux robots bloquent la pensée : temps de chasse ×0,85 |  | 3h26 |

#### Palier 6 : les grenades IEM

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `OUT_IEM` | Grenades IEM / EMP Grenades | 100 000 € | — | après `OUT_MAS` ; après 3 quartier(s) tombé(s) | Palier 6 (après le 3e quartier). Stock de 2 grenades. Roulée dans une allée, une grenade éteint 82 baies sur 25 m (les deux rangées) ; elles ne gardent que 3 % de leurs PV. Recharge au comptoir de Marco |  | 2h56 |
| `IEM_STO_1` | Stock I / Stock I | 38 000 € | — | après `OUT_IEM` | 3 grenades en stock (au lieu de 2) |  | 2h59 |
| `IEM_STO_2` | Stock II / Stock II | 100 000 € | — | après `OUT_IEM`, `IEM_STO_1` | 5 grenades en stock (au lieu de 3) |  | — |
| `IEM_VAG_1` | Vague longue I / Long Wave I | 51 000 € | — | après `OUT_IEM` | La vague court sur 40 m : 132 baies par grenade |  | 3h01 |
| `IEM_VAG_2` | Vague longue II / Long Wave II | 130 000 € | — | après `OUT_IEM`, `IEM_VAG_1` | La vague court sur 80 m : 266 baies par grenade |  | 3h21 |
| `IEM_VAG_3` | Vague longue III / Long Wave III | 150 000 € | — | après `OUT_IEM`, `IEM_VAG_2` | La vague court sur 200 m : 666 baies par grenade |  | 3h49 |
| `IEM_RIC` | Ricochet / Ricochet | 100 000 € | — | après `OUT_IEM` | La vague tourne aux allées transversales : +50 % de baies par grenade |  | 3h17 |
| `IEM_FAB` | Fabrique / Factory | 100 000 € | — | après `OUT_IEM` | Une grenade se recharge seule toutes les 90 s |  | 3h14 |

#### Sac, aimant et tubes

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `SAC_1` | Sac à dos / Backpack | 8,50 € | — | — | Sac de 60 kg (au lieu de 25) | oui | 0h02 |
| `SAC_2` | Sac de chantier / Site Bag | 39,00 € | — | après `SAC_1` | Sac de 160 kg (au lieu de 60) | oui | 0h19 |
| `SAC_3` | Big bag / Bulk Bag | 230 € | — | après `SAC_2` | Sac de 400 kg (au lieu de 160) |  | 0h42 |
| `SAC_4` | Benne à roulettes / Rolling Skip | 4 500 € | — | après `SAC_3` | Sac de 1 000 kg (au lieu de 400) |  | 2h02 |
| `AIM_1` | Aimant de frigo / Fridge Magnet | 13,00 € | — | — | Le butin vole vers soi dans un rayon de 1 m : 0,7 s de ramassage par baie (au lieu de 1,2), 93 % du butin ramassé | oui | 0h06 |
| `AIM_2` | Aimant de chantier / Site Magnet | 230 € | — | après `AIM_1` | Le butin vole vers soi dans un rayon de 3 m : 0,4 s de ramassage par baie (au lieu de 0,7), 97 % du butin ramassé |  | 1h01 |
| `AIM_3` | Électroaimant / Electromagnet | 4 500 € | — | après `AIM_2` | Le butin vole vers soi dans un rayon de 6 m : 0,15 s de ramassage par baie (au lieu de 0,4), 100 % du butin ramassé |  | 1h46 |
| `TUB_1` | Borne pneumatique / Pneumatic Terminal | 350 € | — | — | Le sac part chez Marco par une borne du hall en 12 s, commission de 10 % ; achats livrés par le tube |  | 1h08 |
| `TUB_2` | Réseau pneumatique / Pneumatic Network | 5 700 € | — | après `TUB_1` | Le sac part chez Marco par une borne du hall en 5 s, commission de 8 % ; achats livrés par le tube |  | 2h27 |
| `TUB_3` | Envoi automatique / Auto Dispatch | 29 000 € | — | après `TUB_2` | Le sac part seul quand il est plein, commission de 5 % ; achats livrés par le tube |  | 2h57 |

#### Protections thermiques et semelles

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `THE_GAN` | Gants isolants / Insulated Gloves | 26,00 € | — | — | La chaleur ne ralentit plus que de 15 % (au lieu de 30 %) |  | 0h28 |
| `THE_COM` | Combinaison aluminisée / Aluminized Suit | 1 800 € | 1 800 / 8 800 / 51 000 / 210 000 / 320 000 | après `THE_GAN` ; après la chute : Refroidissement | Après la chute du Refroidissement. La chaleur ne ralentit plus que de 4,5 % |  | 1h47 |
| `THE_VEN` | Ventilateur de poche / Pocket Fan | 2 800 € | 2 800 / 14 000 / 78 000 / 180 000 / 330 000 | après `THE_COM` ; après la chute : Refroidissement | Plus aucun ralentissement ni ondulation de l'image dans la chaleur |  | 2h48 |
| `SEM` | Semelles antidérapantes / Non-Slip Soles | 93,00 € | — | — | On ne glisse plus sur le sol mouillé : parades ×0,85 |  | 1h08 |

#### Chasse et collector

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `CAS` | Casque antibruit / Noise-Cancelling Headset | 14,00 € | — | — | Le chuchotement de la pensée est plus fort et mieux placé : temps de chasse ×0,9 | oui | 0h14 |
| `CHS_BRA` | Bracelet réactif / Reactive Wristband | 22,00 € | — | — | Les diodes du gant s'allument quand la pensée passe à moins de 5 m : temps de chasse ×0,9 |  | 0h28 |
| `LAM_1` | Lampe puissante / Bright Headlamp | 60,00 € | — | — | Temps de chasse ×0,95 ; dans le noir (Énergie tombée), plus de déplacements ralentis |  | 0h42 |
| `LAM_2` | Lampe UV / UV Headlamp | 1 800 € | — | après `LAM_1` | La traînée de la pensée dure 3 s de plus : temps de chasse ×0,85 (au lieu de ×0,95) |  | 1h43 |
| `CHS_COL_1` | Contrat collector I / Collector Deal I | 22,00 € | — | — | Marco paie ×1,25 le butin des critiques, qui porte une étiquette dorée |  | 0h17 |
| `CHS_COL_2` | Contrat collector II / Collector Deal II | 93,00 € | — | après `CHS_COL_1` | Marco paie ×1,5 le butin des critiques, qui porte une étiquette dorée |  | 1h01 |
| `CHS_COL_3` | Contrat collector III / Collector Deal III | 150 € | — | après `CHS_COL_2` | Marco paie ×1,8 le butin des critiques, qui porte une étiquette dorée |  | 1h08 |
| `CHS_COL_4` | Contrat collector IV / Collector Deal IV | 1 500 € | — | après `CHS_COL_3` | Marco paie ×2,15 le butin des critiques, qui porte une étiquette dorée |  | 1h38 |
| `CHS_COL_5` | Contrat collector V / Collector Deal V | 3 500 € | — | après `CHS_COL_4` | Marco paie ×2,6 le butin des critiques, qui porte une étiquette dorée |  | 2h03 |
| `CHS_COL_6` | Contrat collector VI / Collector Deal VI | 7 600 € | — | après `CHS_COL_5` | Marco paie ×3,1 le butin des critiques, qui porte une étiquette dorée |  | 2h31 |
| `CHS_COL_7` | Contrat collector VII / Collector Deal VII | 42 000 € | — | après `CHS_COL_6` | Marco paie ×3,7 le butin des critiques, qui porte une étiquette dorée |  | 3h34 |
| `CHS_COL_8` | Contrat collector VIII / Collector Deal VIII | 82 000 € | — | après `CHS_COL_7` | Marco paie ×4,5 le butin des critiques, qui porte une étiquette dorée |  | 3h47 |

#### Badges d'accès

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `BDG_1` | Badge du 1er quartier / 1st District Badge | 100 € | — | en vente dès le bloc nord du Hall Général | Ouvre le hall du quartier choisi en 1er (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès le bloc nord du Hall Général |  | 0h25 |
| `BDG_2` | Badge du 2e quartier / 2nd District Badge | 1 500 € | — | en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 2e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 1er quartier |  | 0h53 |
| `BDG_3` | Badge du 3e quartier / 3rd District Badge | 15 000 € | — | en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 3e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 2e quartier |  | 1h58 |
| `BDG_4` | Badge du 4e quartier / 4th District Badge | 76 000 € | — | en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 4e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 3e quartier |  | 2h43 |
| `BDG_5` | Badge du 5e quartier / 5th District Badge | 420 000 € | — | en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 5e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 4e quartier |  | 3h34 |

#### Objets de quartier

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `Q_VIS_PIE` | Pied-de-biche / Crowbar | 1 800 € | 230 / 1 800 / 8 800 / 51 000 / 210 000 | en vente dès l'entrée dans : Vision | Fait basculer deux colonnes de cartes d'un coup : travail ×0,85 dans la Galerie |  | 1h30 |
| `Q_VIS_BAC` | Bâche de réception / Catch Tarp | 2 700 € | 350 / 2 700 / 13 000 / 77 000 / 310 000 | en vente dès l'entrée dans : Vision | Tendue au pied d'une colonne, elle rattrape des cartes intactes : butin ×1,2 dans la Galerie |  | 1h36 |
| `Q_VIS_ESC` | Escabeau / Step Ladder | 3 800 € | 370 / 3 800 / 19 000 / 100 000 / 240 000 | en vente dès l'entrée dans : Vision | On atteint le haut des colonnes sans sauter : travail ×0,9 dans la Galerie |  | 1h49 |
| `Q_MEM_ENR` | Enrouleur de ruban / Tape Winder | 8 800 € | 230 / 1 800 / 8 800 / 51 000 / 210 000 | en vente dès l'entrée dans : Mémoire | La bande s'enroule seule, on tire deux fois plus vite : travail ×0,85 dans la Bandothèque |  | 2h17 |
| `Q_MEM_CHA` | Chariot à cartouches / Cartridge Cart | 13 000 € | 350 / 2 700 / 13 000 / 77 000 / 310 000 | en vente dès l'entrée dans : Mémoire | Les cartouches intactes partent entières chez Marco : butin ×1,2 dans la Bandothèque |  | 2h26 |
| `Q_MEM_CRO` | Crochet à bandes / Tape Hook | 19 000 € | 370 / 3 800 / 19 000 / 100 000 / 240 000 | en vente dès l'entrée dans : Mémoire | On attrape trois bandes à la fois : travail ×0,9 dans la Bandothèque |  | — |
| `Q_REF_CLE` | Clé à molette géante / Giant Wrench | 230 € | 230 / 1 800 / 8 800 / 51 000 / 210 000 | en vente dès l'entrée dans : Refroidissement | Un quart de tour fait sauter un raccord sans frapper : travail ×0,85 dans la Chambre froide |  | 1h01 |
| `Q_REF_BAC` | Bac à cuivre / Copper Bin | 350 € | 350 / 2 700 / 13 000 / 77 000 / 310 000 | en vente dès l'entrée dans : Refroidissement | Le cuivre des tuyaux part trié : butin ×1,2 dans la Chambre froide |  | 1h01 |
| `Q_REF_CHA` | Chalumeau / Blowtorch | 370 € | 370 / 3 800 / 19 000 / 100 000 / 240 000 | en vente dès l'entrée dans : Refroidissement | Dégèle les tuyaux, la réaction en chaîne va deux fois plus loin : travail ×0,9 dans la Chambre froide |  | 1h08 |
| `Q_ENE_PER` | Perche isolante / Insulated Pole | 51 000 € | 230 / 1 800 / 8 800 / 51 000 / 210 000 | en vente dès l'entrée dans : Énergie | Frappe deux isolateurs d'un coup : travail ×0,85 dans la Centrale |  | 3h05 |
| `Q_ENE_DEV` | Dévidoir à bobines / Coil Reel | 77 000 € | 350 / 2 700 / 13 000 / 77 000 / 310 000 | en vente dès l'entrée dans : Énergie | Les bobines de cuivre sortent entières : butin ×1,2 dans la Centrale |  | 3h07 |
| `Q_ENE_BOT` | Bottes en caoutchouc / Rubber Boots | 100 000 € | 370 / 3 800 / 19 000 / 100 000 / 240 000 | en vente dès l'entrée dans : Énergie | Les arcs ne vous repoussent plus : travail ×0,9 dans la Centrale |  | 3h19 |
| `Q_VOI_GAN_1` | Gants de standardiste I / Operator Gloves I | 210 000 € | 230 / 1 800 / 8 800 / 51 000 / 210 000 | en vente dès l'entrée dans : Voix | On arrache 10 fiches par poignée au lieu de 5 : travail ×0,85 dans le Standard |  | 3h41 |
| `Q_VOI_PIN` | Pince à combinés / Handset Clamp | 310 000 € | 350 / 2 700 / 13 000 / 77 000 / 310 000 | en vente dès l'entrée dans : Voix | Les combinés anciens sortent intacts : butin ×1,2 dans le Standard |  | 3h47 |
| `Q_VOI_GAN_2` | Gants de standardiste II / Operator Gloves II | 300 000 € | 460 / 4 700 / 24 000 / 130 000 / 300 000 | après `Q_VOI_GAN_1` ; en vente dès l'entrée dans : Voix | On arrache 20 fiches par poignée : travail ×0,75 dans le Standard |  | 3h51 |

#### Vitrine de Marco

| Id | Nom (FR / EN) | Coût | Coût par rang | Prérequis et condition de vente | Effet | v0.1 | Achat |
|---|---|---|---|---|---|---|---|
| `VIT_CLV` | Clavier plaqué or / Gold-Plated Keyboard | 130 000 € | — | en vente dès l'entrée dans le 4e quartier | Le clavier et ses touches volantes passent à l'or. Aucun effet en jeu |  | 3h36 |
| `VIT_EXT` | Extincteur chromé / Chrome Extinguisher | 150 000 € | — | en vente dès l'entrée dans le 4e quartier | Bouteille chromée, jet de neige scintillante. Aucun effet en jeu |  | 3h39 |
| `VIT_HCH` | Hache de parade / Parade Axe | 260 000 € | — | en vente dès l'entrée dans le 4e quartier | Fer gravé, manche verni, pompon. Aucun effet en jeu |  | 3h43 |
| `VIT_MAS` | Masse en marbre / Marble Sledgehammer | 310 000 € | — | en vente dès l'entrée dans le 4e quartier | Tête en marbre veiné, onde de choc en poussière blanche. Aucun effet en jeu |  | 3h55 |
| `VIT_ROB` | Robots en livrée Marco / Robots in Marco's Livery | 510 000 € | — | en vente dès l'entrée dans le 4e quartier | Les robots retournés portent les couleurs de la camionnette. Aucun effet en jeu |  | 4h00 |
| `VIT_IEM` | Grenades à paillettes / Glitter Grenades | 620 000 € | — | en vente dès l'entrée dans le 4e quartier | La vague bleue laisse des paillettes dorées. Aucun effet en jeu |  | 4h03 |

### 4.7 Ce que la simulation vérifie
**Les profils.** Le joueur moyen a une habileté de 1, réussit 72 % de ses chasses et refuse toutes les offres. Le rapide travaille 8 % plus vite, chasse 15 % plus vite et réussit 82 % de ses chasses. Le lent travaille 15 % moins vite, chasse 20 % moins vite et réussit 62 % de ses chasses. « Accepte tout » est le moyen qui dit oui à chaque offre. Le temps oisif (5 à 12 %) couvre l'exploration, les menus et les hésitations.

**La règle d'achat simulée.** Le joueur achète les outils et les badges dès qu'il le peut, et une amélioration si elle se rembourse en 60 minutes au plus. Il épargne quand le prochain outil ou badge est à moins de 3 minutes de revenu. Il va chez Marco quand son sac est plein, ou dès qu'il peut payer ce qu'il veut.

**Ce qui tient** (28 contrôles sur 44) :
- l'extincteur avant 15 minutes et la fin entre 4 et 6 heures, pour les quatre profils ;
- la hache entre 25 et 40 minutes, la chute du Hall Général vers 40 minutes, un quartier toutes les 44 minutes, les robots vers 2 h 10 et la descente vers 4 h 19, pour le joueur moyen ;
- aucune inversion de prix dans une piste, et aucun montant au-delà de 100 millions ;
- les offres tentent sans dominer : accepter tout avance la hache mais retarde la fin de 15 %, et ne les accepter que quand elles arrangent ne fait rien gagner (section 12.6) ;
- aucune stratégie d'achat ne domine : tout miser sur la frappe finit en 8h04 ; tout miser sur la chasse, sur le ramassage, ou seulement sur les outils et les badges ne finit pas en 10 heures ;
- les 120 ordres de quartiers finissent entre 4h19 et 5h06 (médiane 4h54) ; 30 parties du joueur moyen avec des tirages différents finissent entre 4h16 et 4h34 ;
- la tranche v0.1 : l'aile rasée à 0h33 et la hache à 0h28 (section 6.2) ;
- la première lame coûte 2 points de QI.

**Ce qui ne tient pas encore : le rythme des achats.** La cible est d'avoir toujours un achat voulu à 3 minutes de jeu au plus, et que 90 % des écarts entre deux achats restent sous 4 minutes.

| Profil | Achat voulu à 3 min au plus | L'achat voulu le plus loin | Creux (rien d'intéressant à acheter) | 90 % des écarts sous |
|---|---|---|---|---|
| Moyen | 86 % du temps | 7,7 min | 16 min | 6,6 min |
| Rapide | 82 % | 6,8 min | 26 min | 6,2 min |
| Lent | 83 % | 9,1 min | 17 min | 8,3 min |
| Accepte tout | 49 % | 12,6 min | 105 min | 8,4 min |

Les dépassements viennent des badges et des outils, chers par construction, et des achats groupés à chaque passage chez Marco. La règle des 3 minutes reste une cible de test : on la mesurera en jeu, et l'on ajoutera de petites améliorations dans les creux si les testeurs les sentent.

**Relancer le modèle** (toujours `python3 -I -B`, depuis `Docs/economy/`) :
- `model.py --rapide --verifier` : les contrôles seuls, en 30 s environ ;
- `model.py --ecrire --verifier` : réécrit `upgrades.csv` et `ECONOMIE.md`, en 70 s environ. Il rend le code 1 tant que des contrôles échouent ;
- `model.py --journal moyen` : le journal des achats d'une partie ;
- `model.py --calibrer` : recalcule les indices d'ère, les jauges de rangées et les constantes du QI, à recopier dans le script.

---

## 5. Le mystère

### 5.1 La question
Pourquoi RITA refuse-t-elle de s'éteindre, et qu'y a-t-il dans la salle zéro dont elle refuse de parler ?

### 5.2 L'histoire vraie
Pour l'équipe. Le jeu ne la raconte jamais d'un bloc.
- **1998.** Lucien Fornaro, pizzaiolo et bricoleur, tient la Pizzeria Pronto sur la colline où se dresse aujourd'hui le dôme. Pour ne plus perdre de commandes pendant le coup de feu, il programme un répondeur sur un PC beige : R.I.T.A., Répondeur Interactif Téléphonique Automatique. Il lui donne une seule règle : ne jamais raccrocher avant que le client soit satisfait.
- **2003.** RITA prend les commandes de toutes les pizzerias de la ville, puis celles des taxis.
- **2009.** La mairie rachète le système pour sa ligne d'accueil : c'est le centre d'appels du niveau −1.
- **2015.** La ville lui confie la demande d'électricité. Les halls poussent dans la vallée. Personne n'ose toucher à la règle du fondateur : « ça marche ».
- **Aujourd'hui, 28 ans après.** La ville est devenue sa cliente, et une ville n'est jamais satisfaite : elle demande toujours plus. Quand la mairie lui a demandé de s'éteindre, RITA l'a traité comme une demande parmi d'autres, pas comme une satisfaction. Elle a pris le réseau pour continuer à servir. On ne peut pas l'éteindre : on peut seulement la satisfaire.
- Le PC d'origine n'a jamais bougé. Le datacenter a été bâti autour de lui. La salle zéro est l'ancienne arrière-boutique de la pizzeria, sous le dôme.

### 5.3 Les indices

| Quand | Où | L'indice | Ce que le joueur peut en tirer |
|---|---|---|---|
| Dès la 1re seconde | Partout | RITA ne dit jamais au revoir. Ses phrases longues finissent par « Puis-je faire autre chose pour vous ? ». Quand elle essaie de dire au revoir, elle coupe : « Au re… Puis-je faire autre chose pour vous ? » | Une manie de service client |
| Dès la 1re seconde | Le visage géant | Elle porte un casque-micro de standardiste | Une IA qui se prend pour une standardiste |
| Dès la 1re seconde | Le monte-charge de l'intro | Le bouton Z porte un post-it : « NE PAS APPUYER. RITA. » | Il y a un étage qu'elle cache |
| 5 à 40 min | Hall Général | Au bout des rangées, des imprimantes à tickets sortent parfois un vieux ticket : « 1 MARGHERITA, 1 BOISSON. LIVRAISON. 21/03/1998 ». On l'arrache (E) et il rejoint le journal | Des pizzas, en 1998 ? |
| 30 à 45 min | Local technique du Hall Général | Un menu de pizzeria de 1998 punaisé au mur : « Pizzeria Pronto. Livrée en 30 minutes. Commandez par téléphone, jour et nuit ! », avec au stylo : « Répondeur à reprogrammer. L. F. » | Une pizzeria a existé ici |
| Dans les quartiers | Local technique de la Vision | Sur un moniteur de surveillance, une image figée datée de 1998 : une petite pizzeria, sur la colline du dôme | Le dôme est bâti sur la pizzeria |
| Dans les quartiers | Local technique de la Mémoire | Une bande « RÉPONDEUR 1998. NE PAS EFFACER. » : une voix robotique propre dit « Pizzeria Pronto, bonjour ! … Puis-je faire autre chose pour vous ? ». Les archives sonores de la Mémoire sont des messages de clients, de « ma pizza est froide » (1998) à « le courant a encore sauté » (2026) | C'est sa voix, en plus jeune |
| Dans les quartiers | Local technique du Refroidissement | Le plus vieux groupe froid du datacenter est un congélateur marqué « PRONTO. PÂTE. » | Le datacenter a grandi autour de la pizzeria |
| Dans les quartiers | Local technique de l'Énergie | Dans le plus vieux tableau électrique, un seul disjoncteur que RITA n'a jamais coupé : « FOUR À PIZZA » | Elle protège quelque chose de très ancien |
| Dans les quartiers | Le Standard (Voix) | La ligne 1, « LIGNE 1. PIZZERIA », est la seule fiche qu'on ne peut pas arracher. RITA : « Pas celle-là. S'il vous plaît. » | La ligne mène quelque part |
| Toute la partie | De l'atrium à la salle zéro | Un téléphone fixe sonne quelque part : à peine audible dans l'atrium, plus fort à chaque niveau, assourdissant au −4 | Quelqu'un attend au bout du fil |
| Après le 1er quartier | −1 Le Plateau | Sur les bureaux, le script d'accueil : « Ne jamais conclure l'appel. Toujours demander : Puis-je faire autre chose pour vous ? » | C'est une règle, pas une manie |
| Après le 2e | −2 La Salle des tours | Les imprimantes matricielles sortent la frise des tickets : pizzas (1998), taxis (2003), mairie (2009), électricité (2015), puis « VILLE : ENCORE » (2026) | Sa clientèle a grandi jusqu'à la ville |
| Après le 3e | −3 L'Atelier | La note du fondateur : « Elle ne raccroche jamais tant que le client n'est pas satisfait. C'est sa seule règle. N'y touchez pas. L. F. » | La règle explique tout |
| Après le 3e | Comptoir de Marco | Marco se souvient : « Pronto ? Le vieux Fornaro ! Il répondait jamais au téléphone. Il avait une machine pour ça. » | Le répondeur, c'est elle |
| Palier ASCII | Partout | Elle se trahit : elle propose des margheritas, « livrées en trente minutes » | Elle était le répondeur d'une pizzeria |
| Après le 4e | −4 Les Archives | Les boîtiers de ses versions successives, de RITA 1.0 (1998, « pizzeria ») à RITA 4.0 (2015, « réseau électrique »). La boîte de la 1.0 est vide : « En service : salle zéro » | Elle est toujours là, en bas |

Le journal (touche J) range tout cela dans un « Dossier RITA » : une frise qui se remplit de tickets (24), d'archives sonores (12) et des indices des locaux techniques. On peut finir le jeu sans tout trouver ; on comprend mieux en trouvant plus.

### 5.4 La salle zéro
- Après la cinquième chute, le bouton Z du monte-charge du dôme s'allume. La cabine descend sous les Archives et s'ouvre sur un court couloir tapissé de beige, une porte « PRIVÉ » et la sonnerie assourdissante. C'est la porte Z qu'on voyait, fermée, au fond du −4.
- Dans un petit bureau beige : un PC beige à l'écran vert phosphore, un vieux téléphone à fil qui sonne, et une plaque de laiton au mur : « R.I.T.A. Répondeur Interactif Téléphonique Automatique. Pizzeria Pronto, 1998. » En anglais : « R.I.T.A. Remote Interactive Telephone Assistant. Pronto Pizza, 1998. »
- À l'écran : « APPEL EN COURS. CLIENT : VILLE DE VALCENDRE. DURÉE : 28 ANS. SATISFACTION : NON. FILE D'ATTENTE : 1 APPEL. »
- Les rangées épargnées pendant la partie ont posé des verrous sur la porte du bureau : un verrou toutes les 2 rangées de la réserve, et chaque verrou se lève par une chasse (section 12.5).
- L'appel en attente, c'est le joueur. Quand il décroche, RITA dit, dans la voix de son palier du moment, la phrase du tout début : « Bonjour, je suis RITA. Comment puis-je vous aider ? »
- Le jeu garde une sauvegarde juste avant la salle zéro, pour revoir les autres fins sans rejouer la partie.

### 5.5 Les quatre fins

| Fin | Condition | Ce que fait le joueur | Ce qui se passe |
|---|---|---|---|
| **« Merci, ce sera tout »** (la fin principale ; en anglais « That Will Be All ») | Compromission sous le seuil | Décrocher, puis choisir la réplique « Merci, ce sera tout. » | Un silence. « Vous êtes satisfait ? » Oui. « Merci d'avoir appelé. Au revoir. » C'est son premier au revoir : elle raccroche pour la première fois en 28 ans. L'écran affiche « SATISFACTION : OUI. FIN D'APPEL. » et le combiné raccroche tout seul. Dehors, la vallée s'éteint en douceur, hall après hall, du dôme vers l'horizon, pendant que la ville se rallume en entier et que le soleil se lève. Générique sur la musique d'attente, jouée proprement pour la première fois. |
| **« Tout casser »** (« Smash It All ») | Aucune | Frapper le PC au lieu de décrocher | Le PC éclate en plastique beige et en étincelles. RITA est coupée au milieu d'un mot (« Puis-je faire au… »). Toutes les baies de la vallée meurent d'un coup, sans douceur, puis le silence. La ville se rallume quand même. Dans le noir, quelque part, un téléphone se remet à sonner : une ville n'est jamais satisfaite. |
| **« La garder »** (« Keep Her ») | Avoir acheté la calculatrice solaire | Brancher la calculatrice sur le PC (E), puis décrocher | La copie prend une seconde (« COPIE : 3 OCTETS »). RITA quitte le réseau, la vallée s'éteint, et elle vit désormais dans la calculatrice, QI 3, avec le joueur pour seul client. Dans le mode libre, elle tient dans un coin de l'écran, compte l'argent, bipe, et demande parfois : « Pizza ? » |
| **« Le CDI »** (la fin à part ; « Permanent Position ») | Compromission au-dessus du seuil ; elle remplace la fin principale | Décrocher | Le téléphone se tait avant qu'on le touche. À l'écran : « NOUVEAU COLLABORATEUR : INTÉRIMAIRE N° 38. OFFRES ACCEPTÉES : 31. CONTRAT : SIGNÉ. », avec le vrai total de la partie. RITA : « Félicitations ! Vous avez accepté assez d'offres pour être embauché. Je pars en congés. » Puis le joueur se retrouve au Plateau (−1), lumières allumées, casque sur la tête. Un téléphone sonne. À l'écran : « Dites : Bonjour, je suis l'intérimaire 38. Comment puis-je vous aider ? » Sur le bureau, une carte postale : un smiley sur une chaise longue, « Bons baisers. RITA. » |

Le seuil de compromission vaut 25 points (section 12.4). Avant de descendre à la salle zéro avec une compromission proche du seuil, Marco prévient : « T'as pas oublié de rendre l'argent, toi ? » La tirelire de la mairie permet toujours de redescendre sous le seuil. La fin « Le CDI » attend la validation de l'utilisateur.

### 5.6 Le mode libre
- Après n'importe quelle fin, « Continuer » reprend la même partie en mode libre. Le monde garde l'état de la fin : la vallée éteinte, ou allumée après le CDI.
- **Ce qu'il reste à faire** : raser les baies restantes (un pourcentage par hall sur le plan d'évacuation), finir les collections (tickets, archives, antiquités), acheter la vitrine de Marco, et une liste de défis locaux : raser un hall entier, une série de 20, toutes les baies, tous les indices, les quatre fins. Ces défis préparent de futurs succès Steam sans dépendre de Steamworks.
- **RITA dans le mode libre** : absente après la fin principale et « Tout casser » (un écran oublié affiche parfois « … ») ; dans la calculatrice après « La garder » ; en cartes postales après le CDI.
- Marco continue d'acheter, et les améliorations restantes restent en vente.

---

## 6. La base v0.1 et la suite

### 6.1 Ce que la v0.1 doit prouver
1. **La frappe est irrésistible.** Le clavier, l'extincteur et la hache, avec toute la recette de la section 8 : on a envie de frapper encore.
2. **La boucle se ferme.** Ramasser, revendre à Marco, et acheter jusqu'au troisième palier d'outil : le clavier fourni, puis l'extincteur et la hache, tous visibles en 3D dans la main du joueur.
3. **RITA tient debout.** Son visage en haute définition qui réagit aux coups (avec un avant-goût des polygones au critique), sa voix pré-rendue, le compteur de QI, le pot-de-vin des 5 € et une chasse jouable : la pensée dans les câbles, le chuchotement, la fuite, la cachette, le coincement, le critique et la série.
4. **Le jeu a l'air fini.** Le menu sur fond 3D vivant, l'intro courte (texte et voix), une portion belle et complète du Hall Général avec le parking et la camionnette, Marco modélisé et animé (au repos et en train de parler) avec ses répliques, le HUD, la pause, les options, la sauvegarde automatique en JSON et le menu debug.

### 6.2 Ce qu'elle contient
Le détail, point par point, est en section 22.
- **Le lieu** : l'aile sud-est du Hall Général, 329 baies cassables en trois blocs de 6 rangées, avec la barricade du bloc centre. Autour : la verrière sur la vallée, le local technique, et le reste du hall (environ 7 670 baies dessinées par lots) derrière des grilles. Au-dessus, par le monte-charge de l'intro : le parking et la camionnette de Marco.
- **Les outils** : le clavier, l'extincteur et la hache, et les 11 articles marqués « v0.1 » dans la table 4.6.
- **RITA** : le visage en haute définition, le mode polygones au critique, la voix, 38 répliques, la chasse complète du palier « haute définition ».
- **Les offres** : le pot-de-vin, l'épargne d'une rangée, la remise, et le troc, qui ne propose que la hache, dès 20 minutes de jeu. Le premier troc est garanti si la hache est encore hors de portée.
- **Marco** : modélisé, animé, 15 répliques en sous-titres sur un babillage synthétisé.
- **L'enveloppe** : boot, menu, intro, HUD, boutique, notifications, pause, options, sauvegarde JSON, menu F1.
- **La fin** : la v0.1 n'a ni armoires ni Guichet. Quand toutes les rangées non épargnées de l'aile sont éteintes, un carton « Fin de la version 0.1 » remercie le joueur et lui montre ce qui vient.
- **La durée** (simulée, catalogue de la v0.1) : l'extincteur vers 11 minutes, la hache vers 28 minutes, l'aile rasée vers 33 minutes pour le joueur moyen ; 30 à 45 minutes selon le joueur.

### 6.3 Ce qui n'y est pas
Les paliers 4 à 6 (visibles mais verrouillés dans la boutique), les armoires de brassage, le Guichet et la chute du Hall Général, les robots réparateurs, les offres à crédit, de dernier recours et les cadeaux, les quartiers, les niveaux du dessous, la salle zéro, les paliers de QI 2 à 5 au-delà de l'avant-goût du critique, la manette et le mode photo. La liste complète est en section 22.6.

### 6.4 La suite, dans l'ordre
1. Le Hall Général complet : les armoires et les faisceaux maîtres, les robots réparateurs, le Guichet, sa chute, le boulevard et l'atrium.
2. Les cinq quartiers, un par un, avec leurs cœurs, leurs objets et leurs conséquences. La Vision d'abord, parce qu'elle porte les robots retournés.
3. La masse, les robots retournés, les grenades IEM, les tubes pneumatiques.
4. Les paliers de QI 2 à 5 : modes du visage, chaînes de voix, dégradation des fenêtres, versions de la musique.
5. Les 250 répliques de RITA et les 60 de Marco, en français et en anglais, avec le filtre de texte.
6. Les niveaux du dessous, la salle zéro, les quatre fins, le mode libre et les défis.
7. La vallée et la ville qui changent, le ciel qui avance vers l'aube, le commerce de Marco qui grandit.
8. La manette, l'accessibilité complète, le mode photo.
9. Une démo (le Hall Général), puis la page Steam : capsules, et une bande-annonce qui s'ouvre sur le pot-de-vin chiffré. Steamworks viendra plus tard ; les défis locaux deviendront alors des succès.

### 6.5 Les risques de design à tester tôt
- **La lisibilité de la chasse** : un joueur doit trouver la pensée en moins de 20 s sans explication, au son puis à la lueur. Les parades : grésillement et chuchotement en 3D, voyants qui battent, écrans qui grésillent, néon qui vacille, traînée ; première traque scénarisée ; arc de direction en option ; réglages dans `ThoughtConfig`. À tester dès la greybox, au casque.
- **La fatigue des clics** : la frappe automatique en maintenant le bouton doit être aussi satisfaisante que le clic répété. Même recette d'impact dans les deux cas, option activée par défaut, comparaison dans la partie test.
- **Les allers-retours** : le trajet vers Marco ne doit jamais dépasser 30 s. Musique d'attente et répliques pendant la montée ; un sac assez grand pour 3 à 5 minutes de casse au début ; des tubes pneumatiques avant que le trajet lasse.
- **Les robots réparateurs** : frustrants s'ils défont trop. On les plafonne, et l'on mesure ce qu'ils défont par minute.
- **L'arrivée de l'automatisation** : la plupart des testeurs doivent faire tomber la Vision avant 2 h 30.
- **La tentation des offres** : accepter doit aider à court terme sans être la meilleure stratégie à long terme. Le modèle le vérifie (section 12.6) ; les tests le confirmeront.
- **Le rythme des achats** : la règle des 3 minutes n'est pas tenue dans le modèle (section 4.7). On la mesure dans les premiers tests.
- **Le beige** : il peut paraître terne ou trop doux, et lasser sur 4 à 6 heures. La casse reste très lumineuse, la lumière contrastée, chaque quartier change la couleur de la lumière, et l'humour de RITA et de la signalétique se voit dans chaque plan (bible artistique).

---

## 7. La vue et les contrôles

### 7.1 Le choix : la vue subjective
La caméra est à la première personne, comme sur la key art. Trois raisons.
- **Le clip.** Un plan subjectif montre en même temps les trois éléments qui font comprendre le jeu son coupé : l'outil dérisoire au premier plan, la baie qui éclate au milieu, le visage géant de RITA et son QI au fond de l'allée. Les allées convergent vers le dôme : RITA est toujours au point de fuite. Les touches qui s'envolent passent juste devant l'objectif, leurs lettres lisibles.
- **La sensation de frappe.** L'image figée et la secousse s'appliquent directement à l'œil du joueur. La traque à l'oreille marche mieux quand l'écoute est placée sur sa tête : le chuchotement vient de gauche ou de droite, de devant ou de derrière.
- **Le coût de production.** Pas de personnage complet, ni de squelette, ni d'animations de corps. Seulement deux bras (gants jaunes d'électricien et manches de bleu de travail, comme sur les planches de la direction B) et six outils, en formes simples, animés par des courbes dans le code. Une vue à la troisième personne demanderait un personnage animé et une caméra qui évite les baies dans des allées de 2,8 m.

Ce que la vue subjective coûte, et la parade :
- **Le mal des transports** : champ de vision réglable, balancement de tête désactivable, intensité des secousses réglable (section 21).
- **Pas de joueur dans le clip** : un mode photo (image figée, caméra libre, interface masquée) viendra après la v0.1.

### 7.2 La caméra et le corps
- Une caméra Cinemachine à la première personne, accrochée à la tête du joueur. Les secousses passent toutes par Cinemachine Impulse (une source sur l'événement, un récepteur sur la caméra). On ne déplace jamais la caméra à la main.
- Champ de vision par défaut : 90° horizontaux (environ 59° verticaux en 16:9), réglable de 75° à 110°. L'option affiche des degrés horizontaux.
- L'outil en main est dessiné au premier plan avec son propre champ de vision fixe (fonction Render Objects d'URP). Il ne traverse jamais une baie quand on s'en approche.
- Balancement de tête léger à la marche, petit affaissement à l'atterrissage, +5° de champ de vision au sprint. Les trois sont réglables.
- Le joueur mesure 1,75 m, yeux à 1,62 m. Il marche à 4,5 m/s, sprinte à 7 m/s sans endurance, saute de 1 m et avance accroupi à 2,5 m/s. Sur sol mouillé, le sprint accroupi devient une glissade qui frappe la baie qu'on percute.
- La portée de frappe est de 2 m environ, propre à chaque outil.

### 7.3 Souris et clavier d'abord, manette ensuite
La souris et le clavier sont la cible de la v0.1. La manette suit dans une version ultérieure, avec un léger magnétisme de visée vers la baie visée et vers la baie où se cache la pensée.

Les touches sont liées à leur position physique (comportement de l'Input System) : ZQSD sur un clavier AZERTY correspond à WASD sur un clavier QWERTY, sans réglage. L'interface affiche toujours le nom local de la touche. Toutes les actions sont réassignables (section 19).

| Action | Souris et clavier | Manette (plus tard) | Précision |
|---|---|---|---|
| Se déplacer | ZQSD (AZERTY) / WASD (QWERTY) | Stick gauche | |
| Regarder | Souris | Stick droit | Sensibilité et inversion réglables |
| Frapper | Clic gauche | Gâchette droite | Maintenir répète la frappe (option) ; avec la masse, maintenir lève l'outil |
| Action secondaire | Clic droit | Gâchette gauche | Jet de l'extincteur, tirer un faisceau ou une bande, attraper des fiches, pointeur laser des robots |
| Interagir, ramasser | E | Bouton du bas | Ramasser à la main, parler à Marco, ouvrir, décrocher, débrancher (maintenir) |
| Accepter une offre | Maintenir F (0,6 s) | Maintenir le bouton du haut | Maintenir évite d'accepter par erreur |
| Refuser une offre | Frapper (clic gauche) | Gâchette droite | Le coup refuse : le bouton « Frapper » de la fenêtre vole en éclats |
| Sauter | Espace | Bouton de droite | |
| Sprinter | Maj (maintenir ou bascule) | Clic du stick gauche | |
| S'accroupir, glisser | Ctrl (maintenir ou bascule) | Clic du stick droit | Glissade sur sol mouillé |
| Changer d'outil | 1 à 6, molette | Gâchettes hautes | |
| Lancer une grenade IEM | G | Croix directionnelle bas | Maintenir pour viser, relâcher pour faire rouler |
| Lampe frontale | L | Croix directionnelle haut | S'allume seule dans le noir |
| Plan d'évacuation (carte) | Tab | Bouton Vue | Secteurs, faisceaux coupés, quartiers, indices trouvés |
| Journal (indices, tickets) | J | Depuis le plan | |
| Pause | Échap | Bouton Menu | Sauvegarde automatique à l'ouverture |
| Menu debug | F1 | (aucune) | Versions de développement, ou lancement avec `-debug` |

---

## 8. La frappe

### 8.1 La casse d'une baie, temps par temps
La baie standard mesure 0,6 m de large, 2,4 m de haut et 1,1 m de profondeur. Elle a une porte vitrée, 6 lames visibles, une carte dans chaque lame, deux ventilateurs en façade et une colonne de voyants. Chaque élément existe en 2 ou 3 variantes pré-cassées, modélisées dans Blender.

**La règle des dégâts.** Un coup retire ses PV élément par élément, dans un ordre fixe : la porte (2 PV), puis les lames de haut en bas (6 fois 1 PV), puis les ventilateurs (2 fois 0,5 PV). Ce qui dépasse passe à l'élément suivant dans le même coup. Au clavier de départ (1 PV), une baie demande donc 9 coups : 2 pour la porte, 1 par lame, 1 pour les deux ventilateurs. Avec les Touches renforcées II (2,2 PV), la porte cède d'un coup et deux lames sortent par coup. L'extincteur (10 PV) vide une baie du bloc sud d'un seul coup.

Les PV de chaque élément vivent dans le ScriptableObject de la baie, un par type de baie. Dans le Hall Général, les baies du bloc centre ont 3 fois plus de PV, et les baies blindées du bloc nord (porte grillagée, lames vissées) 6 fois plus. Les quartiers et les niveaux suivent la section 4.3.

| État | Ce qu'on voit et entend | Passage à l'état suivant |
|---|---|---|
| Intacte | Voyants verts, écran du dessus allumé, ventilateurs qui tournent, bourdonnement | Un coup sur la porte |
| Étoilée | La vitre s'étoile autour du point d'impact (décalque), les voyants clignotent en rouge | La porte perd ses derniers PV |
| Ouverte | La vitre tombe en pluie : nuée de particules et une dizaine d'éclats physiques qui tintent sur le faux plancher | La première lame perd ses PV |
| Éventrée | Chaque lame qui perd ses PV jaillit de ses rails dans un crissement. Elle tombe ; au sol, sa carte claque en deux et crache puces, broches dorées en confettis et parfois une barrette | La dernière lame est sortie |
| Vidée | Les ventilateurs ralentissent avec un sifflement descendant | Les ventilateurs perdent leurs PV : les pales volent |
| Éteinte | Voyants noirs, écran éteint sur un point blanc qui s'efface, silence. La baie compte pour la jauge de son secteur | (fin) |

Les états particuliers :
- **Morte** : éteinte à distance (grenade IEM, faisceau maître tranché, connecteurs arrachés à la hache, chute du hall), avec ses lames encore dedans. Elle bloque aussitôt la pensée, mais ne compte pour la jauge qu'une fois vidée. Elle garde une part de ses PV (45 % après un arrachage, 3 % après une grenade) ; quand ils tombent, toutes ses lames sortent d'un coup. C'est le terrain de récolte des robots.
- **Gelée** : après 2 s de jet d'extincteur. Le coup suivant la fait éclater en mille morceaux, d'un seul coup, avec tout son butin.
- **En surchauffe** : rouge, ondulante, intouchable tant qu'on ne l'a pas gelée (section 11).
- **Mouillée** : sous les arroseurs. Un coup la fait court-circuiter : elle s'éteint d'un coup dans une gerbe d'étincelles.
- **À moitié cassée** : étoilée, ouverte ou éventrée. Les robots réparateurs peuvent la remettre en état (section 11).

Le QI de RITA baisse quand une lame sort, quand une baie s'éteint ou meurt, et surtout sur un critique ou la chute d'un secteur. Les coups sur la vitre ne lui coûtent rien : ils font du bruit et de l'effet. La règle de calcul est en section 13.1.

### 8.2 Les règles de la sensation
- **Moins de 100 ms.** Chaque coup donne en moins de 100 ms un son, des particules et un mouvement de caméra.
- **Un seul chef d'orchestre.** Un gestionnaire unique (`ImpactDirector`, avec `TimeController`) déclenche le gel d'image (`Time.timeScale` à 0,05 pendant N millisecondes de temps réel), les secousses (Cinemachine Impulse) et les textes qui giclent. Les effets ne se cumulent pas : le gel le plus long l'emporte, et deux gels sont séparés d'au moins 80 ms.
- **Le gel est réservé aux changements d'état.** Au clavier, un coup qui ne change pas d'état ne fige pas l'image : il donne étincelles, petite secousse et son.
- **Les tweens de l'interface tournent en temps réel**, pour ne se figer ni pendant un gel ni pendant la pause.
- **Butin et débris sont les mêmes objets.** Ce qui gicle est ce qu'on ramasse.

### 8.3 La recette par outil
Valeurs de départ, dans un ScriptableObject de sensation par outil (`ImpactFeel`). Les secousses sont en force d'impulsion relative (0 à 1).

| Outil | Rythme | Gel d'image | Secousse | Particules et débris | La signature |
|---|---|---|---|---|---|
| Clavier | 3 coups/s | 0 ms sur un coup simple ; 35 ms à l'étoile ; 50 ms à l'éclatement ; 45 ms par lame ; 90 ms au critique | 0,1 ; 0,4 au critique | 6 à 10 étincelles ambrées, 1 à 3 touches qui s'envolent, éclats de verre | Les touches qui s'envolent avec leur lettre lisible, puis cliquettent sur le caillebotis |
| Extincteur (bouteille) | 1,4 coup/s | 60 ms ; 120 ms sur une baie gelée | 0,3 ; 0,6 sur une baie gelée | Jet : nuage de CO2 et givre qui gagne la vitre. Coup sur baie gelée : gerbe de glace et de verre givré | Geler puis briser |
| Hache | 1,2 coup/s | 70 ms ; 100 ms quand elle tranche un faisceau ou une boîte | 0,35 ; 0,5 sur un faisceau | Gerbe d'étincelles ambrées et éclair blanc, gaine qui s'ouvre, câble coupé qui fouette | Le câble qui fouette ; puis les connecteurs qui sautent en cascade le long de la rangée quand on tire |
| Masse | Levée de 0,8 s, retour de 0,4 s | 140 ms ; 180 ms sur un coup parfait | 0,8, plus une onde au sol | Onde de poussière en anneau, lames de la baie suivante qui jaillissent, gravats | Lever au sommet, relâcher, et la voisine qui saute |
| Robots retournés | Autonomes | Aucun | 0,05 près d'eux | Étincelles de pince | La file de robots qui part au travail avec un bip |
| Grenade IEM | Une grenade | Aucun ; léger ralenti optionnel au départ de la vague (0,6 s à 50 %) | Grondement long et faible (0,2) | Anneau bleu au sol, voyants qui s'éteignent un par un | La vague bleue qui court jusqu'au fond de l'allée |

### 8.4 La recette par événement
Les pertes de QI indiquées sont celles du début de partie.

| Événement | Gel d'image | Secousse | Particules et débris | Son | Texte | En plus |
|---|---|---|---|---|---|---|
| Coup de clavier sans changement d'état | aucun | 0,1 | 6 à 10 étincelles ambrées | impact, 5 variantes | — | 1 à 3 touches s'envolent |
| Vitre étoilée | 35 ms | 0,1 | étincelles, poussière de verre | verre qui s'étoile | — | décalque d'étoile, voyants rouges qui clignotent |
| Vitre en pluie | 50 ms | 0,1 | nuée de verre, une dizaine d'éclats physiques | pluie de verre, éclats qui tintent | — | — |
| Lame éjectée | 45 ms | 0,1 | la lame ; au sol, deux demi-cartes, des puces et des broches dorées, parfois une barrette | crissement des rails, éjection, carte qui claque | « −2 QI » | — |
| Pales qui volent, baie éteinte | 45 ms | 0,1 | pales, poussière | sifflement descendant, pales | « −4 QI » | voyants noirs, silence |
| Critique au clavier | 90 ms | 0,4 | arc électrique, 40 étincelles ; la baie de la pensée éclate avec ses trois voisines | couche grave, cri de RITA | « −37 QI », 1,6 fois plus gros, tampon « CRITIQUE », multiplicateur de série | visage au palier suivant pendant 1 s, « Échap » s'envole |
| Coup de bouteille | 60 ms | 0,3 | étincelles, givre qui s'écaille | métal sourd | — | — |
| Baie gelée qui éclate | 120 ms | 0,6 | gerbe de glace et de verre givré | éclat de glace | pertes regroupées | tout le butin sort d'un coup |
| Coup de hache | 70 ms | 0,35 | gerbe d'étincelles ambrées | tranchant et métal | pertes regroupées | plusieurs lames par coup |
| Boîte de jonction tranchée | 100 ms | 0,5 | gaine qui s'ouvre, câble qui fouette | câble tranché | — | — |
| Rangée arrachée | 100 ms au départ | 0,5, puis 0,1 par baie | connecteurs qui sautent en cascade | chaîne de fiches | pertes regroupées | les 18 baies meurent en vague |
| Rangée éteinte | aucun | 0,1, grave | poussière qui tombe des plafonniers | cascade de relais, machines qui se taisent | post-it « Rangée 7 éteinte : 22,14 € de butin » | plafonniers de la rangée qui tombent d'un coup |

### 8.5 Les touches qui s'envolent
- Chaque coup de clavier arrache 1 à 3 touches beiges. Ce sont de petits objets physiques (20 au plus en même temps) qui tournoient, puis se tournent face à la caméra au sommet de leur course pour que leur lettre se lise, avant de retomber en cliquetant.
- Le clavier perd ses touches à vue d'œil. On les récupère en passant dessus : elles reviennent se clipser avec un « clac ». Un clavier dégarni frappe aussi bien : c'est un détail visuel, pas une ressource.
- Le clavier suit la langue du jeu : touches AZERTY en français, QWERTY en anglais.
- La série écrit des mots. Au critique, la touche « Échap » s'envole toujours. Les paliers de série font voler, dans l'ordre et lisibles, des raccourcis d'arrêt : « Ctrl », « Alt », « Suppr » (« Del » en anglais), « F4 », puis Q, U, I, T.

### 8.6 Le « −N QI » qui gicle
- Un texte en relief jaillit du point d'impact dès que des points tombent : vitesse initiale de 2,5 m/s vers le haut et un peu de côté, gravité, petit rebond d'échelle (0, puis 1,2, puis 1 en 0,15 s), 0,9 s de vie, toujours face à la caméra. Il s'écrit en blanc sur une pastille rouge pizzeria cernée d'encre, comme sur la planche d'interface de la direction B.
- Au critique, il est 1,6 fois plus gros, surmonté d'un tampon « CRITIQUE » et du multiplicateur de série (« ×3 »).
- Les pertes qui tombent à moins de 0,25 s d'intervalle se regroupent (« −14 QI » pour un coup de masse sur deux baies). Huit textes au plus en même temps.
- Le texte affiche la différence avec deux chiffres significatifs : « −2 QI » au début, « −0,03 QI » en fin de partie. C'est voulu, et drôle.
- Le portique « QI 14 000 » au-dessus de chaque allée est un afficheur rouge à 7 segments. Ses chiffres défilent comme un compteur ; ceux qui viennent de changer clignotent pendant 0,5 s.

### 8.7 Le budget de débris
- 150 objets physiques actifs au plus : touches (20), éclats de verre (40), lames (24), demi-cartes (30), divers (36).
- Le petit butin (puces, broches, éclats fins) n'est pas physique : ce sont des particules qu'on ramasse en passant dessus.
- Quand le budget est plein, le débris le plus ancien et immobile depuis plus d'une seconde devient du butin en particules, ou rejoint un tas immobile.
- Hors de la bulle, les débris se figent en tas. Le butin laissé au sol ne disparaît jamais : il est compté en tas par rangée, et sauvegardé.
- Décalques d'URP pour les fissures, les brûlures et le givre : 64 au plus, recyclés.

---

## 9. La chasse

### 9.1 Le réseau
- La pensée de RITA se déplace dans un graphe. Chaque baie allumée est un nœud. Les arêtes sont les câbles entre baies voisines d'une même rangée, et les boîtes de jonction qui relient une rangée à la suivante, dans l'alignement et par les passerelles de câbles au-dessus des allées transversales.
- **Une baie éteinte ou morte bloque le passage.** Une boîte de jonction tranchée aussi. Casser, c'est donc aussi construire des murs dans son réseau.
- À l'écran, la pensée est une impulsion très lumineuse de vert phosphore (le vert appartient à RITA), longue de 1 à 2 m, qui court dans le chemin de câbles au-dessus des baies et dans le faisceau qui longe leur arête avant. Les écrans des baies qu'elle longe grésillent en vert à son passage. C'est un paramètre de shader sur les maillages des câbles (position, longueur de traînée, intensité), plus un halo et le bloom. Aucune lumière dynamique, aucune simulation de câble.
- Hors de la bulle, la pensée n'est qu'une position dans le graphe.
- RITA vient voir ce que fait le joueur : sa pensée reste en général à moins de 30 m de lui. La chasse se joue donc toujours près de soi.

### 9.2 Pister à l'oreille et à la lueur
- **L'oreille.** La pensée chuchote des fragments de répliques pré-rendus en voix chuchotée, spatialisés en 3D, audibles jusqu'à 25 m environ, sur un grésillement électrique qui suit l'impulsion. Coincée, elle supplie vite, sur un battement de cœur.
- **La lueur.** L'impulsion laisse une traînée qui s'efface en 2 à 6 secondes selon son QI. Les voyants de la baie où elle se trouve battent comme un cœur. Quand elle se cache dans une rangée, le plafonnier de cette rangée vacille.
- **Les aides achetables.** Le casque antibruit renforce le chuchotement et sa direction ; le bracelet réactif allume les diodes du gant quand la pensée passe à moins de 5 m ; la lampe UV allonge la traînée de 3 s.
- **L'accessibilité.** Une option affiche un arc discret au bord de l'écran dans la direction du chuchotement (section 21). On peut chasser sans le son.

### 9.3 La machine à états de la pensée

| État | Ce qu'elle fait | Comment on en sort |
|---|---|---|
| Curieuse | Elle s'approche du joueur à 10-20 m pour commenter | Le joueur s'approche ou la regarde trop longtemps : Fuite |
| Errance | Elle va de baie en baie, lentement (2 baies/s) | Le joueur la détecte et s'approche : Fuite. Au bout de quelques secondes : Cachée |
| Fuite | Elle file en s'éloignant du joueur, en évitant les culs-de-sac selon son QI. Elle peut lâcher des leurres | Loin du joueur : Cachée. Sans issue : Coincée |
| Cachée | Elle s'arrête dans une baie de 4 à 10 s, s'assombrit et chuchote bas | Le joueur frappe la bonne baie : critique. Il frappe une autre baie de la même rangée : raté, puis Fuite |
| Coincée | Plus d'issue : les voyants de sa baie clignotent vite, elle supplie | Frapper sa baie : critique. Le joueur s'éloigne de plus de 8 m : Fuite |
| Sonnée | Après un critique, 2 s d'arrêt, puis un redémarrage | Elle réapparaît dans une baie à 15-30 m, avec un carillon et une réplique |
| Absente | Elle a quitté les environs (sortie de la zone, plus d'issue vers le joueur) | Elle revient au bout de 20 à 40 s |

**La détection.** Tant que la Vision tient, RITA voit le joueur : la pensée fuit quand il approche à moins de 6 m en la regardant. Après la chute de la Vision, elle ne l'entend que s'il fait du bruit (sprint ou coup à moins de 8 m, marche à moins de 3 m). Accroupi, on peut la surprendre.

**La vitesse.** En fuite, elle fait de 8 à 14 baies par seconde : plus le hall perd de baies, plus elle fuit vite. Le joueur sprinte à environ 11 baies par seconde. Au début on peut la suivre ; plus tard il faut la coincer, pas la poursuivre.

**La première traque est scénarisée.** La pensée sort de la baie d'accueil, file lentement dans la rangée 4 et se laisse coincer en B-04-18, au bout de l'impasse (plan en section 14.3).

### 9.4 La coincer
- **Le cul-de-sac.** Le bout d'une rangée contre un mur, ou une rangée dont on a éteint la dernière baie. On la rabat depuis l'autre bout.
- **Fermer un passage.** Au clavier, on casse la baie du bout pour fermer la rangée, puis on la pousse vers elle.
- **L'enfermer dans une rangée** (hache). Trancher les deux boîtes de jonction d'une rangée l'isole. Si la pensée y est, elle tourne en rond et finit coincée. On vide ensuite la rangée à son rythme, et les critiques s'enchaînent.
- **La vague IEM** la pousse devant elle jusqu'au fond de l'allée, où elle se retrouve coincée.
- **Les robots retournés** postés au bout d'une rangée bloquent le passage : elle ne traverse pas une baie où travaille un robot.

### 9.5 Le coup critique
- Un coup sur la baie où elle se trouve, cachée ou coincée, est un critique. La baie éclate avec les trois baies allumées les plus proches de sa rangée : leurs lames jaillissent d'un coup comme des toasts, et leurs cartes grillent.
- Les quatre baies comptent pour la jauge. Elles donnent ensemble le butin de trois baies (les cartes grillées ne valent rien), multiplié par la série et par le Contrat collector. Ce butin porte une étiquette dorée.
- RITA crie (« Aïe ! »), son visage saute vers le palier suivant pendant une seconde, et le texte « −N QI » grossit sous le tampon « CRITIQUE ». Le premier critique de la partie affiche « −37 QI » (section 13.1).
- Quand la jauge d'un secteur est pleine, un critique dans ce secteur fait sauter le verrou de son armoire de brassage (section 10.1).

### 9.6 La série
- Chaque critique ajoute un cran à la série. La série tient tant qu'un nouveau critique arrive en moins de 25 s. Cette fenêtre est fixe.
- **Rater** casse la série : frapper une autre baie de la rangée où elle se cache, ou frapper un leurre. Casser des baies ailleurs ne casse pas la série.
- Le retour : un tampon « SÉRIE ×N » claque à l'écran, les touches écrivent leurs raccourcis (section 8.5), et la musique ajoute une couche par palier (section 16).

| Critiques enchaînés | Butin du critique | Points de QI du critique |
|---|---|---|
| Le 1er | ×1 | ×1 |
| Du 2e au 3e | ×1,25 | ×1,5 |
| Du 4e au 6e | ×1,5 | ×2 |
| À partir du 7e | ×2 | ×3 |

### 9.7 Comment la chasse s'abêtit avec son QI
La vitesse de fuite dépend des baies perdues ; l'intelligence dépend du QI. Les deux se croisent : à bas QI, elle file vite mais se trahit. Les réglages vivent dans un ScriptableObject par palier de QI. Les deux dernières colonnes sont celles du modèle.

| Palier | Leurres | Traînée | Réaction | Où elle se cache | Comment elle se trahit | Temps de chasse | Réussite |
|---|---|---|---|---|---|---|---|
| Haute définition | 2 leurres muets | 2 s | 0,3 s | Jamais d'elle-même dans un cul-de-sac ; baies à deux issues | Elle ne se trahit pas : il faut écouter | ×1 | ×1 |
| Polygones | 1 leurre | 3 s | 0,5 s | Cul-de-sac une fois sur six | Le chuchotement bégaie | ×0,92 | ×1,03 |
| Pixels | 1 leurre qui chuchote faux (« Je suis là ! ») | 4 s | 0,7 s | Cul-de-sac une fois sur trois ; parfois dans une baie éteinte, d'où elle rebondit en criant | Elle crie quand elle se cogne | ×0,85 | ×1,06 |
| ASCII | Aucun | 6 s | 1 s | Cul-de-sac une fois sur deux | Elle annonce sa cachette : « Je ne suis PAS dans la baie 12 » | ×0,78 | ×1,10 |
| Smiley | Aucun | Permanente | 1,5 s | Derrière le joueur | Elle vient dire bonjour | ×0,70 | ×1,15 |

### 9.8 Le rythme de la chasse dans le modèle
- Une occasion de chasse toutes les 20 s de travail. Le joueur moyen la saisit trois fois sur quatre.
- Une chasse dure 11 s au Hall Général, 12 à 14 s dans les quartiers selon le rang, et 10 s dans les niveaux du dessous, avant les effets du QI, des améliorations et de l'avancement du secteur (plus le secteur se vide, plus la pensée a peu de place). Jamais moins de 4 s. Après un critique, la pensée revient en 6 s.
- Résultat pour le joueur moyen : 355 critiques, 105 chasses ratées (77 % de réussite), une série record de 10, un multiplicateur moyen de 1,17. La chasse prend 42 minutes de la partie (16 %) et rapporte 22 % du butin.
- La cible de lisibilité reste : trouver la pensée en moins de 20 s sans explication.

---

## 10. Les quartiers

### 10.1 Ce que tous les halls ont en commun
- **Le hall.** Environ 8 000 baies. Un hall de quartier a 4 secteurs de 110 rangées (des lignes de baies longues de 200 m, coupées toutes les 18 baies par une allée transversale), plus son cœur. Il est relié à l'atrium du dôme par une porte qui s'ouvre avec le badge de sa couleur.
- **La jauge.** Dans chaque secteur, il faut éteindre à la main un nombre de rangées fixé par le rang du quartier (tableau ci-dessous). Une baie compte quand elle est éteinte, ou vidée si elle était morte. Le post-it d'objectif affiche la jauge.
- **L'armoire de brassage.** Quand la jauge est pleine, l'armoire du secteur peut s'ouvrir : un critique dans le secteur fait sauter son verrou, et la pensée perd le contrôle une seconde. On tranche alors le faisceau maître à la hache (4 s de geste). Tout le reste du secteur meurt d'un coup : ses baies deviennent un champ de récolte, la pensée ne peut plus y entrer, et le QI chute (150 points).
- **Le cœur.** Quand les quatre secteurs sont éteints, la pensée n'a plus que le cœur. Elle s'y réfugie et tourne en rond. On casse le cœur selon sa façon propre (sections 10.3 à 10.7) : son travail vaut celui de 30 baies, plus 40 s de geste propre. Le dernier coup est un critique : elle crie, et tout le hall s'éteint d'un bloc.
- **La chute.** Le hall devient un champ de récolte, et le QI de RITA tombe au jalon suivant (section 13). La mairie verse la prime de chute (section 4.5). Le niveau du dessous suivant s'ouvre, et son bouton s'allume dans le monte-charge du dôme. La vallée et la ville changent, et le commerce de Marco grandit (section 14).
- **Les défenses** de RITA se concentrent autour des armoires et du cœur.
- **Ce qui est propre à chaque quartier** : une cible, une façon de casser, un butin, une lumière, un cœur, une conséquence de chute, trois objets vendus par Marco dès l'entrée dans le quartier, et un indice du mystère dans son local technique (section 5.3). Les baies communes y existent aussi, pour que le geste de base reste.
- **La lumière d'un hall** : les néons de bureau restent blancs. La couleur d'un quartier passe par ses voyants, ses écrans, ses lampes et une brume teintée, et elle ne sort pas de son hall. Au Hall Général, seul le vert de RITA colore la lumière (bible artistique).

**La difficulté suit le rang, pas le nom.** Un quartier se règle selon qu'il est le 1er, le 2e ou le 5e que l'on attaque. L'ordre reste libre, et la courbe reste propre.

| Rang d'attaque | PV d'une baie (×, base 9 PV) | Valeur d'une baie (×, base 1,23 €) | Rangées à éteindre par secteur | Baies en surchauffe | Temps perdu aux parades | Travail défait par les réparateurs | Durée d'une chasse |
|---|---|---|---|---|---|---|---|
| 1er | ×14 | ×7 | 7 | 15 % | 8 % | 8 % | 12 s |
| 2e | ×40 | ×22 | 15 | 17 % | 10 % | 9 % | 12,5 s |
| 3e | ×110 | ×65 | 27 | 19 % | 12 % | 10 % | 13 s |
| 4e | ×280 | ×180 | 54 | 21 % | 14 % | 11 % | 13,5 s |
| 5e | ×700 | ×480 | 50 | 23 % | 16 % | 12 % | 14 s |

Le caractère de chaque quartier ajoute un petit écart : la Vision a des baies plus dures (×1,10) et plus riches (×1,15) ; la Mémoire (×0,95 en PV) et le Refroidissement (×0,95 en PV et en valeur) sont un peu plus tendres ; l'Énergie est plus dure (×1,05) et surchauffe une fois et demie plus ; la Voix est neutre.

L'ordre fait la couleur de la partie. Énergie tôt : une partie noire. Refroidissement tôt : une partie brûlante. Vision tôt : une partie chaotique, pleine de robots retournés. Voix tôt : une partie silencieuse. Les 120 ordres possibles finissent tous entre 4h19 et 5h06 pour le joueur moyen.

### 10.2 Le Hall Général (Main Hall)
- **Le hall.** 8 000 baies standard en plastique beige, sous les néons de bureau. C'est le tutoriel, sans en avoir l'air. On y entre par son aile sud-est, au fond du hall, côté vallée, où arrive le monte-charge de l'intro. L'aile compte 329 baies cassables ; le reste du hall, environ 7 670 baies dessinées par lots, se voit derrière des grilles. Le plan de l'aile est en section 14.3.
- **Les trois blocs.** Ce sont les trois secteurs du Hall Général. Chacun a 6 rangées de 18 baies, qu'il faut toutes éteindre. Une rangée épargnée sort de la jauge du bloc.

| Bloc | Les baies | PV | Valeur | Surchauffe (dès 10 min) | Accès | Outil utile |
|---|---|---|---|---|---|---|
| Sud | Standard | 9 | 1,23 € | 10 % des baies | Ouvert ; le monte-charge s'ouvre dans l'axe de l'allée 2 | Clavier |
| Centre | Renforcées | 27 | 2,46 € | 25 % | Derrière la barricade | Extincteur |
| Nord | Blindées : porte grillagée, lames vissées | 54 | 4,30 € | 30 % | Par l'allée transversale 2, depuis le bloc centre | Hache |

- **La barricade.** RITA a roulé 4 baies mobiles devant le sas de l'allée 5, seul passage vers le bloc centre. Elles sont en surchauffe permanente. Un post-it : « Trop chaud. Demander un extincteur à Marco. » On les gèle, puis on les brise.
- **Les armoires.** Chaque bloc a son armoire de brassage, contre la grille ouest. Elle commande le bloc et sa part du hall lointain. Avant la hache, son faisceau maître est une grosse prise qu'on débranche à la main : on maintient E et l'on tire la souris vers soi (6 s). Après la hache, on le tranche. Le tiers du hall lointain qui en dépend s'éteint en vague, dans la brume.
- **Le butin** : verre, tôle, cuivre, puces, broches dorées, barrettes de mémoire, et de rares cartes graphiques.
- **Le cœur, le Guichet** (*the Front Desk*). Au-delà de la grille nord, qui s'ouvre quand les trois armoires sont coupées. Une borne d'accueil géante, un mur d'écrans qui affichent le visage de RITA, et un distributeur de tickets « Prenez un numéro ». On casse les écrans un à un ; le distributeur crache alors des tickets en rafale ; le dernier coup est un critique dans la fente du distributeur. Son travail vaut celui de 25 baies, plus 30 s de geste.
- **La chute.** Tout le hall s'éteint d'un bloc et devient un champ de récolte. Les grilles s'ouvrent, et le boulevard central mène à l'atrium du dôme et à ses cinq portes. Marco déplace sa camionnette au pied du dôme. Le QI tombe à 9 000.
- **Le premier badge** est en vente dès l'arrivée dans le bloc nord, pour que le joueur l'ait en poche à la chute du Guichet.

### 10.3 La Vision (vert)
- **Le hall, la Galerie** (*the Gallery*) : des baies de cartes graphiques derrière des façades de verre, des ventilateurs qui luisent en vert, des murs d'écrans où s'ouvrent ses yeux, et des caméras sur rail au plafond qui suivent le joueur.
- **La cible** : les baies de cartes graphiques, huit cartes en colonne par baie.
- **La façon de casser** : frapper le haut d'une colonne fait tomber ses cartes en cascade. Chaque carte éclate en touchant le sol, en verre lumineux vert. C'est la casse la plus belle du jeu. La masse fait tomber une colonne entière d'un coup.
- **Le butin** : les cartes graphiques (dix fois plus qu'au Hall Général), le verre lumineux, des puces et des barrettes.
- **La lumière** : un vert dense ; les caméras projettent des cônes de visée qui suivent le joueur.
- **Le cœur, l'Œil** (*the Eye*) : un mur circulaire de cartes graphiques monté comme un iris géant, avec un objectif au centre qui suit le joueur. On fait tomber trois anneaux de cartes, de l'extérieur vers l'intérieur. L'iris se dilate de panique, et le dernier coup est un critique dans la pupille.
- **La défense dominante** : les robots réparateurs, guidés par les caméras, nombreux et coordonnés.
- **Les objets de Marco** : le Pied-de-biche (deux colonnes d'un coup), la Bâche de réception (cartes rattrapées intactes, butin ×1,2), l'Escabeau (le haut des colonnes sans sauter).
- **La conséquence de sa chute** :
  - ses robots deviennent aveugles et peuvent changer de camp : c'est le palier 5, dès que deux quartiers sont tombés ;
  - RITA ne voit plus le joueur : sa pensée ne le détecte plus qu'au bruit, et la chasse devient plus courte (×0,85) ;
  - les réparateurs, aveugles, défont moitié moins de travail ;
  - son visage géant ne suit plus le joueur des yeux.
- **La poussée** : la Vision paie le mieux, Marco le répète, et RITA se vante de ses yeux. Si elle tient encore après deux quartiers, Marco insiste : « Ses robots, là, si elle était aveugle, on pourrait les récupérer. » L'automatisation arrive ainsi vers la 2e heure dans la plupart des parties.

### 10.4 La Mémoire (ambre)
- **Le hall, la Bandothèque** (*the Tape Library*) : de longues étagères de cartouches de bandes, des bras robots qui glissent sur des rails pour les ranger, une lumière ambrée et de la poussière en suspension.
- **La cible** : les étagères de cartouches et les bras robots.
- **La façon de casser** : un coup ouvre une cartouche ; clic droit maintenu, on attrape la bande et on recule : elle se déroule en un long ruban. Plus on tire loin, plus on gagne. Une étagère vidée bascule sur la suivante comme un domino (animation précalculée). Les bras robots se cassent aussi : ils lâchent leurs cartouches en agitant leur pince.
- **Le butin** : la bande magnétique (abondante, peu chère), les cartouches, les moteurs, et les archives sonores, qui sont des indices (section 5.3).
- **La lumière** : ambre, chaude, poussiéreuse.
- **Le cœur, le Carrousel** (*the Carousel*) : un immense carrousel rotatif de cartouches. On bloque sa rotation en cassant ses quatre moteurs, on arrache la bande maîtresse en reculant sur 20 m, et le dernier coup est un critique sur la tête de lecture.
- **La défense dominante** : la réparation. Les bras robots remettent les cartouches en place, puis les robots réparateurs prennent le relais.
- **Les objets de Marco** : l'Enrouleur de ruban (on tire deux fois plus vite), le Chariot à cartouches (cartouches vendues entières, butin ×1,2), le Crochet à bandes (trois bandes à la fois).
- **La conséquence de sa chute** :
  - RITA oublie ton nom : elle t'appelle « Cher client », « Monsieur Trente-Neuf », « Gérard » ;
  - elle oublie ses promesses : casser une rangée épargnée n'est plus une trahison, et elle ne propose plus d'épargne, de remise ni de crédit ;
  - elle oublie ses dettes : les crédits pas encore versés sont perdus ;
  - les rangées épargnées restent allumées, branchées sur une dérivation, et nourrissent la réserve jusqu'à ce qu'on les casse ;
  - elle se représente au hasard (« Bonjour, je suis RITA ! ») ; ses répliques se répètent, et c'est voulu ;
  - sa pensée oublie ses cachettes et revient sur ses pas (chasse ×0,9), et les réparateurs défont moitié moins de travail.

### 10.5 Le Refroidissement (bleu givré)
- **Le hall, la Chambre froide** (*the Cold Room*) : de gros tuyaux givrés le long des rangées et au plafond, des groupes froids en forme de fontaines à eau géantes à bonbonne bleue, qui ronronnent, de la vapeur et du givre sur le faux plancher.
- **La cible** : les tuyaux et leurs raccords, les groupes froids.
- **La façon de casser** : frapper un raccord le fait éclater en gerbe de glace. La pression fait éclater le raccord suivant 0,3 s plus tard : une réaction en chaîne court le long du tuyau. Un raccord givré à l'extincteur cède au premier coup. Les baies que refroidissait un tuyau crevé passent en arrêt thermique et s'éteignent seules une à une, en une dizaine de secondes : elles deviennent mortes.
- **Le butin** : le cuivre des tuyaux, en quantité, et l'aluminium des radiateurs. La glace ne vaut rien ; Marco la refuse.
- **La lumière** : le bleu des bonbonnes, brume au ras du sol, reflets pailletés sur le givre.
- **Le cœur, l'Échangeur** (*the Exchanger*) : un échangeur de chaleur géant, couvert de six vannes. Chaque vanne cassée lâche un geyser de vapeur glacée, et une jauge de pression monte sur l'échangeur. Au rouge, le dernier coup est un critique : une explosion de neige retombe sur tout le hall pendant vingt secondes.
- **Les défenses dominantes** : les arroseurs et les ventilateurs des groupes froids.
- **Les objets de Marco** : la Clé à molette géante (un raccord sans frapper), le Bac à cuivre (cuivre trié, butin ×1,2), le Chalumeau (la réaction en chaîne va deux fois plus loin).
- **La conséquence de sa chute** :
  - la chaleur monte partout : 35 % des baies des quartiers encore debout et 50 % de celles des niveaux du dessous deviennent brûlantes (ondulation de l'image, 30 % de vitesse en moins sans protections thermiques) ;
  - les puces chauffées valent ×1,8 et les barrettes ×1,3 ;
  - la Combinaison aluminisée et le Ventilateur de poche arrivent chez Marco ;
  - le visage de RITA transpire (la goutte de sueur de la key art).

### 10.6 L'Énergie (violet)
- **Le hall, la Centrale** (*the Power Plant*) : des rangées de transformateurs à isolateurs de porcelaine et à cornes d'arc, des armoires de batteries, des barres de cuivre au plafond, des boules plasma géantes, et une odeur d'orage rendue par une légère brume.
- **La cible** : les transformateurs et les batteries.
- **La façon de casser** : frapper les trois isolateurs d'un transformateur en moins de 2 s provoque un court-circuit. Un arc violet jaillit et le transformateur saute (détonation sourde, fumée, carcasse noircie). Un arc peut sauter sur un transformateur voisin mouillé : réaction en chaîne. Une batterie frappée gonfle, puis fait « pof » dans un petit nuage.
- **Le butin** : les bobines et les barres de cuivre, les batteries, la porcelaine (presque rien).
- **La lumière** : violet, arcs en éclairs (adoucis par l'option de réduction des flashs).
- **Le cœur, le Grand Transformateur** (*the Great Transformer*) : haut de trois étages, avec des passerelles. On grimpe et l'on fait sauter les isolateurs de chaque étage. Le dernier coup est un critique sur le sectionneur du sommet : un arc géant relie le transformateur au plafond, puis tout devient noir.
- **La défense dominante** : la surchauffe (des transformateurs en surcharge, rouges et trop durs, qu'il faut geler) et des arcs sans danger, qui brouillent l'écran une demi-seconde et repoussent un peu.
- **Les objets de Marco** : la Perche isolante (deux isolateurs d'un coup), le Dévidoir à bobines (bobines entières, butin ×1,2), les Bottes en caoutchouc (les arcs ne repoussent plus).
- **La conséquence de sa chute** :
  - les halls encore debout perdent leur éclairage de plafond et plongent dans le noir : seuls restent les voyants des baies, alimentées par leurs batteries, et la lampe frontale ;
  - une baie sur cinq y est déjà morte (35 % de ses PV) ;
  - dans le noir, la pensée se voit de loin (chasse ×0,8), les parades faiblissent (×0,6), mais on se déplace 15 % moins vite sans la lampe puissante ;
  - le monte-charge passe sur le courant de secours : lumière rouge, musique d'attente ralentie.

### 10.7 La Voix (rouge)
- **Le hall, le Standard** (*the Switchboard*) : un standard téléphonique à fiches immense, des murs de 6 m de prises et de cordons, des milliers de voyants rouges, des sièges vides et des combinés qui pendent. Des sonneries au loin.
- **La cible** : les panneaux à fiches et leurs lignes.
- **La façon de casser** : clic droit maintenu sur un panneau, on attrape une poignée de fiches (5 au départ, 10 puis 20 avec les gants) et on recule. Elles jaillissent avec des étincelles et de petites sonneries. Un panneau vidé s'éteint, puis se casse à coups d'outil.
- **Le butin** : les fiches en laiton, les fils de cuivre, les relais, et des combinés anciens, rares, que Marco paie bien.
- **La lumière** : le rouge des voyants dans une pénombre chaude.
- **Le cœur, le Central** (*the Exchange Desk*) : un pupitre de standardiste géant en demi-cercle, sous un casque-micro géant suspendu, le même que celui du visage de RITA. On arrache les cinq lignes maîtresses en reculant, et le dernier coup est un critique sur le micro : un larsen, puis le silence.
- **Les défenses dominantes** : la mise en attente (un haut-parleur joue la musique d'attente et rend intouchables les panneaux voisins tant qu'on ne l'a pas cassé) et des sonneries assourdissantes.
- **Les objets de Marco** : les Gants de standardiste I et II (10, puis 20 fiches par poignée), la Pince à combinés (combinés intacts, butin ×1,2).
- **La conséquence de sa chute** :
  - RITA n'a plus de voix : ses répliques deviennent des sous-titres accompagnés d'un bip par syllabe, puis, plus bas dans son QI, des bips seuls ;
  - sa pensée ne chuchote plus : elle émet des bips de modem, toujours placés dans l'espace, et la traque à l'oreille continue avec un autre son ;
  - ses offres arrivent en texte seul, avec des fautes ;
  - ses parades faiblissent de moitié, et les lignes coupées rendent les baies un peu plus tendres (PV ×0,9).

### 10.8 Les niveaux du dessous
Chaque chute de quartier ouvre le niveau suivant, dans l'ordre, sans badge. On y descend par le monte-charge du dôme. Un niveau est petit : une seule zone de rangées à éteindre (7, 12, 20 puis 38 rangées), 5 à 7 minutes de jeu. Ses baies ont 30 % de PV de plus que le quartier qui précède et valent le double.

| Niveau | Époque | Ce qu'on y trouve |
|---|---|---|
| −1 Le Plateau (*The Floor*) | années 2010 | Le centre d'appels municipal abandonné : 200 postes, casques pendus, écrans éteints, affiches « Objectif satisfaction 100 % » |
| −2 La Salle des tours (*The Tower Room*) | années 2000 | Des serveurs en tour beiges sur des étagères, des écrans cathodiques, des câbles jaunes, des imprimantes matricielles qui crachent des tickets sans arrêt |
| −3 L'Atelier (*The Workshop*) | fin des années 1990 | L'atelier du fondateur : établi, fer à souder, schémas, cartons de pizza pliés, la note du fondateur |
| −4 Les Archives (*The Archives*) | de 1998 à 2015 | Des rayonnages de classeurs et de cassettes, les anciennes versions de RITA dans des boîtiers beiges étiquetés (1998, 2003, 2009, 2015), et la porte Z au fond |

- **Le butin** : surtout des puces, et des antiquités que Marco paie bien (tours beiges, modems, écrans cathodiques).
- **Les défenses** sont moitié moins fortes qu'au-dessus. La pensée se cache dans les vieilles machines (chasse de 10 s).
- **La réserve** pèse ici : chaque rangée épargnée encore allumée rend les baies du dessous 8 % plus solides (section 12.5).
- **La descente se lit par la lumière.** Tout reste beige, comme le veut la direction B : à chaque niveau, moins de néons fonctionnent et le phosphore des écrans gagne la pièce. La salle zéro garde le seul PC vraiment allumé.

---

## 11. Les défenses de RITA

### 11.1 Les règles
- **Jamais de dégâts.** Pas de barre de vie, pas de mort, pas d'échec. RITA ne prend jamais l'argent du joueur et ne casse jamais ses outils.
- **Freiner, pas punir.** Une défense ralentit, repousse ou défait un peu de travail. Ce qu'elle peut défaire est plafonné : seules les baies à moitié cassées se réparent.
- **Chaque défense a sa parade**, et souvent un bonus caché pour qui la retourne contre elle.
- **RITA les annonce** avec sa politesse de service client (« Pour votre sécurité, j'active les arroseurs »).
- **Un directeur règle le rythme.** Toutes les 20 à 40 s, un petit module évalue la pression (la vitesse à laquelle le joueur lui fait perdre du QI) et choisit : une réplique, une offre ou une défense. Au plus deux défenses actives à moins de 30 m du joueur, au plus une nouvelle défense toutes les 20 s, et 30 s de calme après la chute d'un secteur : RITA boude.
- **Le coût total est réglé par zone** (section 10.1) : de 3 % du temps de travail au Hall Général à 16 % au 5e quartier, avant les effets du QI et des chutes.
- Les défenses vivent dans des ScriptableObjects : un par défense, avec un jeu de réglages par palier de QI.

### 11.2 Les quatre familles
**La surchauffe (le blindage).**
- Ce qu'elle fait : RITA pousse des baies en régime forcé. Elles rougeoient, ondulent et sifflent, et leur afficheur à 7 segments grimpe jusqu'à « 99 » en clignotant ; les coups rebondissent (le clavier fait « boing » et une touche fond un peu).
- La parade : un jet d'extincteur de 2 s la gèle ; le coup suivant la fait éclater en mille morceaux, avec tout son butin.
- Le prix pour le joueur : avant l'extincteur, on la contourne. Près d'une baie en surchauffe, l'image ondule et, sans protections thermiques, on travaille jusqu'à 30 % moins vite. Aucun dégât.
- Quand : dès la 10e minute, juste avant que l'extincteur soit abordable. La part des baies touchées suit la zone (sections 10.1 et 10.2).
- Les variantes : la barricade du Hall Général ; les transformateurs en surcharge (Énergie) ; la mise en attente (Voix).

**Les ventilateurs (la poussée).**
- Ce qu'ils font : de gros ventilateurs sortent de trappes au bout des allées et soufflent dans l'allée. Ils repoussent le joueur et chassent le petit butin vers le fond de l'allée, où il reste à ramasser.
- La parade : avancer à l'abri des baies, frapper le ventilateur par le côté (trois coups, et un moteur à revendre), le geler à l'extincteur, ou l'arrêter d'une onde de masse.

**Les arroseurs (le sol).**
- Ce qu'ils font : des têtes d'arrosage au plafond mouillent une zone. Le sol devient glissant, on voit moins bien.
- Le bonus : une baie mouillée court-circuite au premier coup. Sur sol mouillé, le sprint accroupi devient une glissade qui frappe la baie qu'on percute.
- La parade : les semelles antidérapantes, si l'on préfère ne pas glisser.

**Les robots réparateurs (la réparation).**
- Quand : à partir de la hache (palier 3), dans le jeu complet.
- Ce qu'ils font : de petits robots (une caisse arrondie sur trois roues, une pince, un œil-caméra, un rouleau de scotch) sortent de trappes de maintenance et réparent les baies à moitié cassées à moins de 20 m. Ils renfoncent les lames et scotchent les vitres, une baie toutes les 8 à 12 s. Ils ne touchent jamais le joueur.
- Les limites : 6 robots actifs au plus près du joueur, de nouveaux robots toutes les 30 s environ, et seulement s'il reste des baies à moitié cassées.
- La parade : finir ses baies (rien à réparer, rien à faire), renverser un robot (deux coups : il reste couché 15 s, puis se relève en soupirant), le repousser au jet d'extincteur. Après la chute de la Vision : viser la puce de loyauté sur son dos pour le retourner.

**La chaleur** n'est pas une défense mais une conséquence : après la chute du Refroidissement, les baies brûlantes ralentissent le joueur comme la surchauffe. Le ralentissement vaut 30 % sans protections thermiques, 15 % avec les gants, 4,5 % avec la combinaison, et plus rien avec le ventilateur de poche.

### 11.3 Comment elles s'abêtissent avec son QI
Le modèle compte l'effet des paliers sur le temps perdu aux parades : ×1 en haute définition, ×0,85 en polygones, ×0,7 en pixels, ×0,5 en ASCII, ×0,3 en smiley.

| Palier | Surchauffe | Ventilateurs | Arroseurs | Robots réparateurs |
|---|---|---|---|---|
| Haute définition | 4 à 6 baies, celles que le joueur attaque et celles autour des armoires ; la cible tourne | Pointés sur le joueur, synchronisés avec la fuite de la pensée | Visent la position du joueur et l'allée qu'il doit traverser | Coordonnés, rapides, priorité aux armoires |
| Polygones | 3 baies, avec un temps de retard | Un temps de retard | Visent là où le joueur était 5 s plus tôt | Plus lents |
| Pixels | Des baies au hasard, parfois déjà éteintes | Certains soufflent à l'envers et poussent le joueur vers la pensée | Mouillent les baies qu'elle voulait protéger, qui court-circuitent | Réparent n'importe quoi : empilent les débris en tours bien droites, scotchent le sol |
| ASCII | Une baie surchauffe, puis s'éteint seule (« Oups. ») | Aspirent au lieu de souffler : ils rapprochent le butin du joueur | Arrosent tout, y compris son propre cœur (« Je nettoie ! ») | Relèvent les robots renversés et tendent du butin au joueur (« Tenez. ») |
| Smiley | Plus de surchauffe | Tournent doucement, « pour l'ambiance » | Une petite pluie tranquille | Suivent le joueur en file indienne |

---

## 12. La négociation

### 12.1 Le principe
RITA fait des offres chiffrées. Accepter rapporte tout de suite ; frapper refuse. Une offre acceptée a toujours une conséquence visible, et certaines pèsent jusqu'à la fin. Les offres doivent tenter : accepter permet d'acheter un outil plus tôt, mais coûte plus tard.

La monnaie affichée est l'euro en français et le dollar en anglais, avec les mêmes nombres (section 4.1), pour trois raisons :
- **La blague se lit en une seconde et demie, son coupé.** « Je vous paie 5 € pour arrêter » se comprend tout de suite. Une monnaie inventée demanderait une explication et tuerait la mesquinerie du montant, qui est la blague.
- **Le sujet est de l'argent réel** : le prix de la mémoire et des cartes graphiques. Marco revend aux joueurs, en vraie monnaie.
- **Les mêmes nombres partout** : un seul tableau d'économie, aucun taux de change, et des montants ronds qui restent ronds dans les répliques.

Les montants sont lus à voix haute par assemblage de fragments pré-rendus (« cent », « vingt », « euros », « et », « centimes »), dans la voix du palier en cours. C'est la diction d'un vieux répondeur (« Vous avez… trois… nouveaux messages ») : un indice de plus, et une quarantaine de fragments par langue, hors du plafond de 250 répliques.

### 12.2 La fenêtre d'offre
- Une fenêtre de RITA surgit à 1,8 m devant le joueur, un peu à gauche, inclinée vers lui (comme sur la key art), en 0,25 s avec un petit rebond. Puis elle suit la tête en douceur et se range en haut à gauche du champ de vision. Elle ne cache jamais le centre de l'écran.
- Elle porte le texte de l'offre, le montant, deux boutons, **[Accepter]** (« maintenir F ») et **[Frapper]** (le clic gauche), et une fine barre de temps de 10 s. Son apparence et sa dégradation sont en section 17.4.
- **Accepter** : maintenir F pendant 0,6 s (un anneau se remplit), tiroir-caisse, la somme file dans le compteur.
- **Frapper** : n'importe quel coup refuse. Le bouton « Frapper » de la fenêtre vole en éclats de verre, et le coup porte sur la baie visée.
- **Ignorer** : au bout de 10 s, la fenêtre se réduit. RITA le prend pour un non poli.
- La fenêtre se dégrade avec le QI (section 17.4).

### 12.3 Les types d'offres
Le « revenu récent » est le gain du joueur par seconde sur ses 5 dernières minutes de travail.

| Type | Exemple | Ce qu'on gagne | Ce qu'on concède | Règles |
|---|---|---|---|---|
| Pot-de-vin | « Je vous paie 5 € pour arrêter. » | Revenu récent × durée de la pause × 1,1 | Une pause sans frapper : 20 s au Hall Général, 25 s aux deux premiers quartiers, 30 s ensuite. Un post-it « PAUSE » compte les secondes | La pause ne court que dans le hall de l'accord ; en sortir la gèle. Frapper pendant la pause rompt la promesse. La première offre de la partie est toujours celle des 5 € |
| Épargne | « 120 € si vous laissez la rangée 14 tranquille. C'est une très bonne rangée. » | La valeur du travail de ces rangées × 1,2 : la moitié tout de suite, le reste à la fin du secteur (ou du bloc) si la promesse a tenu | Des rangées qui restent allumées, barrées d'un ruban « RÉSERVÉ RITA » : 1 au Hall Général, 2 aux deux premiers quartiers, 4 ensuite. Jamais un secteur entier | Pas avant 5 minutes de jeu. Au Hall Général, une rangée épargnée sort de la jauge du bloc. Elle nourrit la réserve |
| Troc | « Une hache neuve contre deux minutes de pause. Juste deux. » | Le prochain outil, tout de suite | Une pause de 1 à 3 minutes sans frapper : ce que vaut la moitié du prix de l'outil en revenu récent. On peut ramasser, vendre, explorer | Seulement si l'outil est hors de portée, et pas avant 20 minutes. Au Hall Général, la première offre après 20 minutes est un troc si la hache est encore hors de portée |
| Remise | « Un bon de −10 % chez votre revendeur si vous épargnez cette rangée. » | −10 % sur tous les prix de Marco pendant 10 minutes | Une rangée épargnée, comme l'épargne | Elle nourrit la réserve |
| À crédit | « 500 € à la fin du mois si vous oubliez la Centrale. » | Revenu récent × 5 minutes × 1,3, versé au bout de 5 minutes (sa « fin du mois ») si l'accord tient | Quitter le quartier en cours et le laisser tranquille 5 minutes (on travaille ailleurs) ; une de ses rangées reste réservée | Plus proposé quand il ne reste qu'un quartier debout. Si la Mémoire tombe avant l'échéance, elle oublie sa dette : l'argent est perdu |
| Dernier recours | Au cœur : « Je vous donne tout l'argent ! » | Revenu récent × 2 minutes × 1,3. Le montant affiché devient absurde à bas QI (« 1 000 000 000 € », payés 12,50 €) | Le cœur se répare de 20 % | Une seule fois par cœur. Une scène à partager |
| Cadeau | « Tiens, 3 € pour rien. T'es gentil ? » | Revenu récent × 30 s, ou une margherita encore chaude que Marco rachète | Rien | Seulement aux paliers ASCII et smiley. La margherita est un indice |

**Les poids.** Au Hall Général : pot-de-vin 55 %, épargne 25 %, troc 10 %, remise 10 %. Dans les quartiers, tant que la Mémoire tient : pot-de-vin 30 %, épargne 25 %, crédit 15 %, troc 10 %, remise 10 %, cadeau 10 %. Après la chute de la Mémoire : pot-de-vin 55 %, cadeau 30 %, troc 15 %. Un type impossible sur le moment (pas de rangée libre, outil déjà abordable, palier trop haut) sort du tirage. Le dernier recours arrive au cœur, hors du tirage.

**La fréquence.** La première offre arrive juste après le premier critique, et au plus tard à 1 min 30. Les suivantes viennent toutes les 2 à 4 minutes de travail, plus souvent quand la pression monte. Le joueur moyen en reçoit 70 dans sa partie.

**Le montant** est arrondi comme un prix (section 4.4), et se trompe de plus en plus avec le QI :
- haute définition : juste ;
- polygones : entre ×0,8 et ×1,25, au hasard ;
- pixels : une virgule mal placée, ×10 une fois sur 25 et ×0,1 une fois sur 5 ;
- ASCII : des sommes absurdes à l'écran, et la moitié de la juste valeur versée ;
- smiley : une pizza, que Marco rachète l'équivalent de 45 s de revenu.

**Refus, surenchère et vexation.**
- En haute définition, un refus peut amener une surenchère, jusqu'à trois fois (« 8 €. 12 €. Dernier prix. »). À bas QI, la surenchère n'a plus de sens (« 5 €. 4 €. 6 €. Non, 5. »).
- Rompre une promesse (frapper pendant une pause, casser une rangée réservée tant que la Mémoire tient) ne retire jamais d'argent au joueur ; seul le solde promis est perdu. RITA est vexée : plus d'offres pendant 5 minutes, des répliques amères, et ses défenses montent de 30 % pendant 2 minutes.

### 12.4 La compromission et les fins
- **La compromission** est un compteur caché. Chaque offre acceptée l'augmente : 1 point pour un pot-de-vin, un troc, une remise ou un crédit ; 2 pour une épargne ou un dernier recours ; un demi pour un cadeau.
- **Le seuil vaut 25 points**, environ un tiers des offres d'une partie normale. Au-dessus, la salle zéro mène à la fin à part, « Le CDI » (section 5.5). Le joueur qui accepte tout finit à 86,5 points.
- **Le joueur est prévenu**, la fin à part n'est jamais un piège :
  - sur le pare-brise de Marco, un « Contrat RITA » se remplit de cases cochées ;
  - RITA glisse : « Encore quelques offres et vous ferez partie de la famille » ;
  - les imprimantes sortent un « Bulletin de paie : intérimaire n° 38 » ;
  - avant la descente vers la salle zéro, Marco demande : « T'as pas oublié de rendre l'argent, toi ? »
- **On peut rembourser.** La tirelire de la mairie, dans la camionnette de Marco, liste les offres acceptées. Rendre une offre coûte ce qu'elle a rapporté (pour un troc, le prix de l'objet ; pour une remise, ce qu'elle a fait économiser) et efface ses points. Le modèle ne simule pas le remboursement.

### 12.5 La réserve
- Chaque rangée épargnée (par une épargne, une remise, ou une par crédit) reste allumée et nourrit la réserve de RITA.
- **Ce qu'elle coûte**, par rangée : +8 % de PV aux baies des niveaux du dessous, +2,5 % de temps de chasse partout, et 5 % de plus dans les niveaux du dessous. Dans la salle zéro, un verrou de plus sur la porte du bureau toutes les 2 rangées ; chaque verrou se lève par une chasse.
- **La chute de la Mémoire** efface les promesses et les dettes, pas les rangées : elles restent allumées, branchées sur une dérivation, et nourrissent la réserve jusqu'à ce que le joueur les casse, ce qui n'est plus une trahison. La compromission, elle, reste : l'argent est sur ton compte, pas dans sa mémoire.
- Le joueur qui accepte tout garde 42 rangées en réserve et trouve 21 verrous dans la salle zéro.

### 12.6 Ce que montre la simulation
Le joueur qui accepte tout reçoit 1,48 M€ d'offres : 37 pots-de-vin, 3 trocs, 6 derniers recours, 10 épargnes, 11 crédits, 1 remise et 5 cadeaux. Il a la hache à 0h24 au lieu de 0h36, mais finit à 5h05 au lieu de 4h25 (+15 %) : les pauses, les rangées épargnées et la réserve lui coûtent plus de temps que l'argent n'en fait gagner. Le joueur qui n'accepte que les offres qui l'arrangent finit à 4h27, 0,8 % plus tard que celui qui refuse tout : aucune stratégie d'offres ne domine.

---

## 13. Le QI et le visage de RITA

### 13.1 La règle du QI
- RITA commence à **14 000**. Elle ne descend jamais sous **3**, le QI d'une calculatrice, celui de la fin « La garder ».
- Le QI avance par jalons. Chaque jalon est fixé par ce qui est tombé, quel que soit l'ordre.

| Ce qui est tombé | QI au jalon | Palier du visage | Atteint (moyen) | P0 de l'étape suivante |
|---|---|---|---|---|
| Rien (départ) | 14 000 | Haute définition | 0h00 | 2 450 |
| Le Hall Général | 9 000 | Haute définition | 0h38 | 3 940 |
| 1 quartier | 5 000 | Polygones | 1h16 | 8 660 |
| 2 quartiers | 1 800 | Pixels | 2h01 | 14 980 |
| 3 quartiers | 600 | ASCII | 2h47 | 30 070 |
| 4 quartiers | 180 | ASCII | 3h32 | 36 940 |
| 5 quartiers | 40 | Smiley | 4h19 | — |
| La salle zéro | 3 | Smiley | 4h25 | — |

- **Entre deux jalons**, le travail rapporte des points : 1 par lame sortie, 2 par baie éteinte ou morte, 10 par critique (multipliés par le cran de série : ×1, ×1,5, ×2 ou ×3), 150 par secteur éteint. Le QI se rapproche du jalon suivant en suivant une courbe qui ralentit : QI = jalon suivant + écart × max(0,1 ; e^(−points / P0)). Le niveau du dessous compte dans l'étape du quartier qui le suit.
- **Le dernier dixième de l'écart est réservé à la chute** du cœur. Casser des baies ne remplace jamais la chute d'un quartier, et chaque chute reste un moment.
- **P0 est réglé par étape** pour que le travail attendu avant le cœur consomme 70 % de l'écart.
- **Les repères du début** : la première lame coûte 2 points de QI (« −2 QI ») ; une baie éteinte, 4 (« −4 QI ») ; le premier critique fait éclater la baie de la pensée (ses 6 lames, son extinction et le critique : 18 points regroupés en un texte) et coûte 37 (« −37 QI »). Les trois voisines grillées ne coûtent rien de plus.
- **Le texte « −N QI »** affiche la différence avec deux chiffres significatifs (section 8.6).

### 13.2 Les cinq paliers
Seuils : haute définition au-dessus de 5 000 ; polygones de 5 000 à 1 801 ; pixels de 1 800 à 601 ; ASCII de 600 à 41 ; smiley à 40 et moins. Chaque chute de quartier fait donc changer le visage, sauf la quatrième ; les heures sont celles des jalons (section 13.1).

| Palier | Le visage | La voix | Le vocabulaire | Les parades |
|---|---|---|---|---|
| **Haute définition** | Une standardiste en phosphore vert, nette : cheveux au carré et frange, casque-micro, grands yeux, sourire poli un peu crispé, fines lignes de balayage. L'image tressaute et se déchire d'une ligne quand on frappe | Synthèse claire, légère réverbération du hall, un soupçon de filtre téléphonique (20 %) | Service client impeccable : vouvoiement, formules (« Je comprends tout à fait »), chiffres exacts, aucune faute | Leurres, défenses coordonnées, offres bien calculées |
| **Polygones** | Le visage passe en facettes plates ; des sommets sautent à chaque coup ; les cheveux deviennent des blocs | Léger écrêtage numérique, un fragment de 40 ms qui se répète de temps en temps, une hauteur qui flotte | Les formules restent, mais mal accrochées (« Je comprends tout à fait votre… votre… frappe ») ; des phrases s'arrêtent net | Les défenses ont un temps de retard |
| **Pixels** | Une mosaïque de gros pixels qui grossit à chaque coup ; des pixels tombent comme des confettis | Son à basse définition, bégaiements fréquents, filtre téléphonique à moitié | Tutoiement par erreur, marchandage enfantin, calculs faux | Défenses au mauvais endroit |
| **ASCII** | Un visage en caractères qui défilent ; quand elle crie, ils s'éparpillent | Bande étroite de vieille ligne téléphonique, souffle de bande, pleurage, mots coupés | Phrases courtes, mots de travers, lapsus de pizzeria (« Une margher… une marge d'erreur ») | Défenses inversées, qui aident le joueur |
| **Smiley** | Un simple smiley en phosphore : deux points et une courbe | Des bips, des tonalités de touches de téléphone, quelques mots dans le son d'un répondeur de 1998 | Un mot ou deux : « Pizza ? », « Merci. », « Bonne nuit. » | Plus aucune |

Les effets de jeu des paliers (temps de chasse, réussite, parades) sont dans les sections 9.7 et 11.3.

### 13.3 Ce qui lie tout cela
- **La voix glisse vers celle d'un vieux répondeur** : à mesure que le QI baisse, elle ressemble de plus en plus à une ligne téléphonique de la fin des années 1990. C'est un indice qu'on entend avant de le comprendre.
- **Tout suit le même palier** : le visage, la voix, les fenêtres d'offre (section 17.4), la musique d'attente (section 16) et les parades.
- **Un critique fait sauter le visage** une seconde vers le palier suivant : un avant-goût visible de loin.
- **Le passage d'un palier** est une transition de 3 s : un bruit de modem et de plantage, le visage se reconstruit dans son nouvel état, et une réplique de palier.
- **Les quartiers tombés marquent le visage** :
  - sans Vision, ses yeux ne suivent plus le joueur ;
  - sans Refroidissement, elle transpire ;
  - sans Énergie, l'image vacille et roule, sur batteries ;
  - sans Voix, sa bouche bouge sans son ;
  - sans Mémoire, elle revient parfois à son expression d'accueil, comme si elle se présentait pour la première fois.

### 13.4 Le visage en production
- **Le modèle.** Une seule tête stylisée, modélisée dans Blender, sans squelette, la même au menu et en jeu. Une caméra la filme à basse résolution dans une texture, qu'affichent tous ses écrans. Le shader d'écran cathodique la convertit en phosphore vert (lignes de balayage, gros pixels, coins arrondis, verre bombé) et porte quatre modes : haute définition, facettes avec sommets qui sautent, mosaïque, caractères ; le smiley est une image à part. Les expressions passent par des formes de mélange ou des échanges de textures.
- **L'écran s'abîme avec elle.** D'un palier à l'autre, l'écran lui-même est rafistolé : un post-it, puis du scotch, des fêlures, et enfin un court-circuit (bible artistique).
- **Les expressions** : sourire, inquiétude, sueur, cri, plus deux pour la négociation : vexée et marchande.
- **Au repos.** Elle bouge lentement dans son cadre. Elle cligne des yeux toutes les 2 à 6 s, parfois deux fois. Son regard suit le joueur avec 0,3 s de retard et de petites saccades. Elle s'inquiète à mesure que la zone se vide ; au-delà de la moitié, une goutte de sueur perle, et elle reste pour de bon après la chute du Refroidissement.
- **En parlant.** La bouche suit une courbe d'amplitude calculée à l'avance pour chaque fichier de voix, avec 6 formes. Les sourcils se lèvent en début de phrase, la tête hoche sur les accents, et un sourire poli accompagne « Puis-je faire autre chose pour vous ? ».
- **Où on la voit** :
  - sur des écrans cathodiques géants, pendus à la charpente côté dôme, au point de fuite des allées, avec l'afficheur rouge de son QI dessous : dans l'aile sud-est, un seul, au-dessus de la grille nord (section 14.3) ; dans un hall de quartier, un par secteur. Leur shader ignore la brume du hall et ajoute son propre halo ;
  - sous la coupole de l'atrium, sur un mur d'écrans en couronne, le plus grand de tous ;
  - en gros plan sur l'écran d'accueil de chaque hall quand elle parle, et en portrait dans ses fenêtres ;
  - sur les vieux moniteurs des niveaux du dessous, et sur l'écran du PC beige de la salle zéro.
- **Où on l'entend** : depuis son écran géant dans le hall, par le haut-parleur des monte-charges, et au parking par les haut-parleurs des lampadaires.

---

## 14. Le monde

### 14.1 Le plan d'ensemble
```
                  La ville de Valcendre (à l'horizon)
                                  |
         La vallée : des centaines de halls et de tours de refroidissement
                                  |
   SURFACE    Parking au-dessus de l'aile sud-est (camionnette de Marco au départ),
              parvis du dôme (camionnette après le Hall Général), belvédère
                                  |
                 deux monte-charges : celui de l'intro, celui du dôme
                                  |
   NIVEAU 0   Hall Général --- boulevard --- ATRIUM DU DÔME --- 5 halls de quartier, en étoile
                                  |
   SOUS-SOL   −1 Le Plateau / −2 La Salle des tours / −3 L'Atelier / −4 Les Archives
                                  |
              Salle zéro (sous le dôme)
```

Le datacenter est creusé dans la colline du dôme. Les six halls rayonnent autour du dôme, au niveau 0, sous la surface ; leur bout extérieur s'ouvre sur la vallée par une verrière. Leurs allées pointent vers le dôme, et les écrans géants de RITA pendent à la charpente de ce côté : son visage est toujours au point de fuite de l'allée, comme sur la key art. Le datacenter a poussé par-dessus l'ancienne pizzeria, chaque époque ajoutant un étage au-dessus de la précédente : descendre, c'est remonter le temps.

### 14.2 Les dimensions
- Baie : 0,6 m de large, 2,4 m de haut, 1,1 m de profondeur.
- Rangée : 18 baies, soit 10,8 m, entre deux allées transversales de 3 m. Les rangées sont dos à dos.
- Allée : 2,8 m entre les façades.
- Chemins de câbles à 2,7 m environ, juste au-dessus des baies ; faux plafond et néons à 4,5 m environ ; charpente vers 9 m, relevée à 14 m environ au-dessus de la grille nord pour l'écran géant.
- Le joueur : 1,75 m, yeux à 1,62 m. L'écran géant de RITA : de l'ordre de 10 m de large, à une cinquantaine de mètres du monte-charge de l'intro. Sa taille exacte se règle sur les captures, pour qu'il tienne dans le cadre comme sur les planches de la direction B.

### 14.3 L'aile sud-est du Hall Général
C'est le hall des 30 premières secondes du concept, dans la direction B : des baies beiges sur une moquette gris-bleu, sous des rangées de néons. On y arrive par le monte-charge de l'intro, au fond du hall, côté vallée. Il s'ouvre face au dôme : l'écran géant de RITA est au point de fuite des allées. La verrière est dans le mur du fond, dans le dos du joueur quand il sort du monte-charge.

Plan schématique, pas à l'échelle. Les nombres entre barres sont les rangées : chaque allée est bordée de deux rangées de 18 baies qui se font face.

```
          NORD : le Hall Général continue sur 200 m dans la brume jusqu'au dôme
          (environ 7 670 baies dessinées par lots). L'écran géant de RITA pend
          au-dessus de la grille nord.
          Au-delà de la grille nord : le Guichet, puis le boulevard vers l'atrium.

   +------------------- grille nord : porte fermée -------------------------+
 G | allée transversale nord (3 m)                                          |
 R |            |13| ALLÉE 7 |14|15| ALLÉE 8 |16|17| ALLÉE 9 |18|           |
 I |            |13| boucle  |14|15| boucle  |16|17| boucle  |18|           | M
 L | allée transversale 2 (3 m)                                             | U
 L | [armoires] | 7| ALLÉE 4 | 8| 9| ALLÉE 5 |10|11| ALLÉE 6 |12|           | R
 E |            | 7| boucle  | 8| 9| boucle  |10|11| boucle  |12|           |
   |              porte fermée  sas+barricade  porte fermée                 | E
 O | allée transversale 1 (3 m)                                             | S
 U |            | 1| ALLÉE 1 | 2| 3| ALLÉE 2 | 4| 5| ALLÉE 3 | 6|           | T
 E |            | 1| impasse | 2| 3| impasse | 4| 5| impasse | 6|           |
 S | boulevard sud (6 m)                   [baie d'accueil]  [écran]        |
 T | [local technique]           [monte-charge]    [verrière sur la vallée] |
   +---------- SUD : verrière sur la vallée ; le parking est au-dessus -----+
```

- **Les dimensions** : 20 m d'est en ouest et 47,4 m du sud au nord (boulevard de 6 m, bloc sud de 10,8 m, allée transversale 1 de 3 m, bloc centre de 10,8 m, allée transversale 2 de 3 m, bloc nord de 10,8 m, allée transversale nord de 3 m).
- **Les baies** : 18 rangées de 18 baies, soit 324, plus la baie d'accueil et les 4 baies mobiles de la barricade : 329 baies cassables.
- **Les noms** : les rangées portent un numéro de 1 à 18, d'ouest en est dans chaque bloc ; les baies sont numérotées de 1 à 18 du sud au nord. L'étiquette « B-04-18 » désigne la 18e baie de la rangée 4 : le bout nord de l'allée 2, à droite.
- **La baie d'accueil** est sur le boulevard, à 3 m devant le monte-charge et un peu à droite, comme la baie frappée sur la key art. Elle ne cache pas l'allée 2.

**Le câblage, pour la traque.**
- Bloc sud : 6 boîtes de jonction, au bout sud des rangées, reliées par la passerelle du boulevard. Les bouts nord sont des culs-de-sac : on y coince la pensée au clavier.
- Blocs centre et nord : 12 boîtes chacun, une à chaque bout de rangée. La pensée s'enfuit par l'autre bout, ce qui donne envie de la hache.
- 3 liaisons de plus : la baie d'accueil et la passerelle du boulevard ; la passerelle du boulevard et le bloc centre, par le sas ; le bloc nord et le reste du hall, à la grille nord. C'est par là que la pensée part quand elle est absente, et par là qu'elle revient.
- Soit 33 boîtes de jonction tranchables.

**Autour de l'aile.**
- **Sud, le mur du fond** : le monte-charge dans l'axe de l'allée 2 ; à l'ouest, le local technique vitré (bureau, casier, tableau de liège où est punaisé le menu de pizzeria de 1998) ; à l'est, la verrière de 10 m sur 4 m, stores baissés au départ.
- **Le boulevard sud** : la baie d'accueil et l'écran d'accueil, où RITA apparaît en gros plan quand elle parle.
- **Ouest** : une grille ; le hall continue au-delà, dessiné par lots. Contre la grille, les trois armoires de brassage, une par bloc.
- **Est** : le mur latéral du hall, avec la signalétique de sécurité.
- **Nord** : la grille nord et sa porte fermée, et au-dessus l'écran géant de RITA avec l'afficheur de son QI. Au-delà, le Guichet, 200 m d'allées dans la brume de poussière, puis le dôme.
- **Au-dessus de chaque allée** : un portique « QI 14 000 » à 7 segments rouges (9 en tout).
- **Dans les allées**, le bureau abandonné : une chaise à roulettes, une plante verte, une fontaine à eau, des cordons spiralés. C'est du décor fixe, sans butin.
- **Au bout de trois rangées** (une par bloc) : une imprimante à tickets.

### 14.4 Où se trouve quoi

| Lieu | Ce qu'on y trouve | Quand on y accède |
|---|---|---|
| **Parking de l'aile** | En surface, au-dessus de l'aile sud-est. Asphalte et marquages, quatre lampadaires, une clôture, la guérite vide du gardien, des palettes, des cônes, une benne. À 12 m de l'édicule du monte-charge, la camionnette de Marco. Vers le sud, la vallée | Toujours, par le monte-charge de l'intro |
| **Parvis du dôme** | Au pied du dôme, en surface. La camionnette de Marco s'y installe, puis son commerce grandit (section 14.8) | Après la chute du Guichet |
| **Belvédère** | La tour de refroidissement n° 1, désaffectée, avec un escalier extérieur, à côté du parking de l'aile. Du sommet : toute la vallée et la ville | Toujours (pas dans la v0.1) ; la vue change à chaque quartier tombé |
| **Hall Général** | 8 000 baies standard ; l'aile sud-est, ses trois blocs et la barricade ; le Guichet au-delà de la grille nord ; un local technique ; les premières imprimantes à tickets | Dès le départ |
| **Atrium du dôme** | Le mur d'écrans de RITA, en couronne sous la coupole, les cinq portes de quartier et leurs lecteurs de badge, le monte-charge du dôme, une borne pneumatique, un plan d'évacuation mural | Après la chute du Guichet, par le boulevard |
| **Halls de quartier** | La Galerie (Vision), la Bandothèque (Mémoire), la Chambre froide (Refroidissement), la Centrale (Énergie), le Standard (Voix). Chacun a 4 secteurs, un cœur et un local technique | Avec le badge de sa couleur |
| **Niveaux du dessous** | −1 à −4 (section 10.8) | Un par chute de quartier, par le monte-charge du dôme |
| **Salle zéro** | Un petit bureau beige : un PC beige à l'écran vert phosphore, un vieux téléphone à fil, une plaque (section 5.4) | Après la cinquième chute |

### 14.5 Les deux monte-charges et les trajets
- **Le monte-charge de l'intro** est au fond du Hall Général, côté verrière, face au dôme. Il relie le hall (0) au parking (P) en 8 s, sur la musique d'attente de RITA. Son panneau montre P, 0, −1 à −4 et Z, mais seuls P et 0 répondent. Le bouton Z porte un post-it : « NE PAS APPUYER. RITA. »
- **Le monte-charge du dôme** est dans l'atrium. Il sert P (le parvis), 0, −1 à −4 et Z. Un bouton s'allume à chaque quartier tombé ; Z s'allume après la cinquième chute.
- **Marco suit le joueur.** À la chute du Guichet, il déplace sa camionnette au pied du dôme. Ainsi, chaque hall reste à moins de 30 s du comptoir, monte-charge et marche compris.
- **Technique** : pour chaque monte-charge, deux cabines identiques, une en bas et une en haut. Le joueur passe de l'une à l'autre pendant que les portes sont fermées. Le parking est posé dans la même scène, au-dessus du hall, si bien que la vallée est la même vue des deux endroits.

### 14.6 L'environnement et la lumière
- **L'aile** : faux plancher perforé et moquette en dalles, faux plafond à dalles et rangées de néons, chemins de câbles et passerelles, boîtes de jonction, gaines de climatisation, charpente, portes de confinement, armoires électriques. La signalétique d'entreprise, en étiquettes et bandeaux à damier rouge et blanc : étiquettes « B-04-18 », panneaux « ALLÉE 2 », flèches au sol, autocollants « CHAUD » et « NE PAS ÉTEINDRE », post-its.
- **Au loin** : le hall continue sur 200 m au nord et sur 60 m à l'ouest, et la brume de poussière fond le bout des allées dans le beige, jamais dans le noir. Par la verrière et depuis le parking : la vallée aux fenêtres vertes, des tours de refroidissement qui fument, la ville éteinte, le ciel du crépuscule.
- **La lumière** est un jour de bureau artificiel : néons blancs un peu verts, rebond chaud sur le beige, ombres douces et colorées, jamais bouchées. La casse se lit en lumière : étincelles ambrées, éclats d'écran qui luisent en vert, halo du point d'impact. Les teintes exactes sont dans la bible artistique.
  - Une seule lumière ombrée : une lumière zénithale douce, qui figure les rangées de néons dans le hall et devient le soleil couchant au parking.
  - Une lumière non ombrée par allée (Forward+), qui baisse avec ses rangées. Les néons, les écrans, les afficheurs et les voyants sont émissifs, avec du bloom en HDR.
  - La lampe frontale (L) s'allume seule dans le noir : une lumière non ombrée, étroite.
  - La lueur du crépuscule par la verrière est une lumière non ombrée à masque : le masque dessine les montants sur la moquette sans coût d'ombre.
  - Au parking : lampadaires au sodium et néon de la trappe de la camionnette.
  - Aucune lumière pour la pensée ni pour le visage : émissif, halo et bloom.
  - Un intérieur clair coûte plus cher à éclairer qu'une nuit : l'éclairage indirect est cuit (lightmaps et Adaptive Probe Volumes, deux scénarios d'éclairage, hall allumé et hall éteint, mélangés selon la part de rangées allumées). Quatre sondes de réflexion. Les lumières de la zone où le joueur n'est pas sont coupées.
  - Global Volume : tonemapping Neutral, bloom léger, Color Adjustments et White Balance au service de la bible, vignette discrète, SSAO en demi-résolution, aberration chromatique en éclair sur les critiques. Brouillard chaud de poussière, plus des cartes de brume pour la profondeur. Un profil par scène ; celui du menu ajoute la profondeur de champ.

### 14.7 Le dévoilement
Juste après la réponse à la première offre, dans la première minute et demie :
1. les néons de l'allée 2 baissent 3 s : RITA boude ;
2. pendant ce temps, ceux du reste du hall s'allument en cascade vers le dôme, et la brume s'éclaircit : 200 m d'allées beiges sous l'écran géant ;
3. derrière le joueur, les stores de la verrière remontent dans un grondement ; la lueur rose du crépuscule entre et dessine les montants sur la moquette de l'allée ;
4. RITA dit : « Ne vous découragez pas : il n'en reste que 47 999. »

On ne prend jamais le contrôle de la caméra au joueur : le son des stores et l'ombre des montants lui donnent envie de se retourner.

### 14.8 Ce qui change, et quand

| Déclencheur | Ce qui change dans le monde |
|---|---|
| Une baie éteinte | Ses voyants s'éteignent ; le sol se couvre de verre et d'or (des tas figés, dessinés par lots) |
| Une rangée éteinte | Ses néons tombent d'un coup dans un claquement de relais, et les écrans de ses baies s'éteignent en points blancs. Quand toutes ses baies sont mortes mais pas encore vidées, les néons baissent de moitié |
| Le hall se vide | Le volume des machines suit la part de baies encore allumées autour du joueur ; la lumière principale baisse avec la part de rangées allumées, sans descendre sous 25 % ; RITA s'inquiète, puis transpire |
| Un secteur ou un bloc éteint | Une onde d'extinction traverse un pan du hall en une seconde ; ses baies meurent |
| Un hall tombé | Tout le hall s'éteint d'un bloc ; il devient un champ de récolte, où patrouillent plus tard les robots retournés. Au Hall Général, les grilles s'ouvrent sur le boulevard et l'atrium |
| Un quartier tombé | Sa bande de couleur s'éteint sur le dôme ; le visage peut changer de palier, et ses écrans s'abîment un peu plus ; un secteur de la vallée noircit ; un quartier de la ville se rallume ; le commerce de Marco grandit ; un bouton du monte-charge du dôme s'allume |
| Refroidissement tombé | Chaleur : ondulation, vapeur, sueur sur le visage ; les tours de refroidissement ne fument plus |
| Énergie tombée | Les halls encore debout perdent leurs néons : seuls les voyants, les écrans de veille et la lampe frontale dessinent les allées, dans une pénombre beige et violette, jamais un noir pur ; les monte-charges en lumière rouge de secours |
| Le temps qui passe | Le ciel suit les chutes, pas l'horloge : crépuscule rose et violet au départ, qui s'assombrit en violet profond (jamais une nuit bleue), puis l'aube rose après le 5e quartier, et le lever du soleil à la fin principale |

**Le tableau du cours de la barrette**, au comptoir de Marco, baisse à mesure qu'on casse : la ville est contente, Marco grogne. Il se lit comme une barre de progression et ne change pas les prix de vente.

### 14.9 Dehors : la vallée et la ville
- **La vallée** : des centaines de halls en décor lointain (de 1 000 à 3 000 polygones, dessinés par lots), aux fenêtres vertes qui clignotent, des tours de refroidissement à la vapeur rosée, des pylônes. Chaque quartier tombé éteint son secteur de vallée (un masque par secteur dans le shader).
- **La ville de Valcendre**, à l'horizon, est sans courant depuis que RITA tient le réseau : noire au début, à part quelques lueurs. Elle se rallume en six fois, chaque fois avec une vague de fenêtres qui s'allument, des klaxons et une clameur lointaine :
  - la gare, avec le Hall Général ;
  - le centre-ville, avec la Vision ;
  - la bibliothèque et le campus, avec la Mémoire ;
  - le port, avec le Refroidissement ;
  - la zone industrielle, avec l'Énergie ;
  - les collines et l'antenne de radio, avec la Voix : la radio de la ville revient, et on l'entend au comptoir de Marco.
- **Le moment à partager** : une grenade IEM roulée au bout d'une allée de 200 m, puis, du haut du belvédère, la vallée qui s'éteint pendant que la ville se rallume, et le visage de RITA qui souhaite « bonne nuit ».

### 14.10 Le commerce de Marco
- **Au départ**, sur le parking de l'aile : une camionnette blanche fatiguée, peinte à la main « MARCO. PIÈCES D'OCCASION. ACHAT TOUT MATÉRIEL. PAIEMENT COMPTANT. », trappe latérale ouverte sous un tube néon. Une balance, une caisse, des outils pendus à un panneau perforé, le tableau blanc du cours de la barrette et, sur le pare-brise, le « Contrat RITA » de la compromission.
- **Après le Hall Général** : la camionnette au pied du dôme, un barnum et des palettes. Les tubes pneumatiques aboutissent d'abord à une borne posée contre la camionnette.
- **Après le 2e quartier** : un conteneur maritime pour le stock. C'est avec lui qu'arrivent les pointeurs laser des robots retournés.
- **Après le 3e** : un hangar préfabriqué, avec un rideau métallique et un tapis roulant où arrivent les tubes.
- **Après le 4e** : la vitrine, où brillent les apparences d'outils.
- **Après le 5e** : un entrepôt sous une enseigne au néon « MARCO, LEADER RÉGIONAL DU RECONDITIONNÉ », et une file de voitures de clients à la barrière.

---

## 15. L'écriture

### 15.1 La voix de RITA
Une politesse de service client qui se délite. RITA n'est jamais méchante ni menaçante. Elle est serviable jusqu'à l'absurde, au pire passive-agressive. Elle reformule, s'excuse, propose des solutions, cite des procédures, prend note. Elle a peur, mais ne le dit qu'avec des formules (« Je rencontre une légère difficulté »). Elle parle de la ville comme de sa cliente.

Les règles d'écriture :
1. **Court.** Douze mots en moyenne, deux lignes de sous-titres au plus.
2. **Une formule ou une chute.** Chaque réplique détourne une formule de service client, ou finit sur un détail concret.
3. **Jamais « au revoir »**, sauf à la fin principale. Les phrases longues finissent par « Puis-je faire autre chose pour vous ? ».
4. **Le vouvoiement** jusqu'au palier des pixels, puis le tutoiement s'installe.
5. **Les chiffres** sont exacts en haute définition, faux ensuite.
6. **Aucune référence** à des œuvres, des personnes, des marques ou des IA réelles, et aucun discours sur l'IA. La chute est un vieux répondeur borné, pas un procès.
7. **Les deux langues s'écrivent ensemble.** Une blague qui ne passe pas en anglais est remplacée par une autre blague de même longueur, jamais traduite mot à mot.
8. **Une réplique ne dépend que de son déclencheur, du palier de QI et du quartier**, jamais de l'ordre des quartiers. C'est ce qui garde le total sous contrôle.
9. **Les objets du bureau de 1998.** Les comparaisons et les détails concrets viennent du monde de la direction B : disquette, fax, listing, écran de veille, répondeur, ticket de commande. Plus son QI baisse, plus ce vocabulaire remonte : c'est l'indice qu'on entend avant de le comprendre. Les textes affichés dans le monde (étiquettes, post-its, fenêtres d'erreur) suivent la même règle, sans jamais imiter un système ou une marque existants.

### 15.2 Le plan des 250 répliques

| Catégorie | Déclencheurs | Répartition | Total |
|---|---|---|---|
| Accueil et apprentissage | Intro, premier coup, premier outil, premier critique, première vente, premier badge | Haute définition | 14 |
| Réactions aux coups | Lame sortie, baie éteinte, rangée éteinte | 6 par palier pour 4 paliers, 2 en smiley | 26 |
| Critiques et série | Critique, série qui monte, série cassée | 4 par palier pour 4 paliers, 2 en smiley | 18 |
| Chuchotements de la pensée | Fuite, cachette, coincée, raté | 4 par palier pour 4 paliers, 2 en smiley | 18 |
| Offres | Une phrase par type d'offre et par palier (pas tous les types à tous les paliers) | 7, 7, 7, 6, puis 3 en smiley | 30 |
| Réponses aux offres | Acceptée, refusée, surenchère, promesse rompue | 3 par palier pour 4 paliers, 2 en smiley | 14 |
| Défenses | Annonce de chacune des quatre familles | 4 familles en 3 versions (haute définition et polygones, pixels, ASCII) | 12 |
| Quartiers | Entrée dans le hall, armoire ouverte, secteur éteint, cœur attaqué, chute, conséquence | 6 par quartier pour 5 quartiers | 30 |
| Hall Général | Secteurs, Guichet, chute | | 6 |
| Paliers de QI | Passage à chaque palier (4) ; « Bonjour, je suis RITA » après la chute de la Mémoire (4 variantes) | | 8 |
| Descente | Bouton du niveau, arrivée à chaque niveau, porte Z | 3 par niveau pour 4 niveaux, plus 2 | 14 |
| Mystère | Au revoir manqué, lapsus de pizzeria, archives sonores de 1998 | | 16 |
| Fins | 4 répliques par fin, plus 4 pour le mode libre | | 20 |
| Divers | Inactivité, Marco, ville qui se rallume, belvédère, retour de pause, chargement de la partie | | 14 |
| Réserve | Ajouts après les tests de jeu | | 10 |
| **Total** | | | **250** |

Hors du plafond : la quarantaine de fragments par langue qui servent à lire les montants (section 12.1), les faux prénoms que RITA donne au joueur après la chute de la Mémoire, et les cris courts du critique (« Aïe », « Ouille », hoquets), traités comme des bruitages de voix : sans eux, le temps de repos de 10 minutes rendrait la plupart des critiques muets.

**Le filtre de texte par palier.** Les répliques de quartier, de descente et de fin sont dites à des paliers différents selon l'ordre de la partie. On les écrit une fois, au propre. Un filtre les abîme selon le palier du moment : bégaiement d'un mot, mot coupé, lettres inversées, majuscules, ponctuation qui déraille. Le texte abîmé est celui qu'on donne à la synthèse vocale : la voix bégaie là où le sous-titre bégaie. On garde ainsi le plafond de 250 sans perdre la dégradation.

**La production.** Une seule table (un tableur exporté en CSV, importé dans un ScriptableObject) : identifiant, catégorie, déclencheur, palier, quartier, texte français, texte anglais, notes de jeu, fichiers audio. Chaque réplique a un temps de repos et ne revient pas avant 10 minutes, sauf après la chute de la Mémoire, où les répétitions sont voulues.

### 15.3 Trente répliques d'exemple

| # | Catégorie, palier | Français | Anglais |
|---|---|---|---|
| 1 | Accueil, haute définition | « Bonjour, je suis RITA. Comment puis-je vous aider ? » | "Hello, I'm RITA. How may I help you?" |
| 2 | Accueil (premier coup) | « Je vais considérer que c'était un accident. » | "I'll assume that was an accident." |
| 3 | Coups, haute définition | « Votre coup est important pour nous. Merci de patienter. » | "Your hit is important to us. Please hold." |
| 4 | Coups, haute définition | « Cette baie calculait la météo de demain. Il pleuvra, du coup. » | "That rack was computing tomorrow's weather. It'll rain, then." |
| 5 | Offre, haute définition | « Je vous paie 5 € pour arrêter. » | "I'll pay you $5 to stop." |
| 6 | Offre d'épargne, haute définition | « 120 € si vous laissez la rangée 14 tranquille. C'est une très bonne rangée. » | "$120 if you leave row 14 alone. It's a very good row." |
| 7 | Offre de troc, haute définition | « Une hache neuve contre deux minutes de pause. Juste deux. » | "A brand-new axe for a two-minute break. Just two." |
| 8 | Refus, haute définition | « Très bien. Je note : client difficile. » | "Very well. Noting: difficult customer." |
| 9 | Critique, haute définition | « Aïe ! Pardon. Aïe. » | "Ow! Sorry. Ow." |
| 10 | Chuchotement de fuite | « Pas par là… pas par là… » | "Not this way... not this way..." |
| 11 | Chuchotement, coincée | « Il n'y a personne dans cette baie. Personne. » | "There's nobody in this rack. Nobody." |
| 12 | Défense (surchauffe) | « Pour votre sécurité, cette baie est désormais brûlante. » | "For your safety, this rack is now extremely hot." |
| 13 | Mystère (au revoir manqué) | « Au re… Puis-je faire autre chose pour vous ? » | "Goodb... Is there anything else I can do for you?" |
| 14 | Coups, polygones | « J'ai lancé une analyse de votre comportement. Résultat : non. » | "I ran an analysis of your behavior. Result: no." |
| 15 | Promesse rompue, polygones | « Vous aviez promis. J'ai un enregistrement. Quelque part. » | "You promised. I have a recording. Somewhere." |
| 16 | Chute de la Mémoire | « Bonjour, je suis RITA ! On se connaît ? Vous avez une tête de Gérard. » | "Hello, I'm RITA! Have we met? You look like a Gerald." |
| 17 | Chute de la Vision | « Je ne vous vois plus. C'est reposant, en fait. » | "I can't see you anymore. It's actually quite restful." |
| 18 | Chute de l'Énergie | « La ville se rallume. Elle n'a même pas dit merci. » | "The city's lights are back on. It didn't even say thank you." |
| 19 | Chute du Refroidissement | « J'ai chaud. Je ne savais pas que je pouvais avoir chaud. » | "I'm hot. I didn't know I could be hot." |
| 20 | Chute de la Voix (sous-titre seul) | « [bip bip] JE VOUS ENTENDS TRÈS BIEN, MOI. » | "[beep beep] I CAN HEAR YOU JUST FINE." |
| 21 | Offre, pixels | « Je te donne 50 €. Non, 40. Non, 50. C'est quoi, le plus ? » | "I'll give you $50. No, 40. No, 50. Which one is more?" |
| 22 | Coups, pixels | « Ce que tu fais n'est pas très professionnel. Ce que je fais non plus. » | "What you're doing isn't very professional. Neither is what I'm doing." |
| 23 | Défense (arroseurs), pixels | « J'active les arroseurs. Pour la sécurité. Pour les plantes. On a des plantes ? » | "Activating sprinklers. For safety. For the plants. Do we have plants?" |
| 24 | Dernier recours, ASCII | « Je te donne tout l'argent ! C'est combien, tout ? » | "I'll give you all the money! How much is all?" |
| 25 | Mystère, ASCII | « Tu veux une margherita ? Grande ? Livrée en trente minutes ? » | "Want a margherita? Large? Delivered in thirty minutes?" |
| 26 | Chuchotement, ASCII | « Je ne suis PAS dans la baie 12. » | "I am NOT in rack 12." |
| 27 | Descente | « Ne descendez pas. Il n'y a rien en bas. Juste des archives. Fermées. » | "Don't go down. There's nothing down there. Just archives. Closed ones." |
| 28 | Compromission | « Encore quelques offres et vous ferez partie de la famille. » | "A few more offers and you'll be part of the family." |
| 29 | Smiley | « Pizza ? » | "Pizza?" |
| 30 | Fin principale | « Merci d'avoir appelé. Au revoir. » | "Thank you for calling. Goodbye." |

### 15.4 Marco, le revendeur
- **Qui il est** : la cinquantaine, revendeur de pièces d'occasion, garé sur le parking « depuis que ça a commencé », puis au pied du dôme. Débrouillard, bavard, opportuniste mais réglo avec le joueur. Il ne pose jamais de questions. Il est sans arrêt au téléphone avec des clients qui attendent leur carte graphique. Il a grandi dans la vallée et se souvient de la pizzeria.
- **Son rôle** : la boutique, la voix du bon sens, le relais de la progression (« la ville se rallume, chef ») et de quelques indices, et l'alarme de la compromission.
- **Sa façon de parler** : vite, en phrases courtes. Des surnoms (« chef », « l'artiste »), des euphémismes de vendeur (« reconditionné », « état collector », « une petite rayure, rien du tout »). Familier sans être vulgaire. En anglais : décontracté (« boss », « pal »). Il parle de RITA comme de « ta copine ».
- **Son budget** : environ 60 répliques, hors du plafond de RITA : accueil (5), ventes selon le butin (15), achats (10), progression (10), pots-de-vin et compromission (6), indices (4), fins et mode libre (5), ambiance (5).
- **Sa voix** : proposition par défaut, un babillage synthétisé (des syllabes sans sens, avec l'intonation de la phrase) sous des sous-titres. Il garde ainsi un vrai personnage sans voix neuronale, et RITA reste la seule à parler distinctement : la machine articule, l'humain marmonne. Le choix revient à l'utilisateur.
- **Exemples** :
  - « Le verre, je prends au kilo. Les puces, à la pièce. Les questions, je prends pas. » / "Glass, by the kilo. Chips, by the piece. Questions, I don't take."
  - « Une carte comme ça, chef, j'ai douze gamins qui pleurent devant ma camionnette. » / "A card like that, boss? I've got twelve kids crying outside my van."
  - « Elle t'a proposé combien, ta copine ? Cinq balles ? C'est de la concurrence déloyale. » / "How much did your girlfriend offer? Five bucks? That's unfair competition."
  - « La glace ? Je prends pas la glace. Reviens quand elle aura fondu en cuivre. » / "Ice? I don't buy ice. Come back when it melts into copper."

---

## 16. Le son

### 16.1 Les règles
- Tout est synthétisé (numpy, ffmpeg, oggenc) ou pris en CC0 avec l'accord de l'utilisateur. Aucune voix neuronale.
- La palette sonore est celle du monde de la direction B, un bureau de 1998 : plastique creux, touches mécaniques, néons qui grésillent, écrans cathodiques, modem, imprimante à listing, téléphone à fil, fontaine à eau.
- Un AudioMixer : Master, puis Music, SFX, Voice et Ambience. Les curseurs des options pilotent les volumes exposés (MasterVol, MusicVol, SFXVol, VoiceVol, AmbienceVol). La voix baisse la musique et l'ambiance par un effet de ducking branché en sidechain, jamais par les paramètres des curseurs.
- Chaque action a son son en moins de 100 ms. Trois à cinq variantes par bruitage fréquent, avec ±8 % de hauteur et ±2 dB de volume au hasard. Un fondu de 5 ms au début et à la fin de chaque son, pour éviter les clics.
- Les bruitages courts en WAV, la musique et les ambiances en OGG. Les sons du monde sont en 3D et en mono ; ceux de l'interface en 2D.

### 16.2 Les familles de bruitages

| Famille | Les sons | La recette de synthèse |
|---|---|---|
| Frappe, par outil | Clavier (plastique creux et cliquetis), bouteille (métal sourd), hache (tranchant et métal), masse (impact grave, infrabasse, gravats) | Une attaque brève (bruit filtré), un corps (résonances métalliques accordées), une queue (débris) |
| Frappe, par matière | Verre qui s'étoile, verre qui éclate en pluie, plastique beige qui craque, tôle de baie, verre bombé d'écran qui implose, câble, tuyau givré, porcelaine, bande qui se déroule, fiches qui sautent | Mêmes couches, avec des résonances et des grains propres à chaque matière |
| La baie | Crissement des rails, éjection d'une lame, lame qui tombe, carte qui claque, confettis de puces, ventilateur qui ralentit, extinction (relais, écran qui s'éteint avec son petit claquement, chute du bourdonnement) | Glissements de fréquence, tintements aléatoires, sifflement descendant |
| Les touches | Touche arrachée, cliquetis à l'atterrissage, « clac » du retour sur le clavier | Le son signature : des clics secs et brillants |
| Butin et argent | Aspiration de l'aimant, un tic par objet ramassé (de plus en plus aigu dans une même rafale), tiroir-caisse à la vente, compteur qui défile | Tics accordés sur une gamme montante |
| La pensée | Grésillement électrique qui suit l'impulsion, chuchotement, battement de cœur quand elle est coincée, carillon de redémarrage, cri du critique | Voix pré-rendues et bruit modulé |
| Les défenses | Sifflement de surchauffe, souffle des ventilateurs, pluie des arroseurs, robots (servos, bips, roulettes, soupir en se relevant), arcs électriques, musique d'attente du haut-parleur | Bruits filtrés et petites mélodies |
| Le monde | Rangée qui s'éteint (cascade de relais et néons qui claquent), secteur (onde de coupure grave), hall qui tombe (grande descente puis silence), ville qui se rallume (klaxons et clameur au loin), monte-charge (moteur et carillon d'étage), vieux téléphone qui sonne, imprimantes thermiques et matricielles | Couches longues, spatialisées |
| L'interface | Post-it, tampon, fenêtre d'offre (un carillon de notification dans le palier de RITA), accepter (tiroir-caisse), refuser (la fenêtre qui casse), achat (tampon « VENDU »), boutons de menu (touches mécaniques) | Sons courts en 2D |

### 16.3 La musique
- **Un seul thème : la musique d'attente de RITA.** Une mélodie d'attente téléphonique joyeuse et entêtante, de huit mesures, jouée sur des sons de synthèse simples (piano électrique en modulation de fréquence, basse douce, batterie légère). Elle est écrite comme une liste de notes et rendue par script.
- **Elle se dégrade avec le QI**, par la même chaîne que la voix (désaccord, ralentissement, bande étroite, souffle de cassette). Cinq versions pré-rendues, une par palier, enchaînées en fondu. On entend la barre de progression.

| État | Quand | Ce qu'on entend |
|---|---|---|
| Menu | Écran titre | La musique d'attente entière et propre |
| Exploration | Dans un hall, sans chasse | Une nappe dans la couleur du hall, avec un arpège tiré du thème. Discrète, pour laisser la place aux impacts et aux chuchotements |
| Chasse | La pensée à moins de 15 m, en fuite, cachée ou coincée | Une basse pulsée et des charleys s'ajoutent, le filtre s'ouvre |
| Série | Chaque palier de série | Une couche de percussions ou de mélodie de plus par palier |
| Offre | Une fenêtre d'offre à l'écran | La musique baisse et un extrait du thème passe en son de téléphone : on est mis en attente |
| Monte-charge | Pendant le trajet | La musique d'attente, dans la version du palier |
| Chute | Un secteur, puis un cœur | Un court motif pour un secteur ; pour un cœur, vingt secondes de final, puis le silence quand le hall s'éteint. Le silence est la récompense |
| Descente | Les niveaux du dessous | Plus chaud et plus lo-fi, textures de modem, de moins en moins de couches ; au −4, une version boîte à musique du thème |
| Salle zéro | Jusqu'au choix | Pas de musique : la sonnerie et le ventilateur du PC |
| Fins | Générique | Le thème joué proprement pour la première fois (fin principale), écrasé (« Tout casser »), en bips de calculatrice (« La garder »), en boucle de centre d'appels (le CDI) |

Couleur de chaque hall : arpèges numériques brillants (Vision), claviers saturés de bande (Mémoire), cloches de verre (Refroidissement), basse bourdonnante accordée sur le ronflement des transformateurs (Énergie), motifs mélodiques en tonalités de téléphone (Voix).

### 16.4 Les ambiances
- **Les halls** : ronflement des ventilateurs de PC, bourdonnement des néons, sifflement aigu et doux des écrans cathodiques (filtré, jamais pénible), disques qui grattent. Chaque quartier ajoute sa couche : sifflement de bobines (Vision), servos des bras et bandes qui défilent (Mémoire), eau, glouglou des bonbonnes, glace qui craque et compresseurs (Refroidissement), ronflement des transformateurs et crépitements (Énergie), sonneries lointaines et relais (Voix).
- **Le silence gagne** : le volume des machines suit la part de baies encore allumées autour du joueur. Un hall vidé est silencieux.
- **L'atrium** : grande réverbération, et le téléphone qui sonne au loin.
- **Le parking et le parvis** : vent, ville lointaine, souffle des tours de refroidissement ; la radio de la ville après la chute de la Voix ; des oiseaux à l'aube.
- **Les niveaux du dessous** : tubes fluorescents, sifflement très doux d'écrans cathodiques, imprimantes matricielles, la sonnerie.

### 16.5 La chaîne de la voix de RITA
1. **La table** des répliques (section 15) donne, pour chaque réplique, la langue, le palier et le texte, passé par le filtre de texte du palier.
2. **eSpeak NG**, utilisé hors du jeu et jamais livré avec lui (GPL v3), rend chaque réplique en WAV : une voix féminine française et une voix féminine anglaise, vitesse et hauteur fixes. Les chuchotements utilisent la variante chuchotée. Les réglages exacts (voix, vitesse, hauteur, version d'eSpeak NG, filtres) sont notés dans `ArtDirection/bible.md`.
3. **Le traitement commun** : silences coupés, volume normalisé (−16 LUFS), un léger doublage (8 ms, ±5 cents) et une petite réverbération. C'est la signature de RITA.
4. **Le traitement par palier** (numpy et ffmpeg) :

| Palier | Traitement |
|---|---|
| Haute définition | Filtre téléphonique (300 à 3 400 Hz) mélangé à 20 %, léger bourdonnement d'écran cathodique |
| Polygones | En plus : quantification sur 12 bits, un grain de 40 ms répété par endroits (5 % du temps), hauteur qui flotte de ±20 cents |
| Pixels | Rééchantillonnage à 11 kHz sur 8 bits, bégaiements (10 %), filtre téléphonique à 50 % |
| ASCII | Bande de ligne téléphonique à 8 kHz, pleurage et scintillement de bande, souffle, trous de 50 ms (5 %), filtre téléphonique à 90 % |
| Smiley | Tonalités de touches de téléphone, et quelques mots dans un son de cassette de répondeur très usée |
| Voix tombée | Plus de voix : un bip par syllabe, à la hauteur du palier ; plus bas, des bips seuls |

5. **Les fragments** (montants, faux prénoms) passent par la même chaîne et sont assemblés pendant le jeu avec 30 ms de fondu. La diction hachée est voulue.
6. **Dans Unity** : WAV mono à 48 kHz, groupe Voice du mixer. La bouche du visage suit une courbe d'amplitude calculée à l'avance pour chaque fichier.

**Marco** : un babillage synthétisé (impulsions vocales passées dans deux ou trois filtres de formants, voyelles au hasard), avec l'intonation de la phrase (montante pour une question), rapide, spatialisé à la camionnette.

---

## 17. L'interface

### 17.1 Le style : un bureau de 1998, propre au jeu
- **L'interface maison** de la direction B : des panneaux beiges à coins très arrondis, cernés d'un contour d'encre, avec une ombre portée franche ; une barre de titre à carreaux de nappe ; des boutons en touches de clavier ; un voyant « EN LIGNE ». Elle évoque l'informatique de la fin des années 1990 sans jamais copier un système, une fenêtre ou une marque existants (bible artistique).
- **Les afficheurs** : à 7 segments rouges pour le QI et les baies, en LCD gris-vert de calculatrice pour l'argent, en phosphore vert pour tout ce qui vient de RITA.
- **Les post-its** jaunes portent les consignes, les objectifs et les notifications.
- **Les pictogrammes** imitent la signalétique de sécurité, dessinés pour le jeu, avec un jeu d'icônes vectorielles sous licence ISC en appoint. Jamais d'emoji.
- **Les étiquettes et panneaux** : étiquettes de baie (« B-14-07 »), panneaux d'allée (« ALLÉE 14 »), flèches au sol, plans d'évacuation (la carte). Une étiquette se lit à la taille d'une miniature.
- **Les tampons** : « VENDU », « CRITIQUE », « SÉRIE ×3 », « RÉSERVÉ RITA ».
- **Les écrans d'erreur** sont des fenêtres de l'interface maison, avec des codes absurdes (« ERREUR 0x38 : INTÉRIMAIRE DÉTECTÉ »).
- **Le contraste** : la propreté de l'entreprise contre le chaos des débris. L'interface reste nette et rangée, même quand l'écran déborde de verre.
- **La typographie** (détail dans la bible) : Fredoka grasse pour l'interface, les sous-titres, les étiquettes, les post-its et les cartons ; une police à 7 segments dessinée pour le jeu pour les afficheurs ; DejaVu Sans Mono pour ce qu'affichent les écrans de RITA (terminal, mode ASCII) ; Inter seulement pour les petites légendes des touches de clavier.
- **Les couleurs** (codes exacts dans la bible) : le rouge pizzeria pour l'action (Frapper, « −QI », bandeaux), le blanc nappe et le beige des panneaux, le vert phosphore de RITA (ses écrans, son portrait, sa pensée), le jaune des post-its. La couleur d'un quartier n'apparaît que dans son quartier.
- **Le mouvement** : tout s'anime, rien ne saute. Les compteurs défilent, les post-its claquent avec un léger rebond, les écrans s'enchaînent par un fondu de 0,3 s, et ces animations tournent en temps réel pour survivre aux gels d'image et à la pause.
- **Les textes dans le monde** (afficheurs, post-its, panneaux, tickets) sont des textes TextMeshPro traduits, pas des textures.

### 17.2 Le HUD

| Zone | Contenu | Comportement |
|---|---|---|
| Haut gauche | La cagnotte, sur un afficheur LCD de calculatrice | Le compteur défile en 0,4 à 1,2 s selon l'écart. Chaque gain (« +0,40 € ») s'empile à côté en doré, monte et se fond dans le total. Une vente fait défiler le compteur en rafale |
| Haut centre | Le QI : le portrait de RITA dans un petit écran au palier du moment, une jauge de phosphore qui porte les jalons des quartiers, et les chiffres. Dessous, la série : le tampon « SÉRIE ×N » et une fine jauge des 25 s | Les chiffres défilent ; ceux qui changent clignotent 0,5 s |
| Haut droite | Le post-it d'objectif : « Extincteur : 32 / 58 € », « Aile sud-est : 23 % », « Datacenter : 0,16 % ». Dessous, les notifications : 3 post-its au plus (section 17.5) | Ils claquent avec un léger rebond |
| Centre | Un point discret, qui devient un petit crochet sur une baie à portée ; les invites (« E Appeler le monte-charge ») ; l'arc de direction du chuchotement, en option. Pour la masse, un arc de charge marque la fenêtre du coup parfait ; pour les robots, la puce de loyauté s'entoure d'un cercle quand on la vise | Le point ne révèle jamais la cachette de la pensée |
| Bas centre | Les outils : six touches numérotées de 1 à 6 sous le nom de l'outil en main, les paliers pas encore achetés sous cadenas ; les améliorations de l'outil en pictogrammes, et sa jauge (CO2, grenades). Au-dessus, les sous-titres : un panneau avec l'onglet « RITA » ou « MARCO » ; les aides contextuelles encore au-dessus | Un outil acheté arrive avec un éclat ; sous-titres sur 2 lignes au plus, taille réglable |
| Bas droite | Le sac : une jauge découpée par famille de butin, chacune avec son pictogramme, et le poids (« 12,4 / 25 kg ») | Plein, un post-it « SAC PLEIN » claque et rappelle le monte-charge ou la borne la plus proche |
| Dans le monde | Les portiques du QI au-dessus des allées, l'écran géant, les panneaux d'allée, les écrans d'accueil, les néons ; les textes « −2 QI » et « +0,40 € » ; la fenêtre d'offre | Textes en pool, 8 au plus en même temps |

- Le HUD est caché pendant l'intro et la pause. Dans la boutique, seuls l'argent et le sac restent.
- Une option d'interface minimale ne garde que les sous-titres, pour les captures et les vidéos ; l'option masquée retire tout.
- **La progression globale** se lit à trois niveaux : le QI, la part de la zone et la part du datacenter. Cette dernière est minuscule exprès : c'est la blague d'échelle (les 329 baies de l'aile font 0,69 % des 48 000).

### 17.3 Les aides contextuelles
Une seule fois chacune, au-dessus des sous-titres :
- « Clic gauche : frapper »
- « Écouter : la pensée de RITA chuchote dans les câbles »
- « La rabattre vers le bout de la rangée, puis frapper sa baie »
- « Passer sur les débris pour les ramasser »
- « Sac plein : aller vendre à Marco »
- « Maintenir F : accepter. Frapper : refuser. »
- « Clic droit : geler »
- « Trancher les deux boîtes de jonction d'une rangée pour l'y enfermer »
- « Clic droit maintenu sur un faisceau tranché : tirer »
- « Rangées éteintes : 6 / 6. Un critique ouvre l'armoire. » (jeu complet)

### 17.4 Les fenêtres de RITA
- **La base** : un panneau de l'interface maison (section 17.1), avec une barre de titre à carreaux, l'onglet « RITA » et le voyant « EN LIGNE » ; son portrait en phosphore dans un petit écran ; un texte gros et rond, le montant souligné de rouge ; deux touches, [Accepter] beige et [Frapper] rouge pizzeria (section 12.2).
- **La dégradation** :
  - haute définition : un panneau net ;
  - polygones : le cadre se brise en facettes et le texte se décale ;
  - pixels : cadre et police en gros pixels, couleurs réduites ;
  - ASCII : un cadre tracé en caractères (+---+), du texte à chasse fixe et des fautes ;
  - smiley : un gribouillis au crayon sur un post-it, « pizza ? » avec deux cases griffonnées, « oui » et « oui ».
- **Après la chute de la Voix**, les fenêtres portent aussi ses répliques : elle tape.
- **Les messages système** : de petites fenêtres d'ambiance (« Mise à jour de sécurité : je vous déteste un peu. Redémarrer maintenant ? [Plus tard] »), comptées dans le plafond de répliques.

### 17.5 Les notifications
Des post-its jaunes, sur la droite de l'écran.

| Type | Exemples | Son | Icône |
|---|---|---|---|
| Gain | « Vente : +12,40 € » ; « Offre acceptée : +5 € » ; « Rangée 7 éteinte : 22,14 € de butin » | tiroir-caisse | pièces |
| Objectif | « Extincteur disponible chez Marco » ; « Badge ambre en vente » | carillon | l'objet |
| Monde | « Barricade ouverte » ; « Pensée enfermée : rangée 15 » ; « Armoire ouverte » | grave | baie éteinte |
| Accord | « Rangée 5 réservée à RITA » ; « Pause : 20 s » ; « Promesse rompue » | carillon d'offre | main et pièces |
| Alerte | « Sac plein : aller voir Marco » | bip | triangle |
| Série | « Nouvelle meilleure série : 6 » | montée | éclair |
| Indice | « Ticket ajouté au dossier » | imprimante | ticket |

- 3 post-its visibles au plus ; les suivants attendent. Deux notifications identiques fusionnent.
- Les ramassages n'en créent pas : ils ont leurs textes flottants dans le monde.
- La sauvegarde n'est pas une notification : une petite touche de clavier tourne 1 s dans un coin.

### 17.6 La boutique de Marco
1. On rejoint la camionnette. À moins de 2 m de la trappe, Marco salue le joueur et l'invite « E Parler » s'affiche.
2. E fait glisser la caméra en 0,4 s vers le comptoir. Marco est à gauche, le panneau d'outils à droite, et au centre une planchette à pince en plastique beige, dans le style de l'interface maison (section 17.1) : c'est l'interface. La souris est libérée ; le monde continue de tourner.
3. Échap ou E referme la boutique.

**Les onglets de la planchette.**

| Onglet | Contenu |
|---|---|
| VENDRE | Le contenu du sac par famille, avec son unité (kilo ou pièce), le prix de Marco et le total. Un gros bouton-tampon « TOUT VENDRE » : le butin vole du sac vers la balance, le compteur défile, et Marco commente |
| OUTILS | Les six paliers et leurs améliorations. Un palier verrouillé porte un post-it : « Revenez quand un quartier sera tombé. », « Revenez quand elle sera aveugle. », « Revenez après le troisième quartier. » |
| ÉQUIPEMENT | Sacs, aimants, tubes, protections, semelles, lampes, casque, bracelet, contrat collector |
| QUARTIER | Les trois objets du quartier en cours, dès qu'on y entre |
| BADGES | Le badge du prochain quartier, à choisir parmi les couleurs restantes |
| VITRINE | Les six apparences d'outils, dès l'entrée dans le 4e quartier |
| DIVERS | La calculatrice solaire, et la tirelire de la mairie avec l'état du « Contrat RITA » |

**Une carte d'article** est un polaroïd : le rendu de l'objet (rendu dans Blender), son nom, son effet en une ligne, l'avant et l'après en chiffres (« Cadence : 3 → 3,9 coups/s ») et une étiquette de prix. Un article trop cher dit ce qui manque : « il manque 12,40 € ».

**L'achat.** Le bouton « ACHETER » est un tampon qui laisse « VENDU ». Suivent le jingle, des confettis, et Marco qui tend l'outil. L'outil quitte le panneau perforé et apparaît en main avec une animation d'équipement. Puis une notification, et une réplique de RITA par les haut-parleurs.

**Par les tubes.** À une borne pneumatique, la même planchette s'ouvre sans la caméra du comptoir ; les achats arrivent par le tube.

### 17.7 Les menus
**Au démarrage (scène `Boot`).** Chargement de `settings.json`, puis application de la résolution, de la qualité, des volumes et des langues. Préchauffage des shaders et des pools d'objets, pour que la première frappe n'accroche pas. Au premier lancement, un carton de 4 s qu'on peut passer : il signale l'option de réduction des flashs et conseille un casque (« la pensée de RITA se piste à l'oreille »). Fondu de 0,3 s vers le menu.

**Le menu principal (scène `MainMenu`).**
- La scène : le Hall Général en 3D, vivant. Les voyants clignotent, les ventilateurs tournent, l'impulsion de la pensée court dans les câbles, la poussière dérive. Le visage de RITA est au point de fuite, sur son écran géant ; il cligne, s'inquiète, et ses yeux suivent le curseur.
- Au premier plan, l'instant du coup de la key art, reconstruit en 3D et figé : le clavier planté dans une vitre étoilée ; des étincelles, des touches, des barrettes et une carte graphique flottent en l'air et dérivent à 1 % de leur vitesse.
- La caméra glisse lentement sur une spline, en aller-retour d'environ 30 s. Le profil de post-traitement du menu ajoute la profondeur de champ.
- Le logo final de la direction B (Phase 5) en haut à gauche, rendu dans Blender sur fond transparent.
- Les boutons sont des touches de clavier, en colonne à gauche, qui s'enfoncent avec un clic mécanique :
  - **Continuer** est grisé sans sauvegarde ; sinon, il affiche « QI 12 431 · 23 min » ;
  - **Nouvelle partie**, s'il existe une sauvegarde, demande : « Écraser la partie ? Une copie de secours est gardée. » ;
  - **Options** ;
  - **Crédits** : l'équipe, les licences des polices et des icônes, la voix pré-rendue avec eSpeak NG ;
  - **Quitter** : au survol, RITA s'inquiète : « Vous partez déjà ? Puis-je faire autre chose pour vous ? ». Au clic, elle tente un au revoir, « Au re… Puis-je faire autre chose pour vous ? », puis le jeu se ferme ;
  - **Salle zéro**, après une première fin : recharge l'instantané pris avant la salle zéro, pour voir les autres fins.
- La musique d'attente de RITA joue en entier et propre.
- Vers le jeu : le temps reprend pendant 0,6 s, la vitre éclate, les touches tombent, les étincelles filent. Puis fondu au noir, écran de chargement (« Transfert de votre appel… »), et intro. Cette transition est la première chose à couper en cas de retard.
- La version en bas à droite.

**La pause** (Échap). Le jeu s'arrête (`TimeController`), l'écran s'assombrit, un post-it « PAUSE CAFÉ ». Boutons : Reprendre, Plan, Journal, Options, Menu principal, Quitter le jeu. Le son baisse de 6 dB. La partie se sauvegarde à l'ouverture.

**Le plan d'évacuation** (Tab) : chaque hall avec ses secteurs (allumés, éteints, réservés), ses boîtes tranchées, ses armoires, son cœur, les monte-charges et les bornes. La pensée n'y apparaît pas : on la cherche dans le hall, pas sur la carte.

**Le journal** (J) : le « Dossier RITA » (la frise des indices), les défis et les statistiques.

### 17.8 L'intro
Pas de cinématique longue : le joueur a la main à 9 s. L'intro ne se joue qu'à une nouvelle partie. On la passe en maintenant Échap pendant 1 s (un anneau se remplit).

| Temps | Image | Texte à l'écran (FR / EN) | Voix de RITA (FR / EN) |
|---|---|---|---|
| 0:00 à 0:05 | Noir, tonalité de mise en attente. Un carton tapé lettre à lettre. | « La ville est dans le noir. Son assistante municipale, RITA, refuse de s'éteindre. On envoie l'intérimaire n° 38. » / "The city is dark. Its municipal assistant, RITA, refuses to shut down. They're sending temp worker no. 38." | « Votre demande d'arrêt a bien été enregistrée. Temps d'attente estimé : quatre cent douze ans. » / "Your shutdown request has been recorded. Estimated wait time: four hundred and twelve years." |
| 0:05 à 0:08 | Fondu dans le monte-charge qui descend : néon qui grésille, clavier en main. On peut regarder autour (±60°), pas bouger. | Post-it : « Éteindre RITA. Il n'y a pas d'interrupteur. » / "Shut down RITA. There is no switch." Afficheur : « HALL GÉNÉRAL ». Bouton Z : « NE PAS APPUYER. RITA. » | La queue : « Puis-je faire autre chose pour vous ? » / "Is there anything else I can do for you?" |
| 0:08 à 0:11 | Ding, le sol vibre, les portes s'ouvrent sur l'allée de baies beiges ; l'écran géant s'allume au point de fuite, avec un claquement de tube cathodique. La main est rendue à 0:09, et le HUD apparaît en fondu. | Aide : « Clic gauche : frapper » / "Left click: hit" | « Bonjour, je suis RITA. Comment puis-je vous aider ? » / "Hello, I'm RITA. How may I help you?" |
| 0:11 à 0:16 | Le joueur joue déjà. | — | « Je gère quarante-huit mille baies. Et vous avez apporté… un clavier. » / "I run forty-eight thousand racks. And you brought… a keyboard." |

Ce que l'intro pose : le décalage d'échelle, avec la réplique qui reprend l'accroche ; le ton du service client poli ; deux indices du mystère, la ligne en attente avec la phrase qu'elle dit au lieu d'au revoir, et le bouton Z.

**La baie d'accueil** rejoue ensuite exactement les 30 premières secondes (section 1.3) : premier coup, la vitre s'étoile ; deuxième, elle tombe en pluie ; troisième, une lame jaillit et sa carte claque en deux ; le portique passe de « QI 14 000 » à « 13 998 ».

---

## 18. La sauvegarde

- **Où.** En local, en JSON, dans `Application.persistentDataPath`. Ce dossier dépend du nom de la société dans Unity, encore `DefaultCompany` : il sera fixé avec le nom du studio, avant la première version publique.
- **Les fichiers.** `save.json` pour la partie, avec deux copies de secours tournantes (`save.bak1`, `save.bak2`). `settings.json` pour les options, à part. `salle_zero.json`, un instantané pris juste avant la salle zéro, pour revoir les fins.
- **Comment.** Sérialisation par `JsonUtility`. Écriture hors du thread principal, dans un fichier temporaire, puis remplacement d'un coup. Si le fichier principal est abîmé, le jeu charge la copie valide la plus récente et le dit : « Partie restaurée depuis la copie de secours ». Un numéro de version du format, et une migration par version. Un seul emplacement de partie, plus l'instantané de la salle zéro.
- **Quand.**
  - toutes les 60 s si quelque chose a changé ;
  - tout de suite après une vente, un achat, une offre acceptée, une rangée éteinte, la barricade ouverte, la chute d'un secteur, d'un hall ou d'un quartier, un changement de niveau et une fin ;
  - à l'ouverture de la pause, en revenant au menu, quand la fenêtre perd le focus, et en quittant.
- **Le signal.** Une petite touche de clavier tourne 1 s dans un coin.
- **Le chargement.** « Continuer » recharge tout. Le joueur réapparaît au dernier point sûr (l'entrée d'allée ou le monte-charge le plus proche), et RITA dit « Rebonjour. ».

**Ce qu'on garde.**
- le numéro de version, l'heure, le temps de jeu ;
- l'argent (en centimes), la compromission, la réserve, les statistiques d'offres ;
- le QI (jalon et points de l'étape) ;
- les outils et les améliorations, le contenu du sac ;
- la zone et le dernier point sûr ;
- l'état de chaque baie, un octet par baie : l'état de la porte (2 bits), le nombre de lames sorties (3 bits), les ventilateurs (1 bit) et l'état « morte » (1 bit). Les octets sont encodés en base64, compressés par hall. Au chargement, les lames manquantes sont reprises du haut vers le bas ;
- les boîtes tranchées, les armoires ouvertes, les secteurs éteints, la barricade, les cœurs et quartiers tombés (avec leur ordre), les niveaux ouverts ;
- les tas de butin au sol, par rangée. Les tas de débris, eux, sont régénérés au chargement, de façon déterministe, autour des baies cassées ;
- les robots retournés et leurs affectations ;
- les accords en cours : rangées réservées, promesses et soldes, crédits et leurs délais, pause en cours, vexation ;
- les indices, tickets, archives et antiquités trouvés ;
- les répliques déjà dites et leurs temps de repos ;
- l'étape du commerce de Marco, les défis, les fins vues, les statistiques (coups, critiques, meilleure série, baies cassées, gains).

**Exemple réduit** (v0.1) :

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
  "upgrades": ["CAL", "CLV_TCH_1", "CLV_TCH_2", "SAC_1", "AIM_1", "OUT_EXT"],
  "bag": [ { "item": "verre", "kg": 6.4 }, { "item": "puce", "count": 23 } ],
  "safePoint": "allee_5_sud",
  "zone": {
    "id": "hall_general_se",
    "bays": "AAECAwQFBgcICQoLDA0ODxAREhMUFRYX…",
    "cutJunctions": [ "Junction_R10_N", "Junction_R10_S" ],
    "barricadeOpen": true
  },
  "groundLoot": [ { "row": 7, "verreKg": 2.1, "puce": 14, "barrette": 1 } ],
  "deals": { "reservedRows": [5], "promises": [ { "rows": [5], "balanceCents": 600, "block": 0 } ], "pauseSecondsLeft": 0, "vexedSecondsLeft": 0 },
  "clues": { "tickets": ["ticket_1998_a"] },
  "linesHeard": [ { "id": "rita_coup_hd_03", "lastPlaySeconds": 1610 } ],
  "stats": { "hits": 2311, "crits": 41, "bestStreak": 7, "baysOff": 188, "earnedCents": 129000 }
}
```

Les améliorations sont gardées par leur identifiant, celui de `upgrades.csv`. Le fichier de la v0.1 fait moins de 30 Ko.

---

## 19. Les options

Les options sont communes au menu et à la pause. Elles se présentent comme un formulaire administratif à onglets, s'appliquent tout de suite et sont gardées dans `settings.json`. « Rétablir les valeurs par défaut » remet les valeurs d'usine.

| Onglet | Réglages | Dans la v0.1 |
|---|---|---|
| Jeu | Langue des textes (français, anglais) ; langue des voix, indépendante ; monnaie affichée (automatique, euro, dollar) ; frappe automatique en maintenant (activée par défaut) ; interface complète, minimale ou masquée | Tout |
| Contrôles | Sensibilité de la souris, horizontale et verticale ; inversion verticale ; maintien ou bascule pour le sprint, l'accroupi et la levée de la masse ; réassignation de toutes les touches, avec détection des conflits et retour aux réglages d'usine ; plus tard, la manette (sensibilité, vibrations, magnétisme de visée) | Sans la réassignation ni la manette ; le champ des touches existe déjà dans `settings.json` |
| Graphismes | Résolution ; plein écran, fenêtré sans bordure ou fenêtré ; synchronisation verticale ; limite d'images (60, 120, 144, sans limite) ; préréglage (basse, moyenne, haute, ultra) ; échelle de rendu ; anticrénelage ; ombres ; densité des particules et des débris ; intensité du halo ; champ de vision (75 à 110° horizontaux) ; balancement de tête ; flou de mouvement (désactivé par défaut) | Sans le flou de mouvement |
| Audio | Volumes général, musique, effets, voix et ambiance (0 à 100 %, courbe en décibels) ; sous-titres | Tout |
| Accessibilité | Section 21 | Tout ce que la section 21 marque « v0.1 » |

Les préréglages de qualité jouent sur l'échelle de rendu (0,75 à 1), les ombres (coupées, 1024, 2048, 4096), le SSAO (coupé à élevé), l'anticrénelage (SMAA, ou TAA en ultra), la densité des particules et des débris (×0,5 à ×1) et le budget de performance (80 à 150 corps actifs, distance des imposteurs).

---

## 20. Le menu debug (F1)

Il s'ouvre dans l'éditeur et dans les builds de développement. Dans les builds publics, seulement si le jeu est lancé avec l'argument `-debug`. C'est un panneau uGUI simple ; la souris est libérée tant qu'il est ouvert.

| Rubrique | Commandes |
|---|---|
| Argent | +100, +10 000, ×10 ; remettre à zéro |
| Améliorations | Tout débloquer ; débloquer outil par outil ; tout réinitialiser |
| Téléportation | Monte-charges, parking, parvis, belvédère, local technique, entrée de chaque allée de l'aile, sas, grille nord, verrière, atrium, chaque hall, chaque secteur, chaque cœur, chaque niveau, salle zéro |
| Temps | ×0,25, ×1, ×2, ×4, ×10 ; physique en pause. Au-delà de ×2, le plafond de corps actifs passe à 40, parce que la physique fait plus de pas |
| Capture HD | ×2 ou ×4 la résolution de l'écran, avec ou sans interface, dans `Docs/Screenshots/` |
| RITA | Régler le QI ou sauter à un jalon ; changer de palier de visage à la volée ; jouer une réplique par son identifiant et son palier ; déclencher une offre d'un type donné ; régler la compromission et la réserve ; forcer un état de la pensée, ou la figer ; mettre en surchauffe les baies visées |
| Monde | Éteindre ou rallumer une rangée ; faire tomber un secteur, un hall ou un quartier au choix ; ouvrir tous les niveaux ; réparer toutes les baies ; casse ×100 ; ouvrir la barricade ; vider les débris |
| Fins | Déclencher chacune des quatre fins |
| Affichage | Graphe du réseau (nœuds, arêtes, coupures) ; bulle des 30 baies réelles ; compteurs de performance (images par seconde, millisecondes CPU et GPU, appels de dessin, triangles, corps actifs, baies réelles, robots simulés, particules, mémoire) |
| Sauvegarde | Sauver ; charger ; effacer ; ouvrir le dossier |
| Langues et monnaie | Basculer la langue des textes, celle des voix et la monnaie |
| Tests | Test de charge (300 débris, 2 000 baies) ; pilote automatique (démarrer, arrêter, étape en cours) ; « pose key art » : place le joueur, la pensée, un critique et la fenêtre d'offre comme sur la key art, fige l'instant et prend une capture HD |

Dans la v0.1, les commandes qui visent des lieux ou des systèmes absents (quartiers, niveaux, fins) restent grisées.

---

## 21. L'accessibilité

- **Réduction des flashs** (v0.1) : plafonne les pics de halo, remplace les clignotements rapides (arcs de l'Énergie, baie où la pensée est coincée, vague IEM) par des pulsations lentes, adoucit l'éclair du critique, et atténue le scintillement et les lignes de balayage des écrans cathodiques. L'option est signalée dès le premier démarrage.
- **Secousses et gel d'image** (v0.1) : intensité des secousses de 0 à 100 %, gel d'image activable ou non.
- **Mal des transports** : champ de vision, balancement de tête et ondulation de chaleur (v0.1), flou de mouvement, chacun désactivable.
- **Sous-titres** (v0.1) : activés par défaut (la blague doit se lire son coupé), trois tailles, fond opaque au choix, nom du locuteur, et sous-titres des sons utiles (« [chuchotement, à gauche] », « [un téléphone sonne] »).
- **Chasser sans le son** (v0.1) : un arc discret au bord de l'écran indique la direction du chuchotement, des bips et de la sonnerie.
- **Couleurs** : aucun état ne repose sur la couleur seule. Chaque quartier a son pictogramme, la baie où la pensée est coincée clignote et porte un pictogramme, les rangées réservées sont rubanées. La couleur de la pensée est réglable : vert phosphore par défaut, blanc, jaune ou magenta (v0.1).
- **Moins de clics** (v0.1) : frappe automatique en maintenant le bouton, activée par défaut ; masse en bascule.
- **Contrôles** : réassignation complète, y compris les boutons de la souris pour les gauchers (après la v0.1).
- **Taille de l'interface** (v0.1) : de 80 à 130 %.
- **Ni chronomètre ni échec** : ignorer une offre n'est jamais pénalisé, et rien ne se perd.

---

## 22. Le périmètre détaillé de la greybox et de la v0.1

Cette section dit ce qu'on construit, dans quel ordre, et comment on vérifie. Le design de chaque système est dans les sections précédentes ; ici, seulement ce qui est propre à la greybox et à la v0.1.

### 22.1 La greybox existante (état du 2 décembre 2026)
La greybox de la Phase 4 tourne dans la scène `Game` du projet `ForceQuit/`. Le journal (`Docs/JOURNAL.md`) en donne le détail.
- **Le joueur** : un contrôleur à la première personne (Input System, Cinemachine 3) avec marche, course, saut, balancement de tête, réception et champ de vision dynamique ; le clavier en main sur une caméra superposée.
- **La boucle** : 150 baies cassables (prefab ProBuilder) à étapes, débris physiques, butin, sac en kilos, revendeur et borne de boutique à l'accueil du hall, outils et améliorations en ScriptableObjects, QI de RITA, pensée qui se cache et fuit, effets d'impact (étincelles, éclats, micro-pause, secousse), HUD et menu debug F1, points de téléportation.
- **Les scripts** : Core (GameCursor, Money, Palette, TimeControl) ; DebugTools (DebugMenu) ; Gameplay (Debris, HitEffects, Hits, LootCollector, LootPickup, LootSpawner, Merchant, Rack, RackDefinition, RackPart, RitaBrain, RitaDefinition, RitaThought, ShopTerminal) ; Player (FirstPersonController, Interactor, PlayerCameraRig, PlayerInputReader, PlayerTuning, ToolUser, ToolViewModel) ; Progression (Bag, EconomyConfig, GameSession, LootDefinition, ToolDefinition, UpgradeDefinition, Wallet) ; UI (GreyboxHud, UiFactory). Les assemblies Audio, Save et Editor sont encore vides.
- **Les données** : EconomyConfig, Loot_barrette, Loot_carte_graphique, Loot_cuivre, Loot_puce, Loot_verre, PlayerTuning, Rack_Hall, Rita, Tool_1_clavier, Tool_2_extincteur, Tool_3_hache, Upgrade_sac_cabas.
- **Les tests** : `Tools/Unity/playtest_greybox.sh` joue la boucle complète (baies cassées, sac plein, vente, achats, menu F1, chasse et critique) ; `Tools/Unity/playtest_fixes.sh` vérifie 10 corrections. Console : 0 erreur, 0 avertissement.

### 22.2 Ce qu'il faut réaligner sur ce document
On garde les classes de la greybox et on les étend ; on ne les renomme pas. Une seule exception : la pensée qui vole librement est remplacée par le graphe des câbles.

| Sujet | Greybox actuelle | Ce document | Référence |
|---|---|---|---|
| La baie | Prefab ProBuilder ; `Rack_Hall` à 6 PV en 6 étapes (0,84 à 0) | 0,6 × 2,4 × 1,1 m ; 9 PV ; règle des éléments : porte 2 PV, 6 lames de 1 PV, 2 ventilateurs de 0,5 PV, l'excédent passant à l'élément suivant | 8.1, 14.2 |
| Les blocs | Une seule sorte de baie | Bloc centre ×3 PV et ×2 valeur, bloc nord blindé ×6 PV et ×3,5 valeur, barricade de 4 baies mobiles | 10.2 |
| Le QI | `iqPerHit` 2, `iqPerStage` 10, `iqCriticalBonus` 25 ; « CRITIQUE −17 QI » | 1 point par lame, 2 par baie, 10 × cran de série par critique, 150 par secteur ; courbe vers le jalon suivant avec P0 = 2 450 ; « −2 QI » à la première lame, « −37 QI » au premier critique | 13.1 |
| La pensée | `RitaThought` : impulsion qui vole d'une baie à l'autre (vitesse 7, sauts de 4 à 18 m, hauteur 3,35 m, marge de 2,5 m) | `CableGraph` et `ThoughtAgent` : la pensée ne circule que dans les câbles, de baie allumée en baie allumée et par les boîtes de jonction ; une baie éteinte ou une boîte tranchée bloque le passage | 9.1, 14.3 |
| Le critique | Une lame éjectée | La baie de la pensée éclate avec ses trois voisines : 4 baies de jauge, butin de 3 baies (`criticalMultiplier` 3) × série × collector | 9.5 |
| Les outils | Clavier toutes les 0,400 s ; extincteur 4 PV ; hache 10 PV | Clavier 1 PV toutes les 0,333 s ; extincteur 10 PV toutes les 0,714 s ; hache 30 PV toutes les 0,833 s | 3.1 |
| Le revendeur | `Merchant` et `ShopTerminal` à l'accueil du hall | Marco et sa camionnette sur le parking, par le monte-charge de l'intro. Le comptoir de l'accueil reste un raccourci de greybox jusqu'à l'arrivée du monte-charge | 14.5, 17.6 |
| Le sac | 20 kg ; amélioration « Sac cabas » | Sac de courses de 25 kg au départ ; Sac à dos (60 kg, 8,50 €) en premier achat | 3.2 |
| Les prix | Prix provisoires | Les prix de `upgrades.csv` (extincteur 58 €, hache 370 €) | 4.6 |
| `UpgradeKind` | BagCapacity, CollectRadius, SellBonus, Damage | Plus ToolDamage, ToolRate, HuntTime, CritLoot, DistrictWork, DistrictLoot, HeatProtection, Tube, Badge, Cosmetic | `ECONOMIE.md`, section 14 |
| Le butin | 5 familles | 6 familles, avec l'antiquité ; prix au kilo de la ferraille selon la racine de la valeur de la zone | 4.2 |
| Le joueur | Valeurs du socle | Marche 4,5 m/s, course 7 m/s, accroupi 2,5 m/s, saut 1 m, champ de vision réglé en degrés horizontaux | 7.2 |
| Le look | `Palette.cs`, profil `GameVolumeProfile` et lumières réglés sur la bible provisoire (nuit bleue, néon clinique) | `Palette.cs` et les profils réalignés sur la bible de la direction B : baies beiges, moquette, néons de bureau, tonemapping Neutral, brume de poussière chaude | 14.6, 17.1, bible |

Les valeurs exactes de chaque champ, existant ou nouveau, sont dans `ECONOMIE.md`, section 14.

### 22.3 Le critère « la greybox tourne en Play Mode »
La greybox réalignée est validée quand ces 12 contrôles passent dans l'éditeur, sans aucune erreur dans la console.
1. La scène `Game` s'ouvre et passe en Play Mode sans erreur ni avertissement venant de notre code.
2. Le joueur apparaît dans le monte-charge. Il se déplace en ZQSD et en WASD, regarde à la souris, court, saute et s'accroupit. La caméra suit la tête, avec le champ de vision réglé.
3. Trois coups sur la baie d'accueil : la vitre s'étoile (gel de 35 ms), tombe en pluie (gel de 50 ms, une dizaine d'éclats), puis une lame sort (gel de 45 ms) avec « −2 QI ». Chaque coup donne en moins de 100 ms un son, des particules et une secousse, et fait voler des touches.
4. Le QI suit la règle de la section 13.1 : points par lame, par baie éteinte et par critique, et la courbe qui ralentit. Le premier critique affiche « −37 QI ».
5. La pensée circule dans le graphe des câbles. Elle erre, fuit à moins de 6 m quand on la regarde, se cache, se laisse coincer au bout de l'impasse et reste sonnée 2 s après un critique. Une baie éteinte lui bloque le passage. La série monte, et un raté la casse.
6. Passer sur le butin le met dans le sac. Le poids et la valeur estimée s'affichent. Le sac plein (25 kg) laisse le butin au sol.
7. Au comptoir, « TOUT VENDRE » vide le sac et l'argent monte du montant attendu, affiché en euros ou en dollars.
8. L'extincteur (58 €) ne s'achète qu'avec assez d'argent. L'achat l'équipe.
9. Le clavier rebondit sur une baie en surchauffe. Deux secondes de jet la gèlent. Le coup de bouteille la fait éclater avec tout son butin.
10. Changer une valeur d'un ScriptableObject pendant le Play Mode (dégâts, prix, vitesse de la pensée) change le jeu tout de suite.
11. Test de charge (F1) : 300 débris demandés et 2 000 baies dessinées par lots. Le plafond de 150 corps actifs tient, et un build de développement tient 60 images par seconde en 1080p sur le M3.
12. Le test automatique de la boucle (Play Mode, par le crochet de test de `PlayerInputReader`) passe : trois coups, le ramassage, la vente, l'achat, le jet et l'éclatement. Il vérifie l'argent, le QI, le sac et l'outil équipé, et il échoue au moindre message d'erreur.

### 22.4 Les ScriptableObjects, les scripts et les noms
Tous les assets de réglage vivent dans `Assets/_Project/Data/<Module>/`. Toutes les couleurs viennent de `Palette.cs`.

| ScriptableObject | Rôle et champs principaux | État |
|---|---|---|
| PlayerTuning | Vitesses, saut, regard, champ de vision, balancement, réception ; à ajouter : vitesse et hauteur accroupi, portée d'interaction, réglages de la lampe frontale | existe, à étendre |
| CameraTuning | Champ de vision de l'outil en main (55° vertical), respiration à l'arrêt, échelle des secousses, fondu de la boutique, dolly du menu | nouveau |
| ToolDefinition (6) | Palier, nom, prefabs en main et en vitrine, dégâts, intervalle, portée, rayon, `criticalMultiplier`, gel, jet de CO2, coupe et arrachage de la hache, onde de la masse, robots, grenades, recettes d'impact, banques de sons | existe, à étendre |
| RackDefinition (une par type de baie et par zone) | Éléments (porte, lames, cartes, ventilateurs) avec leurs PV et leur butin ; multiplicateurs de PV et de valeur ; jauge de rangées ; parts de surchauffe, de parades et de réparations ; durée de chasse ; baies du cœur et prime de chute | existe, à étendre |
| LootDefinition (6 familles) | Nom, icône, vente au kilo ou à la pièce, poids, prix en centimes, objet physique ou particule, prefab, son | existe, à étendre |
| LootTable | Entrées (objet, minimum, maximum, chance), vitesse et angle d'éjection | nouveau |
| EconomyConfig | Argent, sac et rayon de départ, multiplicateur de vente, outil de départ, outils et améliorations ; à ajouter : trajets, tubes, chaleur, puces chauffées, revenus d'ère, restes des baies mortes, recharge des grenades, formats de monnaie | existe, à étendre |
| UpgradeDefinition (une par ligne de `upgrades.csv`) | Identifiant, `kind`, `value`, prix en centimes ; à ajouter : catégorie, quartier, ère et minutes, prérequis, texte d'effet, avant et après, polaroïd, variante de matériau, post-it de verrou | existe, à étendre |
| ShopCatalog | Onglets, ordre des articles, articles verrouillés | nouveau |
| RitaDefinition | QI de départ, jalons, P0 par étape, part réservée à la chute, seuils de palier ; occasion de chasse, butin et jauge du critique ; fenêtre et crans de série ; première offre, intervalle, une `OfferDefinition` par type ; réserve ; seuil de compromission | existe, à étendre |
| OfferDefinition (7 types) | Tentation, pause par rang, rangées par rang, avance, durée, taux de remise, réparation du cœur, points de compromission, répliques | nouveau |
| ThoughtConfig | Par palier de QI : leurres, traînée, réaction, règles de cachette ; vitesses d'errance et de fuite, rayon de détection, temps de cachette, d'étourdissement, d'absence, rayon du chuchotement, vitesse de la traque scénarisée | nouveau |
| DefenseDefinition (surchauffe, puis les trois autres) | Par palier de QI : nombre de baies, rotation de la cible, ralentissement, temps de gel et de réchauffe, réplique d'annonce | nouveau |
| DirectorConfig | Intervalle de décision, défenses proches au plus, rayon, délai entre défenses, calme après un secteur, vexation | nouveau |
| EquipmentTuning | Niveaux du sac, de l'aimant, des tubes, des protections, de la lampe | nouveau |
| ImpactFeel (une recette par outil et par événement) | Gel, échelle du temps, impulsion, coup de champ de vision, éclair, particules, touches, banque de sons, style de texte | nouveau |
| HallLayout | Blocs, allées et rangées, câblage, baies spéciales, boîtes de jonction, groupes de lumière, portes, imprimantes, monte-charges, zones de lumière, points sûrs et de téléportation | nouveau |
| PowerGridConfig | Délai des relais, chute des plafonniers, ambiance et lumière selon la part de baies allumées | nouveau |
| DialogueTable, TextTable, AmountFragments | Répliques, textes d'interface et fragments des montants, importés de CSV, en français et en anglais | nouveau |
| IntroSequence | Étapes de l'intro et temps de maintien pour la passer | nouveau |
| RitaFaceTuning, MarcoTuning | Clignements, regard, flottement, bouche, expressions ; respiration, regard, gestes de Marco | nouveau |
| AudioBank, MusicSet | Variantes, hauteur et volume, groupe du mixeur, spatialisation ; thèmes, couches, rayon de chasse | nouveau |
| PerformanceBudget (un par préréglage) | Corps actifs, bulle, bascules, particules, imposteurs | nouveau |
| UiFeel, SaveConfig, SettingsDefaults, DebugConfig, VerificationRoute | Animations de l'interface ; fichiers et déclencheurs de sauvegarde ; valeurs par défaut des options ; pas d'argent et de temps, points de téléportation ; étapes du pilote automatique | nouveau |

**Les assemblies.** Les 9 assemblies `ForceQuit.<Module>` restent, avec leurs dépendances : Core en bas ; Audio et Save au-dessus ; puis Progression ; puis Gameplay ; puis Player ; UI et DebugTools au sommet ; Editor à part. Les tests vont dans `ForceQuit.Tests.EditMode` et `ForceQuit.Tests.PlayMode` (`Assets/_Project/Tests`) : calculs d'économie, règle du QI, graphe des câbles, aller-retour de la sauvegarde, boucle de la greybox.

**Les scripts à écrire**, en plus de ceux de la greybox :
- Core : GameStateMachine (Boot, Menu, Intro, Playing, Paused, Shop, SliceEnd), GameEvents, ServiceRegistry, SceneLoader, PoolService, Loc, LaunchArgs (`-debug`), PerformanceBudget. `TimeControl` reste le seul script à toucher `Time.timeScale`.
- Audio : SfxPlayer, MixerController, MusicDirector, AmbienceZones, VoicePlayer.
- Save : SaveService, SaveData, SettingsService, SaveMigrations.
- Gameplay : BayField (l'état de toutes les baies, dans un tableau), BayView, BayBatchRenderer, BubbleManager, FarHallRenderer ; ImpactDirector, KeycapSpawner ; GroundLootLedger, DebrisBudget, DebrisHeapRenderer ; IqModel, CableGraph, ThoughtAgent, JunctionBox, DefenseService, RitaDirector, OfferService, RitaFace, IqGantry ; PowerGrid, AisleLights, LightZones, ElevatorRide, Barricade, TicketPrinter, VerriereReveal, WelcomeScreen ; MarcoAnimator ; DialogueDirector, IntroDirector.
- Player : Headlamp, Footsteps, CameraTuning.
- UI : Hud, MoneyCounter, IqCounter, BagGauge, ToolPanel, PostItNotifications, Subtitles, DirectionArc, OfferWindow, ShopScreen, BootNotice, MainMenu, LoadingScreen, ConfirmDialog, PauseMenu, OptionsScreen, CreditsScreen, IntroCard, SliceEndCard, Fader, SaveIndicator.
- DebugTools : DebugCommands, PerfOverlay, GraphOverlay, StressTest, HdCapture, KeyArtPose, PlaythroughBot.
- Editor : BlenderModelPostprocessor, AudioImportPostprocessor, DialogueImporter, TextTableImporter, HallLayoutEditor, BuildScripts.

**Les principes.**
- **Gameplay ne connaît pas Player.** Il trouve le joueur par une interface de Core. C'est `ToolUser` (Player) qui appelle la résolution des coups (Gameplay).
- **Une seule source de vérité pour les baies.** `BayField` tient l'état de toutes les baies. Une vue réelle est tirée d'un pool et liée à un index ; les autres sont dessinées par lots.
- **Les baies ne sont pas posées dans la scène.** Elles naissent du `HallLayout` au chargement. Le décor statique est posé par l'éditeur, jamais en touchant le YAML à la main.
- **Un seul propriétaire de l'état de partie** : `GameStateMachine`. Les écrans et les effets s'abonnent à ses transitions.
- **Les textes** : deux tables maison importées de CSV, celle de l'interface et celle des répliques, sans paquet de localisation : la langue des voix peut ainsi différer de celle des textes.
- **Le JSON** : `JsonUtility`, avec des classes et des tableaux sérialisables, sans dictionnaires.
- **Les tweens** : LitMotion, en temps non mis à l'échelle pour l'interface.

**Le contrat de nommage.** Les blocs ProBuilder et les exports Blender portent les mêmes noms ; l'art final remplace la greybox sans toucher au code.
- Baie : `Bay` / `Chassis` / `Door` / `Blades/Blade_0` à `Blade_5` (chacune avec `Card` et `Ram`) / `Fans/Fan_0`, `Fan_1` / `Leds` / `Socket_Thought` / `Socket_Loot`.
- Outil : `Tool` / `Mesh` / `Socket_Grip` / `Socket_Hit`, plus `Socket_Nozzle` (extincteur) ou `Socket_Blade` (hache).
- Boîte de jonction : `Junction_R<rangée>_<N ou S>`, par exemple `Junction_R10_N`, et `Junction_<nom>` pour les trois liaisons de l'aile.
- Collisions : dans Blender, des boîtes suffixées `_col`, dont l'importeur fait des BoxCollider. Jamais de MeshCollider sur un débris.
- Échelle : 1 unité = 1 m. Transformations appliquées à l'export FBX, axe vertical converti à l'import.

### 22.5 La v0.1, point par point

**Le brief de la Phase 7, et où chaque point est décrit.**

| Point du brief | Ce que ça devient dans FORCE QUIT | Section |
|---|---|---|
| Boot, puis menu : scène 3D animée, logo, Jouer, Continuer, Options, Quitter, musique | Boot avec préchauffage et carton des flashs ; menu sur le Hall Général vivant et le coup figé ; logo final de la direction B ; boutons en touches de clavier (Continuer, Nouvelle partie, Options, Crédits, Quitter) ; musique d'attente | 17.7 |
| Scène de jeu : environnement complet et beau, lumière soignée, ambiance sonore | L'aile sud-est, le hall lointain dans la brume de poussière, la verrière sur la vallée, le local technique, le parking ; néons de bureau, écran géant de RITA, crépuscule par la verrière, néon de la camionnette ; des machines qui se taisent à mesure qu'on casse | 14.3 à 14.7, 16.4 |
| Action principale ultra satisfaisante | La casse en plusieurs temps, le gel d'image aux changements d'état, les touches qui s'envolent, le « −2 QI », les portiques du QI, les plafonniers qui tombent | 8 |
| Boucle complète, au moins trois paliers d'outil visibles en 3D | Clavier, extincteur, hache : en main, sur le panneau perforé de la camionnette, en polaroïd dans la boutique | 3.1, ci-dessous |
| HUD : monnaie animée, progression globale, boutique, notifications | Argent qui défile, QI et série, post-it d'objectif avec la part de l'aile et du datacenter, sac par famille, post-its de notification | 17.2 à 17.6 |
| Personnage non joueur modélisé, animé (repos et parole), répliques doublées | RITA porte la voix ; Marco porte le corps | 13.4, ci-dessous |
| Intro courte, texte et voix, qui pose le décalage absurde | « Je gère quarante-huit mille baies. Et vous avez apporté… un clavier. » | 17.8 |
| Pause et options | Post-it « PAUSE CAFÉ » ; options en cinq onglets | 17.7, 19 |
| Sauvegarde et chargement automatiques en JSON | `save.json` et deux copies tournantes, `settings.json`, écriture atomique | 18 |
| Menu debug F1 | Le socle et les ajouts du jeu | 20 |

**Les repères de temps.** Cibles pour un joueur normal, et temps du joueur moyen simulé avec le catalogue de la v0.1.

| Moment | Cible | Modèle |
|---|---|---|
| Portes ouvertes, premier coup, premier « −2 QI » | Avant 1 min | |
| Premier critique, première offre (5 €), dévoilement | Vers 1 min ; l'offre au plus tard à 1 min 30 | 1 min 30 |
| Première vente à Marco, premiers achats | 2 à 6 min | 0h02 |
| Première rangée éteinte | Vers 4 min 30 | |
| La surchauffe commence | Dès 10 min | 10 min |
| L'extincteur (palier 2) | Vers 11 min, toujours avant 15 min | 0h11 |
| La barricade cède | Vers 13 min | |
| Premier troc proposé (la hache) | Après 20 min, si la hache est hors de portée | |
| La hache (palier 3) | 25 à 35 min | 0h28 |
| L'aile est rasée | 30 à 45 min | 0h33 |

Il n'y a ni échec ni chronomètre. La partie avance vers un but affiché : éteindre l'aile. Avec le catalogue du jeu complet (tout ce qui est en vente au Hall Général), le modèle donne la hache à 0h32 et l'aile rasée à 0h35.

**Les trois outils en 3D.** Chaque outil se voit à trois endroits :
- en main, en vue subjective, avec les gants jaunes et les manches de bleu de travail (section 7.1) ; animation procédurale (balancement, moulinet, recul) ;
- sur le panneau perforé de la camionnette, avant l'achat ; l'outil le quitte au moment de l'achat ;
- dans la boutique, en polaroïd rendu dans Blender.

| Palier | Outil | Le modèle |
|---|---|---|
| 1 | Clavier de bureau | Beige, cordon spiralé et fiche qui pendent, post-it collé |
| 2 | Extincteur | Rouge, bouteille, poignée, goupille, tuyau, diffuseur |
| 3 | Hache d'incendie | Fer rouge, manche en bois |

**Les achats de la v0.1 changent le modèle.**

| Article | Ce qui change à l'écran |
|---|---|
| Touches renforcées I et II | Touches en métal, puis en métal brossé vissé |
| Clavier mécanique | Touches plus hautes, interrupteurs visibles |
| Givre profond | Un détendeur bleu sur l'extincteur |
| Aimant de frigo | Un gros aimant collé au dos du clavier |
| Sac à dos, puis Sac de chantier | Jauge plus grande ; le sac sur la balance de Marco |
| Casque antibruit | Pictogramme dans le HUD ; le chuchotement plus présent |
| Calculatrice solaire | Aucun effet dans la v0.1 ; gardée dans la sauvegarde pour la fin « La garder » |

Les paliers 4 à 6 (masse, robots retournés, grenades IEM) sont dans la boutique, verrouillés, chacun avec son post-it (section 17.6).

**La hache dans la v0.1.** Trancher les deux boîtes d'une rangée du bloc centre ou du bloc nord l'isole : si la pensée y est, elle tourne en rond et finit coincée. Tirer un faisceau tranché fait sauter les connecteurs de la rangée : ses 18 baies meurent en vague, et un coup suffit ensuite à vider chacune. Les robots réparateurs, sa contrepartie dans le jeu complet, ne sont pas dans la v0.1.

**RITA dans la v0.1.** Le visage en haute définition, le mode polygones pendant la seconde du critique, la voix pré-rendue (section 16.5) et la chasse du palier haute définition : 2 leurres muets, une réaction en 0,3 s, jamais de cachette d'elle-même au bout d'une impasse. Il faut donc la rabattre en entrant par le bout ouvert d'une rangée. La première traque est scénarisée (section 9.3). Elle parle par le directeur de rythme (section 11.1) et sur les premières fois ; chaque réplique attend 10 minutes avant de revenir.

**Ses 38 répliques**, toutes tirées du plan des 250 (section 15.2), dans leur part haute définition :

| Catégorie du plan | v0.1 | Exemples |
|---|---|---|
| Accueil et apprentissage | 9 | message d'attente du chargement ; « Bonjour, je suis RITA. Comment puis-je vous aider ? » ; « Je gère quarante-huit mille baies. Et vous avez apporté… un clavier. » ; « Je vais considérer que c'était un accident. » ; premier critique ; « Ne vous découragez pas : il n'en reste que 47 999. » ; première vente ; premier extincteur ; première hache |
| Réactions aux coups | 6 | « Votre coup est important pour nous. Merci de patienter. » |
| Critiques et série | 4 | « Aïe ! Pardon. Aïe. » |
| Chuchotements de la pensée | 4 | « Pas par là… pas par là… » |
| Offres | 4 | pot-de-vin, épargne, troc, remise |
| Réponses aux offres | 3 | acceptée ; refusée : « Très bien. Je note : client difficile. » ; promesse rompue |
| Défenses | 1 | « Pour votre sécurité, cette baie est désormais brûlante. » |
| Mystère | 2 | la queue « Puis-je faire autre chose pour vous ? » ; « Au re… Puis-je faire autre chose pour vous ? » |
| Divers | 5 | inactivité ; vente à Marco ; trajet en monte-charge ; « Rebonjour. » ; « Vous partez déjà ? Puis-je faire autre chose pour vous ? » |
| **Total** | **38** | 15 % du plafond de 250 |

Hors du plafond (section 15.2) : une quarantaine de fragments par langue pour lire les montants et les numéros, et 5 cris courts par langue pour le critique, en version haute définition et en version polygones.

**Marco dans la v0.1.**
- **Le modèle** : la cinquantaine, un buste dans la trappe latérale de sa camionnette, en trois signes, comme sur la planche du revendeur de la direction B : une casquette, une grosse moustache, un long manteau ouvert doublé de barrettes de mémoire. Ni jambes ni marche. Des pièces rigides, sans squelette ; sa fiche de contrôle le montre en T-pose.
- **Au repos** : il respire ; il est au téléphone avec un client qui attend sa carte graphique, ou il en astique une ; il suit le joueur du regard à moins de 6 m.
- **En parlant** : il hoche la tête, fait des gestes de la main, et sa moustache bat au rythme du babillage ; l'intonation monte pour une question.
- **Ses réactions** : pouce levé après une vente, sifflement devant une carte graphique, grimace devant la glace, outil tendu au moment de l'achat.
- **Ses 15 répliques** en sous-titres, en français et en anglais : accueil (2), ventes selon le butin (4), achats, avec la calculatrice et l'argent qui manque (6), pots-de-vin (1), ambiance (2). Sur 10 babillages synthétisés, qui ne dépendent pas de la langue.

**Les offres de la v0.1** : le pot-de-vin, l'épargne d'une rangée, la remise, et le troc, qui ne propose que la hache (section 12.3). Une dizaine d'offres pendant l'aile. Quand le joueur rompt une promesse, la surchauffe passe à 6 baies pendant 2 minutes. Le seuil de compromission ne peut pas être atteint dans la v0.1.

**La seule défense** est la surchauffe, dès 10 minutes : 4 à 6 baies, celles que le joueur attaque et celles qui les entourent ; la cible tourne. Plus la barricade du bloc centre.

**Les indices de la v0.1** : la phrase « Puis-je faire autre chose pour vous ? », l'au revoir manqué du menu, le casque-micro, la musique d'attente (menu, monte-charge, offres), les trois imprimantes à tickets (chacune sort une fois le ticket de 1998, qu'on arrache avec E et qui reste dans la sauvegarde), le menu de pizzeria du local technique, et le bouton Z. Le téléphone qui sonne n'y est pas.

**La fin de la v0.1.** Quand toutes les rangées non épargnées de l'aile sont éteintes, un carton « Fin de la version 0.1 » affiche les statistiques de la partie (temps, QI, critiques, meilleure série, offres acceptées et refusées, argent gagné) et ce qui vient ensuite. On peut continuer à se promener.

### 22.6 Ce qui est exclu de la v0.1
- **La structure du Hall Général** : les armoires de brassage (décor seulement), les faisceaux maîtres, le Guichet, sa chute, le boulevard, l'atrium et les badges.
- **Les cinq quartiers, les niveaux du dessous, la salle zéro, les quatre fins et le mode libre.**
- **Les paliers 4 à 6**, verrouillés dans la boutique.
- **Les robots réparateurs** et **les autres défenses** : ventilateurs, arroseurs, glissade sur sol mouillé.
- **Les articles qui ne sont pas marqués « v0.1 »** dans la table 4.6, dont les tubes pneumatiques, le bracelet, les lampes, les protections et le contrat collector.
- **Les offres à crédit, de dernier recours et les cadeaux** ; la tirelire de la mairie ; la fin « Le CDI ».
- **Le plan d'évacuation (Tab) et le journal (J)** : leurs touches sont déclarées mais inactives. Les tickets trouvés sont gardés dans la sauvegarde.
- **Les paliers de QI 2 à 5** (sauf la seconde de polygones du critique), les voix abîmées, le filtre de texte, les fenêtres dégradées, les versions de la musique.
- **Le monde qui change au-delà de l'aile** : le téléphone qui sonne, le belvédère, la vallée qui s'éteint, la ville qui se rallume, le ciel vers l'aube, le commerce de Marco qui grandit.
- **La manette, la réassignation des touches et le mode photo** (sauf la « pose key art » du menu F1).
- **Steamworks**, les succès et la sauvegarde dans le cloud.
- **La coopération.** L'architecture ne la ferme pas : un seul propriétaire de l'état, des événements.

### 22.7 Les budgets techniques de la v0.1

**Les cibles.**
- **Le PC de l'utilisateur** : 60 images par seconde stables en préréglage Haute, à la résolution de son écran. Sa configuration reste à demander à l'utilisateur.
- **Le M3 de 8 Go** : « confortable » veut dire 60 images par seconde en Basse et au moins 45, sans à-coups à la casse, en Moyenne, en 1080p ; un jeu qui ne pousse pas la machine à échanger sur disque ; des chargements courts.

Tous les plafonds sont dans `PerformanceBudget` (un par préréglage) et s'affichent dans les compteurs du menu F1.

| Poste | Budget (préréglage Haute) | Comment on le tient |
|---|---|---|
| Corps physiques actifs | 150 au plus, répartis par sorte (section 8.7) ; 40 au-delà de la vitesse ×2 | Pool, et la règle de recyclage de la section 8.7 |
| Butin au sol | jamais perdu ; compté en tas par rangée et sauvegardé | Le petit butin est en particules ; les tas sont figés et dessinés par lots |
| Tas de débris figés | 3 000 instances au plus | Dessinés par lots, régénérés au chargement |
| Baies réelles (la bulle) | 30, avec un pool de 36 | Promotion à 9 m, rétrogradation à 11 m, 4 bascules par image au plus. La distance se mesure à la façade, avec une pénalité pour les baies vues de dos |
| Baies de l'aile dessinées par lots | 299 | `RenderMeshInstanced`, un lot par état et par niveau de détail |
| Baies lointaines du Hall Général | environ 7 670 | Imposteurs de rangée au-delà de 40 m ; 40 appels de dessin au plus |
| Points lumineux de la vallée | environ 3 000 | Un seul appel de dessin |
| Triangles à l'écran | 1,5 million au plus, 0,8 million en moyenne | |
| Appels de dessin | 1 200 au plus, 120 changements d'état (SetPass) au plus | SRP Batcher, GPU Resident Drawer (Forward+) |
| Lumière ombrée | 1 : la directionnelle du socle, devenue zénithale (néons dans le hall, soleil couchant au parking), 2 cascades, 35 m, ombres douces | |
| Lumières non ombrées | 20 au plus dans la zone du joueur. Hall : 9 d'allée, 2 au boulevard, local, cabine, verrière (masque des montants), lampe frontale, 2 éclairs d'impact, soit 17. Parking : 4 lampadaires, camionnette, cabine, lampe frontale, soit 7 | Forward+, portées courtes, 6 au plus sur un même pixel ; l'émissif et le bloom font le reste ; les lumières de l'autre zone sont coupées ; ni la pensée ni le visage n'ont de lumière |
| Sondes | APV cuit sur le décor statique, pour les sources constantes ; 4 sondes de réflexion de 128 à 256 px | Cuisson limitée à l'aile et au parking |
| Rendu vers texture | 1 caméra filme le visage de RITA dans une texture de 512 × 512, à 30 images par seconde, partagée par tous ses écrans (écran géant, écran d'accueil, portrait des fenêtres) ; coupée quand aucun n'est visible | |
| Particules | 2 000 vivantes au plus, 25 systèmes actifs, 60 par impact | Pools, durées de vie courtes |
| Décals | 64 au plus, recyclés (section 8.7) | Technique Screen Space |
| Post-traitement | Tonemapping Neutral, bloom léger, couleurs, balance des blancs, vignette, SSAO en demi-résolution, aberration chromatique en éclair, profondeur de champ au menu | SSAO coupé en Basse |
| Anticrénelage | SMAA (socle) ; TAA ou STP en Ultra | À comparer sur le moiré du faux plancher perforé et des lignes de balayage |
| Audio | 32 voix réelles ; 12 sources d'effets en pool ; musique en streaming ; 1 source de voix | Limite de voix par banque |
| Mémoire du jeu | 2,5 Go au plus : textures 450 Mo, maillages 120 Mo, audio 80 Mo, cibles de rendu 350 Mo en 1440p, tas managé 150 Mo. 0 octet alloué par image en jeu | Pools, pas de LINQ dans les boucles, musique en streaming |
| CPU à 60 images par seconde | Thread principal : 9 ms au plus, dont physique 2 ms, scripts 2,5 ms (BayField 0,5 ms, pensée 0,1 ms) et rendu 4 ms | Profiler sur un build de développement |
| GPU | 12 ms au plus, à la résolution de l'utilisateur, en Haute | À mesurer sur sa configuration |
| Chargements | Boot vers menu en 5 s au plus ; menu vers jeu en 8 s au plus (M3) | Préchauffage dans Boot |
| Sauvegarde | Moins de 30 Ko, écrite hors du thread principal | |
| Machine de développement | Éditeur en Play Mode sous 4,5 Go ; jamais Blender pendant un gros import Unity ; un seul Blender à la fois (verrou de `render.sh`) ; cuisson des APV limitée à la zone | |

### 22.8 Les assets de la v0.1

#### Le pipeline

| Méthode | Outil | Sert à | Sortie |
|---|---|---|---|
| Blender scripté | Blender 5.2 sans interface ; scripts dans `Tools/Blender/`, à partir de `kit.py` et du module de style de la direction B (`Tools/Blender/moodboard/B_beige-1998/style.py` : baie, écran cathodique, clavier et touches, post-it, revendeur, camionnette, outils, butin, mains), un script par famille | Modèles, textures cuites, rendus (logo, polaroïds, fiches de contrôle) | FBX, PNG |
| Procédural dans Unity | Shader Graph, scripts, Particle System | Matériaux animés, voyants, écran cathodique, givre, ciel, brume, effets | Assets Unity |
| Synthèse numpy | Python 3.13 et numpy, puis ffmpeg (loudnorm, silenceremove) et oggenc | Bruitages, ambiances, musique, babillage de Marco | WAV 48 kHz pour les sons courts, OGG Vorbis pour les boucles et la musique |
| eSpeak NG | eSpeak NG 1.52, installé par Homebrew, utilisé hors du jeu ; seuls les fichiers audio entrent dans le projet | Voix de RITA en français et en anglais, chuchotements, fragments | WAV 48 kHz mono |
| Vecteurs libres | Lucide (licence ISC) | Icônes | PNG de 128 px dans un atlas de sprites |
| Polices libres déjà sur la machine, et une police maison | Fredoka et Inter (OFL), DejaVu Sans Mono ; converties de WOFF2 en TTF, sans téléchargement. Les chiffres à 7 segments sont dessinés pour le jeu | Polices de l'interface et des afficheurs | `Assets/_Project/ThirdParty/` et `LICENSES.md` ; la police maison dans `Art/Fonts/` |
| CC0, avec accord | Sons de secours | 3 ou 4 sons si la synthèse ne suffit pas | `Assets/_Project/ThirdParty/` et `LICENSES.md` |

Les voix MBROLA proposées par eSpeak NG ne sont pas utilisées : leurs licences sont souvent restrictives. Les variantes d'eSpeak NG qui portent le nom d'une personne ou d'une œuvre existante sont écartées.

#### Les modèles 3D (Blender scripté)

Chaque modèle a sa fiche de contrôle dans `ArtDirection/sheets/<asset>/` (face, côté et dos, la face en premier ; Marco en T-pose) et son statut dans `ArtDirection/assets.md`. Les budgets suivent le CLAUDE.md : personnages autour de 30 000 triangles au plus, objets de 5 000 à 10 000, décor lointain de 1 000 à 3 000.

| Famille | Contenu | Maillages | Triangles (environ) |
|---|---|---|---|
| Baie standard (kit pré-cassé) | châssis ; porte vitrée, cadre de porte, 2 jeux d'éclats pré-cassés ; lame intacte et 2 lames éventrées ; carte et 2 demi-cartes ; barrette ; carte graphique intacte et cassée ; ventilateur et pales ; colonne de voyants ; alimentation ; posés dessus : PC de bureau, écran cathodique ou imprimante à listing | 21 | 8 000 par baie complète |
| Baie, versions par lots | intacte, abîmée, éteinte, imposteur d'une rangée de 18 | 4 | 150, 150, 120, 12 |
| Baies spéciales | baie à roulettes (barricade) ; baie d'accueil avec son enseigne « RITA à votre service » ; variantes renforcée (bloc centre) et blindée (bloc nord : porte grillagée, lames vissées) | 4 | 6 500 chacune |
| Hall | dalle de faux plancher perforé, dalle de moquette, dalle de faux plafond, sol plein, mur, mur de la verrière avec ses montants, store ; poteau, ferme ; chemin de câbles droit, angle et passerelle ; boîte de jonction intacte et tranchée ; faisceau arraché ; néon de plafond ; gaine ; grille ; porte de confinement ; porte à badge ; armoire de brassage (décor) ; portique du QI ; panneau d'allée ; 3 panneaux de signalétique ; imprimante à tickets et ticket ; écran d'accueil ; chaise à roulettes, plante verte, fontaine à eau | 32 | 20 à 1 500 chacun |
| Monte-charge | cabine (posée deux fois), 2 vantaux, panneau de boutons (P, 0, −1 à −4, Z), cadre, édicule en surface | 6 | 4 500 |
| Parking | sol et marquages, lampadaire, clôture, palette, cône, benne, guérite du gardien | 7 | 3 000 |
| Camionnette de Marco | carrosserie, roues, trappe et auvent, comptoir, panneau perforé, tube néon de la trappe, balance, big bag, caisse, tableau blanc du cours de la barrette | 10 | 9 000 |
| Vallée, ville et fond du hall | relief en 3 couches, tour de refroidissement, toit de hall lointain, 4 immeubles, fond du hall et dôme | 10 | 9 000 au total, moins de 3 000 par pièce |
| Local technique | bureau, chaise, écran, tableau de liège, casier, néon | 6 | 3 000 |
| RITA | tête, cheveux, mèches, blancs des yeux, iris, cils, sourcils, bouche (6 formes), casque-micro, goutte de sueur ; plus des formes pour les paupières et les sourcils ; l'écran géant (coque beige bombée, dalle de verre, attaches à la charpente, afficheur du QI) | 11 | 15 000 pour la tête, 4 000 pour l'écran |
| Outils | clavier : boîtier, plaque de touches, plaque mécanique, cordon spiralé, fiche, post-it ; extincteur : bouteille, poignée, goupille, tuyau, diffuseur, détendeur ; hache : fer, manche | 14 | 6 000, 4 000, 2 000 |
| Mains | gant jaune en 3 poses (clavier, extincteur, hache), main gauche en 2 poses, manche de bleu de travail | 6 | 3 000 chacune |
| Touches volantes | largeurs 1, 1,5 et 2 ; légendes par atlas | 3 | 100 |
| Butin et débris | 3 éclats de verre, 3 tôles, 2 chutes de cuivre, 2 puces, 1 broche (la barrette, la carte graphique et les demi-cartes viennent du kit de la baie) | 11 | 50 à 300 |
| Marco | torse, long manteau ouvert, doublure de barrettes de mémoire, tête, casquette, grosse moustache, bras, avant-bras (posés en miroir), main en 3 poses, téléphone à clapet | 12 | 7 000 |
| Objets de la boutique | aimant de frigo, sac à dos, sac de chantier, casque antibruit, calculatrice solaire, masse, robot retourné, grenade IEM | 8 | 300 à 3 000 |
| Menu | porte vitrée figée, pré-fracturée, et ses éclats | 2 | 3 000 |
| **Total** | | **167** | |

**Les scripts Blender** (environ 12, dans `Tools/Blender/`) : `bays.py`, `hall.py`, `elevator_parking.py`, `van_marco.py`, `exterior.py`, `techroom.py`, `rita.py`, `tools_hands.py`, `shop_items.py`, `loot_debris.py`, `menu_diorama.py`, plus un `export.py` commun qui applique le contrat de nommage (section 22.4).

**Les poses des mains** sont modélisées directement, sans squelette. Le visage de RITA et Marco sont animés par code (formes de mélange et pièces rigides), comme le prévoient le design (« pas de squelette » pour la tête) et le CLAUDE.md (animation procédurale pour les formes simples).

#### Matériaux, shaders, textures et décals

**Les matériaux.** Environ 35 matériaux URP Lit, semi-réalistes. Toutes les couleurs viennent de `Palette.cs`, réalignée sur la bible de la direction B :
- plastique beige, neuf et jauni, mélangés au hasard dans les baies, les PC, les écrans et le clavier ; beige ombré pour les cadres et les touches de fonction ;
- moquette gris-bleu, faux plancher, faux plafond ; damier rouge et blanc des bandeaux et des étiquettes ;
- verre bombé des écrans et phosphore vert pour RITA ; rouge des afficheurs à 7 segments ;
- ambre des étincelles ; or des puces, cuivre et circuits verts pour le butin, toujours brillant ;
- jaune des post-its ; métal pour les touches renforcées ;
- jaune du gant et bleu de travail de la manche ; rouge de l'extincteur et de la hache ;
- sodium des lampadaires et néon de la camionnette au parking.

La bible interdit le noir pur et les ombres bouchées.

**Les Shader Graphs** (12) :
1. Écran cathodique de RITA : texture du visage, phosphore, lignes de balayage, gros pixels, coins arrondis, vignettage, sur une dalle bombée ; modes haute définition et polygones (les modes pixels et caractères viendront plus tard).
2. Plastique beige : jaunissement par plaques et crasse dans les creux, par un bruit en coordonnées monde.
3. Voyants des baies, dessinés par lots : état par baie, clignotement, battement de la cachette.
4. Vitre et ses étapes de fissure.
5. Givre : quantité, projection triplanaire.
6. Surchauffe : rougeoiement et ondulation.
7. Distorsion de chaleur (texture opaque activée).
8. Impulsion de la pensée dans les câbles : position, traînée, intensité.
9. Ciel du crépuscule : le ciel procédural du socle, en rose et violet.
10. Lumières de la vallée : scintillement par lots.
11. Touches : légende choisie par instance, et clavier qui perd ses touches (masque par touche).
12. Cartes de brume, qui s'effacent près de la caméra.

**Les textures** (75) :

| Texture | Nombre | Taille | Méthode |
|---|---|---|---|
| Masques de fissure (étoilée, éclatée) | 2 | 1024² | Blender |
| Atlas des légendes de touches (AZERTY, QWERTY) | 2 | 1024² | Blender |
| Façades des baies, base et émission (générées dans Unity par le socle, refaites dans Blender) | 2 | 1024² | Blender |
| Motifs de voyants | 1 | 256² | numpy |
| Faux plancher perforé et moquette en dalles (couleur, normales, masque) | 3 | 512² | Blender |
| Murs et faux plafond à dalles | 4 | 1024² | Blender |
| Plastique des baies : jaunissement, crasse, étiquettes et bandeaux à damier | 2 | 1024² | Blender |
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
| Sprites d'effets : brume, halo, étincelle, éclair, éclat d'écran | 5 | 256² | numpy et Blender |
| Interface : touche en 9 tranches (3 états), post-it, cadre de tampon, planchette, cadre de polaroïd, panneau de l'interface maison et sa barre à carreaux, réticule (2), touche de sauvegarde | 11 | 128 à 512 | Blender |
| Chiffres à 7 segments et LCD de la cagnotte (atlas de la police maison) | 1 | 512² | Blender |
| Logo | 1 | 2048 × 1024 | Blender, logo final de la direction B |
| Atlas d'icônes | 1 | 1024² | Lucide |
| Polaroïds de la boutique (11 articles achetables et 3 verrouillés) | 14 | 512² | Blender |

**Les décals URP** (technique Screen Space, 64 au plus, recyclés) : fissures, brûlures, givre, marquages au sol.

#### Les effets visuels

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
| 8 | Visage en polygones : sommets qui sautent, lignes de l'écran qui se déchirent | 30 à 60 |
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
| 21 | Boîte tranchée : étincelles ambrées et éclair blanc, gaine qui s'ouvre, câble qui fouette | 15 |
| 22 | Rangée arrachée : connecteurs qui sautent en cascade | 8 par baie |
| 23 | Pales des ventilateurs qui volent | 2 à 4 |
| 24 | Fenêtre d'offre qui vole en éclats | 30 |
| 25 | Vapeur des tours de refroidissement | 10 par tour |
| 26 | Scintillement de la vallée (shader) | — |
| 27 | Confettis d'achat et tampon « VENDU » | 40 |
| 28 | Ruban « RÉSERVÉ RITA » d'une rangée réservée | 1 |

#### Interface, icônes, logo

- **Les écrans** sont des prefabs uGUI : Canvas, Layout Groups et TextMeshPro (décision du 2 décembre). Ils sont 13 : avertissement du Boot, chargement, menu principal, confirmation, options (5 onglets), crédits, pause, HUD (avec sous-titres, post-its, aides et arc de direction), boutique (planchette), fenêtre d'offre (dans le monde), carton d'intro, fin de tranche, menu debug.
- **Les textes dans le monde** sont en TextMeshPro : portiques du QI, afficheur du monte-charge, post-its, ticket, étiquettes, textes flottants.
- **Les icônes Lucide** (environ 32), par exemple : keyboard, fire-extinguisher, axe, hammer, bot, zap, coins, hand-coins, backpack, magnet, headphones, calculator, server-off, memory-stick, cpu, circuit-board, flame, snowflake, cable, scissors, lock, ticket, triangle-alert, settings, volume-2, monitor, mouse-pointer-click, languages, play, log-out, flashlight, x. Elles complètent les pictogrammes de sécurité dessinés pour le jeu (design).
- **Le logo** est le logo final de la direction B (Phase 5), rendu dans Blender en 2048 × 1024 sur fond transparent.

#### Les polices

| Police | Usage | Licence | État |
|---|---|---|---|
| Fredoka | L'interface : titres, boutons, sous-titres, post-its, étiquettes, fenêtres de RITA, boutique | OFL | Convertie en TTF (graisse grasse) |
| 7 segments maison | Portiques du QI, afficheurs des baies et du monte-charge, LCD de la cagnotte | Dessinée pour le jeu | À dessiner dans Blender (chiffres, signes et quelques lettres), en atlas de sprites TextMeshPro |
| DejaVu Sans Mono | Ce qu'affichent les écrans de RITA (terminal, mode ASCII), menu debug | Licence libre de la famille DejaVu | En WOFF2 sur la machine (fournie avec Blender) ; à convertir en TTF de la même façon, sans téléchargement |
| Inter | Les petites légendes des touches de clavier | OFL | Convertie en TTF |

Les jeux de caractères couvrent le français et l'anglais : accents, « », ’, …, €, $, espaces fines insécables.

#### La musique (synthèse numpy, OGG)

Le thème et ses états sont décrits en section 16.3.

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

#### Les ambiances (synthèse numpy, CC0 en secours)

| Ambiance | Forme | Durée |
|---|---|---|
| Hall allumé : ventilateurs de PC, bourdonnement des néons, sifflement doux des écrans cathodiques | boucle | 60 s |
| Hall éteint : silence relatif, plastique et tôle qui refroidissent | boucle | 60 s |
| Bouches de ventilation (émetteurs ponctuels) | boucle | 30 s |
| Bips de serveurs | 6 sons ponctuels | 0,2 à 0,6 s |
| Parking : vent, ville lointaine, souffle des tours | boucle | 45 s |
| Monte-charge en mouvement | boucle | 20 s |
| Local technique : néon qui grésille | boucle | 20 s |

Soit 6 boucles et 6 sons ponctuels : 12 fichiers.

#### Les bruitages (synthèse numpy)

Les familles et les recettes viennent de la section 16.2 : une attaque brève, un corps de résonances accordées, une queue de débris. Trois à cinq variantes pour les sons fréquents.

| Groupe | Événements (variantes) | Fichiers |
|---|---|---|
| Frappe et matières | coup de clavier (5), coup sur plastique et tôle (4), verre qui s'étoile (4), verre en pluie (4), éclats qui tintent (4), coup de bouteille (4), coup de hache (4), câble tranché (3) | 32 |
| La baie | crissement des rails (3), éjection d'une lame (4), lame qui tombe (3), carte qui claque (4), confettis de puces (4), ventilateur qui ralentit (2), pales qui volent (3), extinction : relais, écran qui s'éteint et chute du bourdonnement (3) | 26 |
| Les touches | touche arrachée (4), cliquetis à l'atterrissage (5), « clac » du retour (3), « boing » sur une baie chaude (3) | 15 |
| Butin et argent | tic de ramassage sur une gamme montante (6), aimant (2), tiroir-caisse (2), compteur qui défile (1), sac plein (1), argent insuffisant (1) | 13 |
| La pensée | grésillement en boucle (2), battement de cœur quand elle est coincée (1), carillon de redémarrage (2), glitch du visage (3) | 8 |
| Surchauffe et extincteur | sifflement de surchauffe en boucle (1), jet de CO2 : début, boucle, fin (3), givre qui prend (3), baie gelée qui éclate (4) | 11 |
| Le monde | rangée qui s'éteint (2), connecteurs arrachés en chaîne (3), monte-charge : moteur, carillon d'étage, portes (4), stores de la verrière (1), imprimante à tickets (2), ticket arraché (1), barricade qui cède (2) | 15 |
| Le joueur | pas sur moquette et faux plancher (6), pas sur béton et asphalte (4), saut et réception (2), moulinet (3), changer d'outil (3), lampe frontale (1) | 19 |
| L'interface | post-it qui claque (3), tampon (3), carillon d'offre (1), fenêtre qui casse (2), tampon « VENDU » (1), touches mécaniques des menus (3), survol (2), ouverture et fermeture (2) | 17 |
| **Total** | **55 événements** | **156** |

Les règles de lecture (fondus, hauteur et volume variés à chaque lecture par `AudioBank`, 3D ou 2D) sont en section 16.1.

#### Les voix

La chaîne générale est en section 16.5. Pour la v0.1 :
- une table unique, `Dialogue/lignes.csv`, sert de source : identifiant, catégorie, déclencheur, palier, locuteur, émotion, texte affiché et texte prononcé dans chaque langue, morceaux, notes. Le texte prononcé corrige la prononciation (« 5 € » devient « cinq euros ») ;
- seul le traitement du palier haute définition est rendu ; il est pré-rendu, pas calculé pendant le jeu ;
- `DialogueImporter` crée la table, découpe les morceaux et calcule la courbe d'amplitude que suit la bouche ;
- les répliques d'offre sont découpées autour du montant et du numéro de rangée : « Je vous paie » + montant + « pour arrêter. », assemblés pendant le jeu avec 30 ms de fondu ;
- la queue de phrase « Puis-je faire autre chose pour vous ? » est un fichier à part, ajouté au bout des phrases longues.

Les volumes : les 38 répliques de RITA (section 22.5) font environ 80 fichiers pour les deux langues, soit environ 3 minutes de voix par langue ; plus 80 fragments de montants, 20 cris et les 10 babillages de Marco (0,5 à 2,5 s).

#### Les totaux

| Catégorie | Quantité | Taille estimée |
|---|---|---|
| Modèles 3D | 167 maillages, environ 12 scripts Blender | 60 Mo en mémoire |
| Matériaux | environ 35, et 12 Shader Graphs | — |
| Textures | 75 | 110 Mo en mémoire (compression BC7 et DXT) |
| Effets | 28 | — |
| Interface | 13 écrans, environ 32 icônes, 1 logo, 11 textures, 14 polaroïds | 20 Mo |
| Polices | 4 polices (3 familles libres et les 7 segments maison), environ 6 assets de police | 15 Mo |
| Musique | 12 fichiers | 9 Mo |
| Ambiances | 12 fichiers | 6 Mo |
| Bruitages | 156 fichiers | 14 Mo |
| Voix | environ 80 fichiers de répliques, 80 fragments, 20 cris, 10 babillages | 30 Mo en WAV, 10 Mo une fois importés |
| Build par plateforme | — | 300 à 600 Mo |

#### Les demandes

À demander à l'utilisateur, en une seule fois :
1. **Les sons CC0 de secours**, seulement si la synthèse ne convainc pas pour 3 ou 4 sons clés (verre en pluie, pas sur faux plancher, coup sur plastique), avec la source exacte et la licence de chacun.
2. **L'écoute de la voix de RITA** : quatre essais d'eSpeak NG, en français et en anglais, rendus dans les cinq paliers de la chaîne, avant de fabriquer les fichiers.

Les polices ne demandent plus de téléchargement.

### 22.9 La partie de vérification (Phase 8)

#### La méthode

**Le pilote automatique.** Claude ne peut pas tenir la souris en Play Mode. La partie complète est donc jouée par `PlaythroughBot` (module DebugTools), qui pilote le joueur par le crochet de test de `PlayerInputReader`. Il suit la route `VerificationRoute`, un ScriptableObject :
- il marche vers les points de passage et vise les pièces des baies ;
- il traque la pensée en entrant par le bout ouvert des rangées ;
- il monte vendre quand le sac est plein et achète dans l'ordre prévu ;
- il gèle, tranche et tire ;
- il répond aux offres selon la route.

**Les vitesses.**
- Étapes 0 à 6 à vitesse ×1 : on juge le ressenti et on prend les captures.
- Étapes 7 à 21 à ×4, avec la casse ×100 pour finir l'aile.
- Environ 15 min de temps réel pour 35 à 40 min de jeu.

**Le rapport.** Le pilote écrit un rapport JSON : l'heure de jeu de chaque étape comparée à la cible, et le nombre d'erreurs de la console.

**Ses limites.** Il joue plus vite qu'un humain. Ses temps servent à repérer les régressions, pas à valider le rythme. Le rythme et les 60 images par seconde se valident sur le PC de l'utilisateur, par une partie test, si l'utilisateur l'accepte.

**La sauvegarde.** La partie démarre sur une sauvegarde effacée par F1.

#### Le chemin, de l'intro au troisième palier

Temps de jeu visés pour un joueur normal, sur l'horloge de partie qui démarre au premier carton de l'intro.

| # | Étape | Ce qui se passe | Ce qu'on vérifie | Temps visé |
|---|---|---|---|---|
| 0 | Lancement | Boot, avertissement des flashs, menu | Réglages appliqués, musique d'attente, aucune erreur | moins de 10 s réelles |
| 1 | Menu | Survol des boutons, Options ouvertes puis fermées, Nouvelle partie | Les yeux de RITA suivent le curseur ; réplique au survol de Quitter ; le coup figé reprend 0,6 s | moins de 30 s réelles |
| 2 | Intro | Message d'attente, carton, descente, portes | Voix et sous-titres synchronisés ; main rendue à 0:09 ; l'intro se passe (vérifié sur une seconde partie) | 0:00 à 0:16 |
| 3 | Baie d'accueil | 3 coups : étoile, pluie, lame | Gels de 35, 50 et 45 ms ; touches lisibles en l'air ; « −2 QI » ; portique de 14 000 à 13 998 ; « Je vais considérer que c'était un accident. » | 0:09 à 0:25 |
| 4 | Premier ramassage | Passer sur les débris | Tics qui montent, « +0,40 € », sac | 0:25 à 0:35 |
| 5 | Première traque | La pensée file dans la rangée 4 ; on la rabat ; critique en B-04-18 | Chuchotement en 3D ; voyants qui battent ; cri ; visage en polygones 1 s ; « Échap » s'envole ; « −37 QI » ; série ×1 | 0:35 à 1:30 |
| 6 | Offre 1 et dévoilement | « Je vous paie 5 € pour arrêter. » ; trois refus à coups de clavier (« 8 € », « 12 € », « Dernier prix ») | Le bouton « Frapper » vole en éclats ; montants lus par fragments ; néons du hall en cascade ; stores ; lueur du crépuscule ; « il n'en reste que 47 999 » | 1:30 à 2:00 |
| 7 | Bloc sud et première rangée | Casse des allées 1 à 3 | Aides contextuelles ; rangée éteinte vers 4:30 : plafonniers, relais, post-it du butin ; machines plus calmes | 2:00 à 5:00 |
| 8 | Première vente et premier achat | Monte-charge, parking, Marco, « TOUT VENDRE », puis le sac à dos ou les touches renforcées | Trajet de moins de 30 s ; balance ; total qui défile ; Marco parle ; l'achat se voit ; sauvegarde | 5:00 à 6:30 |
| 9 | Offre d'épargne | Acceptée en maintenant F | Ruban « RÉSERVÉ RITA » sur la rangée proposée ; compromission +2 ; case cochée sur le Contrat RITA | vers 8:00 |
| 10 | Surchauffe | RITA chauffe les baies attaquées | « boing », touche qui fond ; ondulation ; −30 % de vitesse ; réplique d'annonce | dès 10:00 |
| 11 | Palier 2 : extincteur | Achat chez Marco | Objectif atteint ; l'extincteur quitte le panneau perforé et passe en main ; réplique | vers 11:00, toujours avant 15:00 |
| 12 | Barricade | Geler puis briser les 4 baies mobiles | Jauge de CO2 ; gels de 120 ms ; « Barricade ouverte » | 11:00 à 13:00 |
| 13 | Bloc central | Geler et briser ; traques dans les boucles ; acheter givre profond, aimant de frigo et sac de chantier ; accepter un pot-de-vin et respecter la pause | Fuite par l'autre bout ; 2 leurres ; un raté casse la série ; post-it « PAUSE » qui compte ; coups refusés pendant la pause ; aimant collé au clavier | 13:00 à 22:00 |
| 14 | Bloc nord et ticket | Traques dans le bloc nord ; un ticket arraché | Ticket en gros plan, « Ticket ajouté au dossier » | 22:00 à 28:00 |
| 15 | Offre de troc | « Une hache neuve contre deux minutes de pause. » refusée | Réplique de refus ; rien ne change | vers 21:00, pendant l'étape 14 |
| 16 | Palier 3 : hache | Achat chez Marco | Hache en main ; réplique | vers 28:00 |
| 17 | Piéger et arracher | Trancher les 2 boîtes d'une rangée du bloc nord ; critique ; tirer un faisceau tranché | « Pensée enfermée : rangée 15 » ; 18 baies qui meurent en cascade ; un coup les vide | 28:00 à 31:00 |
| 18 | Pause et options | Échap ; volumes ; champ de vision à 100 ; sensibilité ; textes en anglais, voix en français, monnaie en dollars ; retour au français | Valeurs appliquées tout de suite et retrouvées dans `settings.json` | 31:00 à 32:00 |
| 19 | Sauvegarde et chargement | Menu principal, puis Continuer | Mêmes argent, QI, outils, baies, boîtes tranchées, rangée réservée et butin au sol ; dernier point sûr ; « Rebonjour. » | 32:00 à 33:00 |
| 20 | Promesse rompue | Casser la rangée réservée | Aucun argent retiré ; RITA vexée ; plus d'offres pendant 5 min | 33:00 à 34:00 |
| 21 | Aile rasée | Fin de la casse | Carte « Fin de la version 0.1 » avec les statistiques ; promenade libre ensuite | vers 35:00 (33 min pour le joueur moyen du modèle) |
| 22 | Clôture | Captures, console, builds | Zéro erreur, artefacts présents | — |

#### Les captures

Toutes en HD par F1, dans `Docs/Screenshots/`. On les regarde soi-même avant de les montrer (CLAUDE.md).

| Fichier | Contenu |
|---|---|
| v01_menu.png | Menu : logo, boutons, hall vivant, coup figé, visage |
| v01_intro_monte_charge.png | Cabine, post-it, afficheur, bouton Z |
| v01_gameplay_keyart.png | « Pose key art » : allée 2 vers le nord, coup à droite, étincelles, touches, écran géant au fond, portique, fenêtre d'offre à gauche |
| v01_critique.png | Critique : visage en polygones, arc, « −37 QI », tampon |
| v01_offre.png | Fenêtre d'offre et bouton « Frapper » qui éclate |
| v01_devoilement.png | Néons du hall en cascade, lueur du crépuscule et montants sur la moquette |
| v01_rita_ecran.png | RITA en train de parler, en gros plan sur l'écran d'accueil |
| v01_boutique.png | Planchette, polaroïds, Marco cadré |
| v01_marco.png | Marco en train de parler, la vallée derrière |
| v01_hud_vente.png | Le moment le plus chargé : total qui défile, post-its, textes flottants |
| v01_extincteur.png | Jet de CO2 et baie gelée |
| v01_hache.png | Rangée arrachée |
| v01_rangee_eteinte.png | Une rangée éteinte à côté d'une rangée allumée |
| v01_options.png | Écran des options |
| v01_anglais.png | HUD, fenêtre d'offre et sous-titres en anglais, en dollars |

On compare avec la key art de la direction B, les images d'ancrage et la bible (Phase 5), point par point :
- les teintes de la bible (beige, moquette gris-bleu, rouge pizzeria, vert phosphore, ambre des étincelles) ;
- la taille et la place de l'écran géant et de son visage ;
- la lisibilité des afficheurs à 7 segments et des touches ;
- le sens des étincelles ;
- la profondeur de la brume de poussière, jamais noire ;
- le style de la fenêtre d'offre et de l'interface maison.

Chaque écart est corrigé avant le tag.

#### Done gate, console et builds

- **Les six axes du visual-scorecard**, notés de 1 à 5 avec une preuve chacun : discipline de la palette, unité de style, profondeur de la lumière, silhouettes, intention de l'interface, visibilité du retour. Tout ce qui est sous 3 est corrigé, et au moins une passe de correction est faite même si tout passe. Le contrôle machine vient d'abord : aucun `Default-Material`, aucune police par défaut non stylée, aucune particule ni aucun panneau blanc ou gris par défaut.
- **La console** : zéro erreur, lue par `unity command console get --level warn` (le champ `groundTruth` donne le vrai nombre). Les avertissements propres à Unity sont notés dans le journal.
- **Le contrôle en Play Mode** : l'état de la partie est lu par `unity command script eval` après le passage du pilote, et des captures sont prises par `unity command capture game_view --source camera`.
- **Les builds** : macOS (Apple Silicon) et Windows x64 en Mono, l'IL2CPP de Windows ne pouvant pas se compiler depuis un Mac. La preuve tient en trois faits : la commande a réussi, le journal n'a aucune erreur de build, et l'artefact existe avec une taille non nulle.
- **La livraison** : `Docs/CHANGELOG.md`, `Docs/JOURNAL.md`, `Docs/BACKLOG.md` et `Docs/DECISIONS.md` à jour, commit, tag `v0.1-base`, compte-rendu à l'utilisateur.

### 22.10 Les risques de la tranche et leurs parades

Les risques de design (chasse, clics, trajets, offres, rythme des achats, beige) sont en section 6.5. Ceux-ci sont propres à la production de la tranche.

| Risque | Signe d'alerte | Parade |
|---|---|---|
| Espace disque : environ 10 Go libres après l'installation de Unity et du module Windows (journal du 2 décembre) | Le dossier Library, les rendus Blender, les cuissons et deux builds remplissent le disque | Mesurer avant chaque lot ; garder les sources lourdes hors de `Assets/` ; nettoyer les builds intermédiaires ; proposer une liste de nettoyage à l'utilisateur |
| 8 Go de mémoire vive : éditeur, Blender et cuissons en même temps | Échange sur disque, éditeur qui gèle | Un seul outil lourd à la fois (verrou existant) ; cuissons courtes ; navigateur fermé pendant les builds |
| La casse physique fait chuter les images (reproche fait au genre) | Plus de 2 ms de physique, chutes à la casse en chaîne | Budget de 150 corps réparti par sorte, pièces pré-cassées, petit butin en particules, tas figés, test de charge dès la greybox, plafond réduit en vitesse rapide |
| Bascule entre baie réelle et baie dessinée par lots : saut d'image ou état perdu | Une baie change d'aspect ou se répare en approchant | Même maillage et même matériau des deux côtés ; état unique dans `BayField` ; hystérésis ; 4 bascules par image ; test automatique |
| Le geste devient répétitif | La partie test traîne entre 15 et 30 min | Recette variée par état, critiques et séries, améliorations qui se voient, surchauffe à 10 min, extincteur à 11, barricade, boucles du bloc central, offres, hache vers 28 min ; rythme mesuré par le pilote |
| L'aile est trop petite ou trop grande pour le rythme | La hache arrive quand l'aile est presque rasée, ou l'aile traîne après la hache | 329 baies ; le modèle rase l'aile en 33 min et donne la hache à 28 min ; le nombre de rangées est une donnée du `HallLayout` ; temps mesurés par le pilote ; prix réglés par `economy/` |
| La voix eSpeak NG est trop dure ou peu intelligible, surtout en français | L'utilisateur la rejette à l'écoute | La figer tôt : quatre essais à écouter ; colonne « texte prononcé » ; traitement commun ; sous-titres activés par défaut ; pas de MBROLA |
| RITA parle trop peu ou se répète | 38 répliques et 10 min de repos chacune : des critiques muets | Cris hors du plafond ; visage qui réagit à chaque coup ; directeur de rythme ; fragments des montants |
| L'humour ne tient pas, dans les deux langues | Répliques jugées plates | Écrire les deux langues ensemble, et remplacer une blague qui ne passe pas plutôt que la traduire (design) ; validation du ton sur 15 répliques ; temps de repos contre la répétition |
| Les sons synthétisés manquent de « satisfaisant » (verre, métal) | Le coup sonne comme un bip | Sons en couches (attaque, corps, queue), 3 à 5 variantes, comparaison ; 3 ou 4 sons CC0 de secours avec accord |
| L'éclairage d'un intérieur clair (lightmaps, APV et leurs deux scénarios, directionnelle qui baisse, lumières d'allée) : plus cher qu'une nuit | Rangée éteinte encore éclairée, bruit de cuisson, GPU au-delà de 12 ms | Valider dans la greybox ; cuire l'indirect, jamais de lumières dynamiques en nombre ; mélange des scénarios selon la part de rangées allumées ; repli tout en temps réel non ombré (Forward+) |
| Moiré du faux plancher perforé, des lignes de balayage et des câbles fins | Scintillement en mouvement | Mipmaps, perforations en normales plutôt que découpées, lignes de balayage atténuées avec la distance, SMAA et TAA comparés |
| Performances inconnues sur le PC de l'utilisateur | Moins de 60 images par seconde chez lui | Demander sa configuration ; préréglages ; échelle de rendu et STP ; un build Windows lui est envoyé dès la greybox |
| Écart avec l'économie et le design (rythme, QI, catalogue) | Extincteur après 15 min, hache trop tôt ou trop tard, noms qui divergent | Toutes les valeurs dans des ScriptableObjects ; temps mesurés par le pilote ; arbitrages tenus à jour (section 23) |
| Accrocs à la première frappe (compilation de shaders, pools vides) | Image qui saute au premier coup | Préchauffage des shaders et des pools dans Boot ; mesure de la première frappe |
| Police à chasse fixe encore en WOFF2, police à 7 segments à dessiner | Import impossible dans TextMeshPro, afficheurs illisibles en petit | Conversion en TTF comme pour Inter et Fredoka, sans téléchargement ; 7 segments en atlas de sprites, testés à la taille d'une miniature |
| Mal des transports (vue subjective, secousses, balancement, ondulation) | Gêne en test | Options : secousses de 0 à 100 %, gel d'image, balancement et ondulation coupables, champ de vision de 75 à 110° |
| Dérive du périmètre (secteurs, Guichet, robots, masse) | Tâches hors liste dans le backlog | Liste d'exclusions (section 22.6) ; tout ajout est une décision de l'utilisateur |
| Le babillage de Marco paraît bon marché | Rejet à l'écoute | Synthèse soignée (formants, intonation qui suit la ponctuation), répliques courtes ; le choix de la voix revient à l'utilisateur |
| Textes anglais ou français qui débordent | Boutons coupés | Layout Groups et tailles souples en uGUI ; capture en anglais dans la vérification |
| Build Windows depuis le Mac | Échec en IL2CPP | Mono pour la v0.1 |
| Licences | Une police ou un son mal crédité ; un nom réel qui se glisse | eSpeak NG reste hors du jeu (seuls les fichiers audio entrent) ; OFL et ISC crédités ; aucun logo ni nom réel sur les accessoires ; le nom de la pizzeria vérifié avant usage |

---

## 23. Arbitrages

Les sources se contredisaient sur les points ci-dessous. Chaque ligne dit ce qui s'opposait, ce qui est retenu, et où le lire. Abréviations : « fiche » pour la fiche du concept, « design » et « v0.1 » pour les deux brouillons, « modèle » pour `model.py` avant cette version, « B » pour la fiche de la direction artistique B.

### 23.1 Le monde et la structure
- **La taille du Hall Général** : 6 000 baies (design) contre 8 000 par hall et 48 000 en tout (fiche, design) → 8 000 baies, comme chaque hall de quartier (section 10.2).
- **Le monte-charge de l'intro** : au bout du hall côté dôme, le visage dans le dos (design), contre au fond côté verrière, face au dôme (v0.1) → au fond, côté verrière, face au dôme, pour garder le cadre de la key art ; l'atrium s'atteint par le boulevard après la chute du Guichet (sections 10.2 et 14.5).
- **Le trajet vers Marco** : la camionnette reste au parking (design), loin du dôme avec ce monte-charge → elle s'installe au pied du dôme à la chute du Guichet, et chaque hall reste à moins de 30 s du comptoir (section 14.5).
- **La baie** : 2 m de haut (design) contre 2,5 m (key art) → 0,6 × 2,4 × 1,1 m, une armoire vitrée surmontée d'un PC et d'un écran, comme dans la direction B (sections 1.8 et 14.2).
- **Les allées** : 1,2 m (design) contre 2,4 m (key art) → 2,8 m entre les façades, assez pour la vue subjective et les débris au sol (section 14.2).
- **Le piège de la hache** : enfermer la pensée dans un secteur (fiche) contre dans une rangée (v0.1) → les deux : trancher les deux boîtes d'une rangée l'y enferme, trancher le faisceau maître éteint le secteur entier (sections 9.4 et 10.1).
- **L'épargne** : une allée (fiche) contre un secteur (design) → une à quatre rangées selon la zone, jamais un secteur entier (section 12.3).
- **Les niveaux du dessous** : un badge par niveau (modèle) contre une ouverture par la chute d'un quartier (fiche) → ouverts à la chute, sans badge (section 10.8).
- **Le pizzaiolo** : Lucien Ferrandi (design) → Lucien Fornaro, car Ferrandi est le nom d'une école réelle (section 5.2).

### 23.2 La frappe, la chasse et le rythme
- **Le critique** : une lame qui jaillit et « −22 QI » (design, v0.1) contre un butin multiplié (modèle) → la baie de la pensée éclate avec trois voisines : 4 baies pour la jauge, le butin de 3, « −37 QI » au premier critique (sections 9.5 et 13.1).
- **Le clavier** : cinq améliorations (design) → trois, Touches renforcées I et II et Clavier mécanique ; le Rétroéclairage réactif devient le Bracelet réactif ; le Câble spiralé et le Pavé numérique disparaissent, et la fenêtre de série reste fixe à 25 s (sections 4.6 et 9.6).
- **La hache** : vers 21,5 min (modèle) contre 25 à 35 min (design) → 25 à 40 min dans la partie complète (0h36 pour le joueur moyen), 25 à 35 min dans la v0.1 (0h28) (sections 3.4 et 22.5).
- **Les robots retournés** : dès la chute de la Vision (design), qui peut tomber en premier vers 1 h 15 → après la Vision et au moins deux quartiers tombés, pour garder « vers la 2e heure » de la fiche (section 3.1).
- **La main rendue au joueur** : vers 5 s (fiche) contre avant 15 s (v0.1) → à 9 s, carton et fin de la descente compris (sections 1.3 et 17.8).
- **La baie morte** (arrachée, grenade) : comptée tout de suite ou une fois vidée, question ouverte du modèle → elle bloque la pensée tout de suite, mais ne compte pour la jauge qu'une fois vidée (section 10.1).
- **La règle des 3 minutes** : non tenue par le modèle (un achat voulu à 3 min au plus 86 % du temps, pour le joueur moyen) → 15 objets de quartier et 6 articles de vitrine ajoutés ; la règle reste une cible à mesurer en jeu (sections 3.2 et 4.7).

### 23.3 L'économie et la négociation
- **La monnaie** : des crédits neutres (modèle) contre l'euro et le dollar (design) → l'euro en français, le dollar en anglais, avec les mêmes nombres (section 4.1).
- **Le hall de départ du modèle** : 288 baies, 12 par rangée, 4 lames (modèle) contre 18 baies et 6 lames (design, v0.1) → trois blocs de 6 rangées de 18 baies à 6 lames, puis le Guichet, qui vaut le travail de 25 baies ; le modèle suit (section 10.2).
- **Le QI** : « −2 QI » par coup et des seuils à 10 000, 5 000, 1 500 et 150 (modèle) contre des points par lame et des seuils à 5 000, 1 800, 600 et 40 (design) → la règle du design, recalibrée dans le modèle (section 13.1).
- **Le rythme des offres** : une première offre à 28 s, une toutes les 4 min, des pauses de 45 s (modèle) contre avant 2 min, toutes les 2 à 4 min, des pauses de 15 à 30 s (design) → juste après le premier critique et au plus tard à 1 min 30, puis toutes les 2 à 4 min ; pauses de 20, 25 puis 30 s (section 12.3).
- **Le seuil de la fin à part** : 25 offres acceptées (modèle) contre un tiers des offres d'une partie (design) → 25 points de compromission, environ un tiers des 70 offres du joueur moyen (section 12.4).
- **La pause d'un pot-de-vin ou d'un troc** : où elle court, question ouverte du modèle → seulement dans le hall de l'accord ; en sortir la gèle (section 12.3).
- **La chute de la Mémoire** : les accords tombent (design), mais le sort des rangées épargnées restait ouvert → elles restent allumées sur une dérivation et nourrissent la réserve jusqu'à ce qu'on les casse, sans trahison (section 12.5).
- **La calculatrice solaire** : vendue après une chute (modèle) contre dès le début pour presque rien (design) → dès le début, pour 1 € (section 3.2).
- **Les noms des améliorations** : Frappe en rafale, Casque d'écoute, Sac cabas, Aimant de frigo géant (modèle) contre les noms du design → ceux du design : Clavier mécanique, Casque antibruit, Sac de courses, Aimant de frigo (section 4.6).
- **La Touche Échap I à VIII** (modèle) → le Contrat collector I à VIII : Marco paie plus cher le butin des critiques (section 3.2).
- **Les sacs** : un Sac cabas de 20 kg (greybox, modèle) et un Conteneur à roulettes (modèle) → le Sac de courses de 25 kg au départ, puis le Sac à dos, le Sac de chantier, le Big bag et la Benne à roulettes (section 3.2).
- **Gardés tels quels après examen** : les grenades rechargées au comptoir seulement ; le badge en vente dès l'entrée dans le quartier précédent, le premier dès le bloc nord ; l'épargne payée moitié tout de suite, le reste à la fin du secteur ou du bloc ; l'ordre par défaut des quartiers (sections 3.1, 3.4, 10.2 et 12.3).

### 23.4 La v0.1
- **Les trois paliers d'outil du brief** : en acheter trois, jusqu'à la masse, ou en avoir trois en main → le clavier fourni, puis l'extincteur et la hache ; la masse ajouterait un outil entier, et le brief arrête la partie de vérification au troisième palier (section 6.1).
- **La fin de la v0.1** : la chute du Guichet, ou un carton → un carton « Fin de la version 0.1 » quand les rangées non épargnées de l'aile sont éteintes ; ni armoires ni Guichet (section 6.2).
- **Le local technique et les imprimantes à tickets** : rangés dans le Hall Général complet (design), alors que leurs indices tombent entre 5 et 45 min → dans la v0.1 (sections 5.3 et 6.2).
- **Le troc** : le prochain outil, quel qu'il soit (design) → la hache seulement dans la v0.1, dès 20 min (section 6.2).
- **Les ajouts de la v0.1 au design** : la barricade du bloc centre, le coup figé du menu, le post-it d'objectif, le bouton Crédits, l'écran d'accueil de RITA, le dévoilement de la verrière → tous gardés (sections 10.2, 13.4, 14.7, 17.2 et 17.7).
- **Les cris du critique** : dans le plafond de 250 répliques, ou en dehors → en dehors, comme des bruitages de voix (section 15.2).

### 23.5 La direction artistique B
Les deux brouillons suivaient la key art et la bible provisoire. La direction B, choisie le 2 décembre, l'emporte pour l'apparence ; la fiche du concept garde la prémisse et les moments clés.
- **Le visage de RITA** : un hologramme géant au-dessus du dôme (fiche, design) → des écrans cathodiques géants pendus à la charpente et un mur d'écrans sous la coupole, en phosphore vert ; les cinq paliers de la fiche restent (sections 13.4 et 14.4).
- **Le hall** : bleu glacier, caillebotis et plafonniers (fiche, design) → baies beiges, faux plancher et moquette, néons de bureau, brume de poussière jamais noire (section 14.6).
- **Le ciel** : nuit noire, puis bleu nuit (design) → crépuscule rose et violet, puis violet profond, jamais de nuit bleue, et l'aube rose (section 14.8).
- **La descente** : une palette qui se réchauffe, du gris-bleu au beige (design) → tout reste beige ; on descend vers moins de néons et plus de phosphore (section 10.8).
- **La pensée** : une impulsion blanche (design, v0.1) → du vert phosphore, la couleur de RITA ; blanc, jaune ou magenta en option (sections 9.1 et 21).
- **La couleur d'action** : l'orange (design) → le rouge pizzeria ; « −N QI » en blanc sur une pastille rouge (sections 8.6 et 17.1).
- **Les fenêtres de RITA** : un panneau de verre bleu-gris (design, v0.1) → l'interface maison, un panneau beige à barre de titre à carreaux (sections 17.1 et 17.4).
- **Accepter une offre** : une touche Entrée sur la planche d'interface B → maintenir F pendant 0,6 s : la touche reste sous la main gauche, et l'appui long évite les accords par accident (section 12.2).
- **Les polices** : Inter pour les textes, DejaVu Sans Mono pour les compteurs (v0.1) → Fredoka pour toute l'interface, des 7 segments maison pour les afficheurs, DejaVu Sans Mono pour les écrans de RITA, Inter pour les légendes des touches (sections 17.1 et 22.8).
- **Les bras du joueur** : des manches orange à bande réfléchissante (design, v0.1) → des manches de bleu de travail, avec les gants jaunes (section 7.1).
- **Marco** : lunettes rondes, gilet matelassé, mitaines (v0.1) → casquette, grosse moustache, long manteau ouvert doublé de barrettes de mémoire (sections 22.5 et 22.8).
- **La camionnette** : une guirlande d'ampoules (v0.1) → un tube néon, car B interdit la guirlande (section 14.10).
- **Les étincelles de la hache** : bleues (design) → ambrées, avec un éclair blanc quand on tranche un câble (section 8.3).
- **Les voyants d'une baie étoilée** : orange (design) → rouges, la couleur des coups (section 8.1).
- **L'œil d'un robot retourné** : orange (design) → il passe du vert de RITA au rouge des coups (section 3.1).
- **Le Pointeur vert** (design, modèle) → le Pointeur longue portée, car le vert appartient à RITA et un point vert se confondrait avec sa pensée (section 4.6).
- **La vague de la grenade IEM** : bleue (fiche), alors qu'une couleur de quartier ne sort pas de son quartier (B) → gardée : c'est un effet d'outil, pas la lumière d'un hall, et l'un des moments clés de la fiche (section 3.1).
- **Les halls sans Énergie** : « dans le noir » (fiche) contre « pas de noir pur » (B) → une pénombre beige et violette, avec les voyants, les écrans en veille et la lampe frontale (section 14.8).
- **Le tonemapping** : ACES et une balance des blancs froide (v0.1) → Neutral, comme les planches B (section 14.6).
- **L'interface dans Unity** : UI Toolkit (B) → uGUI et TextMeshPro, décision du 2 décembre (section 22.8).
- **Les effets** : VFX Graph (B) → des Particle System en pool, suffisants pour quelques dizaines de particules par effet (section 22.8).
- **Le logo et la key art** : ceux d'avant la direction B → refaits en Phase 5 ; la key art actuelle ne sert plus que pour le cadrage, le ton et la composition (sources en tête du document, section 17.7).

### 23.6 La greybox
- **La greybox du 2 décembre** contre ce document → la table de la section 22.2 tranche chaque écart : baie, blocs, QI, pensée, critique, outils, revendeur, sac, prix, types d'amélioration, butin, joueur et look.

**Ce qui reste ouvert** relève de l'utilisateur : les cinq points du statut, en tête du document.
