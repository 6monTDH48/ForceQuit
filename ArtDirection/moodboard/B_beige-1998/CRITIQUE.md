# Critique de la direction B « Beige 1998 »

Relecture indépendante du 2 décembre 2026, vers 19 h 20, avant la bible définitive et les images d'ancrage. L'auteur des planches n'est pas l'auteur de cette critique.

**Ce qui a été regardé**
- Les huit planches de ce dossier, chacune en entier, en gros plan par zones, puis réduite à 480 et 460 px de large, en couleur et en niveaux de gris : `01_hall.png` (16 h 02), `02_coup.png` (14 h 32), `03_rita.png` (13 h 40), `04_interface.png` (14 h 23), `05_revendeur.png` (14 h 33), `06_butin.png` (9 h 08), `07_outils.png` (14 h 13), `08_quartiers.png` (14 h 26).
- `DIRECTION.md`, `Tools/Blender/moodboard/B_beige-1998/style.py` et les huit scènes, en lecture seule. `02_coup.py` a été modifié à 16 h 04 sans nouveau rendu : la critique porte sur l'image de 14 h 32.
- Les quatre pistes de logo (`ArtDirection/logo/B_beige-1998/` : `LOGOS.md`, aperçus, `planche_460.png`) et la key art de la Phase 2.
- Le GDD dans sa version de 19 h 07 (`Docs/GDD.md`), que d'autres agents mettent à jour. Il suit maintenant la direction B presque partout. Restent à l'ancienne : le « caillebotis » de la recette du clavier (8.3), la vague bleue de l'IEM (3.1, 4.6, 8.3), le détendeur bleu de « Givre profond » et le manche en bois de la hache (22.5). Aussi `CLAUDE.md`, `TOOLS.md` et `Palette.cs`.

**Gravité.** **Bloquant** : l'image ne peut pas servir de référence en l'état. **Majeur** : faux par rapport au GDD ou à la fiche, ou casse la lecture du jeu. **Moyen** : nuit à la qualité ou à la lisibilité. **Mineur** : finition.

## En bref

La direction est la bonne. Le monde se reconnaît en une seconde, l'interface est déjà une identité, et la casse de 02 a l'énergie voulue. Mais aucune planche ne peut servir telle quelle de référence de production :

1. la chasse, deuxième pilier du jeu, n'apparaît nulle part : ni pensée, ni chemins de câbles, ni boîtes de jonction ;
2. les valeurs sont écrasées vers le clair : en miniature et en gris, presque tout est gris moyen-clair, et les sujets ne ressortent que par la teinte ;
3. le vert déborde de RITA (lignes du plafond, verre des portes, poussières, quartier Vision) : la pensée, verte, ne se verra pas ;
4. les cotes, les chiffres et les textes divergent du GDD : largeur et façade des baies, taille et distance de l'écran géant, seuils de QI, prix, touche d'acceptation, moment du pot-de-vin, commerce de Marco ;
5. cinq planches sur huit sont des plans calmes ou des compositions de catalogue. Seule 02 donne vraiment envie de jouer, et 03 et 05 glissent vers le « cosy ».

## 1. Défauts communs, du plus grave au moins grave

