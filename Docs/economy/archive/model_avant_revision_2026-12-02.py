#!/usr/bin/env python3
"""FORCE QUIT : modèle économique chiffré.

Simule un joueur par pas de DT secondes, de la sortie du monte-charge jusqu'à la fin
principale : le Hall Général (trois secteurs et le Guichet), les cinq quartiers dans
l'ordre choisi (quatre secteurs et un cœur chacun), un niveau du dessous après chacun
des quatre premiers quartiers, puis la salle zéro.

Unité monétaire : l'euro en français ; l'anglais affiche le même nombre en dollars (GDD).
La tranche v0.1 (v01="stricte" ou "elargie") joue l'aile sud-est du Hall Général jusqu'à
l'aile rasée, sans armoires ni Guichet.
Les constantes en majuscules sont les valeurs de départ des ScriptableObjects ;
ECONOMIE.md en donne la liste complète. Bibliothèque standard seule.

Usage :
  python3 -I model.py                  rapport complet (Markdown) sur la sortie standard
  python3 -I model.py --rapide         sans le balayage des 120 ordres ni des graines
  python3 -I model.py --ecrire         écrit aussi upgrades.csv et ECONOMIE.md à côté du script
  python3 -I model.py --verifier       contrôle les cibles ; code de sortie 1 si une cible manque
  python3 -I model.py --calibrer       recalcule indices de prix, jauges et P0 (valeurs à recopier)
  python3 -I model.py --journal moyen  journal des achats et des jalons d'une partie
"""
import argparse
import csv
import itertools
import math
import os
import random
import statistics
import sys
from collections import defaultdict, deque

ICI = os.path.dirname(os.path.abspath(__file__))

# =============================================================================== réglages
DT = 2.0
GRAINE = 1
DUREE_MAX_S = 10 * 3600.0
BAIES_PAR_RANGEE = 18
LARGEUR_BAIE_M = 0.6
HORIZON_ACHAT_S = 3600.0
EN_VUE_MAX_MIN = 3.0
ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

# =============================================================================== butin
# Prix de base, au Hall Général. Ferraille au kilo, composants à la pièce.
BUTIN = {
    "verre": {"fr": "Verre", "en": "Glass", "unite": "kg", "prix": 0.05, "kg": 1.0, "ferraille": True},
    "cuivre": {"fr": "Cuivre", "en": "Copper", "unite": "kg", "prix": 0.60, "kg": 1.0, "ferraille": True},
    "puce": {"fr": "Puce", "en": "Chip", "unite": "pièce", "prix": 0.03, "kg": 0.005, "ferraille": False},
    "barrette": {"fr": "Barrette de mémoire", "en": "Memory stick", "unite": "pièce", "prix": 0.20, "kg": 0.02,
                 "ferraille": False},
    "gpu": {"fr": "Carte graphique", "en": "Graphics card", "unite": "pièce", "prix": 6.00, "kg": 0.8,
            "ferraille": False},
    "antique": {"fr": "Antiquité (tour beige, modem, écran cathodique)", "en": "Antique (beige tower, modem, CRT)",
                "unite": "pièce", "prix": 2.00, "kg": 3.0, "ferraille": False},
}
PUCES_CHAUDES = {"puce": 1.8, "barrette": 1.3}
FERRAILLE_EXPOSANT = 0.5

# =============================================================================== la baie
# Baie standard du Hall Général. PV en coups de clavier de départ (1 PV par coup).
# Une carte n'a pas de PV : elle claque quand sa lame tombe et crache ses puces.
ELEMENTS = [
    {"id": "porte", "fr": "Porte vitrée", "en": "Glass door", "n": 1, "pv": 2.0, "butin": {"verre": 0.6}},
    {"id": "lame", "fr": "Lame", "en": "Blade", "n": 6, "pv": 1.0, "butin": {"cuivre": 0.05, "barrette": 0.25}},
    {"id": "carte", "fr": "Carte", "en": "Card", "n": 6, "pv": 0.0, "butin": {"puce": 2.0, "gpu": 0.05 / 6}},
    {"id": "ventilateur", "fr": "Ventilateur", "en": "Fan", "n": 2, "pv": 0.5, "butin": {"cuivre": 0.05}},
]
PV_BAIE = sum(e["n"] * e["pv"] for e in ELEMENTS)
_c = defaultdict(float)
for _e in ELEMENTS:
    for _k, _q in _e["butin"].items():
        _c[_k] += _e["n"] * _q
COMPO_BAIE = dict(_c)
VALEUR_BAIE = sum(q * BUTIN[k]["prix"] for k, q in COMPO_BAIE.items())
KG_BAIE = sum(q * BUTIN[k]["kg"] for k, q in COMPO_BAIE.items())
LAMES_PAR_BAIE = 6
PROF_PV = 0.45
PROF_BUTIN = 0.30

# =============================================================================== les zones
HALL = {
    "fr": "Hall Général", "en": "Main Hall", "pv": 1.0, "valeur": 1.0,
    "rangees": [6, 6, 6], "taille": [6, 6, 6], "pv_secteurs": [1.0, 3.0, 6.0],
    "valeur_secteurs": [1.0, 2.0, 3.5],
    "surchauffe": [0.10, 0.25, 0.30], "surchauffe_des_s": 600.0,
    "defense": 0.03, "reparation": 0.05, "chasse_s": 11.0, "trajet_s": 50.0,
    "coeur": {"fr": "le Guichet", "en": "the Front Desk", "baies": 25, "prime": 60, "geste_s": 30.0},
}
# La difficulté et la valeur suivent le rang d'attaque (1er à 5e quartier), pas le nom.
RANGS = [
    {"pv": 14.0, "valeur": 7.0, "rangees": 7, "surchauffe": 0.15, "defense": 0.08, "reparation": 0.08,
     "chasse_s": 12.0},
    {"pv": 40.0, "valeur": 22.0, "rangees": 15, "surchauffe": 0.17, "defense": 0.10, "reparation": 0.09,
     "chasse_s": 12.5},
    {"pv": 110.0, "valeur": 65.0, "rangees": 27, "surchauffe": 0.19, "defense": 0.12, "reparation": 0.10,
     "chasse_s": 13.0},
    {"pv": 280.0, "valeur": 180.0, "rangees": 54, "surchauffe": 0.21, "defense": 0.14, "reparation": 0.11,
     "chasse_s": 13.5},
    {"pv": 700.0, "valeur": 480.0, "rangees": 50, "surchauffe": 0.23, "defense": 0.16, "reparation": 0.12,
     "chasse_s": 14.0},
]
QUARTIER_COMMUN = {"secteurs": 4, "taille_rangees": 110, "trajet_s": 60.0,
                   "coeur": {"baies": 30, "prime": 60, "geste_s": 40.0}}

QUARTIERS = {
    "vision": {"fr": "Vision", "en": "Vision", "couleur": "vert", "pv": 1.10, "valeur": 1.15,
               "compo": {"gpu": 10.0, "verre": 1.5}, "coeur_fr": "l'Œil", "coeur_en": "the Eye"},
    "memoire": {"fr": "Mémoire", "en": "Memory", "couleur": "ambre", "pv": 0.95, "valeur": 1.00,
                "compo": {"barrette": 3.0, "cuivre": 1.2}, "coeur_fr": "le Carrousel", "coeur_en": "the Carousel"},
    "refroidissement": {"fr": "Refroidissement", "en": "Cooling", "couleur": "bleu givré", "pv": 0.95,
                        "valeur": 0.95, "compo": {"cuivre": 3.0, "verre": 0.5},
                        "coeur_fr": "l'Échangeur", "coeur_en": "the Exchanger"},
    "energie": {"fr": "Énergie", "en": "Power", "couleur": "violet", "pv": 1.05, "valeur": 1.00,
                "compo": {"cuivre": 2.5, "puce": 0.8}, "coeur_fr": "le Grand Transformateur",
                "coeur_en": "the Great Transformer", "surchauffe": 1.5},
    "voix": {"fr": "Voix", "en": "Voice", "couleur": "rouge", "pv": 1.00, "valeur": 1.00,
             "compo": {"cuivre": 2.0, "puce": 1.5}, "coeur_fr": "le Central", "coeur_en": "the Exchange Desk"},
}
CHUTE = {
    "vision": {"chasse": 0.85, "reparation": 0.50,
               "fr": "robots aveugles : le palier 5 s'achète ; elle ne voit plus le joueur (chasse ×0,85) ; "
                     "réparations ×0,5",
               "en": "blind robots: tier 5 can be bought; she can no longer see the player (hunt ×0.85); "
                     "repairs ×0.5"},
    "memoire": {"chasse": 0.90, "reparation": 0.50, "promesses": True,
                "fr": "elle oublie ses promesses (casser une rangée épargnée n'est plus une trahison, plus "
                      "d'épargne, de remise ni de crédit) et ses dettes (crédits non versés perdus) ; chasse ×0,9 ; "
                      "réparations ×0,5",
                "en": "she forgets her promises (breaking a spared row is no longer a betrayal; no more spare, "
                      "discount or credit offers) and her debts (unpaid credits are lost); hunt ×0.9; repairs ×0.5"},
    "refroidissement": {"chaleur": True,
                        "fr": "la chaleur monte : 35 % des baies des quartiers et 50 % des niveaux du dessous sont "
                              "brûlantes (puces ×1,8, barrettes ×1,3 ; -30 % de vitesse sans protections)",
                        "en": "heat rises: 35% of district bays and 50% of lower-level bays are scorching (chips "
                              "×1.8, sticks ×1.3; -30% speed without protection)"},
    "energie": {"chasse": 0.80, "defense": 0.60, "noir": True,
                "fr": "les halls encore debout dans le noir : une baie sur cinq déjà morte (35 % de ses PV), "
                      "la pensée se voit de loin (chasse ×0,8), parades ×0,6, déplacements +15 % sans lampe "
                      "puissante",
                "en": "remaining halls go dark: one bay in five already dead (35% HP left), the thought shows "
                      "from afar (hunt ×0.8), defenses ×0.6, moving +15% without the bright lamp"},
    "voix": {"defense": 0.50, "pv": 0.90,
             "fr": "plus que des sous-titres puis des bips : parades ×0,5 ; lignes coupées (PV des baies ×0,9)",
             "en": "only subtitles, then beeps: defenses ×0.5; cut lines (bay HP ×0.9)"},
}
ORDRE_DEFAUT = ["refroidissement", "vision", "memoire", "energie", "voix"]
NOIR = {"part_morte": 0.20, "reste": 0.35, "deplacement": 1.15}

NIVEAUX = [
    {"fr": "−1 Le Plateau", "en": "−1 The Floor"},
    {"fr": "−2 La Salle des tours", "en": "−2 The Tower Room"},
    {"fr": "−3 L'Atelier", "en": "−3 The Workshop"},
    {"fr": "−4 Les Archives", "en": "−4 The Archives"},
]
NIVEAU = {"rangees": [7, 12, 20, 38], "pv": 1.3, "valeur": 2.0, "defense": 0.5, "surchauffe": 0.10,
          "chasse_s": 10.0, "trajet_s": 70.0}
COMPO_NIVEAU = {"verre": 0.3, "cuivre": 0.5, "puce": 16.0, "barrette": 1.0, "antique": 0.3}

# =============================================================================== outils
OUTILS = {
    "clavier": {"fr": "Clavier de bureau", "en": "Office keyboard", "palier": 1, "degats": 1.0, "cadence": 3.0},
    "extincteur": {"fr": "Extincteur", "en": "Fire extinguisher", "palier": 2, "degats": 10.0, "cadence": 1.4,
                   "gel_s": 2.0},
    "hache": {"fr": "Hache d'incendie", "en": "Fire axe", "palier": 3, "degats": 30.0, "cadence": 1.2,
              "coupe_s": 1.5, "arrache_s": 5.0, "piege": 0.75, "faisceau_pv": 4.0},
    "masse": {"fr": "Masse", "en": "Sledgehammer", "palier": 4, "degats": 180.0, "retour_s": 0.4,
              "onde": 0.35, "parfait": 2.0},
    "robots": {"fr": "Robots retournés", "en": "Turned robots", "palier": 5, "dps": 90.0, "surcout_s": 8.0},
    "iem": {"fr": "Grenades IEM", "en": "EMP grenades", "palier": 6, "rangees": 2, "reste": 0.03,
            "lancer_s": 3.0, "recharge_min": 0.15},
}
HITTERS = ("clavier", "extincteur", "hache", "masse")
OUTIL_ID = {"extincteur": "OUT_EXT", "hache": "OUT_HCH", "masse": "OUT_MAS", "robots": "OUT_ROB",
            "iem": "OUT_IEM"}

PARAMS_DEPART = {
    "clv_deg": 1.0, "clv_cad": 1.0, "clv_dep": 1.0,
    "ext_deg": 1.0, "gel_s": 2.0, "gel_mult": 1.0, "ext_portee": 0.0, "rep_lance": 1.0,
    "hch_deg": 1.0, "hch_dep": 1.0, "arr_baies": 18, "arr_reste": 0.45, "arr_geste": 1.0,
    "mas_deg": 1.0, "mas_leve": 0.8, "mas_avant": 1, "mas_traverse": 0, "seisme": 0,
    "rob_n": 0, "rob_dps": 1.0, "rob_ram": 0, "rob_gestion": 0.02,
    "iem_stock": 0, "iem_vague": 25.0, "iem_ric": 1.0, "iem_fab": 0.0,
    "sac_kg": 25.0, "aim_t": 1.2, "aim_eff": 0.85, "tube": 0,
    "prot": 0.0, "semelles": 0, "lampe": 0, "ech": 1.0, "serie_s": 25.0,
    "ch_casque": 1.0, "ch_retro": 1.0, "ch_lampe": 1.0, "ch_manche": 1.0, "ch_gardes": 1.0,
}

# Objets propres à chaque quartier, vendus par Marco dès l'entrée dans ce quartier. Ils changent le geste
# ou le butin du quartier, et seulement là. Prix : minutes de revenu de la demi-ère où le quartier est
# attaqué (0 : 1re moitié, 1 : 2e moitié). (id, clé d'effet, fr, en, type, multiplicateur, moitié,
# minutes, effet fr, effet en). Type "t" : temps de travail ; "v" : valeur du butin.
OBJETS_QUARTIER = {
    "vision": [
        ("Q_VIS_PIE", "qo_vis_pie", "Pied-de-biche", "Crowbar", "t", 0.85, 0, 2.0,
         "Fait basculer deux colonnes de cartes d'un coup : travail ×0,85 dans la Galerie",
         "Topples two card columns at once: work ×0.85 in the Gallery"),
        ("Q_VIS_BAC", "qo_vis_bac", "Bâche de réception", "Catch Tarp", "v", 1.20, 0, 3.0,
         "Tendue au pied d'une colonne, elle rattrape des cartes intactes : butin ×1,2 dans la Galerie",
         "Stretched under a column, it catches cards intact: loot ×1.2 in the Gallery"),
        ("Q_VIS_ESC", "qo_vis_esc", "Escabeau", "Step Ladder", "t", 0.90, 1, 2.0,
         "On atteint le haut des colonnes sans sauter : travail ×0,9 dans la Galerie",
         "Reach the top of the columns without jumping: work ×0.9 in the Gallery"),
    ],
    "memoire": [
        ("Q_MEM_ENR", "qo_mem_enr", "Enrouleur de ruban", "Tape Winder", "t", 0.85, 0, 2.0,
         "La bande s'enroule seule, on tire deux fois plus vite : travail ×0,85 dans la Bandothèque",
         "The tape winds itself, you pull twice as fast: work ×0.85 in the Tape Library"),
        ("Q_MEM_CHA", "qo_mem_cha", "Chariot à cartouches", "Cartridge Cart", "v", 1.20, 0, 3.0,
         "Les cartouches intactes partent entières chez Marco : butin ×1,2 dans la Bandothèque",
         "Intact cartridges go to Marco whole: loot ×1.2 in the Tape Library"),
        ("Q_MEM_CRO", "qo_mem_cro", "Crochet à bandes", "Tape Hook", "t", 0.90, 1, 2.0,
         "On attrape trois bandes à la fois : travail ×0,9 dans la Bandothèque",
         "Grab three tapes at once: work ×0.9 in the Tape Library"),
    ],
    "refroidissement": [
        ("Q_REF_CLE", "qo_ref_cle", "Clé à molette géante", "Giant Wrench", "t", 0.85, 0, 2.0,
         "Un quart de tour fait sauter un raccord sans frapper : travail ×0,85 dans la Chambre froide",
         "A quarter turn pops a fitting without a hit: work ×0.85 in the Cold Room"),
        ("Q_REF_BAC", "qo_ref_bac", "Bac à cuivre", "Copper Bin", "v", 1.20, 0, 3.0,
         "Le cuivre des tuyaux part trié : butin ×1,2 dans la Chambre froide",
         "Pipe copper leaves sorted: loot ×1.2 in the Cold Room"),
        ("Q_REF_CHA", "qo_ref_cha", "Chalumeau", "Blowtorch", "t", 0.90, 1, 2.0,
         "Dégèle les tuyaux, la réaction en chaîne va deux fois plus loin : travail ×0,9 dans la Chambre froide",
         "Thaws the pipes, the chain reaction runs twice as far: work ×0.9 in the Cold Room"),
    ],
    "energie": [
        ("Q_ENE_PER", "qo_ene_per", "Perche isolante", "Insulated Pole", "t", 0.85, 0, 2.0,
         "Frappe deux isolateurs d'un coup : travail ×0,85 dans la Centrale",
         "Hits two insulators at once: work ×0.85 in the Power Plant"),
        ("Q_ENE_DEV", "qo_ene_dev", "Dévidoir à bobines", "Coil Reel", "v", 1.20, 0, 3.0,
         "Les bobines de cuivre sortent entières : butin ×1,2 dans la Centrale",
         "Copper coils come out whole: loot ×1.2 in the Power Plant"),
        ("Q_ENE_BOT", "qo_ene_bot", "Bottes en caoutchouc", "Rubber Boots", "t", 0.90, 1, 2.0,
         "Les arcs ne vous repoussent plus : travail ×0,9 dans la Centrale",
         "Arcs no longer push you back: work ×0.9 in the Power Plant"),
    ],
    "voix": [
        ("Q_VOI_GAN_1", "qo_voi_gan", "Gants de standardiste I", "Operator Gloves I", "t", 0.85, 0, 2.0,
         "On arrache 10 fiches par poignée au lieu de 5 : travail ×0,85 dans le Standard",
         "Rip 10 plugs per handful instead of 5: work ×0.85 in the Switchboard"),
        ("Q_VOI_PIN", "qo_voi_pin", "Pince à combinés", "Handset Clamp", "v", 1.20, 0, 3.0,
         "Les combinés anciens sortent intacts : butin ×1,2 dans le Standard",
         "Antique handsets come out intact: loot ×1.2 in the Switchboard"),
        ("Q_VOI_GAN_2", "qo_voi_gan", "Gants de standardiste II", "Operator Gloves II", "t", 0.75, 1, 2.5,
         "On arrache 20 fiches par poignée : travail ×0,75 dans le Standard",
         "Rip 20 plugs per handful: work ×0.75 in the Switchboard"),
    ],
}
QO_CLES = {d: {"t": sorted({o[1] for o in L if o[4] == "t"}), "v": sorted({o[1] for o in L if o[4] == "v"})}
           for d, L in OBJETS_QUARTIER.items()}
for _d, _L in OBJETS_QUARTIER.items():
    for _o in _L:
        PARAMS_DEPART[_o[1]] = 1.0

# La vitrine de Marco : des apparences d'outils, sans effet en jeu, en vente dès l'entrée dans le 4e quartier.
# C'est le puits d'argent de la fin de partie et du mode libre. (id, fr, en, ère, minutes, effet fr, effet en)
VITRINE = [
    ("VIT_CLV", "Clavier plaqué or", "Gold-Plated Keyboard", "q4a", 5.0,
     "Le clavier et ses touches volantes passent à l'or. Aucun effet en jeu",
     "The keyboard and its flying keys turn gold. No gameplay effect"),
    ("VIT_EXT", "Extincteur chromé", "Chrome Extinguisher", "q4a", 6.0,
     "Bouteille chromée, jet de neige scintillante. Aucun effet en jeu",
     "Chrome cylinder, sparkling snow jet. No gameplay effect"),
    ("VIT_HCH", "Hache de parade", "Parade Axe", "q4b", 5.0,
     "Fer gravé, manche verni, pompon. Aucun effet en jeu",
     "Engraved head, varnished handle, tassel. No gameplay effect"),
    ("VIT_MAS", "Masse en marbre", "Marble Sledgehammer", "q4b", 6.0,
     "Tête en marbre veiné, onde de choc en poussière blanche. Aucun effet en jeu",
     "Veined marble head, white-dust shockwave. No gameplay effect"),
    ("VIT_ROB", "Robots en livrée Marco", "Robots in Marco's Livery", "q5a", 5.0,
     "Les robots retournés portent les couleurs de la camionnette. Aucun effet en jeu",
     "Turned robots wear the van's colours. No gameplay effect"),
    ("VIT_IEM", "Grenades à paillettes", "Glitter Grenades", "q5a", 6.0,
     "La vague bleue laisse des paillettes dorées. Aucun effet en jeu",
     "The blue wave leaves golden glitter. No gameplay effect"),
]

# =============================================================================== ramassage, sac, trajets
DEPLACEMENT_S = 0.9
CONTOURNEMENT_S = 1.5
TUBES = [{"s": None, "commission": 0.0}, {"s": 12.0, "commission": 0.10}, {"s": 5.0, "commission": 0.08},
         {"s": 0.0, "commission": 0.05}]
VENTE_S = 4.0
ACHAT_S = 2.0
BORNE_PERIODE_S = 30.0
CHALEUR = {"penalite": 0.30, "proximite": 2.0, "part_quartier": 0.35, "part_niveau": 0.50}

# =============================================================================== chasse, critiques, série
CHASSE = {"occasion_s": 20.0, "retour_critique_s": 6.0, "progression": 0.30, "minimum_s": 4.0,
          "critique_butin": 3.0, "critique_jauge": 3.0}
SERIE = [(1, 1.00, 1.0), (2, 1.25, 1.5), (4, 1.50, 2.0), (7, 2.00, 3.0)]

