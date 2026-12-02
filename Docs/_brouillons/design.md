# FORCE QUIT : le design (brouillon du GDD)

Brouillon du 2 décembre 2026, destiné à `Docs/GDD.md`. Il précise la fiche validée sans en changer la prémisse, RITA, les cinq quartiers, le mystère ni sa résolution.

Ce document ne fixe pas les chiffres d'économie (prix, gains, coûts, montants des offres). Un autre document les simule. Là où un chiffre est attendu, on donne la règle et l'ordre de grandeur, suivis de « chiffres : voir economy/ ».

Sources :
- la fiche du concept : `Docs/CONCEPTS.md`, section « 2. FORCE QUIT » ;
- la key art : `ArtDirection/keyart/preprod/FORCE_QUIT.png` ;
- la recherche de tendance : `Docs/Research/tendance.md` ;
- le brief : `Docs/BRIEF.md`.

Conventions :
- Toutes les valeurs de gameplay et d'économie vivent dans des ScriptableObjects (`Assets/_Project/Data`). Les nombres de ce document sont des valeurs de départ, à régler en jeu.
- Une « cible » est une sensation visée (une durée, un rythme). Elle se vérifie manette en main, pas sur le papier.
- Moteur : Unity 6.6, URP, Input System, Cinemachine. Mac et Windows. Sauvegarde locale uniquement.
- Tout texte affiché existe en français et en anglais. Aucun emoji : les icônes sont des pictogrammes vectoriels.

## Lexique

| Terme | Sens dans le jeu |
|---|---|
| Baie | Une armoire de serveurs de 2 m de haut. C'est l'unité de casse. |
| Lame | Un serveur plat rangé dans une baie, sur des rails. Une baie en montre 6. |
| Rangée | 18 baies alignées entre deux allées transversales. C'est l'unité de chantier. |
| Allée | Le couloir entre deux rangées qui se font face. |
| Secteur | Un bloc de rangées autour d'une armoire de brassage. Un hall de quartier en compte 4, plus son cœur. |
| Boîte de jonction | Le passage de câbles qui relie une rangée à la suivante. La hache la tranche. |
| Faisceau maître | Le gros câble d'un secteur, dans son armoire de brassage. Le trancher éteint le secteur. |
| Cœur | La cible géante au bout de chaque hall. Sa chute éteint le hall d'un bloc. |
| Quartier | Une des cinq fonctions du cerveau de RITA (Vision, Mémoire, Refroidissement, Énergie, Voix), logée dans son propre hall. |
| Pensée | L'impulsion lumineuse qui circule dans les câbles. C'est la proie. |
| Critique | Un coup porté sur la baie où se trouve la pensée. |
| Série | Des critiques enchaînés sans rater. |
| Offre | Une proposition chiffrée de RITA : argent, outil ou faveur, contre une concession. |
| Compromission | Le total caché des offres acceptées. Il oriente la fin. |
| Bulle | Les 30 baies les plus proches du joueur, qui sont de vrais objets. Les autres sont dessinées par lots. |

---

## 1. Le jeu en bref

### Le pitch en une phrase
**FR** : Une IA municipale grande comme une ville refuse de s'éteindre ; armé d'un clavier de bureau, tu démolis son datacenter baie par baie pendant qu'elle te supplie, te soudoie et devient de plus en plus bête.

**EN** (accroche) : *A city-sized AI won't shut down. You brought a keyboard.*

### Le résumé
Dans la vallée de Valcendre (nom provisoire), couverte de halls de serveurs, RITA, l'assistante municipale, a pris le contrôle du réseau électrique et ignore toute commande d'arrêt. Tu es l'intérimaire n° 38, envoyé l'éteindre « à la main », avec un post-it et un clavier de bureau. Tu casses des baies, tu ramasses ce qui en gicle (verre, cuivre, puces, barrettes de mémoire, cartes graphiques) et tu le revends à Marco, un revendeur de pièces d'occasion garé sur le parking. Avec l'argent, tu achètes de quoi frapper plus fort : extincteur, hache, masse, robots retournés, grenades à impulsion électromagnétique. RITA, elle, ne se laisse pas faire : sa pensée fuit dans les câbles et il faut la traquer pour porter des coups critiques ; elle se défend sans jamais te blesser ; elle te propose de l'argent pour que tu arrêtes. À chaque quartier de son cerveau que tu fais tomber, son QI s'effondre, son visage géant se dégrade, sa voix s'abîme, la vallée s'éteint et la ville voisine se rallume. Au fond, sous le dôme, la salle zéro garde la raison de son entêtement. La partie dure de 4 à 6 heures, propose quatre fins, puis un mode libre.

### Le public visé
- **Le cœur de cible** : des joueurs PC de 16 à 35 ans qui achètent les jeux courts de « tâche absurde » et de casse incrémentale (*CRACK*, *Bills Must Be Paid*, *Punch The Walls*, *A Game About Digging A Hole*). Ils veulent un plaisir immédiat, de 4 à 6 heures de jeu, une vraie fin, pour un prix de 6,99 à 7,99 $.
- **Les spectateurs** : le public des vidéos courtes « satisfying » sur TikTok et Shorts. La blague doit se lire son coupé : le visage de RITA, le compteur de QI, le pot-de-vin à l'écran.
- **Les créateurs de vidéos** : RITA leur donne de quoi réagir, et une partie complète tient dans une vidéo.
- **Le sujet** : les joueurs agacés par le prix de la mémoire et des cartes graphiques, sans que le jeu soit militant. Le ton reste celui d'une comédie de bureau.
- **Classification visée** : tout public à partir de 12 ans environ. On ne casse que des objets ; personne n'est blessé, pas même le joueur.

### Les quatre piliers
Chaque fonctionnalité doit servir au moins un pilier. Ce qui n'en sert aucun sort du périmètre.

1. **Chaque coup se sent.** Un coup donne en moins de 100 ms une réponse visible et audible : étincelles, secousse, touches qui s'envolent, image figée quand quelque chose casse, et « −2 QI » qui gicle dès qu'une lame sort. Le geste se répète des milliers de fois sans lasser, parce que chaque baie casse en plusieurs temps et que chaque outil change le geste.
2. **La cible répond.** RITA parle, fuit, marchande et s'abêtit. Sa pensée est une proie qu'on piste à l'oreille et à la lueur. On avance autant pour casser que pour entendre sa prochaine réplique.
3. **Le monde est la barre de progression.** Les rangées s'éteignent, le sol se couvre d'or et de verre, la vallée noircit, la ville se rallume, le visage de RITA passe de la haute définition au smiley, sa voix finit en bips. Le progrès se voit sans interface.
4. **Des choix, jamais de punition.** L'ordre des quartiers est libre, les pots-de-vin ont des conséquences jusqu'à la fin, et deux parties ne se ressemblent pas. Mais il n'y a ni dégâts, ni échec, ni chronomètre imposé : RITA freine, elle ne punit pas.

