# FORCE QUIT : le modèle économique

Document produit par `model.py` (`python3 -I model.py --ecrire`). Ne pas le retoucher à la main : changer les constantes du script, relancer. Les montants sont en euros (le même nombre en dollars en anglais) ; le jeu les stocke en centimes entiers. Le GDD (`Docs/GDD.md`) fait foi pour le design ; ce document donne les chiffres. Date de la simulation : 2026-12-02.

**Bilan des contrôles : 28 tenus sur 44.** Ne tiennent pas : Moyen, un achat voulu à 3 min de jeu au plus : part du temps (86 %) ; Moyen, pas de mur : l'achat voulu le plus proche jamais à plus de 3 min (7,7 min) ; Moyen, pas de creux (rien d'intéressant à acheter) (16 min en tout, 8 min d'affilée au plus) ; Moyen, écart entre deux achats : 90 % sous 4 min (médiane 2,5 min, 90 % sous 6,6 min) ; Rapide, un achat voulu à 3 min de jeu au plus : part du temps (82 %) ; Rapide, pas de mur : l'achat voulu le plus proche jamais à plus de 3 min (6,8 min) ; Rapide, pas de creux (rien d'intéressant à acheter) (26 min en tout, 9 min d'affilée au plus) ; Rapide, écart entre deux achats : 90 % sous 4 min (médiane 2,2 min, 90 % sous 6,2 min) ; Lent, un achat voulu à 3 min de jeu au plus : part du temps (83 %) ; Lent, pas de mur : l'achat voulu le plus proche jamais à plus de 3 min (9,1 min) ; Lent, pas de creux (rien d'intéressant à acheter) (17 min en tout, 9 min d'affilée au plus) ; Lent, écart entre deux achats : 90 % sous 4 min (médiane 3 min, 90 % sous 8,3 min) ; Accepte tout, un achat voulu à 3 min de jeu au plus : part du temps (49 %) ; Accepte tout, pas de mur : l'achat voulu le plus proche jamais à plus de 3 min (12,6 min) ; Accepte tout, pas de creux (rien d'intéressant à acheter) (105 min en tout, 29 min d'affilée au plus) ; Accepte tout, écart entre deux achats : 90 % sous 4 min (médiane 3,3 min, 90 % sous 8,4 min). Le détail est dans la section 3.

## 1. Hypothèses

- Unité : l'euro en français, le dollar en anglais, avec les mêmes nombres ; une option force l'un ou l'autre. Le jeu stocke l'argent en centimes entiers : le porte-monnaie en `long`, les prix en `int`.
- Un joueur simulé par pas de 2 s, de la sortie du monte-charge à la fin principale. Il frappe, traque la pensée de RITA, ramasse, revend chez Marco et achète. Une graine aléatoire fixe (1) rend les parties reproductibles ; 30 graines mesurent la dispersion.
- Parcours : le Hall Général (son aile sud-est : 3 blocs de 6 rangées de 18 baies, toutes à éteindre, puis le Guichet), les cinq quartiers dans l'ordre choisi (4 secteurs et un cœur chacun), un niveau du dessous après chacun des quatre premiers (il s'ouvre à la chute du quartier, sans badge), puis la salle zéro. Ordre par défaut : Refroidissement, Vision, Mémoire, Énergie, Voix. La difficulté et la valeur suivent le rang d'attaque, pas le nom du quartier ; l'ordre ne joue que par les effets des chutes (les robots attendent la Vision) : les 120 ordres possibles finissent tous entre 4 et 6 h.
- Une baie de base : 1 porte vitrée (2 PV), 6 lames (1 PV), 6 cartes (claquent avec leur lame), 2 ventilateurs (0,5 PV), soit 9 PV, environ 1,23 € et 1,13 kg de butin au bloc sud du Hall Général. Bloc centre : PV ×3, valeur ×2 ; bloc nord (baies blindées) : PV ×6, valeur ×3,5. Le prix au kilo de la ferraille suit la racine carrée de la valeur de la zone ; les composants portent le reste.
- Une jauge de rangées à éteindre par secteur ; une baie compte quand elle est éteinte ; une baie morte bloque la pensée tout de suite mais ne compte qu'une fois vidée (elle garde une part de ses PV). Un critique dans le secteur ouvre l'armoire ; à la fin, le cœur vaut un nombre de baies, puis un dernier critique fait tomber la zone. Dans le Hall Général, une rangée épargnée sort de la jauge du bloc.
- Objets de quartier : Marco vend trois objets propres à chaque quartier dès l'entrée dans ce quartier (deux qui accélèrent le travail, un qui augmente la valeur du butin, seulement dans ce quartier), à 2 à 3 min de revenu de la demi-ère où le quartier est attaqué. La vitrine de Marco (6 apparences d'outils, sans effet) ouvre à l'entrée dans le 4e quartier : le joueur y dépense ce qui dépasse le prix du prochain outil ou badge.
- Temps d'une baie = (coups + déplacement) × habileté × chaleur × (1 + défenses) + ramassage. La masse avance d'une baie par coup, pas par baie cassée : son onde rend les déplacements moins nombreux. Une baie morte (arrachée, grenade) garde une part de ses PV.
- Arracher une rangée à la hache : trancher son faisceau (4 fois les PV d'une baie) puis tirer 5 s. Ce geste domine au 1er quartier et s'efface quand les faisceaux deviennent trop épais pour la hache.
- Grenades IEM : rechargées au comptoir de Marco seulement (pas d'explosifs dans les tubes). Le joueur fait l'aller-retour quand le temps gagné dépasse le trajet ; la Fabrique supprime ce trajet.
- Chasse : une occasion toutes les 20 s de travail, saisie avec une probabilité propre au profil ; temps de chasse selon la zone, le QI, les améliorations et l'avancement du secteur. Un critique fait éclater la baie de la pensée et les trois baies voisines de sa rangée : 4 baies de jauge, et le butin de 3 baies (les cartes grillées ne valent rien), multiplié par la série et le Contrat collector.
- QI : 14 000 au départ, un jalon par zone tombée (9 000, 5 000, 1 800, 600, 180, 40, 3). Dans une étape, QI = jalon suivant + écart × max(0,1 ; e^(-points / P0)) ; points : 1 par lame, 2 par baie, 10 × série par critique, 150 par secteur. P0 est réglé pour que le travail d'une étape mange 70 % de l'écart.
- Règle d'achat : outils et badges dès que possible ; une amélioration si elle se rembourse en 60 min au plus (gain moyen de rythme d'argent et de jauge). Le joueur épargne quand le prochain outil ou badge est à moins de 3 min de revenu. Il va chez Marco quand son sac est plein ou dès qu'il peut payer ce qu'il veut.
- Prix : revenu par minute du joueur moyen dans l'ère de l'objet × un nombre de minutes, arrondi à deux chiffres significatifs (au demi-euro sous 10 €). Les objets débloqués par la chute d'un quartier sont indexés sur le rang de cette chute, les objets de quartier sur le rang du quartier. Les indices d'ère sont recalculés par `--calibrer`.
- Offres de RITA : la première au bout de 90 s (5 €), puis toutes les 2 à 4 min de travail. Montant = revenu des 5 dernières minutes × durée × tentation (1,1 à 1,3), faussé par son QI. La pause d'un pot-de-vin ou d'un troc ne court que dans le hall de l'accord (en sortir la gèle) : pas d'aller-retour chez Marco pendant la pause. Coût caché : chaque rangée épargnée (épargne, remise, et une par crédit) reste allumée et nourrit la réserve : +8 % de PV aux niveaux du dessous, +2,5 % de temps de chasse partout (+5 % de plus en bas) et un verrou de plus (une chasse) dans la salle zéro toutes les 2 rangées. La chute de la Mémoire efface les promesses et les dettes, pas les rangées allumées : elles nourrissent la réserve jusqu'à ce que le joueur les casse, ce qui n'est plus une trahison.
- Profils : moyen, rapide (habileté ×0,92, chasse ×0,85, 82 % de réussite), lent (×1,15, ×1,2, 62 %), et « accepte tout » (le moyen qui dit oui à chaque offre). Le temps « oisif » (5 à 12 %) couvre l'exploration, les menus et les hésitations.
- Affichage : deux décimales sous 100 €, entiers jusqu'au million, puis « 1,25 M€ » (« $1.25 M » en anglais). Jamais de notation scientifique.

## 2. Jalons simulés

| Jalon | Cible | Moyen | Rapide | Lent | Accepte tout |
|---|---|---|---|---|---|
| Première vente à Marco | — | 0h02 | 0h02 | 0h03 | 0h02 |
| Premier achat | — | 0h02 | 0h02 | 0h03 | 0h02 |
| Extincteur (palier 2), premier nouvel outil | < 15 min | 0h11 | 0h08 | 0h13 | 0h09 |
| Hache (palier 3) | 30 min environ (25 à 40) | 0h36 | 0h34 | 0h43 | 0h24 |
| Chute du Hall Général (le Guichet) | 40 min environ (35 à 45) | 0h38 | 0h32 | 0h45 | 0h42 |
| Chute du 1er quartier | +45 min environ | 1h16 | 1h04 | 1h31 | 1h29 |
| Masse (palier 4) | après le 1er quartier | 1h22 | 1h07 | 1h38 | 1h30 |
| Niveau −1 terminé | — | 1h23 | 1h10 | 1h40 | 1h35 |
| Chute du 2e quartier | +45 min environ | 2h01 | 1h43 | 2h25 | 2h21 |
| Robots retournés (palier 5) | 2 h environ | 2h10 | 1h46 | 2h45 | 2h22 |
| Niveau −2 terminé | — | 2h08 | 1h49 | 2h33 | 2h26 |
| Chute du 3e quartier | +45 min environ | 2h47 | 2h24 | 3h20 | 3h20 |
| Grenades IEM (palier 6) | après le 3e quartier | 2h56 | 2h29 | 3h30 | 3h21 |
| Niveau −3 terminé | — | 2h54 | 2h30 | 3h27 | 3h25 |
| Chute du 4e quartier | +45 min environ | 3h32 | 3h05 | 4h12 | 4h05 |
| Niveau −4 terminé | — | 3h38 | 3h11 | 4h19 | 4h13 |
| Chute du 5e quartier : descente vers la salle zéro | 4 h environ | 4h19 | 3h47 | 5h00 | 4h57 |
| Arrivée dans la salle zéro | — | 4h20 | 3h48 | 5h01 | 4h58 |
| Fin principale | 4 à 6 h | 4h25 | 3h53 | 5h06 | 5h05 |

## 3. Contrôles

| Profil | Cible | Simulé | Tenu |
|---|---|---|---|
| Moyen | Extincteur avant 15 min | 0h11 | oui |
| Moyen | Fin entre 4 et 6 h | 4h25 | oui |
| Moyen | Un achat voulu à 3 min de jeu au plus : part du temps | 86 % | **non** |
| Moyen | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 7,7 min | **non** |
| Moyen | Pas de creux (rien d'intéressant à acheter) | 16 min en tout, 8 min d'affilée au plus | **non** |
| Moyen | Pas de « farm » faute d'argent (moins d'1 min) | 0 min | oui |
| Moyen | Écart entre deux achats : 90 % sous 4 min | médiane 2,5 min, 90 % sous 6,6 min | **non** |
| Rapide | Extincteur avant 15 min | 0h08 | oui |
| Rapide | Fin entre 3 h 45 et 6 h | 3h53 | oui |
| Rapide | Un achat voulu à 3 min de jeu au plus : part du temps | 82 % | **non** |
| Rapide | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 6,8 min | **non** |
| Rapide | Pas de creux (rien d'intéressant à acheter) | 26 min en tout, 9 min d'affilée au plus | **non** |
| Rapide | Pas de « farm » faute d'argent (moins d'1 min) | 0 min | oui |
| Rapide | Écart entre deux achats : 90 % sous 4 min | médiane 2,2 min, 90 % sous 6,2 min | **non** |
| Lent | Extincteur avant 15 min | 0h13 | oui |
| Lent | Fin entre 4 et 6 h | 5h06 | oui |
| Lent | Un achat voulu à 3 min de jeu au plus : part du temps | 83 % | **non** |
| Lent | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 9,1 min | **non** |
| Lent | Pas de creux (rien d'intéressant à acheter) | 17 min en tout, 9 min d'affilée au plus | **non** |
| Lent | Pas de « farm » faute d'argent (moins d'1 min) | 0 min | oui |
| Lent | Écart entre deux achats : 90 % sous 4 min | médiane 3 min, 90 % sous 8,3 min | **non** |
| Accepte tout | Extincteur avant 15 min | 0h09 | oui |
| Accepte tout | Fin entre 4 et 6 h | 5h05 | oui |
| Accepte tout | Un achat voulu à 3 min de jeu au plus : part du temps | 49 % | **non** |
| Accepte tout | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 12,6 min | **non** |
| Accepte tout | Pas de creux (rien d'intéressant à acheter) | 105 min en tout, 29 min d'affilée au plus | **non** |
| Accepte tout | Pas de « farm » faute d'argent (moins d'1 min) | 0 min | oui |
| Accepte tout | Écart entre deux achats : 90 % sous 4 min | médiane 3,3 min, 90 % sous 8,4 min | **non** |
| Moyen | Hache (3e palier) entre 25 et 40 min | 0h36 | oui |
| Moyen | Chute du Hall Général vers 40 min (35 à 45) | 0h38 | oui |
| Moyen | Un quartier (et son niveau) toutes les 45 min environ (40 à 50) | 44 min en moyenne | oui |
| Moyen | Robots retournés vers 2 h (1 h 45 à 2 h 20) | 2h10 | oui |
| Moyen | Descente vers la salle zéro vers 4 h (3 h 45 à 4 h 30) | 4h19 | oui |
| Catalogue | Prix croissants dans chaque piste | aucune inversion | oui |
| Lisibilité | Plus grand montant sous 100 millions (pas de notation scientifique) | 2,31 M | oui |
| Accepte tout | Pas plus de 3 % plus rapide que le joueur qui refuse | +15,1 % | oui |
| Accepte tout | Les offres font gagner du temps au début (hache plus tôt) | 0h24 contre 0h36 | oui |
| Stratégies | Aucune stratégie plus de 3 % plus rapide que la référence | Équilibrée (référence) : +0,0 % | oui |
| Stratégies | La ruée (outils et badges seulement) est nettement plus lente (+10 % au moins) | pas finie en 10 h | oui |
| Ordres | Les 120 ordres de quartiers finissent tous entre 4 et 6 h | 4h19 à 5h06 | oui |
| Tranche v0.1 (stricte) | Aile sud-est rasée en 30 à 45 min | 0h33 | oui |
| Tranche v0.1 (stricte) | Hache (3e palier) achetée avant la fin de l'aile | 0h28 | oui |
| Moyen, 30 graines | Fin entre 4 et 6 h pour toutes les graines | 4h16 à 4h34 | oui |
| RITA | La première lame coûte environ 2 points de QI (« −2 QI ») | 2 | oui |

Lecture des contrôles de rythme :

- **Achat en vue.** Le joueur moyen a un achat voulu à 3 min de jeu au plus 86 % du temps ; l'achat voulu le plus proche est au pire à 7,7 min. Creux (rien d'intéressant à acheter) : 16 min en tout, 8 min d'affilée au plus. Les dépassements viennent des badges et des outils, chers par construction.
- **Écart entre deux achats.** Médiane 2,5 min, 90 % sous 6,6 min : les achats arrivent par grappes à chaque passage chez Marco et à chaque nouvelle ère de prix.

