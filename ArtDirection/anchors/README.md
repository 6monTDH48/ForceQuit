# Images d'ancrage

Six images choisies dans le moodboard de la direction B « Beige 1998 ». Elles fixent l'aspect des assets du jeu, d'abord ceux de la v0.1.

**Statut : provisoires.** La critique de la direction (`../moodboard/B_beige-1998/CRITIQUE.md`) a montré qu'aucune planche ne tient encore toutes les cotes, les chiffres et les textes du GDD. Avant de produire les assets qu'il fixe, chaque ancrage est rendu à nouveau dans Blender avec les corrections ci-dessous, puis remplace l'image de ce dossier. La bible (`../bible.md`) fait foi en cas de désaccord.

## 01_hall

Image actuelle : copie de `moodboard/B_beige-1998/01_hall.png`.

**Ce qu'il fixe.** Le Hall Général vu à la sortie du monte-charge, plan d'ouverture de la v0.1. Fixe : le kit de baie aux cotes du GDD, vivante ; le sol, le plafond et les néons ; les chemins de câbles et la pensée ; la signalétique ; les portiques et l'écran géant de RITA avec son compteur ; le budget de vert ; la structure des valeurs ; la pose de repos du clavier et des bras. Fait en paire avec 03_rita (même moniteur, shader d'écran, module 7 segments, baie du kit, décor du hall).

**Corrections à faire :**

1. Cotes et caméra du GDD : sortie du monte-charge dans l'axe de l'allée 2, boulevard sud de 6 m devant, baies de 0,6 × 1,1 m et 2,4 m hors tout avec la façade du GDD 8.1 (6 lames, 2 ventilateurs, colonne de voyants), rangées de 18 baies, allées de 2,8 m, transversales de 3 m. Yeux à 1,62 m, 90° horizontaux (18 mm). Caméra décalée d'environ 0,5 m à droite et tournée de 5° pour casser la symétrie. Module à vous qui importe style.py (S.BAIE_W = 0.6, S.BAIE_D = 1.1), sans toucher aux fichiers existants.
2. Premier plan à droite : la baie d'accueil à 3 m (enseigne « RITA à votre service ») et l'écran d'accueil où RITA dit « Bonjour… » en gros plan. Au fond, l'écran géant au-dessus de la grille nord, à environ 47 m, à la taille que retient la bible (recommandation : 15 à 18 % de la largeur de l'image) ; plafond ouvert au-dessus de l'allée pour qu'on le voie en entier ; noter taille, hauteur et charpente pour la bible et le GDD 14.2. Retirer le fauteuil de l'axe.
3. Compteurs : un portique 7 segments rouge au-dessus de chaque allée visible, plus l'afficheur sous l'écran géant ; vérifier depuis la caméra que les portiques des allées 5 et 8, dans l'axe, ne coupent pas le visage. Segments allumés #FF2A1A qui restent rouges après bloom (émission modérée), aucun segment dans l'espace de « 14 000 », segments éteints à 10 % au plus ; « QI » lisible.
4. La chasse visible : chemins de câbles à 2,7 m au-dessus des rangées, boîtes de jonction au bout sud des rangées, et la pensée (noyau blanc, halo vert, traînée de 2 m) qui file vers le fond dans le chemin de gauche ; les écrans des baies qu'elle longe grésillent.
5. Vert sous contrôle : rebords du plafond mats et neutres (plus de lignes vertes) ; écrans des baies allumés en terminal vert faible, à 25 % au plus de la pensée ; colonnes de voyants verts ; néons blancs #F4F7E8.
6. Valeurs : fentes, socles, dessous des chemins de câbles et vide de la charpente à l'encre (#2A2723 à #3F3B34) ; baisser d'un tiers les deux lumières sous l'écran géant ; RITA doit être la zone la plus contrastée, devant les néons ; contrôle à 480 × 270 et en gris (3 à 8 % des pixels sous 20 % de luminance).
7. Sol du GDD : faux plancher en dalles de 60 cm, moquette gris-bleu #5C6B7A dans l'allée (vérifier qu'elle ne vire pas au sarcelle), une rangée de dalles perforées beiges devant chaque façade.
8. Monte-charge et signalétique : vantaux plus ouverts, chants à damier réduits à une bande de 6 cm ; panneau « ALLÉE 2 » et étiquettes « B-04-01 » lisibles à 480 px ; fontaine à bouteille incolore et plante contre les baies.
9. Bras et clavier au repos : clavier tenu par son bout droit, incliné de 35 à 45°, légendes AZERTY visibles, Échap rouge, post-it en Fredoka droite lisible ; manche et gant selon la bible.

## 03_rita

Image actuelle : copie de `moodboard/B_beige-1998/03_rita.png`.

**Ce qu'il fixe.** RITA telle que la production la fabrique : le moniteur cathodique (même modèle pour l'écran d'accueil et l'écran géant), le shader d'écran (balayage, verre bombé, reflet, vignettage, halo) et ses modes, les cinq états aux seuils du GDD, les expressions, le rafistolage progressif, le module du compteur. Les deux modes de la v0.1, haute définition et facettes, passent en premier. Fait en paire avec 01_hall.