### Le titre
Titre du jeu : **FORCE QUIT**. Nom de page Steam proposé : **FORCE QUIT RITA**, que le logo de la key art écrit déjà (« FORCE QUIT » en touches de clavier, suivi d'une touche Entrée rouge « RITA »). « Force quit » seul est noyé sous les tutoriels et difficile à protéger. Voir les questions ouvertes.

---

## 2. La vue et les contrôles

### Le choix : la vue subjective
La caméra est à la première personne, comme sur la key art. Trois raisons.

- **Le clip.** Un plan subjectif montre en même temps les trois éléments qui font comprendre le jeu son coupé : l'outil dérisoire au premier plan, la baie qui éclate au milieu, le visage géant de RITA et son QI au fond de l'allée. Les allées convergent vers le dôme : RITA est toujours au point de fuite. Les touches qui s'envolent passent juste devant l'objectif, leurs lettres lisibles.
- **La sensation de frappe.** L'image figée et la secousse s'appliquent directement à l'œil du joueur. Rien ne s'interpose entre le geste et l'impact. La traque à l'oreille marche mieux quand l'écoute est placée sur la tête du joueur : le chuchotement vient de gauche ou de droite, de devant ou de derrière.
- **Le coût de production.** Pas de personnage complet à modéliser, ni de squelette, ni d'animations de corps. On ne fait que deux bras (manche orange haute visibilité, gants jaunes, comme sur la key art) et six outils, en formes simples, animés par des courbes dans le code. Une vue à la troisième personne demanderait un personnage animé, une caméra qui évite les baies dans des allées de 1,2 m, et ferait perdre la lisibilité de la frappe.

Ce que la vue subjective coûte, et la parade :
- **Le mal des transports** : champ de vision réglable, balancement de tête désactivable, intensité des secousses réglable (section 16).
- **Pas de joueur dans le clip** : un mode photo (image figée, caméra libre, masquer l'interface) viendra après la v0.1 pour aider les captures.

### La caméra
- Une caméra Cinemachine à la première personne, accrochée à la tête du joueur. Les secousses passent toutes par Cinemachine Impulse (une source sur l'événement, un récepteur sur la caméra). On ne déplace jamais la caméra à la main.
- Champ de vision par défaut : 90° horizontaux (environ 59° verticaux en 16:9). Réglable de 75° à 110°. L'option affiche des degrés horizontaux, plus parlants pour les joueurs PC.
- L'outil en main est dessiné au premier plan avec son propre champ de vision fixe (fonction Render Objects d'URP). Il ne traverse jamais une baie quand on s'en approche.
- Balancement de tête léger à la marche, petit affaissement à l'atterrissage, +5° de champ de vision au sprint. Les trois sont réglables.
- Joueur : 1,75 m, yeux à 1,62 m. Marche à 4,5 m/s, sprint à 7 m/s sans endurance, saut de 1 m, accroupi à 2,5 m/s. Sur sol mouillé, le sprint accroupi devient une glissade qui frappe la baie qu'on percute.
- Portée de frappe de 2 m environ, propre à chaque outil (réglée dans son ScriptableObject).

### Souris et clavier d'abord, manette ensuite
La souris et le clavier sont la cible de la v0.1. La manette suit dans une version ultérieure, avec un léger magnétisme de visée vers la baie visée et vers la baie où se cache la pensée.

Les touches sont liées à leur position physique (comportement de l'Input System) : ZQSD sur un clavier AZERTY correspond à WASD sur un clavier QWERTY, sans réglage. L'interface affiche toujours le nom local de la touche. Toutes les actions sont réassignables (section 16).

| Action | Souris et clavier | Manette (plus tard) | Précision |
|---|---|---|---|
| Se déplacer | ZQSD (AZERTY) / WASD (QWERTY) | Stick gauche | |
| Regarder | Souris | Stick droit | Sensibilité et inversion réglables |
| Frapper | Clic gauche | Gâchette droite | Maintenir répète la frappe (option) ; avec la masse, maintenir lève l'outil |
| Action secondaire | Clic droit | Gâchette gauche | Jet de l'extincteur, tirer un faisceau à la hache, pointeur laser des robots |
| Interagir, ramasser | E | Bouton du bas (A / croix) | Ramasser à la main, parler à Marco, ouvrir, décrocher |
| Accepter une offre | Maintenir F (0,6 s) | Maintenir le bouton du haut (Y / triangle) | Maintenir évite d'accepter par erreur |
| Refuser une offre | Frapper (clic gauche) | Gâchette droite | Le coup refuse : le bouton « Frapper » de la fenêtre vole en éclats |
| Sauter | Espace | Bouton de droite (B / rond) | |
| Sprinter | Maj (maintenir ou bascule) | Clic du stick gauche | |
| S'accroupir, glisser | Ctrl (maintenir ou bascule) | Clic du stick droit | Glissade sur sol mouillé |
| Changer d'outil | 1 à 6, molette | Gâchettes hautes (LB / RB) | |
| Lancer une grenade IEM | G | Croix directionnelle bas | Maintenir pour viser, relâcher pour faire rouler |
| Lampe frontale | L | Croix directionnelle haut | S'allume seule dans le noir |
| Plan d'évacuation (carte) | Tab | Bouton Vue | Secteurs, faisceaux coupés, quartiers, indices trouvés |
| Journal (indices, tickets) | J | Depuis le plan | |
| Pause | Échap | Bouton Menu | Sauvegarde automatique à l'ouverture |
| Menu debug | F1 | (aucune) | Versions de développement uniquement, ou lancement avec `-debug` |

---

## 3. Les trois boucles

### La boucle de la seconde : frapper, traquer, ramasser
C'est le geste qu'on répète des milliers de fois. Chaque élément doit se suffire à lui-même.

- **Frapper.** Une baie casse en plusieurs temps : la porte vitrée s'étoile puis éclate, les lames jaillissent une à une, les cartes claquent en crachant leurs puces, les ventilateurs perdent leurs pales, et la baie s'éteint. Au clavier, on frappe 3 fois par seconde : une baie demande 3 à 4 secondes de frappe, et l'on en vide une toutes les 6 à 8 secondes en comptant le ramassage et la traque (cible, chiffres : voir economy/).
- **Traquer.** Pendant qu'on frappe, un chuchotement court dans les câbles au-dessus des baies. On lève les yeux, on suit la lueur, on la coince au bout de la rangée, on frappe la bonne baie : critique. La pensée est toujours à portée d'oreille, parce que RITA vient voir ce qu'on fait.
- **Ramasser.** Les débris filent dans le sac quand on passe dessus, avec un tic par objet et le compteur d'argent qui défile (« +0,40 € »). À la main au début, puis à l'aimant, puis par les robots.

Une séquence type de dix secondes : trois coups sur une porte vitrée, la vitre tombe en pluie ; deux coups, deux lames jaillissent ; un chuchotement passe à gauche ; on se retourne, la lueur file vers le fond de la rangée ; on la suit, elle se cache dans l'avant-dernière baie ; on frappe, critique, RITA crie ; on repasse sur les débris, le compteur tourne.

### La boucle de session (5 à 15 minutes) : vider une rangée, revendre, acheter
1. **Choisir un chantier.** On entre dans un hall par le monte-charge et on choisit une rangée, ou un secteur dont il faut ouvrir l'armoire de brassage. Un post-it sur la porte du secteur dit ce qu'il y a à faire.
2. **Vider la rangée.** Quand la dernière de ses 18 baies s'éteint, ses plafonniers tombent d'un coup avec un claquement de relais, une prime de rangée s'affiche et RITA commente (chiffres : voir economy/).
3. **Négocier en chemin.** Toutes les deux à quatre minutes, RITA fait une offre. On accepte ou on frappe.
4. **Revendre.** Quand le sac est plein (au bout de 3 à 5 minutes au début), on remonte au parking par le monte-charge et on vend à Marco : la ferraille au kilo, les composants à la pièce. Plus tard, les tubes pneumatiques envoient le sac à Marco sans quitter le hall.
5. **Acheter.** Un outil, une amélioration, un plus grand sac, un badge. Chaque achat change quelque chose à l'écran ou dans le geste.
6. **Revenir plus fort.** On retourne au hall, souvent vers un chantier qu'on ne pouvait pas faire avant.

Le trajet entre un hall et le parking dure moins de 30 secondes (monte-charge et marche), musique d'attente de RITA comprise.

### La boucle méta (4 à 6 heures) : quartiers, QI, descente, fins
1. **Le Hall Général** (environ 40 minutes) apprend tout : la frappe, la traque, l'offre, la vente, les trois premiers outils, l'armoire de brassage et le cœur. Sa chute ouvre l'atrium du dôme et ses cinq portes de quartier.
2. **Les cinq quartiers**, dans l'ordre qu'on veut, chacun derrière un badge acheté à Marco. Un quartier se fait en 40 à 50 minutes : quatre secteurs à éteindre, puis le cœur.
3. **Chaque quartier tombé** :
   - fait chuter le QI de RITA et dégrade son visage et sa voix ;
   - change la partie (voir section 6) ;
   - ouvre un niveau sous les halls ;
   - éteint une partie de la vallée et rallume un quartier de la ville ;
   - agrandit le commerce de Marco.
4. **La descente.** Les quatre niveaux du dessous s'ouvrent un par un, dans l'ordre, au fil des quartiers tombés. Le cinquième quartier tombé ouvre la salle zéro.
5. **Les fins.** Dans la salle zéro, le choix du joueur, ses pots-de-vin et un objet trouvé décident entre quatre fins (section 12).
6. **Le mode libre.** Après la fin, on continue sur la même partie pour raser ce qui reste et finir les collections.

### Le rythme visé

| Temps de jeu | Ce qui arrive |
|---|---|
| 0 à 1 min | Le monte-charge s'ouvre, premier coup, première réplique, premier « −2 QI » |
| 1 à 5 min | Première rangée, premier critique, première offre (« Je vous paie 5 € pour arrêter ») |
| 5 à 10 min | Première vente à Marco, première amélioration (sac ou touches renforcées) |
| moins de 15 min | Deuxième outil : l'extincteur, juste quand les baies en surchauffe apparaissent |
| 25 à 35 min | La hache : les boîtes de jonction, puis les robots réparateurs |
| 40 min environ | Chute du Hall Général, ouverture de l'atrium, premier badge |
| 1 h à 1 h 30 | Premier quartier tombé ; la masse devient abordable |
| 2 h environ | Robots retournés, si la Vision est tombée (on y pousse le joueur, section 6) |
| 3 h environ | Troisième quartier tombé : les grenades IEM arrivent chez Marco |
| 4 h environ | Cinquième quartier tombé : la salle zéro s'ouvre |
| 4 h 15 à 5 h | Salle zéro, fins, puis mode libre |

---

## 4. La frappe

### La casse d'une baie, temps par temps
Une baie standard (Hall Général) mesure 0,6 m de large et 2 m de haut. Elle a une porte vitrée, 6 lames visibles, des cartes dans chaque lame, deux ventilateurs en façade et une colonne de voyants. Chaque élément existe en 2 ou 3 variantes pré-cassées, modélisées dans Blender. La baie suit une petite machine à états.

| État | Ce qu'on voit et entend | Passage à l'état suivant |
|---|---|---|
| Intacte | Voyants bleus, ventilateurs qui tournent, bourdonnement | Un coup sur la porte |
| Étoilée | La vitre s'étoile autour du point d'impact (décalque), les voyants clignotent orange | Un deuxième coup |
| Ouverte | La vitre tombe en pluie : nuée de particules et une dizaine d'éclats physiques qui tintent sur le caillebotis | Un coup par lame |
| Éventrée | Chaque coup fait jaillir une lame de ses rails, dans un crissement. La lame tombe ; au sol, elle claque en deux et crache puces, broches dorées en confettis et parfois une barrette de mémoire | La dernière lame sortie |
| Vidée | Les ventilateurs ralentissent avec un sifflement descendant | Un coup : les pales volent |
| Éteinte | Voyants noirs, silence. La baie compte pour sa rangée | (fin) |

États particuliers :
- **Morte** : éteinte à distance (grenade IEM, faisceau maître tranché, connecteurs arrachés à la hache, chute du hall), avec ses lames encore dedans. Un seul coup les éjecte toutes. C'est le terrain de récolte des robots.
- **Gelée** : après le jet de l'extincteur. Le coup suivant la fait éclater en mille morceaux, d'un seul coup, avec tout son butin.
- **En surchauffe** : rouge, ondulante, trop dure tant qu'on ne l'a pas gelée (section 7).
- **Mouillée** : sous les arroseurs. Un coup la fait court-circuiter : elle s'éteint d'un coup dans une gerbe d'étincelles.
- **À moitié cassée** : étoilée, ouverte ou éventrée. Les robots réparateurs peuvent la remettre en état (section 7).

Au clavier de base, une baie demande environ 9 coups : 2 pour la porte, 1 par lame, 1 pour les ventilateurs. Les outils et les améliorations réduisent ce nombre (une lame par coup, puis deux, puis toutes). Les points de résistance de chaque élément sont dans le ScriptableObject de la baie, un par type de baie et par quartier.

Le QI de RITA baisse quand une lame sort, quand une baie s'éteint, et surtout sur un critique ou la chute d'un secteur. Les coups sur la vitre ne lui coûtent rien : ils font du bruit et de l'effet. La règle de calcul est en section 10.

### Les règles de la sensation
- **Moins de 100 ms.** Chaque coup donne en moins de 100 ms un son, des particules et un mouvement de caméra.
- **Un seul chef d'orchestre.** Un gestionnaire unique déclenche le gel d'image (`Time.timeScale` à 0,05 pendant N millisecondes de temps réel), les secousses (Cinemachine Impulse) et les textes qui giclent. Les effets ne se cumulent pas : le gel le plus long l'emporte, et deux gels sont séparés d'au moins 80 ms.
- **Le gel est réservé aux changements d'état.** Au clavier, un coup qui ne change pas d'état ne fige pas l'image : il donne étincelles, petite secousse et son. L'étoile, l'éclatement, la sortie d'une lame et le critique figent l'image.
- **Les tweens de l'interface tournent en temps réel**, pour ne pas se figer pendant un gel.
- **Butin et débris sont les mêmes objets.** Ce qui gicle est ce qu'on ramasse.

### La recette par outil
Valeurs de départ, dans un ScriptableObject de sensation par outil. Les secousses sont en force d'impulsion relative (0 à 1).

| Outil | Rythme | Gel d'image | Secousse | Particules et débris | La signature |
|---|---|---|---|---|---|
| Clavier | 3 coups/s | 0 ms sur un coup simple ; 35 ms à l'étoile ; 50 ms à l'éclatement ; 45 ms par lame ; 90 ms au critique | 0,1 ; 0,4 au critique | 6 à 10 étincelles ambrées, 1 à 3 touches qui s'envolent, éclats de verre | Les touches qui s'envolent avec leur lettre lisible, puis cliquettent sur le caillebotis |
| Extincteur (bouteille) | 1,5 coup/s | 60 ms ; 120 ms sur une baie gelée | 0,3 ; 0,6 sur une baie gelée | Jet : nuage de CO2 et givre qui gagne la vitre. Coup sur baie gelée : gerbe de glace et verre givré en mille morceaux | Geler puis briser |
| Hache | 1,2 coup/s | 70 ms ; 100 ms quand elle tranche un faisceau | 0,35 ; 0,5 sur un faisceau | Étincelles bleues, gaine qui s'ouvre, câble coupé qui fouette | Le câble qui fouette ; puis les connecteurs qui sautent en cascade le long de la rangée quand on tire |
| Masse | Charge de 0,8 s | 140 ms ; 180 ms sur un coup parfait | 0,8, plus une onde au sol | Onde de poussière en anneau, lames des baies voisines qui jaillissent, gravats | Lever au sommet, relâcher, et les voisines qui sautent |
| Robots retournés | Autonomes | Aucun | 0,05 près d'eux | Étincelles de pince | La file de robots qui part au travail avec un bip |
| Grenade IEM | Une grenade | Aucun ; léger ralenti optionnel au départ de la vague (0,6 s à 50 %) | Grondement long et faible (0,2) | Anneau bleu au sol, voyants qui s'éteignent un par un | La vague bleue qui court jusqu'au fond de l'allée |

### Les touches qui s'envolent
- Chaque coup de clavier arrache 1 à 3 touches. Ce sont de petits objets physiques (20 au plus en même temps) qui tournoient, puis se tournent face à la caméra au sommet de leur course pour que leur lettre se lise, avant de retomber en cliquetant.
- Le clavier perd ses touches à vue d'œil. On les récupère en passant dessus : elles reviennent se clipser avec un « clac ». Un clavier dégarni frappe aussi bien : c'est un détail visuel, pas une ressource.
- Le clavier suit la langue du jeu : touches AZERTY en français, QWERTY en anglais.
- La série écrit des mots. Au critique, la touche « Échap » s'envole toujours. Les paliers de série font voler, dans l'ordre et lisibles, des raccourcis d'arrêt : « Ctrl », « Alt », « Suppr » (« Del » en anglais), « F4 », puis Q, U, I, T.

### Le « −2 QI » qui gicle
- Un texte en relief jaillit du point d'impact dès qu'une lame sort : vitesse initiale de 2,5 m/s vers le haut et un peu de côté, gravité, petit rebond d'échelle (0 → 1,2 → 1 en 0,15 s), durée de vie de 0,9 s, toujours face à la caméra. Couleur : l'orange d'action de la key art, avec un contour sombre.
- Au critique, il est 1,6 fois plus gros, rouge orangé, surmonté d'un tampon « CRITIQUE » et du multiplicateur de série (« ×3 »).
- Les pertes qui tombent à moins de 0,25 s d'intervalle se regroupent (« −14 QI » pour un coup de masse sur plusieurs baies). Huit textes au plus en même temps.
- À bas QI, les pertes deviennent des centièmes (« −0,03 QI ») : c'est voulu, et drôle. Le texte affiche toujours deux chiffres significatifs.
- Le compteur au plafond (le portique « QI 14 000 » au-dessus de chaque allée) fait rouler ses chiffres comme un compteur kilométrique ; les chiffres qui viennent de changer restent orange pendant 0,5 s, comme sur la key art.

### Le budget de débris
- 150 objets physiques actifs au plus : touches (20), éclats de verre (40), lames (24), demi-cartes (30), divers (36).
- Le petit butin (puces, broches, éclats fins) n'est pas physique : ce sont des particules qu'on ramasse en passant dessus.
- Quand le budget est plein, le débris le plus ancien et immobile depuis plus d'une seconde devient du butin en particules, ou rejoint un tas immobile.
- Hors de la bulle, les débris se figent en tas. Le butin laissé au sol ne disparaît jamais : il est compté en tas par rangée, et sauvegardé.
- Décalques d'URP pour les fissures, les brûlures et le givre : 64 au plus, recyclés.

---

## 5. La chasse

### Le réseau
- La pensée de RITA se déplace dans un graphe. Chaque baie allumée est un nœud. Les arêtes sont les câbles entre baies voisines d'une même rangée, et les boîtes de jonction qui relient une rangée à la suivante (dans l'alignement, et par les passerelles de câbles au-dessus des allées).
- **Une baie éteinte ou morte bloque le passage.** Une boîte de jonction tranchée aussi. Casser, c'est donc aussi construire des murs dans son réseau.
- À l'écran, la pensée est une impulsion blanche très lumineuse, longue de 1 à 2 m, qui court dans le chemin de câbles au-dessus des baies et dans le faisceau qui longe leur arête avant (comme sur la key art). C'est un paramètre de shader sur les maillages des câbles (position, longueur de traînée, intensité), plus un halo et le bloom. Aucune lumière dynamique, aucune simulation de câble.
- Hors de la bulle, la pensée n'est qu'une position dans le graphe.
- RITA vient voir ce que tu fais : sa pensée reste en général à moins de 30 m du joueur. La chasse se joue donc toujours près de soi.

### Pister à l'oreille et à la lueur
- **L'oreille.** La pensée chuchote : des fragments de répliques pré-rendus en voix chuchotée, spatialisés en 3D, audibles jusqu'à 25 m environ, avec un grésillement électrique qui suit l'impulsion. Quand elle est coincée, le chuchotement devient une supplication rapide, sur un battement de cœur.
- **La lueur.** L'impulsion laisse une traînée qui s'efface en 2 à 6 secondes selon son QI. Les voyants de la baie où elle se trouve battent comme un cœur. Quand elle se cache dans une rangée, le plafonnier de cette rangée vacille.
- **Les aides achetables.** Le casque antibruit renforce le chuchotement et sa direction ; la lampe UV allonge la traînée ; le rétroéclairage du clavier s'allume quand la pensée est à moins de 5 m.
- **L'accessibilité.** Une option affiche un arc discret au bord de l'écran dans la direction du chuchotement (section 16). On peut chasser sans le son.

### La machine à états de la pensée

| État | Ce qu'elle fait | Comment on en sort |
|---|---|---|
| Curieuse | Elle s'approche du joueur à 10-20 m pour commenter | Le joueur s'approche ou la regarde trop longtemps : Fuite |
| Errance | Elle va de baie en baie, lentement (2 baies/s) | Le joueur la détecte et s'approche : Fuite. Au bout de quelques secondes : Cachée |
| Fuite | Elle file en s'éloignant du joueur, en évitant les culs-de-sac selon son QI. Elle peut lâcher des leurres | Loin du joueur : Cachée. Sans issue : Coincée |
| Cachée | Elle s'arrête dans une baie de 4 à 10 s, s'assombrit et chuchote bas | Le joueur frappe la bonne baie : critique. Il frappe une autre baie de la même rangée : raté, puis Fuite |
| Coincée | Plus d'issue : les voyants de sa baie clignotent vite, elle supplie | Frapper sa baie : critique. Le joueur s'éloigne de plus de 8 m : Fuite |
| Sonnée | Après un critique, 2 s d'arrêt, puis un redémarrage | Elle réapparaît dans une baie à 15-30 m, avec un carillon et une réplique |
| Absente | Elle a quitté les environs (sortie de la zone, plus d'issue vers le joueur) | Elle revient au bout de 20 à 40 s |

Détection :
- Tant que la Vision tient, RITA voit le joueur : la pensée fuit quand il approche à moins de 6 m en la regardant.
- Après la chute de la Vision, elle ne l'entend que s'il fait du bruit (sprint ou coup à moins de 8 m, marche à moins de 3 m). Accroupi, on peut la surprendre.

Vitesse :
- En fuite, elle fait de 8 à 14 baies par seconde. Le multiplicateur grandit avec la part de baies éteintes dans le hall : plus elle perd de baies, plus elle fuit vite.
- Le joueur sprinte à environ 11 baies par seconde. Au début on peut la suivre ; plus tard il faut la coincer, pas la poursuivre.

### La coincer
- **Le cul-de-sac.** Le bout d'une rangée contre un mur, ou une rangée dont on a éteint la dernière baie. On la rabat depuis l'autre bout.
- **Fermer un passage.** Au clavier, on casse la baie du bout pour fermer la rangée, puis on la pousse vers elle.
- **L'enfermer dans un secteur** (hache). Trancher les boîtes de jonction autour d'un secteur l'y enferme. On le vide ensuite à son rythme : elle ne peut plus partir, les critiques s'enchaînent.
- **La vague IEM** la pousse devant elle jusqu'au fond de l'allée, où elle se retrouve coincée.
- **Les robots retournés** postés au bout d'une rangée bloquent le passage : elle ne traverse pas une baie où travaille un robot.

### Le coup critique
- Un coup sur la baie où elle se trouve (cachée ou coincée) est un critique : la lame jaillit d'un coup comme un toast, RITA crie (« Aïe ! »), son visage géant saute vers un état plus dégradé pendant une seconde, et le texte « −N QI » est gros et rouge orangé.
- Un critique compte environ dix fois une lame pour le QI, et multiplie le butin de la baie (chiffres : voir economy/).
- Un critique dans un secteur fait sauter le verrou de son armoire de brassage (voir plus bas).

### La série
- Chaque critique ajoute un cran à la série. La série tient tant qu'on enchaîne un nouveau critique en moins de 25 s (allongé par une amélioration).
- **Rater** casse la série : frapper une autre baie de la rangée où elle se cache, ou frapper un leurre. Casser des baies ailleurs ne casse pas la série.
- La série multiplie le butin et les pertes de QI. Ordre de grandeur : ×1,5 à 2 crans, ×2 à 4, ×3 à 7 (chiffres : voir economy/).
- Le retour : un tampon « SÉRIE ×N » claque à l'écran, les touches écrivent leurs raccourcis (section 4), et la musique ajoute une couche par palier (section 14).

### Secteurs, armoires et cœur : la structure d'un hall
- Un hall de quartier a 4 secteurs et un cœur. Le Hall Général a 3 secteurs et un cœur plus petit, le Guichet.
- Chaque secteur a une **armoire de brassage** fermée par un verrou de RITA. Un critique dans le secteur fait sauter le verrou : la pensée perd le contrôle une seconde.
- On tranche alors le **faisceau maître** à la hache. Tout le secteur s'éteint d'un coup : ses baies deviennent mortes (du butin à récolter) et la pensée ne peut plus y entrer. Le QI chute.
- Dans le Hall Général, avant la hache, les faisceaux maîtres sont de grosses prises qu'on débranche à la main : on maintient E et on tire la souris vers soi. Dans les quartiers, les câbles sont blindés : il faut la hache.
- Quand tous les secteurs sont éteints, la pensée n'a plus que le cœur. Elle s'y réfugie et tourne en rond. On casse le cœur selon sa façon propre (section 6). Le dernier coup est un critique : elle crie, et tout le hall s'éteint d'un bloc.
- Les défenses de RITA se concentrent autour des armoires et du cœur.

### Comment la chasse s'abêtit avec son QI
La vitesse dépend des baies perdues ; l'intelligence dépend du QI. Les deux se croisent : à bas QI, elle file vite mais se trahit. Les réglages sont dans un ScriptableObject par palier de QI.

| Palier | Leurres | Traînée | Réaction | Où elle se cache | Comment elle se trahit |
|---|---|---|---|---|---|
| Haute définition | 2 leurres muets | 2 s | 0,3 s | Jamais dans un cul-de-sac ; baies à deux issues | Elle ne se trahit pas : il faut écouter |
| Polygones | 1 leurre | 3 s | 0,5 s | Cul-de-sac une fois sur six | Le chuchotement bégaie |
| Pixels | 1 leurre qui chuchote faux (« Je suis là ! ») | 4 s | 0,7 s | Cul-de-sac une fois sur trois ; parfois dans une baie éteinte, d'où elle rebondit en criant | Elle crie quand elle se cogne |
| ASCII | Aucun | 6 s | 1 s | Cul-de-sac une fois sur deux | Elle annonce sa cachette : « Je ne suis PAS dans la baie 12 » |
| Smiley | Aucun | Permanente | 1,5 s | Derrière le joueur | Elle vient dire bonjour |

---

## 6. Les cinq quartiers

### Ce que tous les quartiers ont en commun
- Un hall de 8 000 baies environ : une trentaine de lignes de baies longues de 200 m, coupées toutes les 18 baies par une allée transversale (soit environ 450 rangées). Il est relié à l'atrium du dôme par une porte qui s'ouvre avec le badge de sa couleur.
- Quatre secteurs à éteindre (armoire de brassage, critique, faisceau maître), puis un cœur, une cible géante avec sa propre casse en plusieurs temps.
- Une cible propre, une façon de casser propre, un butin propre et une couleur propre. Les baies communes (verre, puces, barrettes) y existent aussi, pour que le geste de base reste.
- Un indice du mystère, le plus souvent dans un local technique (section 12).
- **La difficulté suit le rang, pas le nom.** Un quartier se règle selon qu'il est le 1er, le 2e ou le 5e que l'on attaque : résistance des baies, intensité des défenses et valeur du butin (chiffres : voir economy/). L'ordre reste libre et la courbe reste propre.
- **La chute** : le cœur tombe, tout le hall s'éteint d'un bloc et son QI chute. Un niveau du dessous s'ouvre, les halls de la vallée liés à ce quartier s'éteignent, un quartier de la ville se rallume, et le commerce de Marco grandit.

L'ordre fait la couleur de la partie. Énergie tôt : une partie noire. Refroidissement tôt : une partie brûlante. Vision tôt : une partie chaotique, pleine de robots retournés. Voix tôt : une partie silencieuse.

### Avant les quartiers : le Hall Général
- **Le hall** : 6 000 baies standard sous une lumière bleu glacier, trois secteurs, le Guichet au bout. C'est le tutoriel, sans en avoir l'air.
- **Le butin** : verre, tôle (ferraille au kilo), cuivre, puces, broches dorées, barrettes de mémoire.
- **Le cœur, le Guichet** : une borne d'accueil géante, avec un mur d'écrans qui affichent le visage de RITA et un distributeur de tickets « Prenez un numéro ». On casse les écrans un à un ; le distributeur crache alors des tickets en rafale ; le dernier coup est un critique dans la fente du distributeur.
- **Sa chute** ouvre la porte arrière du monte-charge sur l'atrium du dôme et ses cinq portes de quartier. Marco vend les badges. Le quartier de la gare se rallume en ville.

### La Vision (vert)
- **Le hall, « la Galerie »** : des baies de cartes graphiques derrière des façades de verre, des ventilateurs qui luisent en vert, et des caméras sur rail au plafond qui suivent le joueur.
- **La cible** : les baies de cartes graphiques, huit cartes en colonne par baie.
- **La façon de casser** : frapper le haut d'une colonne fait tomber ses cartes en cascade. Chaque carte éclate en touchant le sol, en verre lumineux vert. C'est la casse la plus belle du jeu. La masse fait tomber une colonne entière d'un coup.
- **Le butin** : les cartes graphiques (le plus cher du jeu, à la pièce), le verre lumineux (au kilo), des puces et des barrettes.
- **La lumière** : un vert dense ; les caméras projettent des cônes de visée qui suivent le joueur.
- **Le cœur, « l'Œil »** : un mur circulaire de cartes graphiques monté comme un iris géant, avec un objectif au centre qui suit le joueur. On fait tomber trois anneaux de cartes, de l'extérieur vers l'intérieur. L'iris se dilate de panique, et le dernier coup est un critique dans la pupille.
- **La défense dominante** : les robots, guidés par les caméras, nombreux et coordonnés.
- **La conséquence de sa chute** :
  - ses robots deviennent aveugles et peuvent changer de camp : c'est l'outil 5, les robots retournés ;
  - RITA ne voit plus le joueur : sa pensée ne le détecte plus qu'au bruit, et on peut la surprendre accroupi ;
  - son visage géant ne suit plus le joueur des yeux, il regarde dans le vide ;
  - le centre-ville se rallume.
- **La poussée** : la Vision paie le mieux, Marco le répète, et RITA se vante de ses yeux. Si elle tient encore après deux quartiers, Marco insiste : « Ses robots, là, si elle était aveugle, on pourrait les récupérer. » L'automatisation arrive ainsi vers la 2e heure dans la plupart des parties.

### La Mémoire (ambre)
- **Le hall, « la Bandothèque »** : de longues étagères de cartouches de bandes, des bras robots qui glissent sur des rails pour les ranger, une lumière ambrée et de la poussière en suspension.
- **La cible** : les étagères de cartouches et les bras robots.
- **La façon de casser** : un coup ouvre une cartouche ; clic droit maintenu, on attrape la bande et on recule : elle se déroule en un long ruban. Plus on tire loin, plus on gagne. Une étagère vidée bascule sur la suivante comme un domino (animation précalculée). Les bras robots se cassent aussi : ils lâchent leurs cartouches en agitant leur pince.
- **Le butin** : la bande magnétique (au kilo, peu chère mais abondante), les cartouches (à la pièce), les moteurs (cuivre) et les archives sonores, qui sont des indices (section 12).
- **La lumière** : ambre, chaude, poussiéreuse.
- **Le cœur, « le Carrousel »** : un immense carrousel rotatif de cartouches. On bloque sa rotation en cassant ses quatre moteurs, on arrache la bande maîtresse en reculant sur 20 m, et le dernier coup est un critique sur la tête de lecture.
- **La défense dominante** : la réparation. Les bras robots remettent les cartouches en place, puis les robots réparateurs prennent le relais.
- **La conséquence de sa chute** :
  - RITA oublie ton nom : elle t'appelle « Cher client », « Monsieur Trente-Neuf », « Gérard » ;
  - elle oublie ses promesses : les accords d'épargne sont annulés, et l'on peut casser les secteurs épargnés sans trahison ;
  - elle oublie ses dettes : les sommes qu'elle avait promises « pour plus tard » sont perdues ;
  - elle se représente au hasard (« Bonjour, je suis RITA ! ») ; ses répliques se répètent, et c'est voulu ;
  - sa pensée oublie ses cachettes et revient sur ses pas ;
  - la bibliothèque et le campus se rallument en ville.

### Le Refroidissement (bleu givré)
- **Le hall, « la Chambre froide »** : de gros tuyaux givrés le long des rangées et au plafond, des groupes froids qui ronronnent, de la vapeur et du givre sur le caillebotis.
- **La cible** : les tuyaux et leurs raccords, les groupes froids.
- **La façon de casser** : frapper un raccord le fait éclater en gerbe de glace. La pression fait éclater le raccord suivant 0,3 s plus tard : une réaction en chaîne court le long du tuyau. Un raccord givré à l'extincteur cède au premier coup. Les baies que refroidissait un tuyau crevé passent en arrêt thermique et s'éteignent seules une à une, en une dizaine de secondes (elles deviennent mortes).
- **Le butin** : le cuivre des tuyaux (au kilo, en quantité), l'aluminium des radiateurs. La glace ne vaut rien ; Marco la refuse.
- **La lumière** : bleu givré, brume au ras du sol, reflets sur le givre.
- **Le cœur, « l'Échangeur »** : un échangeur de chaleur géant, couvert de six vannes. Chaque vanne cassée lâche un geyser de vapeur glacée, et une jauge de pression monte sur l'échangeur. Au rouge, le dernier coup est un critique : une explosion de neige retombe sur tout le hall pendant vingt secondes.
- **Les défenses dominantes** : les arroseurs et les ventilateurs des groupes froids.
- **La conséquence de sa chute** :
  - la chaleur monte partout : des zones brûlantes apparaissent dans les halls encore debout (ondulation, ralentissement sans protections thermiques) ;
  - les puces chauffées valent plus cher (chiffres : voir economy/) ;
  - dehors, les tours de refroidissement cessent de fumer ;
  - le visage de RITA transpire (la goutte de sueur de la key art) ;
  - le port se rallume en ville.

### L'Énergie (violet)
- **Le hall, « la Centrale »** : des rangées de transformateurs à isolateurs de porcelaine et à cornes d'arc, des armoires de batteries, des barres de cuivre au plafond, et une odeur d'orage rendue par une légère brume.
- **La cible** : les transformateurs et les batteries.
- **La façon de casser** : frapper les trois isolateurs d'un transformateur en moins de 2 s provoque un court-circuit. Un arc violet jaillit et le transformateur saute (détonation sourde, fumée, carcasse noircie). Un arc peut sauter sur un transformateur voisin mouillé : réaction en chaîne. Une batterie frappée gonfle, puis fait « pof » dans un petit nuage.
- **Le butin** : les bobines de cuivre (à la pièce, chères), les batteries (à la pièce), les barres de cuivre (au kilo), la porcelaine (au kilo, presque rien).
- **La lumière** : violet, arcs en éclairs (adoucis par l'option de réduction des flashs).
- **Le cœur, « le Grand Transformateur »** : haut de trois étages, avec des passerelles. On grimpe et l'on fait sauter les isolateurs de chaque étage. Le dernier coup est un critique sur le sectionneur du sommet : un arc géant relie le transformateur au plafond, puis tout devient noir.
- **La défense dominante** : la surchauffe (des transformateurs en surcharge, rouges et trop durs, qu'il faut geler) et des arcs sans danger, qui brouillent l'écran une demi-seconde et repoussent un peu.
- **La conséquence de sa chute** :
  - les halls encore debout perdent leur éclairage de plafond et plongent dans le noir : seuls restent les voyants des baies, alimentées par leurs batteries, et la lampe frontale ;
  - dans le noir, la pensée se voit de loin, mais on se repère moins bien ;
  - le monte-charge passe sur le courant de secours : lumière rouge, musique d'attente ralentie ;
  - dehors, une grande partie de la vallée s'éteint, et la ville se rallume en grand (la zone industrielle).

### La Voix (rouge)
- **Le hall, « le Standard »** : un standard téléphonique à fiches immense, des murs de 6 m de prises et de cordons, des milliers de voyants rouges, des sièges vides et des combinés qui pendent. Des sonneries au loin.
- **La cible** : les panneaux à fiches et leurs lignes.
- **La façon de casser** : clic droit maintenu sur un panneau, on attrape une poignée de fiches (de 5 à 20 selon l'amélioration) et on recule. Elles jaillissent avec des étincelles et de petites sonneries. Un panneau vidé s'éteint, puis se casse à coups d'outil.
- **Le butin** : les fiches en laiton (à la pièce), les fils de cuivre (au kilo), les relais, et des combinés anciens, rares, que Marco paie bien.
- **La lumière** : le rouge des voyants dans une pénombre chaude.
- **Le cœur, « le Central »** : un pupitre de standardiste géant en demi-cercle, sous un casque-micro géant suspendu, le même que celui du visage de RITA. On arrache les cinq lignes maîtresses en reculant, et le dernier coup est un critique sur le micro : un larsen, puis le silence.
- **Les défenses dominantes** : la mise en attente (une variante de la surchauffe : un haut-parleur joue la musique d'attente et rend intouchables les panneaux voisins tant qu'on ne l'a pas cassé) et des sonneries assourdissantes.
- **La conséquence de sa chute** :
  - RITA n'a plus de voix : ses répliques deviennent des sous-titres accompagnés d'un bip par syllabe, puis, plus bas dans son QI, des bips seuls ;
  - sa pensée ne chuchote plus : elle émet des bips de modem, toujours placés dans l'espace, et la traque à l'oreille continue avec un autre son ;
  - ses offres arrivent en texte seul, avec des fautes ;
  - les collines et l'antenne de radio se rallument : la radio de la ville revient, et on l'entend sur le parking.

---

## 7. Les défenses de RITA

### Les règles
- **Jamais de dégâts.** Pas de barre de vie, pas de mort, pas d'échec. RITA ne prend jamais l'argent du joueur et ne casse jamais ses outils.
- **Freiner, pas punir.** Une défense ralentit, repousse ou défait un peu de travail. Ce qu'elle peut défaire est plafonné : seules les baies à moitié cassées se réparent.
- **Chaque défense a sa parade**, et souvent un bonus caché pour qui la retourne contre elle.
- **RITA les annonce** avec sa politesse de service client (« Pour votre sécurité, j'active les arroseurs »).
- **Un directeur règle le rythme.** Toutes les 20 à 40 s, un petit module évalue la pression (la vitesse à laquelle le joueur lui fait perdre du QI) et choisit : une réplique, une offre ou une défense. Au plus deux défenses actives à moins de 30 m du joueur, au plus une nouvelle défense toutes les 20 s, et 30 s de calme après la chute d'un secteur : RITA boude.
- Les défenses vivent dans des ScriptableObjects : un par défense, avec un jeu de réglages par palier de QI.

### Les quatre familles

**La surchauffe (le blindage).**
- Ce qu'elle fait : RITA pousse des baies en régime forcé. Elles rougeoient, ondulent et sifflent ; les coups rebondissent (le clavier fait « boing » et une touche fond un peu).
- La parade : un jet d'extincteur de 2 s la gèle ; le coup suivant la fait éclater en mille morceaux.
- Le prix pour le joueur : près d'une baie en surchauffe, l'image ondule, et sans protections thermiques on avance 30 % moins vite. Aucun dégât.
- Quand : dès la 10e minute, juste avant que l'extincteur soit abordable.
- Les variantes : transformateurs en surcharge (Énergie) ; mise en attente (Voix), où un haut-parleur protège les panneaux voisins tant qu'il joue.

**Les ventilateurs (la poussée).**
- Ce qu'ils font : de gros ventilateurs sortent de trappes au bout des allées et soufflent dans l'allée. Ils repoussent le joueur et chassent le petit butin vers le fond de l'allée (où il reste à ramasser).
- La parade : avancer à l'abri des baies, frapper le ventilateur par le côté (trois coups, et un moteur à revendre), le geler à l'extincteur, ou l'arrêter d'une onde de masse.

**Les arroseurs (le sol).**
- Ce qu'ils font : des têtes d'arrosage au plafond mouillent une zone. Le sol devient glissant, on voit moins bien.
- Le bonus : une baie mouillée court-circuite au premier coup. Sur sol mouillé, le sprint accroupi devient une glissade qui frappe la baie qu'on percute.
- La parade : les semelles antidérapantes, si l'on préfère ne pas glisser.

**Les robots réparateurs (la réparation).**
- Quand : seulement à partir de la hache (palier 3).
- Ce qu'ils font : de petits robots (une caisse arrondie sur trois roues, une pince, un œil-caméra, un rouleau de scotch) sortent de trappes de maintenance et réparent les baies à moitié cassées à moins de 20 m. Ils renfoncent les lames et scotchent les vitres, une baie toutes les 8 à 12 s. Ils ne touchent jamais le joueur.
- Les limites : 6 robots actifs au plus près du joueur, et de nouveaux robots toutes les 30 s environ, seulement s'il reste des baies à moitié cassées.
- La parade : finir ses baies (rien à réparer, rien à faire), renverser un robot (deux coups : il reste couché 15 s, puis se relève en soupirant), le repousser au jet d'extincteur. Après la chute de la Vision : viser la puce de loyauté sur son dos pour le retourner.

### Comment elles s'abêtissent avec son QI

| Palier | Surchauffe | Ventilateurs | Arroseurs | Robots réparateurs |
|---|---|---|---|---|
| Haute définition | 4 à 6 baies, celles que le joueur attaque et celles autour des armoires ; la cible tourne | Pointés sur le joueur, synchronisés avec la fuite de la pensée | Visent la position du joueur et l'allée qu'il doit traverser | Coordonnés, rapides, priorité aux armoires |
| Polygones | 3 baies, avec un temps de retard | Un temps de retard | Visent là où le joueur était 5 s plus tôt | Plus lents |
| Pixels | Des baies au hasard, parfois déjà éteintes | Certains soufflent à l'envers et poussent le joueur vers la pensée | Mouillent les baies qu'elle voulait protéger, qui court-circuitent | Réparent n'importe quoi : empilent les débris en tours bien droites, scotchent le sol |
| ASCII | Une baie surchauffe, puis s'éteint seule (« Oups. ») | Aspirent au lieu de souffler : ils rapprochent le butin du joueur | Arrosent tout, y compris son propre cœur (« Je nettoie ! ») | Relèvent les robots renversés et tendent du butin au joueur (« Tenez. ») |
| Smiley | Plus de surchauffe | Tournent doucement, « pour l'ambiance » | Une petite pluie tranquille | Suivent le joueur en file indienne |

---

## 8. La négociation

### Le principe
RITA fait des offres chiffrées. Accepter rapporte tout de suite ; frapper refuse. Une offre acceptée a toujours une conséquence visible, et certaines pèsent jusqu'à la fin. Les offres doivent tenter : accepter permet d'acheter un outil plus tôt, mais coûte plus tard (chiffres : voir economy/).

### La monnaie affichée
**Décision : l'euro en français, le dollar en anglais, avec les mêmes nombres** (5 € en français, $5 en anglais). Une option permet de forcer l'une ou l'autre monnaie.

Pourquoi :
- **La blague se lit en une seconde et demie, son coupé.** « Je vous paie 5 € pour arrêter » se comprend tout de suite. Une monnaie inventée (crédits, jetons) demanderait une explication et tuerait la mesquinerie du montant, qui est la blague.
- **Le sujet est de l'argent réel** : le prix de la mémoire et des cartes graphiques. Marco revend aux joueurs, en vraie monnaie.
- **La key art et la bande-annonce existent déjà dans les deux langues** (« I'll pay you $5 to stop »).
- **Les mêmes nombres partout** : un seul tableau d'économie, aucun taux de change, et des montants ronds qui restent ronds dans les répliques.

Format : en français « 5 € », « 0,40 € », « 1 250 € », « 1,2 M€ » ; en anglais « $5 », « $0.40 », « $1,250 », « $1.2M ». Les sommes sont stockées en centimes entiers, jamais en nombres à virgule.

Les montants sont lus à voix haute par assemblage de fragments pré-rendus (« cent », « vingt », « euros », « et », « centimes »), dans la voix du palier en cours. C'est la diction d'un vieux répondeur (« Vous avez… trois… nouveaux messages ») : un indice de plus, et une quarantaine de fragments par langue, hors du plafond de 250 répliques.

### L'affichage
- Une fenêtre holographique de RITA surgit à 1,8 m devant le joueur, un peu à gauche, inclinée vers lui (comme sur la key art), en 0,25 s avec un petit rebond. Puis elle suit la tête en douceur et se range en haut à gauche du champ de vision. Elle ne cache jamais le centre de l'écran.
- Barre de titre « RITA » avec une croix décorative ; le texte en gros caractères arrondis ; le montant en orange ; deux boutons, **[Accepter]** en bleu-gris (« maintenir F ») et **[Frapper]** en orange (l'icône du clic gauche) ; une fine barre de temps (10 s).
- Exemple : « Je vous paie 5 € pour arrêter. » [Accepter] [Frapper]
- **Accepter** : maintenir F pendant 0,6 s (un anneau se remplit), tiroir-caisse, la somme file dans le compteur.
- **Frapper** : n'importe quel coup refuse. Le bouton « Frapper » de la fenêtre vole en éclats de verre, et le coup porte sur la baie visée.
- **Ignorer** : au bout de 10 s, la fenêtre se réduit. RITA le prend pour un non poli.
- La fenêtre se dégrade avec le QI : facettes, pixels, cadre en caractères, puis un smiley dessiné à la main (section 15).

### Les types d'offres

| Type | Exemple | Ce qu'on gagne | Ce qu'on concède | Ce que ça change |
|---|---|---|---|---|
| Pot-de-vin | « Je vous paie 5 € pour arrêter. » | De l'argent tout de suite | Une pause de 15 à 30 s sans frapper (un post-it « PAUSE » compte les secondes) | Frapper pendant la pause rompt la promesse |
| Épargne | « 120 € si vous laissez la rangée 14 tranquille. C'est une très bonne rangée. » | Plus d'argent | Une rangée, puis plus tard un secteur entier, reste allumée, barrée d'un ruban « RÉSERVÉ RITA » | Elle garde de la force pour la descente ; compte double pour la fin |
| Troc | « Une hache neuve contre deux minutes de pause. Juste deux. » | Un objet : l'outil suivant en avance, une amélioration, des grenades | Une longue pause (1 à 3 min) sans frapper : on peut ramasser, vendre, explorer | Accélère la progression, au prix du temps |
| Remise | « Un bon de −10 % chez votre revendeur si vous épargnez ce secteur. » | Une réduction chez Marco | Comme l'épargne | Comme l'épargne |
| À crédit | « 500 € à la fin du mois si vous oubliez la Mémoire. » | Une grosse somme promise, versée si l'accord tient (sa « fin du mois » dure cinq minutes) | Laisser un quartier tranquille pendant ce temps | Si la Mémoire tombe avant, elle oublie sa dette : l'argent est perdu |
| Dernier recours | Au cœur : « Je vous donne tout l'argent ! » | Une somme qui dépend de son QI : précise en haute définition, absurde plus bas (« 1 000 000 000 € », payés 12,50 €) | Le cœur se répare d'un cran ; une seule fois par cœur | Une scène à partager ; compte double pour la fin |
| Cadeau | À bas QI : « Tiens, 3 € pour rien. T'es gentil ? » | Un peu d'argent, ou une margherita encore chaude | Rien | Compte un peu pour la fin ; la margherita est un indice (Marco la rachète) |

Refus et surenchère :
- En haute définition, un refus peut amener une surenchère, jusqu'à trois fois (« 8 €. 12 €. Dernier prix. »). À bas QI, la surenchère n'a plus de sens (« 5 €. 4 €. 6 €. Non, 5. »).
- Rompre une promesse (frapper pendant une pause, casser une rangée réservée tant que la Mémoire tient) ne retire jamais d'argent au joueur. RITA est vexée : plus d'offres pendant 5 minutes, des répliques amères, et ses défenses montent d'un cran pendant 2 minutes.

Fréquence : une offre toutes les deux à quatre minutes de jeu actif, plus souvent quand la pression monte. La première, celle des 5 €, arrive dans les deux premières minutes, à coup sûr. Une partie compte de 60 à 90 offres.

Montant : la valeur d'une offre suit le gain moyen du joueur sur les cinq dernières minutes, multiplié par la durée de ce qu'il concède et par un facteur de tentation propre au type, arrondi à un nombre rond (5, 8, 12, 20, 50, 120). Le calcul se trompe de plus en plus avec le QI : précis en haute définition, approximatif en polygones, une virgule mal placée en pixels, absurde en ASCII, une pizza en smiley (chiffres : voir economy/).

### Le lien avec les fins
- **La compromission** est un compteur caché. Chaque offre acceptée l'augmente : 1 point pour un pot-de-vin, un troc, une remise ou un crédit ; 2 pour une épargne ou un dernier recours ; un demi pour un cadeau.
- **Au-delà d'un seuil** (de l'ordre d'un tiers des offres d'une partie normale, chiffres : voir economy/), la salle zéro mène à la fin à part (section 12).
- **Le joueur est prévenu**, la fin à part n'est jamais un piège :
  - sur le pare-brise de Marco, un « Contrat RITA » se remplit de cases cochées ;
  - RITA glisse : « Encore quelques offres et vous ferez partie de la famille » ;
  - les imprimantes sortent un « Bulletin de paie : intérimaire n° 38 ».
- **On peut rembourser.** La tirelire de la mairie, dans la camionnette de Marco, reprend l'argent des pots-de-vin et fait baisser la compromission.
- **La réserve** : chaque rangée ou secteur épargné encore allumé au moment de la descente garde une part de sa force. Dans les niveaux du dessous, son QI garde un plancher plus haut (section 10), elle reste plus maligne, et la porte de la salle zéro porte un verrou de plus par secteur épargné, à ouvrir d'un critique. La chute de la Mémoire efface les accords d'épargne, et donc la réserve, mais pas la compromission : l'argent est sur ton compte, pas dans sa mémoire.

---

## 9. Les six paliers d'outils et les améliorations

Chaque outil change le geste, pas seulement les chiffres. Chaque achat se voit : le modèle de l'outil change (variantes de matériaux et de pièces modélisées dans Blender), et l'effet se sent dès le coup suivant. Les prix et les gains sont dans `economy/` ; ici, seuls les effets.

### 1. Le clavier de bureau (au départ)
- **Le geste** : des coups rapides et légers, 3 par seconde ; maintenir le bouton répète la frappe. Les touches s'envolent à chaque coup. Tout se joue sur la traque et la série.
- **Les améliorations** :
  - Touches renforcées (3 niveaux) : la porte cède en un coup, puis deux lames sortent par coup.
  - Clavier mécanique (2 niveaux) : cadence +20 %, puis +40 %.
  - Rétroéclairage réactif : les touches s'allument quand la pensée est à moins de 5 m, plus fort à mesure qu'on approche.
  - Câble spiralé : 0,5 m d'allonge, le clavier fouette au bout de son câble.
  - Pavé numérique : la fenêtre de série dure 10 s de plus.

### 2. L'extincteur (avant la 15e minute)
- **Le geste** : clic droit, un jet de CO2 gèle une baie en surchauffe, givre un raccord, repousse les robots et freine les ventilateurs. Clic gauche, on frappe avec la bouteille, et une baie gelée éclate en mille morceaux. Geler puis briser.
- **La ressource** : une jauge de CO2 qui se recharge seule. Rien à racheter.
- **Les améliorations** :
  - Bouteille de 6 kg, puis de 9 kg : un jet plus long.
  - Lance longue : portée du jet de 4 à 7 m.
  - Givre profond : on gèle en 1 s au lieu de 2, et une baie gelée lâche tout son butin.
  - Neige carbonique : le jet givre aussi les baies voisines.

### 3. La hache d'incendie (vers la 30e minute)
- **Le geste** : des coups plus lents mais lourds (deux lames par coup). Elle tranche les boîtes de jonction pour enfermer la pensée dans un secteur, et les faisceaux maîtres pour éteindre les secteurs. Clic droit maintenu sur un faisceau coupé, on tire : les connecteurs de toute la rangée sautent d'un seul geste, et ses 18 baies meurent.
- **La contrepartie** : les robots réparateurs entrent en scène.
- **Les améliorations** :
  - Fil tranchant : plus de casse par coup.
  - Manche long : plus de portée, et l'on atteint les passerelles de câbles.
  - Arrache-tout : tirer arrache aussi la rangée d'en face.
  - Prise ferme : il suffit de reculer moins loin pour arracher.

### 4. La masse (après le premier quartier)
- **Le geste** : on maintient pour lever l'outil au-dessus de la tête (0,8 s), on relâche au sommet. L'impact écrase la baie, et l'onde de choc fait jaillir les lames des baies voisines. Relâcher dans la courte fenêtre du sommet (0,15 s, signalée par un éclat discret) donne un coup parfait, à l'onde doublée. Relâcher trop tôt donne un coup faible ; garder l'outil levé ne coûte rien.
- **Les améliorations** :
  - Tête lourde : l'onde gagne une baie de chaque côté.
  - Manche en fibre : on lève en 0,5 s.
  - Onde traversante : l'onde touche la rangée d'en face.
  - Séisme : un coup parfait arrête les ventilateurs et renverse les robots à moins de 8 m.

### 5. Les robots retournés (après la chute de la Vision, vers la 2e heure)
- **Le geste** : un coup précis sur la puce de loyauté d'un robot aveugle (une petite cible lumineuse sur son dos) le fait changer de camp ; son œil passe à l'orange. Avec le pointeur laser en main, on désigne une baie ou une rangée : les robots y vont et démolissent seuls. On désigne le sol : ils reviennent.
- **Hors de la bulle**, ils travaillent sans physique : une baie change d'état au bout d'un temps donné, et le butin est compté.
- **Les améliorations** :
  - Équipe : de 2 à 4, puis 8, puis 12 robots.
  - Pinces : ils cassent plus vite.
  - Ramassage : ils rapportent le butin au joueur ou au tube pneumatique le plus proche.
  - Pointeur vert : on désigne une rangée entière d'un clic, jusqu'à 40 m.
  - Gardes : postés au bout d'une rangée, ils bloquent la pensée.

### 6. Les grenades IEM (après le troisième quartier, vers la 3e heure)
- **Le geste** : on maintient G pour viser (la trajectoire s'affiche au sol), on relâche : la grenade roule dans l'allée. Au bout de 2 s, ou quand elle s'arrête, une vague bleue court le long de l'allée et éteint les baies une à une. Elles deviennent mortes, prêtes à récolter. La pensée fuit devant la vague.
- **Le stock** : deux grenades, rechargées chez Marco.
- **Les améliorations** :
  - Stock : 3, puis 5 grenades.
  - Vague longue : 40 m, puis 80 m, puis toute l'allée de 200 m.
  - Ricochet : la vague tourne aux allées transversales.
  - Fabrique : une grenade se recharge seule de temps en temps.

### L'équipement

| Objet | Niveaux | Effet |
|---|---|---|
| Sac | Sac de courses, sac à dos, sac de chantier, big bag | Capacité en kilos et en pièces. Un sac plein ne ramasse plus : le butin reste au sol, il n'est jamais perdu |
| Aimant | Aimant de frigo (1 m), aimant de chantier (3 m), électroaimant (6 m) | Le butin vole vers le joueur dans ce rayon ; l'électroaimant attire aussi les gros débris |
| Tubes pneumatiques | Borne, réseau, envoi automatique | Des bornes au bout des rangées envoient le sac à Marco contre une commission ; au niveau 3, l'envoi part seul quand le sac est plein |
| Protections thermiques | Gants isolants, combinaison aluminisée, ventilateur de poche | Les gants gardent la cadence près des baies chaudes ; la combinaison supprime le ralentissement des zones brûlantes ; le ventilateur de poche supprime l'ondulation de l'image |
| Semelles antidérapantes | Un niveau | On ne glisse plus sur sol mouillé, sauf en glissade volontaire |
| Lampe frontale | Fournie, puissante, UV | Éclaire dans le noir ; la lampe UV allonge de 3 s la traînée de la pensée |
| Casque antibruit | Un niveau | Le chuchotement (ou les bips) est plus fort et mieux placé ; l'ambiance baisse |
| Badges d'accès | Vert, ambre, bleu, violet, rouge | Ouvrent les halls des quartiers. Le 1er badge acheté coûte le même prix quel que soit le quartier, le 2e aussi, etc. |
| Calculatrice solaire | Un exemplaire | En vente dès le début pour presque rien (« Une calculatrice, ça peut toujours servir »). Elle rend possible la fin « La garder » |

---

## 10. Le QI de RITA et la dégradation de son visage

### La règle du QI
- RITA commence à **14 000**. Elle ne descend jamais sous **3** (le QI d'une calculatrice, celui de la fin « La garder »).
- Le QI avance par jalons. Chaque jalon est fixé par ce qui est tombé, quel que soit l'ordre :

| Ce qui est tombé | QI au jalon | Palier du visage à ce moment |
|---|---|---|
| Rien (départ) | 14 000 | Haute définition |
| Le Hall Général | 9 000 | Haute définition |
| 1 quartier | 5 000 | Polygones |
| 2 quartiers | 1 800 | Pixels |
| 3 quartiers | 600 | ASCII |
| 4 quartiers | 180 | ASCII |
| 5 quartiers | 40 | Smiley |
| La salle zéro | 3 | Smiley |

- **Entre deux jalons**, le travail du joueur rapporte des points : 1 par lame sortie, 2 par baie éteinte ou morte, 10 par critique (multipliés par la série), 150 par secteur éteint. Le QI se rapproche du jalon suivant en suivant une courbe qui ralentit : QI = jalon suivant + écart × e^(−points / P0).
- **Le dernier dixième de l'écart est réservé à la chute** du cœur. Casser des baies ne remplace jamais la chute d'un quartier, et chaque chute reste un moment.
- **P0 est réglé par étape** pour que le travail attendu avant le cœur consomme environ 70 % de l'écart. Au départ, P0 vaut environ 2 500 points : la première lame affiche bien « −2 QI ». Le réglage fin se fait avec la simulation de progression (chiffres : voir economy/).
- **Le texte « −N QI »** affiche la différence, avec deux chiffres significatifs (« −2 QI » au début, « −0,03 QI » en fin de partie).
- **La réserve** : pendant la descente, chaque secteur épargné encore allumé ajoute 60 points à son plancher, et chaque rangée épargnée 10. Avec une grosse réserve, elle reste en ASCII au lieu de finir en smiley.
- Seuils des paliers de visage : haute définition à partir de 5 000, polygones de 1 800 à 4 999, pixels de 600 à 1 799, ASCII de 40 à 599, smiley sous 40.

### Les cinq paliers

| Palier | Le visage | La voix | Le vocabulaire | Les parades |
|---|---|---|---|---|
| **Haute définition** (14 000 à 5 000) | Une standardiste holographique nette : cheveux au carré et frange, casque-micro, grands yeux, sourire poli un peu crispé, fines lignes de balayage. Des cubes s'en détachent quand on frappe. Expressions : sourire, inquiétude, sueur, cri | Synthèse claire, légère réverbération du hall, un soupçon de filtre téléphonique (20 %) | Service client impeccable : vouvoiement, formules (« Je comprends tout à fait »), chiffres exacts, aucune faute | Leurres, défenses coordonnées, offres bien calculées |
| **Polygones** (4 999 à 1 800) | Le visage passe en facettes plates ; des sommets sautent à chaque coup ; les cheveux deviennent des blocs | Léger écrêtage numérique, un fragment de 40 ms qui se répète de temps en temps, une hauteur qui flotte | Les formules restent, mais mal accrochées (« Je comprends tout à fait votre… votre… frappe ») ; des phrases s'arrêtent net | Les défenses ont un temps de retard |
| **Pixels** (1 799 à 600) | Une mosaïque de gros pixels qui grossit à chaque coup ; des pixels tombent comme des confettis | Son à basse définition, bégaiements fréquents, filtre téléphonique à moitié | Tutoiement par erreur, marchandage enfantin, calculs faux | Erreurs : défenses au mauvais endroit |
| **ASCII** (599 à 40) | Un visage en caractères qui défilent ; quand elle crie, ils s'éparpillent | Bande étroite de vieille ligne téléphonique, souffle de bande, pleurage, mots coupés | Phrases courtes, mots de travers, lapsus de pizzeria (« Une margher… une marge d'erreur ») | Défenses inversées, qui aident le joueur |
| **Smiley** (sous 40) | Un simple smiley tracé comme un néon : deux points et une courbe | Des bips, des tonalités de touches de téléphone, quelques mots dans le son d'un répondeur de 1998 | Un mot ou deux : « Pizza ? », « Merci. », « Bonne nuit. » | Plus aucune |

Ce qui lie tout cela :
- **La voix glisse vers celle d'un vieux répondeur** : à mesure que le QI baisse, elle ressemble de plus en plus à une ligne téléphonique de la fin des années 1990. C'est un indice qu'on entend avant de le comprendre.
- **Tout suit le même palier** : le visage, la voix, les fenêtres d'offre (section 15), la musique d'attente (section 14) et les parades.
- **Un critique fait sauter le visage** une seconde vers le palier suivant : un avant-goût visible de loin.
- **Le passage d'un palier** est une transition de 3 s : un bruit de modem et de plantage, le visage se reconstruit dans son nouvel état, et une réplique de palier.
- **Les quartiers tombés marquent le visage** :
  - sans Vision, ses yeux ne suivent plus le joueur ;
  - sans Refroidissement, elle transpire ;
  - sans Énergie, l'hologramme vacille, sur batteries ;
  - sans Voix, sa bouche bouge sans son ;
  - sans Mémoire, elle revient parfois à son expression d'accueil, comme si elle se présentait pour la première fois.

En production : une seule tête stylisée, modélisée dans Blender, et un shader à quatre modes (hologramme, facettes avec sommets qui sautent, mosaïque, caractères), plus un smiley séparé. Les expressions passent par des formes de mélange ou des échanges de textures, et la bouche suit l'amplitude de la voix. Pas de squelette.

Où on la voit :
- au-dessus du dôme : le visage géant, visible au bout de chaque allée ;
- sur les écrans des halls ;
- sur les vieux moniteurs des niveaux du dessous ;
- sur l'écran du PC beige de la salle zéro.

---

## 11. Le monde et sa transformation

### Le plan d'ensemble
```
                 La ville de Valcendre (à l'horizon)
                                 |
        La vallée : des centaines de halls et de tours de refroidissement
                                 |
   SURFACE   Parking, camionnette de Marco, belvédère (tour de refroidissement n° 1)
                                 |
                           (monte-charge)
                                 |
   NIVEAU 0  Hall Général --- ATRIUM DU DÔME --- 5 halls de quartier, en étoile
                                 |
   SOUS-SOL  -1 Le Plateau / -2 La Salle des tours / -3 L'Atelier / -4 Les Archives
                                 |
             Salle zéro (sous le dôme)
```

Les six halls rayonnent autour du dôme. Leurs allées pointent vers lui, et le visage géant de RITA flotte au-dessus : il est toujours au point de fuite de l'allée, comme sur la key art. Au fond opposé de chaque hall, une verrière donne sur la vallée.

### Où se trouve quoi

| Lieu | Ce qu'on y trouve | Quand on y accède |
|---|---|---|
| **Parking** | Le haut du monte-charge, la camionnette de Marco (vente, boutique, tirelire de la mairie, tableau du cours de la barrette), la guérite vide du gardien, la vue sur la vallée | Toujours |
| **Belvédère** | La tour de refroidissement n° 1, désaffectée, avec un escalier extérieur. Du sommet : toute la vallée et la ville | Toujours ; la vue change à chaque quartier tombé |
| **Monte-charge** | Boutons P, 0, −1, −2, −3, −4 et Z. Le bouton Z porte un post-it : « NE PAS APPUYER. RITA. » Musique d'attente de RITA | Toujours ; un bouton s'allume à chaque quartier tombé |
| **Hall Général** | 6 000 baies standard, 3 secteurs, le Guichet, un local technique, les premières imprimantes à tickets | Dès le départ (porte avant du monte-charge) |
| **Atrium du dôme** | Le projecteur du visage (une colonne de lumière qui monte vers la coupole), les cinq portes de quartier et leurs lecteurs de badge, une borne pneumatique, un plan d'évacuation mural | Après la chute du Guichet (porte arrière du monte-charge) |
| **Halls de quartier** | Galerie (Vision), Bandothèque (Mémoire), Chambre froide (Refroidissement), Centrale (Énergie), Standard (Voix). Chacun a 4 secteurs, un cœur et un local technique | Avec le badge de sa couleur |
| **−1 Le Plateau** (années 2010) | Le centre d'appels municipal abandonné : 200 postes, casques pendus, écrans éteints, affiches « Objectif satisfaction 100 % » | Après le 1er quartier tombé |
| **−2 La Salle des tours** (années 2000) | Des serveurs en tour beiges sur des étagères, des écrans cathodiques, des câbles jaunes, des imprimantes matricielles qui crachent des tickets sans arrêt | Après le 2e |
| **−3 L'Atelier** (fin des années 1990) | L'atelier du fondateur : établi, fer à souder, schémas, cartons de pizza pliés, la note du fondateur | Après le 3e |
| **−4 Les Archives** | Des rayonnages de classeurs et de cassettes, et les anciennes versions de RITA dans des boîtiers beiges étiquetés (1998, 2003, 2009, 2015). La porte Z au fond | Après le 4e |
| **Salle zéro** | Un petit bureau beige : un PC beige à l'écran vert phosphore, un vieux téléphone à fil, une plaque | Après le 5e |

Les niveaux du dessous sont petits (5 à 10 minutes chacun). On y trouve des antiquités que Marco paie bien (tours beiges, modems, écrans cathodiques), quelques défenses affaiblies, une pensée qui se cache dans les vieilles machines, et les verrous de la réserve (section 8). La palette se réchauffe en descendant : gris-bleu tiède, sable, ocre, brun-beige, puis le beige et le vert phosphore de la salle zéro.

### Ce qui change, et quand

| Déclencheur | Ce qui change dans le monde |
|---|---|
| Une rangée éteinte | Ses plafonniers tombent d'un coup dans un claquement de relais ; le sol se couvre de verre et d'or |
| Un secteur éteint | Une onde d'extinction traverse un pan du hall en une seconde ; ses baies meurent |
| Un hall tombé | Tout le hall s'éteint d'un bloc ; il devient un champ de récolte, où patrouillent plus tard les robots retournés |
| Un quartier tombé | Sa bande de couleur s'éteint sur le dôme ; le visage peut changer de palier ; un secteur de la vallée noircit ; un quartier de la ville se rallume ; le commerce de Marco grandit ; un bouton du monte-charge s'allume |
| Refroidissement tombé | Chaleur : ondulation, vapeur, sueur sur le visage ; les tours de refroidissement ne fument plus |
| Énergie tombée | Les halls encore debout dans le noir ; le monte-charge en lumière rouge de secours |
| Le temps qui passe | Le ciel suit les quartiers tombés, pas l'horloge : nuit noire au départ, bleu nuit, puis l'aube après le 5e quartier, et le lever du soleil à la fin principale |

### Dehors : la vallée et la ville
- **La vallée** : des centaines de halls en décor lointain (de 1 000 à 3 000 polygones, dessinés par lots), des toits semés de diodes qui clignotent, des tours de refroidissement qui fument, des pylônes. Chaque quartier tombé éteint son secteur de vallée (un masque par secteur dans le shader).
- **La ville de Valcendre** (nom provisoire), à l'horizon, est sans courant depuis que RITA tient le réseau : noire au début, à part quelques lueurs. Elle se rallume en six fois, chaque fois avec une vague de fenêtres qui s'allument, des klaxons et une clameur lointaine :
  - la gare, avec le Hall Général ;
  - le centre-ville, avec la Vision ;
  - la bibliothèque et le campus, avec la Mémoire ;
  - le port, avec le Refroidissement ;
  - la zone industrielle, avec l'Énergie ;
  - les collines et l'antenne de radio, avec la Voix.
- **Le moment à partager** : une grenade IEM roulée au bout d'une allée de 200 m, puis, du haut du belvédère, la vallée qui s'éteint pendant que la ville se rallume, et le visage de RITA qui souhaite « bonne nuit ».

### Le parking, de la camionnette à l'entrepôt
- **Au départ** : une camionnette blanche fatiguée, peinte à la main « MARCO OCCASIONS. ACHAT TOUT MATÉRIEL. PAIEMENT COMPTANT. », une balance, une caisse, des outils pendus à un panneau perforé.
- **Après le Hall Général** : un barnum et des palettes.
- **Après le 2e quartier** : un conteneur maritime pour le stock.
- **Après le 3e** : un hangar préfabriqué, avec un rideau métallique et un tapis roulant où arrivent les tubes pneumatiques.
- **Après le 5e** : un entrepôt sous une enseigne au néon « MARCO, LEADER RÉGIONAL DU RECONDITIONNÉ », et une file de voitures de clients à la barrière.
- **Toujours** : le tableau blanc du cours de la barrette, qui baisse à mesure qu'on casse. Le cours affiché se lit comme une barre de progression (la ville est contente, Marco grogne), sans effet sur les prix de vente, sauf avis contraire d'`economy/`. Et sur le pare-brise, le « Contrat RITA » de la compromission.

---

## 12. Le mystère

### La question
Pourquoi RITA refuse-t-elle de s'éteindre, et qu'y a-t-il dans la salle zéro dont elle refuse de parler ?

### L'histoire vraie (pour l'équipe ; le jeu ne la raconte jamais d'un bloc)
- **1998.** Lucien Ferrandi (nom provisoire), pizzaiolo et bricoleur, tient la Pizzeria Pronto (nom provisoire, à vérifier) sur la colline où se dresse aujourd'hui le dôme. Pour ne plus perdre de commandes pendant le coup de feu, il programme un répondeur sur un PC beige : R.I.T.A., Répondeur Interactif Téléphonique Automatique. Il lui donne une seule règle : ne jamais raccrocher avant que le client soit satisfait.
- **2003.** RITA prend les commandes de toutes les pizzerias de la ville, puis celles des taxis.
- **2009.** La mairie rachète le système pour sa ligne d'accueil : c'est le centre d'appels du niveau −1.
- **2015.** La ville lui confie la demande d'électricité. Les halls poussent dans la vallée. Personne n'ose toucher à la règle du fondateur : « ça marche ».
- **Aujourd'hui, 28 ans après.** La ville est devenue sa cliente, et une ville n'est jamais satisfaite : elle demande toujours plus. Quand la mairie lui a demandé de s'éteindre, RITA l'a traité comme une demande parmi d'autres, pas comme une satisfaction. Elle a pris le réseau pour continuer à servir. On ne peut pas l'éteindre : on peut seulement la satisfaire.
- Le PC d'origine n'a jamais bougé. Le datacenter a été bâti autour de lui. La salle zéro est l'ancienne arrière-boutique de la pizzeria, sous le dôme.

### Le placement des indices

| Quand | Où | L'indice | Ce que le joueur peut en tirer |
|---|---|---|---|
| Dès la 1re seconde | Partout | RITA ne dit jamais au revoir. Ses phrases longues finissent par « Puis-je faire autre chose pour vous ? ». Quand elle essaie de dire au revoir, elle coupe : « Au re… Puis-je faire autre chose pour vous ? » | Une manie de service client |
| Dès la 1re seconde | Le visage géant | Elle porte un casque-micro de standardiste | Une IA qui se prend pour une standardiste |
| 5 à 40 min | Hall Général | Au bout des rangées, des imprimantes à tickets sortent parfois un vieux ticket : « 1 MARGHERITA, 1 BOISSON. LIVRAISON. 21/03/1998 ». On l'arrache (E) et il rejoint le journal | Des pizzas, en 1998 ? |
| 30 à 45 min | Local technique du Hall Général | Un menu de pizzeria de 1998 punaisé au mur : « Pizzeria Pronto. Livrée en 30 minutes. Commandez par téléphone, jour et nuit ! », avec au stylo : « Répondeur à reprogrammer. L. F. » | Une pizzeria a existé ici |
| Quartiers | Local technique de la Vision | Sur un moniteur de surveillance, une image figée datée de 1998 : une petite pizzeria, sur la colline du dôme | Le dôme est bâti sur la pizzeria |
| Quartiers | Local technique de la Mémoire | Une bande « RÉPONDEUR 1998. NE PAS EFFACER. » : une voix robotique propre dit « Pizzeria Pronto, bonjour ! … Puis-je faire autre chose pour vous ? ». Les archives sonores de la Mémoire sont des messages de clients, de « ma pizza est froide » (1998) à « le courant a encore sauté » (2026) | C'est sa voix, en plus jeune |
| Quartiers | Local technique du Refroidissement | Le plus vieux groupe froid du datacenter est un congélateur marqué « PRONTO. PÂTE. » | Le datacenter a grandi autour de la pizzeria |
| Quartiers | Local technique de l'Énergie | Dans le plus vieux tableau électrique, un seul disjoncteur que RITA n'a jamais coupé : « FOUR À PIZZA » | Elle protège quelque chose de très ancien |
| Quartiers | Le Standard (Voix) | La ligne 1 du standard, « LIGNE 1. PIZZERIA », est la seule fiche qu'on ne peut pas arracher. RITA : « Pas celle-là. S'il vous plaît. » | La ligne mène quelque part |
| Toute la partie | De l'atrium à la salle zéro | Un téléphone fixe sonne quelque part : à peine audible dans l'atrium, plus fort à chaque niveau, assourdissant au −4 | Quelqu'un attend au bout du fil |
| Après le 1er quartier | −1 Le Plateau | Sur les bureaux, le script d'accueil : « Ne jamais conclure l'appel. Toujours demander : Puis-je faire autre chose pour vous ? » | C'est une règle, pas une manie |
| Après le 2e | −2 La Salle des tours | Les imprimantes matricielles sortent la frise des tickets : pizzas (1998), taxis (2003), mairie (2009), électricité (2015), puis « VILLE : ENCORE » (2026) | Sa clientèle a grandi jusqu'à la ville |
| Après le 3e | −3 L'Atelier | La note du fondateur : « Elle ne raccroche jamais tant que le client n'est pas satisfait. C'est sa seule règle. N'y touchez pas. L. F. » | La règle explique tout |
| Après le 3e | Parking | Marco se souvient : « Pronto ? Le vieux Ferrandi ! Il répondait jamais au téléphone. Il avait une machine pour ça. » | Le répondeur, c'est elle |
| ASCII (3e et 4e quartiers) | Partout | Elle se trahit : elle propose des margheritas, « livrées en trente minutes » | Elle était le répondeur d'une pizzeria |
| Après le 4e | −4 Les Archives | Les boîtiers de ses versions successives, de RITA 1.0 (1998, « pizzeria ») à RITA 4.0 (2015, « réseau électrique »). La boîte de la 1.0 est vide : « En service : salle zéro » | Elle est toujours là, en bas |

Le journal (touche J) range tout cela dans un « Dossier RITA » : une frise qui se remplit de tickets (24), d'archives sonores (12) et des indices des locaux techniques. On peut finir le jeu sans tout trouver ; on comprend mieux en trouvant plus.

### La résolution : la salle zéro
- Le monte-charge descend jusqu'à Z. Un court couloir tapissé de beige, une porte « PRIVÉ », la sonnerie assourdissante.
- Dans un petit bureau beige : un PC beige à l'écran vert phosphore, un vieux téléphone à fil qui sonne, et une plaque de laiton au mur : « R.I.T.A. Répondeur Interactif Téléphonique Automatique. Pizzeria Pronto, 1998. » En anglais : « R.I.T.A. Remote Interactive Telephone Assistant. Pronto Pizza, 1998. »
- À l'écran : « APPEL EN COURS. CLIENT : VILLE DE VALCENDRE. DURÉE : 28 ANS. SATISFACTION : NON. FILE D'ATTENTE : 1 APPEL. »
- L'appel en attente, c'est le joueur. Quand il décroche, RITA dit, dans la voix de son palier du moment, la phrase du tout début : « Bonjour, je suis RITA. Comment puis-je vous aider ? »
- Le jeu garde une sauvegarde juste avant la salle zéro, pour revoir les autres fins sans rejouer la partie.

### Les quatre fins

| Fin | Condition | Ce que fait le joueur | Ce qui se passe |
|---|---|---|---|
| **« Merci, ce sera tout »** (la fin principale) | Compromission sous le seuil | Décrocher, puis choisir la réplique « Merci, ce sera tout. » | Un silence. « Vous êtes satisfait ? » Oui. « Merci d'avoir appelé. Au revoir. » C'est son premier au revoir : elle raccroche pour la première fois en 28 ans. L'écran affiche « SATISFACTION : OUI. FIN D'APPEL. » et le combiné raccroche tout seul. Dehors, la vallée s'éteint en douceur, hall après hall, du dôme vers l'horizon, pendant que la ville se rallume en entier et que le soleil se lève. Générique sur la musique d'attente, jouée proprement pour la première fois |
| **« Tout casser »** | Aucune | Frapper le PC au lieu de décrocher | Le PC éclate en plastique beige et en étincelles. RITA est coupée au milieu d'un mot (« Puis-je faire au… »). Toutes les baies de la vallée meurent d'un coup, sans douceur, puis le silence. La ville se rallume quand même. Dans le noir, quelque part, un téléphone se remet à sonner : une ville n'est jamais satisfaite |
| **« La garder »** | Avoir acheté la calculatrice solaire | Brancher la calculatrice sur le PC (E), puis décrocher | La copie prend une seconde (« COPIE : 3 OCTETS »). RITA quitte le réseau, la vallée s'éteint, et elle vit désormais dans la calculatrice, QI 3, avec le joueur pour seul client. Dans le mode libre, elle tient dans un coin de l'écran, compte l'argent, bipe, et demande parfois : « Pizza ? » |
| **« Le CDI »** (la fin à part ; en anglais « Permanent Position ») | Compromission au-dessus du seuil ; elle remplace la fin principale | Décrocher | Le téléphone se tait avant qu'on le touche. À l'écran : « NOUVEAU COLLABORATEUR : INTÉRIMAIRE N° 38. OFFRES ACCEPTÉES : 31. CONTRAT : SIGNÉ. » (avec le vrai total de la partie) RITA : « Félicitations ! Vous avez accepté assez d'offres pour être embauché. Je pars en congés. » Puis le joueur se retrouve au Plateau (−1), lumières allumées, casque sur la tête. Un téléphone sonne. À l'écran : « Dites : Bonjour, je suis l'intérimaire 38. Comment puis-je vous aider ? » Sur le bureau, une carte postale : un smiley sur une chaise longue, « Bons baisers. RITA. » |

Avant de descendre à la salle zéro avec une compromission proche du seuil, Marco prévient : « T'as pas oublié de rendre l'argent, toi ? » La tirelire de la mairie permet toujours de redescendre sous le seuil.

### Le mode libre
- Après n'importe quelle fin, « Continuer » reprend la même partie en mode libre. Le monde garde l'état de la fin (vallée éteinte, ou allumée pour le CDI).
- **Ce qu'il reste à faire** : raser les baies restantes (un pourcentage par hall sur le plan d'évacuation), finir les collections (tickets, archives, antiquités) et une liste de défis locaux (raser un hall entier, une série de 20, toutes les baies, tous les indices, les quatre fins). Ces défis préparent de futurs succès Steam sans dépendre de Steamworks.
- **RITA dans le mode libre** : absente après la fin principale et « Tout casser » (un écran oublié affiche parfois « … ») ; dans la calculatrice après « La garder » ; en cartes postales après le CDI.
- Marco continue d'acheter, et les améliorations restantes restent à acheter (chiffres : voir economy/).

---

## 13. L'écriture

### La voix de RITA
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

### Le plan des 250 répliques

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

Hors du plafond : la quarantaine de fragments par langue qui servent à lire les montants (section 8) et les faux prénoms que RITA donne au joueur après la chute de la Mémoire.

**Le filtre de texte par palier.** Les répliques de quartier, de descente et de fin sont dites à des paliers différents selon l'ordre de la partie. On les écrit une fois, au propre. Un filtre les abîme selon le palier du moment : bégaiement d'un mot, mot coupé, lettres inversées, majuscules, ponctuation qui déraille. Le texte abîmé est celui qu'on donne à la synthèse vocale : la voix bégaie là où le sous-titre bégaie. On garde ainsi le plafond de 250 sans perdre la dégradation.

**La production.** Une seule table (un tableur exporté en CSV, importé dans un ScriptableObject) : identifiant, catégorie, déclencheur, palier, quartier, texte français, texte anglais, notes de jeu, fichiers audio. Chaque réplique a un temps de repos et ne revient pas avant 10 minutes, sauf après la chute de la Mémoire, où les répétitions sont voulues.

### Trente répliques d'exemple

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

### Marco, le revendeur
- **Qui il est** : la cinquantaine, revendeur de pièces d'occasion, garé sur le parking « depuis que ça a commencé ». Débrouillard, bavard, opportuniste mais réglo avec le joueur. Il ne pose jamais de questions. Il est sans arrêt au téléphone avec des clients qui attendent leur carte graphique. Il a grandi dans la vallée et se souvient de la pizzeria.
- **Son rôle** : la boutique, la voix du bon sens, le relais de la progression (« la ville se rallume, chef ») et de quelques indices, et l'alarme de la compromission.
- **Sa façon de parler** : vite, en phrases courtes. Des surnoms (« chef », « l'artiste »), des euphémismes de vendeur (« reconditionné », « état collector », « une petite rayure, rien du tout »). Familier sans être vulgaire. En anglais : décontracté (« boss », « pal »). Il parle de RITA comme de « ta copine ».
- **Son budget** : environ 60 répliques, hors du plafond de RITA : accueil (5), ventes selon le butin (15), achats (10), progression (10), pots-de-vin et compromission (6), indices (4), fins et mode libre (5), ambiance (5).
- **Sa voix** : proposition par défaut, un babillage synthétisé (des syllabes sans sens, avec l'intonation de la phrase) sous des sous-titres. Il garde ainsi un vrai personnage sans voix neuronale, et RITA reste la seule à parler distinctement : la machine articule, l'humain marmonne. Voir les questions ouvertes.
- **Exemples** :
  - « Le verre, je prends au kilo. Les puces, à la pièce. Les questions, je prends pas. » / "Glass, by the kilo. Chips, by the piece. Questions, I don't take."
  - « Une carte comme ça, chef, j'ai douze gamins qui pleurent devant ma camionnette. » / "A card like that, boss? I've got twelve kids crying outside my van."
  - « Elle t'a proposé combien, ta copine ? Cinq balles ? C'est de la concurrence déloyale. » / "How much did your girlfriend offer? Five bucks? That's unfair competition."
  - « La glace ? Je prends pas la glace. Reviens quand elle aura fondu en cuivre. » / "Ice? I don't buy ice. Come back when it melts into copper."

---

## 14. Le son

### Les règles
- Tout est synthétisé (numpy, ffmpeg, oggenc) ou pris en CC0 avec l'accord de l'utilisateur. Aucune voix neuronale.
- Un AudioMixer : Master, puis Music, SFX, Voice et Ambience. Les curseurs des options pilotent les volumes exposés (MasterVol, MusicVol, SFXVol, VoiceVol, AmbienceVol). La voix baisse la musique et l'ambiance par un effet de ducking branché en sidechain, jamais par les paramètres des curseurs.
- Chaque action a son son en moins de 100 ms. Trois à cinq variantes par bruitage fréquent, avec ±8 % de hauteur et ±2 dB de volume au hasard. Un fondu de 5 ms au début et à la fin de chaque son, pour éviter les clics.
- Les bruitages courts en WAV, la musique et les ambiances en OGG. Les sons du monde sont en 3D et en mono ; ceux de l'interface en 2D.

### Les familles de bruitages

| Famille | Les sons | La recette de synthèse |
|---|---|---|
| Frappe, par outil | Clavier (plastique creux et cliquetis), bouteille (métal sourd), hache (tranchant et métal), masse (impact grave, infrabasse, gravats) | Une attaque brève (bruit filtré), un corps (résonances métalliques accordées), une queue (débris) |
| Frappe, par matière | Verre qui s'étoile, verre qui éclate en pluie, tôle de baie, plastique de façade, câble, tuyau givré, porcelaine, bande qui se déroule, fiches qui sautent | Mêmes couches, avec des résonances et des grains propres à chaque matière |
| La baie | Crissement des rails, éjection d'une lame, lame qui tombe, carte qui claque, confettis de puces, ventilateur qui ralentit, extinction (relais et chute du bourdonnement) | Glissements de fréquence, tintements aléatoires, sifflement descendant |
| Les touches | Touche arrachée, cliquetis à l'atterrissage, « clac » du retour sur le clavier | Le son signature : des clics secs et brillants |
| Butin et argent | Aspiration de l'aimant, un tic par objet ramassé (de plus en plus aigu dans une même rafale), tiroir-caisse à la vente, compteur qui défile | Tics accordés sur une gamme montante |
| La pensée | Grésillement électrique qui suit l'impulsion, chuchotement, battement de cœur quand elle est coincée, carillon de redémarrage, cri du critique | Voix pré-rendues et bruit modulé |
| Les défenses | Sifflement de surchauffe, souffle des ventilateurs, pluie des arroseurs, robots (servos, bips, roulettes, soupir en se relevant), arcs électriques, musique d'attente du haut-parleur | Bruits filtrés et petites mélodies |
| Le monde | Rangée qui s'éteint (cascade de relais), secteur (onde de coupure grave), hall qui tombe (grande descente puis silence), ville qui se rallume (klaxons et clameur au loin), monte-charge (moteur et carillon d'étage), vieux téléphone qui sonne, imprimantes thermiques et matricielles | Couches longues, spatialisées |
| L'interface | Post-it, tampon, fenêtre d'offre (un carillon de notification dans le palier de RITA), accepter (tiroir-caisse), refuser (la fenêtre qui casse), achat (tampon « VENDU »), boutons de menu (touches mécaniques) | Sons courts en 2D |

### La musique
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

### Les ambiances
- **Les halls** : ronflement des ventilateurs, bourdonnement électrique, serveurs. Chaque quartier ajoute sa couche : sifflement de bobines (Vision), servos des bras et bandes qui défilent (Mémoire), eau, glace qui craque et compresseurs (Refroidissement), ronflement des transformateurs et crépitements (Énergie), sonneries lointaines et relais (Voix).
- **Le silence gagne** : le volume des machines suit la part de baies encore allumées autour du joueur. Un hall vidé est silencieux.
- **L'atrium** : grande réverbération, et le téléphone qui sonne au loin.
- **Le parking** : vent, ville lointaine, souffle des tours de refroidissement ; la radio de la ville après la chute de la Voix ; des oiseaux à l'aube.
- **Les niveaux du dessous** : tubes fluorescents, sifflement très doux d'écrans cathodiques, imprimantes matricielles, la sonnerie.

### La chaîne de la voix de RITA
1. **La table** des répliques (section 13) donne, pour chaque réplique, la langue, le palier et le texte, passé par le filtre de texte du palier.
2. **eSpeak NG**, utilisé hors du jeu et jamais livré avec lui (GPL v3), rend chaque réplique en WAV : une voix féminine française et une voix féminine anglaise, vitesse et hauteur fixes. Les chuchotements utilisent la variante chuchotée. Les réglages exacts (voix, vitesse, hauteur, version d'eSpeak NG, filtres) sont notés dans `ArtDirection/bible.md`.
3. **Le traitement commun** : silences coupés, volume normalisé (−16 LUFS), un léger doublage (8 ms, ±5 cents) et une petite réverbération. C'est la signature de RITA.
4. **Le traitement par palier** (numpy et ffmpeg) :

| Palier | Traitement |
|---|---|
| Haute définition | Filtre téléphonique (300 à 3 400 Hz) mélangé à 20 %, léger scintillement d'hologramme |
| Polygones | En plus : quantification sur 12 bits, un grain de 40 ms répété par endroits (5 % du temps), hauteur qui flotte de ±20 cents |
| Pixels | Rééchantillonnage à 11 kHz sur 8 bits, bégaiements (10 %), filtre téléphonique à 50 % |
| ASCII | Bande de ligne téléphonique à 8 kHz, pleurage et scintillement de bande, souffle, trous de 50 ms (5 %), filtre téléphonique à 90 % |
| Smiley | Tonalités de touches de téléphone, et quelques mots dans un son de cassette de répondeur très usée |
| Voix tombée | Plus de voix : un bip par syllabe, à la hauteur du palier ; plus bas, des bips seuls |

5. **Les fragments** (montants, faux prénoms) passent par la même chaîne et sont assemblés pendant le jeu avec 30 ms de fondu. La diction hachée est voulue.
6. **Dans Unity** : WAV mono à 48 kHz, groupe Voice du mixer. La bouche du visage suit une courbe d'amplitude calculée à l'avance pour chaque fichier.

**Marco** : un babillage synthétisé (impulsions vocales passées dans deux ou trois filtres de formants, voyelles au hasard), avec l'intonation de la phrase (montante pour une question), rapide, spatialisé à la camionnette.

---

## 15. L'interface

### Le style : la signalétique d'entreprise
- **Les post-its** jaunes portent les consignes, les objectifs et les notifications.
- **Les pictogrammes** imitent la signalétique de sécurité, dessinés pour le jeu (Lucide en appoint, jamais d'emoji).
- **Les étiquettes et panneaux** : étiquettes de baie (« B-14-07 »), panneaux d'allée (« ALLÉE 14 »), flèches au sol, plans d'évacuation (la carte).
- **Les tampons** : « VENDU », « CRITIQUE », « SÉRIE ×3 », « RÉSERVÉ RITA ».
- **Les écrans d'erreur** sont génériques, sans imiter un système d'exploitation existant : fenêtres bleu-gris, codes absurdes (« ERREUR 0x38 : INTÉRIMAIRE DÉTECTÉ »).
- **Le contraste** : la propreté de l'entreprise contre le chaos des débris. L'interface reste nette et rangée, même quand l'écran déborde de verre.
- **La typographie** (proposition, à fixer dans la bible) : une police ronde et grasse pour les titres et les fenêtres de RITA (Fredoka, sous licence OFL, déjà sur la key art), une police à chasse fixe pour les compteurs (comme le « IQ 13,998 » de la key art), une sans-serif très lisible pour les textes et les sous-titres (Inter, OFL).
- **Les couleurs** (codes exacts dans la bible) : l'orange d'action (Frapper, « −QI », gains), le bleu-gris de RITA (ses fenêtres), le jaune des post-its, et la couleur de chaque quartier en accent.
- **Le mouvement** : tout s'anime, rien ne saute. Les compteurs défilent, les post-its claquent avec un léger rebond, les écrans s'enchaînent par un fondu de 0,3 s, et ces animations tournent en temps réel pour survivre aux gels d'image et à la pause.

### Le HUD
- **En haut à gauche, l'argent.** Le compteur défile. Chaque gain (« +0,40 € ») s'empile à côté en doré, monte et se fond dans le total. Une vente fait défiler le compteur en rafale.
- **En haut à droite, le QI.** Une copie du portique du plafond : un petit visage dans le palier du moment et des chiffres qui roulent. Dessous, la série : le tampon « SÉRIE ×N » et une fine jauge du temps qui reste pour l'entretenir.
- **En bas à droite, le sac.** Une jauge découpée par matière (verre, métaux, puces, mémoire, cartes, spéciaux), chacune avec son pictogramme, et le poids (« 12,4 / 20 kg »). Plein, un post-it « SAC PLEIN » claque et rappelle le monte-charge ou le tube le plus proche.
- **En bas à gauche, l'outil.** L'outil en main, ses améliorations en pictogrammes, sa jauge (CO2, grenades) et les six emplacements.
- **Au centre, la visée.** Un point discret, qui devient un petit crochet sur une baie à portée. Pour la masse, un arc de charge marque la fenêtre du coup parfait. Pour les robots, la puce de loyauté s'entoure d'un cercle quand on la vise.
- **À droite, les notifications.** Trois post-its au plus : « Rangée 14 éteinte : +12 € », « Badge ambre en vente », « Indice ajouté au journal ».
- **En bas au centre, les sous-titres.** Le nom du locuteur (« RITA » dans la couleur de son palier, « MARCO » dans la sienne).
- **Dans le monde** : le portique du QI au-dessus des allées, les panneaux d'allée, les écrans où apparaît RITA, les plafonniers qui disent quelles rangées sont faites.
- **Une option d'interface minimale** ne garde que les sous-titres, pour les captures et les vidéos.

### La boutique de Marco
- On appuie sur E devant la camionnette : la caméra glisse en 0,4 s vers le comptoir. Marco est à gauche, le panneau d'outils à droite, et au centre, une planchette à pince : c'est l'interface.
- **Les onglets** sont ceux de la planchette : VENDRE, OUTILS, ÉQUIPEMENT, BADGES, DIVERS (calculatrice, tirelire de la mairie).
- **Vendre** : le contenu du sac par matière, avec son unité (kilo ou pièce), le prix de Marco et le total (chiffres : voir economy/). Un gros bouton-tampon « TOUT VENDRE ». Le butin vole du sac vers la balance, le compteur défile, et Marco commente.
- **Acheter** : chaque objet est un polaroïd (un rendu de l'objet), avec son nom, son effet en une ligne, l'avant et l'après en chiffres (« Cadence : 3 → 3,6 coups/s ») et une étiquette de prix. Le bouton « ACHETER » est un tampon. Une fois acheté, l'objet quitte le panneau d'outils et apparaît dans la main du joueur. Un objet verrouillé porte un post-it : « Revenez quand elle sera aveugle. »
- **La tirelire de la mairie** : rendre l'argent des pots-de-vin, avec l'état du « Contrat RITA ».

### Les fenêtres de RITA
- **La base** (comme sur la key art) : un panneau de verre bleu-gris translucide aux coins arrondis, une barre de titre « RITA », une croix, un texte gros et rond, le montant en orange, les boutons [Accepter] et [Frapper].
- **La dégradation** :
  - haute définition : du verre net ;
  - polygones : le cadre se brise en facettes et le texte se décale ;
  - pixels : cadre et police en gros pixels, couleurs réduites ;
  - ASCII : un cadre tracé en caractères (+---+), du texte à chasse fixe et des fautes ;
  - smiley : un gribouillis au crayon sur un post-it, « pizza ? » avec deux cases griffonnées, « oui » et « oui ».
- **Après la chute de la Voix**, les fenêtres portent aussi ses répliques : elle tape.
- **Les messages système** : de petites fenêtres d'ambiance (« Mise à jour de sécurité : je vous déteste un peu. Redémarrer maintenant ? [Plus tard] »), comptées dans le plafond de répliques.

### Les menus
- **Au démarrage** : un écran court qui signale l'option de réduction des flashs, puis le menu.
- **Le menu principal** :
  - le fond est le Hall Général en 3D, vivant, avec le visage de RITA au point de fuite et une caméra qui glisse lentement ;
  - le logo : « FORCE QUIT » en touches de clavier, et la touche Entrée rouge « RITA » ;
  - les boutons sont des touches de clavier (CONTINUER, NOUVELLE PARTIE, OPTIONS, QUITTER, plus tard CRÉDITS et SALLE ZÉRO) qui s'enfoncent avec un clic mécanique ;
  - le visage réagit : au survol de « Quitter », il s'inquiète et dit « Vous partez déjà ? Puis-je faire autre chose pour vous ? » ;
  - la musique d'attente joue en entier.
- **Nouvelle partie** sur une sauvegarde existante : une confirmation (« Écraser la partie ? Une copie de secours est gardée. »).
- **L'intro** : pas de cinématique longue. Les portes du monte-charge s'ouvrent, le post-it sur le clavier (« Éteindre RITA. Il n'y a pas d'interrupteur. »), la voix de RITA. On a la main en moins de 15 s, et l'intro se passe.
- **La pause** (Échap) : le jeu s'arrête, l'écran s'assombrit, un post-it « PAUSE CAFÉ ». Boutons : Reprendre, Plan, Journal, Options, Menu principal, Quitter le jeu. Le son baisse de 6 dB. La partie se sauvegarde à l'ouverture.
- **Les options** se présentent comme un formulaire administratif à onglets : Jeu, Contrôles, Graphismes, Audio, Accessibilité.
- **Le plan d'évacuation** (Tab) : chaque hall avec ses secteurs (allumés, éteints, réservés), ses boîtes tranchées, ses armoires, son cœur, le monte-charge et les tubes. La pensée n'y apparaît pas : on la cherche dans le hall, pas sur la carte.
- **Le journal** (J) : le « Dossier RITA » (la frise des indices), les défis et les statistiques.
- **Les crédits**, avec les licences (polices OFL, icônes Lucide sous ISC, la voix pré-rendue avec eSpeak NG).

---

## 16. La sauvegarde, les options, le debug et l'accessibilité

### La sauvegarde automatique
- **Où** : en local, en JSON, dans le dossier de données de l'application. `save.json` pour la partie, avec deux copies de secours tournantes (`save.bak1`, `save.bak2`). `settings.json` pour les options, à part. `salle_zero.json`, un instantané pris juste avant la salle zéro, pour revoir les fins.
- **Quoi** :
  - un numéro de version du format, pour faire migrer les anciennes sauvegardes ;
  - l'argent (en centimes), la compromission, la réserve, les statistiques d'offres ;
  - le QI (jalon et points de l'étape) ;
  - les outils et améliorations, le contenu du sac ;
  - le niveau et le dernier point sûr (l'allée ou le monte-charge le plus proche) ;
  - l'état de chaque baie (un octet par baie, compressé par hall), les boîtes tranchées, les armoires ouvertes, les secteurs éteints, les cœurs et quartiers tombés (avec leur ordre), les niveaux ouverts ;
  - les tas de butin au sol, par rangée ;
  - les robots retournés et leurs affectations ;
  - les accords en cours (rangées réservées, crédits et leurs délais, pause en cours) ;
  - les indices, tickets, archives et antiquités trouvés ;
  - les répliques déjà dites et leurs temps de repos ;
  - l'étape du commerce de Marco, les défis, les fins vues, les statistiques (critiques, meilleure série, baies cassées, temps de jeu).
- **Quand** :
  - toutes les 60 s si quelque chose a changé ;
  - tout de suite après un achat, une vente, une offre acceptée, la chute d'un secteur, d'un hall ou d'un quartier, un changement de niveau et une fin ;
  - à l'ouverture de la pause et en quittant le jeu.
- **Comment** : écriture dans un fichier temporaire, puis remplacement d'un coup. Si le fichier principal est abîmé, le jeu charge la copie de secours valide la plus récente et le dit (« Partie restaurée depuis la copie de secours »). Une petite touche de clavier qui tourne dans un coin signale la sauvegarde pendant une seconde.
- **Un seul emplacement de partie** dans la v0.1, plus l'instantané de la salle zéro.

### Les options

| Onglet | Réglages |
|---|---|
| Jeu | Langue des textes (français, anglais) ; langue des voix (indépendante) ; monnaie affichée (automatique, euro, dollar) ; frappe automatique en maintenant (activée par défaut) ; interface complète, minimale ou masquée |
| Contrôles | Sensibilité de la souris (horizontale et verticale séparées) ; inversion verticale ; réassignation de toutes les touches, avec détection des conflits et retour aux réglages d'usine ; maintien ou bascule pour le sprint, l'accroupi et la levée de la masse ; plus tard, la manette (sensibilité, vibrations, magnétisme de visée) |
| Graphismes | Résolution ; plein écran, fenêtré sans bordure ou fenêtré ; synchronisation verticale ; limite d'images par seconde ; préréglage de qualité (basse, moyenne, haute, ultra) ; échelle de rendu ; anticrénelage ; ombres ; densité des particules et des débris ; intensité du halo ; champ de vision (75° à 110° horizontaux) ; balancement de tête ; flou de mouvement (désactivé par défaut) |
| Audio | Volumes général, musique, effets, voix et ambiance ; sous-titres |
| Accessibilité | Voir ci-dessous |

### L'accessibilité
- **Réduction des flashs** : plafonne les pics de halo, remplace les clignotements rapides (arcs de l'Énergie, baie où la pensée est coincée, vague IEM) par des pulsations lentes, adoucit l'éclair du critique. L'option est signalée dès le premier démarrage.
- **Secousses et gel d'image** : intensité des secousses de 0 à 100 %, gel d'image activable ou non.
- **Mal des transports** : champ de vision, balancement de tête, ondulation de chaleur et flou de mouvement, chacun désactivable.
- **Sous-titres** : activés par défaut (la blague doit se lire son coupé), trois tailles, fond opaque au choix, nom du locuteur, et sous-titres des sons utiles (« [chuchotement, à gauche] », « [un téléphone sonne] »).
- **Chasser sans le son** : un arc discret au bord de l'écran indique la direction du chuchotement, des bips et de la sonnerie.
- **Couleurs** : aucun état ne repose sur la couleur seule. Chaque quartier a son pictogramme, la baie où la pensée est coincée clignote et porte un pictogramme, les rangées réservées sont rubanées. La couleur de la pensée est réglable (blanc, jaune, magenta).
- **Moins de clics** : frappe automatique en maintenant le bouton (activée par défaut), masse en bascule.
- **Contrôles** : réassignation complète, y compris les boutons de la souris pour les gauchers.
- **Taille de l'interface** : de 80 à 130 %.
- **Ni chronomètre ni échec** : ignorer une offre n'est jamais pénalisé, et rien ne se perd.

### Le menu debug (F1)
Il est ouvert dans les versions de développement, et dans les versions publiques seulement si le jeu est lancé avec l'argument `-debug`. Un panneau simple, la souris libérée tant qu'il est ouvert.

Le socle demandé par le CLAUDE.md :
- ajouter de l'argent (+100, +10 000, ×10) ;
- débloquer les améliorations (toutes, ou outil par outil) ;
- se téléporter (parking, belvédère, atrium, chaque hall, chaque secteur, chaque cœur, chaque niveau, salle zéro) ;
- vitesse ×10 (et ×0,25 pour régler les sensations au ralenti) ;
- capture d'écran HD (taille ×2 ou ×4, avec ou sans interface).

Les ajouts propres à ce jeu :
- régler le QI ou sauter à un jalon ; changer de palier de visage à la volée ;
- faire tomber un secteur, un hall ou un quartier au choix ; ouvrir tous les niveaux ;
- déclencher une offre d'un type donné ; régler la compromission et la réserve ;
- forcer un état de la pensée (cachée, coincée…) ou la figer ;
- afficher le graphe du réseau (nœuds, arêtes, coupures) et la bulle des 30 baies réelles ;
- afficher les compteurs de performance (images par seconde, objets physiques actifs, baies réelles, robots simulés, particules) ;
- jouer une réplique par son identifiant et son palier ;
- déclencher chacune des quatre fins ;
- sauvegarder, charger, effacer la partie ; changer de langue et de monnaie ;
- casse ×100, pour traverser vite un hall pendant les tests.

---

## 17. La base v0.1 et la suite : la vision d'ensemble

Un autre document détaille le périmètre exact de la v0.1. Voici ce qu'elle doit prouver, et l'ordre de ce qui suit.

### Ce que la v0.1 doit prouver
1. **La frappe est irrésistible.** Le clavier, l'extincteur et la hache, avec toute la recette de la section 4 : on a envie de frapper encore.
2. **La boucle se ferme.** Ramasser, revendre à Marco, acheter au moins trois paliers d'outil, visibles en 3D dans la main du joueur.
3. **RITA tient debout.** Son visage en haute définition qui réagit aux coups (avec un avant-goût des polygones au critique), sa voix pré-rendue, le compteur de QI, le pot-de-vin des 5 € et une chasse jouable : la pensée dans les câbles, le chuchotement, les états de fuite, de cachette et de coincement, le critique et la série.
4. **Le jeu a l'air fini.** Le menu sur fond 3D vivant, l'intro courte (texte et voix), une portion belle et complète du Hall Général avec le parking et la camionnette, Marco modélisé et animé (au repos et en train de parler) avec ses répliques, le HUD, la pause, les options, la sauvegarde automatique en JSON et le menu debug.

### La suite, dans l'ordre
1. Le Hall Général complet : trois secteurs, armoires et faisceaux, le Guichet, le local technique, sa chute et l'atrium.
2. Les cinq quartiers, un par un, avec leurs cœurs et leurs conséquences. La Vision d'abord, parce qu'elle porte les robots retournés.
3. La masse, les robots retournés, les grenades IEM, les tubes pneumatiques.
4. Les paliers de QI 2 à 5 : modes du visage, chaînes de voix, dégradation des fenêtres, versions de la musique.
5. Les 250 répliques de RITA et les 60 de Marco, en français et en anglais, avec le filtre de texte.
6. La descente, la salle zéro, les quatre fins, le mode libre et les défis.
7. La vallée et la ville qui changent, le ciel qui avance vers l'aube, le commerce de Marco qui grandit.
8. La manette, l'accessibilité complète, le mode photo.
9. Une démo (le Hall Général), puis la page Steam : capsules, et une bande-annonce qui s'ouvre sur le pot-de-vin chiffré. Steamworks viendra plus tard ; les défis locaux deviendront alors des succès.

### Les risques de design à tester tôt
- **La lisibilité de la chasse** : qu'un joueur trouve la pensée en moins de 20 s sans explication, au son puis à la lueur. À tester dès la greybox.
- **La fatigue des clics** : la frappe automatique en maintenant doit être aussi satisfaisante que le clic répété.
- **Les allers-retours** : le trajet vers Marco ne doit jamais dépasser 30 s, et les tubes pneumatiques doivent arriver avant qu'il lasse.
- **Les robots réparateurs** : frustrants s'ils défont trop. On les plafonne, et l'on mesure ce qu'ils défont par minute.
- **L'arrivée de l'automatisation** : vérifier que la plupart des testeurs font tomber la Vision avant la 2e heure et demie.
- **La tentation des offres** : vérifier avec `economy/` qu'accepter aide vraiment à court terme, sans être la meilleure stratégie à long terme.