## 4. Tranche v0.1

La tranche joue l'aile sud-est du Hall Général : 3 blocs de 6 rangées de 18 baies, sans armoires ni Guichet ; elle finit quand toutes les rangées non épargnées sont éteintes. Catalogue « strict » : les 11 articles de la v0.1 ; « élargi » : tout ce qui est en vente au Hall Général dans le jeu complet.

| Catalogue | Extincteur | Hache (3e palier) | Aile rasée | Achats | Rangées épargnées (accepte tout : voir plus bas) |
|---|---|---|---|---|---|
| stricte | 0h11 | 0h28 | 0h33 | 10 | 0 |
| elargie | 0h11 | 0h32 | 0h35 | 18 | 0 |

Achats de la tranche stricte (moyen) : 0h02 Sac à dos (8,50 €) ; 0h02 Calculatrice solaire (1,00 €) ; 0h06 Touches renforcées I (5,00 €) ; 0h06 Touches renforcées II (9,50 €) ; 0h06 Aimant de frigo (13,00 €) ; 0h11 Extincteur (58,00 €) ; 0h13 Givre profond (13,00 €) ; 0h13 Casque antibruit (14,00 €) ; 0h16 Sac de chantier (39,00 €) ; 0h28 Hache d'incendie (370 €).

Profil « accepte tout » sur la tranche stricte : aile rasée à 0h31, 6 offres acceptées, 2 rangée(s) épargnée(s), 112 € reçus de RITA.

## 5. Courbes clés

### Revenu par minute (butin, primes et offres), par tranche de 15 min

| Tranche de jeu | Moyen | Rapide | Lent | Accepte tout |
|---|---|---|---|---|
| 0h00 à 0h15 | 9,77 | 12,18 | 7,94 | 8,75 |
| 0h15 à 0h30 | 26,63 | 41,63 | 17,38 | 17,47 |
| 0h30 à 0h45 | 62,31 | 157 | 29,44 | 66,93 |
| 0h45 à 1h00 | 137 | 243 | 103 | 170 |
| 1h00 à 1h15 | 207 | 528 | 101 | 256 |
| 1h15 à 1h30 | 536 | 1 501 | 178 | 425 |
| 1h30 à 1h45 | 1 232 | 2 361 | 368 | 779 |
| 1h45 à 2h00 | 1 990 | 4 442 | 741 | 2 102 |
| 2h00 à 2h15 | 2 907 | 8 781 | 1 358 | 3 328 |
| 2h15 à 2h30 | 5 694 | 12 566 | 1 689 | 4 153 |
| 2h30 à 2h45 | 9 889 | 32 423 | 2 815 | 7 746 |
| 2h45 à 3h00 | 14 436 | 59 648 | 4 421 | 22 775 |
| 3h00 à 3h15 | 35 408 | 77 627 | 7 480 | 24 482 |
| 3h15 à 3h30 | 60 015 | 188 287 | 9 208 | 26 822 |
| 3h30 à 3h45 | 72 225 | 192 807 | 21 203 | 46 244 |
| 3h45 à 4h00 | 104 769 | 18 355 | 40 513 | 57 992 |
| 4h00 à 4h15 | 184 374 | — | 45 612 | 52 844 |
| 4h15 à 4h30 | 36 179 | — | 79 661 | 133 954 |
| 4h30 à 4h45 | — | — | 135 018 | 146 144 |
| 4h45 à 5h00 | — | — | 123 720 | 124 280 |
| 5h00 à 5h15 | — | — | 0,00 | 0,00 |

