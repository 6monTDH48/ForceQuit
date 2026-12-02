# FORCE QUIT : le modèle économique

Document produit par `model.py` (`python3 -I model.py --ecrire`). Ne pas le retoucher à la main : changer les constantes du script, relancer. Les montants sont en crédits (cr) ; le jeu les stocke en centimes entiers. Date de la simulation : 2026-12-02.

**Bilan des contrôles : 26 tenus sur 42.** Les cibles de rythme tiennent pour les quatre profils ; ce qui ne tient pas est détaillé dans la section 3 et repris dans les questions ouvertes.

## 1. Hypothèses

- Unité : le crédit (cr). Le jeu stocke l'argent en centimes entiers (DECISIONS.md) : 1 cr = 100 centimes. La monnaie affichée (€ en français, $ en anglais, mêmes nombres) reste un choix du GDD.
- Un joueur simulé par pas de 2 s, de la sortie du monte-charge à la fin principale. Il frappe, traque la pensée de RITA, ramasse, revend chez Marco et achète. Une graine aléatoire fixe (1) rend les parties reproductibles ; 30 graines mesurent la dispersion.
- Parcours : le Hall Général (3 secteurs et le Guichet), les cinq quartiers dans l'ordre choisi (4 secteurs et un cœur chacun), un niveau du dessous après chacun des quatre premiers, puis la salle zéro. Ordre par défaut : Refroidissement, Vision, Mémoire, Énergie, Voix. La difficulté et la valeur suivent le rang d'attaque, pas le nom du quartier : les 120 ordres possibles finissent à quelques minutes près.
- Une baie de base : 1 porte vitrée (2 PV), 6 lames (1 PV), 6 cartes (claquent avec leur lame), 2 ventilateurs (0,5 PV), soit 9 PV, environ 1,23 cr et 1,13 kg de butin au Hall Général. Le prix au kilo de la ferraille suit la racine carrée de la valeur de la zone ; les composants portent le reste.
- Une jauge de rangées à éteindre par secteur ; une baie compte quand elle est récoltée (cassée et vidée). Un critique dans le secteur ouvre l'armoire ; à la fin, le cœur vaut un nombre de baies, puis un dernier critique fait tomber la zone.
- Temps d'une baie = (coups + déplacement) x habileté x chaleur x (1 + défenses) + ramassage. La masse avance d'une baie par coup, pas par baie cassée : son onde rend les déplacements moins nombreux. Une baie morte (arrachée, grenade) garde une part de ses PV.
- Arracher une rangée à la hache : trancher son faisceau (4 fois les PV d'une baie) puis tirer 5 s. Ce geste domine au 1er quartier et s'efface quand les faisceaux deviennent trop épais pour la hache.
- Grenades IEM : rechargées au comptoir de Marco seulement (pas d'explosifs dans les tubes). Le joueur fait l'aller-retour quand le temps gagné dépasse le trajet ; la Fabrique supprime ce trajet.
- Chasse : une occasion toutes les 20 s de travail, saisie avec une probabilité propre au profil ; temps de chasse selon la zone, le QI, les améliorations et l'avancement du secteur ; un critique rapporte 3 baies de butin (x série, x Échap) et 1 + 3 baies de jauge.
- QI : 14 000 au départ, un jalon par zone tombée (9 000, 5 000, 1 800, 600, 180, 40, 3). Dans une étape, QI = jalon suivant + écart x max(0,1 ; e^(-points / P0)) ; points : 1 par lame, 2 par baie, 10 x série par critique, 150 par secteur. P0 est réglé pour que le travail d'une étape mange 70 % de l'écart.
- Règle d'achat : outils et badges dès que possible ; une amélioration si elle se rembourse en 60 min au plus (gain moyen de rythme d'argent et de jauge). Le joueur épargne quand le prochain outil ou badge est à moins de 3 min de revenu. Il va chez Marco quand son sac est plein ou dès qu'il peut payer ce qu'il veut.
- Prix : revenu par minute du joueur moyen dans l'ère de l'objet x un nombre de minutes, arrondi à deux chiffres significatifs (au demi-crédit sous 10 cr). Les objets débloqués par la chute d'un quartier sont indexés sur le rang de cette chute. Les indices d'ère sont recalculés par `--calibrer`.
- Offres de RITA : la première au bout de 90 s (5 cr), puis toutes les 2 à 4 min de travail. Montant = revenu des 5 dernières minutes x durée x tentation (1,1 à 1,3), faussé par son QI. Pendant la pause d'un pot-de-vin, le joueur reste sur place : pas d'aller-retour chez Marco. Coût caché : chaque rangée épargnée (épargne, remise, et une par crédit) reste allumée et nourrit la réserve : +8 % de PV aux niveaux du dessous, +2,5 % de temps de chasse partout (+5 % de plus en bas) et un verrou de plus (une chasse) dans la salle zéro toutes les 2 rangées.
- Profils : moyen, rapide (habileté x0,92, chasse x0,85, 82 % de réussite), lent (x1,15, x1,2, 62 %), et « accepte tout » (le moyen qui dit oui à chaque offre). Le temps « oisif » (5 à 12 %) couvre l'exploration, les menus et les hésitations.
- Affichage : deux décimales sous 100 cr, entiers jusqu'au million, puis « 1,25 M ». Jamais de notation scientifique.

## 2. Jalons simulés

| Jalon | Cible | Moyen | Rapide | Lent | Accepte tout |
|---|---|---|---|---|---|
| Première vente au revendeur | — | 0h02 | 0h02 | 0h03 | 0h02 |
| Premier achat | — | 0h02 | 0h02 | 0h03 | 0h02 |
| Extincteur (palier 2), premier nouvel outil | < 15 min | 0h11 | 0h09 | 0h14 | 0h11 |
| Hache (palier 3) : fin de la tranche v0.1 | 25 à 40 min | 0h33 | 0h31 | 0h41 | 0h30 |
| Chute du Hall Général | 40 min environ | 0h37 | 0h32 | 0h46 | 0h35 |
| Chute du 1er quartier | +45 min environ | 1h18 | 1h07 | 1h36 | 1h18 |
| Masse (palier 4) | après le 1er quartier | 1h22 | 1h10 | 1h40 | 1h26 |
| Niveau −1 terminé | — | 1h25 | 1h12 | 1h45 | 1h26 |
| Chute du 2e quartier | +45 min environ | 1h59 | 1h42 | 2h23 | 1h58 |
| Robots retournés (palier 5) | 2 h environ | 2h06 | 1h50 | 2h32 | 2h05 |
| Niveau −2 terminé | — | 2h04 | 1h48 | 2h29 | 2h05 |
| Chute du 3e quartier | +45 min environ | 2h42 | 2h23 | 3h15 | 2h36 |
| Grenades IEM (palier 6) | après le 3e quartier | 2h52 | 2h31 | 3h29 | 2h37 |
| Niveau −3 terminé | — | 2h49 | 2h29 | 3h22 | 2h42 |
| Chute du 4e quartier | +45 min environ | 3h25 | 3h02 | 4h06 | 3h21 |
| Niveau −4 terminé | — | 3h33 | 3h07 | 4h15 | 3h26 |
| Chute du 5e quartier : descente vers la salle zéro | 4 h environ | 4h10 | 3h41 | 4h58 | 4h08 |
| Arrivée dans la salle zéro | — | 4h11 | 3h42 | 4h59 | 4h09 |
| Fin principale | 4 à 6 h | 4h16 | 3h47 | 5h04 | 4h15 |

## 3. Contrôles

| Profil | Cible | Simulé | Tenu |
|---|---|---|---|
| Moyen | Extincteur avant 15 min | 0h11 | oui |
| Moyen | Fin entre 4 et 6 h | 4h16 | oui |
| Moyen | Un achat voulu à 3 min de jeu au plus : part du temps | 75 % | **non** |
| Moyen | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 8,3 min | **non** |
| Moyen | Pas de creux (rien d'intéressant à acheter) | 39 min en tout, 25 min d'affilée au plus | **non** |
| Moyen | Pas de « farm » faute d'argent (moins d'1 min) | 0,5 min | oui |
| Moyen | Écart entre deux achats : 90 % sous 4 min | médiane 2,4 min, 90 % sous 8,1 min | **non** |
| Rapide | Extincteur avant 15 min | 0h09 | oui |
| Rapide | Fin entre 3 h 45 et 6 h | 3h47 | oui |
| Rapide | Un achat voulu à 3 min de jeu au plus : part du temps | 73 % | **non** |
| Rapide | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 6,3 min | **non** |
| Rapide | Pas de creux (rien d'intéressant à acheter) | 42 min en tout, 16 min d'affilée au plus | **non** |
| Rapide | Pas de « farm » faute d'argent (moins d'1 min) | 0,3 min | oui |
| Rapide | Écart entre deux achats : 90 % sous 4 min | médiane 2,3 min, 90 % sous 6,8 min | **non** |
| Lent | Extincteur avant 15 min | 0h14 | oui |
| Lent | Fin entre 4 et 6 h | 5h04 | oui |
| Lent | Un achat voulu à 3 min de jeu au plus : part du temps | 69 % | **non** |
| Lent | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 10,1 min | **non** |
| Lent | Pas de creux (rien d'intéressant à acheter) | 52 min en tout, 19 min d'affilée au plus | **non** |
| Lent | Pas de « farm » faute d'argent (moins d'1 min) | 1 min | oui |
| Lent | Écart entre deux achats : 90 % sous 4 min | médiane 2,9 min, 90 % sous 10,3 min | **non** |
| Accepte tout | Extincteur avant 15 min | 0h11 | oui |
| Accepte tout | Fin entre 4 et 6 h | 4h15 | oui |
| Accepte tout | Un achat voulu à 3 min de jeu au plus : part du temps | 54 % | **non** |
| Accepte tout | Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min | 8,9 min | **non** |
| Accepte tout | Pas de creux (rien d'intéressant à acheter) | 85 min en tout, 20 min d'affilée au plus | **non** |
| Accepte tout | Pas de « farm » faute d'argent (moins d'1 min) | 0,4 min | oui |
| Accepte tout | Écart entre deux achats : 90 % sous 4 min | médiane 3,7 min, 90 % sous 13,5 min | **non** |
| Moyen | Hache (3e palier) entre 25 et 40 min | 0h33 | oui |
| Moyen | Un quartier (et son niveau) toutes les 45 min environ (40 à 50) | 43 min en moyenne | oui |
| Moyen | Robots retournés vers 2 h (1 h 45 à 2 h 20) | 2h06 | oui |
| Moyen | Descente vers la salle zéro vers 4 h (3 h 45 à 4 h 30) | 4h10 | oui |
| Catalogue | Prix croissants dans chaque piste | aucune inversion | oui |
| Lisibilité | Plus grand montant sous 100 millions (pas de notation scientifique) | 4,14 M | oui |
| Accepte tout | Pas plus de 3 % plus rapide que le joueur qui refuse | -0.4 % | oui |
| Accepte tout | Les offres font gagner du temps au début (hache plus tôt) | 0h30 contre 0h33 | oui |
| Stratégies | Aucune stratégie plus de 3 % plus rapide que la référence | Offres acceptées quand elles arrangent : -1.6 % | oui |
| Stratégies | La ruée (outils et badges seulement) est nettement plus lente (+10 % au moins) | pas finie en 10 h | oui |
| Ordres | Les 120 ordres de quartiers finissent tous entre 4 et 6 h | 4h08 à 4h54 | oui |
| Tranche v0.1 (stricte) | De l'intro au 3e palier (hache) en 25 à 40 min | 0h27 | oui |
| Moyen, 30 graines | Fin entre 4 et 6 h pour toutes les graines | 4h12 à 4h22 | oui |
| RITA | La première lame coûte environ 2 points de QI (« −2 QI ») | 2,2 | oui |

Ce qui ne tient pas encore :

- **Achat en vue.** Le joueur moyen a un achat voulu à 3 min de jeu au plus 75 % du temps. Les dépassements (jusqu'à 8,3 min) viennent des badges et des outils, chers par construction, quand toutes les améliorations utiles de l'ère sont déjà achetées. Les creux (39 min en tout, 25 min d'affilée au plus) tombent surtout au 5e quartier, où tout le catalogue utile est déjà acheté (voir les questions ouvertes).
- **Écart entre deux achats.** Médiane 2,4 min, mais 90 % sous 8,1 min : les achats arrivent par grappes à chaque passage chez Marco et à chaque nouvelle ère de prix.

## 4. Tranche v0.1

La tranche joue le Hall Général seul, avec le catalogue de la v0.1 (« stricte » : les 11 articles prévus ; « élargie » : tout ce qui est en vente au Hall).

| Catalogue | Extincteur | Hache (3e palier) | Chute du Hall | Achats |
|---|---|---|---|---|
| stricte | 0h11 | 0h27 | 0h34 | 10 |
| elargie | 0h11 | 0h28 | 0h35 | 18 |

Achats de la tranche stricte (moyen) : 0h02 Sac à dos (7,50 cr) ; 0h02 Touches renforcées I (4,00 cr) ; 0h06 Touches renforcées II (8,50 cr) ; 0h06 Aimant de frigo (12,00 cr) ; 0h06 Calculatrice solaire (1,00 cr) ; 0h11 Extincteur (68,00 cr) ; 0h13 Givre profond (12,00 cr) ; 0h13 Casque antibruit (13,00 cr) ; 0h14 Sac de chantier (36,00 cr) ; 0h27 Hache d'incendie (340 cr).

## 5. Courbes clés

### Revenu par minute (butin, primes et offres), par tranche de 15 min

| Tranche de jeu | Moyen | Rapide | Lent | Accepte tout |
|---|---|---|---|---|
| 0h00 à 0h15 | — | — | — | — |
| 0h15 à 0h30 | 30,30 | 39,66 | 16,51 | 38,91 |
| 0h30 à 0h45 | 70,47 | 148 | 31,01 | 91,74 |
| 0h45 à 1h00 | 118 | 170 | 82,10 | 154 |
| 1h00 à 1h15 | 163 | 368 | 106 | 199 |
| 1h15 à 1h30 | 364 | 1 229 | 130 | 737 |
| 1h30 à 1h45 | 1 043 | 1 741 | 267 | 1 983 |
| 1h45 à 2h00 | 1 677 | 4 264 | 614 | 3 868 |
| 2h00 à 2h15 | 3 293 | 7 934 | 1 133 | 4 754 |
| 2h15 à 2h30 | 6 518 | 10 986 | 1 624 | 12 109 |
| 2h30 à 2h45 | 7 942 | 29 865 | 2 833 | 32 451 |
| 2h45 à 3h00 | 19 302 | 51 626 | 4 963 | 32 174 |
| 3h00 à 3h15 | 35 021 | 75 398 | 6 826 | 42 096 |
| 3h15 à 3h30 | 43 537 | 128 407 | 11 965 | 60 541 |
| 3h30 à 3h45 | 98 422 | 97 070 | 23 934 | 88 614 |
| 3h45 à 4h00 | 113 024 | 0,00 | 36 525 | 100 370 |
| 4h00 à 4h15 | 79 092 | — | 47 906 | 63 042 |
| 4h15 à 4h30 | 0,00 | — | 86 928 | — |
| 4h30 à 4h45 | — | — | 99 024 | — |
| 4h45 à 5h00 | — | — | 84 167 | — |
| 5h00 à 5h15 | — | — | 0,00 | — |

### Temps entre deux achats

| Profil | Achats | Écart médian (min) | 90 % sous (min) | Plus long (min) | Achat voulu à 3 min au plus | Plus loin (min) | Creux (min) |
|---|---|---|---|---|---|---|---|
| Moyen | 82 | 2,4 | 8,1 | 20,4 | 75 % | 8,3 | 39 |
| Rapide | 80 | 2,3 | 6,8 | 8,5 | 73 % | 6,3 | 42 |
| Lent | 86 | 2,9 | 10,3 | 29,7 | 69 % | 10,1 | 52 |
| Accepte tout | 83 | 3,7 | 13,5 | 27,3 | 54 % | 8,9 | 85 |

| Heure de jeu (moyen) | Achats | Écart moyen (min) | Plus long (min) |
|---|---|---|---|
| 0h00 à 1h00 | 24 | 2,4 | 10,5 |
| 1h00 à 2h00 | 23 | 2,1 | 9,2 |
| 2h00 à 3h00 | 24 | 2,4 | 7,7 |
| 3h00 à 4h00 | 11 | 5,5 | 20,4 |
| 4h00 à 5h00 | 0 | 0 | 0 |

### Temps par palier d'outil (arrivée et minutes passées avec cet outil en main)

| Profil | 1. Clavier de bureau | 2. Extincteur | 3. Hache d'incendie | 4. Masse | 5. Robots retournés | 6. Grenades IEM |
|---|---|---|---|---|---|---|
| Moyen | 0h00 (11 min) | 0h11 (23 min) | 0h33 (48 min) | 1h22 (44 min) | 2h06 (46 min) | 2h52 (84 min) |
| Rapide | 0h00 (9 min) | 0h09 (22 min) | 0h31 (39 min) | 1h10 (40 min) | 1h50 (41 min) | 2h31 (76 min) |
| Lent | 0h00 (14 min) | 0h14 (28 min) | 0h41 (59 min) | 1h40 (52 min) | 2h32 (56 min) | 3h29 (95 min) |
| Accepte tout | 0h00 (11 min) | 0h11 (19 min) | 0h30 (56 min) | 1h26 (39 min) | 2h05 (32 min) | 2h37 (98 min) |

### Temps par zone (moyen)

| Zone | Arrivée | Chute ou fin | Durée (min) | Rangées à éteindre | Baies du joueur | Baies des robots | QI après |
|---|---|---|---|---|---|---|---|
| Hall Général | 0h00 | 0h37 | 37,1 | 16 | 198 | 0 | 9 000 |
| Refroidissement | 0h37 | 1h18 | 39 | 28 | 360 | 0 | 5 000 |
| −1 Le Plateau | 1h18 | 1h25 | 6,5 | 6 | 108 | 0 | 4 613 |
| Vision | 1h25 | 1h59 | 33,7 | 48 | 792 | 0 | 1 800 |
| −2 La Salle des tours | 1h59 | 2h04 | 4,1 | 10 | 148 | 0 | 1 688 |
| Mémoire | 2h04 | 2h42 | 37,4 | 100 | 1044 | 736 | 600 |
| −3 L'Atelier | 2h42 | 2h49 | 5,2 | 19 | 180 | 165 | 560 |
| Énergie | 2h49 | 3h25 | 36,7 | 196 | 2524 | 1038 | 180 |
| −4 Les Archives | 3h25 | 3h33 | 6,5 | 29 | 597 | 272 | 151 |
| Voix | 3h33 | 4h10 | 36,9 | 160 | 2824 | 901 | 40 |
| Salle zéro | 4h10 | 4h16 | 4,8 | 0 | 0 | 0 | — |

## 6. Améliorations et coûts

Coût au rang par défaut ; pour les objets débloqués par la chute d'un quartier, le coût dépend du rang de cette chute (rangs 1 à 5). Achat : minute d'achat du joueur moyen.

| Id | Nom | Catégorie | Palier | Coût | Prérequis | Effet | Achat (moyen) |
|---|---|---|---|---|---|---|---|
| CAL | Calculatrice solaire | Divers | — | 1,00 cr | — | « Une calculatrice, ça peut toujours servir. » Aucun effet en jeu ; rend possible la fin « La garder » | 0h06 |
| CLV_TCH_1 | Touches renforcées I | Clavier | 1 | 4,00 cr | — | Clavier : 1,5 PV par coup (au lieu de 1) | 0h02 |
| CLV_TCH_2 | Touches renforcées II | Clavier | 1 | 8,50 cr | CLV_TCH_1 | Clavier : 2,2 PV par coup (au lieu de 1,5) | 0h06 |
| CLV_TCH_3 | Touches renforcées III | Clavier | 1 | 14,00 cr | CLV_TCH_2 | Clavier : 3 PV par coup (au lieu de 2,2) | — |
| CLV_MEC_1 | Clavier mécanique I | Clavier | 1 | 8,50 cr | — | Clavier : 3,6 coups/s (au lieu de 3) | — |
| CLV_MEC_2 | Clavier mécanique II | Clavier | 1 | 15,00 cr | CLV_MEC_1 | Clavier : 4,2 coups/s (au lieu de 3,6) | — |
| CLV_CAB | Câble spiralé | Clavier | 1 | 7,00 cr | — | Clavier : 0,5 m d'allonge, il fouette au bout de son câble ; passer d'une baie à l'autre 15 % plus vite | — |
| CLV_RET | Rétroéclairage réactif | Clavier | 1 | 20,00 cr | — | Les touches s'allument quand la pensée est à moins de 5 m : temps de chasse x0,9 | 0h19 |
| CLV_PAV | Pavé numérique | Clavier | 1 | 24,00 cr | — | La série tient 35 s entre deux critiques (au lieu de 25 s) | — |
| OUT_EXT | Extincteur | Outil | 2 | 68,00 cr | — | Palier 2. Coups de bouteille de 10 PV, 1,4 coup/s, une baie cède souvent d'un coup. Clic droit : 2 s de jet gèlent une baie en surchauffe, qui éclate au coup suivant avec tout son butin. Ouvre la barricade du 2e secteur du Hall Général | 0h11 |
| EXT_GIV | Givre profond | Extincteur | 2 | 12,00 cr | OUT_EXT | On gèle une baie en surchauffe en 1 s au lieu de 2 | 0h13 |
| EXT_BOU_1 | Bouteille de 6 kg | Extincteur | 2 | 20,00 cr | OUT_EXT | Extincteur : 13,5 PV par coup (x1,35) | 0h13 |
| EXT_BOU_2 | Bouteille de 9 kg | Extincteur | 2 | 32,00 cr | OUT_EXT, EXT_BOU_1 | Extincteur : 18 PV par coup (x1,8) | 0h19 |
| EXT_LAN | Lance longue | Extincteur | 2 | 24,00 cr | OUT_EXT | Portée du jet de 4 à 7 m : on gèle sans s'approcher (-0,6 s par baie en surchauffe) et l'on repousse les robots réparateurs (réparations x0,85) | 0h19 |
| EXT_NEI | Neige carbonique | Extincteur | 2 | 34,00 cr | OUT_EXT | Le jet gèle aussi les baies voisines : temps de gel x0,5 par baie | — |
| OUT_HCH | Hache d'incendie | Outil | 3 | 340 cr | OUT_EXT | Palier 3. 30 PV par coup, 1,2 coup/s. Trancher les boîtes de jonction enferme la pensée (chasse x0,75). Trancher le faisceau d'une rangée (il a 4 fois les PV d'une baie) puis tirer 5 s arrache ses connecteurs : ses 18 baies meurent et ne gardent que 45 % de leurs PV. Tranche les faisceaux maîtres des quartiers. Les robots réparateurs entrent en scène | 0h33 |
| HCH_FIL_1 | Fil tranchant I | Hache | 3 | 28,00 cr | OUT_HCH | Hache : 42 PV par coup (x1,4), sur les baies comme sur les faisceaux | 0h35 |
| HCH_FIL_2 | Fil tranchant II | Hache | 3 | 110 cr | OUT_HCH, HCH_FIL_1 | Hache : 60 PV par coup (x2), sur les baies comme sur les faisceaux | 0h47 |
| HCH_FIL_3 | Fil tranchant III | Hache | 3 | 190 cr | OUT_HCH, HCH_FIL_2 | Hache : 84 PV par coup (x2,8), sur les baies comme sur les faisceaux | 1h13 |
| HCH_FIL_4 | Fil tranchant IV | Hache | 3 | 770 cr | OUT_HCH, HCH_FIL_3 | Hache : 117 PV par coup (x3,9), sur les baies comme sur les faisceaux | 1h29 |
| HCH_FIL_5 | Fil tranchant V | Hache | 3 | 1 800 cr | OUT_HCH, HCH_FIL_4 | Hache : 162 PV par coup (x5,4), sur les baies comme sur les faisceaux | 1h33 |
| HCH_MAN_1 | Manche long I | Hache | 3 | 55,00 cr | OUT_HCH | Plus d'allonge : passer d'une baie à l'autre à la hache x0,88 ; on atteint les passerelles de câbles : temps de chasse x0,93 | 0h47 |
| HCH_MAN_2 | Manche long II | Hache | 3 | 320 cr | OUT_HCH, HCH_MAN_1 | Plus d'allonge : passer d'une baie à l'autre à la hache x0,78 ; on atteint les passerelles de câbles : temps de chasse x0,86 | 1h06 |
| HCH_ARR_1 | Arrache-tout I | Hache | 3 | 180 cr | OUT_HCH | Tirer arrache aussi la rangée d'en face (36 baies par geste) ; les baies arrachées ne gardent que 36 % de leurs PV | 1h06 |
| HCH_ARR_2 | Arrache-tout II | Hache | 3 | 380 cr | OUT_HCH, HCH_ARR_1 | les baies arrachées ne gardent que 28 % de leurs PV | 1h27 |
| HCH_ARR_3 | Arrache-tout III | Hache | 3 | 1 700 cr | OUT_HCH, HCH_ARR_2 | les baies arrachées ne gardent que 22 % de leurs PV | 1h52 |
| HCH_PRI | Prise ferme | Hache | 3 | 240 cr | OUT_HCH | Il suffit de reculer moins loin pour arracher : geste x0,6 | 1h23 |
| OUT_MAS | Masse | Outil | 4 | 3 100 cr | OUT_HCH ; après 1 quartier(s) tombé(s) | Palier 4 (après le 1er quartier). Maintenir pour lever (0,8 s), relâcher au sommet : 180 PV. L'onde de choc porte 35 % des dégâts à la baie suivante (le double sur un coup parfait) | 1h22 |
| MAS_TET_1 | Tête trempée I | Masse | 4 | 770 cr | OUT_MAS | Masse : 234 PV par coup (x1,3) | 1h30 |
| MAS_TET_2 | Tête trempée II | Masse | 4 | 1 500 cr | OUT_MAS, MAS_TET_1 | Masse : 306 PV par coup (x1,7) | 1h38 |
| MAS_TET_3 | Tête trempée III | Masse | 4 | 3 000 cr | OUT_MAS, MAS_TET_2 | Masse : 396 PV par coup (x2,2) | 2h07 |
| MAS_TET_4 | Tête trempée IV | Masse | 4 | 8 400 cr | OUT_MAS, MAS_TET_3 | Masse : 522 PV par coup (x2,9) | 2h17 |
| MAS_TET_5 | Tête trempée V | Masse | 4 | 15 000 cr | OUT_MAS, MAS_TET_4 | Masse : 684 PV par coup (x3,8) | 3h58 |
| MAS_FIB | Manche en fibre | Masse | 4 | 1 200 cr | OUT_MAS | On lève la masse en 0,5 s au lieu de 0,8 | 1h25 |
| MAS_LOU_1 | Tête lourde I | Masse | 4 | 2 200 cr | OUT_MAS | L'onde porte sur 2 baies devant (au lieu de 1) | 1h36 |
| MAS_LOU_2 | Tête lourde II | Masse | 4 | 19 000 cr | OUT_MAS, MAS_LOU_1 | L'onde porte sur 3 baies devant (au lieu de 2) | 2h44 |
| MAS_TRA | Onde traversante | Masse | 4 | 10 000 cr | OUT_MAS | L'onde touche aussi la baie d'en face | 2h15 |
| MAS_SEI | Séisme | Masse | 4 | 15 000 cr | OUT_MAS | Un coup parfait arrête les ventilateurs et renverse les robots à moins de 8 m : parades x0,7, réparations x0,7 | 3h04 |
| OUT_ROB | Robots retournés | Outil | 5 | 17 000 cr (rang 1 à 5 : 17 000 / 17 000 / 90 000 / 380 000 / 500 000) | OUT_HCH ; après la chute : Vision | Palier 5 (après la chute de la Vision, et au plus tôt après le 2e quartier tombé). 2 robots retournés, désignés au pointeur laser : chacun casse 90 PV/s et met 8 s de plus par baie | 2h06 |
| ROB_EQU_1 | Équipe I | Robots | 5 | 8 400 cr (rang 1 à 5 : 8 400 / 8 400 / 45 000 / 190 000 / 250 000) | OUT_ROB | 4 robots (au lieu de 2) | 2h14 |
| ROB_EQU_2 | Équipe II | Robots | 5 | 19 000 cr (rang 1 à 5 : 19 000 / 19 000 / 99 000 / 230 000 / 420 000) | OUT_ROB, ROB_EQU_1 | 8 robots (au lieu de 4) | 2h23 |
| ROB_EQU_3 | Équipe III | Robots | 5 | 68 000 cr (rang 1 à 5 : 68 000 / 68 000 / 280 000 / 380 000 / 680 000) | OUT_ROB, ROB_EQU_2 | 12 robots (au lieu de 8) | 3h06 |
| ROB_PIN_1 | Pinces I | Robots | 5 | 10 000 cr (rang 1 à 5 : 10 000 / 10 000 / 56 000 / 240 000 / 310 000) | OUT_ROB | Robots : 126 PV/s chacun (x1,4) | 2h19 |
| ROB_PIN_2 | Pinces II | Robots | 5 | 23 000 cr (rang 1 à 5 : 23 000 / 23 000 / 120 000 / 280 000 / 510 000) | OUT_ROB, ROB_PIN_1 | Robots : 180 PV/s chacun (x2) | 2h32 |
| ROB_PIN_3 | Pinces III | Robots | 5 | 68 000 cr (rang 1 à 5 : 68 000 / 68 000 / 280 000 / 380 000 / 680 000) | OUT_ROB, ROB_PIN_2 | Robots : 252 PV/s chacun (x2,8) | 3h08 |
| ROB_PIN_4 | Pinces IV | Robots | 5 | 120 000 cr (rang 1 à 5 : 120 000 / 120 000 / 280 000 / 510 000 / 920 000) | OUT_ROB, ROB_PIN_3 | Robots : 360 PV/s chacun (x4) | 3h17 |
| ROB_RAM | Ramassage | Robots | 5 | 6 300 cr (rang 1 à 5 : 6 300 / 6 300 / 34 000 / 140 000 / 190 000) | OUT_ROB | Les robots rapportent leur butin au sac ou au tube et ramassent la moitié du vôtre | 2h12 |
| ROB_POI | Pointeur vert | Robots | 5 | 12 000 cr (rang 1 à 5 : 12 000 / 12 000 / 59 000 / 140 000 / 250 000) | OUT_ROB | On désigne une rangée entière d'un clic, jusqu'à 40 m : temps passé à guider les robots de 2 % à 0,5 % | 2h55 |
| ROB_GAR | Gardes | Robots | 5 | 45 000 cr (rang 1 à 5 : 45 000 / 45 000 / 190 000 / 250 000 / 460 000) | OUT_ROB | Postés au bout d'une rangée, deux robots bloquent la pensée : temps de chasse x0,85 | — |
| OUT_IEM | Grenades IEM | Outil | 6 | 90 000 cr | OUT_MAS ; après 3 quartier(s) tombé(s) | Palier 6 (après le 3e quartier). Stock de 2 grenades. Roulée dans une allée, une grenade éteint 82 baies sur 25 m (les deux rangées) ; elles ne gardent que 3 % de leurs PV. Recharge chez le revendeur | 2h52 |
| IEM_STO_1 | Stock I | Grenades IEM | 6 | 34 000 cr | OUT_IEM | 3 grenades en stock (au lieu de 2) | 2h56 |
| IEM_STO_2 | Stock II | Grenades IEM | 6 | 79 000 cr | OUT_IEM, IEM_STO_1 | 5 grenades en stock (au lieu de 3) | — |
| IEM_VAG_1 | Vague longue I | Grenades IEM | 6 | 45 000 cr | OUT_IEM | La vague court sur 40 m : 132 baies par grenade | 2h57 |
| IEM_VAG_2 | Vague longue II | Grenades IEM | 6 | 99 000 cr | OUT_IEM, IEM_VAG_1 | La vague court sur 80 m : 266 baies par grenade | 3h28 |
| IEM_VAG_3 | Vague longue III | Grenades IEM | 6 | 140 000 cr | OUT_IEM, IEM_VAG_2 | La vague court sur 200 m : 666 baies par grenade | — |
| IEM_RIC | Ricochet | Grenades IEM | 6 | 79 000 cr | OUT_IEM | La vague tourne aux allées transversales : +50 % de baies par grenade | 3h04 |
| IEM_FAB | Fabrique | Grenades IEM | 6 | 79 000 cr | OUT_IEM | Une grenade se recharge seule toutes les 90 s | 3h00 |
| SAC_1 | Sac à dos | Sac | — | 7,50 cr | — | Sac de 60 kg (au lieu de 25) | 0h02 |
| SAC_2 | Sac de chantier | Sac | — | 36,00 cr | SAC_1 | Sac de 160 kg (au lieu de 60) | 0h16 |
| SAC_3 | Big bag | Sac | — | 220 cr | SAC_2 | Sac de 400 kg (au lieu de 160) | 0h47 |
| SAC_4 | Benne à roulettes | Sac | — | 3 600 cr | SAC_3 | Sac de 1 000 kg (au lieu de 400) | 2h43 |
| SAC_5 | Conteneur à roulettes | Sac | — | 45 000 cr | SAC_4 | Sac de 2 500 kg (au lieu de 1 000) | — |
| AIM_1 | Aimant de frigo | Aimant | — | 12,00 cr | — | Le butin vole vers soi dans un rayon de 1 m : 0,7 s de ramassage par baie (au lieu de 1,2), 93 % du butin ramassé | 0h06 |
| AIM_2 | Aimant de chantier | Aimant | — | 220 cr | AIM_1 | Le butin vole vers soi dans un rayon de 3 m : 0,4 s de ramassage par baie (au lieu de 0,7), 97 % du butin ramassé | 1h06 |
| AIM_3 | Électroaimant | Aimant | — | 3 600 cr | AIM_2 | Le butin vole vers soi dans un rayon de 6 m : 0,15 s de ramassage par baie (au lieu de 0,4), 100 % du butin ramassé | 1h41 |
| TUB_1 | Borne pneumatique | Tubes | — | 330 cr | — | Le sac part au revendeur par une borne du hall en 12 s, commission de 10 % ; achats livrés par le tube | 1h13 |
| TUB_2 | Réseau pneumatique | Tubes | — | 4 500 cr | TUB_1 | Le sac part au revendeur par une borne du hall en 5 s, commission de 8 % ; achats livrés par le tube | 2h10 |
| TUB_3 | Envoi automatique | Tubes | — | 23 000 cr | TUB_2 | Le sac part seul quand il est plein, commission de 5 % ; achats livrés par le tube | 2h53 |
| THE_GAN | Gants isolants | Protections | — | 24,00 cr | — | La chaleur ne ralentit plus que de 15 % (au lieu de 30 %) | 0h26 |
| THE_COM | Combinaison aluminisée | Protections | — | 1 500 cr (rang 1 à 5 : 1 500 / 8 400 / 45 000 / 190 000 / 250 000) | THE_GAN ; après la chute : Refroidissement | Après la chute du Refroidissement. La chaleur ne ralentit plus que de 4,5 % | 1h44 |
| THE_VEN | Ventilateur de poche | Protections | — | 2 200 cr (rang 1 à 5 : 2 200 / 12 000 / 59 000 / 140 000 / 250 000) | THE_COM ; après la chute : Refroidissement | Plus aucun ralentissement ni ondulation de l'image dans la chaleur | 2h43 |
| CAS | Casque antibruit | Chasse | — | 13,00 cr | — | Le chuchotement de la pensée est plus fort et mieux placé : temps de chasse x0,9 | 0h14 |
| LAM_1 | Lampe puissante | Chasse | — | 62,00 cr | — | Temps de chasse x0,95 ; dans le noir (Énergie tombée), plus de déplacements ralentis | 0h47 |
| LAM_2 | Lampe UV | Chasse | — | 1 500 cr | LAM_1 | La traînée de la pensée dure 3 s de plus : temps de chasse x0,85 (au lieu de x0,95) | 1h43 |
| CHS_ECH_1 | Touche Échap I | Chasse | — | 20,00 cr | — | Butin des critiques x1,25 | 0h26 |
| CHS_ECH_2 | Touche Échap II | Chasse | — | 89,00 cr | CHS_ECH_1 | Butin des critiques x1,5 | 1h06 |
| CHS_ECH_3 | Touche Échap III | Chasse | — | 130 cr | CHS_ECH_2 | Butin des critiques x1,8 | 1h06 |
| CHS_ECH_4 | Touche Échap IV | Chasse | — | 1 200 cr | CHS_ECH_3 | Butin des critiques x2,15 | 1h32 |
| CHS_ECH_5 | Touche Échap V | Chasse | — | 3 400 cr | CHS_ECH_4 | Butin des critiques x2,6 | 2h09 |
| CHS_ECH_6 | Touche Échap VI | Chasse | — | 6 200 cr | CHS_ECH_5 | Butin des critiques x3,1 | 2h29 |
| CHS_ECH_7 | Touche Échap VII | Chasse | — | 32 000 cr | CHS_ECH_6 | Butin des critiques x3,7 | 3h27 |
| CHS_ECH_8 | Touche Échap VIII | Chasse | — | 75 000 cr | CHS_ECH_7 | Butin des critiques x4,5 | 3h38 |
| SEM | Semelles antidérapantes | Équipement | — | 89,00 cr | — | On ne glisse plus sur le sol mouillé : parades x0,85 | 1h26 |
| BDG_1 | Badge du 1er quartier | Badge | — | 100 cr | — ; voir l'effet | Ouvre le hall du quartier choisi en 1er (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès le 3e secteur du Hall Général | 0h24 |
| BDG_2 | Badge du 2e quartier | Badge | — | 1 300 cr | — ; voir l'effet | Ouvre le hall du quartier choisi en 2e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 1er quartier | 0h58 |
| BDG_3 | Badge du 3e quartier | Badge | — | 12 000 cr | — ; voir l'effet | Ouvre le hall du quartier choisi en 3e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 2e quartier | 2h05 |
| BDG_4 | Badge du 4e quartier | Badge | — | 62 000 cr | — ; voir l'effet | Ouvre le hall du quartier choisi en 4e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 3e quartier | 2h40 |
| BDG_5 | Badge du 5e quartier | Badge | — | 320 000 cr | — ; voir l'effet | Ouvre le hall du quartier choisi en 5e (vert, ambre, bleu, violet ou rouge) ; même prix quel que soit le quartier ; en vente dès l'entrée dans le 4e quartier | 3h25 |
| BDG_N1 | Badge du sous-sol −1 | Badge | — | 800 cr | — ; voir l'effet | Allume le bouton −1 du monte-charge : −1 Le Plateau ; en vente dès l'entrée dans le 1er quartier | 0h43 |
| BDG_N2 | Badge du sous-sol −2 | Badge | — | 7 500 cr | — ; voir l'effet | Allume le bouton −2 du monte-charge : −2 La Salle des tours ; en vente dès l'entrée dans le 2e quartier | 1h49 |
| BDG_N3 | Badge du sous-sol −3 | Badge | — | 38 000 cr | — ; voir l'effet | Allume le bouton −3 du monte-charge : −3 L'Atelier ; en vente dès l'entrée dans le 3e quartier | 2h28 |
| BDG_N4 | Badge du sous-sol −4 | Badge | — | 200 000 cr | — ; voir l'effet | Allume le bouton −4 du monte-charge : −4 Les Archives ; en vente dès l'entrée dans le 4e quartier | 3h14 |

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

Après la chute du Refroidissement, 35 % des baies des quartiers et 50 % de celles des niveaux sont brûlantes : puces x1,8, barrettes x1,3.

## 8. Outils

| Palier | Outil | Arrivée visée | Frappe | Particularité |
|---|---|---|---|---|
| 1 | Clavier de bureau | Départ | 1 PV x 3/s | 9 coups par baie de base |
| 2 | Extincteur | Avant 15 min | 10 PV x 1,4/s | gel 2 s puis un coup sur les baies en surchauffe |
| 3 | Hache d'incendie | 25 à 40 min | 30 PV x 1,2/s | faisceau = 4 x PV d'une baie, tirer 5 s : 18 baies mortes à 45 % de PV ; chasse x0,75 |
| 4 | Masse | Après le 1er quartier | 180 PV par coup, levée 0,8 s + 0,4 s | onde 35 % sur la baie suivante, double sur un coup parfait |
| 5 | Robots retournés | Après la Vision, vers 2 h | 90 PV/s par robot | +8 s par baie ; 2 robots, puis 4, 8, 12 |
| 6 | Grenades IEM | Après le 3e quartier | 82 baies par grenade | baies mortes à 3 % de PV ; recharge 9 s de revenu par grenade, au comptoir |

## 9. Chasse, critiques et série

| Chasse (moyen) | Valeur |
|---|---|
| Critiques réussis | 337 |
| Chasses ratées | 108 |
| Réussite | 76 % |
| Série la plus longue | 9 |
| Multiplicateur de série moyen | 1,16 |
| Part du butin venue des critiques | 23 % |
| Temps passé à chasser | 41 min (16 %) |

| Série | Butin du critique | Points de QI du critique |
|---|---|---|
| 1 et plus | x1 | x1 |
| 2 et plus | x1,25 | x1,5 |
| 4 et plus | x1,5 | x2 |
| 7 et plus | x2 | x3 |

## 10. QI de RITA

| Étape | QI au jalon | Atteint (moyen) | P0 de l'étape suivante |
|---|---|---|---|
| Départ | 14 000 | 0h00 | 2 240 |
| Hall Général tombé | 9 000 | 0h37 | 3 940 |
| 1er quartier | 5 000 | 1h18 | 7 570 |
| 2e quartier | 1 800 | 1h59 | 13 930 |
| 3e quartier | 600 | 2h42 | 28 690 |
| 4e quartier | 180 | 3h25 | 30 590 |
| 5e quartier | 40 | 4h10 | — |
| Salle zéro | 3 | 4h16 | — |

| Palier du visage | QI | Atteint (moyen) | Effets |
|---|---|---|---|
| Haute définition | au-dessus de 5 000 | 0h00 | chasse x1, réussite x1, défenses x1 |
| Polygones | au-dessus de 1 800 | 1h18 | chasse x0,92, réussite x1,03, défenses x0,85 |
| Pixels | au-dessus de 600 | 1h59 | chasse x0,85, réussite x1,06, défenses x0,7 |
| ASCII | au-dessus de 40 | 2h42 | chasse x0,78, réussite x1,1, défenses x0,5 |
| Smiley | 40 et moins | 4h11 | chasse x0,7, réussite x1,15, défenses x0,3 |

La première lame coûte 2,2 points de QI au joueur (le « −2 QI » du brouillon).

## 11. Offres de RITA et compromission

| Offre (accepte tout) | Proposées | Acceptées | Montant accepté |
|---|---|---|---|
| Pot-de-vin | 34 | 34 | 393 892 cr |
| Épargne | 8 | 8 | 228 254 cr |
| Dernier recours | 6 | 6 | 232 190 cr |
| Remise | 3 | 3 | 0,00 cr |
| À crédit | 7 | 7 | 98 500 cr |
| Cadeau | 4 | 4 | 77 300 cr |
| Troc | 1 | 1 | 320 000 cr |

| Négociation | Valeur |
|---|---|
| Offres faites au joueur moyen (refusées) | 69 |
| Points de compromission (accepte tout) | 75 |
| Seuil de compromission | 25 |
| Rangées épargnées en réserve | 28 |
| Verrous dans la salle zéro | 14 |
| Argent venu des offres | 1,03 M cr |
| Hache (accepte tout / moyen) | 0h30 / 0h33 |
| Fin (accepte tout / moyen) | 4h15 / 4h16 (-0.4 %) |

## 12. Pas de stratégie dominante

| Stratégie (profil moyen) | Fin | Écart | Hache | Achats |
|---|---|---|---|---|
| Équilibrée (référence) | 4h16 | +0.0 % | 0h33 | 82 |
| Tout pour la frappe (et le sac) | 7h43 | +80.9 % | 0h34 | 58 |
| Tout pour la chasse (et le sac) | pas finie en 10 h | — | 0h41 | 39 |
| Tout pour le ramassage | 9h30 | +122.8 % | 0h32 | 31 |
| Ruée : outils et badges seulement | pas finie en 10 h | — | 0h42 | 13 |
| Offres acceptées quand elles arrangent | 4h12 | -1.6 % | 0h33 | 83 |
| Accepte tout, puis casse les rangées épargnées après la Mémoire | 4h15 | -0.3 % | 0h30 | 83 |

Les 120 ordres de quartiers : fin entre 4h08 et 4h54 (médiane 4h42). Le plus rapide : Voix, Vision, Refroidissement, Énergie, Mémoire ; le plus lent : Refroidissement, Mémoire, Énergie, Voix, Vision.

30 graines (moyen) : fin de 4h12 à 4h22 (médiane 4h17) ; hache de 0h31 à 0h35.

## 13. Lisibilité des montants

| Lisibilité | Valeur |
|---|---|
| Plus grosse somme en poche (moyen) | 4,14 M cr |
| Objet le plus cher | Badge du 5e quartier : 320 000 cr |
| Plus grosse offre de RITA (moyen) | 200 000 cr |
| Fin des décimales (100 cr en poche) | 0h30 |
| Premier montant en millions (« M ») | 3h41 |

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
| Data/Economy/EconomyConfig.asset | eraIncomePerMinuteCents | long[13] | h1 850, h2 2010, h3 3440, q1a 11100, q1b 15900, q2a 76900, q2b 150000, q3a 420000, q3b 770000, q4a 2250000, q4b 3950000, q5a 9430000, q5b 9260000 | nouveau, outil d'équilibrage |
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
| Data/Racks/Rack_Hall.asset | stages (porte, lames, cartes, ventilateurs) | RackStage[] | Porte vitrée x1 à 2 PV ; Lame x6 à 1 PV ; Carte x6 à 0 PV ; Ventilateur x2 à 0,5 PV | existant |
| Data/Racks/Rack_Hall.asset | iqPerHit (par lame) | int | 1 | existant |
| Data/Racks/Rack_Hall.asset | iqPerStage (par baie éteinte) | int | 2 | existant |
| Data/Racks/Rack_Hall.asset | iqCriticalBonus | int | 10 x multiplicateur de série | existant |
| Data/Racks/Rack_Hall.asset | rowsToClear, rowsPerSector | int[3] | [4, 5, 7] / [5, 6, 8] | nouveau |
| Data/Racks/Rack_Hall.asset | sectorHealthMultiplier, sectorValueMultiplier | float[3] | [1.0, 3.0, 6.0] / [1.0, 2.0, 3.5] | nouveau |
| Data/Racks/Rack_Hall.asset | overheatShare, defenseShare, repairShare | float | [0.1, 0.25, 0.3] / 0,03 / 0,05 | nouveau |
| Data/Racks/Rack_Hall.asset | huntSeconds | float | 11 | nouveau |
| Data/Racks/Rack_Hall.asset | heartBays, heartBonusBays | int | 25 / 60 | nouveau |
| Data/Racks/Rack_Rang1.asset | maxHealth | float | 126 | existant |
| Data/Racks/Rack_Rang1.asset | valueMultiplier, rowsToClear | float, int | 7 / 7 par secteur | nouveau |
| Data/Racks/Rack_Rang1.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,15 / 0,08 / 0,08 / 12 | nouveau |
| Data/Racks/Rack_Rang2.asset | maxHealth | float | 360 | existant |
| Data/Racks/Rack_Rang2.asset | valueMultiplier, rowsToClear | float, int | 22 / 12 par secteur | nouveau |
| Data/Racks/Rack_Rang2.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,17 / 0,1 / 0,09 / 12,5 | nouveau |
| Data/Racks/Rack_Rang3.asset | maxHealth | float | 990 | existant |
| Data/Racks/Rack_Rang3.asset | valueMultiplier, rowsToClear | float, int | 65 / 25 par secteur | nouveau |
| Data/Racks/Rack_Rang3.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,19 / 0,12 / 0,1 / 13 | nouveau |
| Data/Racks/Rack_Rang4.asset | maxHealth | float | 2 520 | existant |
| Data/Racks/Rack_Rang4.asset | valueMultiplier, rowsToClear | float, int | 180 / 49 par secteur | nouveau |
| Data/Racks/Rack_Rang4.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,21 / 0,14 / 0,11 / 13,5 | nouveau |
| Data/Racks/Rack_Rang5.asset | maxHealth | float | 6 300 | existant |
| Data/Racks/Rack_Rang5.asset | valueMultiplier, rowsToClear | float, int | 480 / 40 par secteur | nouveau |
| Data/Racks/Rack_Rang5.asset | overheatShare, defenseShare, repairShare, huntSeconds | float | 0,23 / 0,16 / 0,12 / 14 | nouveau |
| Data/Racks/Rack_Niveau*.asset | healthMultiplier, valueMultiplier, rowsToClear | float, int[4] | 1,3 / 2 / [6, 10, 19, 29] | nouveau |
| Data/Racks/Rack_<quartier>.asset | districtHealth, districtValue, lootMix | float, dict | Vision 1,1/1,15 ; Mémoire 0,95/1 ; Refroidissement 0,95/0,95 ; Énergie 1,05/1 ; Voix 1/1 | nouveau |
| Data/Tools/Tool_1_clavier.asset | damage | float | 1 | existant |
| Data/Tools/Tool_1_clavier.asset | swingInterval | float (s) | 0,333 | existant |
| Data/Tools/Tool_2_extincteur.asset | damage | float | 10 | existant |
| Data/Tools/Tool_2_extincteur.asset | swingInterval | float (s) | 0,714 | existant |
| Data/Tools/Tool_2_extincteur.asset | priceCents | int | 6800 | existant |
| Data/Tools/Tool_2_extincteur.asset | gel_s | float | 2 | nouveau |
| Data/Tools/Tool_3_hache.asset | damage | float | 30 | existant |
| Data/Tools/Tool_3_hache.asset | swingInterval | float (s) | 0,833 | existant |
| Data/Tools/Tool_3_hache.asset | priceCents | int | 34000 | existant |
| Data/Tools/Tool_3_hache.asset | coupe_s | float | 1,5 | nouveau |
| Data/Tools/Tool_3_hache.asset | arrache_s | float | 5 | nouveau |
| Data/Tools/Tool_3_hache.asset | piege | float | 0,75 | nouveau |
| Data/Tools/Tool_3_hache.asset | faisceau_pv | float | 4 | nouveau |
| Data/Tools/Tool_4_masse.asset | damage | float | 180 | existant |
| Data/Tools/Tool_4_masse.asset | priceCents | int | 310000 | existant |
| Data/Tools/Tool_4_masse.asset | retour_s | float | 0,4 | nouveau |
| Data/Tools/Tool_4_masse.asset | onde | float | 0,35 | nouveau |
| Data/Tools/Tool_4_masse.asset | parfait | float | 2 | nouveau |
| Data/Tools/Tool_5_robots.asset | priceCents | int | 1700000 | existant |
| Data/Tools/Tool_5_robots.asset | dps | float | 90 | nouveau |
| Data/Tools/Tool_5_robots.asset | surcout_s | float | 8 | nouveau |
| Data/Tools/Tool_6_iem.asset | priceCents | int | 9000000 | existant |
| Data/Tools/Tool_6_iem.asset | rangees | float | 2 | nouveau |
| Data/Tools/Tool_6_iem.asset | reste | float | 0,03 | nouveau |
| Data/Tools/Tool_6_iem.asset | lancer_s | float | 3 | nouveau |
| Data/Tools/Tool_6_iem.asset | recharge_min | float | 0,15 | nouveau |
| Data/Tools/Tool_*.asset | criticalMultiplier | float | 3 | existant |
| Data/Upgrades/Upgrade_<id>.asset | priceCents, kind, value | int, UpgradeKind, float | voir upgrades.csv (coût x 100) | existant |
| Data/Rita/Rita.asset | startingIq | int | 14 000 | existant |
| Data/Rita/Rita.asset | iqMilestones | int[8] | 14000, 9000, 5000, 1800, 600, 180, 40, 3 | nouveau |
| Data/Rita/Rita.asset | iqDecayPoints (P0) | float[6] | 2 240, 3 940, 7 570, 13 930, 28 690, 30 590 | nouveau |
| Data/Rita/Rita.asset | iqFloorShare | float | 0,1 | nouveau |
| Data/Rita/Rita.asset | faceTierThresholds | int[4] | 5000, 1800, 600, 40 | nouveau |
| Data/Rita/Rita.asset | huntOpportunitySeconds, critLootBays, critGaugeBays | float | 20 / 3 / 4 | nouveau |
| Data/Rita/Rita.asset | streakWindowSeconds, streakTiers | float, (int, float, float)[] | 25 ; 1: x1 butin, x1 QI, 2: x1,25 butin, x1,5 QI, 4: x1,5 butin, x2 QI, 7: x2 butin, x3 QI | nouveau |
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

## 15. Questions ouvertes

1. Règle des 3 min : avec ce catalogue, le joueur moyen a un achat voulu à 3 min au plus environ les trois quarts du temps. Les manques viennent des badges et outils chers et des fins de quartier où tout est acheté. Proposition : Marco agrandit son commerce à chaque quartier tombé (déjà prévu) ; lui donner 3 à 4 objets propres à chaque quartier, à 2 à 4 min de revenu, pour combler ces trous. À valider avant de chiffrer.
2. Pause d'un pot-de-vin : le modèle oblige le joueur à rester sur place. S'il peut aller vendre chez Marco pendant la pause, accepter les pots-de-vin au bon moment devient la meilleure stratégie (4 % plus rapide).
3. Réserve et Mémoire : le modèle garde la réserve après la chute de la Mémoire (elle oublie ses promesses, pas ses rangées allumées). Le brouillon de design dit qu'elle l'efface : à trancher, car l'effacer rend « accepte tout » nettement plus rapide.
4. Une baie morte (arrachée, grenade) compte-t-elle pour sa rangée avant d'être récoltée ? Le modèle la compte à la récolte. La compter tout de suite accélère beaucoup la hache et les grenades.
5. Fin de partie : au 5e quartier, tout le catalogue utile est acheté et l'argent s'empile (plus de 3 M). Faut-il un puits d'argent final (par exemple des objets de collection chez Marco) ou un 5e quartier plus court ?
6. Hall Général : 4, 5 et 7 rangées à éteindre dans des secteurs de 5, 6 et 8 (16 rangées, 288 baies, plus 25 au Guichet) ; l'aile de la v0.1 en prévoit 18 de 18 baies. Faut-il aligner l'une sur l'autre ?
7. Les deux sacs ajoutés (benne à roulettes, conteneur), les badges des niveaux du dessous, les antiquités des niveaux et les pistes chiffrées (Tête trempée, Pinces, Touche Échap en 8 niveaux) ne sont pas dans le brouillon de design : à valider.
8. Grenades rechargées au comptoir de Marco seulement (pas d'explosifs dans les tubes) : c'est ce qui donne du sens au stock et à la Fabrique. À valider.
9. Les badges des quartiers se vendent dès l'entrée dans le quartier précédent (à 8 min de revenu), pour donner un but à la fin de chaque quartier. À valider.
10. Monnaie affichée : € ou $ selon la langue, avec les mêmes nombres, ou une monnaie inventée ?
11. Ordre par défaut des quartiers (Refroidissement, Vision, Mémoire, Énergie, Voix) et seuil de compromission (25 points) : à confirmer avec les fins.
12. L'épargne paie la moitié tout de suite et le reste à la chute du quartier, si la promesse est tenue : à valider.
13. Le clavier de bureau a sept améliorations, mais l'extincteur arrive à 11 min : quatre ne se remboursent pas à temps pour le joueur moyen. Les garder pour le plaisir des premières minutes, ou les fondre en trois ?