# =============================================================================== QI de RITA
QI_JALONS = [14000, 9000, 5000, 1800, 600, 180, 40, 3]
QI_P0 = [2450.0, 3940.0, 8660.0, 14980.0, 30070.0, 36940.0]
QI_POINTS = {"lame": 1, "baie": 2, "critique": 10, "secteur": 150}
QI_PLANCHER = 0.10
QI_PART_VISEE = 0.70
QI_PALIERS = [("hd", "Haute définition", "High definition", 5000), ("poly", "Polygones", "Polygons", 1800),
              ("pixels", "Pixels", "Pixels", 600), ("ascii", "ASCII", "ASCII", 40),
              ("smiley", "Smiley", "Smiley", -1)]
QI_EFFETS = {
    "hd": {"chasse": 1.00, "reussite": 1.00, "defense": 1.00},
    "poly": {"chasse": 0.92, "reussite": 1.03, "defense": 0.85},
    "pixels": {"chasse": 0.85, "reussite": 1.06, "defense": 0.70},
    "ascii": {"chasse": 0.78, "reussite": 1.10, "defense": 0.50},
    "smiley": {"chasse": 0.70, "reussite": 1.15, "defense": 0.30},
}

# =============================================================================== offres de RITA
OFFRES = {
    "premiere_s": 90.0, "premier_montant": 5.0, "intervalle_s": (120.0, 240.0), "fenetre_s": 10.0,
    "pot": {"fr": "Pot-de-vin", "en": "Bribe", "pause_s": (20.0, 25.0, 30.0), "tentation": 1.1, "points": 1.0},
    "epargne": {"fr": "Épargne", "en": "Spare a row", "rangees": (1, 2, 4), "tentation": 1.2, "avance": 0.5,
                "points": 2.0},
    "troc": {"fr": "Troc", "en": "Barter", "part": 0.5, "pause_min_s": 60.0, "pause_max_s": 180.0,
             "des_s": 1200.0, "points": 1.0},
    "remise": {"fr": "Remise", "en": "Discount", "taux": 0.10, "duree_s": 600.0, "rangees": 1, "points": 1.0},
    "credit": {"fr": "À crédit", "en": "On credit", "delai_s": 300.0, "tentation": 1.3, "rangees": 1, "points": 1.0},
    "dernier": {"fr": "Dernier recours", "en": "Last resort", "secondes": 120.0, "tentation": 1.3,
                "reparation": 0.20, "points": 2.0},
    "cadeau": {"fr": "Cadeau", "en": "Gift", "secondes": 30.0, "points": 0.5},
}
OFFRES_POIDS = {
    "hall": {"pot": 0.55, "epargne": 0.25, "troc": 0.10, "remise": 0.10},
    "avant_memoire": {"pot": 0.30, "epargne": 0.25, "troc": 0.10, "remise": 0.10, "credit": 0.15, "cadeau": 0.10},
    "apres_memoire": {"pot": 0.55, "troc": 0.15, "cadeau": 0.30},
}
ERREUR_CALCUL = {"poly": (0.80, 1.25), "pixels_x10": 0.04, "pixels_x01": 0.20, "ascii": 0.5, "smiley_s": 45.0}
VEXATION = {"sans_offre_s": 300.0, "defense_s": 120.0, "defense": 1.3}
RESERVE = {"pv_niveau": 0.08, "chasse": 0.025, "chasse_niveau": 0.05, "rangees_par_verrou": 2, "plancher_qi": 10}
COMPROMISSION_SEUIL = 25.0

# =============================================================================== mises en scène
SCENES = {"intro_s": 15.0, "secteur_s": 15.0, "chute_hall_s": 90.0, "chute_quartier_s": 60.0,
          "quartier_entree_s": 15.0, "niveau_entree_s": 20.0, "niveau_fin_s": 15.0, "armoire_coupe_s": 4.0,
          "armoire_debranche_s": 6.0, "descente_s": 45.0, "finale_s": 240.0, "nettoyage_trajet_s": 60.0}

# =============================================================================== profils et stratégies
PROFILS = {
    "moyen": {"fr": "Moyen", "en": "Average", "habilete": 1.00, "q": 0.75, "reussite": 0.72, "chasse": 1.00,
              "oisif": 0.08, "parfait": 0.50, "trajet": 1.00, "remplissage": 0.90, "offres": "refuse"},
    "rapide": {"fr": "Rapide", "en": "Fast", "habilete": 0.92, "q": 0.85, "reussite": 0.82, "chasse": 0.85,
               "oisif": 0.05, "parfait": 0.65, "trajet": 0.92, "remplissage": 0.95, "offres": "refuse"},
    "lent": {"fr": "Lent", "en": "Slow", "habilete": 1.15, "q": 0.60, "reussite": 0.62, "chasse": 1.20,
             "oisif": 0.12, "parfait": 0.35, "trajet": 1.12, "remplissage": 0.85, "offres": "refuse"},
    "tout": {"fr": "Accepte tout", "en": "Accepts all", "habilete": 1.00, "q": 0.75, "reussite": 0.72,
             "chasse": 1.00, "oisif": 0.08, "parfait": 0.50, "trajet": 1.00, "remplissage": 0.90,
             "offres": "tout"},
}
PROFILS_ORDRE = ["moyen", "rapide", "lent", "tout"]
STRATEGIES = {
    "equilibre": {"fr": "Équilibrée (référence)"},
    "frappe": {"fr": "Tout pour la frappe (et le sac)",
               "tags": {"progression", "degats", "automatisation", "defense", "sac"}, "q": 0.3},
    "chasse": {"fr": "Tout pour la chasse (et le sac)", "tags": {"progression", "chasse", "defense", "sac"}, "q": 1.0},
    "ramassage": {"fr": "Tout pour le ramassage", "tags": {"progression", "ramassage", "defense"}},
    "ruee": {"fr": "Ruée : outils et badges seulement", "tags": {"progression"}},
    "opportuniste": {"fr": "Offres acceptées quand elles arrangent", "offres": "opportuniste"},
    "nettoyage": {"fr": "Accepte tout, puis casse les rangées épargnées après la Mémoire", "offres": "tout",
                  "nettoyage": True},
}

# =============================================================================== indices de prix
# Prix d'un article = revenu par minute du joueur moyen dans son ère x minutes de travail.
# h1, h2, h3 : les trois secteurs du Hall Général ; qNa et qNb : première et seconde moitié du
# N-ième quartier attaqué (le niveau du dessous qui le précède compte dans qNa).
ERE = {"h1": 9.6, "h2": 21.7, "h3": 33.44, "q1a": 115.79, "q1b": 183.73, "q2a": 916.52, "q2b": 1890.44,
       "q3a": 4390.86, "q3b": 9560.88, "q4a": 25617.68, "q4b": 51941.15, "q5a": 102764.72, "q5b": 119342.19}
DEMI_ERES = ["q1a", "q1b", "q2a", "q2b", "q3a", "q3b", "q4a", "q4b", "q5a", "q5b"]
ERE_AU_DELA = 1.35
ORDRE_ERES = ["h1", "h2", "h3"] + DEMI_ERES


# =============================================================================== formats
def nice(x):
    if x <= 0:
        return 0.0
    if x < 10:
        return max(0.5, round(x * 2) / 2)
    if x < 100:
        return float(round(x))
    e = 10 ** (math.floor(math.log10(x)) - 1)
    return float(round(x / e) * e)


def aff(x, lang="fr"):
    x = float(x)
    if abs(x) < 100:
        s = f"{x:,.2f}"
    elif abs(x) < 1e6:
        s = f"{x:,.0f}"
    else:
        s = f"{x / 1e6:,.2f} M"
    if lang == "fr":
        s = s.replace(",", " ").replace(".", ",")
    return s


def nfr(x, d=2):
    if abs(x - round(x)) < 1e-9 or d == 0:
        s = f"{x:,.0f}"
    else:
        s = f"{x:,.{d}f}".rstrip("0").rstrip(".")
    return s.replace(",", " ").replace(".", ",")


def pfr(x):
    return f"{x:+.1f}".replace(".", ",")


def nen(x, d=2):
    if abs(x - round(x)) < 1e-9 or d == 0:
        return f"{x:,.0f}"
    return f"{x:,.{d}f}".rstrip("0").rstrip(".")


def hm(t):
    if t is None:
        return "—"
    m = int(round(t / 60.0))
    return f"{m // 60}h{m % 60:02d}"


def mn(t):
    return "—" if t is None else nfr(t / 60.0, 1)


def pct(x):
    return f"{x * 100:.0f} %"


def sig2(x):
    if x == 0:
        return "0"
    e = math.floor(math.log10(abs(x))) - 1
    v = round(x / 10 ** e) * 10 ** e
    return nfr(v, max(0, -e))


# =============================================================================== catalogue
def _ere(e, m):
    return ("ere", e, m)