**Corrections à faire :**

1. Seuils et textes du GDD 13.2 : « QI 14 000 · haute définition », « QI 5 000 · polygones », « QI 1 800 · pixels », « QI 600 · ASCII », « QI 40 · smiley » ; plaques crème à texte d'encre, sans bordure à damier, lisibles à 480 px.
2. Polygones, comme le fera le shader (GDD 13.4) : l'image haute définition découpée en grands triangles d'une seule teinte chacun (une vingtaine sur la largeur du visage, par exemple en traitant l'image du visage avec numpy), trois à cinq niveaux de vert, quelques sommets décalés, cheveux en blocs ; plus de fil de fer lumineux. À 320 px, l'état doit se distinguer de la haute définition.
3. ASCII : grille d'environ 28 × 20 caractères DejaVu Sans Mono, gras, choisis par luminance depuis l'image haute définition, comme le fera le shader ; yeux et bouche en gros signes ; lisible à 320 px.
4. Smiley : tracé net en phosphore, deux points et une courbe, sans gros pixels ; garder le bout de micro.
5. Une expression du GDD 13.4 par écran : sourire (haute définition), inquiétude (polygones), sueur (pixels), cri (ASCII).
6. Verre : dalle bombée avec un reflet net de néon, fond du tube vert très sombre (#0E1A10), balayage visible à 100 % sans moiré à 50 %, halo léger ; moniteurs en trois quarts pour montrer le caisson.
7. Support et fond : les cinq moniteurs posés sur cinq baies du kit, dans une allée du hall floue sous les néons ; plus de nappe, de liège, de tasse, de calendrier ni de feuilles vides ; le damier seulement en bandeau de 6 cm sur les baies.
8. Au fond de l'allée, l'écran géant pendu à la charpente, avec son cordon spiralé et son afficheur rouge (le même module que dans 01) : le même moniteur à l'échelle.
9. Fumée du court-circuit en cartes douces ou supprimée ; étincelles entières dans le cadre.

## 02_coup

Image actuelle : copie de `moodboard/B_beige-1998/02_coup.png`.

**Ce qu'il fixe.** Le troisième coup sur la baie d'accueil (GDD 1.3 et 17.8), 0,3 s après le deuxième : clavier et bras en action, pluie de verre, lame éjectée et carte qui claque, touches qui volent lettre face caméra, étincelles ambrées, butin qui gicle, « −2 QI », réaction de RITA, portique qui passe à « 13 998 ». Fixe les couleurs, tailles et quantités des effets du coup ordinaire. L'image date de 14 h 32 ; 02_coup.py a été modifié depuis : partir du script et vérifier. Fait en paire avec 07_outils (clavier, touches, bras, étincelles) ; reprend de 01 la baie et l'écran d'accueil.

**Corrections à faire :**

1. Recette du GDD 8.4 pour une lame éjectée : la lame du haut qui jaillit de ses rails, sa carte qui casse en deux, des puces noires à broches dorées, 25 à 40 confettis de broches, une barrette ; la pastille « −2 QI » (blanc sur rouge pizzeria, contour d'encre) qui jaillit du point d'impact.
2. Lisibilité du clavier : silhouette contre l'intérieur sombre de la baie ouverte, au contact de la lame ; petit éclair blanc au contact ; halo et bloom réduits de moitié ; 6 à 10 étincelles ambrées étirées (GDD 22.8), en éventail vers le haut et le fond, aucune vers la caméra ; la pluie de verre du deuxième coup encore en l'air.
3. Touches : 1 à 3 (GDD 8.4), lettres AZERTY ordinaires, légendes à l'encre sur beige (contraste d'au moins 4,5:1), face caméra au sommet de leur course, dont une tout près de l'objectif ; ni « Échap » (réservée au critique, elle va dans 04) ni raccourcis de série.
4. Verre de porte incolore, aux faces visibles, avec reflets et fissures blanches ; le vert est réservé aux éclats d'écran cathodique.
5. Bras selon la bible : manche sur 12 % de l'image au plus, gant au pouce lisible ; clavier aux légendes AZERTY.
6. Cadre : la baie d'accueil de trois quarts, son enseigne « RITA à votre service », voyants rouges qui clignotent ; à droite, l'écran d'accueil où RITA réagit en gros plan, inquiète ; à gauche, l'allée 2 qui file vers l'écran géant entier au point de fuite, sous le portique qui passe à « 13 998 ». Plus de pan beige plat à gauche.
7. Retirer les étiquettes bleues ; damier en bandeau de 6 cm.

## 07_outils

Image actuelle : copie de `moodboard/B_beige-1998/07_outils.png`.

**Ce qu'il fixe.** Les six outils à la même échelle, sous la lumière du hall : silhouettes distinctes à 320 px, matières (ABS beige, acier peint rouge, fibre de verre, acier forgé, caoutchouc), prix et numéros de palier, niveau de détail des trois outils de la v0.1 (clavier, extincteur, hache). Fait en paire avec 02_coup ; son panneau perforé sert aussi la camionnette de 05.

**Corrections à faire :**

1. Outils deux fois plus gros : piles réduites à un ou deux boîtiers bas (la marche se lit par l'étiquette numérotée), caméra plus basse et plus proche (35 à 50 mm), outils sur au moins 45 % de la hauteur de l'image.
2. Clavier debout sur un chevalet à 65°, AZERTY légendé, Échap rouge, cordon spiralé et fiche, post-it ; silhouette de plaque nette.
3. Hache : fer rouge entier visible (tranchant poli et pic), manche selon la bible (fibre de verre recommandée, d'une autre couleur que celui de la masse) ; lisible comme une hache d'incendie à 320 px.
4. Grenade IEM : cinq couronnes de six grosses touches, cuillère et goupille à anneau bien détachées, allumeur sombre ; lueur selon la bible, pas bleue ; une grenade devant, deux derrière.
5. Fond : panneau perforé beige (celui de la camionnette de Marco) ou façades de baies floues, plus aucun bleu ; une seule frise à damier ; enseigne « PRIX CASSÉS », S tombé, en rouge #D7263D franc.
6. Prix du GDD 4.6 sur les étiquettes : « OFFERT », « 58 € », « 370 € », « 3 700 € », « 18 000 € », « 100 000 € » ; touches 1 à 6, le même modèle que la barre d'outils du HUD ; afficheurs des boîtiers éteints ou au numéro du palier.
7. Robot retourné simplifié (corps-boîte, un œil rouge, le rouge des coups du GDD 3.1, deux pinces), post-it « À MOI » lisible ; masse au manche plus épais.
8. Lumière du hall (néons blancs, rebond beige), pour juger les matières comme en jeu. Si le temps le permet, à côté du clavier, sa variante « Touches renforcées » à touches de métal (GDD 22.5).

## 04_interface

Image actuelle : copie de `moodboard/B_beige-1998/04_interface.png`.

**Ce qu'il fixe.** Le HUD de la v0.1 et la fenêtre de pot-de-vin juste après le premier critique, en B-04-18 (GDD 1.3 et 9.3) : HUD complet du GDD 17.2 ; kit d'interface (panneau, contour, ombre, rayons, barre à carreaux, touches, LCD, 7 segments, post-it, tampon) ; couleurs par rôle ; polices et tailles minimales ; intégration sur la 3D ; recette du critique. La disposition actuelle suit déjà le GDD 17.2. Fait en paire avec 05_revendeur (même kit d'interface) ; reprend l'allée, le clavier et le bras de 01.

**Corrections à faire :**

1. HUD complet du GDD 17.2 : cagnotte, QI et objectif à leur place actuelle ; sac en bas à droite (« 0,7 / 25 kg », jauge par famille et pictogrammes Lucide) ; point de visée au centre ; panneau de sous-titres à onglet « RITA » au-dessus des outils ; tampon « SÉRIE ×1 » et sa jauge de 25 s sous le QI ; barre d'outils avec le seul clavier débloqué, les paliers 2 à 6 sous cadenas.
2. Fenêtre d'offre du GDD 12.2 et 17.4 : dans le monde, à 1,8 m, un peu à gauche, inclinée vers le joueur, sans couvrir le centre ; « 5 € » souligné de rouge ; [Accepter] avec « Maintenir F » et son anneau, [Frapper] avec « Clic gauche » ; barre de temps de 10 s ; portrait à l'expression « marchande ».
3. Chiffres du moment : QI 13 961 en 7 segments rouges, chiffres changés qui clignotent ; pastille « −37 QI » 1,6 fois plus grosse, tampon « CRITIQUE » et « ×1 » ; cagnotte à 0,00 € (rien n'est encore vendu), sans 8 fantôme dans les cases vides ; objectif au format du GDD 17.2, juste pour ce moment (une baie éteinte sur les 329 de l'aile).
4. Bandeau du haut ramené à 9 % de la hauteur au plus, marges de 32 px, rien au-dessus du point de fuite : l'écran géant reste visible.
5. Tailles minimales à 1080p : texte courant 22 px, indications de touche 16 px, chiffres 28 px ; contrôle à 480 px.
6. Décor : l'allée 2 de 01, vue de son bout nord ; B-04-18 et ses trois voisines éclatées, verre et or au sol, une carte graphique parmi le butin, « Échap » qui s'envole ; clavier et bras de 01. Si le temps le permet, au fond, la barricade en surchauffe devant le sas de l'allée 5.

## 05_revendeur

Image actuelle : copie de `moodboard/B_beige-1998/05_revendeur.png`.

**Ce qu'il fixe.** Le parking et le commerce de Marco au départ (GDD 14.10, 17.6) : Marco (modèle de référence, couleurs, proportions, pose), la camionnette et sa trappe-comptoir, le panneau perforé des outils, la planchette de la boutique, les lampadaires au sodium, la vallée et la ville éteinte, les teintes du ciel au crépuscule. Fait en paire avec 04_interface (kit d'interface, cagnotte et sac, sous-titres) ; reprend les outils de 07 et l'édicule du monte-charge de 01.

**Corrections à faire :**

1. Camionnette du GDD 14.10 : blanche fatiguée, trappe latérale ouverte sous un tube néon, comptoir avec balance et caisse, panneau perforé beige avec l'extincteur et la hache à vendre (et des emplacements verrouillés à post-it), tableau blanc « Cours de la barrette » à la courbe qui baisse, « Contrat RITA » au pare-brise ; lettrage peint à la main « MARCO · PIÈCES D'OCCASION · ACHAT TOUT MATÉRIEL · PAIEMENT COMPTANT », rouge pizzeria cerné de crème, lisible à 480 px ; jantes mates.
2. Marco refait : sous le long manteau ouvert doublé de barrettes (GDD 22.8), une chemise ou un polo, plus de marcel ni de ventre en sphère ; mains en moufle avec un pouce ; téléphone à clapet à l'oreille, barrette dans l'autre main, accoudé au comptoir de trois quarts ; casquette, moustache et lunettes noires gardées ; sa couleur de sous-titres selon la bible.
3. Caméra plus haute, au bord du parking, au-dessus de la vallée, en trois plans : toits de halls proches aux fenêtres vertes ; vallée de dizaines de halls et quatre ou cinq tours à la vapeur rosée ; crête lointaine avec la ville noire et quelques lueurs. La vallée occupe au moins 25 % de l'image.
4. Ciel aux teintes de la bible, mais premier plan éclairé par le lampadaire au sodium et le néon de la trappe : la camionnette reste crème, le beige et le rouge restent ceux de la palette.
5. Parking du GDD 14.4 : un ou deux des quatre lampadaires, la clôture, la guérite vide, des cônes, des palettes, la benne, et l'édicule du monte-charge aux chants à damier de 01 ; moniteurs de la palette en trois quarts, caisson visible.
6. Planchette de la boutique posée sur le comptoir (onglet « OUTILS », polaroïd « Extincteur · 58 € », tampon « ACHETER »), faite avec le kit d'interface de 04 ; invite « E Parler ».
7. Nettoyage : tache verte au sol, fumée en boules, prix du panneau alignés sur le GDD 4.2 (verre 0,05 €/kg, cuivre 0,60 €/kg, puce 0,03 €, barrette 0,20 €, carte graphique 6,00 €).