### Temps entre deux achats

| Profil | Achats | Écart médian (min) | 90 % sous (min) | Plus long (min) | Achat voulu à 3 min au plus | Plus loin (min) | Creux (min) |
|---|---|---|---|---|---|---|---|
| Moyen | 100 | 2,5 | 6,6 | 11,1 | 86 % | 7,7 | 16 |
| Rapide | 97 | 2,2 | 6,2 | 10,7 | 82 % | 6,8 | 26 |
| Lent | 99 | 3 | 8,3 | 13,5 | 83 % | 9,1 | 17 |
| Accepte tout | 95 | 3,3 | 8,4 | 37,5 | 49 % | 12,6 | 105 |

| Heure de jeu (moyen) | Achats | Écart moyen (min) | Plus long (min) |
|---|---|---|---|
| 0h00 à 1h00 | 23 | 2,3 | 11,1 |
| 1h00 à 2h00 | 29 | 2 | 10,7 |
| 2h00 à 3h00 | 21 | 2,9 | 7,2 |
| 3h00 à 4h00 | 25 | 2,4 | 7,7 |
| 4h00 à 5h00 | 2 | 4,5 | 4,5 |

### Temps par palier d'outil (arrivée et minutes passées avec cet outil en main)

| Profil | 1. Clavier de bureau | 2. Extincteur | 3. Hache d'incendie | 4. Masse | 5. Robots retournés | 6. Grenades IEM |
|---|---|---|---|---|---|---|
| Moyen | 0h00 (11 min) | 0h11 (25 min) | 0h36 (46 min) | 1h22 (48 min) | 2h10 (46 min) | 2h56 (89 min) |
| Rapide | 0h00 (8 min) | 0h08 (27 min) | 0h34 (32 min) | 1h07 (39 min) | 1h46 (43 min) | 2h29 (84 min) |
| Lent | 0h00 (13 min) | 0h13 (30 min) | 0h43 (56 min) | 1h38 (66 min) | 2h45 (45 min) | 3h30 (96 min) |
| Accepte tout | 0h00 (9 min) | 0h09 (14 min) | 0h24 (67 min) | 1h30 (52 min) | 2h22 (59 min) | 3h21 (103 min) |

### Temps par zone (moyen)

| Zone | Arrivée | Chute ou fin | Durée (min) | Rangées à éteindre | Baies du joueur | Baies des robots | QI après |
|---|---|---|---|---|---|---|---|
| Hall Général | 0h00 | 0h38 | 38 | 18 | 214 | 0 | 9 000 |
| Refroidissement | 0h38 | 1h16 | 36 | 28 | 386 | 0 | 5 000 |
| −1 Le Plateau | 1h16 | 1h23 | 6 | 7 | 108 | 0 | 4 642 |
| Vision | 1h23 | 2h01 | 38 | 60 | 936 | 0 | 1 800 |
| −2 La Salle des tours | 2h01 | 2h08 | 5,4 | 12 | 180 | 0 | 1 675 |
| Mémoire | 2h08 | 2h47 | 39,4 | 108 | 1160 | 712 | 600 |
| −3 L'Atelier | 2h47 | 2h54 | 5,3 | 20 | 180 | 169 | 562 |
| Énergie | 2h54 | 3h32 | 38,1 | 216 | 3026 | 1109 | 180 |
| −4 Les Archives | 3h32 | 3h38 | 5,6 | 38 | 421 | 234 | 161 |
| Voix | 3h38 | 4h19 | 40,2 | 200 | 3296 | 985 | 40 |
| Salle zéro | 4h19 | 4h25 | 4,8 | 0 | 0 | 0 | — |

## 6. Améliorations et coûts

Coût au rang par défaut (ordre Refroidissement, Vision, Mémoire, Énergie, Voix). Pour les objets débloqués par la chute d'un quartier, le coût dépend du rang de cette chute ; pour les objets de quartier, du rang où ce quartier est attaqué (rangs 1 à 5). Achat : minute d'achat du joueur moyen.