def construire_catalogue():
    O = OUTILS
    L = []

    def A(id_, fr, en, cat, palier, prix, eff=None, pre=(), cond=None, tags=(), efr="", een="", v01=False):
        L.append({"id": id_, "fr": fr, "en": en, "cat": cat, "palier": palier, "prix": prix, "eff": eff or {},
                  "pre": tuple(pre), "cond": cond, "tags": set(tags), "effet_fr": efr, "effet_en": een,
                  "v01": v01})

    A("CAL", "Calculatrice solaire", "Solar Calculator", "divers", 0, ("fixe", 1.0), tags=("confort",),
      efr="« Une calculatrice, ça peut toujours servir. » Aucun effet en jeu ; rend possible la fin « La garder »",
      een="\"A calculator always comes in handy.\" No gameplay effect; makes the \"Keep Her\" ending possible",
      v01=True)

    # ---------------------------------------------------------------- palier 1 : clavier
    tch = [1.5, 2.2]
    tch_fr = ["les lames sortent une par une, la porte cède en deux coups",
              "la porte cède en un coup, puis deux lames sortent par coup"]
    tch_en = ["blades pop one at a time, the door gives in two hits",
              "the door gives in one hit, then two blades pop per hit"]
    for i, (e, m) in enumerate([("h1", 0.5), ("h1", 1.0)]):
        avant = tch[i - 1] if i else 1.0
        A(f"CLV_TCH_{i + 1}", f"Touches renforcées {ROM[i]}", f"Reinforced Keycaps {ROM[i]}", "clavier", 1,
          _ere(e, m), {"clv_deg": tch[i]}, pre=(f"CLV_TCH_{i}",) if i else (), tags=("degats",),
          efr=f"Clavier : {nfr(tch[i])} PV par coup (au lieu de {nfr(avant)}) ; {tch_fr[i]}",
          een=f"Keyboard: {nen(tch[i])} HP per hit (instead of {nen(avant)}); {tch_en[i]}", v01=True)
    mec = 1.3
    c1 = O["clavier"]["cadence"] * mec
    A("CLV_MEC", "Clavier mécanique", "Mechanical Keyboard", "clavier", 1, _ere("h1", 1.1), {"clv_cad": mec},
      tags=("degats",), efr=f"Clavier : {nfr(c1, 1)} coups/s (au lieu de {nfr(O['clavier']['cadence'], 1)})",
      een=f"Keyboard: {nen(c1, 1)} hits/s (instead of {nen(O['clavier']['cadence'], 1)})", v01=True)

    # ---------------------------------------------------------------- palier 2 : extincteur
    E = O["extincteur"]
    A("OUT_EXT", E["fr"], "Fire Extinguisher", "outil", 2, _ere("h1", 6.0), {"outil": "extincteur"},
      tags=("progression",),
      efr=f"Palier 2. Coups de bouteille de {nfr(E['degats'])} PV, {nfr(E['cadence'], 1)} coup/s, une baie "
          f"cède souvent d'un coup. Clic droit : {nfr(E['gel_s'])} s de jet gèlent une baie en surchauffe, qui "
          f"éclate au coup suivant avec tout son butin. Ouvre la barricade du bloc centre du Hall Général",
      een=f"Tier 2. {nen(E['degats'])} HP bottle hits, {nen(E['cadence'], 1)} hits/s, a bay often gives in "
          f"one hit. Right click: a {nen(E['gel_s'])} s jet freezes an overheated bay, which shatters on the "
          f"next hit with all its loot. Opens the barricade of the Main Hall's centre block", v01=True)
    A("EXT_GIV", "Givre profond", "Deep Frost", "extincteur", 2, _ere("h2", 0.6), {"gel_s": 1.0},
      pre=("OUT_EXT",), tags=("defense",), efr="On gèle une baie en surchauffe en 1 s au lieu de 2",
      een="Freeze an overheated bay in 1 s instead of 2", v01=True)
    bou = [1.35, 1.8]
    for i, (e, m, nom, nen_) in enumerate([("h2", 1.0, "Bouteille de 6 kg", "6 kg Cylinder"),
                                           ("h2", 1.6, "Bouteille de 9 kg", "9 kg Cylinder")]):
        A(f"EXT_BOU_{i + 1}", nom, nen_, "extincteur", 2, _ere(e, m), {"ext_deg": bou[i]},
          pre=("OUT_EXT",) + ((f"EXT_BOU_{i}",) if i else ()), tags=("degats",),
          efr=f"Extincteur : {nfr(E['degats'] * bou[i], 1)} PV par coup (×{nfr(bou[i])}) et un jet plus long",
          een=f"Extinguisher: {nen(E['degats'] * bou[i], 1)} HP per hit (×{nen(bou[i])}) and a longer jet")
    A("EXT_LAN", "Lance longue", "Long Nozzle", "extincteur", 2, _ere("h2", 1.2),
      {"ext_portee": 0.6, "rep_lance": 0.85}, pre=("OUT_EXT",), tags=("defense",),
      efr="Portée du jet de 4 à 7 m : on gèle sans s'approcher (-0,6 s par baie en surchauffe) et l'on "
          "repousse les robots réparateurs (réparations ×0,85)",
      een="Jet range from 4 to 7 m: freeze without walking up (-0.6 s per overheated bay) and push back "
          "repair robots (repairs ×0.85)")
    A("EXT_NEI", "Neige carbonique", "Dry Ice Snow", "extincteur", 2, _ere("h3", 1.0), {"gel_mult": 0.5},
      pre=("OUT_EXT",), tags=("defense",), efr="Le jet gèle aussi les baies voisines : temps de gel ×0,5 par baie",
      een="The jet also freezes neighbouring bays: freezing time ×0.5 per bay")

    # ---------------------------------------------------------------- palier 3 : hache
    H = O["hache"]
    A("OUT_HCH", H["fr"], "Fire Axe", "outil", 3, _ere("h2", 17.0), {"outil": "hache"}, pre=("OUT_EXT",),
      tags=("progression",),
      efr=f"Palier 3. {nfr(H['degats'])} PV par coup, {nfr(H['cadence'], 1)} coup/s. Trancher les boîtes de "
          f"jonction enferme la pensée (chasse ×{nfr(H['piege'])}). Trancher le faisceau d'une rangée (il a "
          f"{nfr(H['faisceau_pv'])} fois les PV d'une baie) puis tirer {nfr(H['arrache_s'])} s arrache ses "
          f"connecteurs : ses 18 baies meurent et ne gardent que 45 % de leurs PV. Tranche les faisceaux maîtres des quartiers. "
          f"Les robots réparateurs entrent en scène",
      een=f"Tier 3. {nen(H['degats'])} HP per hit, {nen(H['cadence'], 1)} hits/s. Cutting junction boxes "
          f"traps the thought (hunt ×{nen(H['piege'])}). Cutting a row's harness ({nen(H['faisceau_pv'])} times a "
          f"bay's HP) then pulling for {nen(H['arrache_s'])} s rips out its connectors: its 18 bays die with 45% "
          f"of their HP left. "
          f"Cuts the districts' master harnesses. Repair robots enter the scene", v01=True)
    fil = [1.4, 2.0, 2.8, 3.9, 5.4]
    for i, (e, m) in enumerate([("h3", 0.8), ("q1a", 1.0), ("q1b", 1.2), ("q2a", 1.0), ("q2b", 1.2)]):
        A(f"HCH_FIL_{i + 1}", f"Fil tranchant {ROM[i]}", f"Sharp Edge {ROM[i]}", "hache", 3, _ere(e, m),
          {"hch_deg": fil[i]}, pre=("OUT_HCH",) + ((f"HCH_FIL_{i}",) if i else ()), tags=("degats",),
          efr=f"Hache : {nfr(H['degats'] * fil[i])} PV par coup (×{nfr(fil[i])}), sur les baies comme sur les "
              f"faisceaux",
          een=f"Axe: {nen(H['degats'] * fil[i])} HP per hit (×{nen(fil[i])}), on bays and harnesses alike")
    man = [(0.93, 0.88), (0.86, 0.78)]
    for i, (e, m) in enumerate([("h3", 1.6), ("q1b", 2.0)]):
        ch, dp = man[i]
        A(f"HCH_MAN_{i + 1}", f"Manche long {ROM[i]}", f"Long Handle {ROM[i]}", "hache", 3, _ere(e, m),
          {"ch_manche": ch, "hch_dep": dp}, pre=("OUT_HCH",) + ((f"HCH_MAN_{i}",) if i else ()),
          tags=("chasse", "degats"),
          efr=f"Plus d'allonge : passer d'une baie à l'autre à la hache ×{nfr(dp)} ; on atteint les passerelles "
              f"de câbles : temps de chasse ×{nfr(ch)}",
          een=f"More reach: moving between bays with the axe ×{nen(dp)}; you reach the cable walkways: hunt "
              f"time ×{nen(ch)}")
    arr = [(36, 0.36), (36, 0.28), (36, 0.22)]
    for i, (e, m) in enumerate([("q1a", 1.6), ("q1b", 2.4), ("q2a", 2.2)]):
        n, r = arr[i]
        A(f"HCH_ARR_{i + 1}", f"Arrache-tout {ROM[i]}", f"Rip-All {ROM[i]}", "hache", 3, _ere(e, m),
          {"arr_baies": n, "arr_reste": r}, pre=("OUT_HCH",) + ((f"HCH_ARR_{i}",) if i else ()),
          tags=("degats",),
          efr=(f"Tirer arrache aussi la rangée d'en face ({n} baies par geste) ; " if i == 0 else "") +
              f"les baies arrachées ne gardent que {pct(r)} de leurs PV",
          een=(f"Pulling also rips the facing row ({n} bays per gesture); " if i == 0 else "") +
              f"ripped bays keep only {pct(r).replace(' ', '')} of their HP")
    A("HCH_PRI", "Prise ferme", "Firm Grip", "hache", 3, _ere("q1a", 2.2), {"arr_geste": 0.6},
      pre=("OUT_HCH",), tags=("degats",), efr="Il suffit de reculer moins loin pour arracher : geste ×0,6",
      een="You need to step back less to rip: gesture ×0.6")

    # ---------------------------------------------------------------- palier 4 : masse
    M = O["masse"]
    A("OUT_MAS", M["fr"], "Sledgehammer", "outil", 4, ("chutes", 1, 0, 4.0), {"outil": "masse"},
      pre=("OUT_HCH",), cond=("chutes", 1), tags=("progression",),
      efr=f"Palier 4 (après le 1er quartier). Maintenir pour lever (0,8 s), relâcher au sommet : "
          f"{nfr(M['degats'])} PV. L'onde de choc porte {pct(M['onde'])} des dégâts à la baie suivante "
          f"(le double sur un coup parfait)",
      een=f"Tier 4 (after the 1st district). Hold to raise (0.8 s), release at the top: {nen(M['degats'])} "
          f"HP. The shockwave deals {pct(M['onde']).replace(' ', '')} of the damage to the next bay (double on "
          f"a perfect swing)")
    tet = [1.3, 1.7, 2.2, 2.9, 3.8]
    tet_ere = [("q2a", 1.0), ("q2a", 2.0), ("q2b", 2.0), ("q3a", 2.0), ("q3b", 2.0)]
    for i, (e, m) in enumerate(tet_ere):
        A(f"MAS_TET_{i + 1}", f"Tête trempée {ROM[i]}", f"Tempered Head {ROM[i]}", "masse", 4, _ere(e, m),
          {"mas_deg": tet[i]}, pre=("OUT_MAS",) + ((f"MAS_TET_{i}",) if i else ()), tags=("degats",),
          efr=f"Masse : {nfr(M['degats'] * tet[i])} PV par coup (×{nfr(tet[i])})",
          een=f"Sledgehammer: {nen(M['degats'] * tet[i])} HP per swing (×{nen(tet[i])})")
    A("MAS_FIB", "Manche en fibre", "Fiberglass Handle", "masse", 4, _ere("q2a", 1.5), {"mas_leve": 0.5},
      pre=("OUT_MAS",), tags=("degats",), efr="On lève la masse en 0,5 s au lieu de 0,8",
      een="Raise the sledgehammer in 0.5 s instead of 0.8")
    for i, (e, m) in enumerate([("q2b", 1.5), ("q3b", 2.5)]):
        A(f"MAS_LOU_{i + 1}", f"Tête lourde {ROM[i]}", f"Heavy Head {ROM[i]}", "masse", 4, _ere(e, m),
          {"mas_avant": 2 + i}, pre=("OUT_MAS",) + ((f"MAS_LOU_{i}",) if i else ()), tags=("degats",),
          efr=f"L'onde porte sur {2 + i} baies devant (au lieu de {1 + i})",
          een=f"The wave reaches {2 + i} bays ahead (instead of {1 + i})")
    A("MAS_TRA", "Onde traversante", "Through Wave", "masse", 4, _ere("q3a", 2.5), {"mas_traverse": 1},
      pre=("OUT_MAS",), tags=("degats",), efr="L'onde touche aussi la baie d'en face",
      een="The wave also hits the facing bay")
    A("MAS_SEI", "Séisme", "Quake", "masse", 4, _ere("q3b", 2.0), {"seisme": 1}, pre=("OUT_MAS",),
      tags=("defense",), efr="Un coup parfait arrête les ventilateurs et renverse les robots à moins de 8 m : "
                             "parades ×0,7, réparations ×0,7",
      een="A perfect swing stops the fans and knocks over robots within 8 m: defenses ×0.7, repairs ×0.7")

    # ---------------------------------------------------------------- palier 5 : robots retournés
    R = O["robots"]
    A("OUT_ROB", R["fr"], "Turned Robots", "outil", 5, ("chute", "vision", 0, 4.0, 2),
      {"outil": "robots", "rob_n": 2}, pre=("OUT_HCH",), cond=("chute", "vision", 2), tags=("progression",),
      efr=f"Palier 5 (après la chute de la Vision ; Marco reçoit les pointeurs laser avec son conteneur, après le "
          f"2e quartier tombé). 2 robots retournés, désignés au pointeur laser : chacun "
          f"casse {nfr(R['dps'])} PV/s et met {nfr(R['surcout_s'])} s de plus par baie",
      een=f"Tier 5 (after Vision falls; Marco gets the laser pointers with his container, after the 2nd district "
          f"is down). 2 turned robots, pointed at bays with the laser: each deals "
          f"{nen(R['dps'])} HP/s and spends {nen(R['surcout_s'])} more seconds per bay")
    equ = [4, 8, 12]
    for i, (o, m) in enumerate([(0, 2.0), (1, 2.5), (2, 3.0)]):
        A(f"ROB_EQU_{i + 1}", f"Équipe {ROM[i]}", f"Crew {ROM[i]}", "robots", 5, ("chute", "vision", o, m, 2),
          {"rob_n": equ[i]}, pre=("OUT_ROB",) + ((f"ROB_EQU_{i}",) if i else ()), tags=("automatisation",),
          efr=f"{equ[i]} robots (au lieu de {equ[i - 1] if i else 2})",
          een=f"{equ[i]} robots (instead of {equ[i - 1] if i else 2})")
    pin = [1.4, 2.0, 2.8, 4.0]
    for i, (o, m) in enumerate([(0, 2.5), (1, 3.0), (2, 3.0), (3, 3.0)]):
        A(f"ROB_PIN_{i + 1}", f"Pinces {ROM[i]}", f"Grippers {ROM[i]}", "robots", 5, ("chute", "vision", o, m, 2),
          {"rob_dps": pin[i]}, pre=("OUT_ROB",) + ((f"ROB_PIN_{i}",) if i else ()), tags=("automatisation",),
          efr=f"Robots : {nfr(R['dps'] * pin[i])} PV/s chacun (×{nfr(pin[i])})",
          een=f"Robots: {nen(R['dps'] * pin[i])} HP/s each (×{nen(pin[i])})")
    A("ROB_RAM", "Ramassage", "Pickup Duty", "robots", 5, ("chute", "vision", 0, 1.5, 2), {"rob_ram": 1},
      pre=("OUT_ROB",), tags=("ramassage",),
      efr="Les robots rapportent leur butin au sac ou au tube et ramassent la moitié du vôtre",
      een="Robots bring their loot to the bag or tube and pick up half of yours")
    A("ROB_POI", "Pointeur longue portée", "Long-Range Pointer", "robots", 5, ("chute", "vision", 1, 1.5, 2),
      {"rob_gestion": 0.005}, pre=("OUT_ROB",), tags=("automatisation",),
      efr="On désigne une rangée entière d'un clic, jusqu'à 40 m : temps passé à guider les robots de 2 % à "
          "0,5 %", een="Point at a whole row in one click, up to 40 m: time spent guiding robots from 2% to 0.5%")
    A("ROB_GAR", "Gardes", "Guards", "robots", 5, ("chute", "vision", 2, 2.0, 2), {"ch_gardes": 0.85},
      pre=("OUT_ROB",), tags=("chasse",),
      efr="Postés au bout d'une rangée, deux robots bloquent la pensée : temps de chasse ×0,85",
      een="Posted at the end of a row, two robots block the thought: hunt time ×0.85")

    # ---------------------------------------------------------------- palier 6 : grenades IEM
    I = O["iem"]
    n0 = int(25.0 / LARGEUR_BAIE_M) * I["rangees"]
    A("OUT_IEM", I["fr"], "EMP Grenades", "outil", 6, ("chutes", 3, 0, 4.0),
      {"outil": "iem", "iem_stock": 2}, pre=("OUT_MAS",), cond=("chutes", 3), tags=("progression",),
      efr=f"Palier 6 (après le 3e quartier). Stock de 2 grenades. Roulée dans une allée, une grenade éteint "
          f"{n0} baies sur 25 m (les deux rangées) ; elles ne gardent que {pct(I['reste'])} de leurs PV. "
          f"Recharge au comptoir de Marco",
      een=f"Tier 6 (after the 3rd district). Stock of 2 grenades. Rolled down an aisle, a grenade shuts down "
          f"{n0} bays over 25 m (both rows); they keep only {pct(I['reste']).replace(' ', '')} of their HP. "
          f"Refills at Marco's counter")
    for i, (e, m, s) in enumerate([("q4a", 1.5, 3), ("q4b", 2.0, 5)]):
        A(f"IEM_STO_{i + 1}", f"Stock {ROM[i]}", f"Stock {ROM[i]}", "iem", 6, _ere(e, m), {"iem_stock": s},
          pre=("OUT_IEM",) + ((f"IEM_STO_{i}",) if i else ()), tags=("degats",),
          efr=f"{s} grenades en stock (au lieu de {3 if i else 2})", een=f"{s} grenades in stock "
                                                                        f"(instead of {3 if i else 2})")
    for i, (e, m, v) in enumerate([("q4a", 2.0, 40.0), ("q4b", 2.5, 80.0), ("q5a", 1.5, 200.0)]):
        nb = int(v / LARGEUR_BAIE_M) * I["rangees"]
        A(f"IEM_VAG_{i + 1}", f"Vague longue {ROM[i]}", f"Long Wave {ROM[i]}", "iem", 6, _ere(e, m),
          {"iem_vague": v}, pre=("OUT_IEM",) + ((f"IEM_VAG_{i}",) if i else ()), tags=("degats",),
          efr=f"La vague court sur {nfr(v)} m : {nb} baies par grenade",
          een=f"The wave runs {nen(v)} m: {nb} bays per grenade")
    A("IEM_RIC", "Ricochet", "Ricochet", "iem", 6, _ere("q4b", 2.0), {"iem_ric": 1.5}, pre=("OUT_IEM",),
      tags=("degats",), efr="La vague tourne aux allées transversales : +50 % de baies par grenade",
      een="The wave turns at cross aisles: +50% bays per grenade")
    A("IEM_FAB", "Fabrique", "Factory", "iem", 6, _ere("q4b", 2.0), {"iem_fab": 90.0}, pre=("OUT_IEM",),
      tags=("degats",), efr="Une grenade se recharge seule toutes les 90 s",
      een="A grenade refills by itself every 90 s")

    # ---------------------------------------------------------------- sac, aimant, tubes
    sacs = [("Sac à dos", "Backpack", 60.0, "h1", 0.9), ("Sac de chantier", "Site Bag", 160.0, "h2", 1.8),
            ("Big bag", "Bulk Bag", 400.0, "q1a", 2.0), ("Benne à roulettes", "Rolling Skip", 1000.0, "q2b", 2.4)]
    for i, (fr, en, kg, e, m) in enumerate(sacs):
        avant = sacs[i - 1][2] if i else PARAMS_DEPART["sac_kg"]
        A(f"SAC_{i + 1}", fr, en, "sac", 0, _ere(e, m), {"sac_kg": kg}, pre=(f"SAC_{i}",) if i else (),
          tags=("ramassage", "sac"), efr=f"Sac de {nfr(kg)} kg (au lieu de {nfr(avant)})",
          een=f"{nen(kg)} kg bag (instead of {nen(avant)})", v01=i < 2)
    aim = [("Aimant de frigo", "Fridge Magnet", 1, 0.7, 0.93, "h1", 1.4),
           ("Aimant de chantier", "Site Magnet", 3, 0.4, 0.97, "q1a", 2.0),
           ("Électroaimant", "Electromagnet", 6, 0.15, 1.0, "q2b", 2.4)]
    for i, (fr, en, r, t, part, e, m) in enumerate(aim):
        A(f"AIM_{i + 1}", fr, en, "ramassage", 0, _ere(e, m), {"aim_t": t, "aim_eff": part},
          pre=(f"AIM_{i}",) if i else (), tags=("ramassage",),
          efr=f"Le butin vole vers soi dans un rayon de {r} m : {nfr(t)} s de ramassage par baie (au lieu de "
              f"{nfr(aim[i - 1][3] if i else 1.2)}), {pct(part)} du butin ramassé",
          een=f"Loot flies to you within {r} m: {nen(t)} s of pickup per bay (instead of "
              f"{nen(aim[i - 1][3] if i else 1.2)}), {pct(part).replace(' ', '')} of the loot collected",
          v01=i == 0)
    tub = [("Borne pneumatique", "Pneumatic Terminal", "q1a", 3.0), ("Réseau pneumatique", "Pneumatic Network",
                                                                      "q2b", 3.0),
           ("Envoi automatique", "Auto Dispatch", "q3b", 3.0)]
    for i, (fr, en, e, m) in enumerate(tub):
        T = TUBES[i + 1]
        efr = (f"Le sac part chez Marco par une borne du hall en {nfr(T['s'])} s, commission de "
               f"{pct(T['commission'])}" if i < 2 else
               f"Le sac part seul quand il est plein, commission de {pct(T['commission'])}")
        een = (f"The bag goes to Marco from a hall terminal in {nen(T['s'])} s, "
               f"{pct(T['commission']).replace(' ', '')} commission" if i < 2 else
               f"The bag ships itself when full, {pct(T['commission']).replace(' ', '')} commission")
        A(f"TUB_{i + 1}", fr, en, "trajets", 0, _ere(e, m), {"tube": i + 1}, pre=(f"TUB_{i}",) if i else (),
          tags=("ramassage",), efr=efr + " ; achats livrés par le tube",
          een=een + "; purchases delivered by tube")

    # ---------------------------------------------------------------- chaleur, chasse, équipement
    A("THE_GAN", "Gants isolants", "Insulated Gloves", "chaleur", 0, _ere("h2", 1.2), {"prot": 0.5},
      tags=("defense",), efr="La chaleur ne ralentit plus que de 15 % (au lieu de 30 %)",
      een="Heat only slows you by 15% (instead of 30%)")
    A("THE_COM", "Combinaison aluminisée", "Aluminized Suit", "chaleur", 0, ("chute", "refroidissement", 0, 2.0),
      {"prot": 0.85}, pre=("THE_GAN",), cond=("chute", "refroidissement"), tags=("defense",),
      efr="Après la chute du Refroidissement. La chaleur ne ralentit plus que de 4,5 %",
      een="After Cooling falls. Heat only slows you by 4.5%")
    A("THE_VEN", "Ventilateur de poche", "Pocket Fan", "chaleur", 0, ("chute", "refroidissement", 1, 1.5),
      {"prot": 1.0}, pre=("THE_COM",), cond=("chute", "refroidissement"), tags=("defense",),
      efr="Plus aucun ralentissement ni ondulation de l'image dans la chaleur",
      een="No more slowdown or screen wobble in the heat")
    A("CAS", "Casque antibruit", "Noise-Cancelling Headset", "chasse", 0, _ere("h1", 1.5), {"ch_casque": 0.90},
      tags=("chasse",), efr="Le chuchotement de la pensée est plus fort et mieux placé : temps de chasse ×0,9",
      een="The thought's whisper is louder and easier to place: hunt time ×0.9", v01=True)
    A("CHS_BRA", "Bracelet réactif", "Reactive Wristband", "chasse", 0, _ere("h2", 1.0), {"ch_retro": 0.90},
      tags=("chasse",),
      efr="Les diodes du gant s'allument quand la pensée passe à moins de 5 m : temps de chasse ×0,9",
      een="The glove's LEDs light up when the thought passes within 5 m: hunt time ×0.9")
    A("LAM_1", "Lampe puissante", "Bright Headlamp", "chasse", 0, _ere("h3", 1.8),
      {"ch_lampe": 0.95, "lampe": 1}, tags=("chasse",),
      efr="Temps de chasse ×0,95 ; dans le noir (Énergie tombée), plus de déplacements ralentis",
      een="Hunt time ×0.95; in the dark (Power fallen), no more slowed movement")
    A("LAM_2", "Lampe UV", "UV Headlamp", "chasse", 0, _ere("q2a", 2.0), {"ch_lampe": 0.85}, pre=("LAM_1",),
      tags=("chasse",), efr="La traînée de la pensée dure 3 s de plus : temps de chasse ×0,85 (au lieu de ×0,95)",
      een="The thought's trail lasts 3 s longer: hunt time ×0.85 (instead of ×0.95)")
    col = [1.25, 1.5, 1.8, 2.15, 2.6, 3.1, 3.7, 4.5]
    for i, (e, m) in enumerate([("h2", 1.0), ("q1a", 0.8), ("q1b", 0.8), ("q2b", 0.8), ("q3a", 0.8), ("q3b", 0.8),
                                ("q4b", 0.8), ("q5a", 0.8)]):
        A(f"CHS_COL_{i + 1}", f"Contrat collector {ROM[i]}", f"Collector Deal {ROM[i]}", "chasse", 0, _ere(e, m),
          {"ech": col[i]}, pre=(f"CHS_COL_{i}",) if i else (), tags=("chasse",),
          efr=f"Marco paie ×{nfr(col[i])} le butin des critiques, qui porte une étiquette dorée",
          een=f"Marco pays ×{nen(col[i])} for critical hit loot, which carries a gold label")
    A("SEM", "Semelles antidérapantes", "Non-Slip Soles", "equipement", 0, _ere("q1a", 0.8), {"semelles": 1},
      tags=("defense",), efr="On ne glisse plus sur le sol mouillé : parades ×0,85",
      een="No more slipping on wet floors: defenses ×0.85")

    # ---------------------------------------------------------------- badges
    rangs_fr = ["1er", "2e", "3e", "4e", "5e"]
    rangs_en = ["1st", "2nd", "3rd", "4th", "5th"]
    eres_badge = [("h3", 3.0), ("q1b", 8.0), ("q2b", 8.0), ("q3b", 8.0), ("q4b", 8.0)]
    for k in range(5):
        e, m = eres_badge[k]
        A(f"BDG_{k + 1}", f"Badge du {rangs_fr[k]} quartier", f"{rangs_en[k]} District Badge", "badge", 0,
          _ere(e, m), {}, cond=("badge", k + 1), tags=("progression",),
          efr=f"Ouvre le hall du quartier choisi en {rangs_fr[k]} (vert, ambre, bleu, violet ou rouge) ; même "
              f"prix quel que soit le quartier ; en vente dès " +
              ("le bloc nord du Hall Général" if k == 0 else f"l'entrée dans le {rangs_fr[k - 1]} quartier"),
          een=f"Opens the hall of the district chosen {rangs_en[k]} (green, amber, blue, purple or red); same "
              f"price whatever the district; on sale from " +
              ("the Main Hall's north block" if k == 0 else f"entering the {rangs_en[k - 1]} district"))

    # ---------------------------------------------------------------- objets de quartier (Marco)
    for d, objs in OBJETS_QUARTIER.items():
        for (id_, cle, fr, en, typ, mult, moitie, minutes, efr, een) in objs:
            A(id_, fr, en, "quartier", 0, ("dans", d, moitie, minutes), {cle: mult},
              pre=("Q_VOI_GAN_1",) if id_ == "Q_VOI_GAN_2" else (), cond=("dans", d),
              tags=("degats",) if typ == "t" else ("ramassage",), efr=efr, een=een)

    # ---------------------------------------------------------------- vitrine de Marco (cosmétique)
    for (id_, fr, en, e, m, efr, een) in VITRINE:
        A(id_, fr, en, "vitrine", 0, _ere(e, m), {}, cond=("entres", 4), tags=("cosmetique",), efr=efr, een=een)
    return L


CATALOGUE = construire_catalogue()
PAR_ID = {a["id"]: a for a in CATALOGUE}


# =============================================================================== zones
def prix_unitaires(V):
    f = V ** FERRAILLE_EXPOSANT
    F0 = sum(COMPO_BAIE.get(k, 0.0) * BUTIN[k]["prix"] for k in BUTIN if BUTIN[k]["ferraille"])
    C0 = sum(COMPO_BAIE.get(k, 0.0) * BUTIN[k]["prix"] for k in BUTIN if not BUTIN[k]["ferraille"])
    kc = (VALEUR_BAIE * V - F0 * f) / C0
    return {k: BUTIN[k]["prix"] * (f if BUTIN[k]["ferraille"] else kc) for k in BUTIN}


def compo_normalisee(base, mult, V, rel):
    pu = prix_unitaires(V)
    q = {k: base.get(k, 0.0) * mult.get(k, 1.0) for k in BUTIN}
    val = sum(q[k] * pu[k] for k in q)
    n = V * VALEUR_BAIE * rel / val
    return {k: q[k] * n for k in q}, pu


def faire_secteur(pv, q, pu, s, S, jauge, taille, surchauffe, defense, reparation, chasse, mult_pv=None,
                  mult_val=None):
    f = s / (S - 1) if S > 1 else 0.0
    mv = mult_val if mult_val is not None else 1 + PROF_BUTIN * f
    return {"pv": pv * (mult_pv if mult_pv is not None else 1 + PROF_PV * f), "q": {k: v * mv for k, v in q.items()}, "pu": pu,
            "jauge": jauge * BAIES_PAR_RANGEE, "rangees": jauge, "taille_rangees": taille,
            "surchauffe": surchauffe, "defense": defense, "reparation": reparation, "chasse_s": chasse}


def zone_hall():
    q, pu = compo_normalisee(COMPO_BAIE, {}, HALL["valeur"], 1.0)
    S = len(HALL["rangees"])
    secs = [faire_secteur(PV_BAIE * HALL["pv"], q, pu, s, S, HALL["rangees"][s], HALL["taille"][s],
                          HALL["surchauffe"][s], HALL["defense"], HALL["reparation"], HALL["chasse_s"],
                          HALL["pv_secteurs"][s], HALL["valeur_secteurs"][s])
            for s in range(S)]
    return {"type": "hall", "id": "hall", "fr": HALL["fr"], "en": HALL["en"], "rang": 0, "etape": 0,
            "secteurs": secs, "coeur": HALL["coeur"], "trajet_s": HALL["trajet_s"],
            "coeur_fr": HALL["coeur"]["fr"]}


def zone_quartier(d, r):
    Q, R = QUARTIERS[d], RANGS[r - 1]
    q, pu = compo_normalisee(COMPO_BAIE, Q["compo"], R["valeur"], Q["valeur"])
    S = QUARTIER_COMMUN["secteurs"]
    oh = R["surchauffe"] * Q.get("surchauffe", 1.0)
    secs = [faire_secteur(PV_BAIE * R["pv"] * Q["pv"], q, pu, s, S, R["rangees"],
                          QUARTIER_COMMUN["taille_rangees"], oh, R["defense"], R["reparation"], R["chasse_s"])
            for s in range(S)]
    return {"type": "quartier", "id": d, "fr": Q["fr"], "en": Q["en"], "rang": r, "etape": r, "district": d,
            "secteurs": secs, "coeur": QUARTIER_COMMUN["coeur"], "trajet_s": QUARTIER_COMMUN["trajet_s"],
            "coeur_fr": Q["coeur_fr"]}


def zone_niveau(k):
    R = RANGS[k - 1]
    V = R["valeur"] * NIVEAU["valeur"]
    q, pu = compo_normalisee(COMPO_NIVEAU, {}, V, 1.0)
    sec = faire_secteur(PV_BAIE * R["pv"] * NIVEAU["pv"], q, pu, 0, 1, NIVEAU["rangees"][k - 1],
                        NIVEAU["rangees"][k - 1] + 2, NIVEAU["surchauffe"], R["defense"] * NIVEAU["defense"],
                        R["reparation"] * NIVEAU["defense"], NIVEAU["chasse_s"])
    return {"type": "niveau", "id": f"n{k}", "fr": NIVEAUX[k - 1]["fr"], "en": NIVEAUX[k - 1]["en"], "rang": k,
            "etape": k + 1, "secteurs": [sec], "coeur": None, "trajet_s": NIVEAU["trajet_s"], "coeur_fr": ""}


def construire_parcours(ordre):
    Z = [zone_hall()]
    for r, d in enumerate(ordre, start=1):
        Z.append(zone_quartier(d, r))
        if r <= 4:
            Z.append(zone_niveau(r))
    Z.append({"type": "salle0", "id": "zero", "fr": "Salle zéro", "en": "Room Zero", "rang": 6, "etape": 6,
              "secteurs": [], "coeur": None, "trajet_s": 0.0, "coeur_fr": ""})
    return Z


def mult_serie(s):
    mb, mq = 1.0, 1.0
    for seuil, b, q in SERIE:
        if s >= seuil:
            mb, mq = b, q
    return mb, mq


# =============================================================================== simulation
class Act:
    __slots__ = ("type", "reste", "fin", "outil")

    def __init__(self, type_, reste, fin=None, outil=None):
        self.type = type_
        self.reste = max(0.0, reste)
        self.fin = fin
        self.outil = outil