1. **La chasse est absente (bloquant).** Aucune planche ne montre la pensée de RITA, les chemins de câbles à 2,7 m, les boîtes de jonction, les voyants qui battent ou le néon de rangée qui vacille (GDD 9.1 et 9.2). C'est le pilier 2, et l'élément le plus dur à rendre lisible dans un monde clair : il doit figurer dans l'ancrage du hall.
2. **Valeurs trop claires et trop serrées (majeur).** En luminance de 0 à 255 : seuls 2 % des pixels de 01 sont sous 64 ; la médiane de 02 est à 174 ; 0,6 % des pixels de 01 et de 02 sont sous 40. La règle « pas de noir pur ni d'ombre bouchée » a été appliquée jusqu'à supprimer les sombres. Il n'y a plus de hiérarchie, les miniatures sont délavées, et le visage de RITA ou le clavier n'ont pas plus de contraste de valeur que leur entourage. Les zones les plus claires sont les néons du plafond (01, 04) et le halo d'impact (02), pas les sujets.
3. **Trop de vert hors de RITA (majeur).** Les rebords métalliques des bandes de plafond reflètent la lumière de l'écran géant et tracent quatre lignes vertes qui convergent (01, 02, 04). Ce vert vient bien de RITA, comme la fiche l'autorise, mais il dessine des traits sur tout le plafond, là où courra la pensée. Le verre des portes est vert (02), des poussières vertes flottent (06), la Vision a le vert exact de RITA (08). Un décor vert efface la pensée.
4. **Cotes et chiffres hors du GDD (majeur).** Baies de 0,9 m de large (`BAIE_W` dans `style.py`) au lieu de 0,6 m. Sept boîtiers derrière la vitre au lieu de six lames, ni ventilateurs en façade ni colonne de voyants (GDD 8.1). Écran géant de 14,5 m à 32 m de la caméra (01) au lieu d'environ 10 m à une cinquantaine de mètres (GDD 14.2). Seuils de QI faux (03), prix du butin faux (05, 06), prix d'outils absents (07), touche d'acceptation fausse et chiffres d'un autre moment de la partie (04), commerce de Marco absent (05). Une référence fausse se propage dans tous les assets qui la suivent.
5. **Couleurs hors palette (majeur).** Manche bleu roi `#2C4A8C` (01, 02, 04), plus grande masse saturée de 02 ; panneau perforé bleu (07) ; barrette bleue (06) ; bouteille de fontaine au bleu du Refroidissement (01), alors qu'une couleur de quartier ne sort pas de son quartier. Le rouge vire au rose saumon sous le bloom (compteur de 01, enseigne de 07, lettrage de 05). Moquette rendue sarcelle `#819D95` au lieu du gris-bleu `#5C6B7A` (01). Le rose du ciel teinte tout le premier plan de 05.
6. **Plans calmes et compositions de catalogue (majeur).** 01 est un couloir symétrique et vide ; 03 et 07 alignent des objets de face comme sur une étagère ; 06 est un plan produit ; 08 juxtapose cinq bandes. La grammaire de la key art (débris qui passent devant l'objectif, diagonales, fenêtre inclinée dans le monde, visage géant au point de fuite) n'est reprise que dans 02. Chaque ancrage doit contenir un verbe du jeu : frapper, traquer, ramasser, vendre.
7. **Le « cosy » et le « bureau vide » (majeur pour le ton).** Nappe, tasse et calendrier sous lumière chaude (03), figurine pastel au soleil couchant (05). Dans 01, une allée symétrique sous néons, de la moquette et un fauteuil seul au milieu : c'est l'esthétique des « espaces liminaux » des jeux d'horreur, pas une comédie de bureau. Le remède est le même : de la vie dans le cadre (voyants, écrans allumés, imprimantes, pensée, débris, RITA qui parle).
8. **Damier trop présent par endroits (moyen).** Montants du monte-charge entièrement à carreaux (01), nappe sur un tiers de l'image (03), bordures à damier sur une nappe à damier (03). La fiche le limite à des accents. Les bandes fines des baies lointaines feront du moiré dans Unity.
9. **Petits textes illisibles en miniature (moyen).** Légendes des touches en Inter, panneaux « ALLÉE 01 », post-its, indications « Entrée » et « Clic », étiquettes de 07. Et « QI » en Fredoka Bold : la queue du Q est si courte qu'il se lit « a » dès 30 px (01, 04, logo 1). C'est le mot le plus affiché du jeu.
10. **Artefacts (mineur).** Fumées en sphères empilées (03, 05), enjoliveurs en demi-sphère miroir (05), tache verte au sol entre les pieds de Marco (05), halo blanc brûlé sous l'écran géant (01), pan gauche brûlé (06), étiquettes bleues (02).

## 2. Image par image

### 01_hall, le plan d'ouverture

À garder : l'idée du plan (portes du monte-charge, RITA géante au point de fuite avec son compteur, premier sous-titre, clavier en main) ; la baie en empilement de 1998, qui se lit tout de suite ; la brume beige du fond ; le sous-titre, net.

1. **Majeur.** Ce n'est pas l'aile du GDD 14.3 : pas de boulevard de 6 m, ni baie d'accueil, ni écran d'accueil, ni portique de QI au-dessus de chaque allée, ni chemins de câbles, ni boîtes de jonction. L'écran géant (14,5 m, à 32 m de la caméra) prend un tiers de la largeur de l'image (600 px). Au GDD, il fait environ 10 m à 47 m : avec le champ de 90° du jeu, il n'en prendrait que 11 %, et tenir le cadrage de la planche à cette distance demanderait un écran de près de 30 m, que la charpente ne peut pas porter. Le GDD 14.2 renvoie la taille « aux planches » : la planche promet un cadrage que le niveau ne peut pas tenir sans décision (section 4, point 10).
2. **Majeur.** Cadrage frontal, symétrique, en couloir : un point de fuite centré, deux murs de baies identiques, aucun premier plan hors du clavier, aucune action. Le fauteuil vide au milieu de l'allée bouche le point de fuite et renforce l'effet « liminal ».
3. **Majeur.** Compteur « 14 000 » : les segments allumés brûlent jusqu'à `#FEEBCC` (rose saumon), et la case de l'espace montre un 8 éteint presque aussi visible que les chiffres. À 480 px, on lit « 148 000 ». Le « QI » à côté se lit « aI ».
4. **Majeur.** Quatre longues lignes vertes au plafond (reflets de l'écran géant sur les rebords des bandes) : c'est le plus grand tracé vert de l'image, à l'endroit exact où courra la pensée.
5. **Majeur.** Écrans posés sur les baies éteints, gris à reflets : le hall paraît mort. Le GDD 8.1 veut l'écran allumé tant que la baie est intacte, et le GDD 9.1 des écrans qui grésillent au passage de la pensée.
6. **Moyen.** Valeurs : les néons (236 à 253) sont la zone la plus claire ; le visage de RITA ne se détache que par la teinte ; les deux lumières d'appoint placées sous l'écran géant brûlent sa lunette inférieure en un halo blanc-jaune.
7. **Moyen.** Montants du monte-charge à damier sur toute la hauteur, aux deux bords du cadre : l'élément le plus contrasté de l'image est au bord.
8. **Moyen.** Clavier tenu à plat comme un plateau, sans menace. Touches sans légendes visibles (la fiche veut l'AZERTY complet légendé). Post-it en italique synthétique, illisible en miniature. Gant en deux boudins, sans pouce lisible. Manche bleue hors palette.
9. **Moyen.** Moquette rendue sarcelle (`#819D95`) : elle prend le vert. Le GDD veut un faux plancher perforé et des dalles de moquette.
10. **Mineur.** Panneaux « ALLÉE 01 » gris sur gris, au mauvais format (« ALLÉE 2 » au GDD) ; bouteille de fontaine bleue, le bleu du Refroidissement ; pot en terre cuite.

### 02_coup, le coup de clavier

À garder : la diagonale du bras vers la baie ; les touches qui volent avec leurs légendes ; le cordon spiralé et sa fiche ; RITA qui regarde au fond ; les éclats et les puces. C'est la seule planche qui donne vraiment envie de jouer.

1. **Bloquant pour un ancrage.** Il manque la moitié de la recette du GDD 8.4 : pas de « −2 QI » (pilier 1), pas de lame qui jaillit de ses rails, pas de carte qui claque en deux, pas de barrette. Le butin se limite à quelques puces et des paillettes dorées.
2. **Majeur.** Le clavier se perd : il est au cœur du halo brûlé (moyenne `#EEC699`, cœur blanc), son contact avec la porte disparaît dans la lumière, et plus d'une centaine d'étincelles partent dans toutes les directions, vers la caméra comprise. Le GDD en compte 6 à 10 par coup, 40 au critique (8.4 et 22.8). En gris, l'image est une nappe claire uniforme.
3. **Majeur.** La manche bleu roi est la plus grande masse saturée de l'image : elle tire l'œil hors de l'impact, et elle est hors palette.
4. **Majeur.** Le verre de la porte se lit comme des traits de néon vert pâle (arêtes lumineuses, faces invisibles) : du vert qui n'est pas RITA, et un rendu de démo technique.
5. **Moyen.** Huit touches volent (« Ctrl », « Alt », « Suppr », « F4 », « Échap », R, Z, E), contre 1 à 3 par coup au GDD 8.4. Elles mêlent trois événements : la touche du critique (« Échap »), les raccourcis des paliers de série et des lettres au hasard. « Suppr » est presque invisible (gris pâle sur beige), « Échap » vire au rose, et ces deux-là ne font pas face à la caméra (GDD 8.5).
6. **Moyen.** Le tiers gauche est un pan beige plat, le flanc de la baie voisine. Les voyants de la baie frappée restent verts et roses : le rouge clignotant de l'état « étoilée » (GDD 8.1) ne se lit pas.
7. **Mineur.** Étiquettes bleues à gauche (triangle, autocollant) ; RITA coupée par le bord du cadre en haut à droite.

### 03_rita, les cinq états

À garder : les cinq états sur le même moniteur, le rafistolage progressif (post-it, scotch, fêlure, court-circuit), l'état « pixels », très réussi, et le foulard à carreaux de RITA, indice discret.

1. **Bloquant.** Seuils faux : « QI 400 · pixels » et « QI 40 · ASCII » contredisent le GDD 13.2 (pixels de 1 800 à 601, ASCII de 600 à 41, smiley à 40 et moins). Il faut les jalons du GDD : 14 000, 5 000, 1 800, 600, 40.
2. **Majeur.** En miniature, « polygones » ressemble à « haute définition » : c'est le même rendu doux avec un fil de fer lumineux par-dessus (`_build_rita(low=True)` et son modificateur Wireframe). Le GDD 13.2 veut des facettes plates, des sommets qui sautent et des cheveux en blocs, et le GDD 13.4 les fait faire par le shader d'écran. C'est l'un des deux modes de la v0.1.
3. **Majeur.** L'ASCII est illisible en petit : caractères trop fins et trop nombreux, le visage devient une tache.
4. **Moyen.** Le smiley est en gros pixels. Le GDD 13.2 veut « un simple smiley en phosphore : deux points et une courbe », donc un tracé net. Le bout de micro du casque est une bonne idée à garder.
5. **Moyen.** Composition de catalogue et confort : cinq écrans alignés de face sur une nappe qui couvre un tiers de l'image (un « mur » de damier, contre la fiche), tasse, calendrier, lumière chaude. C'est la planche la plus « cosy ». Le mur gris-bleu couvert de feuilles blanches vides fait décor provisoire.
6. **Moyen.** Le cathodique ne se lit pas : moniteurs vus de face sans leur caisson, pas de reflet net sur la dalle (la fiche le demande), vert plat. Rien ne montre l'écran géant tel qu'on le verra : pendu, avec son cordon et son compteur.
7. **Mineur.** Fumée en sphères empilées, étincelles coupées par le bord droit, disquettes bleue et verte.

### 04_interface, le HUD et le pot-de-vin

À garder : la famille d'interface (panneaux crème, contour d'encre épais, ombre portée franche, barre de titre à carreaux, touches de clavier, LCD de calculette, post-it d'objectif) est la meilleure trouvaille de la direction. Tout se lit à 480 px, la pastille « −2 QI » comprise. La disposition est celle du GDD 17.2 : cagnotte en haut à gauche, QI au centre avec le portrait et la jauge, objectif à droite, outils en bas au centre.

1. **Majeur.** Fenêtre d'offre : « Entrée » pour accepter, alors que le GDD fait maintenir F pendant 0,6 s avec un anneau ; « Clic » au lieu de « Clic gauche » ; pas de barre de temps de 10 s ; le trait rouge souligne « pour arrêter » au lieu du montant (GDD 17.4). Elle est posée à plat en 2D, alors que le GDD 12.2 la fait surgir dans le monde, à 1,8 m, un peu à gauche, inclinée vers le joueur.
2. **Majeur.** Le QI du HUD est en 7 segments verts, celui des portiques en rouge. La fiche et le GDD 17.1 le veulent rouge partout : deux codes pour le même chiffre.
3. **Majeur.** Le HUD du GDD 17.2 est incomplet : ni sac (en bas à droite), ni point de visée, ni sous-titres (panneau à onglet « RITA » au-dessus des outils), ni tampon de série sous le QI. La barre d'outils montre les paliers 2 et 3 débloqués, alors qu'au premier pot-de-vin seul le clavier est acheté.
4. **Moyen.** Les chiffres viennent d'un autre moment de la partie : 1 284,50 € et « Baies cassées : 12 / 40 », alors que l'offre de 5 € arrive juste après le premier critique (GDD 1.3), quand rien n'est encore vendu ; et le QI affiche 13 998, la valeur d'avant ce critique. Le LCD montre un 8 éteint dans la case vide de gauche, et l'euro est collé au nombre.
5. **Moyen.** Le bandeau du haut prend environ 14 % de la hauteur : il mange le plafond.
6. **Mineur.** Indications « Entrée » et « Clic » d'environ 10 px, illisibles. Même manche bleue, même clavier sans légendes, mêmes écrans de baie éteints et mêmes lignes vertes au plafond qu'en 01.

### 05_revendeur, Marco au crépuscule

À garder : Marco se lit en trois signes (casquette, moustache, manteau doublé de barrettes) ; le gag du manteau ; l'écran de RITA sur pylône au-dessus du parking ; les tours de refroidissement ; « J'ACHÈTE TOUT ! » et la plaque « OCCAZ 98 ».

1. **Majeur.** Le commerce du GDD 14.10 et 17.6 n'y est pas. Ni trappe latérale sous un tube néon (la planche ouvre les portes arrière), ni comptoir avec balance et caisse, ni panneau perforé où pendent les outils à vendre, ni tableau du cours de la barrette, ni « Contrat RITA » au pare-brise. Le lettrage diffère (« MARCO. PIÈCES D'OCCASION. ACHAT TOUT MATÉRIEL. PAIEMENT COMPTANT. » au GDD). Pour la v0.1, c'est le décor de la boutique.
2. **Majeur.** Marco est une figurine d'ébauche : mains en boules, ventre en sphère sous un marcel blanc qui se lit comme un ventre nu, tache sombre sur ce ventre. Manteau ouvert sur ce ventre, la pose évoque l'exhibitionniste plus que le vendeur à la sauvette, pour un jeu visé dès 12 ans (GDD 1.4). Le GDD (15.4, 22.8) le veut toujours au téléphone, un téléphone à clapet à la main.
3. **Majeur.** La vallée n'est qu'une bande de lumières vertes au ras de l'horizon : pas de profondeur, pas de ville noire (GDD 14.9), caméra à hauteur d'homme alors que le parking domine la vallée.
4. **Moyen.** Le rose du ciel envahit tout : camionnette rose pâle, lettrage rose sur crème illisible, asphalte violet. On perd le beige et le rouge de la palette. Aucun lampadaire au sodium dans le cadre (GDD 14.6).
5. **Moyen.** Camionnette très simple (une boîte), enjoliveurs en demi-sphère miroir. Les moniteurs de la palette, vus de face, se lisent comme des écrans plats, que la fiche interdit.
6. **Mineur.** Tache verte au sol entre les pieds de Marco ; fumée en boules ; prix du panneau « RACHAT » faux (carte 3D à 15 € au lieu de 6 €, barrette à 2 € au lieu de 0,20 €, puce à 0,40 € au lieu de 0,03 €, cuivre à 3 € le kilo au lieu de 0,60 €, GDD 4.2).

### 06_butin

À garder : le butin se lit très bien (carte 3D, barrette, puces dorées, cuivre, touches), les bulles de prix sont nettes, l'invite « E Ramasser » aussi.

1. **Moyen.** Prix faux : « +15 € », « +2 € » et « +0,40 € » pour la carte, la barrette et la puce, contre 6 €, 0,20 € et 0,03 € au GDD 4.2.
2. **Moyen.** Le faux plancher à trous noirs fait un motif très contrasté sur la moitié de l'image, plus présent que le butin. Il contredit aussi la moquette de 01 : le sol est à trancher.
3. **Moyen.** Plan produit statique ; poussières vertes dans tout le cadre, vert hors de RITA.
4. **Mineur.** Barrette à circuit bleu ; pan gauche brûlé.

### 07_outils, la vitrine « PRIX CASSÉS »

À garder : l'enseigne au S tombé (bon gag), la progression en marches, l'extincteur CO2 et la masse, qui se lisent bien.

1. **Majeur.** Les outils sont petits ; les piles de PC dominent l'image. Ce n'est pas encore une référence de silhouettes.
2. **Majeur.** Le clavier, l'outil qu'on voit à l'écran toute la v0.1, est posé à plat sur un boîtier, beige sur beige : la silhouette la plus faible des six.
3. **Majeur.** Mur bleu (panneau perforé éclairé en bleu) : la plus grande surface hors palette de la série.
4. **Moyen.** Les grenades IEM, des œufs couverts de petites touches, se lisent comme des boules à piques, et leur lueur est bleue.
5. **Moyen.** La hache est plantée dans le boîtier : on ne voit ni le tranchant ni le pic. Son manche est en bois verni, alors que la fiche interdit le bois (le GDD 22.5 écrit « manche en bois » : à trancher).
6. **Moyen.** Les afficheurs rouges montrent des nombres au hasard (90, 100, 200, 33...) qu'on prend pour des prix, et aucun vrai prix n'est affiché (GDD 4.6 : offert, 58 €, 370 €, 3 700 €, 18 000 €, 100 000 €).
7. **Mineur.** « PRIX CASSÉS » en rouge rosé (`#ECB3A7` mesuré) au lieu du rouge pizzeria ; robot chargé de détails, à l'œil orangé, alors que le GDD 3.1 fait passer l'œil d'un robot retourné au rouge des coups.

### 08_quartiers

À garder : les cinq idées sont fortes et lisibles (mur d'yeux verts, bandothèque, fontaines givrées, boule plasma, standard à fiches), et les étiquettes de couleur fonctionnent.

1. **Majeur.** Chaque bande est une monochromie : le beige et les néons blancs disparaissent (Mémoire toute orange, Voix toute rose), contre la règle de la fiche.
2. **Majeur.** La Vision a le vert de RITA : dans ce quartier, la pensée et le visage se noient dans le décor.
3. **Moyen.** Refroidissement pâle et brûlé ; rubans de la Mémoire qui se lisent comme des traits sombres ; Vision surchargée.
4. **Mineur.** Format en cinq bandes, différent des autres planches. Hors v0.1 : à reprendre avec les quartiers.

## 3. Logo par logo

### Piste 1 · PLASTIQUE
Forces : le titre est fait de la matière qu'on casse ; capitales d'environ 55 px en capsule, la plus lisible des quatre ; le Q fêlé et la pastille « −2 QI » racontent la boucle de jeu et s'animent bien.
1. **Majeur.** Beige sur beige : sans le voile sombre ajouté derrière, le titre disparaît sur les fonds de la direction (voir la ligne « sur beige » de la planche). Le contour ou l'ombre doivent faire partie du logo.
2. **Moyen.** Lettres bulles en Fredoka : lisibles mais génériques (beaucoup de jeux mobiles ont ce dessin), et identiques à l'interface : le logo n'a pas de lettrage propre.
3. **Moyen.** Les détails moulés (ouïes, baies de lecteur, bouton, « 66 ») disparaissent sous 600 px ; le post-it « NE PAS ÉTEINDRE » est illisible même en grand.
4. **Mineur.** RITA absente ; en petit, « −2 QI » se lit « −2 aI ».

### Piste 2 · ÉCRANS
Forces : le titre est écrit par RITA ; les écrans portent leur fond noir et tiennent sur tous les fonds ; elle s'anime toute seule.
1. **Majeur.** Lecture lettre à lettre, plus lente qu'un mot ; neuf écrans pour neuf lettres, donc des lettres d'environ 28 px en capsule.
2. **Moyen.** DejaVu Sans Mono n'a pas de caractère ; le clavier qui frappe le E est minuscule, et le E fêlé est la lettre la moins lisible.

### Piste 3 · LISTING
Forces : la plus singulière et la plus « 1998 » ; le papier est son propre fond ; la phrase « IL N'Y A PAS D'INTERRUPTEUR. » est la meilleure trouvaille des quatre pistes.
1. **Majeur.** Aucune énergie : pas de coup, pas de casse. Format d'environ 2,9:1, inadapté aux capsules (titre à 25 px, sous-titre à 8 px) et au logo de 2:1 du GDD 22.8.
2. **Moyen.** La bannière qui ondule, aux bandes en éventail, se lit comme un ruban de fête plus que comme du papier listing.

### Piste 4 · ACCUEIL
Forces : la seule piste avec le personnage et le conflit ; titre rouge sur crème très lisible sur tous les fonds ; dans la palette ; l'humour est immédiat (casque sur l'écran, sonnette).
1. **Moyen.** C'est une vignette, pas un logo : sous 300 px de large, le visage et la plaque « RITA » disparaissent, il faudra une version réduite.
2. **Moyen.** Inter Display Black, neutre : une enseigne d'entreprise efficace, sans signature.
3. **Mineur.** Comptoir horizontal et statique ; beaucoup d'éléments.

## 4. Ce que la fiche dit mal ou ne dit pas : les points que la bible doit trancher

Chaque point porte une recommandation. Quand le GDD dit autre chose, la bible tranche et le GDD suit.

**Technique Unity**
1. **Interface.** La fiche prévoit UI Toolkit ; le projet et le GDD 22.8 sont en uGUI et TextMeshPro. Recommandation : panneaux et touches en sprites 9 tranches (Image « Sliced »), carreaux en texture répétée (« Tiled »), ombre portée en sprite décalé, polices TMP SDF, tweens LitMotion en temps non mis à l'échelle. La fenêtre d'offre est un Canvas en espace monde (GDD 12.2).
2. **Afficheurs 7 segments.** Le GDD 22.8 prévoit un atlas de sprites TextMeshPro. Recommandation : plutôt une vraie police TTF (segments dessinés dans Blender, assemblés avec fontTools, déjà installé en version 4.57) convertie en police SDF TMP. Elle reste nette à toutes les tailles, du HUD au compteur de l'écran géant, et permet le défilement et le clignotement par caractère. Les segments éteints sont un second texte de « 8 », à 10 % au plus de l'allumé, jamais dans les espaces.
3. **Effets.** La fiche cite VFX Graph et le paquet Splines, absents du projet. Le GDD 22.8 a retenu le Particle System en pools : la bible le reprend. Cordons spiralés et bandes magnétiques en maillages faits dans Blender, ou LineRenderer.
4. **Lumière.** La fiche et le GDD 14.6 combinent lightmaps, Adaptive Probe Volumes et deux scénarios (hall allumé, hall éteint). Deux limites : les lightmaps ne suivent pas le mélange des scénarios d'APV, et ce mélange est global, pas rangée par rangée. Les baies dessinées par lots et tout ce qui casse ne reçoivent pas de lightmaps. Recommandation : éclairage indirect tout en APV, mélange des deux scénarios selon la part de rangées allumées ; l'extinction d'une rangée se lit par ses néons émissifs, la lumière non ombrée de son allée et ses voyants. Les « ombres colorées » de la fiche viennent de cet éclairage indirect : à valider dès le prototype.
5. **Post-traitement.** La fiche dit que le tonemapping Neutral d'URP « correspond » à la vue Khronos PBR Neutral des planches : ce n'est pas la même courbe. Et le seuil de bloom d'URP se règle en espace gamma : les réglages de Blender ne se recopient pas. Recommandation : une scène d'étalonnage (une baie, un écran, un compteur, une pastille), rendue dans Blender et capturée dans Unity côte à côte, avant toute production.
6. **Écran cathodique.** Un seul Shader Graph à modes sur la RenderTexture du visage (GDD 13.4). La v0.1 n'en utilise que deux, haute définition et facettes (GDD 22.8) : l'ancrage 03 les fixe en premier. Plus tard, l'ASCII se calcule par luminance dans un atlas DejaVu Sans Mono, pas dans une image faite à la main.
7. **Matière plastique.** Le GDD 22.8 a retenu le Shader Graph à bruit en coordonnées monde (jaunissement, crasse) pour tout ce qui est dessiné par lots. La bible fixe ses réglages et réserve les textures cuites de 512 à 1 024 px aux objets héros (clavier, outils, RITA, Marco).

**Le monde**
8. **La baie.** Cotes du GDD 8.1 et 14.2 : 0,6 m de large, 1,1 m de profondeur, 2,4 m hors tout, PC et écran compris, sous les chemins de câbles à 2,7 m. Porte vitrée, 6 lames avec leur carte, 2 ventilateurs en façade, colonne de voyants, PC posé dessus, écran ou imprimante. Recommandation : l'afficheur du PC montre le numéro de la baie dans sa rangée (01 à 18) et s'éteint avec elle ; il sert la chasse (« Je ne suis PAS dans la baie 12 », GDD 9.7). La bible fixe l'aspect de chaque état du GDD 8.1 (intacte, étoilée, ouverte, éventrée, vidée, éteinte, morte, gelée, en surchauffe, mouillée), et distingue le rouge clignotant de l'état « étoilée » du rouge de la surchauffe.
9. **Le sol.** La fiche dit moquette en dalles de 50 cm ; les planches montrent la moquette (01) ou un faux plancher à trous (06) ; le GDD 14.6 dit « faux plancher perforé et moquette en dalles », et 8.3 encore « caillebotis ». Recommandation : faux plancher en dalles de 60 cm (la trame d'un vrai faux plancher), moquette gris-bleu dans l'allée, une rangée de dalles perforées beiges devant chaque façade, où les touches tintent.
10. **L'écran géant et le plafond.** Repère : avec 90° de champ horizontal, la part de la largeur de l'image vaut à peu près la largeur de l'écran divisée par deux fois sa distance. Les 10 m du GDD, à 47 m du monte-charge, font 11 % ; la planche 01 en montre un tiers, ce qui demanderait près de 30 m. La charpente relevée à 14 m n'a la place que pour une coque d'environ 11 m au-dessus de la grille. Recommandation : viser 15 à 18 % de la largeur (une coque de 14 à 17 m), relever la charpente locale vers 16 à 18 m, et confier les gros plans à l'écran d'accueil. Second point : un faux plafond continu à 4,5 m (fiche, GDD 14.2) cacherait l'écran depuis le monte-charge, car à 47 m le regard qui rase ce plafond ne monte pas au-dessus d'environ 4,7 m. La planche 01 l'ouvre au-dessus de l'allée. Recommandation : pas de dalles de faux plafond dans l'aile, seulement des rangées de néons suspendues le long des allées sous la charpente peinte en beige ; les dalles restent au boulevard et au local technique. À vérifier sur une capture de la greybox avant de fixer la taille.
11. **La pensée et le budget de vert.** La fiche n'en parle pas. Recommandation : noyau blanc et halo vert, 1 à 2 m, traînée ; luminance au moins quatre fois celle des écrans des baies ; couleurs d'accessibilité blanc, jaune et magenta (GDD 21). Dans le hall, le vert ne vient que de l'écran de RITA, de la pensée, des écrans des baies à faible intensité et des voyants. Aucune ligne verte au plafond : rebords mats et neutres.
12. **La signalétique.** Le GDD 14.6 en donne le système (étiquette « B-04-18 », panneau « ALLÉE 2 », flèches au sol, autocollants « CHAUD » et « NE PAS ÉTEINDRE », bandeaux à damier). La bible fixe les tailles minimales : lisible à 10 m et en miniature.
13. **La variété dans le Hall Général** (40 minutes, le seul décor de la v0.1). Recommandation : bloc sud intact et clair ; barricade en surchauffe, rouge orangé et ondulante ; bloc nord blindé, néons qui grésillent ; rangées éteintes en flaques sombres ; lueur rose du crépuscule par la verrière après le dévoilement ; sol qui se couvre d'or et de verre.

**La couleur**
14. **Une couleur par sens.** Vert : RITA (visage, pensée, écrans, voyant « EN LIGNE »). Rouge pizzeria : frapper, refuser, perte de QI, accents de la signalétique. Jaune post-it : consignes et objectifs. Ambre : étincelles. Le GDD 17.2 fait monter les gains « en doré » : l'or `#F2B33D` de `style.py` doit entrer dans la palette, réservé à l'argent et au butin.
15. **Le QI.** La fiche et le GDD 17.1 le veulent en 7 segments rouges, la planche 04 le met en vert dans le HUD. La bible le redit pour le HUD : chiffres rouges, portrait et jauge en vert phosphore.
16. **Couleurs trop proches.** Rouge pizzeria `#D7263D`, 7 segments `#FF2A1A` et Voix `#FF3B4E` ; ambre de la Mémoire `#FFB000` et étincelles `#FFB43A` ; Vision `#7CFF6B`, le vert même de RITA. Recommandation : décaler les couleurs de la Vision, de la Mémoire et de la Voix, ou dire comment la pensée et l'interface restent lisibles dans ces quartiers. Et une règle d'émission pour que les rouges restent rouges après bloom.
17. **Les valeurs.** « Pas d'ombre bouchée » ne veut pas dire « pas de sombre ». Recommandation : sombres jusqu'à l'encre `#2A2723` (fentes, socles, dessous des chemins de câbles, vide de la charpente), 3 à 8 % de l'image sous 20 % de luminance ; le sujet est toujours la zone la plus contrastée ; test en miniature et en gris obligatoire.
18. **Les quartiers.** Recommandation : 60 % de beige et de blanc des néons, 30 % de couleur du quartier, 10 % d'accents ; jamais une monochromie comme dans 08.
19. **Les effets encore bleus.** Au GDD, la vague IEM (3.1, 4.6, 8.3) et le détendeur de « Givre profond » (22.5) ; dans `style.py`, la lueur de la grenade. Or au Hall Général, seul le vert de RITA colore la lumière. Recommandation : vague IEM en démagnétisation d'écran cathodique (blanc à franges colorées), détendeur en laiton, givre blanc crème.
20. **Les extérieurs.** Les teintes du ciel pour chaque étape (crépuscule rose et violet, violet profond, aube rose, GDD 14.8), en hexadécimal ; le sodium des lampadaires ; une règle pour que le premier plan garde sa couleur propre, le ciel n'étant qu'un contre-jour.

**Personnages, outils, interface**
21. **Les bras.** Le GDD (7.1, 22.8) a choisi le bleu de travail des planches ; la key art était en orange. Recommandation : l'ajouter à la palette, plus sombre et moins saturé que le `#2C4A8C` des planches, avec une bande réfléchissante ; gant jaune au pouce lisible.
22. **Le bois.** La portée exacte de l'interdit, puisque le GDD 22.5 donne à la hache un « manche en bois », que l'amélioration « Manche en fibre » de la masse suppose un autre manche au départ, et que le parking a des palettes. Recommandation : manches en fibre de verre ou en tube d'acier peint, de couleurs qui distinguent la hache de la masse ; palettes tolérées dehors.
23. **Marco.** Une planche de modèle : proportions, tenue (sous le manteau ouvert, une chemise ou un polo, pas de marcel), couleurs, téléphone à clapet, pose, et sa couleur de sous-titres (GDD 17.2).
24. **RITA.** Une seule tête, celle des planches ; les expressions du GDD 13.4 (sourire, inquiétude, sueur, cri, vexée, marchande) ; l'aspect des cinq états et du rafistolage par palier ; l'aspect par palier de ses fenêtres, que le GDD 17.4 décrit maintenant dans la direction B.
25. **La typographie.** Le GDD (17.1, 22.8) suit la fiche : Fredoka Bold pour l'interface et les sous-titres, Inter seulement pour les légendes des touches. La raison donnée par la fiche (Inter épaissi perd la barre du A) est propre à Blender : dans Unity, les TTF Inter du projet n'ont pas ce défaut. Recommandation : garder Fredoka, mais tester des sous-titres de deux lignes aux trois tailles du GDD 21, et prévoir une option de police simple (Inter SemiBold) pour les sous-titres. Fixer des tailles minimales à 1080p. Pour « QI », un logotype dessiné ou un Q à queue franche (une police OFL modifiée doit changer de nom).
26. **Le HUD.** Le GDD 17.2 fixe la disposition, que 04 suit déjà. Restent à dessiner : le sac et sa jauge par famille, le tampon de série et sa jauge de 25 s, la jauge de QI. Recommandation pour celle-ci : un segment égal par jalon (Hall Général, cinq quartiers, salle zéro), rempli selon la progression de l'étape ; sur une échelle linéaire, les jalons de 1 800 à 3 s'entasseraient dans le dernier huitième. Plus les pictogrammes Lucide, la planchette de la boutique et la carte polaroïd (GDD 17.6).
27. **Le logo et le nom Steam** (« FORCE QUIT » ou « FORCE QUIT RITA », GDD 1.6) : choix de l'utilisateur, à lui présenter avec le logo, au format 2:1 du GDD 22.8 (2 048 × 1 024, fond transparent).

## 5. Les images d'ancrage

### Le choix

Le choix par défaut est gardé : 01_hall, 03_rita, 02_coup, 07_outils, 04_interface, 05_revendeur. Ce sont les six familles d'assets de la v0.1 (hall, RITA, frappe et effets, outils, interface, parking et Marco).
- **06_butin** n'est pas un ancrage. Son butin entre dans 02 (lame, demi-cartes, puces, broches, barrette, qui giclent comme en jeu) et dans 04 (une carte graphique parmi les quatre baies du premier critique ; il y en a une baie sur vingt au Hall Général).
- **08_quartiers** n'est pas un ancrage : les quartiers ne sont pas dans la v0.1. La planche reste une référence d'intention pour les règles de lumière des quartiers.

Les ancrages se font par paires, dans cet ordre. Les objets communs se modélisent une fois.
- **01_hall et 03_rita** partagent : l'écran cathodique (géant et d'accueil, même modèle), le visage et le shader d'écran, le module du compteur 7 segments, la baie du kit et son dessus, le décor du hall, les post-its et le scotch.
- **02_coup et 07_outils** partagent : le clavier (légendes, cordon, fiche, post-it), les touches, le bras et le gant, les étincelles et les éclats, la lumière du hall. 02 reprend aussi de 01 la baie et l'écran d'accueil.
- **04_interface et 05_revendeur** partagent : le kit d'interface (panneaux, touches, LCD, post-it, tampons, polaroïd), la cagnotte et le sac (qui restent affichés dans la boutique), les sous-titres de RITA et de Marco. 04 reprend l'allée de 01 ; 05 reprend les outils de 07 et l'édicule du monte-charge de 01.

### Règles communes aux six ancrages

- Un module à vous (par exemple `Tools/Blender/anchors/ancre.py`) importe `style.py` et remplace ce qu'il faut, sans toucher aux fichiers existants : `S.BAIE_W = 0.6`, `S.BAIE_D = 1.1` et des hauteurs pour 2,4 m hors tout ; matériau des segments éteints ; rebords de plafond mats et neutres ; moquette ; couleur de la manche selon la bible.
- Vue subjective : yeux à 1,62 m, champ horizontal de 90° (objectif de 18 mm pour un capteur de 36 mm), sans roulis. Planches d'objets (03, 07) en 35 à 50 mm.
- Mêmes réglages de rendu et de post-traitement pour les six (vue Khronos PBR Neutral, bloom, vignette, brume) ; rendu final en 1 920 × 1 080 à 100 %, par `render.sh` seulement, un rendu à la fois.
- Avant de livrer : contrôle à 480 × 270 et en niveaux de gris. Le sujet est la zone la plus contrastée ; 3 à 8 % des pixels sous 20 % de luminance ; rien de brûlé hors des émissifs.
- Le vert ne vient que de RITA, de ses écrans et de la pensée ; les néons restent blancs (`#F4F7E8`).
- Textes en français, sans faute, espace avant « € », « : », « ! » et « ? » ; chiffres tirés du GDD (seuils, prix, économie, touches) ; polices selon la bible.
- Tout objet montré existe au GDD 22.8 ; sinon, il est signalé comme ajout.
- Les corrections sont dans l'ordre : si le temps manque, s'arrêter là et noter ce qui reste.

### 01_hall : le hall et sa lumière

- **Image de départ** : `01_hall.png` (scène `01_hall.py`).
- **Ce qu'il fixe** : le Hall Général vu à la sortie du monte-charge, plan d'ouverture de la v0.1. Le kit de baie aux cotes du GDD, vivante ; le sol, le plafond et les néons ; les chemins de câbles et la pensée ; la signalétique ; les portiques et l'écran géant de RITA avec son compteur ; le budget de vert ; la structure des valeurs ; la pose de repos du clavier et des bras.
- **Corrections, dans l'ordre** :
  1. Cotes et caméra du GDD : sortie du monte-charge dans l'axe de l'allée 2, boulevard sud de 6 m devant, baies de 0,6 × 1,1 m et 2,4 m hors tout avec la façade du GDD 8.1 (6 lames, 2 ventilateurs, colonne de voyants), rangées de 18 baies, allées de 2,8 m, transversales de 3 m. Caméra décalée d'environ 0,5 m à droite et tournée de 5° pour casser la symétrie.
  2. Premier plan à droite : la baie d'accueil à 3 m (enseigne « RITA à votre service ») et l'écran d'accueil où RITA dit « Bonjour… » en gros plan. Au fond, l'écran géant au-dessus de la grille nord, à environ 47 m, à la taille que retient la bible (recommandation : 15 à 18 % de la largeur de l'image) ; plafond ouvert au-dessus de l'allée pour qu'on le voie en entier ; noter taille, hauteur et charpente pour la bible et le GDD 14.2. Retirer le fauteuil de l'axe.
  3. Compteurs : un portique 7 segments rouge au-dessus de chaque allée visible, plus l'afficheur sous l'écran géant ; vérifier depuis la caméra que les portiques des allées 5 et 8, dans l'axe, ne coupent pas le visage. Segments allumés `#FF2A1A` qui restent rouges après bloom (émission modérée), aucun segment dans l'espace de « 14 000 », segments éteints à 10 % au plus ; « QI » lisible.
  4. La chasse visible : chemins de câbles à 2,7 m au-dessus des rangées, boîtes de jonction au bout sud des rangées, et la pensée (noyau blanc, halo vert, traînée de 2 m) qui file vers le fond dans le chemin de gauche ; les écrans des baies qu'elle longe grésillent.
  5. Vert sous contrôle : rebords du plafond mats et neutres (plus de lignes vertes) ; écrans des baies allumés en terminal vert faible, à 25 % au plus de la pensée ; colonnes de voyants verts ; néons blancs.
  6. Valeurs : fentes, socles, dessous des chemins de câbles et vide de la charpente à l'encre (`#2A2723` à `#3F3B34`) ; baisser d'un tiers les deux lumières sous l'écran géant ; RITA doit être la zone la plus contrastée, devant les néons.
  7. Sol du GDD : faux plancher en dalles de 60 cm, moquette gris-bleu `#5C6B7A` dans l'allée (vérifier qu'elle ne vire pas au sarcelle), une rangée de dalles perforées beiges devant chaque façade.
  8. Monte-charge et signalétique : vantaux plus ouverts, chants à damier réduits à une bande de 6 cm ; panneau « ALLÉE 2 » et étiquettes « B-04-01 » lisibles à 480 px ; fontaine à bouteille incolore et plante contre les baies.
  9. Bras et clavier au repos : clavier tenu par son bout droit, incliné de 35 à 45°, légendes AZERTY visibles, Échap rouge, post-it en Fredoka droite lisible ; manche et gant selon la bible.

### 03_rita : son écran et ses états

- **Image de départ** : `03_rita.png` (scène `03_rita.py`), avec l'écran géant de `01_hall.py`.
- **Ce qu'il fixe** : RITA telle que la production la fabrique. Le moniteur cathodique (même modèle pour l'écran d'accueil et l'écran géant), le shader d'écran (balayage, verre bombé, reflet, vignettage, halo) et ses modes, les cinq états aux seuils du GDD, les expressions, le rafistolage progressif, le module du compteur. Les deux modes de la v0.1, haute définition et facettes, passent en premier.
- **Corrections, dans l'ordre** :
  1. Seuils et textes du GDD : « QI 14 000 · haute définition », « QI 5 000 · polygones », « QI 1 800 · pixels », « QI 600 · ASCII », « QI 40 · smiley » ; plaques crème à texte d'encre, sans bordure à damier, lisibles à 480 px.
  2. Polygones, comme le fera le shader (GDD 13.4) : l'image haute définition découpée en grands triangles d'une seule teinte chacun (une vingtaine sur la largeur du visage, par exemple en traitant l'image du visage avec numpy), trois à cinq niveaux de vert, quelques sommets décalés, cheveux en blocs ; plus de fil de fer lumineux. À 320 px, l'état doit se distinguer de la haute définition.
  3. ASCII : grille d'environ 28 × 20 caractères DejaVu Sans Mono, gras, choisis par luminance depuis l'image haute définition, comme le fera le shader ; yeux et bouche en gros signes ; lisible à 320 px.
  4. Smiley : tracé net en phosphore, deux points et une courbe, sans gros pixels ; garder le bout de micro.
  5. Une expression du GDD 13.4 par écran : sourire (haute définition), inquiétude (polygones), sueur (pixels), cri (ASCII).
  6. Verre : dalle bombée avec un reflet net de néon, fond du tube vert très sombre (`#0E1A10`), balayage visible à 100 % sans moiré à 50 %, halo léger ; moniteurs en trois quarts pour montrer le caisson.
  7. Support et fond : les cinq moniteurs posés sur cinq baies du kit, dans une allée du hall floue sous les néons ; plus de nappe, de liège, de tasse, de calendrier ni de feuilles vides ; le damier seulement en bandeau de 6 cm sur les baies.
  8. Au fond de l'allée, l'écran géant pendu à la charpente, avec son cordon spiralé et son afficheur rouge (le même module que dans 01) : le même moniteur à l'échelle.
  9. Fumée du court-circuit en cartes douces ou supprimée ; étincelles entières dans le cadre.

### 02_coup : la frappe, les effets, le butin qui gicle

- **Image de départ** : `02_coup.png` de 14 h 32 (scène `02_coup.py`, modifiée depuis : partir du script et vérifier).
- **Ce qu'il fixe** : le troisième coup sur la baie d'accueil (GDD 1.3 et 17.8), 0,3 s après le deuxième. Clavier et bras en action, pluie de verre, lame éjectée et carte qui claque, touches qui volent lettre face caméra, étincelles ambrées, butin qui gicle, « −2 QI », réaction de RITA, portique qui passe à « 13 998 ». Il fixe les couleurs, tailles et quantités des effets du coup ordinaire, celui qu'on voit le plus.
- **Corrections, dans l'ordre** :
  1. Recette du GDD 8.4 pour une lame éjectée : la lame du haut qui jaillit de ses rails, sa carte qui casse en deux, des puces noires à broches dorées, 25 à 40 confettis de broches, une barrette ; la pastille « −2 QI » (blanc sur rouge pizzeria, contour d'encre) qui jaillit du point d'impact.
  2. Lisibilité du clavier : silhouette contre l'intérieur sombre de la baie ouverte, au contact de la lame ; petit éclair blanc au contact ; halo et bloom réduits de moitié ; 6 à 10 étincelles ambrées étirées (GDD 22.8), en éventail vers le haut et le fond, aucune vers la caméra ; la pluie de verre du deuxième coup encore en l'air.
  3. Touches : 1 à 3 (GDD 8.4), lettres AZERTY ordinaires, légendes à l'encre sur beige (contraste d'au moins 4,5:1), face caméra au sommet de leur course, dont une tout près de l'objectif ; ni « Échap » (réservée au critique, elle va dans 04) ni raccourcis de série.
  4. Verre de porte incolore, aux faces visibles, avec reflets et fissures blanches ; le vert est réservé aux éclats d'écran cathodique.
  5. Bras selon la bible : manche sur 12 % de l'image au plus, gant au pouce lisible ; clavier aux légendes AZERTY.
  6. Cadre : la baie d'accueil de trois quarts, son enseigne « RITA à votre service », voyants rouges qui clignotent ; à droite, l'écran d'accueil où RITA réagit en gros plan, inquiète ; à gauche, l'allée 2 qui file vers l'écran géant entier au point de fuite, sous le portique qui passe à « 13 998 ». Plus de pan beige plat à gauche.
  7. Retirer les étiquettes bleues ; damier en bandeau de 6 cm.

### 07_outils : silhouettes et matières des outils

- **Image de départ** : `07_outils.png` (scène `07_outils.py`).
- **Ce qu'il fixe** : les six outils à la même échelle, sous la lumière du hall. Silhouettes distinctes à 320 px, matières (ABS beige, acier peint rouge, fibre de verre, acier forgé, caoutchouc), prix et numéros de palier, et le niveau de détail des trois outils de la v0.1 (clavier, extincteur, hache).
- **Corrections, dans l'ordre** :
  1. Outils deux fois plus gros : piles réduites à un ou deux boîtiers bas (la marche se lit par l'étiquette numérotée), caméra plus basse et plus proche (35 à 50 mm), outils sur au moins 45 % de la hauteur de l'image.
  2. Clavier debout sur un chevalet à 65°, AZERTY légendé, Échap rouge, cordon spiralé et fiche, post-it ; silhouette de plaque nette.
  3. Hache : fer rouge entier visible (tranchant poli et pic), manche selon la bible (fibre de verre recommandée, d'une autre couleur que celui de la masse) ; lisible comme une hache d'incendie à 320 px.
  4. Grenade IEM : cinq couronnes de six grosses touches, cuillère et goupille à anneau bien détachées, allumeur sombre ; lueur selon la bible, pas bleue ; une grenade devant, deux derrière.
  5. Fond : panneau perforé beige (celui de la camionnette de Marco) ou façades de baies floues, plus aucun bleu ; une seule frise à damier ; enseigne « PRIX CASSÉS », S tombé, en rouge `#D7263D` franc.
  6. Prix du GDD 4.6 sur les étiquettes : « OFFERT », « 58 € », « 370 € », « 3 700 € », « 18 000 € », « 100 000 € » ; touches 1 à 6, le même modèle que la barre d'outils du HUD ; afficheurs des boîtiers éteints ou au numéro du palier.
  7. Robot retourné simplifié (corps-boîte, un œil rouge, le rouge des coups du GDD 3.1, deux pinces), post-it « À MOI » lisible ; masse au manche plus épais.
  8. Lumière du hall (néons blancs, rebond beige), pour juger les matières comme en jeu. Si le temps le permet, à côté du clavier, sa variante « Touches renforcées » à touches de métal (GDD 22.5).

### 04_interface : HUD, pot-de-vin, critique

- **Image de départ** : `04_interface.png` (scène `04_interface.py`).
- **Ce qu'il fixe** : le HUD de la v0.1 et la fenêtre de pot-de-vin juste après le premier critique, en B-04-18 (GDD 1.3 et 9.3). Le HUD complet du GDD 17.2 ; le kit d'interface (panneau, contour, ombre, rayons, barre à carreaux, touches, LCD, 7 segments, post-it, tampon) ; les couleurs par rôle ; les polices et les tailles minimales ; l'intégration sur la 3D ; la recette du critique. La boutique se fixe dans 05 avec ce même kit.
- **Corrections, dans l'ordre** :
  1. HUD complet du GDD 17.2 : cagnotte, QI et objectif à leur place actuelle ; sac en bas à droite (« 0,7 / 25 kg », jauge par famille et pictogrammes Lucide) ; point de visée au centre ; panneau de sous-titres à onglet « RITA » au-dessus des outils ; tampon « SÉRIE ×1 » et sa jauge de 25 s sous le QI ; barre d'outils avec le seul clavier débloqué, les paliers 2 à 6 sous cadenas.
  2. Fenêtre d'offre du GDD 12.2 et 17.4 : dans le monde, à 1,8 m, un peu à gauche, inclinée vers le joueur, sans couvrir le centre ; « 5 € » souligné de rouge ; [Accepter] avec « Maintenir F » et son anneau, [Frapper] avec « Clic gauche » ; barre de temps de 10 s ; portrait à l'expression « marchande ».
  3. Chiffres du moment : QI 13 961 en 7 segments rouges, chiffres changés qui clignotent ; pastille « −37 QI » 1,6 fois plus grosse, tampon « CRITIQUE » et « ×1 » ; cagnotte à 0,00 € (rien n'est encore vendu), sans 8 fantôme dans les cases vides ; objectif au format du GDD 17.2, juste pour ce moment (une baie éteinte sur les 329 de l'aile).
  4. Bandeau du haut ramené à 9 % de la hauteur au plus, marges de 32 px, rien au-dessus du point de fuite : l'écran géant reste visible.
  5. Tailles minimales à 1080p : texte courant 22 px, indications de touche 16 px, chiffres 28 px ; contrôle à 480 px.
  6. Décor : l'allée 2 de 01, vue de son bout nord ; B-04-18 et ses trois voisines éclatées, verre et or au sol, une carte graphique parmi le butin, « Échap » qui s'envole ; clavier et bras de 01. Si le temps le permet, au fond, la barricade en surchauffe devant le sas de l'allée 5.

### 05_revendeur : Marco, la camionnette, le parking au crépuscule

- **Image de départ** : `05_revendeur.png` (scène `05_revendeur.py`).
- **Ce qu'il fixe** : le parking et le commerce de Marco au départ (GDD 14.10, 17.6). Marco (modèle de référence, couleurs, proportions, pose), la camionnette et sa trappe-comptoir, le panneau perforé des outils, la planchette de la boutique, les lampadaires au sodium, la vallée et la ville éteinte, les teintes du ciel au crépuscule.
- **Corrections, dans l'ordre** :
  1. Camionnette du GDD 14.10 : blanche fatiguée, trappe latérale ouverte sous un tube néon, comptoir avec balance et caisse, panneau perforé beige avec l'extincteur et la hache à vendre (et des emplacements verrouillés à post-it), tableau blanc « Cours de la barrette » à la courbe qui baisse, « Contrat RITA » au pare-brise ; lettrage peint à la main « MARCO · PIÈCES D'OCCASION · ACHAT TOUT MATÉRIEL · PAIEMENT COMPTANT », rouge pizzeria cerné de crème, lisible à 480 px ; jantes mates.
  2. Marco refait : sous le long manteau ouvert doublé de barrettes (GDD 22.8), une chemise ou un polo, plus de marcel ni de ventre en sphère ; mains en moufle avec un pouce ; téléphone à clapet à l'oreille, barrette dans l'autre main, accoudé au comptoir de trois quarts ; casquette, moustache et lunettes noires gardées ; sa couleur de sous-titres selon la bible.
  3. Caméra plus haute, au bord du parking, au-dessus de la vallée, en trois plans : toits de halls proches aux fenêtres vertes ; vallée de dizaines de halls et quatre ou cinq tours à la vapeur rosée ; crête lointaine avec la ville noire et quelques lueurs. La vallée occupe au moins 25 % de l'image.
  4. Ciel aux teintes de la bible, mais premier plan éclairé par le lampadaire au sodium et le néon de la trappe : la camionnette reste crème, le beige et le rouge restent ceux de la palette.
  5. Parking du GDD 14.4 : un ou deux des quatre lampadaires, la clôture, la guérite vide, des cônes, des palettes, la benne, et l'édicule du monte-charge aux chants à damier de 01 ; moniteurs de la palette en trois quarts, caisson visible.
  6. Planchette de la boutique posée sur le comptoir (onglet « OUTILS », polaroïd « Extincteur · 58 € », tampon « ACHETER »), faite avec le kit d'interface de 04 ; invite « E Parler ».
  7. Nettoyage : tache verte au sol, fumée en boules, prix du panneau alignés sur le GDD 4.2.

## 6. Notes pour le logo final

- **Piste 1 · PLASTIQUE** : le meilleur logo pur. La matière du jeu, très lisible en capsule, bien animable (Q fêlé, I en tour à bouton). À corriger : contour d'encre intégré au logo, lettrage retouché pour sortir du dessin bulle générique, détails réservés aux grands formats, Q à queue franche.
- **Piste 2 · ÉCRANS** : la plus proche de RITA et la plus robuste sur fond quelconque, mais lente à lire. À garder pour un titre animé (menu, chargement) ou pour une icône (un seul écran).
- **Piste 3 · LISTING** : la plus singulière mais sans énergie, et trop large pour les capsules et pour le format 2:1. À garder : la phrase « IL N'Y A PAS D'INTERRUPTEUR. » comme accroche, et le papier listing dans le jeu.
- **Piste 4 · ACCUEIL** : la meilleure image de page Steam (personnage, conflit, titre rouge très lisible), mais une vignette, pas un logo. À garder comme base de composition pour la capsule et la key art de la direction B.
- **Proposition** : reprendre l'idée du logo de la key art (GDD 1.6 : « FORCE QUIT » suivi d'une touche Entrée rouge « RITA ») avec les lettres en plastique de la piste 1, cernées d'encre, et le Q fêlé pour l'animation, au format 2:1 du GDD 22.8. Le gag du raccourci clavier y reste, le nom « FORCE QUIT RITA » se lit d'un bloc, et le rouge pizzeria y garde sa place. Icône : le I en tour à bouton de la piste 1, ou l'écran de RITA en smiley. Le choix du nom Steam revient à l'utilisateur.

## Verdict

La direction B est la bonne et son interface est déjà une identité, mais aucune planche ne peut encore servir de référence : les six ancrages doivent ramener la chasse, l'énergie de la casse, un vrai contraste de valeurs et les cotes, chiffres et textes du GDD avant que la production ne s'en serve.