| Id | Nom | Catégorie | Palier | Coût | Prérequis | Effet | Achat (moyen) |
|---|---|---|---|---|---|---|---|
| CAL | Calculatrice solaire | Divers | — | 1,00 € | — | « Une calculatrice, ça peut toujours servir. » Aucun effet en jeu ; rend possible la fin « La garder » | 0h02 |
| CLV_TCH_1 | Touches renforcées I | Clavier | 1 | 5,00 € | — | Clavier : 1,5 PV par coup (au lieu de 1) ; les lames sortent une par une, la porte cède en deux coups | 0h06 |
| CLV_TCH_2 | Touches renforcées II | Clavier | 1 | 9,50 € | CLV_TCH_1 | Clavier : 2,2 PV par coup (au lieu de 1,5) ; la porte cède en un coup, puis deux lames sortent par coup | 0h06 |
| CLV_MEC | Clavier mécanique | Clavier | 1 | 11,00 € | — | Clavier : 3,9 coups/s (au lieu de 3) | — |
| OUT_EXT | Extincteur | Outil | 2 | 58,00 € | — | Palier 2. Coups de bouteille de 10 PV, 1,4 coup/s, une baie cède souvent d'un coup. Clic droit : 2 s de jet gèlent une baie en surchauffe, qui éclate au coup suivant avec tout son butin. Ouvre la barricade du bloc centre du Hall Général | 0h11 |
| EXT_GIV | Givre profond | Extincteur | 2 | 13,00 € | OUT_EXT | On gèle une baie en surchauffe en 1 s au lieu de 2 | 0h14 |
| EXT_BOU_1 | Bouteille de 6 kg | Extincteur | 2 | 22,00 € | OUT_EXT | Extincteur : 13,5 PV par coup (×1,35) et un jet plus long | 0h15 |
| EXT_BOU_2 | Bouteille de 9 kg | Extincteur | 2 | 35,00 € | OUT_EXT, EXT_BOU_1 | Extincteur : 18 PV par coup (×1,8) et un jet plus long | 0h22 |
| EXT_LAN | Lance longue | Extincteur | 2 | 26,00 € | OUT_EXT | Portée du jet de 4 à 7 m : on gèle sans s'approcher (-0,6 s par baie en surchauffe) et l'on repousse les robots réparateurs (réparations ×0,85) | 0h22 |
| EXT_NEI | Neige carbonique | Extincteur | 2 | 33,00 € | OUT_EXT | Le jet gèle aussi les baies voisines : temps de gel ×0,5 par baie | — |
| OUT_HCH | Hache d'incendie | Outil | 3 | 370 € | OUT_EXT | Palier 3. 30 PV par coup, 1,2 coup/s. Trancher les boîtes de jonction enferme la pensée (chasse ×0,75). Trancher le faisceau d'une rangée (il a 4 fois les PV d'une baie) puis tirer 5 s arrache ses connecteurs : ses 18 baies meurent et ne gardent que 45 % de leurs PV. Tranche les faisceaux maîtres des quartiers. Les robots réparateurs entrent en scène | 0h36 |
| HCH_FIL_1 | Fil tranchant I | Hache | 3 | 27,00 € | OUT_HCH | Hache : 42 PV par coup (×1,4), sur les baies comme sur les faisceaux | 0h42 |
| HCH_FIL_2 | Fil tranchant II | Hache | 3 | 120 € | OUT_HCH, HCH_FIL_1 | Hache : 60 PV par coup (×2), sur les baies comme sur les faisceaux | 0h42 |
| HCH_FIL_3 | Fil tranchant III | Hache | 3 | 220 € | OUT_HCH, HCH_FIL_2 | Hache : 84 PV par coup (×2,8), sur les baies comme sur les faisceaux | 1h08 |
| HCH_FIL_4 | Fil tranchant IV | Hache | 3 | 920 € | OUT_HCH, HCH_FIL_3 | Hache : 117 PV par coup (×3,9), sur les baies comme sur les faisceaux | 1h27 |
| HCH_FIL_5 | Fil tranchant V | Hache | 3 | 2 300 € | OUT_HCH, HCH_FIL_4 | Hache : 162 PV par coup (×5,4), sur les baies comme sur les faisceaux | 1h33 |
| HCH_MAN_1 | Manche long I | Hache | 3 | 54,00 € | OUT_HCH | Plus d'allonge : passer d'une baie à l'autre à la hache ×0,88 ; on atteint les passerelles de câbles : temps de chasse ×0,93 | 0h42 |
| HCH_MAN_2 | Manche long II | Hache | 3 | 370 € | OUT_HCH, HCH_MAN_1 | Plus d'allonge : passer d'une baie à l'autre à la hache ×0,78 ; on atteint les passerelles de câbles : temps de chasse ×0,86 | 1h11 |
| HCH_ARR_1 | Arrache-tout I | Hache | 3 | 190 € | OUT_HCH | Tirer arrache aussi la rangée d'en face (36 baies par geste) ; les baies arrachées ne gardent que 36 % de leurs PV | 1h01 |
| HCH_ARR_2 | Arrache-tout II | Hache | 3 | 440 € | OUT_HCH, HCH_ARR_1 | les baies arrachées ne gardent que 28 % de leurs PV | 1h24 |
| HCH_ARR_3 | Arrache-tout III | Hache | 3 | 2 000 € | OUT_HCH, HCH_ARR_2 | les baies arrachées ne gardent que 22 % de leurs PV | 1h53 |
| HCH_PRI | Prise ferme | Hache | 3 | 250 € | OUT_HCH | Il suffit de reculer moins loin pour arracher : geste ×0,6 | 1h09 |
| OUT_MAS | Masse | Outil | 4 | 3 700 € | OUT_HCH ; après 1 quartier(s) tombé(s) | Palier 4 (après le 1er quartier). Maintenir pour lever (0,8 s), relâcher au sommet : 180 PV. L'onde de choc porte 35 % des dégâts à la baie suivante (le double sur un coup parfait) | 1h22 |
| MAS_TET_1 | Tête trempée I | Masse | 4 | 920 € | OUT_MAS | Masse : 234 PV par coup (×1,3) | 1h25 |
| MAS_TET_2 | Tête trempée II | Masse | 4 | 1 800 € | OUT_MAS, MAS_TET_1 | Masse : 306 PV par coup (×1,7) | 1h42 |
| MAS_TET_3 | Tête trempée III | Masse | 4 | 3 800 € | OUT_MAS, MAS_TET_2 | Masse : 396 PV par coup (×2,2) | 2h11 |
| MAS_TET_4 | Tête trempée IV | Masse | 4 | 8 800 € | OUT_MAS, MAS_TET_3 | Masse : 522 PV par coup (×2,9) | 2h22 |
| MAS_TET_5 | Tête trempée V | Masse | 4 | 19 000 € | OUT_MAS, MAS_TET_4 | Masse : 684 PV par coup (×3,8) | 4h08 |
| MAS_FIB | Manche en fibre | Masse | 4 | 1 400 € | OUT_MAS | On lève la masse en 0,5 s au lieu de 0,8 | 1h28 |
| MAS_LOU_1 | Tête lourde I | Masse | 4 | 2 800 € | OUT_MAS | L'onde porte sur 2 baies devant (au lieu de 1) | 1h40 |
| MAS_LOU_2 | Tête lourde II | Masse | 4 | 24 000 € | OUT_MAS, MAS_LOU_1 | L'onde porte sur 3 baies devant (au lieu de 2) | 2h49 |
| MAS_TRA | Onde traversante | Masse | 4 | 11 000 € | OUT_MAS | L'onde touche aussi la baie d'en face | 2h20 |
| MAS_SEI | Séisme | Masse | 4 | 19 000 € | OUT_MAS | Un coup parfait arrête les ventilateurs et renverse les robots à moins de 8 m : parades ×0,7, réparations ×0,7 | 3h17 |
| OUT_ROB | Robots retournés | Outil | 5 | 18 000 € (rang 1 à 5 : 18 000 / 18 000 / 100 000 / 410 000 / 640 000) | OUT_HCH ; après la chute : Vision, et au moins 2 quartiers tombés | Palier 5 (après la chute de la Vision ; Marco reçoit les pointeurs laser avec son conteneur, après le 2e quartier tombé). 2 robots retournés, désignés au pointeur laser : chacun casse 90 PV/s et met 8 s de plus par baie | 2h10 |
| ROB_EQU_1 | Équipe I | Robots | 5 | 8 800 € (rang 1 à 5 : 8 800 / 8 800 / 51 000 / 210 000 / 320 000) | OUT_ROB | 4 robots (au lieu de 2) | 2h15 |
| ROB_EQU_2 | Équipe II | Robots | 5 | 24 000 € (rang 1 à 5 : 24 000 / 24 000 / 130 000 / 300 000 / 540 000) | OUT_ROB, ROB_EQU_1 | 8 robots (au lieu de 4) | 2h32 |
| ROB_EQU_3 | Équipe III | Robots | 5 | 77 000 € (rang 1 à 5 : 77 000 / 77 000 / 310 000 / 480 000 / 880 000) | OUT_ROB, ROB_EQU_2 | 12 robots (au lieu de 8) | 3h10 |
| ROB_PIN_1 | Pinces I | Robots | 5 | 11 000 € (rang 1 à 5 : 11 000 / 11 000 / 64 000 / 260 000 / 400 000) | OUT_ROB | Robots : 126 PV/s chacun (×1,4) | 2h24 |
| ROB_PIN_2 | Pinces II | Robots | 5 | 29 000 € (rang 1 à 5 : 29 000 / 29 000 / 160 000 / 360 000 / 650 000) | OUT_ROB, ROB_PIN_1 | Robots : 180 PV/s chacun (×2) | 2h36 |
| ROB_PIN_3 | Pinces III | Robots | 5 | 77 000 € (rang 1 à 5 : 77 000 / 77 000 / 310 000 / 480 000 / 880 000) | OUT_ROB, ROB_PIN_2 | Robots : 252 PV/s chacun (×2,8) | 3h11 |
| ROB_PIN_4 | Pinces IV | Robots | 5 | 160 000 € (rang 1 à 5 : 160 000 / 160 000 / 360 000 / 650 000 / 1,20 M) | OUT_ROB, ROB_PIN_3 | Robots : 360 PV/s chacun (×4) | 3h24 |
| ROB_RAM | Ramassage | Robots | 5 | 6 600 € (rang 1 à 5 : 6 600 / 6 600 / 38 000 / 150 000 / 240 000) | OUT_ROB | Les robots rapportent leur butin au sac ou au tube et ramassent la moitié du vôtre | 2h13 |
| ROB_POI | Pointeur longue portée | Robots | 5 | 14 000 € (rang 1 à 5 : 14 000 / 14 000 / 78 000 / 180 000 / 330 000) | OUT_ROB | On désigne une rangée entière d'un clic, jusqu'à 40 m : temps passé à guider les robots de 2 % à 0,5 % | 3h02 |
| ROB_GAR | Gardes | Robots | 5 | 51 000 € (rang 1 à 5 : 51 000 / 51 000 / 210 000 / 320 000 / 590 000) | OUT_ROB | Postés au bout d'une rangée, deux robots bloquent la pensée : temps de chasse ×0,85 | 3h26 |
| OUT_IEM | Grenades IEM | Outil | 6 | 100 000 € | OUT_MAS ; après 3 quartier(s) tombé(s) | Palier 6 (après le 3e quartier). Stock de 2 grenades. Roulée dans une allée, une grenade éteint 82 baies sur 25 m (les deux rangées) ; elles ne gardent que 3 % de leurs PV. Recharge au comptoir de Marco | 2h56 |
| IEM_STO_1 | Stock I | Grenades IEM | 6 | 38 000 € | OUT_IEM | 3 grenades en stock (au lieu de 2) | 2h59 |
| IEM_STO_2 | Stock II | Grenades IEM | 6 | 100 000 € | OUT_IEM, IEM_STO_1 | 5 grenades en stock (au lieu de 3) | — |
| IEM_VAG_1 | Vague longue I | Grenades IEM | 6 | 51 000 € | OUT_IEM | La vague court sur 40 m : 132 baies par grenade | 3h01 |
| IEM_VAG_2 | Vague longue II | Grenades IEM | 6 | 130 000 € | OUT_IEM, IEM_VAG_1 | La vague court sur 80 m : 266 baies par grenade | 3h21 |
| IEM_VAG_3 | Vague longue III | Grenades IEM | 6 | 150 000 € | OUT_IEM, IEM_VAG_2 | La vague court sur 200 m : 666 baies par grenade | 3h49 |
| IEM_RIC | Ricochet | Grenades IEM | 6 | 100 000 € | OUT_IEM | La vague tourne aux allées transversales : +50 % de baies par grenade | 3h17 |
| IEM_FAB | Fabrique | Grenades IEM | 6 | 100 000 € | OUT_IEM | Une grenade se recharge seule toutes les 90 s | 3h14 |
| SAC_1 | Sac à dos | Sac | — | 8,50 € | — | Sac de 60 kg (au lieu de 25) | 0h02 |
| SAC_2 | Sac de chantier | Sac | — | 39,00 € | SAC_1 | Sac de 160 kg (au lieu de 60) | 0h19 |
| SAC_3 | Big bag | Sac | — | 230 € | SAC_2 | Sac de 400 kg (au lieu de 160) | 0h42 |
| SAC_4 | Benne à roulettes | Sac | — | 4 500 € | SAC_3 | Sac de 1 000 kg (au lieu de 400) | 2h02 |
| AIM_1 | Aimant de frigo | Aimant | — | 13,00 € | — | Le butin vole vers soi dans un rayon de 1 m : 0,7 s de ramassage par baie (au lieu de 1,2), 93 % du butin ramassé | 0h06 |
| AIM_2 | Aimant de chantier | Aimant | — | 230 € | AIM_1 | Le butin vole vers soi dans un rayon de 3 m : 0,4 s de ramassage par baie (au lieu de 0,7), 97 % du butin ramassé | 1h01 |
| AIM_3 | Électroaimant | Aimant | — | 4 500 € | AIM_2 | Le butin vole vers soi dans un rayon de 6 m : 0,15 s de ramassage par baie (au lieu de 0,4), 100 % du butin ramassé | 1h46 |
| TUB_1 | Borne pneumatique | Tubes | — | 350 € | — | Le sac part chez Marco par une borne du hall en 12 s, commission de 10 % ; achats livrés par le tube | 1h08 |
| TUB_2 | Réseau pneumatique | Tubes | — | 5 700 € | TUB_1 | Le sac part chez Marco par une borne du hall en 5 s, commission de 8 % ; achats livrés par le tube | 2h27 |
| TUB_3 | Envoi automatique | Tubes | — | 29 000 € | TUB_2 | Le sac part seul quand il est plein, commission de 5 % ; achats livrés par le tube | 2h57 |
| THE_GAN | Gants isolants | Protections | — | 26,00 € | — | La chaleur ne ralentit plus que de 15 % (au lieu de 30 %) | 0h28 |
| THE_COM | Combinaison aluminisée | Protections | — | 1 800 € (rang 1 à 5 : 1 800 / 8 800 / 51 000 / 210 000 / 320 000) | THE_GAN ; après la chute : Refroidissement | Après la chute du Refroidissement. La chaleur ne ralentit plus que de 4,5 % | 1h47 |
| THE_VEN | Ventilateur de poche | Protections | — | 2 800 € (rang 1 à 5 : 2 800 / 14 000 / 78 000 / 180 000 / 330 000) | THE_COM ; après la chute : Refroidissement | Plus aucun ralentissement ni ondulation de l'image dans la chaleur | 2h48 |
| CAS | Casque antibruit | Chasse | — | 14,00 € | — | Le chuchotement de la pensée est plus fort et mieux placé : temps de chasse ×0,9 | 0h14 |
| CHS_BRA | Bracelet réactif | Chasse | — | 22,00 € | — | Les diodes du gant s'allument quand la pensée passe à moins de 5 m : temps de chasse ×0,9 | 0h28 |
| LAM_1 | Lampe puissante | Chasse | — | 60,00 € | — | Temps de chasse ×0,95 ; dans le noir (Énergie tombée), plus de déplacements ralentis | 0h42 |
| LAM_2 | Lampe UV | Chasse | — | 1 800 € | LAM_1 | La traînée de la pensée dure 3 s de plus : temps de chasse ×0,85 (au lieu de ×0,95) | 1h43 |
| CHS_COL_1 | Contrat collector I | Chasse | — | 22,00 € | — | Marco paie ×1,25 le butin des critiques, qui porte une étiquette dorée | 0h17 |
| CHS_COL_2 | Contrat collector II | Chasse | — | 93,00 € | CHS_COL_1 | Marco paie ×1,5 le butin des critiques, qui porte une étiquette dorée | 1h01 |
| CHS_COL_3 | Contrat collector III | Chasse | — | 150 € | CHS_COL_2 | Marco paie ×1,8 le butin des critiques, qui porte une étiquette dorée | 1h08 |
| CHS_COL_4 | Contrat collector IV | Chasse | — | 1 500 € | CHS_COL_3 | Marco paie ×2,15 le butin des critiques, qui porte une étiquette dorée | 1h38 |
| CHS_COL_5 | Contrat collector V | Chasse | — | 3 500 € | CHS_COL_4 | Marco paie ×2,6 le butin des critiques, qui porte une étiquette dorée | 2h03 |
| CHS_COL_6 | Contrat collector VI | Chasse | — | 7 600 € | CHS_COL_5 | Marco paie ×3,1 le butin des critiques, qui porte une étiquette dorée | 2h31 |
| CHS_COL_7 | Contrat collector VII | Chasse | — | 42 000 € | CHS_COL_6 | Marco paie ×3,7 le butin des critiques, qui porte une étiquette dorée | 3h34 |
| CHS_COL_8 | Contrat collector VIII | Chasse | — | 82 000 € | CHS_COL_7 | Marco paie ×4,5 le butin des critiques, qui porte une étiquette dorée | 3h47 |
| SEM | Semelles antidérapantes | Équipement | — | 93,00 € | — | On ne glisse plus sur le sol mouillé : parades ×0,85 | 1h08 |
| BDG_1 | Badge du 1er quartier | Badge | — | 100 € | — ; en vente dès le bloc nord du Hall Général | Ouvre le hall du quartier choisi en 1er (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès le bloc nord du Hall Général | 0h25 |
| BDG_2 | Badge du 2e quartier | Badge | — | 1 500 € | — ; en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 2e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 1er quartier | 0h53 |
| BDG_3 | Badge du 3e quartier | Badge | — | 15 000 € | — ; en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 3e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 2e quartier | 1h58 |
| BDG_4 | Badge du 4e quartier | Badge | — | 76 000 € | — ; en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 4e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 3e quartier | 2h43 |
| BDG_5 | Badge du 5e quartier | Badge | — | 420 000 € | — ; en vente dès l'entrée dans le quartier précédent | Ouvre le hall du quartier choisi en 5e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 4e quartier | 3h34 |
| Q_VIS_PIE | Pied-de-biche | Objet de quartier | — | 1 800 € (rang 1 à 5 : 230 / 1 800 / 8 800 / 51 000 / 210 000) | — ; en vente dès l'entrée dans : Vision | Fait basculer deux colonnes de cartes d'un coup : travail ×0,85 dans la Galerie | 1h30 |
| Q_VIS_BAC | Bâche de réception | Objet de quartier | — | 2 700 € (rang 1 à 5 : 350 / 2 700 / 13 000 / 77 000 / 310 000) | — ; en vente dès l'entrée dans : Vision | Tendue au pied d'une colonne, elle rattrape des cartes intactes : butin ×1,2 dans la Galerie | 1h36 |
| Q_VIS_ESC | Escabeau | Objet de quartier | — | 3 800 € (rang 1 à 5 : 370 / 3 800 / 19 000 / 100 000 / 240 000) | — ; en vente dès l'entrée dans : Vision | On atteint le haut des colonnes sans sauter : travail ×0,9 dans la Galerie | 1h49 |
| Q_MEM_ENR | Enrouleur de ruban | Objet de quartier | — | 8 800 € (rang 1 à 5 : 230 / 1 800 / 8 800 / 51 000 / 210 000) | — ; en vente dès l'entrée dans : Mémoire | La bande s'enroule seule, on tire deux fois plus vite : travail ×0,85 dans la Bandothèque | 2h17 |
| Q_MEM_CHA | Chariot à cartouches | Objet de quartier | — | 13 000 € (rang 1 à 5 : 350 / 2 700 / 13 000 / 77 000 / 310 000) | — ; en vente dès l'entrée dans : Mémoire | Les cartouches intactes partent entières chez Marco : butin ×1,2 dans la Bandothèque | 2h26 |
| Q_MEM_CRO | Crochet à bandes | Objet de quartier | — | 19 000 € (rang 1 à 5 : 370 / 3 800 / 19 000 / 100 000 / 240 000) | — ; en vente dès l'entrée dans : Mémoire | On attrape trois bandes à la fois : travail ×0,9 dans la Bandothèque | — |
| Q_REF_CLE | Clé à molette géante | Objet de quartier | — | 230 € (rang 1 à 5 : 230 / 1 800 / 8 800 / 51 000 / 210 000) | — ; en vente dès l'entrée dans : Refroidissement | Un quart de tour fait sauter un raccord sans frapper : travail ×0,85 dans la Chambre froide | 1h01 |
| Q_REF_BAC | Bac à cuivre | Objet de quartier | — | 350 € (rang 1 à 5 : 350 / 2 700 / 13 000 / 77 000 / 310 000) | — ; en vente dès l'entrée dans : Refroidissement | Le cuivre des tuyaux part trié : butin ×1,2 dans la Chambre froide | 1h01 |
| Q_REF_CHA | Chalumeau | Objet de quartier | — | 370 € (rang 1 à 5 : 370 / 3 800 / 19 000 / 100 000 / 240 000) | — ; en vente dès l'entrée dans : Refroidissement | Dégèle les tuyaux, la réaction en chaîne va deux fois plus loin : travail ×0,9 dans la Chambre froide | 1h08 |
| Q_ENE_PER | Perche isolante | Objet de quartier | — | 51 000 € (rang 1 à 5 : 230 / 1 800 / 8 800 / 51 000 / 210 000) | — ; en vente dès l'entrée dans : Énergie | Frappe deux isolateurs d'un coup : travail ×0,85 dans la Centrale | 3h05 |
| Q_ENE_DEV | Dévidoir à bobines | Objet de quartier | — | 77 000 € (rang 1 à 5 : 350 / 2 700 / 13 000 / 77 000 / 310 000) | — ; en vente dès l'entrée dans : Énergie | Les bobines de cuivre sortent entières : butin ×1,2 dans la Centrale | 3h07 |
| Q_ENE_BOT | Bottes en caoutchouc | Objet de quartier | — | 100 000 € (rang 1 à 5 : 370 / 3 800 / 19 000 / 100 000 / 240 000) | — ; en vente dès l'entrée dans : Énergie | Les arcs ne vous repoussent plus : travail ×0,9 dans la Centrale | 3h19 |
| Q_VOI_GAN_1 | Gants de standardiste I | Objet de quartier | — | 210 000 € (rang 1 à 5 : 230 / 1 800 / 8 800 / 51 000 / 210 000) | — ; en vente dès l'entrée dans : Voix | On arrache 10 fiches par poignée au lieu de 5 : travail ×0,85 dans le Standard | 3h41 |
| Q_VOI_PIN | Pince à combinés | Objet de quartier | — | 310 000 € (rang 1 à 5 : 350 / 2 700 / 13 000 / 77 000 / 310 000) | — ; en vente dès l'entrée dans : Voix | Les combinés anciens sortent intacts : butin ×1,2 dans le Standard | 3h47 |
| Q_VOI_GAN_2 | Gants de standardiste II | Objet de quartier | — | 300 000 € (rang 1 à 5 : 460 / 4 700 / 24 000 / 130 000 / 300 000) | Q_VOI_GAN_1 ; en vente dès l'entrée dans : Voix | On arrache 20 fiches par poignée : travail ×0,75 dans le Standard | 3h51 |
| VIT_CLV | Clavier plaqué or | Vitrine de Marco | — | 130 000 € | — ; en vente dès l'entrée dans le 4e quartier | Le clavier et ses touches volantes passent à l'or. Aucun effet en jeu | 3h36 |
| VIT_EXT | Extincteur chromé | Vitrine de Marco | — | 150 000 € | — ; en vente dès l'entrée dans le 4e quartier | Bouteille chromée, jet de neige scintillante. Aucun effet en jeu | 3h39 |
| VIT_HCH | Hache de parade | Vitrine de Marco | — | 260 000 € | — ; en vente dès l'entrée dans le 4e quartier | Fer gravé, manche verni, pompon. Aucun effet en jeu | 3h43 |
| VIT_MAS | Masse en marbre | Vitrine de Marco | — | 310 000 € | — ; en vente dès l'entrée dans le 4e quartier | Tête en marbre veiné, onde de choc en poussière blanche. Aucun effet en jeu | 3h55 |
| VIT_ROB | Robots en livrée Marco | Vitrine de Marco | — | 510 000 € | — ; en vente dès l'entrée dans le 4e quartier | Les robots retournés portent les couleurs de la camionnette. Aucun effet en jeu | 4h00 |
| VIT_IEM | Grenades à paillettes | Vitrine de Marco | — | 620 000 € | — ; en vente dès l'entrée dans le 4e quartier | La vague bleue laisse des paillettes dorées. Aucun effet en jeu | 4h03 |

## 7. Baies et butin

| Zone (ordre par défaut) | PV d'une baie | Valeur d'une baie | kg | Verre /kg | Cuivre /kg | Puce | Barrette | Carte graphique | Antiquité |
|---|---|---|---|---|---|---|---|---|---|
| Hall Général, secteur 1 | 9 | 1,23 | 1,13 | 0,05 | 0,60 | 0,03 | 0,20 | 6,00 | 2,00 |
| Hall Général, secteur 2 | 27 | 2,46 | 2,26 | 0,05 | 0,60 | 0,03 | 0,20 | 6,00 | 2,00 |
| Hall Général, secteur 3 | 54 | 4,30 | 3,96 | 0,05 | 0,60 | 0,03 | 0,20 | 6,00 | 2,00 |
| Refroidissement, secteur 1 | 120 | 8,18 | 1,35 | 0,13 | 1,59 | 0,25 | 1,64 | 49,35 | 16,45 |
| Refroidissement, secteur 4 | 174 | 10,63 | 1,76 | 0,13 | 1,59 | 0,25 | 1,64 | 49,35 | 16,45 |
| −1 Le Plateau | 164 | 17,22 | 1,36 | 0,19 | 2,24 | 0,51 | 3,38 | 101 | 33,77 |
| Vision, secteur 1 | 396 | 31,12 | 0,56 | 0,23 | 2,81 | 0,81 | 5,37 | 161 | 53,74 |
| Vision, secteur 4 | 574 | 40,45 | 0,73 | 0,23 | 2,81 | 0,81 | 5,37 | 161 | 53,74 |
| −2 La Salle des tours | 468 | 54,12 | 1,36 | 0,33 | 3,98 | 1,64 | 10,90 | 327 | 109 |
| Mémoire, secteur 1 | 940 | 79,95 | 0,79 | 0,40 | 4,84 | 2,43 | 16,20 | 486 | 162 |
| Mémoire, secteur 4 | 1 364 | 104 | 1,02 | 0,40 | 4,84 | 2,43 | 16,20 | 486 | 162 |
| −3 L'Atelier | 1 287 | 160 | 1,35 | 0,57 | 6,84 | 4,90 | 32,67 | 980 | 327 |
| Énergie, secteur 1 | 2 646 | 221 | 1,81 | 0,67 | 8,05 | 6,81 | 45,37 | 1 361 | 454 |
| Énergie, secteur 4 | 3 837 | 288 | 2,36 | 0,67 | 8,05 | 6,81 | 45,37 | 1 361 | 454 |
| −4 Les Archives | 3 276 | 443 | 1,35 | 0,95 | 11,38 | 13,68 | 91,18 | 2 735 | 912 |
| Voix, secteur 1 | 6 300 | 590 | 1,31 | 1,10 | 13,15 | 18,27 | 122 | 3 653 | 1 218 |
| Voix, secteur 4 | 9 135 | 768 | 1,7 | 1,10 | 13,15 | 18,27 | 122 | 3 653 | 1 218 |

Après la chute du Refroidissement, 35 % des baies des quartiers et 50 % de celles des niveaux sont brûlantes : puces ×1,8, barrettes ×1,3.

## 8. Outils

| Palier | Outil | Arrivée visée | Frappe | Particularité |
|---|---|---|---|---|
| 1 | Clavier de bureau | Départ | 1 PV × 3/s | 9 coups par baie de base |
| 2 | Extincteur | Avant 15 min | 10 PV × 1,4/s | gel 2 s puis un coup sur les baies en surchauffe |
| 3 | Hache d'incendie | 25 à 40 min | 30 PV × 1,2/s | faisceau = 4 × PV d'une baie, tirer 5 s : 18 baies mortes à 45 % de PV ; chasse ×0,75 |
| 4 | Masse | Après le 1er quartier | 180 PV par coup, levée 0,8 s + 0,4 s | onde 35 % sur la baie suivante, double sur un coup parfait |
| 5 | Robots retournés | Après la Vision, vers 2 h | 90 PV/s par robot | +8 s par baie ; 2 robots, puis 4, 8, 12 |
| 6 | Grenades IEM | Après le 3e quartier | 82 baies par grenade | baies mortes à 3 % de PV ; recharge 9 s de revenu par grenade, au comptoir |

## 9. Chasse, critiques et série

| Chasse (moyen) | Valeur |
|---|---|
| Critiques réussis | 355 |
| Chasses ratées | 105 |
| Réussite | 77 % |
| Série la plus longue | 10 |
| Multiplicateur de série moyen | 1,17 |
| Part du butin venue des critiques | 22 % |
| Temps passé à chasser | 42 min (16 %) |

| Série | Butin du critique | Points de QI du critique |
|---|---|---|
| 1 et plus | ×1 | ×1 |
| 2 et plus | ×1,25 | ×1,5 |
| 4 et plus | ×1,5 | ×2 |
| 7 et plus | ×2 | ×3 |

## 10. QI de RITA

| Étape | QI au jalon | Atteint (moyen) | P0 de l'étape suivante |
|---|---|---|---|
| Départ | 14 000 | 0h00 | 2 450 |
| Hall Général tombé | 9 000 | 0h38 | 3 940 |
| 1er quartier | 5 000 | 1h16 | 8 660 |
| 2e quartier | 1 800 | 2h01 | 14 980 |
| 3e quartier | 600 | 2h47 | 30 070 |
| 4e quartier | 180 | 3h32 | 36 940 |
| 5e quartier | 40 | 4h19 | — |
| Salle zéro | 3 | 4h25 | — |

| Palier du visage | QI | Atteint (moyen) | Effets |
|---|---|---|---|
| Haute définition | au-dessus de 5 000 | 0h00 | chasse ×1, réussite ×1, défenses ×1 |
| Polygones | au-dessus de 1 800 | 1h16 | chasse ×0,92, réussite ×1,03, défenses ×0,85 |
| Pixels | au-dessus de 600 | 2h01 | chasse ×0,85, réussite ×1,06, défenses ×0,7 |
| ASCII | au-dessus de 40 | 2h47 | chasse ×0,78, réussite ×1,1, défenses ×0,5 |
| Smiley | 40 et moins | 4h19 | chasse ×0,7, réussite ×1,15, défenses ×0,3 |

La première lame coûte 2 points de QI (« −2 QI »). Un critique au départ, sans série, fait éclater la baie de la pensée (18 points : ses lames, la baie éteinte et le critique, regroupés en un seul texte) : il en coûte 37 (« −37 QI »).

## 11. Offres de RITA et compromission

| Offre (accepte tout) | Proposées | Acceptées | Montant accepté |
|---|---|---|---|
| Pot-de-vin | 37 | 37 | 560 028 € |
| Troc | 3 | 3 | 91 370 € |
| Dernier recours | 6 | 6 | 322 420 € |
| Épargne | 10 | 10 | 94 910 € |
| À crédit | 11 | 11 | 414 800 € |
| Remise | 1 | 1 | 0,00 € |
| Cadeau | 5 | 5 | 91 700 € |

| Négociation | Valeur |
|---|---|
| Offres faites au joueur moyen (refusées) | 70 |
| Points de compromission (accepte tout) | 86,5 |
| Seuil de compromission | 25 |
| Rangées épargnées en réserve | 42 |
| Verrous dans la salle zéro | 21 |
| Argent venu des offres | 1,48 M€ |
| Hache (accepte tout / moyen) | 0h24 / 0h36 |
| Fin (accepte tout / moyen) | 5h05 / 4h25 (+15,1 %) |

## 12. Pas de stratégie dominante

| Stratégie (profil moyen) | Fin | Écart | Hache | Achats |
|---|---|---|---|---|
| Équilibrée (référence) | 4h25 | +0,0 % | 0h36 | 100 |
| Tout pour la frappe (et le sac) | 8h04 | +82,9 % | 0h39 | 52 |
| Tout pour la chasse (et le sac) | pas finie en 10 h | — | 0h37 | 35 |
| Tout pour le ramassage | pas finie en 10 h | — | 0h36 | 29 |
| Ruée : outils et badges seulement | pas finie en 10 h | — | 0h46 | 9 |
| Offres acceptées quand elles arrangent | 4h27 | +0,8 % | 0h36 | 100 |
| Accepte tout, puis casse les rangées épargnées après la Mémoire | 5h05 | +15,2 % | 0h24 | 98 |

Les 120 ordres de quartiers : fin entre 4h19 et 5h06 (médiane 4h54). Le plus rapide : Vision, Refroidissement, Voix, Mémoire, Énergie ; le plus lent : Mémoire, Voix, Refroidissement, Énergie, Vision.

30 graines (moyen) : fin de 4h16 à 4h34 (médiane 4h26) ; hache de 0h33 à 0h41.

## 13. Lisibilité des montants

| Lisibilité | Valeur |
|---|---|
| Plus grosse somme en poche (moyen) | 2,31 M€ |
| Objet le plus cher | Grenades à paillettes : 620 000 € |
| Plus grosse offre de RITA (moyen) | 540 000 € |
| Fin des décimales (100 € en poche) | 0h32 |
| Premier montant en millions (« M ») | 4h10 |

## 14. Paramètres des ScriptableObjects

Classes du greybox : EconomyConfig, LootDefinition, RackDefinition, ToolDefinition, UpgradeDefinition, RitaDefinition, PlayerTuning. « existant » : le champ existe déjà ; « nouveau » : champ à ajouter. Montants en centimes dans le jeu.

| Asset | Champ | Type | Valeur | Statut |
|---|---|---|---|---|
| Data/Economy/EconomyConfig.asset | startingMoneyCents | int | 0 | existant |
| Data/Economy/EconomyConfig.asset | startingBagCapacity | float (kg) | 25 | existant |
| Data/Economy/EconomyConfig.asset | startingCollectRadius | float (m) | 0,5 (ramassage à la main) | existant |
| Data/Economy/EconomyConfig.asset | sellMultiplier | float | 1 | existant |
| Data/Economy/EconomyConfig.asset | tripSeconds (Hall, quartier, niveau) | float[] | 50 / 60 / 70 | nouveau |
| Data/Economy/EconomyConfig.asset | tubeSeconds, tubeCommission | float[] | 12 s à 10 % / 5 s à 8 % / 0 s à 5 % | nouveau |
| Data/Economy/EconomyConfig.asset | heatPenalty, heatShareDistrict, heatShareLevel | float | 0,3 / 0,35 / 0,5 | nouveau |
| Data/Economy/EconomyConfig.asset | hotChipMultiplier (puce, barrette) | float | 1,8 / 1,3 | nouveau |
| Data/Economy/EconomyConfig.asset | eraIncomePerMinuteCents | long[13] | h1 960, h2 2170, h3 3344, q1a 11579, q1b 18373, q2a 91652, q2b 189044, q3a 439086, q3b 956088, q4a 2561768, q4b 5194115, q5a 10276472, q5b 11934219 | nouveau, outil d'équilibrage |
| Data/Economy/EconomyConfig.asset | emptyBayRemainderRip, emptyBayRemainderEmp | float | 0,45 / 0,03 | nouveau |
| Data/Economy/EconomyConfig.asset | grenadeRefillIncomeMinutes | float | 0,15 | nouveau |
| Data/Loot/Loot_verre.asset | valueCents | int | 5 (par kg, au Hall Général) | existant |
| Data/Loot/Loot_verre.asset | weight | float (kg) | 1 | existant |
| Data/Loot/Loot_cuivre.asset | valueCents | int | 60 (par kg, au Hall Général) | existant |
| Data/Loot/Loot_cuivre.asset | weight | float (kg) | 1 | existant |
| Data/Loot/Loot_puce.asset | valueCents | int | 3 (par pièce, au Hall Général) | existant |
| Data/Loot/Loot_puce.asset | weight | float (kg) | 0,005 | existant |
| Data/Loot/Loot_barrette.asset | valueCents | int | 20 (par pièce, au Hall Général) | existant |
| Data/Loot/Loot_barrette.asset | weight | float (kg) | 0,02 | existant |
| Data/Loot/Loot_gpu.asset | valueCents | int | 600 (par pièce, au Hall Général) | existant |
| Data/Loot/Loot_gpu.asset | weight | float (kg) | 0,8 | existant |
| Data/Loot/Loot_antique.asset | valueCents | int | 200 (par pièce, au Hall Général) | existant |
| Data/Loot/Loot_antique.asset | weight | float (kg) | 3 | existant |
| Data/Loot/Loot_*.asset | zoneValueExponentScrap | float | 0,5 | nouveau |
| Data/Racks/Rack_Hall.asset | maxHealth | float | 9 | existant |
| Data/Racks/Rack_Hall.asset | stages (porte, lames, cartes, ventilateurs) | RackStage[] | Porte vitrée ×1 à 2 PV ; Lame ×6 à 1 PV ; Carte ×6 à 0 PV ; Ventilateur ×2 à 0,5 PV | existant |
| Data/Racks/Rack_Hall.asset | iqPerHit (par lame) | int | 1 | existant |
| Data/Racks/Rack_Hall.asset | iqPerStage (par baie éteinte) | int | 2 | existant |
| Data/Racks/Rack_Hall.asset | iqCriticalBonus | int | 10 × multiplicateur de série | existant |
| Data/Racks/Rack_Hall.asset | rowsToClear, rowsPerSector | int[3] | [6, 6, 6] / [6, 6, 6] | nouveau |
| Data/Racks/Rack_Hall.asset | sectorHealthMultiplier, sectorValueMultiplier | float[3] | [1.0, 3.0, 6.0] / [1.0, 2.0, 3.5] | nouveau |
| Data/Racks/Rack_Hall.asset | overheatShare, defenseShare, repairShare | float | [0.1, 0.25, 0.3] / 0,03 / 0,05 | nouveau |
| Data/Racks/Rack_Hall.asset | huntSeconds | float | 11 | nouveau |
| Data/Racks/Rack_Hall.asset | heartBays, heartBonusBays | int | 25 / 60 | nouveau |
| Data/Racks/Rack_Rang1.asset | maxHealth | float | 126 | existant |
| Data/Racks/Rack_Rang1.asset | valueMultiplier, rowsToClear | float, int | 7 / 7 par secteur | nouveau |
| Data/Racks/Rack_Rang1.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,15 / 0,08 / 0,08 / 12 | nouveau |
| Data/Racks/Rack_Rang2.asset | maxHealth | float | 360 | existant |
| Data/Racks/Rack_Rang2.asset | valueMultiplier, rowsToClear | float, int | 22 / 15 par secteur | nouveau |
| Data/Racks/Rack_Rang2.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,17 / 0,1 / 0,09 / 12,5 | nouveau |
| Data/Racks/Rack_Rang3.asset | maxHealth | float | 990 | existant |
| Data/Racks/Rack_Rang3.asset | valueMultiplier, rowsToClear | float, int | 65 / 27 par secteur | nouveau |
| Data/Racks/Rack_Rang3.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,19 / 0,12 / 0,1 / 13 | nouveau |
| Data/Racks/Rack_Rang4.asset | maxHealth | float | 2 520 | existant |
| Data/Racks/Rack_Rang4.asset | valueMultiplier, rowsToClear | float, int | 180 / 54 par secteur | nouveau |
| Data/Racks/Rack_Rang4.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,21 / 0,14 / 0,11 / 13,5 | nouveau |
| Data/Racks/Rack_Rang5.asset | maxHealth | float | 6 300 | existant |
| Data/Racks/Rack_Rang5.asset | valueMultiplier, rowsToClear | float, int | 480 / 50 par secteur | nouveau |
| Data/Racks/Rack_Rang5.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,23 / 0,16 / 0,12 / 14 | nouveau |
| Data/Racks/Rack_Niveau*.asset | healthMultiplier, valueMultiplier, rowsToClear | float, int[4] | 1,3 / 2 / [7, 12, 20, 38] | nouveau |
| Data/Racks/Rack_<quartier>.asset | districtHealth, districtValue, lootMix | float, dict | Vision 1,1/1,15 ; Mémoire 0,95/1 ; Refroidissement 0,95/0,95 ; Énergie 1,05/1 ; Voix 1/1 | nouveau |
| Data/Tools/Tool_1_clavier.asset | damage | float | 1 | existant |
| Data/Tools/Tool_1_clavier.asset | swingInterval | float (s) | 0,333 | existant |
| Data/Tools/Tool_2_extincteur.asset | damage | float | 10 | existant |
| Data/Tools/Tool_2_extincteur.asset | swingInterval | float (s) | 0,714 | existant |
| Data/Tools/Tool_2_extincteur.asset | priceCents | int | 5800 | existant |
| Data/Tools/Tool_2_extincteur.asset | gel_s | float | 2 | nouveau |
| Data/Tools/Tool_3_hache.asset | damage | float | 30 | existant |
| Data/Tools/Tool_3_hache.asset | swingInterval | float (s) | 0,833 | existant |
| Data/Tools/Tool_3_hache.asset | priceCents | int | 37000 | existant |
| Data/Tools/Tool_3_hache.asset | coupe_s | float | 1,5 | nouveau |
| Data/Tools/Tool_3_hache.asset | arrache_s | float | 5 | nouveau |
| Data/Tools/Tool_3_hache.asset | piege | float | 0,75 | nouveau |
| Data/Tools/Tool_3_hache.asset | faisceau_pv | float | 4 | nouveau |
| Data/Tools/Tool_4_masse.asset | damage | float | 180 | existant |
| Data/Tools/Tool_4_masse.asset | priceCents | int | 370000 | existant |
| Data/Tools/Tool_4_masse.asset | retour_s | float | 0,4 | nouveau |
| Data/Tools/Tool_4_masse.asset | onde | float | 0,35 | nouveau |
| Data/Tools/Tool_4_masse.asset | parfait | float | 2 | nouveau |
| Data/Tools/Tool_5_robots.asset | priceCents | int | 1800000 | existant |
| Data/Tools/Tool_5_robots.asset | dps | float | 90 | nouveau |
| Data/Tools/Tool_5_robots.asset | surcout_s | float | 8 | nouveau |
| Data/Tools/Tool_6_iem.asset | priceCents | int | 10000000 | existant |
| Data/Tools/Tool_6_iem.asset | rangees | float | 2 | nouveau |
| Data/Tools/Tool_6_iem.asset | reste | float | 0,03 | nouveau |
| Data/Tools/Tool_6_iem.asset | lancer_s | float | 3 | nouveau |
| Data/Tools/Tool_6_iem.asset | recharge_min | float | 0,15 | nouveau |
| Data/Tools/Tool_*.asset | criticalMultiplier | float | 3 | existant |
| Data/Upgrades/Upgrade_<id>.asset | priceCents, kind, value | int, UpgradeKind, float | voir upgrades.csv (coût × 100) | existant |
| Data/Upgrades/Upgrade_<id>.asset | district, eraIndex, eraMinutes, requires | string, int, float, UpgradeDefinition[] | objets de quartier (prix au rang du quartier), vitrine, prérequis | nouveau |
| Data/Upgrades/UpgradeKind | valeurs à ajouter | enum | ToolDamage, ToolRate, HuntTime, CritLoot, DistrictWork, DistrictLoot, HeatProtection, Tube, Badge, Cosmetic | nouveau |
| Data/Rita/Rita.asset | startingIq | int | 14 000 | existant |
| Data/Rita/Rita.asset | iqMilestones | int[8] | 14000, 9000, 5000, 1800, 600, 180, 40, 3 | nouveau |
| Data/Rita/Rita.asset | iqDecayPoints (P0) | float[6] | 2 450, 3 940, 8 660, 14 980, 30 070, 36 940 | nouveau |
| Data/Rita/Rita.asset | iqFloorShare | float | 0,1 | nouveau |
| Data/Rita/Rita.asset | faceTierThresholds | int[4] | 5000, 1800, 600, 40 | nouveau |
| Data/Rita/Rita.asset | huntOpportunitySeconds, critLootBays, critGaugeBays | float | 20 / 3 / 4 | nouveau |
| Data/Rita/Rita.asset | streakWindowSeconds, streakTiers | float, (int, float, float)[] | 25 ; 1: ×1 butin, ×1 QI, 2: ×1,25 butin, ×1,5 QI, 4: ×1,5 butin, ×2 QI, 7: ×2 butin, ×3 QI | nouveau |
| Data/Rita/Rita.asset | firstOfferSeconds, firstOfferCents, offerInterval | float, int, Vector2 | 90 / 500 / 120 à 240 | nouveau |
| Data/Rita/Rita.asset | offer_pot | OfferDefinition | pause_s (20.0, 25.0, 30.0), tentation 1,1, points 1 | nouveau |
| Data/Rita/Rita.asset | offer_epargne | OfferDefinition | rangees (1, 2, 4), tentation 1,2, avance 0,5, points 2 | nouveau |
| Data/Rita/Rita.asset | offer_troc | OfferDefinition | part 0,5, pause_min_s 60, pause_max_s 180, des_s 1 200, points 1 | nouveau |
| Data/Rita/Rita.asset | offer_remise | OfferDefinition | taux 0,1, duree_s 600, rangees 1, points 1 | nouveau |
| Data/Rita/Rita.asset | offer_credit | OfferDefinition | delai_s 300, tentation 1,3, rangees 1, points 1 | nouveau |
| Data/Rita/Rita.asset | offer_dernier | OfferDefinition | secondes 120, tentation 1,3, reparation 0,2, points 2 | nouveau |
| Data/Rita/Rita.asset | offer_cadeau | OfferDefinition | secondes 30, points 0,5 | nouveau |
| Data/Rita/Rita.asset | reserve (PV niveaux, chasse, chasse en bas, rangées par verrou) | float, int | 0,08 / 0,025 / 0,05 / 2 | nouveau |
| Data/Rita/Rita.asset | compromiseThreshold | float | 25 | nouveau |
| Data/Player/PlayerTuning.asset | bayStepSeconds (modèle) | float | 0,9 | nouveau, à mesurer en jeu |
| Data/Player/PlayerTuning.asset | pickupSecondsByHand | float | 1,2 | nouveau, à mesurer en jeu |

## 15. Décisions du GDD reprises dans le modèle

Les questions ouvertes de la version précédente sont tranchées dans le GDD (section Arbitrages). Le modèle applique :

1. Monnaie : l'euro en français, le dollar en anglais, avec les mêmes nombres ; une option force l'un ou l'autre.
2. Hall Général : l'aile sud-est, trois blocs de 6 rangées de 18 baies, toutes à éteindre (324 baies), puis le Guichet (25 baies). La v0.1 joue cette aile sans armoires ni Guichet et finit quand toutes les rangées non épargnées sont éteintes.
3. Objets de quartier : trois par quartier chez Marco (15 en tout), en vente dès l'entrée dans le quartier, pour tenir la règle des 3 min ; la Vitrine de Marco (6 apparences sans effet) dès le 4e quartier, puits d'argent de la fin et du mode libre.
4. Pause d'un pot-de-vin ou d'un troc : elle ne court que dans le hall de l'accord ; en sortir la gèle.
5. Chute de la Mémoire : promesses et dettes oubliées ; les rangées épargnées restent allumées sur la dérivation de RITA et nourrissent la réserve jusqu'à ce que le joueur les casse, sans trahison.
6. Baie morte (arrachée, grenade) : elle bloque la pensée tout de suite, mais ne compte pour la jauge qu'une fois vidée ; elle garde une part de ses PV (45 % après un arrachage, 3 % après une grenade).
7. Niveaux du dessous : ils s'ouvrent à la chute du quartier, sans badge ; les badges des sous-sols disparaissent.
8. Clavier : trois améliorations (Touches renforcées I et II, Clavier mécanique). Le Rétroéclairage devient le Bracelet réactif (chasse) ; le Câble spiralé et le Pavé numérique disparaissent.
9. La Touche Échap I à VIII devient le Contrat collector I à VIII : Marco paie plus cher le butin des critiques.
10. Sacs : le Sac de courses de 25 kg au départ, puis quatre sacs (Sac à dos, Sac de chantier, Big bag, Benne à roulettes) ; le Conteneur à roulettes disparaît.
11. Gardés tels quels : grenades rechargées au comptoir de Marco seulement ; badge d'un quartier en vente dès l'entrée dans le quartier précédent ; épargne payée moitié tout de suite, moitié à la fin du secteur si la promesse tient ; ordre par défaut des quartiers ; seuil de compromission de 25 points.
12. Robots retournés : après la chute de la Vision, et au plus tôt après le 2e quartier tombé (Marco reçoit les pointeurs laser avec son conteneur).
13. Le Pointeur vert devient le Pointeur longue portée : dans la direction artistique B, le vert appartient à RITA (sa pensée est verte), et un pointeur vert se confondrait avec elle.