class Partie:
    def __init__(self, profil="moyen", ordre=None, strategie="equilibre", graine=GRAINE, v01=None):
        self.profil = profil
        self.pr = dict(PROFILS[profil])
        self.strategie = strategie
        self.st = STRATEGIES[strategie]
        if self.st.get("offres"):
            self.pr["offres"] = self.st["offres"]
        self.ordre = list(ordre) if ordre else list(ORDRE_DEFAUT)
        self.rng = random.Random(graine)
        self.v01 = v01
        if v01 == "stricte":
            self.catalogue = [a for a in CATALOGUE if a["v01"]]
        elif v01 == "elargie":
            self.catalogue = [a for a in CATALOGUE if a["cat"] != "badge" and (
                a["v01"] or (a["prix"][0] == "ere" and a["prix"][1] in ("h1", "h2", "h3")))]
        else:
            self.catalogue = list(CATALOGUE)
        self.par_id = {a["id"]: a for a in self.catalogue}
        self.zones = construire_parcours(self.ordre)
        self.t = 0.0
        self.t_actif = 0.0
        self.argent = 0.0
        self.sac_kg = self.sac_cr = 0.0
        self.sol_kg = self.sol_cr = 0.0
        self.sol_robots = deque()
        self.possede = {}
        self.outils = {"clavier"}
        self.P = dict(PARAMS_DEPART)
        self.version = 0
        self.iz = 0
        self.isect = 0
        self.etat = "secteur"
        self.jauge = 0.0
        self.morts = 0
        self.morts_reste = 1.0
        self.coeur_reste = 0.0
        self.coeur_total = 0.0
        self.dernier_offert = False
        self.verrous = 0
        self.chutes = []
        self.ne = 0
        self.points = 0.0
        self.serie = 0
        self.dernier_crit = -1e9
        self.serie_max = 0
        self.serie_somme, self.serie_n = 0.0, 0
        self.crits = self.rates = 0
        self.occasion = 0.0
        self.offre_t = 0.0
        self.prochaine_offre = OFFRES["premiere_s"]
        self.pause_due = 0.0
        self.vexee_jusqua = -1.0
        self.vexee_def_jusqua = -1.0
        self.remise_jusqua = -1.0
        self.promesses = []
        self.credits = []
        self.reserve = 0
        self.epargnees = defaultdict(int)
        self.compromission = 0.0
        self.grenades = 0
        self.fab_acc = 0.0
        self.rob_acc = 0.0
        self.oisif_acc = 0.0
        self.dernier_borne = 0.0
        self.act = None
        self.file = deque()
        self.fini = False
        self.nettoye = False
        self.cache = {}
        self.taux = (None, 0.0, 1e-3)
        self.utile = {}
        self.cible = None
        self.trace = None
        self.comptoir = False
        self.physique = False
        self.jalons = {}
        self.achats = []
        self.offres = []
        self.temps = defaultdict(float)
        self.temps_outil = defaultdict(float)
        self.produit = 0.0
        self.produit_butin = 0.0
        self.gains = defaultdict(float)
        self.vendu = 0.0
        self.depense = 0.0
        self.hist = deque()
        self.echant = []
        self.vue = []
        self.farm_s = 0.0
        self.temps_phase = defaultdict(float)
        self.produit_phase = defaultdict(float)
        self.points_etape = {}
        self.zinfo = []
        self.baies_joueur = self.baies_robots = 0
        self.recharges = 0
        self.recharges_cr = 0.0
        self.argent_max = 0.0
        self.dernier_echant = -1e9
        self.dernier_vue = -1e9
        self.trahisons = 0
        self.entres = set()
        self.argent_comptoir = 0.0
        self.credit_jusqua = -1.0
        self.temps_credit = 0.0
        self.entree_zone(0)
        self.scene(SCENES["intro_s"])

    # ------------------------------------------------------------------ état
    def zone(self):
        return self.zones[self.iz]

    def secteur(self):
        z = self.zone()
        if not z["secteurs"]:
            return None
        return z["secteurs"][min(self.isect, len(z["secteurs"]) - 1)]

    def ctx(self):
        z = self.zone()
        if z["type"] == "salle0":
            z = self.zones[self.iz - 1]
            return z, z["secteurs"][-1]
        if self.etat == "entree":
            return z, z["secteurs"][0]
        return z, self.secteur()

    def qi(self):
        if self.fini:
            return float(QI_JALONS[-1])
        if self.ne >= len(QI_P0):
            return float(QI_JALONS[self.ne])
        a, b = QI_JALONS[self.ne], QI_JALONS[self.ne + 1]
        return b + (a - b) * max(QI_PLANCHER, math.exp(-self.points / QI_P0[self.ne]))

    def palier(self):
        q = self.qi()
        for pid, _, _, seuil in QI_PALIERS:
            if q > seuil:
                return pid
        return "smiley"

    def m_chute(self, cle):
        m = 1.0
        for d in self.chutes:
            m *= CHUTE[d].get(cle, 1.0)
        return m

    def part_chaude(self, z):
        if "refroidissement" not in self.chutes or z["type"] not in ("quartier", "niveau"):
            return 0.0
        return CHALEUR["part_quartier"] if z["type"] == "quartier" else CHALEUR["part_niveau"]

    def surchauffe(self, z, sect):
        if z["type"] == "hall" and self.t < HALL["surchauffe_des_s"]:
            return 0.0
        return sect["surchauffe"]

    def avancement_zone(self):
        z = self.zone()
        if not z["secteurs"] or self.etat == "entree":
            return 0.0
        n = len(z["secteurs"])
        f = min(1.0, self.jauge / max(1.0, self.cible_jauge())) if self.etat == "secteur" else 1.0
        return min(1.0, (min(self.isect, n) + f) / n)

    def cible_jauge(self):
        sect = self.secteur()
        if sect is None:
            return 0.0
        if self.zone()["type"] == "hall":
            ep = self.epargnees.get((self.iz, self.isect), 0)
            return max(float(BAIES_PAR_RANGEE), sect["jauge"] - BAIES_PAR_RANGEE * ep)
        return sect["jauge"]

    def phase(self):
        z = self.zone()
        if z["type"] == "hall":
            return "h%d" % (min(self.isect, 2) + 1)
        if z["type"] == "quartier":
            return "q%d%s" % (z["rang"], "a" if self.avancement_zone() < 0.5 else "b")
        if z["type"] == "niveau":
            return "q%da" % (z["rang"] + 1)
        return "q5b"

    def q_chasse(self):
        q = self.st.get("q")
        return self.pr["q"] if q is None else q

    def serie_moyenne(self):
        return self.serie_somme / self.serie_n if self.serie_n else 1.1

    def commission(self, P=None):
        P = P or self.P
        return TUBES[int(P["tube"])]["commission"]

    # ------------------------------------------------------------------ temps de travail
    def deg_cad(self, P, o):
        O = OUTILS[o]
        if o == "clavier":
            return O["degats"] * P["clv_deg"], O["cadence"] * P["clv_cad"]
        if o == "extincteur":
            return O["degats"] * P["ext_deg"], O["cadence"]
        return O["degats"] * P["hch_deg"], O["cadence"]

    def t_coup(self, P, outils, pv):
        best, bo, bd = 1e18, "clavier", DEPLACEMENT_S
        for o in HITTERS:
            if o not in outils:
                continue
            if o == "masse":
                O = OUTILS["masse"]
                cyc = P["mas_leve"] + O["retour_s"]
                dmg = O["degats"] * P["mas_deg"]
                onde = O["onde"] * (1 + (O["parfait"] - 1) * self.pr["parfait"])
                av = P["mas_avant"] + P["mas_traverse"]
                n = max(pv / (dmg * (1 + onde * av)), 1.0 / (1 + av * min(1.0, onde * dmg / pv)))
                c, dep = cyc * n, DEPLACEMENT_S * min(1.0, n)
            else:
                dmg, cad = self.deg_cad(P, o)
                c = max(pv / (dmg * cad), 1.0 / cad)
                dep = DEPLACEMENT_S * (P["clv_dep"] if o == "clavier" else (P["hch_dep"] if o == "hache" else 1.0))
            if c + dep < best:
                best, bo, bd = c + dep, o, dep
        return best, bo, bd

    def defense(self, P, sect):
        d = sect["defense"] * QI_EFFETS[self.palier()]["defense"] * self.m_chute("defense")
        if P["semelles"]:
            d *= 0.85
        if P["seisme"]:
            d *= 0.7
        if self.t < self.vexee_def_jusqua:
            d *= VEXATION["defense"]
        return d

    def reparation(self, P, outils, sect):
        if "hache" not in outils:
            return 0.0
        r = sect["reparation"] * QI_EFFETS[self.palier()]["defense"] * self.m_chute("reparation") * P["rep_lance"]
        return r * (0.7 if P["seisme"] else 1.0)

    def pv_baie(self, P, outils, z, sect):
        pv = sect["pv"] * self.m_chute("pv") * (1 + self.reparation(P, outils, sect))
        if z["type"] == "niveau":
            pv *= 1 + RESERVE["pv_niveau"] * self.reserve
        return pv

    def t_baie(self, P, outils, z, sect, reste=1.0, info=False):
        hab = self.pr["habilete"]
        pv = self.pv_baie(P, outils, z, sect)
        noir = "energie" in self.chutes and z["type"] in ("quartier", "niveau")
        th, o, dp = self.t_coup(P, outils, pv * reste)
        if reste >= 1.0 and noir:
            td, _, _ = self.t_coup(P, outils, pv * NOIR["reste"])
            th = (1 - NOIR["part_morte"]) * th + NOIR["part_morte"] * td
        if noir and not P["lampe"]:
            th += dp * (NOIR["deplacement"] - 1)
        s_oh = self.surchauffe(z, sect) if reste >= 1.0 else 0.0
        if s_oh > 0:
            if "extincteur" in outils:
                _, cad_e = self.deg_cad(P, "extincteur")
                t_oh = max(0.3, P["gel_s"] * P["gel_mult"] - P["ext_portee"]) + 1.0 / cad_e + DEPLACEMENT_S
                core = (1 - s_oh) * th + s_oh * t_oh
                brume = s_oh * 0.5
            else:
                core = th + s_oh / (1 - s_oh) * CONTOURNEMENT_S
                brume = s_oh
        else:
            core, brume = th, 0.0
        if z["type"] == "quartier":
            for k in QO_CLES[z["district"]]["t"]:
                core *= P[k]
        f = 1 + CHALEUR["penalite"] * (1 - P["prot"]) * min(1.0, CHALEUR["proximite"] * brume + self.part_chaude(z))
        pick = P["aim_t"] * (0.5 if P["rob_ram"] else 1.0)
        t = core * hab * f * (1 + self.defense(P, sect)) + pick * hab
        if info:
            return t, o
        return t

    def geste_arrachage(self, P, sect):
        H = OUTILS["hache"]
        dmg, cad = self.deg_cad(P, "hache")
        coupe = max(H["coupe_s"], H["faisceau_pv"] * sect["pv"] * self.m_chute("pv") / (dmg * cad))
        return (coupe + H["arrache_s"] * P["arr_geste"]) * self.pr["habilete"]

    def baies_iem(self, P):
        return int(P["iem_vague"] / LARGEUR_BAIE_M) * OUTILS["iem"]["rangees"] * P["iem_ric"]

    def methodes(self, P, outils, z, sect, iem=True, amorti=False):
        best = (self.t_baie(P, outils, z, sect), "frappe")
        hab = self.pr["habilete"]
        if "hache" in outils:
            tr = self.geste_arrachage(P, sect) / P["arr_baies"] + self.t_baie(P, outils, z, sect, reste=P["arr_reste"])
            if tr < best[0]:
                best = (tr, "arrachage")
        if "iem" in outils and iem:
            n = self.baies_iem(P)
            ti = OUTILS["iem"]["lancer_s"] * hab / n + self.t_baie(P, outils, z, sect, reste=OUTILS["iem"]["reste"])
            if amorti:
                trip = z["trajet_s"] * self.pr["trajet"] + VENTE_S
                tf = ti + trip / (max(1.0, P["iem_stock"]) * n)
                if P["iem_fab"] > 0:
                    frac = min(1.0, n * ti / P["iem_fab"])
                    tf = frac * ti + (1 - frac) * min(tf, best[0])
                ti = tf
            if ti < best[0]:
                best = (ti, "iem")
        return best

    def cle_cache(self):
        return (self.version, self.iz, self.isect, self.etat == "entree", self.palier(), self.reserve,
                self.t >= HALL["surchauffe_des_s"], self.t < self.vexee_def_jusqua, len(self.chutes))

    def methode(self, iem=True):
        k = ("m", iem) + self.cle_cache()
        if k not in self.cache:
            if len(self.cache) > 4000:
                self.cache.clear()
            z, sect = self.ctx()
            self.cache[k] = self.methodes(self.P, self.outils, z, sect, iem)
        return self.cache[k]

    def valeur(self, z, sect, P=None):
        P = P if P is not None else self.P
        s_hot = self.part_chaude(z)
        v = w = 0.0
        for k, q in sect["q"].items():
            if q <= 0:
                continue
            v += q * sect["pu"][k] * (1 + s_hot * (PUCES_CHAUDES.get(k, 1.0) - 1))
            w += q * BUTIN[k]["kg"]
        if z["type"] == "quartier":
            for k in QO_CLES[z["district"]]["v"]:
                v *= P[k]
        return v, w

    def cadence_robots(self, P, z, sect):
        if P["rob_n"] <= 0 or sect is None:
            return 0.0
        R = OUTILS["robots"]
        pv = sect["pv"] * self.m_chute("pv")
        return P["rob_n"] / (pv / (R["dps"] * P["rob_dps"]) + R["surcout_s"])

    def t_chasse(self, P, outils, z, sect):
        t = sect["chasse_s"] * self.pr["chasse"] * QI_EFFETS[self.palier()]["chasse"] * self.m_chute("chasse")
        for k in ("ch_casque", "ch_retro", "ch_lampe", "ch_manche", "ch_gardes"):
            t *= P[k]
        if "hache" in outils:
            t *= OUTILS["hache"]["piege"]
        t *= 1 + CHASSE["progression"] * self.avancement_zone()
        t *= 1 + RESERVE["chasse"] * self.reserve
        if z["type"] in ("niveau", "salle0"):
            t *= 1 + RESERVE["chasse_niveau"] * self.reserve
        return max(CHASSE["minimum_s"], t)

    def p_reussite(self):
        return min(0.97, self.pr["reussite"] * QI_EFFETS[self.palier()]["reussite"])

    def duree_trajet(self, physique=False):
        tube = int(self.P["tube"])
        if tube >= 1 and not physique:
            return TUBES[tube]["s"] * self.pr["trajet"] + VENTE_S
        z = self.zone()
        if z["type"] == "salle0":
            return 60.0
        return z["trajet_s"] * self.pr["trajet"] + VENTE_S

    def prix_grenade(self):
        return nice(ERE[self.phase()] * OUTILS["iem"]["recharge_min"])

    # ------------------------------------------------------------------ estimation du rythme
    def perf(self, P=None, outils=None):
        P = P if P is not None else self.P
        outils = outils if outils is not None else self.outils
        z, sect = self.ctx()
        tb, meth = self.methodes(P, outils, z, sect, iem=("iem" in outils), amorti=True)
        v, w = self.valeur(z, sect, P)
        eff = P["aim_eff"]
        tc = self.t_chasse(P, outils, z, sect)
        p = self.p_reussite()
        q = self.q_chasse()
        T = CHASSE["occasion_s"]
        nb = T / tb
        crit = p * q
        argent = (nb + crit * CHASSE["critique_butin"] * self.serie_moyenne() * P["ech"]) * v * eff
        jauge = nb + crit * (1 + CHASSE["critique_jauge"])
        kg = (nb + crit * CHASSE["critique_butin"]) * w * eff
        if meth == "iem":
            argent -= nb / self.baies_iem(P) * self.prix_grenade()
        cyc = T + q * tc
        tube = int(P["tube"])
        com = TUBES[tube]["commission"]
        if tube < 3:
            tt = TUBES[tube]["s"] if tube else z["trajet_s"]
            cyc += kg / (P["sac_kg"] * self.pr["remplissage"]) * (tt * self.pr["trajet"] + VENTE_S)
        cyc /= (1 - self.pr["oisif"])
        m = argent * (1 - com) / cyc
        g = jauge / cyc
        rr = self.cadence_robots(P, z, sect)
        if rr > 0:
            ralenti = (1 + P["rob_gestion"]) * (1 + (0 if P["rob_ram"] else rr * P["aim_t"]))
            m /= ralenti
            g /= ralenti
            m += rr * v * (1 - com) * (1.0 if P["rob_ram"] else eff)
            g += rr
        return max(m, 1e-6), max(g, 1e-6), tb, meth

    def taux_courant(self):
        k = self.cle_cache()
        if self.taux[0] != k or self.t - self.taux[1] > 30.0:
            m, g, _, _ = self.perf()
            self.taux = (k, self.t, m)
        return self.taux[2]

    # ------------------------------------------------------------------ catalogue
    def prix(self, a):
        p = a["prix"]
        if p[0] == "fixe":
            base = p[1]
        elif p[0] == "ere":
            base = nice(ERE[p[1]] * p[2])
        elif p[0] == "dans":
            base = nice(prix_ere_rang(self.ordre.index(p[1]), p[2]) * p[3])
        else:
            if p[0] == "chute":
                r = self.chutes.index(p[1]) + 1 if p[1] in self.chutes else (len(self.chutes) + 1)
                r = max(r, p[4] if len(p) > 4 else 1)
            else:
                r = p[1]
            base = nice(prix_ere_rang(r, p[2]) * p[3])
        if self.t < self.remise_jusqua:
            base = nice(base * (1 - OFFRES["remise"]["taux"]))
        return base

    def disponible(self, a):
        if a["id"] in self.possede:
            return False
        for p in a["pre"]:
            if p not in self.possede:
                return False
        c = a["cond"]
        if c:
            if c[0] == "chutes" and len(self.chutes) < c[1]:
                return False
            if c[0] == "chute" and (c[1] not in self.chutes or len(self.chutes) < (c[2] if len(c) > 2 else 1)):
                return False
            if c[0] == "badge":
                if c[1] == 1:
                    if self.iz == 0 and self.isect < 2:
                        return False
                elif self.quartiers_entres() < c[1] - 1:
                    return False
            if c[0] == "dans" and c[1] not in self.entres:
                return False
            if c[0] == "entres" and self.quartiers_entres() < c[1]:
                return False
        tags = self.st.get("tags")
        if tags is not None and not (a["tags"] & tags):
            return False
        return True

    def quartiers_entres(self):
        return sum(1 for k in range(1, 6) if f"entree_{k}" in self.jalons)

    def params_avec(self, a):
        P = dict(self.P)
        P.update({k: v for k, v in a["eff"].items() if k != "outil"})
        outils = set(self.outils)
        if "outil" in a["eff"]:
            outils.add(a["eff"]["outil"])
        return P, outils

    def recalculer(self):
        P = dict(PARAMS_DEPART)
        for a in CATALOGUE:
            if a["id"] in self.possede:
                P.update({k: v for k, v in a["eff"].items() if k != "outil"})
        self.P = P
        self.version += 1

    def acheter(self, a, gratuit=False, origine="achat"):
        c = 0.0 if gratuit else self.prix(a)
        self.argent -= c
        self.depense += c
        self.possede[a["id"]] = self.t
        if "outil" in a["eff"]:
            self.outils.add(a["eff"]["outil"])
            self.jalons.setdefault(a["id"], self.t)
        self.recalculer()
        if a["id"] == "OUT_IEM" or a["id"].startswith("IEM_STO"):
            self.grenades = int(self.P["iem_stock"])
        self.achats.append({"t": self.t, "id": a["id"], "cout": c, "origine": origine, "zone": self.zone()["id"]})
        self.jalons.setdefault("premier_achat", self.t)

    def benefice(self, a, base):
        m0, g0 = base
        P, outils = self.params_avec(a)
        m1, g1, _, _ = self.perf(P, outils)
        return 0.5 * (m1 / m0 - 1) + 0.5 * (g1 / g0 - 1)

    def prochain_outil(self):
        prog = [a for a in self.catalogue if a["cat"] in ("outil", "badge") and self.disponible(a)]
        return min(prog, key=self.prix) if prog else None

    def evaluer(self):
        m, g, _, _ = self.perf()
        base = (m, g)
        cible = None
        lignes = []
        for a in self.catalogue:
            if a["cat"] in ("outil", "badge", "vitrine") or a["id"] == "CAL" or not self.disponible(a):
                continue
            b = self.benefice(a, base)
            c = self.prix(a)
            pb = c / (b * m) if b > 1e-6 else 1e18
            ok = pb <= HORIZON_ACHAT_S
            self.utile[a["id"]] = ok
            if ok and (cible is None or c < cible):
                cible = c
            if self.trace is not None:
                lignes.append((a["id"], c, b, pb / 60.0))
        self.cible = cible
        if self.trace is not None:
            self.trace.append((self.t, self.fonds(), m * 60.0, lignes))

    def bloquant(self):
        z = self.zone()
        if self.etat == "entree":
            if z["type"] == "quartier":
                if "hache" not in self.outils:
                    return self.par_id.get("OUT_HCH")
                b = self.par_id.get(f"BDG_{z['rang']}")
                if b and b["id"] not in self.possede:
                    return b
        if z["type"] == "hall" and self.isect >= 1 and "extincteur" not in self.outils:
            return self.par_id.get("OUT_EXT")
        return None

    def fonds(self):
        return self.argent + self.sac_cr * (1 - self.commission())

    def magasiner(self):
        n = 0
        if "iem" in self.outils and self.comptoir:
            while self.grenades < int(self.P["iem_stock"]):
                c = self.prix_grenade()
                if self.argent < c:
                    break
                self.argent -= c
                self.depense += c
                self.grenades += 1
                self.recharges += 1
                self.recharges_cr += c
        base = None
        for _ in range(60):
            cands = [a for a in self.catalogue if self.disponible(a)]
            if not cands:
                break
            blo = self.bloquant()
            if blo is not None and blo["id"] not in self.possede:
                if self.argent >= self.prix(blo):
                    self.acheter(blo)
                    n += 1
                    base = None
                    continue
                break
            if base is None:
                m, g, _, _ = self.perf()
                base = (m, g)
            prog = sorted((a for a in cands if a["cat"] in ("outil", "badge")), key=self.prix)
            if prog:
                outil = prog[0]
                c = self.prix(outil)
                if self.argent >= c:
                    self.acheter(outil)
                    n += 1
                    base = None
                    continue
                if c - self.argent <= EN_VUE_MAX_MIN * 60.0 * base[0]:
                    break
            best, best_pb = None, None
            for a in cands:
                if a["cat"] in ("outil", "badge", "vitrine") or a["id"] == "CAL":
                    continue
                b = self.benefice(a, base)
                c = self.prix(a)
                pb = c / (b * base[0]) if b > 1e-6 else 1e18
                self.utile[a["id"]] = pb <= HORIZON_ACHAT_S
                if b <= 1e-6 or c > self.argent:
                    continue
                if pb <= HORIZON_ACHAT_S and (best is None or pb < best_pb):
                    best, best_pb = a, pb
            if best is None:
                garde = self.prix(prog[0]) if prog else 0.0
                vit = sorted((a for a in cands if a["cat"] == "vitrine"), key=self.prix)
                if vit and self.argent - self.prix(vit[0]) >= garde:
                    self.acheter(vit[0])
                    n += 1
                    continue
                cal = self.par_id.get("CAL")
                if cal and self.disponible(cal) and self.argent >= self.prix(cal) + 0.5 and self.t > 120:
                    self.acheter(cal)
                    n += 1
                    continue
                break
            self.acheter(best)
            n += 1
            base = None
        return n

    # ------------------------------------------------------------------ boucle
    def scene(self, duree, fin=None, nom="scene"):
        self.file.append((nom, duree, fin))

    def jouer(self):
        while not self.fini and self.t < DUREE_MAX_S:
            budget = DT
            garde = 0
            while budget > 1e-9 and not self.fini:
                if self.act is None:
                    for _ in range(6):
                        self.choisir()
                        if self.act is not None or self.fini:
                            break
                    if self.act is None:
                        self.act = Act("oisif", 1.0)
                a = self.act
                d = min(budget, a.reste)
                self.avancer(d, a)
                a.reste -= d
                budget -= d
                if a.reste <= 1e-9:
                    self.act = None
                    if a.fin:
                        a.fin()
                garde += 1
                if garde > 10000:
                    raise RuntimeError("boucle sans fin à t=%.0f, état %s" % (self.t, self.etat))
            self.echantillonner()
        return self

    def avancer(self, d, a):
        typ = a.type
        self.t += d
        self.temps[typ] += d
        if a.outil:
            self.temps_outil[(self.iz, a.outil)] += d
        ph = self.phase()
        self.temps_phase[ph] += d
        if typ in ("frappe", "chasse", "geste", "coeur", "farm"):
            self.t_actif += d
            self.offre_t += d
            self.oisif_acc += d
            if typ != "chasse":
                self.occasion += d
        z = self.zone()
        if self.P["rob_n"] > 0 and z["type"] in ("quartier", "niveau", "hall") and \
                self.etat in ("secteur", "armoire", "coeur", "coeur_final"):
            sect = self.secteur()
            self.rob_acc += d * self.cadence_robots(self.P, z, sect)
            while self.rob_acc >= 1.0:
                self.rob_acc -= 1.0
                self.baie_robot()
        if self.P["iem_fab"] > 0 and self.grenades < int(self.P["iem_stock"]):
            self.fab_acc += d
            if self.fab_acc >= self.P["iem_fab"]:
                self.fab_acc = 0.0
                self.grenades += 1
        if self.credits:
            for c in list(self.credits):
                if self.t >= c["t"]:
                    self.credits.remove(c)
                    if c["perdu"]:
                        continue
                    if "memoire" in self.chutes and c["avant_memoire"]:
                        c["resultat"] = "perdu (Mémoire tombée)"
                        continue
                    self.argent += c["montant"]
                    self.produit += c["montant"]
                    self.gains["offres"] += c["montant"]
                    c["resultat"] = "versé"

    def choisir(self):
        if self.file:
            nom, duree, fin = self.file.popleft()
            self.act = Act("scene", duree, fin)
            return
        if self.pause_due > 0:
            d = self.pause_due
            self.pause_due = 0.0
            self.act = Act("pause", d)
            return
        z = self.zone()
        if z["type"] == "salle0":
            self.salle_zero()
            return
        if self.etat in ("secteur", "coeur") and self.offre_t >= self.prochaine_offre and \
                self.t >= self.vexee_jusqua:
            self.offre_t = 0.0
            self.prochaine_offre = self.rng.uniform(*OFFRES["intervalle_s"])
            self.faire_offre()
            if self.pause_due > 0 or self.file:
                return self.choisir()
        if self.oisif_acc >= 60.0:
            self.oisif_acc = 0.0
            o = self.pr["oisif"]
            self.act = Act("oisif", 60.0 * o / (1 - o))
            return
        tube = int(self.P["tube"])
        if tube >= 2 and self.t - self.dernier_borne >= BORNE_PERIODE_S:
            self.dernier_borne = self.t
            if tube >= 3 and self.sac_cr > 0:
                self.vendre()
            n = self.magasiner()
            self.argent_comptoir = self.argent
            if n:
                self.act = Act("achat", n * ACHAT_S)
                return
        if self.doit_vendre():
            self.act = Act("trajet", self.duree_trajet(physique=self.physique), self.fin_trajet)
            return
        if self.etat == "entree":
            self.entrer()
            return
        if self.st.get("nettoyage") and not self.nettoye and "memoire" in self.chutes and self.reserve > 0:
            self.nettoyer()
            return
        if self.t < self.credit_jusqua and self.etat in ("secteur", "coeur") and self.zone()["type"] == "quartier":
            self.farmer("credit")
            return
        if self.etat == "secteur":
            self.jouer_secteur()
        elif self.etat == "armoire":
            self.chasser(force=True)
        elif self.etat == "coeur":
            self.travailler_coeur()
        elif self.etat == "coeur_final":
            self.chasser(force=True)
        else:
            self.act = Act("oisif", 1.0)

    def envie_achat(self):
        o = self.prochain_outil()
        return o is not None and self.prix(o) <= self.fonds()

    def vaut_recharge(self):
        if "iem" not in self.outils or self.grenades > 0 or self.etat != "secteur":
            return False
        P = self.P
        n = self.baies_iem(P)
        sect = self.secteur()
        if sect is None or self.cible_jauge() - self.jauge < n:
            return False
        if self.fonds() < self.prix_grenade():
            return False
        z, _ = self.ctx()
        t_alt, _ = self.methode(iem=False)
        t_iem = OUTILS["iem"]["lancer_s"] * self.pr["habilete"] / n + self.t_baie(P, self.outils, z, sect,
                                                                                   reste=OUTILS["iem"]["reste"])
        gain = P["iem_stock"] * n * (t_alt - t_iem)
        return gain > self.duree_trajet(physique=True)

    def doit_vendre(self):
        if self.vaut_recharge():
            self.physique = True
            return True
        if int(self.P["tube"]) >= 3:
            return False
        if self.sac_kg >= self.pr["remplissage"] * self.P["sac_kg"]:
            return True
        f = self.fonds()
        blo = self.bloquant()
        if blo is not None and self.vaut_visite(self.prix(blo), f):
            return True
        o = self.prochain_outil()
        if o is not None and self.vaut_visite(self.prix(o), f):
            return True
        c = self.cible
        if c is not None and self.vaut_visite(c, f) and (self.sac_kg >= 0.4 * self.P["sac_kg"] or
                                                        int(self.P["tube"]) >= 1):
            return True
        return False

    def vaut_visite(self, prix, f):
        return prix <= f and (self.argent < prix or self.argent > self.argent_comptoir + 1e-6)

    def fin_trajet(self):
        self.comptoir = self.physique or int(self.P["tube"]) == 0
        self.physique = False
        self.vendre()
        n = self.magasiner()
        self.argent_comptoir = self.argent
        self.comptoir = False
        if self.sol_kg > 0:
            part = min(1.0, (self.P["sac_kg"] * 0.8) / self.sol_kg)
            self.sac_kg += self.sol_kg * part
            self.sac_cr += self.sol_cr * part
            self.sol_kg *= 1 - part
            self.sol_cr *= 1 - part
        if n:
            self.act = Act("achat", n * ACHAT_S)

    def vendre(self):
        if self.sac_cr <= 0:
            return
        net = self.sac_cr * (1 - self.commission())
        self.argent += net
        self.vendu += net
        self.jalons.setdefault("premiere_vente", self.t)
        self.sac_cr = self.sac_kg = 0.0
        self.argent_max = max(self.argent_max, self.argent)

    def ajouter(self, v, w, source="butin"):
        self.produit += v
        self.produit_butin += v
        self.produit_phase[self.phase()] += v
        self.gains[source] += v
        cap = self.P["sac_kg"]
        if int(self.P["tube"]) >= 3 and self.sac_kg + w > cap:
            self.vendre()
        if self.sac_kg + w <= cap * 1.05:
            self.sac_kg += w
            self.sac_cr += v
        else:
            self.sol_kg += w
            self.sol_cr += v

    # ------------------------------------------------------------------ zones
    def entree_zone(self, iz):
        self.iz = iz
        self.isect = 0
        self.jauge = 0.0
        self.morts = 0
        self.etat = "entree" if iz > 0 else "secteur"
        z = self.zone()
        info = {"iz": iz, "id": z["id"], "fr": z["fr"], "type": z["type"], "rang": z["rang"], "arrivee": self.t,
                "debut": self.t if iz == 0 else None, "fin": None, "baies_joueur": 0, "baies_robots": 0,
                "produit": 0.0, "qi": None, "rangees": sum(s["rangees"] for s in z["secteurs"])}
        self.zinfo.append(info)
        self.version += 1

    def entrer(self):
        z = self.zone()
        blo = self.bloquant()
        if blo is not None:
            if self.fonds() >= self.prix(blo):
                self.act = Act("trajet", self.duree_trajet(), self.fin_trajet)
            else:
                self.farmer()
            return
        if z["type"] == "salle0":
            self.salle_zero()
            return
        self.etat = "secteur"
        self.zinfo[-1]["debut"] = self.t
        self.version += 1
        if z["type"] == "quartier":
            self.jalons[f"entree_{z['rang']}"] = self.t
            self.entres.add(z["district"])
            self.scene(SCENES["quartier_entree_s"])
        else:
            self.scene(SCENES["niveau_entree_s"])
        self.act = Act("scene", 0.0)

    def farmer(self, cause="argent"):
        zz = None
        for j in range(self.iz - 1, -1, -1):
            if self.zones[j]["type"] in ("hall", "quartier", "niveau"):
                zz = self.zones[j]
                break
        if zz is None:
            zz = self.zone()
        sect = zz["secteurs"][-1]
        t = self.t_baie(self.P, self.outils, zz, sect, reste=0.4)
        v, w = self.valeur(zz, sect)

        def fin():
            self.ajouter(v * self.P["aim_eff"], w * self.P["aim_eff"], "farm")
        if cause == "argent":
            self.farm_s += t
        else:
            self.temps_credit = getattr(self, "temps_credit", 0.0) + t
        self.act = Act("farm", t, fin)

    def jouer_secteur(self):
        z, sect = self.zone(), self.secteur()
        if z["type"] == "hall" and self.isect >= 1 and "extincteur" not in self.outils:
            if self.fonds() >= self.prix(self.par_id["OUT_EXT"]):
                self.act = Act("trajet", self.duree_trajet(), self.fin_trajet)
            else:
                self.farmer()
            return
        if self.jauge >= self.cible_jauge() and self.morts <= 0:
            if z["type"] == "niveau":
                self.fin_niveau()
                return
            if self.v01:
                self.fin_secteur()
                return
            self.etat = "armoire"
            self.chasser(force=True)
            return
        if self.occasion >= CHASSE["occasion_s"]:
            self.occasion = 0.0
            if self.rng.random() < self.q_chasse():
                self.chasser()
                return
        self.travailler()

    def travailler(self):
        z, sect = self.zone(), self.secteur()
        P, outils = self.P, self.outils
        hab = self.pr["habilete"]
        extra = 0.0
        rob = None
        if self.sol_robots:
            rob = self.sol_robots.popleft()
            extra = P["aim_t"] * hab
        if self.morts > 0:
            t, o = self.t_baie(P, outils, z, sect, reste=self.morts_reste, info=True)
            self.act = Act("frappe", t + extra, lambda: self.baie_finie(True, rob), o)
            return
        t, meth = self.methode(iem=self.grenades > 0)
        reste_j = self.cible_jauge() - self.jauge
        if meth == "iem" and self.grenades > 0 and reste_j >= 0.4 * self.baies_iem(P):
            self.grenades -= 1
            n = int(self.baies_iem(P))
            self.gains["grenades"] += 1
            self.act = Act("geste", OUTILS["iem"]["lancer_s"] * hab, lambda: self.tuer(n, OUTILS["iem"]["reste"]))
            if rob:
                self.sol_robots.appendleft(rob)
            return
        if meth == "arrachage" and reste_j >= 0.5 * P["arr_baies"]:
            g = self.geste_arrachage(P, sect)
            n = int(P["arr_baies"])
            self.act = Act("geste", g, lambda: self.tuer(n, P["arr_reste"]))
            if rob:
                self.sol_robots.appendleft(rob)
            return
        t, o = self.t_baie(P, outils, z, sect, info=True)
        self.act = Act("frappe", t + extra, lambda: self.baie_finie(False, rob), o)

    def tuer(self, n, reste):
        self.morts += n
        self.morts_reste = reste

    def baie_finie(self, mort=False, rob=None):
        z, sect = self.zone(), self.secteur()
        if sect is None:
            return
        v, w = self.valeur(z, sect)
        e = self.P["aim_eff"]
        self.ajouter(v * e, w * e)
        if rob:
            self.ajouter(rob[0], rob[1], "robots_sol")
        if mort:
            self.morts -= 1
        if self.etat == "secteur":
            self.jauge += 1
        self.points += QI_POINTS["lame"] * LAMES_PAR_BAIE + QI_POINTS["baie"]
        self.baies_joueur += 1
        self.zinfo[-1]["baies_joueur"] += 1

    def baie_robot(self):
        z, sect = self.zone(), self.secteur()
        if sect is None:
            return
        v, w = self.valeur(z, sect)
        if self.P["rob_ram"]:
            self.ajouter(v, w, "robots")
        else:
            e = self.P["aim_eff"]
            if len(self.sol_robots) < 400:
                self.sol_robots.append((v * e, w * e))
            self.produit_phase[self.phase()] += 0.0
        if self.etat == "secteur":
            self.jauge += 1
            self.points += QI_POINTS["lame"] * LAMES_PAR_BAIE + QI_POINTS["baie"]
        self.baies_robots += 1
        self.zinfo[-1]["baies_robots"] += 1

    def chasser(self, force=False):
        z, sect = self.ctx()
        t = self.t_chasse(self.P, self.outils, z, sect)
        self.act = Act("chasse", t, self.fin_chasse)

    def fin_chasse(self):
        ok = self.rng.random() < self.p_reussite()
        if ok:
            self.critique()
            self.occasion = CHASSE["occasion_s"] - CHASSE["retour_critique_s"]
        else:
            self.serie = 0
            self.rates += 1
            self.occasion = 0.0
        if not ok:
            return
        if self.etat == "armoire":
            z = self.zone()
            d = SCENES["armoire_coupe_s"] if "hache" in self.outils else SCENES["armoire_debranche_s"]
            self.act = Act("geste", d * self.pr["habilete"], self.fin_secteur)
        elif self.etat == "coeur_final":
            self.chute()
        elif self.etat == "verrou":
            self.verrous -= 1

    def critique(self):
        if self.t - self.dernier_crit <= self.P["serie_s"] + 1e-9:
            self.serie += 1
        else:
            self.serie = 1
        self.dernier_crit = self.t
        self.serie_max = max(self.serie_max, self.serie)
        mb, mq = mult_serie(self.serie)
        self.serie_somme += mb
        self.serie_n += 1
        self.crits += 1
        z, sect = self.ctx()
        if self.zone()["type"] != "salle0":
            v, w = self.valeur(z, sect)
            e = self.P["aim_eff"]
            cb = CHASSE["critique_butin"]
            self.ajouter(v * cb * mb * self.P["ech"] * e, w * cb * e, "critiques")
            if self.etat == "secteur":
                self.jauge += 1 + CHASSE["critique_jauge"]
        self.points += QI_POINTS["critique"] * mq + QI_POINTS["lame"] * LAMES_PAR_BAIE + QI_POINTS["baie"]

    def fin_secteur(self):
        z = self.zone()
        for pr in self.promesses:
            if pr["iz"] == self.iz and pr["isect"] == self.isect and not pr["rompue"] and not pr["paye"]:
                pr["paye"] = True
                self.argent += pr["solde"]
                self.produit += pr["solde"]
                self.gains["offres"] += pr["solde"]
        self.points += QI_POINTS["secteur"]
        self.isect += 1
        self.jauge = 0.0
        self.morts = 0
        self.version += 1
        self.jalons[f"secteur_{z['id']}_{self.isect}"] = self.t
        if self.isect >= len(z["secteurs"]) and self.v01:
            self.jalons["aile_rasee"] = self.t
            self.zinfo[-1]["fin"] = self.t
            self.zinfo[-1]["qi"] = self.qi()
            self.fini = True
            return
        if self.isect >= len(z["secteurs"]):
            self.etat = "coeur"
            sect = z["secteurs"][-1]
            self.coeur_total = float(z["coeur"]["baies"])
            self.coeur_reste = self.coeur_total
            self.dernier_offert = False
            self.scene(z["coeur"]["geste_s"] * self.pr["habilete"])
        else:
            self.etat = "secteur"
            self.scene(SCENES["secteur_s"])

    def travailler_coeur(self):
        z = self.zone()
        sect = z["secteurs"][-1]
        if self.coeur_reste <= 0:
            self.etat = "coeur_final"
            self.chasser(force=True)
            return
        if not self.dernier_offert and self.coeur_reste <= 0.5 * self.coeur_total:
            self.dernier_offert = True
            self.faire_offre("dernier")
            if self.file or self.pause_due:
                self.act = Act("oisif", 0.0)
                return
        pv = sect["pv"] * self.m_chute("pv")
        th, o, dp = self.t_coup(self.P, self.outils, pv)
        t = (th - 0.5 * dp) * self.pr["habilete"]

        def fin():
            self.coeur_reste -= 1
            self.points += QI_POINTS["lame"] * LAMES_PAR_BAIE
        self.act = Act("coeur", t, fin, o)

    def chute(self):
        z = self.zone()
        info = self.zinfo[-1]
        info["fin"] = self.t
        self.points_etape[self.ne] = self.points
        sect = z["secteurs"][-1]
        v, _ = self.valeur(z, sect)
        prime = z["coeur"]["prime"] * v
        self.argent += prime
        self.produit += prime
        self.gains["primes"] += prime
        for pr in self.promesses:
            if pr["iz"] == self.iz and not pr["rompue"] and not pr["paye"]:
                pr["paye"] = True
                self.argent += pr["solde"]
                self.produit += pr["solde"]
                self.gains["offres"] += pr["solde"]
        if z["type"] == "hall":
            self.jalons["chute_hall"] = self.t
            self.scene(SCENES["chute_hall_s"])
        else:
            self.chutes.append(z["district"])
            self.jalons[f"chute_{len(self.chutes)}"] = self.t
            self.jalons[f"chute_{z['district']}"] = self.t
            self.scene(SCENES["chute_quartier_s"])
            if z["district"] == "memoire":
                for c in self.credits:
                    if c["avant_memoire"]:
                        c["perdu"] = True
                        c["resultat"] = "perdu (Mémoire tombée)"
        self.ne += 1
        self.points = 0.0
        info["qi"] = self.qi()
        self.argent_max = max(self.argent_max, self.argent)
        self.entree_zone(self.iz + 1)

    def fin_niveau(self):
        z = self.zone()
        self.zinfo[-1]["fin"] = self.t
        self.zinfo[-1]["qi"] = self.qi()
        self.jalons[f"niveau_{z['rang']}"] = self.t
        self.scene(SCENES["niveau_fin_s"])
        self.entree_zone(self.iz + 1)

    def salle_zero(self):
        if "salle_zero" not in self.jalons:
            self.jalons["salle_zero"] = self.t
            self.zinfo[-1]["debut"] = self.t
            self.etat = "verrou"
            self.verrous = math.ceil(self.reserve / RESERVE["rangees_par_verrou"]) if self.reserve else 0
            self.act = Act("scene", SCENES["descente_s"])
            return
        if self.verrous > 0:
            self.chasser(force=True)
            return

        def fin():
            self.points_etape[self.ne] = self.points
            self.jalons["fin"] = self.t
            self.zinfo[-1]["fin"] = self.t
            self.fini = True
        self.act = Act("scene", SCENES["finale_s"], fin)

    def nettoyer(self):
        self.nettoye = True
        tb, _ = self.methode(iem=False)
        d = SCENES["nettoyage_trajet_s"] + self.reserve * BAIES_PAR_RANGEE * tb * 0.5
        r = self.reserve

        def fin():
            self.reserve = 0
            self.gains["nettoyage_rangees"] += r
            self.version += 1
        self.act = Act("geste", d, fin)

    # ------------------------------------------------------------------ offres
    def revenu_5min(self):
        if self.t_actif < 120.0 or len(self.hist) < 2:
            return self.taux_courant()
        t1, p1 = self.hist[-1]
        t0, p0 = self.hist[0]
        for tt, pp in self.hist:
            if t1 - tt <= 300.0:
                t0, p0 = tt, pp
                break
        if t1 - t0 < 30.0:
            return self.taux_courant()
        return max(1e-6, (p1 - p0) / (t1 - t0))

    def erreur_calcul(self, x):
        pal = self.palier()
        if pal == "poly":
            return x * self.rng.uniform(*ERREUR_CALCUL["poly"])
        if pal == "pixels":
            r = self.rng.random()
            if r < ERREUR_CALCUL["pixels_x10"]:
                return x * 10
            if r < ERREUR_CALCUL["pixels_x10"] + ERREUR_CALCUL["pixels_x01"]:
                return x * 0.1
            return x
        if pal == "ascii":
            return x * ERREUR_CALCUL["ascii"]
        if pal == "smiley":
            return self.revenu_5min() * ERREUR_CALCUL["smiley_s"]
        return x

    def rangees_libres(self):
        z = self.zone()
        if z["type"] not in ("hall", "quartier") or self.etat != "secteur":
            return 0
        sect = self.secteur()
        ep = self.epargnees.get((self.iz, self.isect), 0)
        if z["type"] == "hall":
            faites = int(self.jauge // BAIES_PAR_RANGEE)
            return max(0, sect["rangees"] - ep - faites - 1)
        return sect["taille_rangees"] - sect["rangees"] - ep

    def choisir_type_offre(self):
        z = self.zone()
        if z["type"] == "hall":
            poids = dict(OFFRES_POIDS["hall"])
        elif "memoire" in self.chutes:
            poids = dict(OFFRES_POIDS["apres_memoire"])
        else:
            poids = dict(OFFRES_POIDS["avant_memoire"])
        libres = self.rangees_libres()
        if z["type"] == "hall":
            n_ep = OFFRES["epargne"]["rangees"][0]
        elif z["rang"] <= 2:
            n_ep = OFFRES["epargne"]["rangees"][1]
        else:
            n_ep = OFFRES["epargne"]["rangees"][2]
        if "epargne" in poids and (libres < n_ep or self.t < 300):
            poids.pop("epargne")
        if "remise" in poids and libres < OFFRES["remise"]["rangees"]:
            poids.pop("remise")
        o = self.prochain_outil()
        if "troc" in poids and (o is None or self.prix(o) <= self.fonds() or self.t < OFFRES["troc"]["des_s"]):
            poids.pop("troc")
        if "credit" in poids and len(self.chutes) >= 4:
            poids.pop("credit")
        if "cadeau" in poids and self.palier() not in ("ascii", "smiley"):
            poids.pop("cadeau")
        if not poids:
            return None, 0
        tot = sum(poids.values())
        r = self.rng.random() * tot
        for k, w in poids.items():
            r -= w
            if r <= 0:
                return k, n_ep
        return k, n_ep

    def premier_troc_du(self):
        if self.zone()["type"] != "hall" or self.t < OFFRES["troc"]["des_s"]:
            return False
        if any(o["type"] == "troc" for o in self.offres):
            return False
        o = self.prochain_outil()
        return o is not None and o["cat"] == "outil" and self.prix(o) > self.fonds()

    def accepte(self, typ):
        pol = self.pr["offres"]
        if pol == "tout":
            return True
        if pol == "opportuniste":
            if typ == "pot":
                return self.sac_kg >= 0.5 * self.P["sac_kg"] and int(self.P["tube"]) < 3
            return typ in ("credit", "cadeau")
        return False

    def faire_offre(self, impose=None):
        z = self.zone()
        rate = self.revenu_5min()
        n_ep = 0
        if impose:
            typ = impose
        elif not self.offres:
            typ = "pot"
        elif self.premier_troc_du():
            typ = "troc"
        else:
            typ, n_ep = self.choisir_type_offre()
            if typ is None:
                return
        O = OFFRES[typ]
        idx = 0 if z["type"] == "hall" else (1 if z["rang"] <= 2 else 2)
        montant, pause, objet, conc = 0.0, 0.0, None, ""
        if typ == "pot":
            pause = O["pause_s"][idx]
            montant = OFFRES["premier_montant"] if not self.offres else nice(
                self.erreur_calcul(rate * pause * O["tentation"]))
            conc = f"{pause:.0f} s de pause"
        elif typ == "epargne":
            tb, _ = self.methode(iem=False)
            montant = nice(self.erreur_calcul(rate * n_ep * BAIES_PAR_RANGEE * tb * O["tentation"]))
            conc = f"{n_ep} rangée(s) épargnée(s)"
        elif typ == "troc":
            objet = self.prochain_outil()
            c = self.prix(objet)
            pause = min(O["pause_max_s"], max(O["pause_min_s"], O["part"] * c / max(rate, 1e-6)))
            montant = c
            conc = f"{pause:.0f} s de pause"
        elif typ == "remise":
            montant = 0.0
            conc = "1 rangée épargnée"
        elif typ == "credit":
            montant = nice(self.erreur_calcul(rate * O["delai_s"] * O["tentation"]))
            conc = "laisser un autre quartier 5 min"
        elif typ == "dernier":
            montant = nice(self.erreur_calcul(rate * O["secondes"] * O["tentation"]))
            conc = "le cœur se répare d'un cran"
        elif typ == "cadeau":
            montant = nice(self.erreur_calcul(rate * O["secondes"]))
            conc = "rien"
        ok = self.accepte(typ)
        self.offres.append({"t": self.t, "type": typ, "montant": montant, "accepte": ok, "palier": self.palier(),
                            "zone": z["id"], "concession": conc, "objet": objet["id"] if objet else None})
        if not ok:
            return
        self.compromission += O["points"]
        if typ == "pot":
            self.argent += montant
            self.produit += montant
            self.gains["offres"] += montant
            self.pause_due += pause
        elif typ == "epargne":
            av = montant * O["avance"]
            self.argent += av
            self.produit += av
            self.gains["offres"] += av
            self.promesses.append({"iz": self.iz, "isect": self.isect, "rangees": n_ep, "solde": montant - av,
                                   "rompue": False,
                                   "paye": False})
            self.reserve += n_ep
            self.epargnees[(self.iz, self.isect)] += n_ep
        elif typ == "troc":
            self.acheter(objet, gratuit=True, origine="troc")
            self.gains["troc_valeur"] += montant
            self.pause_due += pause
        elif typ == "remise":
            self.remise_jusqua = self.t + O["duree_s"]
            self.reserve += O["rangees"]
            self.epargnees[(self.iz, self.isect)] += O["rangees"]
        elif typ == "credit":
            self.credit_jusqua = self.t + O["delai_s"]
            self.credits.append({"t": self.t + O["delai_s"], "montant": montant, "perdu": False,
                                 "avant_memoire": "memoire" not in self.chutes, "resultat": None})
            self.reserve += O["rangees"]
        elif typ == "dernier":
            self.argent += montant
            self.produit += montant
            self.gains["offres"] += montant
            self.coeur_reste += O["reparation"] * self.coeur_total
        elif typ == "cadeau":
            self.argent += montant
            self.produit += montant
            self.gains["offres"] += montant
        self.version += 1

    # ------------------------------------------------------------------ mesures
    def echantillonner(self):
        self.hist.append((self.t_actif, self.produit_butin))
        while len(self.hist) > 2 and self.hist[0][0] < self.t_actif - 330.0:
            self.hist.popleft()
        self.argent_max = max(self.argent_max, self.argent)
        if self.t - self.dernier_echant >= 60.0:
            self.dernier_echant = self.t
            if not self.fini and self.zone()["type"] != "salle0":
                self.evaluer()
            self.echant.append({"t": self.t, "argent": self.argent, "produit": self.produit, "qi": self.qi(),
                                "zone": self.zone()["id"], "palier": self.palier(), "depense": self.depense})
        if self.t - self.dernier_vue >= 10.0 and not self.fini:
            self.dernier_vue = self.t
            z = self.zone()
            if z["type"] != "salle0" and (self.act is None or self.act.type != "scene") and not self.v01:
                self.vue.append((self.t, self.en_vue()))
            elif self.v01 and (self.act is None or self.act.type != "scene"):
                self.vue.append((self.t, self.en_vue()))

    def en_vue(self):
        m = self.taux_courant()
        f = self.fonds()
        best = None
        for a in self.catalogue:
            if a["id"] == "CAL" or not self.disponible(a):
                continue
            if a["cat"] not in ("outil", "badge", "vitrine") and not self.utile.get(a["id"], True):
                continue
            w = max(0.0, self.prix(a) - f) / (m * 60.0)
            if best is None or w < best:
                best = w
        return best


def prix_ere_rang(r, off):
    i = 2 * r + off
    if i < len(DEMI_ERES):
        return ERE[DEMI_ERES[i]]
    return ERE[DEMI_ERES[-1]] * ERE_AU_DELA ** (i - len(DEMI_ERES) + 1)


def prix_defaut(a, ordre=None):
    ordre = ordre or ORDRE_DEFAUT
    p = a["prix"]
    if p[0] == "fixe":
        return p[1]
    if p[0] == "ere":
        return nice(ERE[p[1]] * p[2])
    if p[0] == "dans":
        return nice(prix_ere_rang(ordre.index(p[1]), p[2]) * p[3])
    r = max(ordre.index(p[1]) + 1, p[4] if len(p) > 4 else 1) if p[0] == "chute" else p[1]
    return nice(prix_ere_rang(r, p[2]) * p[3])


def prix_par_rang(a):
    p = a["prix"]
    if p[0] == "dans":
        return [nice(prix_ere_rang(r - 1, p[2]) * p[3]) for r in range(1, 6)]
    if p[0] != "chute":
        return None
    return [nice(prix_ere_rang(max(r, p[4] if len(p) > 4 else 1), p[2]) * p[3]) for r in range(1, 6)]


def jouer(profil="moyen", ordre=None, strategie="equilibre", graine=GRAINE, v01=None):
    return Partie(profil, ordre, strategie, graine, v01).jouer()


# =============================================================================== analyses
def ecarts_achats(P, jusqua=None):
    """Écarts entre deux passages en caisse (les achats faits dans la même minute comptent pour un)."""
    ts = []
    for a in P.achats:
        if a["origine"] == "achat" and (jusqua is None or a["t"] <= jusqua):
            if not ts or a["t"] - ts[-1] > 60.0:
                ts.append(a["t"])
    return [b - a for a, b in zip(ts, ts[1:])]


def vue_stats(P, jusqua=None):
    """(plus longue attente d'un achat voulu, en min ; part du temps au-delà de 3 min ; nombre d'échantillons
    sans rien d'intéressant)."""
    v = [(t, x) for t, x in P.vue if jusqua is None or t <= jusqua]
    vals = [x for _, x in v if x is not None]
    rien = sum(1 for _, x in v if x is None)
    if not vals:
        return 0.0, 0.0, rien
    au_dela = sum(1 for x in vals if x > EN_VUE_MAX_MIN) / len(v)
    return max(vals), au_dela, rien


def vue_parts(P):
    """(part du temps avec un achat voulu à 3 min au plus ; plus grande distance de l'achat voulu le plus proche,
    en min ; minutes de creux ; plus long creux d'affilée, en min). Un échantillon toutes les 10 s, hors scènes."""
    v = P.vue
    if not v:
        return 1.0, 0.0, 0.0, 0.0
    ok = sum(1 for _, x in v if x is not None and x <= EN_VUE_MAX_MIN)
    vals = [x for _, x in v if x is not None]
    creux = sum(10.0 for _, x in v if x is None) / 60.0
    per = periodes(P, lambda x: x is None)
    cm = max(((b - a) / 60.0 for a, b in per), default=0.0)
    return ok / len(v), max(vals, default=0.0), creux, cm


def periodes(P, cond, ecart=20.0):
    """Périodes contiguës (début, fin) des échantillons de vue qui vérifient cond."""
    per = []
    for t, x in P.vue:
        if cond(x):
            if per and t - per[-1][1] <= ecart:
                per[-1][1] = t
            else:
                per.append([t, t])
    return [(a, b + 10.0) for a, b in per]


def revenu_par_minute(P, a, b):
    """Valeur produite (butin, primes, offres) par minute entre a et b (s)."""
    E = P.echant
    pa = pb = None
    for e in E:
        if e["t"] <= a:
            pa = e
        if e["t"] <= b:
            pb = e
    if pa is None and E and a <= E[0]["t"]:
        pa = {"t": 0.0, "produit": 0.0}
    if pa is None or pb is None or pb["t"] <= pa["t"]:
        return None
    return (pb["produit"] - pa["produit"]) / ((pb["t"] - pa["t"]) / 60.0)


def jalons_profil(P):
    J = P.jalons
    return {
        "premiere_vente": J.get("premiere_vente"), "premier_achat": J.get("premier_achat"),
        "OUT_EXT": J.get("OUT_EXT"), "OUT_HCH": J.get("OUT_HCH"), "chute_hall": J.get("chute_hall"),
        "chute_1": J.get("chute_1"), "OUT_MAS": J.get("OUT_MAS"), "niveau_1": J.get("niveau_1"),
        "chute_2": J.get("chute_2"), "OUT_ROB": J.get("OUT_ROB"), "niveau_2": J.get("niveau_2"),
        "chute_3": J.get("chute_3"), "OUT_IEM": J.get("OUT_IEM"), "niveau_3": J.get("niveau_3"),
        "chute_4": J.get("chute_4"), "niveau_4": J.get("niveau_4"), "chute_5": J.get("chute_5"),
        "salle_zero": J.get("salle_zero"), "fin": J.get("fin"),
    }


JALONS_NOMS = [
    ("premiere_vente", "Première vente à Marco", ""),
    ("premier_achat", "Premier achat", ""),
    ("OUT_EXT", "Extincteur (palier 2), premier nouvel outil", "< 15 min"),
    ("OUT_HCH", "Hache (palier 3)", "30 min environ (25 à 40)"),
    ("chute_hall", "Chute du Hall Général (le Guichet)", "40 min environ (35 à 45)"),
    ("chute_1", "Chute du 1er quartier", "+45 min environ"),
    ("OUT_MAS", "Masse (palier 4)", "après le 1er quartier"),
    ("niveau_1", "Niveau −1 terminé", ""),
    ("chute_2", "Chute du 2e quartier", "+45 min environ"),
    ("OUT_ROB", "Robots retournés (palier 5)", "2 h environ"),
    ("niveau_2", "Niveau −2 terminé", ""),
    ("chute_3", "Chute du 3e quartier", "+45 min environ"),
    ("OUT_IEM", "Grenades IEM (palier 6)", "après le 3e quartier"),
    ("niveau_3", "Niveau −3 terminé", ""),
    ("chute_4", "Chute du 4e quartier", "+45 min environ"),
    ("niveau_4", "Niveau −4 terminé", ""),
    ("chute_5", "Chute du 5e quartier : descente vers la salle zéro", "4 h environ"),
    ("salle_zero", "Arrivée dans la salle zéro", ""),
    ("fin", "Fin principale", "4 à 6 h"),
]


def controles(parties, strategies=None, ordres_res=None):
    """Liste de (profil, cible, valeur, tenue)."""
    C = []
    for nom in PROFILS_ORDRE:
        P = parties[nom]
        J = P.jalons
        f = PROFILS[nom]["fr"]
        ext = J.get("OUT_EXT")
        C.append((f, "Extincteur avant 15 min", hm(ext), ext is not None and ext < 15 * 60))
        fin = J.get("fin")
        if nom == "rapide":
            C.append((f, "Fin entre 3 h 45 et 6 h", hm(fin), fin is not None and 225 * 60 <= fin <= 360 * 60))
        else:
            C.append((f, "Fin entre 4 et 6 h", hm(fin), fin is not None and 240 * 60 <= fin <= 360 * 60))
        part, attente, creux, creux_max = vue_parts(P)
        C.append((f, "Un achat voulu à 3 min de jeu au plus : part du temps", pct(part), part >= 0.995))
        C.append((f, "Pas de mur : l'achat voulu le plus proche jamais à plus de 3 min", nfr(attente, 1) + " min",
                  attente <= EN_VUE_MAX_MIN + 1e-9))
        C.append((f, "Pas de creux (rien d'intéressant à acheter)",
                  f"{nfr(creux, 0)} min en tout, {nfr(creux_max, 0)} min d'affilée au plus", creux < 1.0))
        C.append((f, "Pas de « farm » faute d'argent (moins d'1 min)", nfr(P.farm_s / 60.0, 1) + " min",
                  P.farm_s < 60.0))
        e = ecarts_achats(P)
        C.append((f, "Écart entre deux achats : 90 % sous 4 min",
                  f"médiane {nfr(quantile(e, 0.5) / 60.0, 1)} min, 90 % sous {nfr(quantile(e, 0.9) / 60.0, 1)} min",
                  quantile(e, 0.9) <= 240.0))
    P = parties["moyen"]
    J = P.jalons
    h = J.get("OUT_HCH")
    C.append(("Moyen", "Hache (3e palier) entre 25 et 40 min", hm(h), h is not None and 25 * 60 <= h <= 40 * 60))
    ch = J.get("chute_hall")
    C.append(("Moyen", "Chute du Hall Général vers 40 min (35 à 45)", hm(ch),
              ch is not None and 35 * 60 <= ch <= 45 * 60))
    dur = durees_quartiers(P)
    if dur:
        moy = sum(dur) / len(dur)
        C.append(("Moyen", "Un quartier (et son niveau) toutes les 45 min environ (40 à 50)",
                  nfr(moy / 60.0, 0) + " min en moyenne", 40 * 60 <= moy <= 50 * 60))
    rob = J.get("OUT_ROB")
    C.append(("Moyen", "Robots retournés vers 2 h (1 h 45 à 2 h 20)", hm(rob),
              rob is not None and 105 * 60 <= rob <= 140 * 60))
    c5 = J.get("chute_5")
    C.append(("Moyen", "Descente vers la salle zéro vers 4 h (3 h 45 à 4 h 30)", hm(c5),
              c5 is not None and 225 * 60 <= c5 <= 270 * 60))
    inv = inversions_prix()
    C.append(("Catalogue", "Prix croissants dans chaque piste", "aucune inversion" if not inv else ", ".join(inv),
              not inv))
    mx = max(P.argent_max, max(prix_defaut(a) for a in CATALOGUE))
    C.append(("Lisibilité", "Plus grand montant sous 100 millions (pas de notation scientifique)", aff(mx),
              mx < 1e8))
    T = parties["tout"]
    ft, fm = T.jalons.get("fin"), P.jalons.get("fin")
    if ft and fm:
        d = (ft - fm) / fm
        C.append(("Accepte tout", "Pas plus de 3 % plus rapide que le joueur qui refuse", f"{pfr(d * 100)} %",
                  d >= -0.03))
        e1, e2 = T.jalons.get("OUT_HCH"), P.jalons.get("OUT_HCH")
        C.append(("Accepte tout", "Les offres font gagner du temps au début (hache plus tôt)",
                  f"{hm(e1)} contre {hm(e2)}", e1 is not None and e2 is not None and e1 <= e2))
    if strategies:
        ref = strategies["equilibre"].jalons.get("fin")
        meilleur = min((s.jalons.get("fin") or 1e9, k) for k, s in strategies.items())
        C.append(("Stratégies", "Aucune stratégie plus de 3 % plus rapide que la référence",
                  f"{STRATEGIES[meilleur[1]]['fr']} : {pfr((meilleur[0] - ref) / ref * 100)} %",
                  meilleur[0] >= ref * 0.97))
        ru = strategies["ruee"].jalons.get("fin")
        C.append(("Stratégies", "La ruée (outils et badges seulement) est nettement plus lente (+10 % au moins)",
                  f"{pfr((ru - ref) / ref * 100)} %" if ru else "pas finie en 10 h", ru is None or ru >= ref * 1.10))
    if ordres_res:
        fins = sorted(f for f, _ in ordres_res)
        C.append(("Ordres", "Les 120 ordres de quartiers finissent tous entre 4 et 6 h",
                  f"{hm(fins[0])} à {hm(fins[-1])}", fins[0] >= 240 * 60 and fins[-1] <= 360 * 60))
    return C


def quantile(xs, q):
    if not xs:
        return 0.0
    s = sorted(xs)
    i = min(len(s) - 1, max(0, int(math.ceil(q * len(s))) - 1))
    return s[i]


def durees_quartiers(P):
    J = P.jalons
    pts = [J.get("chute_hall")] + [J.get(f"chute_{k}") for k in range(1, 6)]
    if any(x is None for x in pts):
        return []
    return [b - a for a, b in zip(pts, pts[1:])]


def inversions_prix():
    pistes = defaultdict(list)
    for a in CATALOGUE:
        parts = a["id"].rsplit("_", 1)
        if len(parts) == 2 and parts[1].isdigit():
            pistes[parts[0]].append((int(parts[1]), prix_defaut(a), a["id"]))
    inv = []
    for k, L in pistes.items():
        L.sort()
        for (n1, p1, i1), (n2, p2, i2) in zip(L, L[1:]):
            if p2 < p1 and not k.startswith("BDG"):
                inv.append(f"{i1} > {i2}")
    return inv


# =============================================================================== calibrage
CIBLES = {"hall": 38.0 * 60, "quartier": 39.0 * 60, "niveau": 5.5 * 60}


def mesurer_eres(P):
    out = {}
    for e in ORDRE_ERES:
        t = P.temps_phase.get(e, 0.0)
        if t > 60:
            out[e] = P.produit_phase.get(e, 0.0) / (t / 60.0)
    return out


def calibrer(iterations=8, bavard=True):
    global ERE
    for it in range(iterations):
        P = jouer("moyen")
        mes = mesurer_eres(P)
        nouv = {}
        for e in ORDRE_ERES:
            if e in mes:
                nouv[e] = round(0.5 * ERE[e] + 0.5 * mes[e], 2)
            else:
                nouv[e] = ERE[e]
        ERE = nouv
        for zi in P.zinfo:
            if zi["fin"] is None or zi["debut"] is None:
                continue
            d = zi["fin"] - zi["debut"]
            if zi["type"] == "quartier":
                R = RANGS[zi["rang"] - 1]
                cible = CIBLES["quartier"]
                f = (cible / d) ** 0.7
                R["rangees"] = max(4, int(round(R["rangees"] * f)))
            elif zi["type"] == "niveau":
                k = zi["rang"] - 1
                f = (CIBLES["niveau"] / d) ** 0.7
                NIVEAU["rangees"][k] = max(2, int(round(NIVEAU["rangees"][k] * f)))
        for k, (a, b) in enumerate(zip(QI_JALONS, QI_JALONS[1:])):
            if k < len(QI_P0) and k in P.points_etape and P.points_etape[k] > 0:
                QI_P0[k] = round(P.points_etape[k] / math.log(1 / (1 - QI_PART_VISEE)), -1)
        if bavard:
            J = P.jalons
            print(f"# itération {it + 1} : ext {hm(J.get('OUT_EXT'))}, hache {hm(J.get('OUT_HCH'))}, "
                  f"hall {hm(J.get('chute_hall'))}, " +
                  ", ".join(f"Q{k} {hm(J.get(f'chute_{k}'))}" for k in range(1, 6)) + f", fin {hm(J.get('fin'))}",
                  file=sys.stderr)
    print("ERE = " + repr(ERE))
    print("RANGS rangées = " + repr([R["rangees"] for R in RANGS]))
    print("NIVEAU rangées = " + repr(NIVEAU["rangees"]))
    print("QI_P0 = " + repr(QI_P0))


# =============================================================================== sorties
NOMS_ERES = {"h1": "Hall, bloc sud", "h2": "Hall, bloc centre", "h3": "Hall, bloc nord"}
for _k in range(1, 6):
    NOMS_ERES[f"q{_k}a"] = f"{_k}e quartier, 1re moitié" if _k > 1 else "1er quartier, 1re moitié"
    NOMS_ERES[f"q{_k}b"] = f"{_k}e quartier, 2e moitié" if _k > 1 else "1er quartier, 2e moitié"

CATEGORIES = {"divers": "Divers", "clavier": "Clavier", "outil": "Outil", "extincteur": "Extincteur",
              "hache": "Hache", "masse": "Masse", "robots": "Robots", "iem": "Grenades IEM", "sac": "Sac",
              "ramassage": "Aimant", "trajets": "Tubes", "chaleur": "Protections", "chasse": "Chasse",
              "equipement": "Équipement", "badge": "Badge", "quartier": "Objet de quartier",
              "vitrine": "Vitrine de Marco"}

HYPOTHESES = [
    "Unité : l'euro en français, le dollar en anglais, avec les mêmes nombres ; une option force l'un ou l'autre. "
    "Le jeu stocke l'argent en centimes entiers : le porte-monnaie en `long`, les prix en `int`.",
    "Un joueur simulé par pas de 2 s, de la sortie du monte-charge à la fin principale. Il frappe, traque la "
    "pensée de RITA, ramasse, revend chez Marco et achète. Une graine aléatoire fixe (1) rend les parties "
    "reproductibles ; 30 graines mesurent la dispersion.",
    "Parcours : le Hall Général (son aile sud-est : 3 blocs de 6 rangées de 18 baies, toutes à éteindre, puis le "
    "Guichet), les cinq quartiers dans l'ordre choisi (4 secteurs et un cœur chacun), un niveau du dessous après "
    "chacun des quatre premiers (il s'ouvre à la chute du quartier, sans badge), puis la salle zéro. Ordre par "
    "défaut : Refroidissement, Vision, Mémoire, Énergie, Voix. La difficulté et la valeur suivent le rang "
    "d'attaque, pas le nom du quartier ; l'ordre ne joue que par les effets des chutes (les robots attendent la "
    "Vision) : les 120 ordres possibles finissent tous entre 4 et 6 h.",
    "Une baie de base : 1 porte vitrée (2 PV), 6 lames (1 PV), 6 cartes (claquent avec leur lame), 2 ventilateurs "
    "(0,5 PV), soit 9 PV, environ 1,23 € et 1,13 kg de butin au bloc sud du Hall Général. Bloc centre : PV ×3, "
    "valeur ×2 ; bloc nord (baies blindées) : PV ×6, valeur ×3,5. Le prix au kilo de la ferraille suit la racine "
    "carrée de la valeur de la zone ; les composants portent le reste.",
    "Une jauge de rangées à éteindre par secteur ; une baie compte quand elle est éteinte ; une baie morte bloque "
    "la pensée tout de suite mais ne compte qu'une fois vidée (elle garde une part de ses PV). Un critique dans le "
    "secteur ouvre l'armoire ; à la fin, le cœur vaut un nombre de baies, puis un dernier critique fait tomber la "
    "zone. Dans le Hall Général, une rangée épargnée sort de la jauge du bloc.",
    "Objets de quartier : Marco vend trois objets propres à chaque quartier dès l'entrée dans ce quartier (deux "
    "qui accélèrent le travail, un qui augmente la valeur du butin, seulement dans ce quartier), à 2 à 3 min de "
    "revenu de la demi-ère où le quartier est attaqué. La vitrine de Marco (6 apparences d'outils, sans effet) "
    "ouvre à l'entrée dans le 4e quartier : le joueur y dépense ce qui dépasse le prix du prochain outil ou badge.",
    "Temps d'une baie = (coups + déplacement) × habileté × chaleur × (1 + défenses) + ramassage. La masse avance "
    "d'une baie par coup, pas par baie cassée : son onde rend les déplacements moins nombreux. Une baie morte "
    "(arrachée, grenade) garde une part de ses PV.",
    "Arracher une rangée à la hache : trancher son faisceau (4 fois les PV d'une baie) puis tirer 5 s. Ce geste "
    "domine au 1er quartier et s'efface quand les faisceaux deviennent trop épais pour la hache.",
    "Grenades IEM : rechargées au comptoir de Marco seulement (pas d'explosifs dans les tubes). Le joueur fait "
    "l'aller-retour quand le temps gagné dépasse le trajet ; la Fabrique supprime ce trajet.",
    "Chasse : une occasion toutes les 20 s de travail, saisie avec une probabilité propre au profil ; temps de "
    "chasse selon la zone, le QI, les améliorations et l'avancement du secteur. Un critique fait éclater la baie de "
    "la pensée et les trois baies voisines de sa rangée : 4 baies de jauge, et le butin de 3 baies (les cartes "
    "grillées ne valent rien), multiplié par la série et le Contrat collector.",
    "QI : 14 000 au départ, un jalon par zone tombée (9 000, 5 000, 1 800, 600, 180, 40, 3). Dans une étape, "
    "QI = jalon suivant + écart × max(0,1 ; e^(-points / P0)) ; points : 1 par lame, 2 par baie, 10 × série par "
    "critique, 150 par secteur. P0 est réglé pour que le travail d'une étape mange 70 % de l'écart.",
    "Règle d'achat : outils et badges dès que possible ; une amélioration si elle se rembourse en 60 min au plus "
    "(gain moyen de rythme d'argent et de jauge). Le joueur épargne quand le prochain outil ou badge est à moins "
    "de 3 min de revenu. Il va chez Marco quand son sac est plein ou dès qu'il peut payer ce qu'il veut.",
    "Prix : revenu par minute du joueur moyen dans l'ère de l'objet × un nombre de minutes, arrondi à deux "
    "chiffres significatifs (au demi-euro sous 10 €). Les objets débloqués par la chute d'un quartier sont "
    "indexés sur le rang de cette chute, les objets de quartier sur le rang du quartier. Les indices d'ère sont "
    "recalculés par `--calibrer`.",
    "Offres de RITA : la première au bout de 90 s (5 €), puis toutes les 2 à 4 min de travail. Montant = revenu "
    "des 5 dernières minutes × durée × tentation (1,1 à 1,3), faussé par son QI. La pause d'un pot-de-vin ou "
    "d'un troc ne court que dans le hall de l'accord (en sortir la gèle) : pas d'aller-retour chez Marco pendant "
    "la pause. Coût caché : chaque rangée épargnée (épargne, remise, et une par crédit) reste allumée et nourrit "
    "la réserve : +8 % de PV aux niveaux du dessous, +2,5 % de temps de chasse partout (+5 % de plus en bas) et "
    "un verrou de plus (une chasse) dans la salle zéro toutes les 2 rangées. La chute de la Mémoire efface les "
    "promesses et les dettes, pas les rangées allumées : elles nourrissent la réserve jusqu'à ce que le joueur "
    "les casse, ce qui n'est plus une trahison.",
    "Profils : moyen, rapide (habileté ×0,92, chasse ×0,85, 82 % de réussite), lent (×1,15, ×1,2, 62 %), et "
    "« accepte tout » (le moyen qui dit oui à chaque offre). Le temps « oisif » (5 à 12 %) couvre l'exploration, "
    "les menus et les hésitations.",
    "Affichage : deux décimales sous 100 €, entiers jusqu'au million, puis « 1,25 M€ » (« $1.25 M » en anglais). "
    "Jamais de notation scientifique.",
]


def md(entetes, lignes):
    out = ["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"]
    for l in lignes:
        out.append("| " + " | ".join(str(x).replace("|", "/") for x in l) + " |")
    return "\n".join(out)


def cr(x):
    s = aff(x)
    return s + ("€" if s.endswith("M") else " €")


def cr_en(x):
    return "$" + aff(x, "en")


def texte_condition(c):
    if not c:
        return ""
    if c[0] == "chutes":
        return f"après {c[1]} quartier(s) tombé(s)"
    if c[0] == "chute":
        s = f"après la chute : {QUARTIERS[c[1]]['fr']}"
        return s + (f", et au moins {c[2]} quartiers tombés" if len(c) > 2 and c[2] > 1 else "")
    if c[0] == "badge":
        return ("en vente dès le bloc nord du Hall Général" if c[1] == 1 else
                "en vente dès l'entrée dans le quartier précédent")
    if c[0] == "dans":
        return f"en vente dès l'entrée dans : {QUARTIERS[c[1]]['fr']}"
    if c[0] == "entres":
        return f"en vente dès l'entrée dans le {c[1]}e quartier"
    return ""


def minutes_txt(t):
    return "—" if t is None else nfr(t / 60.0, 1)


def journal(P):
    lignes = []
    for a in P.achats:
        nom = PAR_ID[a["id"]]["fr"]
        lignes.append((a["t"], f"{hm(a['t'])}  {a['zone']:<16} {nom:<34} {aff(a['cout']):>12}  {a['origine']}"))
    for k, v in P.jalons.items():
        lignes.append((v, f"{hm(v)}  jalon {k}"))
    return "\n".join(l for _, l in sorted(lignes))


def section_jalons(parties):
    L = []
    for k, nom, cible in JALONS_NOMS:
        L.append([nom, cible or "—"] + [hm(jalons_profil(parties[p]).get(k)) for p in PROFILS_ORDRE])
    return md(["Jalon", "Cible", "Moyen", "Rapide", "Lent", "Accepte tout"], L)


def section_zones(P):
    L = []
    for zi in P.zinfo:
        if zi["debut"] is None:
            continue
        d = (zi["fin"] - zi["debut"]) if zi["fin"] else None
        L.append([zi["fr"], hm(zi["arrivee"]), hm(zi["fin"]), minutes_txt(d), zi["rangees"], zi["baies_joueur"],
                  zi["baies_robots"], "—" if zi["qi"] is None else nfr(round(zi["qi"]), 0)])
    return md(["Zone", "Arrivée", "Chute ou fin", "Durée (min)", "Rangées à éteindre", "Baies du joueur",
               "Baies des robots", "QI après"], L)


def section_revenus(parties):
    fin = max(P.jalons.get("fin") or P.t for P in parties.values())
    L = []
    t = 0.0
    while t < fin:
        ligne = [f"{hm(t)} à {hm(t + 900)}"]
        for p in PROFILS_ORDRE:
            r = revenu_par_minute(parties[p], t, t + 900)
            ligne.append("—" if r is None or (parties[p].jalons.get("fin") or 1e9) < t else aff(r))
        L.append(ligne)
        t += 900.0
    return md(["Tranche de jeu", "Moyen", "Rapide", "Lent", "Accepte tout"], L)


def section_ecarts(parties):
    L = []
    for p in PROFILS_ORDRE:
        P = parties[p]
        e = ecarts_achats(P)
        n = sum(1 for a in P.achats if a["origine"] == "achat")
        part, att, creux, cm = vue_parts(P)
        L.append([PROFILS[p]["fr"], n, nfr(quantile(e, 0.5) / 60.0, 1), nfr(quantile(e, 0.9) / 60.0, 1),
                  nfr(max(e, default=0) / 60.0, 1), pct(part), nfr(att, 1), nfr(creux, 0)])
    t1 = md(["Profil", "Achats", "Écart médian (min)", "90 % sous (min)", "Plus long (min)",
             "Achat voulu à 3 min au plus", "Plus loin (min)", "Creux (min)"], L)
    P = parties["moyen"]
    ts = [a["t"] for a in P.achats if a["origine"] == "achat"]
    fin = P.jalons.get("fin") or P.t
    L2 = []
    h = 0
    while h * 3600 < fin:
        dans = [t for t in ts if h * 3600 <= t < (h + 1) * 3600]
        e = [b - a for a, b in zip(dans, dans[1:])]
        L2.append([f"{h}h00 à {h + 1}h00", len(dans), nfr((sum(e) / len(e)) / 60.0 if e else 0, 1),
                   nfr(max(e, default=0) / 60.0, 1)])
        h += 1
    t2 = md(["Heure de jeu (moyen)", "Achats", "Écart moyen (min)", "Plus long (min)"], L2)
    return t1, t2


def section_paliers(parties):
    L = []
    noms = [("clavier", None), ("extincteur", "OUT_EXT"), ("hache", "OUT_HCH"), ("masse", "OUT_MAS"),
            ("robots", "OUT_ROB"), ("iem", "OUT_IEM")]
    for p in PROFILS_ORDRE:
        P = parties[p]
        J = P.jalons
        ts = [0.0] + [J.get(j) for _, j in noms[1:]]
        fin = J.get("fin") or P.t
        ligne = [PROFILS[p]["fr"]]
        for k in range(6):
            a = ts[k]
            b = next((x for x in ts[k + 1:] if x is not None), fin)
            ligne.append("—" if a is None else f"{hm(a)} ({nfr((b - a) / 60.0, 0)} min)")
        L.append(ligne)
    return md(["Profil"] + [f"{OUTILS[o]['palier']}. {OUTILS[o]['fr']}" for o, _ in noms], L)


def section_catalogue(P):
    L = []
    for a in CATALOGUE:
        t = P.possede.get(a["id"])
        pre = ", ".join(a["pre"]) if a["pre"] else "—"
        if a["cond"]:
            pre += " ; " + texte_condition(a["cond"])
        pr = prix_par_rang(a)
        cout = cr(prix_defaut(a))
        if pr:
            cout += " (rang 1 à 5 : " + " / ".join(aff(x) for x in pr) + ")"
        L.append([a["id"], a["fr"], CATEGORIES[a["cat"]], a["palier"] or "—", cout, pre.lstrip(" ;"),
                  a["effet_fr"], hm(t) if t is not None else "—"])
    return md(["Id", "Nom", "Catégorie", "Palier", "Coût", "Prérequis", "Effet", "Achat (moyen)"], L)


def section_butin():
    Z = construire_parcours(ORDRE_DEFAUT)
    L = []
    for z in Z:
        for i, sect in enumerate(z["secteurs"]):
            if z["type"] == "quartier" and i not in (0, 3):
                continue
            nom = z["fr"] + (f", secteur {i + 1}" if len(z["secteurs"]) > 1 else "")
            v = sum(q * sect["pu"][k] for k, q in sect["q"].items())
            w = sum(q * BUTIN[k]["kg"] for k, q in sect["q"].items())
            pu = sect["pu"]
            L.append([nom, nfr(round(sect["pv"]), 0), aff(v), nfr(w, 2), aff(pu["verre"]), aff(pu["cuivre"]),
                      aff(pu["puce"]), aff(pu["barrette"]), aff(pu["gpu"]), aff(pu["antique"])])
    return md(["Zone (ordre par défaut)", "PV d'une baie", "Valeur d'une baie", "kg", "Verre /kg", "Cuivre /kg",
               "Puce", "Barrette", "Carte graphique", "Antiquité"], L)


def section_outils():
    O = OUTILS
    L = [[1, O["clavier"]["fr"], "Départ", f"{nfr(O['clavier']['degats'])} PV × {nfr(O['clavier']['cadence'])}/s",
          "9 coups par baie de base"],
         [2, O["extincteur"]["fr"], "Avant 15 min", f"{nfr(O['extincteur']['degats'])} PV × "
                                                    f"{nfr(O['extincteur']['cadence'], 1)}/s",
          f"gel {nfr(O['extincteur']['gel_s'])} s puis un coup sur les baies en surchauffe"],
         [3, O["hache"]["fr"], "25 à 40 min", f"{nfr(O['hache']['degats'])} PV × {nfr(O['hache']['cadence'], 1)}/s",
          f"faisceau = {nfr(O['hache']['faisceau_pv'])} × PV d'une baie, tirer {nfr(O['hache']['arrache_s'])} s : 18 "
          f"baies mortes à {pct(PARAMS_DEPART['arr_reste'])} de PV ; chasse ×{nfr(O['hache']['piege'])}"],
         [4, O["masse"]["fr"], "Après le 1er quartier", f"{nfr(O['masse']['degats'])} PV par coup, levée "
                                                        f"{nfr(PARAMS_DEPART['mas_leve'], 1)} s + "
                                                        f"{nfr(O['masse']['retour_s'], 1)} s",
          f"onde {pct(O['masse']['onde'])} sur la baie suivante, double sur un coup parfait"],
         [5, O["robots"]["fr"], "Après la Vision, vers 2 h", f"{nfr(O['robots']['dps'])} PV/s par robot",
          f"+{nfr(O['robots']['surcout_s'])} s par baie ; 2 robots, puis 4, 8, 12"],
         [6, O["iem"]["fr"], "Après le 3e quartier", f"{int(25 / LARGEUR_BAIE_M) * 2} baies par grenade",
          f"baies mortes à {pct(O['iem']['reste'])} de PV ; recharge {nfr(O['iem']['recharge_min'] * 60)} s de "
          f"revenu par grenade, au comptoir"]]
    return md(["Palier", "Outil", "Arrivée visée", "Frappe", "Particularité"], L)


def section_chasse(P):
    tot = sum(P.gains[k] for k in ("butin", "robots", "robots_sol", "critiques", "farm")) or 1.0
    L = [["Critiques réussis", P.crits], ["Chasses ratées", P.rates],
         ["Réussite", pct(P.crits / max(1, P.crits + P.rates))], ["Série la plus longue", P.serie_max],
         ["Multiplicateur de série moyen", nfr(P.serie_moyenne(), 2)],
         ["Part du butin venue des critiques", pct(P.gains["critiques"] / tot)],
         ["Temps passé à chasser", f"{nfr(P.temps['chasse'] / 60.0, 0)} min ({pct(P.temps['chasse'] / P.t)})"]]
    t1 = md(["Chasse (moyen)", "Valeur"], L)
    t2 = md(["Série", "Butin du critique", "Points de QI du critique"],
            [[f"{s} et plus", f"×{nfr(b)}", f"×{nfr(q)}"] for s, b, q in SERIE])
    return t1, t2


def section_qi(P):
    noms = ["Départ", "Hall Général tombé", "1er quartier", "2e quartier", "3e quartier", "4e quartier",
            "5e quartier", "Salle zéro"]
    J = P.jalons
    ts = [0.0, J.get("chute_hall")] + [J.get(f"chute_{k}") for k in range(1, 6)] + [J.get("fin")]
    L = [[noms[i], nfr(QI_JALONS[i], 0), hm(ts[i]), nfr(QI_P0[i], 0) if i < len(QI_P0) else "—"]
         for i in range(len(QI_JALONS))]
    t1 = md(["Étape", "QI au jalon", "Atteint (moyen)", "P0 de l'étape suivante"], L)
    vus = {}
    for i, t in enumerate(ts):
        if t is not None:
            vus.setdefault(next((p for p, _, _, s in QI_PALIERS if QI_JALONS[i] > s), "smiley"), t)
    L2 = [[fr, "au-dessus de " + nfr(seuil, 0) if seuil > 0 else "40 et moins", hm(vus.get(pid)),
           f"chasse ×{nfr(QI_EFFETS[pid]['chasse'])}, réussite ×{nfr(QI_EFFETS[pid]['reussite'])}, "
           f"défenses ×{nfr(QI_EFFETS[pid]['defense'])}"] for pid, fr, _, seuil in QI_PALIERS]
    t2 = md(["Palier du visage", "QI", "Atteint (moyen)", "Effets"], L2)
    a, b = QI_JALONS[0], QI_JALONS[1]
    q1 = b + (a - b) * math.exp(-QI_POINTS["lame"] / QI_P0[0])
    return t1, t2, a - q1


def section_offres(T, M):
    par = defaultdict(lambda: [0, 0, 0.0])
    for o in T.offres:
        par[o["type"]][0] += 1
        if o["accepte"]:
            par[o["type"]][1] += 1
            par[o["type"]][2] += o["montant"]
    L = [[OFFRES[k]["fr"], v[0], v[1], cr(v[2])] for k, v in par.items()]
    t1 = md(["Offre (accepte tout)", "Proposées", "Acceptées", "Montant accepté"], L)
    fm, ft = M.jalons.get("fin"), T.jalons.get("fin")
    L2 = [["Offres faites au joueur moyen (refusées)", len(M.offres)],
          ["Points de compromission (accepte tout)", nfr(T.compromission, 1)],
          ["Seuil de compromission", nfr(COMPROMISSION_SEUIL, 0)],
          ["Rangées épargnées en réserve", T.reserve],
          ["Verrous dans la salle zéro", math.ceil(T.reserve / RESERVE["rangees_par_verrou"]) if T.reserve else 0],
          ["Argent venu des offres", cr(T.gains["offres"])],
          ["Hache (accepte tout / moyen)", f"{hm(T.jalons.get('OUT_HCH'))} / {hm(M.jalons.get('OUT_HCH'))}"],
          ["Fin (accepte tout / moyen)", f"{hm(ft)} / {hm(fm)} ({pfr((ft - fm) / fm * 100)} %)" if ft and fm else "—"]]
    t2 = md(["Négociation", "Valeur"], L2)
    return t1, t2


def section_lisibilite(P):
    t100 = next((e["t"] for e in P.echant if e["argent"] >= 100), None)
    t1m = next((e["t"] for e in P.echant if e["argent"] >= 1e6), None)
    pmax = max(CATALOGUE, key=prix_defaut)
    omax = max((o["montant"] for o in P.offres), default=0.0)
    L = [["Plus grosse somme en poche (moyen)", cr(P.argent_max)],
         ["Objet le plus cher", f"{pmax['fr']} : {cr(prix_defaut(pmax))}"],
         ["Plus grosse offre de RITA (moyen)", cr(omax)],
         ["Fin des décimales (100 € en poche)", hm(t100)],
         ["Premier montant en millions (« M »)", hm(t1m)]]
    return md(["Lisibilité", "Valeur"], L)


def parametres_so():
    S = []
    E = "Data/Economy/EconomyConfig.asset"
    S += [(E, "startingMoneyCents", "int", "0", "existant"),
          (E, "startingBagCapacity", "float (kg)", nfr(PARAMS_DEPART["sac_kg"]), "existant"),
          (E, "startingCollectRadius", "float (m)", "0,5 (ramassage à la main)", "existant"),
          (E, "sellMultiplier", "float", "1", "existant"),
          (E, "tripSeconds (Hall, quartier, niveau)", "float[]",
           f"{nfr(HALL['trajet_s'])} / {nfr(QUARTIER_COMMUN['trajet_s'])} / {nfr(NIVEAU['trajet_s'])}", "nouveau"),
          (E, "tubeSeconds, tubeCommission", "float[]",
           " / ".join(f"{nfr(t['s'])} s à {pct(t['commission'])}" for t in TUBES[1:]), "nouveau"),
          (E, "heatPenalty, heatShareDistrict, heatShareLevel", "float",
           f"{nfr(CHALEUR['penalite'])} / {nfr(CHALEUR['part_quartier'])} / {nfr(CHALEUR['part_niveau'])}",
           "nouveau"),
          (E, "hotChipMultiplier (puce, barrette)", "float", f"{nfr(PUCES_CHAUDES['puce'])} / "
                                                             f"{nfr(PUCES_CHAUDES['barrette'])}", "nouveau"),
          (E, "eraIncomePerMinuteCents", "long[13]", ", ".join(f"{k} {int(round(v * 100))}" for k, v in ERE.items()),
           "nouveau, outil d'équilibrage"),
          (E, "emptyBayRemainderRip, emptyBayRemainderEmp", "float",
           f"{nfr(PARAMS_DEPART['arr_reste'])} / {nfr(OUTILS['iem']['reste'])}", "nouveau"),
          (E, "grenadeRefillIncomeMinutes", "float", nfr(OUTILS["iem"]["recharge_min"]), "nouveau")]
    for k, b in BUTIN.items():
        a = f"Data/Loot/Loot_{k}.asset"
        S += [(a, "valueCents", "int", f"{int(round(b['prix'] * 100))} (par {b['unite']}, au Hall Général)",
               "existant"),
              (a, "weight", "float (kg)", nfr(b["kg"], 3), "existant")]
    S += [("Data/Loot/Loot_*.asset", "zoneValueExponentScrap", "float", nfr(FERRAILLE_EXPOSANT), "nouveau")]
    R = "Data/Racks/Rack_Hall.asset"
    S += [(R, "maxHealth", "float", nfr(PV_BAIE), "existant"),
          (R, "stages (porte, lames, cartes, ventilateurs)", "RackStage[]",
           " ; ".join(f"{e['fr']} ×{e['n']} à {nfr(e['pv'])} PV" for e in ELEMENTS), "existant"),
          (R, "iqPerHit (par lame)", "int", str(QI_POINTS["lame"]), "existant"),
          (R, "iqPerStage (par baie éteinte)", "int", str(QI_POINTS["baie"]), "existant"),
          (R, "iqCriticalBonus", "int", f"{QI_POINTS['critique']} × multiplicateur de série", "existant"),
          (R, "rowsToClear, rowsPerSector", "int[3]", f"{HALL['rangees']} / {HALL['taille']}", "nouveau"),
          (R, "sectorHealthMultiplier, sectorValueMultiplier", "float[3]",
           f"{HALL['pv_secteurs']} / {HALL['valeur_secteurs']}", "nouveau"),
          (R, "overheatShare, defenseShare, repairShare", "float",
           f"{HALL['surchauffe']} / {nfr(HALL['defense'])} / {nfr(HALL['reparation'])}", "nouveau"),
          (R, "huntSeconds", "float", nfr(HALL["chasse_s"]), "nouveau"),
          (R, "heartBays, heartBonusBays", "int", f"{HALL['coeur']['baies']} / {HALL['coeur']['prime']}", "nouveau")]
    for i, Rg in enumerate(RANGS):
        a = f"Data/Racks/Rack_Rang{i + 1}.asset"
        S += [(a, "maxHealth", "float", nfr(PV_BAIE * Rg["pv"]), "existant"),
              (a, "valueMultiplier, rowsToClear", "float, int", f"{nfr(Rg['valeur'])} / {Rg['rangees']} par secteur",
               "nouveau"),
              (a, "overheatShare, defenseShare, repairShare, huntSeconds", "float",
               f"{nfr(Rg['surchauffe'])} / {nfr(Rg['defense'])} / {nfr(Rg['reparation'])} / {nfr(Rg['chasse_s'])}",
               "nouveau")]
    S += [("Data/Racks/Rack_Niveau*.asset", "healthMultiplier, valueMultiplier, rowsToClear", "float, int[4]",
           f"{nfr(NIVEAU['pv'])} / {nfr(NIVEAU['valeur'])} / {NIVEAU['rangees']}", "nouveau"),
          ("Data/Racks/Rack_<quartier>.asset", "districtHealth, districtValue, lootMix", "float, dict",
           " ; ".join(f"{q['fr']} {nfr(q['pv'])}/{nfr(q['valeur'])}" for q in QUARTIERS.values()), "nouveau")]
    for o, O in OUTILS.items():
        a = f"Data/Tools/Tool_{O['palier']}_{o}.asset"
        if "degats" in O:
            S.append((a, "damage", "float", nfr(O["degats"]), "existant"))
        if "cadence" in O:
            S.append((a, "swingInterval", "float (s)", nfr(1.0 / O["cadence"], 3), "existant"))
        pid = OUTIL_ID.get(o)
        if pid:
            S.append((a, "priceCents", "int", str(int(round(prix_defaut(PAR_ID[pid]) * 100))), "existant"))
        for k, v in O.items():
            if k in ("fr", "en", "palier", "degats", "cadence"):
                continue
            S.append((a, k, "float", nfr(v, 3) if isinstance(v, float) else str(v), "nouveau"))
    S.append(("Data/Tools/Tool_*.asset", "criticalMultiplier", "float", nfr(CHASSE["critique_butin"]), "existant"))
    S.append(("Data/Upgrades/Upgrade_<id>.asset", "priceCents, kind, value", "int, UpgradeKind, float",
              "voir upgrades.csv (coût × 100)", "existant"))
    S.append(("Data/Upgrades/Upgrade_<id>.asset", "district, eraIndex, eraMinutes, requires", "string, int, float, "
              "UpgradeDefinition[]", "objets de quartier (prix au rang du quartier), vitrine, prérequis",
              "nouveau"))
    S.append(("Data/Upgrades/UpgradeKind", "valeurs à ajouter", "enum",
              "ToolDamage, ToolRate, HuntTime, CritLoot, DistrictWork, DistrictLoot, HeatProtection, Tube, "
              "Badge, Cosmetic", "nouveau"))
    RT = "Data/Rita/Rita.asset"
    S += [(RT, "startingIq", "int", nfr(QI_JALONS[0], 0), "existant"),
          (RT, "iqMilestones", "int[8]", ", ".join(str(x) for x in QI_JALONS), "nouveau"),
          (RT, "iqDecayPoints (P0)", "float[6]", ", ".join(nfr(x, 0) for x in QI_P0), "nouveau"),
          (RT, "iqFloorShare", "float", nfr(QI_PLANCHER), "nouveau"),
          (RT, "faceTierThresholds", "int[4]", ", ".join(str(x[3]) for x in QI_PALIERS[:4]), "nouveau"),
          (RT, "huntOpportunitySeconds, critLootBays, critGaugeBays", "float",
           f"{nfr(CHASSE['occasion_s'])} / {nfr(CHASSE['critique_butin'])} / {nfr(1 + CHASSE['critique_jauge'])}",
           "nouveau"),
          (RT, "streakWindowSeconds, streakTiers", "float, (int, float, float)[]",
           f"{nfr(PARAMS_DEPART['serie_s'])} ; " + ", ".join(f"{s}: ×{nfr(b)} butin, ×{nfr(q)} QI"
                                                            for s, b, q in SERIE), "nouveau"),
          (RT, "firstOfferSeconds, firstOfferCents, offerInterval", "float, int, Vector2",
           f"{nfr(OFFRES['premiere_s'])} / {int(OFFRES['premier_montant'] * 100)} / "
           f"{nfr(OFFRES['intervalle_s'][0])} à {nfr(OFFRES['intervalle_s'][1])}", "nouveau")]
    for k in ("pot", "epargne", "troc", "remise", "credit", "dernier", "cadeau"):
        O = OFFRES[k]
        champs = ", ".join(f"{c} {nfr(v, 2) if isinstance(v, float) else v}" for c, v in O.items()
                           if c not in ("fr", "en"))
        S.append((RT, f"offer_{k}", "OfferDefinition", champs, "nouveau"))
    S += [(RT, "reserve (PV niveaux, chasse, chasse en bas, rangées par verrou)", "float, int",
           f"{nfr(RESERVE['pv_niveau'])} / {nfr(RESERVE['chasse'], 3)} / {nfr(RESERVE['chasse_niveau'])} / "
           f"{RESERVE['rangees_par_verrou']}", "nouveau"),
          (RT, "compromiseThreshold", "float", nfr(COMPROMISSION_SEUIL), "nouveau")]
    PT = "Data/Player/PlayerTuning.asset"
    S += [(PT, "bayStepSeconds (modèle)", "float", nfr(DEPLACEMENT_S, 2), "nouveau, à mesurer en jeu"),
          (PT, "pickupSecondsByHand", "float", nfr(PARAMS_DEPART["aim_t"], 2), "nouveau, à mesurer en jeu")]
    return S


DECISIONS_GDD = [
    "Monnaie : l'euro en français, le dollar en anglais, avec les mêmes nombres ; une option force l'un ou l'autre.",
    "Hall Général : l'aile sud-est, trois blocs de 6 rangées de 18 baies, toutes à éteindre (324 baies), puis le "
    "Guichet (25 baies). La v0.1 joue cette aile sans armoires ni Guichet et finit quand toutes les rangées non "
    "épargnées sont éteintes.",
    "Objets de quartier : trois par quartier chez Marco (15 en tout), en vente dès l'entrée dans le quartier, pour "
    "tenir la règle des 3 min ; la Vitrine de Marco (6 apparences sans effet) dès le 4e quartier, puits d'argent "
    "de la fin et du mode libre.",
    "Pause d'un pot-de-vin ou d'un troc : elle ne court que dans le hall de l'accord ; en sortir la gèle.",
    "Chute de la Mémoire : promesses et dettes oubliées ; les rangées épargnées restent allumées sur la dérivation "
    "de RITA et nourrissent la réserve jusqu'à ce que le joueur les casse, sans trahison.",
    "Baie morte (arrachée, grenade) : elle bloque la pensée tout de suite, mais ne compte pour la jauge qu'une fois "
    "vidée ; elle garde une part de ses PV (45 % après un arrachage, 3 % après une grenade).",
    "Niveaux du dessous : ils s'ouvrent à la chute du quartier, sans badge ; les badges des sous-sols disparaissent.",
    "Clavier : trois améliorations (Touches renforcées I et II, Clavier mécanique). Le Rétroéclairage devient le "
    "Bracelet réactif (chasse) ; le Câble spiralé et le Pavé numérique disparaissent.",
    "La Touche Échap I à VIII devient le Contrat collector I à VIII : Marco paie plus cher le butin des critiques.",
    "Sacs : le Sac de courses de 25 kg au départ, puis quatre sacs (Sac à dos, Sac de chantier, Big bag, Benne à "
    "roulettes) ; le Conteneur à roulettes disparaît.",
    "Gardés tels quels : grenades rechargées au comptoir de Marco seulement ; badge d'un quartier en vente dès "
    "l'entrée dans le quartier précédent ; épargne payée moitié tout de suite, moitié à la fin du secteur si la promesse "
    "tient ; ordre par défaut des quartiers ; seuil de compromission de 25 points.",
    "Robots retournés : après la chute de la Vision, et au plus tôt après le 2e quartier tombé (Marco reçoit les "
    "pointeurs laser avec son conteneur).",
    "Le Pointeur vert devient le Pointeur longue portée : dans la direction artistique B, le vert appartient à RITA "
    "(sa pensée est verte), et un pointeur vert se confondrait avec elle.",
]


def tranche_v01(mode):
    P = jouer("moyen", v01=mode)
    J = P.jalons
    ach = [f"{hm(a['t'])} {PAR_ID[a['id']]['fr']} ({cr(a['cout'])})" for a in P.achats]
    return P, J, ach


def ecrire_csv(P, chemin):
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "nom_fr", "nom_en", "categorie", "palier", "cout", "cout_affiche_fr", "cout_affiche_en",
                    "cout_par_rang", "prerequis", "condition", "effet_fr", "effet_en", "v01", "achat_moyen"])
        for a in CATALOGUE:
            pr = prix_par_rang(a)
            t = P.possede.get(a["id"])
            c = prix_defaut(a)
            w.writerow([a["id"], a["fr"], a["en"], CATEGORIES[a["cat"]], a["palier"], f"{c:.2f}", cr(c), cr_en(c),
                        " / ".join(f"{x:.0f}" for x in pr) if pr else "", " ".join(a["pre"]),
                        texte_condition(a["cond"]), a["effet_fr"], a["effet_en"], "oui" if a["v01"] else "",
                        hm(t) if t is not None else ""])


def rapport(rapide=False):
    parties = {p: jouer(p) for p in PROFILS_ORDRE}
    M, T = parties["moyen"], parties["tout"]
    strategies = {k: jouer("moyen", strategie=k) for k in STRATEGIES}
    ordres_res, graines = None, None
    if not rapide:
        ordres_res = []
        for o in itertools.permutations(ORDRE_DEFAUT):
            P = jouer("moyen", ordre=o)
            ordres_res.append((P.jalons.get("fin") or DUREE_MAX_S, o))
        graines = [jouer("moyen", graine=g) for g in range(1, 31)]
    v01s = {m: tranche_v01(m) for m in ("stricte", "elargie")}
    C = controles(parties, strategies, ordres_res)
    Js = v01s["stricte"][1]
    ar, hs = Js.get("aile_rasee"), Js.get("OUT_HCH")
    C.append(("Tranche v0.1 (stricte)", "Aile sud-est rasée en 30 à 45 min", hm(ar),
              ar is not None and 30 * 60 <= ar <= 45 * 60))
    C.append(("Tranche v0.1 (stricte)", "Hache (3e palier) achetée avant la fin de l'aile", hm(hs),
              hs is not None and ar is not None and hs < ar))
    if graines:
        fins = sorted(P.jalons.get("fin") or DUREE_MAX_S for P in graines)
        C.append(("Moyen, 30 graines", "Fin entre 4 et 6 h pour toutes les graines", f"{hm(fins[0])} à {hm(fins[-1])}",
                  fins[0] >= 240 * 60 and fins[-1] <= 360 * 60))
    q1, q2, q3 = section_qi(M)
    C.append(("RITA", "La première lame coûte environ 2 points de QI (« −2 QI »)", sig2(q3), 1.5 <= q3 <= 2.5))
    o = []
    o.append("# FORCE QUIT : le modèle économique\n")
    o.append("Document produit par `model.py` (`python3 -I model.py --ecrire`). Ne pas le retoucher à la main : "
             "changer les constantes du script, relancer. Les montants sont en euros (le même nombre en dollars en "
             "anglais) ; le jeu les stocke en centimes entiers. Le GDD (`Docs/GDD.md`) fait foi pour le design ; ce "
             "document donne les chiffres. Date de la simulation : 2026-12-02.\n")
    ok = sum(1 for c in C if c[3])
    manque = [c for c in C if not c[3]]
    o.append(f"**Bilan des contrôles : {ok} tenus sur {len(C)}.** " +
             ("Toutes les cibles tiennent." if not manque else
              "Ne tiennent pas : " + " ; ".join(f"{c[0]}, {c[1].lower()} ({c[2]})" for c in manque) +
              ". Le détail est dans la section 3.") + "\n")
    o.append("## 1. Hypothèses\n")
    o.extend(f"- {h}" for h in HYPOTHESES)
    o.append("\n## 2. Jalons simulés\n")
    o.append(section_jalons(parties))
    o.append("\n## 3. Contrôles\n")
    o.append(md(["Profil", "Cible", "Simulé", "Tenu"], [[c[0], c[1], c[2], "oui" if c[3] else "**non**"] for c in C]))
    part, att, creux, cm = vue_parts(M)
    e = ecarts_achats(M)
    o.append("\nLecture des contrôles de rythme :\n")
    o.append(f"- **Achat en vue.** Le joueur moyen a un achat voulu à 3 min de jeu au plus {pct(part)} du temps ; "
             f"l'achat voulu le plus proche est au pire à {nfr(att, 1)} min. Creux (rien d'intéressant à acheter) : "
             f"{nfr(creux, 0)} min en tout, {nfr(cm, 0)} min d'affilée au plus. Les dépassements viennent des badges "
             "et des outils, chers par construction.")
    o.append(f"- **Écart entre deux achats.** Médiane {nfr(quantile(e, 0.5) / 60.0, 1)} min, 90 % sous "
             f"{nfr(quantile(e, 0.9) / 60.0, 1)} min : les achats arrivent par grappes à chaque passage chez Marco "
             "et à chaque nouvelle ère de prix.")
    o.append("\n## 4. Tranche v0.1\n")
    L = []
    for m, (P, J, ach) in v01s.items():
        L.append([m, hm(J.get("OUT_EXT")), hm(J.get("OUT_HCH")), hm(J.get("aile_rasee")), len(P.achats),
                  P.reserve])
    o.append("La tranche joue l'aile sud-est du Hall Général : 3 blocs de 6 rangées de 18 baies, sans armoires ni "
             "Guichet ; elle finit quand toutes les rangées non épargnées sont éteintes. Catalogue « strict » : les "
             f"{sum(1 for a in CATALOGUE if a['v01'])} articles de la v0.1 ; « élargi » : tout ce qui est en vente "
             "au Hall Général dans le jeu complet.\n")
    o.append(md(["Catalogue", "Extincteur", "Hache (3e palier)", "Aile rasée", "Achats",
                 "Rangées épargnées (accepte tout : voir plus bas)"], L))
    o.append("\nAchats de la tranche stricte (moyen) : " + " ; ".join(v01s["stricte"][2]) + ".\n")
    Pt = jouer("tout", v01="stricte")
    o.append(f"Profil « accepte tout » sur la tranche stricte : aile rasée à {hm(Pt.jalons.get('aile_rasee'))}, "
             f"{len([x for x in Pt.offres if x['accepte']])} offres acceptées, {Pt.reserve} rangée(s) épargnée(s), "
             f"{cr(Pt.gains['offres'])} reçus de RITA.\n")
    o.append("## 5. Courbes clés\n")
    o.append("### Revenu par minute (butin, primes et offres), par tranche de 15 min\n")
    o.append(section_revenus(parties))
    o.append("\n### Temps entre deux achats\n")
    t1, t2 = section_ecarts(parties)
    o.append(t1 + "\n\n" + t2)
    o.append("\n### Temps par palier d'outil (arrivée et minutes passées avec cet outil en main)\n")
    o.append(section_paliers(parties))
    o.append("\n### Temps par zone (moyen)\n")
    o.append(section_zones(M))
    o.append("\n## 6. Améliorations et coûts\n")
    o.append("Coût au rang par défaut (ordre Refroidissement, Vision, Mémoire, Énergie, Voix). Pour les objets "
             "débloqués par la chute d'un quartier, le coût dépend du rang de cette chute ; pour les objets de "
             "quartier, du rang où ce quartier est attaqué (rangs 1 à 5). Achat : minute d'achat du joueur moyen.\n")
    o.append(section_catalogue(M))
    o.append("\n## 7. Baies et butin\n")
    o.append(section_butin())
    o.append(f"\nAprès la chute du Refroidissement, {pct(CHALEUR['part_quartier'])} des baies des quartiers et "
             f"{pct(CHALEUR['part_niveau'])} de celles des niveaux sont brûlantes : puces ×{nfr(PUCES_CHAUDES['puce'])}"
             f", barrettes ×{nfr(PUCES_CHAUDES['barrette'])}.\n")
    o.append("## 8. Outils\n")
    o.append(section_outils())
    o.append("\n## 9. Chasse, critiques et série\n")
    c1, c2 = section_chasse(M)
    o.append(c1 + "\n\n" + c2)
    o.append("\n## 10. QI de RITA\n")
    o.append(q1 + "\n\n" + q2)
    a0, b0 = QI_JALONS[0], QI_JALONS[1]
    pts_crit = QI_POINTS["critique"] + QI_POINTS["lame"] * LAMES_PAR_BAIE + QI_POINTS["baie"]
    crit0 = (a0 - b0) * (1 - math.exp(-pts_crit / QI_P0[0]))
    o.append(f"\nLa première lame coûte {sig2(q3)} points de QI (« −2 QI »). Un critique au départ, sans série, fait "
             f"éclater la baie de la pensée ({pts_crit} points : ses lames, la baie éteinte et le critique, regroupés en "
             f"un seul texte) : il en coûte {sig2(crit0)} (« −{nfr(round(crit0), 0)} QI »).\n")
    o.append("## 11. Offres de RITA et compromission\n")
    f1, f2 = section_offres(T, M)
    o.append(f1 + "\n\n" + f2)
    o.append("\n## 12. Pas de stratégie dominante\n")
    ref = strategies["equilibre"].jalons.get("fin")
    L = [[STRATEGIES[k]["fr"], hm(S.jalons.get("fin")) if S.jalons.get("fin") else "pas finie en 10 h",
          f"{pfr((S.jalons.get('fin') - ref) / ref * 100)} %" if S.jalons.get("fin") else "—",
          hm(S.jalons.get("OUT_HCH")), len(S.achats)] for k, S in strategies.items()]
    o.append(md(["Stratégie (profil moyen)", "Fin", "Écart", "Hache", "Achats"], L))
    if ordres_res:
        fins = sorted(ordres_res)
        med = statistics.median(f for f, _ in fins)
        o.append(f"\nLes 120 ordres de quartiers : fin entre {hm(fins[0][0])} et {hm(fins[-1][0])} (médiane "
                 f"{hm(med)}). Le plus rapide : {', '.join(QUARTIERS[d]['fr'] for d in fins[0][1])} ; le plus lent : "
                 f"{', '.join(QUARTIERS[d]['fr'] for d in fins[-1][1])}.")
    if graines:
        fs = sorted(P.jalons.get("fin") or DUREE_MAX_S for P in graines)
        hs_ = sorted(P.jalons.get("OUT_HCH") or DUREE_MAX_S for P in graines)
        o.append(f"\n30 graines (moyen) : fin de {hm(fs[0])} à {hm(fs[-1])} (médiane {hm(statistics.median(fs))}) ; "
                 f"hache de {hm(hs_[0])} à {hm(hs_[-1])}.")
    o.append("\n## 13. Lisibilité des montants\n")
    o.append(section_lisibilite(M))
    o.append("\n## 14. Paramètres des ScriptableObjects\n")
    o.append("Classes du greybox : EconomyConfig, LootDefinition, RackDefinition, ToolDefinition, "
             "UpgradeDefinition, RitaDefinition, PlayerTuning. « existant » : le champ existe déjà ; « nouveau » : "
             "champ à ajouter. Montants en centimes dans le jeu.\n")
    o.append(md(["Asset", "Champ", "Type", "Valeur", "Statut"], [list(x) for x in parametres_so()]))
    o.append("\n## 15. Décisions du GDD reprises dans le modèle\n")
    o.append("Les questions ouvertes de la version précédente sont tranchées dans le GDD (section Arbitrages). "
             "Le modèle applique :\n")
    o.extend(f"{i + 1}. {q}" for i, q in enumerate(DECISIONS_GDD))
    return "\n".join(o) + "\n", C, parties


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapide", action="store_true")
    ap.add_argument("--ecrire", action="store_true")
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--calibrer", action="store_true")
    ap.add_argument("--journal", default=None)
    ap.add_argument("--strategie", default="equilibre")
    args = ap.parse_args()
    if args.calibrer:
        calibrer()
        return 0
    if args.journal:
        P = jouer(args.journal, strategie=args.strategie)
        print(journal(P))
        return 0
    texte, C, parties = rapport(rapide=args.rapide)
    if args.ecrire:
        with open(os.path.join(ICI, "ECONOMIE.md"), "w", encoding="utf-8") as f:
            f.write(texte)
        ecrire_csv(parties["moyen"], os.path.join(ICI, "upgrades.csv"))
    if args.verifier:
        for c in C:
            print(("OK      " if c[3] else "MANQUE  ") + f"{c[0]} : {c[1]} -> {c[2]}")
        return 0 if all(c[3] for c in C) else 1
    print(texte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
