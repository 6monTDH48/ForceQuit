#!/usr/bin/env python3
"""FORCE QUIT : modèle économique chiffré.

Simule un joueur par pas de DT secondes, de la sortie du monte-charge jusqu'à
la fin principale : le Hall Général, les cinq quartiers dans l'ordre choisi,
un niveau du dessous après chacun des quatre premiers, puis la salle zéro.

Usage :
    python3 -I model.py                 rapport complet en Markdown
    python3 -I model.py --rapide        sans les 2 x 120 ordres de quartiers
    python3 -I model.py --csv FICHIER   écrit aussi le catalogue des améliorations
    python3 -I model.py --verifier      contrôle les cibles (code de sortie 1 si une cible manque)
    python3 -I model.py --calibrer      propose la taille des jauges qui tient les durées visées

Monnaie du modèle : le crédit (cr). Le GDD choisit la monnaie affichée.
Toutes les constantes en tête de fichier sont les valeurs à recopier dans les
ScriptableObjects (liste complète en fin de rapport). Bibliothèque standard seule.
"""
import argparse
import csv
import itertools
import math

DT = 2.0
BAIES_PAR_RANGEE = 18

# ============================================================ butin
# Prix de base au Hall Général. Ferraille au kilo, composants à la pièce.
BUTIN = {
    "verre": {"fr": "Verre", "en": "Glass", "unite": "kg", "prix": 0.05, "kg": 1.0},
    "cuivre": {"fr": "Cuivre", "en": "Copper", "unite": "kg", "prix": 0.70, "kg": 1.0},
    "puce": {"fr": "Puce", "en": "Chip", "unite": "pièce", "prix": 0.03, "kg": 0.005},
    "barrette": {"fr": "Barrette de mémoire", "en": "Memory stick", "unite": "pièce", "prix": 0.15, "kg": 0.02},
    "gpu": {"fr": "Carte graphique", "en": "Graphics card", "unite": "pièce", "prix": 5.00, "kg": 0.8},
    "antique": {"fr": "Antiquité (tour beige, modem, écran cathodique)",
                "en": "Antique (beige tower, modem, CRT)", "unite": "pièce", "prix": 1.50, "kg": 3.0},
}
FERRAILLE = ("verre", "cuivre")
COMPOSANTS = ("puce", "barrette", "gpu", "antique")
PUCES_CHAUDES = {"puce": 1.8, "barrette": 1.3}   # prix une fois le Refroidissement tombé

# ============================================================ la baie
# Une baie standard du Hall Général. PV en coups de clavier de départ (1 PV par coup).
# Une carte n'a pas de PV : elle claque quand sa lame tombe.
ELEMENTS = {
    "porte": {"fr": "Porte vitrée", "en": "Glass door", "n": 1, "pv": 1.5, "butin": {"verre": 1.5}},
    "lame": {"fr": "Lame", "en": "Blade", "n": 6, "pv": 1.0, "butin": {"cuivre": 0.12, "barrette": 1 / 3}},
    "carte": {"fr": "Carte", "en": "Card", "n": 6, "pv": 0.0, "butin": {"puce": 2.0, "gpu": 0.006}},
    "ventilateur": {"fr": "Ventilateurs", "en": "Fans", "n": 2, "pv": 0.5, "butin": {"cuivre": 0.05}},
}
PV_BAIE = sum(e["n"] * e["pv"] for e in ELEMENTS.values())
COMPO_BAIE = {k: 0.0 for k in BUTIN}
for _e in ELEMENTS.values():
    for _k, _q in _e["butin"].items():
        COMPO_BAIE[_k] += _e["n"] * _q
VALEUR_BAIE_HALL = sum(COMPO_BAIE[k] * BUTIN[k]["prix"] for k in BUTIN)

PROF_PV = 0.60       # +60 % de PV du premier au dernier secteur d'une zone (la profondeur)
PROF_BUTIN = 0.40    # +40 % de butin du premier au dernier secteur

# ============================================================ les zones
# rangees : rangées à éteindre par secteur (la jauge de l'armoire de brassage), 18 baies par rangée.
# Le 1er secteur du Hall est fixé à la main (il règle l'arrivée de l'extincteur) ; --calibrer ajuste les autres.
# parades_s : secondes perdues par baie à cause des défenses ; chaud : part des baies en surchauffe.
# coeur : PV et prime du cœur, en baies du dernier secteur.
HALL = {"id": "hall", "type": "hall", "fr": "Hall Général", "en": "Main Hall", "rang": 0,
        "pv": 1.0, "valeur": 1.0, "compo": {}, "trajet_s": 40.0, "chasse_s": 14.0,
        "rangees": [5, 6, 6], "parades_s": [0.0, 0.3, 0.5], "chaud": [0.0, 0.12, 0.15],
        "verrou": [None, "OUT_EXT", None], "coeur": {"fr": "le Guichet", "pv_baies": 20, "prime_baies": 30}}

# Quartiers : la difficulté et la valeur suivent le rang d'attaque (1er à 5e), pas le nom.
RANGS = [
    {"pv": 4.0, "valeur": 5.0, "trajet_s": 55.0, "chasse_s": 16.0, "parades_s": 0.6, "chaud": 0.15,
     "rangees": [6, 6, 6, 6], "coeur": {"pv_baies": 30, "prime_baies": 40}},
    {"pv": 11.0, "valeur": 13.0, "trajet_s": 55.0, "chasse_s": 18.0, "parades_s": 0.7, "chaud": 0.17,
     "rangees": [20, 20, 20, 20], "coeur": {"pv_baies": 30, "prime_baies": 40}},
    {"pv": 30.0, "valeur": 33.0, "trajet_s": 60.0, "chasse_s": 20.0, "parades_s": 0.8, "chaud": 0.19,
     "rangees": [37, 37, 37, 37], "coeur": {"pv_baies": 30, "prime_baies": 40}},
    {"pv": 80.0, "valeur": 85.0, "trajet_s": 60.0, "chasse_s": 22.0, "parades_s": 0.9, "chaud": 0.21,
     "rangees": [67, 67, 67, 67], "coeur": {"pv_baies": 30, "prime_baies": 40}},
    {"pv": 210.0, "valeur": 220.0, "trajet_s": 65.0, "chasse_s": 24.0, "parades_s": 1.0, "chaud": 0.23,
     "rangees": [75, 75, 75, 75], "coeur": {"pv_baies": 30, "prime_baies": 40}},
]

# Identité de chaque quartier : composition du butin (multiplicateurs), PV et valeur relatives.
QUARTIERS = {
    "vision": {"fr": "Vision", "en": "Vision", "couleur": "vert", "pv": 1.15, "valeur": 1.15,
               "compo": {"gpu": 8.0, "verre": 1.5, "puce": 1.2}},
    "memoire": {"fr": "Mémoire", "en": "Memory", "couleur": "ambre", "pv": 0.95, "valeur": 1.00,
                "compo": {"barrette": 3.0, "cuivre": 1.2}},
    "refroidissement": {"fr": "Refroidissement", "en": "Cooling", "couleur": "bleu givré", "pv": 0.90,
                        "valeur": 0.95, "compo": {"cuivre": 3.0, "verre": 0.5}},
    "energie": {"fr": "Énergie", "en": "Power", "couleur": "violet", "pv": 1.10, "valeur": 1.05,
                "compo": {"cuivre": 2.5, "puce": 0.8}},
    "voix": {"fr": "Voix", "en": "Voice", "couleur": "rouge", "pv": 1.00, "valeur": 1.00,
             "compo": {"cuivre": 2.0, "puce": 1.5}},
}
ORDRE_DEFAUT = ["voix", "vision", "memoire", "refroidissement", "energie"]

# Ce que change la chute de chaque quartier, pour toute la suite de la partie.
CHUTE = {
    "vision": {"chasse": 0.85, "fin_reparation": True, "debloque": "OUT_ROB",
               "fr": "robots aveugles : le palier 5 (robots retournés) s'achète ; plus de réparations ; "
                     "elle ne voit plus le joueur (chasse x0,85)"},
    "memoire": {"chasse": 0.90, "fin_reparation": True, "efface_reserve": True, "argent_offres": 0.5,
                "serie_garde": True,
                "fr": "elle oublie ses promesses (la réserve des rangées épargnées retombe à 0) et ses dettes "
                      "(offres d'argent payées à moitié) ; plus de réparations ; un raté ne fait que diviser "
                      "la série par deux ; chasse x0,9"},
    "refroidissement": {"chaleur": True, "chaud": 0.15,
                        "fr": "la chaleur monte partout (chaleur 1 dans les quartiers, 2 dans les niveaux du "
                              "dessous et le 5e quartier, rendement x0,7 par cran non protégé) ; +15 % de baies en "
                              "surchauffe ; puces x1,8 et barrettes x1,3 (puces chaudes)"},
    "energie": {"chasse": 0.80, "parades": 0.60, "noir": 0.20,
                "fr": "les halls encore debout plongent dans le noir : une rangée sur cinq est déjà morte "
                      "(35 % de ses PV) ; la lueur de la pensée se voit de loin (chasse x0,8) ; parades x0,6"},
    "voix": {"parades": 0.50, "pv": 0.90, "fin_reparation": True,
             "fr": "plus que des sous-titres puis des bips : parades x0,5 ; lignes coupées (PV des baies x0,9) ; "
                   "plus de réparations"},
}
CHALEUR_RENDEMENT = 0.70
NOIR_RESTE = 0.35

# Niveaux du dessous : petits (5 à 8 min), vieilles machines, antiquités bien payées.
NIVEAUX = [
    {"id": "n1", "fr": "-1 Le Plateau", "en": "-1 The Floor", "pv": 7.0, "valeur": 24.0,
     "rangees": [6], "trajet_s": 65.0, "chasse_s": 18.0, "parades_s": [0.3], "chaud": [0.05]},
    {"id": "n2", "fr": "-2 La Salle des tours", "en": "-2 The Tower Room", "pv": 18.0, "valeur": 63.0,
     "rangees": [16], "trajet_s": 70.0, "chasse_s": 18.0, "parades_s": [0.3], "chaud": [0.05]},
    {"id": "n3", "fr": "-3 L'Atelier", "en": "-3 The Workshop", "pv": 48.0, "valeur": 165.0,
     "rangees": [35], "trajet_s": 75.0, "chasse_s": 18.0, "parades_s": [0.3], "chaud": [0.05]},
    {"id": "n4", "fr": "-4 Les Archives", "en": "-4 The Archives", "pv": 125.0, "valeur": 420.0,
     "rangees": [25], "trajet_s": 80.0, "chasse_s": 18.0, "parades_s": [0.3], "chaud": [0.05]},
]
COMPO_NIVEAU = {"verre": 0.5, "cuivre": 0.6, "puce": 4.0, "barrette": 0.6, "gpu": 0.0, "antique": 0.8}

SCENES = {"secteur_s": 20.0, "coeur_mise_en_scene_s": 30.0, "chute_s": 60.0, "niveau_s": 30.0,
          "voyage_s": 30.0}
SALLE_ZERO = {"descente_s": 45.0, "verrou_s": 45.0, "finale_s": 240.0}

# ============================================================ outils
# degats : PV par coup ; cadence : coups par seconde.
OUTILS = {
    "clavier": {"palier": 1, "fr": "Clavier de bureau", "en": "Office Keyboard", "degats": 1.0, "cadence": 3.0},
    "extincteur": {"palier": 2, "fr": "Extincteur", "en": "Fire Extinguisher", "degats": 10.0, "cadence": 1.5,
                   "givre_s": 2.0},
    "hache": {"palier": 3, "fr": "Hache d'incendie", "en": "Fire Axe", "degats": 26.0, "cadence": 1.2,
              "arrachage_s": 6.0, "arrachage_reste": 0.30, "piege_chasse": 0.70, "piege_reussite": 0.08,
              "reparation": 0.08},
    "masse": {"palier": 4, "fr": "Masse", "en": "Sledgehammer", "degats": 150.0, "levee_s": 0.8, "frappe_s": 0.4,
              "onde_voisines": 2, "onde_part": 0.35, "onde_efficacite": 0.5},
    "robots": {"palier": 5, "fr": "Robots retournés", "en": "Turned Robots", "nombre": 2, "baie_s": 220.0,
               "cible_s": 3.0},
    "iem": {"palier": 6, "fr": "Grenades IEM", "en": "EMP Grenades", "stock": 2, "rangees": 2, "reste": 0.35,
            "lancer_s": 3.0},
}
HITTERS = ("clavier", "extincteur", "hache", "masse")

# Effets des améliorations (par niveau)
EFFETS = {
    "CLV_TCH": [1.0, 1.5, 2.0, 2.5],      # dégâts du clavier
    "CLV_MEC": 0.20,                      # cadence du clavier, +20 % par niveau
    "CLV_CAB": 0.85,                      # déplacement entre deux baies, clavier en main
    "EXT_BOU": 1.20,                      # dégâts de l'extincteur, par niveau
    "EXT_GIV": 0.50,                      # temps de givrage (Givre profond : 1 s au lieu de 2)
    "EXT_LAN": 0.80, "EXT_NEI": 0.50,     # temps de givrage
    "HCH_FIL": 1.30,                      # dégâts de la hache, par niveau
    "HCH_MAN": 0.93,                      # chasse, par niveau
    "HCH_ARR": 0.80, "HCH_ARR_GESTE": 0.60, "HCH_PRI": 0.60,
    "MAS_TET": 1.25,                      # dégâts de la masse, par niveau
    "MAS_LOU": (2, 0.05),                 # +2 voisines et +5 points de part d'onde par niveau
    "MAS_FIB": [0.80, 0.65, 0.55, 0.45],  # levée de la masse (s)
    "MAS_TRA": 1.5, "MAS_SEI": 0.75,
    "ROB_EQU": [2, 4, 8, 12],
    "ROB_PIN": 1.50, "ROB_POI": 0.60, "ROB_GAR": 0.80,
    "IEM_STO": [2, 3, 5], "IEM_VAG": [2, 4, 7, 12], "IEM_RIC": 1.5, "IEM_FAB": [0, 120.0, 75.0],
    "GNT": 1.10,                          # dégâts de tous les outils, par niveau
    "REV_TRI": 1.30, "REV_FIC": 1.10,     # prix de la ferraille ; prix des composants, par niveau
    "CHS_RET": 0.90, "CHS_CAS": 0.90, "CHS_LAM": [1.0, 0.94, 0.85], "CHS_ECH": 0.20,
    "SEM": 0.90,
    "TUB": [1.0, 0.50, 0.25, 0.0],        # durée des allers-retours au revendeur
}
SACS_KG = [50, 120, 300, 700, 1600, 3500, 8000]
RAMASSAGE = {"main": (2.0, 0.85), "aimant": [(1.0, 0.93), (0.5, 0.97), (0.15, 1.0)], "robots": (0.0, 1.0)}
RAYON_AIMANT_M = [1.0, 3.0, 6.0]
DEPLACEMENT_S = 1.5        # passer à la baie suivante et viser
SAUT_CHAUD_S = 0.6         # contourner une baie en surchauffe sans extincteur
BORNE_S = 5.0              # achat à la borne d'un hall (envoi automatique)

# ============================================================ chasse, critiques, série
CHASSE = {"intervalle_s": 30.0, "fuite": 0.50, "crit_butin": 3.5, "crit_jauge": 3.0,
          "serie_pas": 0.10, "serie_max": 10, "iem": 0.5, "min_s": 4.0}

# ============================================================ QI de RITA
QI_JALONS = [14000, 9000, 5000, 1800, 600, 180, 40, 3]   # départ, Hall, 1 à 5 quartiers, salle zéro
# Règle du design : QI = jalon suivant + écart x e^(-points / P0), sans descendre sous le dernier dixième de
# l'écart tant que le cœur tient. Points : 1 par lame sortie, 2 par baie éteinte ou morte, 10 par critique
# (x la série), 150 par secteur éteint. P0 est réglé par étape (--calibrer) pour que le travail attendu
# avant le cœur consomme 70 % de l'écart.
QI_POINTS = {"lame": 1, "baie": 2, "critique": 10, "secteur": 150}
QI_PART_TRAVAIL = 0.90                                   # le dernier dixième de l'écart tombe avec le cœur
QI_PART_ATTENDUE = 0.70                                  # part de l'écart consommée au moment du cœur
QI_P0 = [2200, 3000, 8000, 14000, 30000, 33000]       # Hall, Q1, -1 et Q2, -2 et Q3, -3 et Q4, -4 et Q5
PALIERS_QI = [  # (id, fr, en, seuil : palier si QI > seuil)
    ("hd", "Haute définition", "High definition", 5000),
    ("poly", "Polygones", "Polygons", 1800),
    ("pixels", "Pixels", "Pixels", 600),
    ("ascii", "ASCII", "ASCII", 40),
    ("smiley", "Smiley", "Smiley", -1),
]
QI_CHASSE = {"hd": 1.0, "poly": 0.95, "pixels": 0.90, "ascii": 0.85, "smiley": 0.80}
QI_PARADES = {"hd": 1.0, "poly": 0.85, "pixels": 0.70, "ascii": 0.55, "smiley": 0.40}

# ============================================================ offres de RITA
OFFRES = {
    "premiere_t": 45.0, "premier_montant": 5.0,     # « Je vous paie 5 € pour arrêter »
    "intervalle_s": 150.0,                          # temps de jeu actif entre deux offres
    "cycle": ("pot", "epargne", "pot", "troc"),
    "pot_pause_s": 20.0, "pot_tentation": 2.5,      # montant = revenu des 5 dernières min x pause x tentation
    "epargne_tentation": 1.0,                       # montant = valeur de la rangée épargnée x tentation
    "troc_pause_s": 90.0, "troc_outil_pause_s": 120.0,
    "troc_minutes": 3.0,                            # objet offert : le plus près de 3 min de gains, 1,5 min au moins
    "points": {"pot": 1, "epargne": 2, "troc": 1},
    "reserve_pv": 0.05, "reserve_chasse": 0.03,     # par rangée en réserve, dans les niveaux du dessous
    "reserve_qi": 10, "rangees_par_verrou": 4,      # plancher de QI et verrous de la salle zéro
}

# ============================================================ profils de joueur
PROFILS = {
    "moyen": {"fr": "Moyen", "precision": 0.85, "deplacement": 1.00, "chasse": 1.00, "reussite": 0.80,
              "distraction": 0.08, "pots": 0.0, "epargne_min": 3.0},
    "rapide": {"fr": "Rapide", "precision": 0.92, "deplacement": 0.90, "chasse": 0.80, "reussite": 0.88,
               "distraction": 0.05, "pots": 0.0, "epargne_min": 4.0},
    "lent": {"fr": "Lent", "precision": 0.78, "deplacement": 1.15, "chasse": 1.30, "reussite": 0.70,
             "distraction": 0.12, "pots": 0.0, "epargne_min": 2.0},
    "corrompu": {"fr": "Accepte tout", "precision": 0.85, "deplacement": 1.00, "chasse": 1.00, "reussite": 0.80,
                 "distraction": 0.08, "pots": 1.0, "epargne_min": 3.0},
}

# ============================================================ catalogue des améliorations
ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
RANGS_FR = ["1er", "2e", "3e", "4e", "5e"]
RANGS_EN = ["1st", "2nd", "3rd", "4th", "5th"]


def nice(x):
    """Prix de boutique lisibles : 0,50 près sous 10, entier sous 100, deux chiffres significatifs ensuite."""
    if x < 10:
        return max(0.5, round(x * 2) / 2)
    if x < 100:
        return float(round(x))
    e = 10 ** (int(math.floor(math.log10(x))) - 1)
    return float(round(x / e) * e)


def couts(base, croissance, n):
    return [nice(base * croissance ** k) for k in range(n)]


def _v(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def _e(x, n=2):
    return f"{x:.{n}f}"


def _construire_catalogue():
    L = []

    def add(i, piste, niv, fr, en, cat, palier, pre, cout, tfr, ten, indexe=False):
        L.append({"id": i, "piste": piste, "niveau": niv, "fr": fr, "en": en, "cat": cat, "palier": palier,
                  "pre": list(pre), "cout": float(cout), "indexe": indexe, "txt": tfr, "txt_en": ten})

    def piste(pid, noms, cat, palier, pre0, cs, txt, indexe=False):
        for k in range(1, len(cs) + 1):
            pre = list(pre0) + ([f"{pid}_{k - 1}"] if k > 1 else [])
            tfr, ten = txt(k)
            add(f"{pid}_{k}", pid, k, noms[k - 1][0], noms[k - 1][1], cat, palier, pre, cs[k - 1], tfr, ten, indexe)

    def rom(fr, en, n):
        return [(f"{fr} {ROM[k]}", f"{en} {ROM[k]}") for k in range(n)]

    add("FIN_CALC", "FIN_CALC", 1, "Calculatrice solaire", "Solar Calculator", "divers", 0, [], 1.0,
        "« Une calculatrice, ça peut toujours servir. » Aucun effet en jeu ; rend possible la fin « La garder »",
        "\"A calculator always comes in handy.\" No gameplay effect; makes the \"Keep Her\" ending possible")
    # ---- palier 1 : clavier
    piste("CLV_TCH", rom("Touches renforcées", "Reinforced Keycaps", 3), "clavier", 1, [], [6, 16, 30],
          lambda k: (["Clavier : 1,5 PV par coup (au lieu de 1) ; la porte vitrée cède en un coup",
                      "Clavier : 2 PV par coup ; deux lames sortent par coup",
                      "Clavier : 2,5 PV par coup"][k - 1],
                     ["Keyboard: 1.5 HP per hit (instead of 1); the glass door gives in one hit",
                      "Keyboard: 2 HP per hit; two blades pop out per hit",
                      "Keyboard: 2.5 HP per hit"][k - 1]))
    piste("CLV_MEC", rom("Clavier mécanique", "Mechanical Keyboard", 2), "clavier", 1, [], [10, 24],
          lambda k: (f"Clavier : {_v(3 * (1 + 0.2 * k), 1)} coups/s (au lieu de {_v(3 * (1 + 0.2 * (k - 1)), 1)})",
                     f"Keyboard: {_e(3 * (1 + 0.2 * k), 1)} hits/s (instead of {_e(3 * (1 + 0.2 * (k - 1)), 1)})"))
    add("CLV_CAB_1", "CLV_CAB", 1, "Câble spiralé", "Coiled Cable", "clavier", 1, [], 14,
        "Clavier : 0,5 m d'allonge, le clavier fouette au bout de son câble ; passer d'une baie à l'autre "
        "15 % plus vite", "Keyboard: 0.5 m extra reach, it whips at the end of its cable; moving between bays "
        "15% faster")
    # ---- chasse (tous outils)
    add("CHS_RET_1", "CHS_RET", 1, "Rétroéclairage réactif", "Reactive Backlight", "chasse", 0, [], 30,
        "Les touches s'allument quand la pensée est à moins de 5 m : chasse x0,9",
        "Keys light up when the thought is within 5 m: hunt x0.9")
    add("CHS_PAV_1", "CHS_PAV", 1, "Pavé numérique", "Numeric Keypad", "chasse", 0, [], 75,
        "La série tient 10 s de plus : un raté ne fait plus que la diviser par deux",
        "The streak holds 10 s longer: a miss only halves it")
    piste("CHS_ECH", rom("Touche Échap", "Escape Key", 3), "chasse", 0, [], [0, 0, 0],
          lambda k: (f"Butin des critiques +{20 * k} % (x{_v(1 + 0.2 * k)})",
                     f"Critical hit loot +{20 * k}% (x{_e(1 + 0.2 * k)})"))
    add("CHS_CAS_1", "CHS_CAS", 1, "Casque antibruit", "Noise-Cancelling Headset", "chasse", 0, [], 12,
        f"Le chuchotement de la pensée est plus fort et mieux placé : chasse x{_v(EFFETS['CHS_CAS'])}",
        f"The thought's whisper is louder and easier to place: hunt x{_e(EFFETS['CHS_CAS'])}")
    piste("CHS_LAM", [("Lampe puissante", "Bright Headlamp"), ("Lampe UV", "UV Headlamp")], "chasse", 0, [],
          [150, 5000],
          lambda k: (["Lampe frontale puissante : chasse x0,94",
                      "La lampe UV allonge de 3 s la traînée de la pensée : chasse x0,85 au total"][k - 1],
                     ["Bright headlamp: hunt x0.94",
                      "The UV lamp makes the thought's trail last 3 s longer: hunt x0.85 in total"][k - 1]))
    # ---- palier 2 : extincteur
    add("OUT_EXT", "OUT", 2, "Extincteur", "Fire Extinguisher", "outil", 2, ["hall:0:0.42"], 60,
        f"Palier 2. Coups de bouteille de {OUTILS['extincteur']['degats']:.0f} PV, 1,5 coup/s. Clic droit : 2 s "
        "de jet givrent une baie en surchauffe, qui éclate au coup suivant avec tout son butin. Ouvre la "
        "barricade du 2e secteur",
        f"Tier 2. {OUTILS['extincteur']['degats']:.0f} HP bottle hits, 1.5 hits/s. Right click: a 2 s jet freezes "
        "an overheated bay, which shatters on the next hit with all its loot. Opens the 2nd sector barricade")
    piste("EXT_BOU", [("Bouteille de 6 kg", "6 kg Cylinder"), ("Bouteille de 9 kg", "9 kg Cylinder")],
          "extincteur", 2, ["OUT_EXT"], [0, 0],
          lambda k: (f"Jet plus long, bouteille plus lourde : {_v(OUTILS['extincteur']['degats'] * EFFETS['EXT_BOU'] ** k, 1)}"
                     f" PV par coup (x{_v(EFFETS['EXT_BOU'] ** k)})",
                     f"Longer jet, heavier cylinder: {_e(OUTILS['extincteur']['degats'] * EFFETS['EXT_BOU'] ** k, 1)} HP "
                     f"per hit (x{_e(EFFETS['EXT_BOU'] ** k)})"))
    add("EXT_GIV_1", "EXT_GIV", 1, "Givre profond", "Deep Frost", "extincteur", 2, ["OUT_EXT"], 25,
        "On gèle une baie en surchauffe en 1 s au lieu de 2", "Freeze an overheated bay in 1 s instead of 2")
    add("EXT_LAN_1", "EXT_LAN", 1, "Lance longue", "Long Nozzle", "extincteur", 2, ["OUT_EXT"], 45,
        "Portée du jet de 4 à 7 m : on givre sans s'approcher, givrage x0,8",
        "Jet range from 4 to 7 m: freeze without walking up, freezing x0.8")
    add("EXT_NEI_1", "EXT_NEI", 1, "Neige carbonique", "Dry Ice Snow", "extincteur", 2, ["OUT_EXT"], 160,
        "Le jet givre aussi les deux baies voisines : givrage x0,5 par baie",
        "The jet also frosts both neighbouring bays: freezing x0.5 per bay")
    # ---- palier 3 : hache
    add("OUT_HCH", "OUT", 3, "Hache d'incendie", "Fire Axe", "outil", 3, ["OUT_EXT", "hall:1:1"], 230,
        f"Palier 3. {OUTILS['hache']['degats']:.0f} PV par coup, 1,2 coup/s. Trancher les boîtes de jonction enferme la pensée (chasse x0,6, "
        "réussite +8 points). Tirer un faisceau tranché arrache les connecteurs d'une rangée : ses 18 baies "
        "meurent et ne gardent que 30 % de leurs PV (6 s le geste). Les robots réparateurs entrent en scène "
        "(8 % de casse défaite). Ouvre les quartiers",
        f"Tier 3. {OUTILS['hache']['degats']:.0f} HP per hit, 1.2 hits/s. Cutting junction boxes traps the thought (hunt x0.6, success +8 "
        "points). Pulling a cut harness rips out a whole row's connectors: its 18 bays die with 30% of their HP "
        "(6 s gesture). Repair robots enter the scene (8% of damage undone). Opens the districts")
    piste("HCH_FIL", rom("Fil tranchant", "Sharp Edge", 4), "hache", 3, ["OUT_HCH"], couts(70, 3.2, 4),
          lambda k: (f"Hache : {_v(OUTILS['hache']['degats'] * EFFETS['HCH_FIL'] ** k, 0)} PV par coup "
                     f"(x{_v(EFFETS['HCH_FIL'] ** k)})",
                     f"Axe: {_e(OUTILS['hache']['degats'] * EFFETS['HCH_FIL'] ** k, 0)} HP per hit "
                     f"(x{_e(EFFETS['HCH_FIL'] ** k)})"))
    piste("HCH_MAN", rom("Manche long", "Long Handle", 3), "hache", 3, ["OUT_HCH"], couts(90, 7.0, 3),
          lambda k: (f"On atteint les passerelles de câbles : chasse x{_v(EFFETS['HCH_MAN'] ** k)}",
                     f"You reach the cable walkways: hunt x{_e(EFFETS['HCH_MAN'] ** k)}"))
    piste("HCH_ARR", rom("Arrache-tout", "Rip-All", 3), "hache", 3, ["OUT_HCH"], couts(150, 5.5, 3),
          lambda k: (("Tirer arrache aussi la rangée d'en face (geste par rangée x0,6) ; " if k == 1 else "")
                     + f"les baies arrachées gardent {30 * 0.8 ** k:.0f} % de leurs PV",
                     ("Pulling also rips the facing row (gesture per row x0.6); " if k == 1 else "")
                     + f"ripped bays keep {30 * 0.8 ** k:.0f}% of their HP"))
    add("HCH_PRI_1", "HCH_PRI", 1, "Prise ferme", "Firm Grip", "hache", 3, ["OUT_HCH"], 450,
        "Il suffit de reculer moins loin pour arracher : geste x0,6",
        "You need to step back less to rip: gesture x0.6")
    # ---- palier 4 : masse
    add("OUT_MAS", "OUT", 4, "Masse", "Sledgehammer", "outil", 4, ["OUT_HCH", "tombes:1"], 2500,
        f"Palier 4 (après le 1er quartier). Maintenir pour lever (0,8 s), relâcher au sommet : "
        f"{OUTILS['masse']['degats']:.0f} PV, un coup toutes les 1,2 s. L'onde de choc porte 35 % des dégâts "
        "aux 2 baies voisines",
        f"Tier 4 (after the 1st district). Hold to raise (0.8 s), release at the top: "
        f"{OUTILS['masse']['degats']:.0f} HP, one swing every 1.2 s. The shockwave deals 35% of the damage to "
        "the 2 neighbouring bays")
    piste("MAS_TET", rom("Tête trempée", "Tempered Head", 10), "masse", 4, ["OUT_MAS"], couts(900, 2.1, 10),
          lambda k: (f"Masse : {_v(OUTILS['masse']['degats'] * EFFETS['MAS_TET'] ** k, 0)} PV par coup "
                     f"(x{_v(EFFETS['MAS_TET'] ** k)})",
                     f"Sledgehammer: {_e(OUTILS['masse']['degats'] * EFFETS['MAS_TET'] ** k, 0)} HP per swing "
                     f"(x{_e(EFFETS['MAS_TET'] ** k)})"))
    piste("MAS_LOU", rom("Tête lourde", "Heavy Head", 3), "masse", 4, ["OUT_MAS"], couts(3000, 5.0, 3),
          lambda k: (f"Onde : {2 + 2 * k} baies voisines, {35 + 5 * k} % des dégâts",
                     f"Shockwave: {2 + 2 * k} neighbouring bays, {35 + 5 * k}% of the damage"))
    piste("MAS_FIB", rom("Manche en fibre", "Fiber Handle", 3), "masse", 4, ["OUT_MAS"], couts(2000, 5.0, 3),
          lambda k: (f"Levée en {_v(EFFETS['MAS_FIB'][k])} s (au lieu de {_v(EFFETS['MAS_FIB'][k - 1])})",
                     f"Raise in {_e(EFFETS['MAS_FIB'][k])} s (instead of {_e(EFFETS['MAS_FIB'][k - 1])})"))
    add("MAS_TRA_1", "MAS_TRA", 1, "Onde traversante", "Crossing Wave", "masse", 4, ["OUT_MAS"], 25000,
        "L'onde traverse l'allée et touche la rangée d'en face : voisines x1,5",
        "The wave crosses the aisle and hits the facing row: neighbours x1.5")
    add("MAS_SEI_1", "MAS_SEI", 1, "Séisme", "Earthquake", "masse", 4, ["OUT_MAS"], 40000,
        "Un coup parfait arrête les ventilateurs et renverse les robots à moins de 8 m : parades x0,75",
        "A perfect swing stops fans and knocks over robots within 8 m: defenses x0.75")
    # ---- palier 5 : robots retournés (prix indexés sur le rang de chute de la Vision)
    add("OUT_ROB", "OUT", 5, "Robots retournés", "Turned Robots", "outil", 5, ["chute:vision"], 9000,
        "Palier 5 (Vision tombée). Un coup sur la puce de loyauté d'un robot aveugle le retourne : 2 robots "
        "qui cassent seuls les baies désignées au pointeur laser : chacun éteint une baie en 220 s (un robot a "
        "la force des baies de son hall)",
        "Tier 5 (Vision down). A hit on a blind robot's loyalty chip turns it: 2 robots that break the bays "
        "you point at with the laser on their own: each one shuts down a bay in 220 s (a robot is as strong as "
        "its hall's bays)", indexe=True)
    piste("ROB_EQU", rom("Équipe", "Crew", 3), "robots", 5, ["OUT_ROB"], couts(6000, 3.0, 3),
          lambda k: (f"Robots : {EFFETS['ROB_EQU'][k]} dans l'équipe (au lieu de {EFFETS['ROB_EQU'][k - 1]})",
                     f"Robots: {EFFETS['ROB_EQU'][k]} in the crew (instead of {EFFETS['ROB_EQU'][k - 1]})"),
          indexe=True)
    piste("ROB_PIN", rom("Pinces", "Pincers", 5), "robots", 5, ["OUT_ROB"], couts(4000, 2.4, 5),
          lambda k: (f"Robots : une baie en {_v(OUTILS['robots']['baie_s'] / EFFETS['ROB_PIN'] ** k, 0)} s "
                     f"chacun (x{_v(EFFETS['ROB_PIN'] ** k)})",
                     f"Robots: one bay in {_e(OUTILS['robots']['baie_s'] / EFFETS['ROB_PIN'] ** k, 0)} s each "
                     f"(x{_e(EFFETS['ROB_PIN'] ** k)})"), indexe=True)
    add("ROB_RAM_1", "ROB_RAM", 1, "Ramassage", "Pickup Duty", "robots", 5, ["OUT_ROB"], 8000,
        "Les robots rapportent le butin au tube le plus proche : plus de temps de ramassage, 100 % ramassé ; "
        "quand tu n'es pas dans un hall, ils récoltent le dernier hall tombé",
        "Robots carry the loot to the nearest tube: no more pickup time, 100% collected; when you are not in a "
        "hall, they harvest the last fallen hall", indexe=True)
    piste("ROB_POI", rom("Pointeur vert", "Green Pointer", 2), "robots", 5, ["OUT_ROB"], couts(5000, 4.0, 2),
          lambda k: (f"On désigne une rangée entière d'un clic : temps entre deux baies x{_v(0.6 ** k)}",
                     f"Point at a whole row in one click: time between two bays x{_e(0.6 ** k)}"), indexe=True)
    add("ROB_GAR_1", "ROB_GAR", 1, "Gardes", "Guards", "robots", 5, ["OUT_ROB"], 12000,
        "Des robots postés au bout des rangées bloquent la pensée : chasse x0,8",
        "Robots posted at row ends block the thought: hunt x0.8", indexe=True)
    # ---- palier 6 : grenades IEM
    add("OUT_IEM", "OUT", 6, "Grenades IEM", "EMP Grenades", "outil", 6, ["tombes:3"], 40000,
        "Palier 6 (après le 3e quartier). 2 grenades, rechargées chez le revendeur. Roulée dans une allée, la "
        "vague bleue éteint 2 rangées : leurs baies meurent avec 35 % de leurs PV, la pensée fuit devant "
        "elle (chasse x0,5)",
        "Tier 6 (after the 3rd district). 2 grenades, restocked at the dealer. Rolled down an aisle, the blue "
        "wave shuts down 2 rows: their bays die with 35% of their HP, the thought flees ahead of it (hunt x0.5)")
    piste("IEM_STO", rom("Stock", "Stockpile", 2), "iem", 6, ["OUT_IEM"], couts(50000, 3.0, 2),
          lambda k: (f"IEM : {EFFETS['IEM_STO'][k]} grenades (au lieu de {EFFETS['IEM_STO'][k - 1]})",
                     f"EMP: {EFFETS['IEM_STO'][k]} grenades (instead of {EFFETS['IEM_STO'][k - 1]})"))
    piste("IEM_VAG", rom("Vague longue", "Long Wave", 3), "iem", 6, ["OUT_IEM"], couts(60000, 3.0, 3),
          lambda k: (f"La vague court {['40 m', '80 m', 'toute l’allée de 200 m'][k - 1]} : "
                     f"{EFFETS['IEM_VAG'][k]} rangées éteintes",
                     f"The wave runs {['40 m', '80 m', 'the whole 200 m aisle'][k - 1]}: "
                     f"{EFFETS['IEM_VAG'][k]} rows shut down"))
    add("IEM_RIC_1", "IEM_RIC", 1, "Ricochet", "Ricochet", "iem", 6, ["OUT_IEM"], 300000,
        "La vague tourne aux allées transversales : rangées éteintes x1,5",
        "The wave turns at cross aisles: rows shut down x1.5")
    piste("IEM_FAB", rom("Fabrique", "Workshop", 2), "iem", 6, ["OUT_IEM"], couts(120000, 3.0, 2),
          lambda k: (f"Une grenade se recharge seule toutes les {EFFETS['IEM_FAB'][k]:.0f} s",
                     f"One grenade recharges by itself every {EFFETS['IEM_FAB'][k]:.0f} s"))
    # ---- équipement
    sacs = [("Sac à dos", "Backpack"), ("Sac de chantier", "Site Bag"), ("Big bag", "Bulk Bag"),
            ("Diable", "Hand Truck"), ("Chariot de manutention", "Platform Trolley"),
            ("Benne à roulettes", "Wheeled Skip")]
    piste("SAC", sacs, "sac", 0, [], [8, 45] + couts(400, 8.5, 4),
          lambda k: (f"Capacité : {SACS_KG[k]:,} kg (au lieu de {SACS_KG[k - 1]:,}) ; un sac plein ne ramasse "
                     f"plus".replace(",", " "),
                     f"Capacity: {SACS_KG[k]:,} kg (instead of {SACS_KG[k - 1]:,}); a full bag stops picking up"))
    aims = [("Aimant de frigo", "Fridge Magnet"), ("Aimant de chantier", "Site Magnet"),
            ("Électroaimant", "Electromagnet")]
    piste("AIM", aims, "aimant", 0, [], [18, 350, 6000],
          lambda k: (f"Le butin vole vers toi dans un rayon de {RAYON_AIMANT_M[k - 1]:.0f} m : "
                     f"{_v(RAMASSAGE['aimant'][k - 1][0], 2)} s de ramassage par baie, "
                     f"{RAMASSAGE['aimant'][k - 1][1] * 100:.0f} % ramassé (à la main : 2 s, 85 %)",
                     f"Loot flies to you within {RAYON_AIMANT_M[k - 1]:.0f} m: "
                     f"{_e(RAMASSAGE['aimant'][k - 1][0], 2)} s of pickup per bay, "
                     f"{RAMASSAGE['aimant'][k - 1][1] * 100:.0f}% collected (by hand: 2 s, 85%)"))
    tubs = [("Borne pneumatique", "Pneumatic Terminal"), ("Réseau pneumatique", "Tube Network"),
            ("Envoi automatique", "Auto-Send")]
    piste("TUB", tubs, "revendeur", 0, [], [900, 9000, 60000],
          lambda k: (["Une borne au bout des rangées envoie le sac au revendeur : allers-retours x0,5",
                      "Des bornes dans toutes les allées : allers-retours x0,25",
                      "Le sac part seul quand il est plein, et une borne d'achat attend dans chaque hall : "
                      "plus d'allers-retours"][k - 1],
                     ["A terminal at the end of the rows sends the bag to the dealer: round trips x0.5",
                      "Terminals in every aisle: round trips x0.25",
                      "The bag leaves by itself when full, and a shop terminal waits in every hall: no more "
                      "round trips"][k - 1]))
    pros = [("Gants isolants", "Insulated Gloves"), ("Combinaison aluminisée", "Aluminized Suit")]
    piste("PRO", pros, "protection", 0, ["chute:refroidissement"], [4000, 15000],
          lambda k: (f"Protection thermique {k} : plein rendement jusqu'à la chaleur {k} "
                     f"(sinon x0,7 par cran)",
                     f"Heat protection {k}: full efficiency up to heat {k} (otherwise x0.7 per level)"), indexe=True)
    add("PRO_VEN_1", "PRO_VEN", 1, "Ventilateur de poche", "Pocket Fan", "protection", 0, ["chute:refroidissement"],
        0, "Supprime l'ondulation de l'image près des baies chaudes ; aucun effet sur le rendement",
        "Removes the heat-haze ripple near hot bays; no effect on efficiency")
    add("SEM_1", "SEM", 1, "Semelles antidérapantes", "Non-Slip Soles", "equipement", 0, [], 2500,
        "On ne glisse plus sous les arroseurs : parades x0,9", "No more slipping under sprinklers: defenses x0.9")
    piste("GNT", rom("Gants renforcés", "Reinforced Gloves", 10), "equipement", 0, [], couts(60, 3.4, 10),
          lambda k: (f"Tous les outils : dégâts x{_v(1.1 ** k)}", f"All tools: damage x{_e(1.1 ** k)}"))
    add("REV_TRI_1", "REV_TRI", 1, "Tri sélectif", "Scrap Sorting", "revendeur", 0, [], 1500,
        "Le revendeur paie le verre et le cuivre x1,3", "The dealer pays x1.3 for glass and copper")
    piste("REV_FIC", rom("Fichier clients", "Buyer List", 8), "revendeur", 0, [], couts(600, 3.6, 8),
          lambda k: (f"Puces, barrettes, cartes graphiques et antiquités payées x{_v(1.1 ** k)}",
                     f"Chips, memory sticks, graphics cards and antiques paid x{_e(1.1 ** k)}"))
    # ---- badges : prix par rang, quel que soit le quartier
    for k, c in enumerate([180, 2500, 11000, 40000, 150000], start=1):
        pre = ["OUT_HCH", "chute:hall"] if k == 1 else [f"BAD_Q{k - 1}", f"tombes:{k - 1}"]
        add(f"BAD_Q{k}", "BAD_Q", k, f"Badge d'accès : {RANGS_FR[k - 1]} quartier",
            f"Access Badge: {RANGS_EN[k - 1]} District", "badge", 0, pre, c,
            f"Ouvre le quartier de ton choix (le {RANGS_FR[k - 1]} que tu attaques) ; même prix pour les cinq "
            f"couleurs", f"Opens the district of your choice (the {RANGS_EN[k - 1]} you attack); same price for "
            f"all five colours")
    for k, c in enumerate([1500, 6000, 22000, 80000], start=1):
        add(f"BAD_N{k}", "BAD_N", k, f"Badge d'accès : niveau -{k}", f"Access Badge: Level -{k}", "badge", 0,
            [f"tombes:{k}"], c, f"Ouvre le niveau -{k} sous les halls ({NIVEAUX[k - 1]['fr'][3:]})",
            f"Opens level -{k} under the halls ({NIVEAUX[k - 1]['en'][3:]})")
    return L


# ============================================================ prix
# Prix d'un article = indice de prix de son ère (revenu par minute mesuré pour un joueur moyen) x minutes.
# h1, h2, h3 : les trois secteurs du Hall Général. q1a et q1b : première et seconde moitié (en temps) du
# 1er quartier attaqué, niveau du dessous qui le précède compris ; de même jusqu'à q5b.
ERE = {"h1": 8.5, "h2": 16.0, "h3": 23.0, "q1a": 81.0, "q1b": 200.0, "q2a": 1100.0, "q2b": 2300.0, "q3a": 5900.0,
       "q3b": 9200.0, "q4a": 31000.0, "q4b": 35000.0, "q5a": 97000.0, "q5b": 160000.0}
SOUS_ERES = ["q1a", "q1b", "q2a", "q2b", "q3a", "q3b", "q4a", "q4b", "q5a", "q5b"]
# Valeur : (ère, minutes), ou ("indexe", décalage, minutes) pour un article débloqué par la chute d'un
# quartier précis : son ère est la première moitié du quartier suivant au moment du déblocage, décalée de
# `décalage` demi-quartiers.
PRIX = {
    "FIN_CALC": 1.0,
    # Hall, 1er secteur : le clavier, puis l'extincteur
    "SAC_1": ("h1", 0.35), "CLV_TCH_1": ("h1", 0.4), "CLV_MEC_1": ("h1", 0.5), "AIM_1": ("h1", 0.6),
    "CHS_CAS_1": ("h1", 0.7), "CLV_TCH_2": ("h1", 0.75), "CLV_CAB_1": ("h1", 0.8), "CLV_MEC_2": ("h1", 0.95),
    "CLV_TCH_3": ("h1", 1.1), "OUT_EXT": ("h1", 3.0),
    # Hall, 2e secteur : l'extincteur
    "EXT_GIV_1": ("h2", 0.7), "SAC_2": ("h2", 0.9), "EXT_BOU_1": ("h2", 1.2), "CHS_RET_1": ("h2", 1.3),
    "EXT_LAN_1": ("h2", 1.6), "CHS_ECH_1": ("h2", 1.8), "EXT_BOU_2": ("h2", 2.1), "CHS_PAV_1": ("h2", 2.6),
    # Hall, 3e secteur : la hache
    "GNT_1": ("h3", 0.7), "HCH_FIL_1": ("h3", 0.8), "HCH_MAN_1": ("h3", 1.0), "EXT_NEI_1": ("h3", 1.2),
    "CHS_LAM_1": ("h3", 1.3), "SAC_3": ("h3", 1.8), "AIM_2": ("h3", 2.4), "BAD_Q1": ("h3", 3.0),
    "OUT_HCH": ("h3", 3.5),
    # 1er quartier
    "HCH_FIL_2": ("q1a", 0.8), "HCH_ARR_1": ("q1a", 1.1), "REV_FIC_1": ("q1a", 1.2), "CHS_ECH_2": ("q1a", 1.9),
    "HCH_MAN_2": ("q1a", 2.2), "GNT_2": ("q1a", 2.4), "HCH_FIL_3": ("q1a", 2.7), "TUB_1": ("q1a", 3.5),
    "HCH_ARR_2": ("q1b", 0.7), "REV_TRI_1": ("q1b", 0.8), "HCH_PRI_1": ("q1b", 1.0), "HCH_FIL_4": ("q1b", 1.2),
    "SAC_4": ("q1b", 1.4), "HCH_MAN_3": ("q1b", 1.7), "AIM_3": ("q1b", 1.9), "HCH_ARR_3": ("q1b", 2.2),
    "GNT_3": ("q1b", 2.4), "CHS_ECH_3": ("q1b", 2.9), "BAD_N1": ("q1b", 1.2),
    # niveau -1 et 2e quartier : la masse
    "REV_FIC_2": ("q2a", 0.8), "MAS_TET_1": ("q2a", 1.0), "SEM_1": ("q1b", 2.8), "MAS_FIB_1": ("q2a", 1.4),
    "MAS_TET_2": ("q2a", 1.8), "CHS_LAM_2": ("q1b", 3.2), "MAS_LOU_1": ("q2a", 2.4), "MAS_TET_3": ("q2a", 2.9),
    "OUT_MAS": ("q2a", 2.0), "BAD_Q2": ("q2a", 1.5),
    "SAC_5": ("q2b", 1.4), "MAS_TET_4": ("q2b", 2.0), "GNT_4": ("q2b", 2.4), "MAS_FIB_2": ("q2b", 2.7),
    "MAS_LOU_2": ("q2b", 3.4), "TUB_2": ("q2b", 3.7), "BAD_N2": ("q2b", 1.2),
    # niveau -2 et 3e quartier
    "REV_FIC_3": ("q3a", 1.1), "MAS_TET_5": ("q3a", 1.8), "BAD_Q3": ("q3a", 1.5),
    "SAC_6": ("q3b", 0.9), "MAS_TET_6": ("q3b", 1.3), "GNT_5": ("q3b", 1.7), "MAS_TRA_1": ("q3b", 2.3),
    "MAS_FIB_3": ("q3b", 2.9), "BAD_N3": ("q3b", 1.2), "TUB_3": ("q3b", 3.4),
    # niveau -3 et 4e quartier : les grenades
    "REV_FIC_4": ("q4a", 1.0), "IEM_VAG_1": ("q4a", 1.3), "IEM_STO_1": ("q4a", 1.6), "IEM_VAG_2": ("q4a", 2.6),
    "IEM_FAB_1": ("q4a", 3.3), "OUT_IEM": ("q4a", 1.8), "BAD_Q4": ("q4a", 1.5),
    "GNT_6": ("q4b", 1.2), "MAS_TET_7": ("q4b", 1.7), "REV_FIC_5": ("q4b", 2.2), "IEM_STO_2": ("q4b", 2.7),
    "MAS_SEI_1": ("q4b", 3.1), "BAD_N4": ("q4b", 1.2),
    # niveau -4 et 5e quartier
    "REV_FIC_6": ("q5a", 0.9), "GNT_7": ("q5a", 1.4), "MAS_TET_8": ("q5a", 1.7), "IEM_VAG_3": ("q5a", 2.1),
    "REV_FIC_7": ("q5a", 1.4), "MAS_LOU_3": ("q5a", 2.7), "BAD_Q5": ("q5a", 1.5),
    "REV_FIC_8": ("q5b", 1.2), "GNT_8": ("q5b", 1.2), "MAS_TET_9": ("q5b", 1.6), "GNT_9": ("q5b", 2.0),
    "MAS_TET_10": ("q5b", 2.6), "IEM_RIC_1": ("q5b", 3.0), "IEM_FAB_2": ("q5b", 3.5), "GNT_10": ("q5b", 4.0),
    # robots retournés (chute de la Vision) et protections thermiques (chute du Refroidissement)
    "ROB_PIN_1": ("indexe", 0, 1.2), "ROB_EQU_1": ("indexe", 0, 1.5), "ROB_POI_1": ("indexe", 0, 1.8),
    "ROB_RAM_1": ("indexe", 0, 2.2), "ROB_GAR_1": ("indexe", 0, 2.7), "OUT_ROB": ("indexe", 0, 1.8),
    "ROB_PIN_2": ("indexe", 1, 1.5), "ROB_EQU_2": ("indexe", 1, 2.2), "ROB_POI_2": ("indexe", 2, 1.8),
    "ROB_PIN_3": ("indexe", 2, 1.8), "ROB_EQU_3": ("indexe", 3, 2.2), "ROB_PIN_4": ("indexe", 3, 2.2),
    "ROB_PIN_5": ("indexe", 4, 2.2),
    "PRO_1": ("indexe", 0, 1.8), "PRO_2": ("indexe", 1, 2.2), "PRO_VEN_1": ("indexe", 0, 0.6),
}


def ere_indexe(n_tombes, decalage):
    return SOUS_ERES[min(len(SOUS_ERES) - 1, max(0, 2 * n_tombes + decalage))]


def quartier_indexe(i):
    """Quartier dont la chute débloque un article à prix indexé."""
    return "refroidissement" if i.startswith("PRO") else "vision"


def _appliquer_prix(L):
    for u in L:
        spec = PRIX[u["id"]]
        if isinstance(spec, float):
            u["cout"], u["indexe"], u["prix_txt"] = spec, None, "fixe"
        elif spec[0] == "indexe":
            q = quartier_indexe(u["id"])
            u["indexe"] = (spec[1], spec[2], q)
            u["cout"] = nice(ERE[ere_indexe(ORDRE_DEFAUT.index(q) + 1, spec[1])] * spec[2])
            u["prix_txt"] = (f"ère qui suit la chute {'du ' if q == 'refroidissement' else 'de la '}"
                             f"{QUARTIERS[q]['fr']}{f' + {spec[1]} demi-quartier(s)' if spec[1] else ''} "
                             f"x {_v(spec[2], 2)} min")
        else:
            u["indexe"] = None
            u["cout"] = nice(ERE[spec[0]] * spec[1])
            u["prix_txt"] = f"{spec[0]} x {_v(spec[1], 2)} min"
    return L


CATALOGUE = _appliquer_prix(_construire_catalogue())
PAR_ID = {u["id"]: u for u in CATALOGUE}
OUTIL_DE = {"OUT_EXT": "extincteur", "OUT_HCH": "hache", "OUT_MAS": "masse", "OUT_ROB": "robots",
            "OUT_IEM": "iem"}
ID_OUTIL = {v: k for k, v in OUTIL_DE.items()}


# ============================================================ outils de calcul
def arrondi_rond(x):
    """Montants des offres : nombres ronds (5, 8, 12, 20, 50, 120...)."""
    if x <= 1:
        return 1.0
    e = int(math.floor(math.log10(x)))
    cands = [m * 10 ** k for k in (e - 1, e, e + 1) for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8)]
    return float(min(cands, key=lambda c: abs(math.log(c / x))))


def affiche(x):
    """Format d'écran : deux décimales sous 100, puis entiers groupés par milliers, jamais de notation
    scientifique."""
    if x < 100:
        return f"{x:,.2f}".replace(",", " ").replace(".", ",")
    return f"{int(round(x)):,}".replace(",", " ")


def entier(x):
    return f"{int(round(x)):,}".replace(",", " ")


def hm(t):
    if t is None:
        return "-"
    m = int(round(t / 60))
    return f"{m // 60}h{m % 60:02d}"


def sig2(x):
    """Deux chiffres significatifs, virgule décimale (texte « -N QI »)."""
    if x <= 0:
        return "0"
    e = int(math.floor(math.log10(x)))
    n = max(0, 1 - e)
    return f"{round(x, n):.{n}f}".replace(".", ",")


def palier_qi(qi):
    for i, fr, en, seuil in PALIERS_QI:
        if qi > seuil:
            return i
    return "smiley"


def construire_zones(ordre, sans_niveaux=False):
    """Séquence : Hall, Q1, -1, Q2, -2, Q3, -3, Q4, -4, Q5, salle zéro."""
    zones = []
    h = dict(HALL)
    h["etape"] = 0
    zones.append(h)
    for k, q in enumerate(ordre):
        R, Q = RANGS[k], QUARTIERS[q]
        n = len(R["rangees"])
        zones.append({"id": q, "type": "quartier", "rang": k + 1, "quartier": q,
                      "fr": f"{Q['fr']} ({RANGS_FR[k]} quartier)", "en": f"{Q['en']} ({RANGS_EN[k]} district)",
                      "pv": R["pv"] * Q["pv"], "valeur": R["valeur"] * Q["valeur"], "compo": dict(Q["compo"]),
                      "trajet_s": R["trajet_s"], "chasse_s": R["chasse_s"], "rangees": list(R["rangees"]),
                      "parades_s": [R["parades_s"]] * n, "chaud": [R["chaud"]] * n, "verrou": [None] * n,
                      "coeur": dict(R["coeur"]), "etape": k + 1})
        if k < 4 and not sans_niveaux:
            nv = dict(NIVEAUX[k])
            nv.update({"type": "niveau", "rang": k + 1, "niveau": k + 1, "verrou": [None], "etape": k + 2,
                       "compo_abs": COMPO_NIVEAU})
            zones.append(nv)
    zones.append({"id": "zero", "type": "zero", "fr": "Salle zéro", "en": "Room Zero", "etape": 6, "rangees": []})
    for i, z in enumerate(zones):
        z["idx"] = i
        if z["type"] == "zero":
            continue
        if z["type"] == "niveau":
            qty = dict(COMPO_NIVEAU)
        else:
            qty = {k: COMPO_BAIE[k] * z["compo"].get(k, 1.0) for k in BUTIN}
        brut = sum(qty[k] * BUTIN[k]["prix"] for k in BUTIN)
        z["qty"] = qty
        z["prix_mult"] = z["valeur"] * VALEUR_BAIE_HALL / brut
        z["kg_baie"] = sum(qty[k] * BUTIN[k]["kg"] for k in BUTIN)
        z["jauge"] = [r * BAIES_PAR_RANGEE for r in z["rangees"]]
    return zones


# ============================================================ simulation
class Partie:
    """Un joueur, du monte-charge à la fin principale."""

    def __init__(self, profil="moyen", ordre=None, options=None):
        P = dict(PROFILS[profil])
        P.setdefault("chasse_active", True)
        P.update(options or {})
        self.P, self.nom = P, profil
        self.ordre = list(ordre) if ordre else list(ORDRE_DEFAUT)
        self.zones = construire_zones(self.ordre, P.get("sans_niveaux", False))
        self.total_etape = [0.0] * 7
        self.pts_etape = [0.0] * 7
        self.pts_chute = [None] * 7
        for z in self.zones:
            if z["type"] != "zero":
                self.total_etape[z["etape"]] += sum(z["jauge"])
        self.fait_etape = [0.0] * 7
        self.t = 0.0
        self.argent = 0.0
        self.sac_kg = 0.0
        self.sac_val = 0.0
        self.achats = {}
        self.liste = []
        self.niv = {}
        self.prix_bloque = {}
        self.outils = {"clavier"}
        self.tombes = []
        self.z, self.s = 0, 0
        self.jauge = 0.0
        self.dans_zone = True
        self.act, self.minuteur, self.suite = "casse", 0.0, None
        self.dernier_magasin = -1e9
        self.trajet_total, self.vendu = 0.0, True
        self.cpt_chasse = 0.0
        self.serie = 0
        self.acc_reussite = 0.0
        self.offre_t = OFFRES["premiere_t"]
        self.n_offres = 0
        self.acc_pots = 0.0
        self.reserve = 0
        self.compromission = 0
        self.offres = []
        self.mortes = 0.0
        self.iem = 0
        self.iem_fab = 0.0
        self.dette_s = 0.0
        self.gains = []
        self.gain_pas = 0.0
        self.gains_total = 0.0
        self.gain_crit = 0.0
        self.gain_robots = 0.0
        self.gain_offres = 0.0
        self.gain_offres_net = 0.0
        self.baies_joueur = 0.0
        self.baies_robots = 0.0
        self.baies_hache = None
        self.temps_act = {}
        self.gain_outil = {}
        self.vue = []
        self.jalons = {}
        self.zone_stats = []
        self.attente = 0.0
        self.argent_max = 0.0
        self.fin = None
        self.n_crits = 0
        self.n_rates = 0
        self.serie_max = 0
        self.qi = float(QI_JALONS[0])
        self.outil_courant = "clavier"
        self.revenu_cache = (None, 0.0)
        self._entree_zone()

    # -------------------------------------------------- état dérivé
    def lv(self, piste):
        return self.niv.get(piste, 0)

    def a(self, i):
        return i in self.achats

    def zone(self):
        return self.zones[self.z]

    def tier(self):
        return palier_qi(self.qi)

    def fac_chute(self, cle):
        f = 1.0
        for q in self.tombes:
            f *= CHUTE[q].get(cle, 1.0)
        return f

    def reparation(self):
        if "hache" not in self.outils:
            return 1.0
        if any(CHUTE[q].get("fin_reparation") for q in self.tombes):
            return 1.0
        return 1.0 - OUTILS["hache"]["reparation"]

    def profondeur(self, z=None, s=None):
        z = z or self.zone()
        s = self.s if s is None else s
        n = len(z["rangees"])
        return s / (n - 1) if n > 1 else 0.0

    def pv_baie(self, z=None, s=None):
        z = z or self.zone()
        pv = PV_BAIE * z["pv"] * (1 + PROF_PV * self.profondeur(z, s)) * self.fac_chute("pv")
        if z["type"] == "niveau":
            pv *= 1 + OFFRES["reserve_pv"] * self.reserve
        return pv

    def prix(self, k, z=None):
        z = z or self.zone()
        p = BUTIN[k]["prix"] * z["prix_mult"]
        if "refroidissement" in self.tombes:
            p *= PUCES_CHAUDES.get(k, 1.0)
        if k in FERRAILLE and self.a("REV_TRI_1"):
            p *= EFFETS["REV_TRI"]
        if k in COMPOSANTS:
            p *= EFFETS["REV_FIC"] ** self.lv("REV_FIC")
        return p

    def valeur_baie(self, z=None, s=None):
        z = z or self.zone()
        f = 1 + PROF_BUTIN * self.profondeur(z, s)
        return sum(q * self.prix(k, z) for k, q in z["qty"].items()) * f

    def degats(self, o):
        g = EFFETS["GNT"] ** self.lv("GNT")
        if o == "clavier":
            return OUTILS[o]["degats"] * EFFETS["CLV_TCH"][self.lv("CLV_TCH")] * g
        if o == "extincteur":
            return OUTILS[o]["degats"] * EFFETS["EXT_BOU"] ** self.lv("EXT_BOU") * g
        if o == "hache":
            return OUTILS[o]["degats"] * EFFETS["HCH_FIL"] ** self.lv("HCH_FIL") * g
        return OUTILS[o]["degats"] * EFFETS["MAS_TET"] ** self.lv("MAS_TET") * g

    def cadence(self, o):
        if o == "clavier":
            return OUTILS[o]["cadence"] * (1 + EFFETS["CLV_MEC"] * self.lv("CLV_MEC"))
        if o == "masse":
            return 1.0 / (EFFETS["MAS_FIB"][self.lv("MAS_FIB")] + OUTILS["masse"]["frappe_s"])
        return OUTILS[o]["cadence"]

    def onde(self):
        n = self.lv("MAS_LOU")
        nv = OUTILS["masse"]["onde_voisines"] + EFFETS["MAS_LOU"][0] * n
        if self.a("MAS_TRA_1"):
            nv *= EFFETS["MAS_TRA"]
        return nv, OUTILS["masse"]["onde_part"] + EFFETS["MAS_LOU"][1] * n

    def baies_par_coup(self, o, hp):
        d = self.degats(o)
        b = min(1.0, d / hp)
        if o == "masse":
            nv, part = self.onde()
            b += nv * min(1.0, part * d / hp) * OUTILS["masse"]["onde_efficacite"]
        return b

    def t_coups(self, o, hp):
        return 1.0 / (self.baies_par_coup(o, hp) * self.cadence(o) * self.P["precision"] * self.reparation())

    def outil_principal(self, hp):
        return min((o for o in HITTERS if o in self.outils), key=lambda o: self.t_coups(o, hp))

    def arrachage(self):
        n = self.lv("HCH_ARR")
        reste = OUTILS["hache"]["arrachage_reste"] * EFFETS["HCH_ARR"] ** n
        geste = OUTILS["hache"]["arrachage_s"]
        if n >= 1:
            geste *= EFFETS["HCH_ARR_GESTE"]
        if self.a("HCH_PRI_1"):
            geste *= EFFETS["HCH_PRI"]
        return reste, geste / BAIES_PAR_RANGEE

    def givre_s(self):
        g = OUTILS["extincteur"]["givre_s"] * EFFETS["EXT_GIV"] ** self.lv("EXT_GIV")
        if self.a("EXT_LAN_1"):
            g *= EFFETS["EXT_LAN"]
        if self.a("EXT_NEI_1"):
            g *= EFFETS["EXT_NEI"]
        return g

    def frac_chaude(self, z=None, s=None):
        z = z or self.zone()
        s = self.s if s is None else s
        f = z["chaud"][s]
        if "refroidissement" in self.tombes and z.get("quartier") != "refroidissement":
            f += CHUTE["refroidissement"]["chaud"]
        return min(0.6, f)

    def frac_noire(self, z=None):
        z = z or self.zone()
        if "energie" in self.tombes and z["type"] == "quartier":
            return CHUTE["energie"]["noir"]
        return 0.0

    def chaleur(self, z=None):
        z = z or self.zone()
        if "refroidissement" not in self.tombes or z.get("quartier") == "refroidissement":
            return 0
        if z["type"] == "niveau" or z.get("rang") == 5 and z["type"] == "quartier":
            return 2
        return 1 if z["type"] in ("quartier", "hall") else 0

    def eff_chaleur(self, z=None):
        return CHALEUR_RENDEMENT ** max(0, self.chaleur(z) - self.lv("PRO"))

    def parade(self, z=None, s=None):
        z = z or self.zone()
        s = self.s if s is None else s
        p = z["parades_s"][s] * QI_PARADES[self.tier()] * self.fac_chute("parades")
        if self.a("MAS_SEI_1"):
            p *= EFFETS["MAS_SEI"]
        if self.a("SEM_1"):
            p *= EFFETS["SEM"]
        return p

    def ramassage(self):
        """(secondes par baie, part ramassée)."""
        if self.a("ROB_RAM_1"):
            return RAMASSAGE["robots"]
        n = self.lv("AIM")
        if n:
            return RAMASSAGE["aimant"][n - 1]
        return RAMASSAGE["main"]

    def capacite(self):
        return SACS_KG[self.lv("SAC")]

    def temps_baie(self, morte=False, z=None, s=None, reste=None):
        """Secondes de joueur par baie éteinte (et la baie elle-même) : coups, déplacement, ramassage,
        parades, chaleur. morte : baie déjà éteinte (vague IEM, hall tombé), qui garde `reste` de ses PV."""
        z = z or self.zone()
        s = self.s if s is None else s
        hp = self.pv_baie(z, s)
        o = self.outil_principal(hp)
        if morte:
            hm_ = hp * (reste if reste is not None else OUTILS["iem"]["reste"])
            o = self.outil_principal(hm_)
            t_kill = self.t_coups(o, hm_)
            bph = self.baies_par_coup(o, hm_)
            parade = 0.0
        else:
            t_kill = self.t_coups(o, hp)
            if "hache" in self.outils:
                r, geste = self.arrachage()
                t_kill = min(t_kill, geste + self.t_coups(self.outil_principal(hp * r), hp * r))
            fn = self.frac_noire(z)
            if fn:
                t_kill = (1 - fn) * t_kill + fn * self.t_coups(o, hp * NOIR_RESTE)
            f = self.frac_chaude(z, s)
            if f:
                if "extincteur" in self.outils:
                    t_kill = (1 - f) * t_kill + f * (self.givre_s() + 1.0 / (self.cadence(o) * self.P["precision"]))
                else:
                    t_kill += f / (1 - f) * SAUT_CHAUD_S
            bph = self.baies_par_coup(o, hp)
            parade = self.parade(z, s)
        dep = DEPLACEMENT_S * self.P["deplacement"] / max(1.0, bph)
        if self.a("CLV_CAB_1") and o == "clavier":
            dep *= EFFETS["CLV_CAB"]
        ram_s, _ = self.ramassage()
        if not self.a("ROB_RAM_1"):
            ram_s *= self.P["deplacement"]
        self.outil_courant = o
        return (t_kill + dep + ram_s + parade) / self.eff_chaleur(z), o, hp

    def temps_chasse(self):
        z = self.zone()
        t = z["chasse_s"] * self.P["chasse"]
        t *= EFFETS["CHS_CAS"] ** self.lv("CHS_CAS") * EFFETS["CHS_LAM"][self.lv("CHS_LAM")]
        t *= EFFETS["HCH_MAN"] ** self.lv("HCH_MAN")
        if self.a("CHS_RET_1"):
            t *= EFFETS["CHS_RET"]
        if self.a("ROB_GAR_1"):
            t *= EFFETS["ROB_GAR"]
        if "hache" in self.outils:
            t *= OUTILS["hache"]["piege_chasse"]
        t *= QI_CHASSE[self.tier()] * self.fac_chute("chasse")
        detruit = sum(self.fait_etape) / max(1.0, sum(self.total_etape))
        t *= 1 + CHASSE["fuite"] * detruit
        if self.mortes > 0:
            t *= CHASSE["iem"]
        if z["type"] == "niveau":
            t *= 1 + OFFRES["reserve_chasse"] * self.reserve
        return max(CHASSE["min_s"], t) / self.eff_chaleur()

    # -------------------------------------------------- revenu récent
    def revenu(self, fenetre):
        """Crédits par seconde gagnés sur les `fenetre` dernières secondes (butin ramassé et offres)."""
        n = int(fenetre / DT)
        g = self.gains[-n:]
        return sum(g) / (len(g) * DT) if g else 0.0

    def revenu_ref(self):
        if self.revenu_cache[0] == len(self.gains):
            return self.revenu_cache[1]
        r = max(self.revenu(60), self.revenu(180), self.revenu(600), 0.02)
        self.revenu_cache = (len(self.gains), r)
        return r

    # -------------------------------------------------- catalogue et achats
    def prerequis_ok(self, u):
        for pre in u["pre"]:
            if pre.startswith("hall:"):
                _, s, f = pre.split(":")
                s, f = int(s), float(f)
                if self.z == 0 and self.dans_zone and not (
                        self.s > s or (self.s == s and self.jauge >= f * self.zones[0]["jauge"][s] - 1e-9)):
                    return False
            elif pre == "chute:hall":
                if not self.zone_stats or self.zone_stats[0].get("chute") is None:
                    return False
            elif pre.startswith("chute:"):
                if pre[6:] not in self.tombes:
                    return False
            elif pre.startswith("tombes:"):
                if len(self.tombes) < int(pre[7:]):
                    return False
            elif pre not in self.achats:
                return False
        return True

    def cout(self, u):
        if not u["indexe"]:
            return u["cout"]
        dec, mins, q = u["indexe"]
        n = self.tombes.index(q) + 1 if q in self.tombes else len(self.tombes) + 1
        return nice(ERE[ere_indexe(n, dec)] * mins)

    def utile(self, u):
        p = u["piste"]
        if p == "FIN_CALC":
            return False
        if p in ("CLV_TCH", "CLV_MEC", "CLV_CAB"):
            return self.outil_courant == "clavier"
        if p == "EXT_BOU":
            return self.outil_courant == "extincteur"
        if p == "HCH_FIL":
            return self.outil_courant == "hache"
        if p.startswith("CHS") or p in ("HCH_MAN", "ROB_GAR"):
            return self.P["chasse_active"]
        if p == "SAC":
            return not self.a("TUB_3")
        if p == "AIM":
            return not self.a("ROB_RAM_1")
        if p == "TUB" and u["niveau"] < 3:
            return not self.a("TUB_3")
        if p == "BAD_N":
            return not self.P.get("sans_niveaux")
        if p == "BAD_Q":
            return True
        return True

    def permis(self, u):
        lim = self.P.get("catalogue")
        return lim is None or u["id"] in lim

    def disponibles(self):
        return [u for u in CATALOGUE if u["id"] not in self.achats and self.permis(u) and self.prerequis_ok(u)
                and self.utile(u)]

    def badge_suivant(self):
        """Badge qui ouvre la zone suivante, s'il en faut un."""
        if self.z + 1 >= len(self.zones):
            return None
        nz = self.zones[self.z + 1]
        if nz["type"] == "quartier":
            return f"BAD_Q{nz['rang']}"
        if nz["type"] == "niveau":
            return f"BAD_N{nz['niveau']}"
        return None

    def objectif(self):
        """Ce que le joueur veut acheter en priorité : le badge de la zone suivante quand la zone touche à sa
        fin, sinon le prochain outil disponible."""
        b = self.badge_suivant()
        if b and not self.a(b) and self.prerequis_ok(PAR_ID[b]) and self.avancement_zone() >= 0.7:
            return PAR_ID[b]
        z = self.zone()
        if z["type"] == "hall" and self.s + 1 < len(z["verrou"]) and z["verrou"][self.s + 1]:
            v = z["verrou"][self.s + 1]
            if not self.a(v) and self.prerequis_ok(PAR_ID[v]):
                return PAR_ID[v]
        for i in ("OUT_EXT", "OUT_HCH", "OUT_MAS", "OUT_ROB", "OUT_IEM"):
            if not self.a(i) and self.prerequis_ok(PAR_ID[i]):
                return PAR_ID[i]
        if b and not self.a(b) and self.prerequis_ok(PAR_ID[b]):
            return PAR_ID[b]
        return None

    def avancement_zone(self):
        z = self.zone()
        if not self.dans_zone or z["type"] == "zero":
            return 1.0
        tot = sum(z["jauge"])
        return (sum(z["jauge"][:self.s]) + self.jauge) / tot if tot else 1.0

    def appliquer(self, u, cout, gratuit=False):
        self.achats[u["id"]] = self.t
        self.liste.append((self.t, u["id"], 0.0 if gratuit else cout))
        if not gratuit:
            self.argent -= cout
        if u["id"] in OUTIL_DE:
            o = OUTIL_DE[u["id"]]
            frappe = o in HITTERS and self.zone()["type"] != "zero"
            avant = self.mesure_baie() if frappe else None
            self.outils.add(o)
            self.gain_outil[o] = (avant, self.mesure_baie() if frappe else None)
            self.jalons[f"outil_{o}"] = self.t
            if o == "hache":
                self.baies_hache = self.baies_joueur + self.baies_robots
            if o == "iem":
                self.iem = self.stock_iem()
        elif u["piste"] == "FIN_CALC":
            pass
        else:
            self.niv[u["piste"]] = max(self.niv.get(u["piste"], 0), u["niveau"])
        self.outil_courant = self.outil_principal(self.pv_baie()) if self.zone()["type"] != "zero" else \
            self.outil_courant

    def mesure_baie(self):
        """(secondes par baie, coups par baie) avec les outils du moment."""
        tb, o, hp = self.temps_baie()
        return tb, hp / self.degats(o) if o != "masse" else 1 / self.baies_par_coup(o, hp)

    def stock_iem(self):
        return EFFETS["IEM_STO"][self.lv("IEM_STO")]

    def magasin(self):
        """Vente du sac, recharge des grenades, puis achats."""
        if self.sac_val > 0 and "premiere_vente" not in self.jalons:
            self.jalons["premiere_vente"] = self.t
        self.argent += self.sac_val
        self.sac_val, self.sac_kg = 0.0, 0.0
        self.dernier_magasin = self.t
        if "iem" in self.outils:
            self.iem = max(self.iem, self.stock_iem())
        if not self.a("FIN_CALC") and self.argent >= 1.0 and self.P.get("calculatrice", True):
            self.appliquer(PAR_ID["FIN_CALC"], 1.0)
        n_achats = 0
        lim = self.P.get("achats_par_visite")
        while lim is None or n_achats < lim:
            but = self.objectif()
            if but and not self.permis(but):
                but = None
            if but and self.cout(but) <= self.argent and self.prerequis_ok(but):
                self.appliquer(but, self.cout(but))
                n_achats += 1
                continue
            rate = self.revenu_ref() * 60
            cands = sorted((u for u in self.disponibles() if u is not but), key=self.cout)
            fait = False
            for u in cands:
                c = self.cout(u)
                if c > self.argent:
                    break
                if but:
                    cb = self.cout(but)
                    proche = (cb - self.argent) / rate <= self.P["epargne_min"]
                    if proche and (self.P.get("epargne_stricte")
                                   or (cb - (self.argent - c)) / rate > self.P["epargne_min"]):
                        continue
                self.appliquer(u, c)
                n_achats += 1
                fait = True
                break
            if not fait:
                break
        self.argent_max = max(self.argent_max, self.argent)

    def cible_achat(self):
        """Coût de ce que le joueur veut acheter à la prochaine visite."""
        but = self.objectif()
        if but and not self.permis(but):
            but = None
        rate = self.revenu_ref() * 60
        if but and (self.cout(but) - self.argent - self.sac_val) / rate <= self.P["epargne_min"]:
            return self.cout(but)
        d = [self.cout(u) for u in self.disponibles()]
        return min(d) if d else None

    def eta_vue(self):
        """Minutes avant de pouvoir payer l'achat utile le moins cher (argent et sac compris)."""
        d = [self.cout(u) for u in self.disponibles()]
        if not d:
            return 0.0
        return max(0.0, min(d) - self.argent - self.sac_val) / self.revenu_ref() / 60

    def trajet(self):
        z = self.zone() if self.zone()["type"] != "zero" else self.zones[self.z - 1]
        return z["trajet_s"] * self.P["deplacement"] * EFFETS["TUB"][self.lv("TUB")]

    def partir_magasin(self):
        if self.a("TUB_3"):
            self.act, self.minuteur, self.suite = "borne", BORNE_S, None
            self.vendu = False
            self.trajet_total = BORNE_S
        else:
            self.trajet_total = max(DT, self.trajet())
            self.act, self.minuteur, self.suite = "trajet", self.trajet_total, None
            self.vendu = False

    # -------------------------------------------------- butin
    def encaisser(self, v, kg, direct=False):
        if direct or self.a("TUB_3"):
            self.argent += v
        else:
            self.sac_val += v
            self.sac_kg += kg
        self.gain_pas += v

    def recolter(self, baies, crit_mult=1.0, robots=False, z=None, s=None):
        z = z or self.zone()
        _, part = self.ramassage()
        if robots and self.a("ROB_RAM_1"):
            part = 1.0
        v = self.valeur_baie(z, s) * baies * part * crit_mult
        kg = z["kg_baie"] * baies * part
        if crit_mult > 1:
            self.gain_crit += v * (crit_mult - 1) / crit_mult
        if robots:
            self.gain_robots += v
        self.encaisser(v, kg, direct=robots and self.a("ROB_RAM_1"))

    # -------------------------------------------------- jauges, secteurs, zones
    def etape_qi(self):
        return (1 if self.zone_stats and self.zone_stats[0].get("chute") is not None else 0) + len(self.tombes)

    def points_qi(self, p):
        if self.fin is None:
            self.pts_etape[min(6, self.etape_qi())] += p

    def progresser(self, baies, points=None):
        """Ajoute des baies éteintes à la jauge du secteur ; renvoie le surplus."""
        z = self.zone()
        if not self.dans_zone or z["type"] == "zero" or self.act in ("objectif", "coeur", "scene"):
            return baies
        self.points_qi(baies * (6 * QI_POINTS["lame"] + QI_POINTS["baie"]) if points is None else points)
        reste = z["jauge"][self.s] - self.jauge
        b = min(baies, reste)
        self.jauge += b
        self.fait_etape[z["etape"]] += b
        if self.jauge >= z["jauge"][self.s] - 1e-9:
            self.fin_secteur()
        return baies - b

    def fin_secteur(self):
        z = self.zone()
        self.jauge = z["jauge"][self.s]
        self.points_qi(QI_POINTS["secteur"])
        self.jalons.setdefault(f"secteur_{z['idx']}_{self.s}", self.t)
        if self.s + 1 < len(z["jauge"]):
            v = z["verrou"][self.s + 1]
            if v and not self.a(v):
                self.act, self.minuteur, self.suite = "verrou", 0.0, v
                return
            self.act, self.minuteur, self.suite = "objectif", SCENES["secteur_s"], "secteur"
        elif z["type"] == "niveau":
            self.act, self.minuteur, self.suite = "scene", SCENES["niveau_s"], "chute"
        else:
            hp = self.pv_baie()
            o = self.outil_principal(hp)
            dps = self.degats(o) * self.cadence(o) * self.P["precision"]
            duree = z["coeur"]["pv_baies"] * hp / dps + SCENES["coeur_mise_en_scene_s"]
            self.act, self.minuteur, self.suite = "coeur", duree, "coeur"

    def secteur_suivant(self):
        self.s += 1
        self.jauge = 0.0

    def chute_zone(self):
        z = self.zone()
        st = self.zone_stats[-1]
        if z["type"] in ("hall", "quartier"):
            self.pts_chute[self.etape_qi()] = self.pts_etape[self.etape_qi()]
        st["chute"] = self.t
        st["n_baies"] = sum(z["jauge"])
        st["robots"] = (self.baies_robots - st["robots0"]) / max(1.0, st["n_baies"])
        st["coups_sortie"] = self.pv_baie() / self.degats(self.outil_principal(self.pv_baie()))
        st["outil_sortie"] = self.outil_principal(self.pv_baie())
        if z.get("quartier"):
            self.tombes.append(z["quartier"])
            if CHUTE[z["quartier"]].get("efface_reserve"):
                self.reserve = 0
        self.jalons[f"chute_{z['idx']}"] = self.t
        self.dans_zone = False
        self.mortes = 0.0
        e = z["etape"]
        if z["type"] in ("hall", "quartier"):
            self.fait_etape[e] = self.total_etape[e]
        self.maj_qi()
        st["qi_apres"] = self.qi
        if self.zones[self.z + 1]["type"] == "zero":
            self.jalons["descente"] = self.t
            n = self.reserve // OFFRES["rangees_par_verrou"]
            self.verrous = n
            d = SALLE_ZERO["descente_s"] + n * SALLE_ZERO["verrou_s"] * self.P["chasse"]
            self.jalons["salle_zero"] = self.t + d
            self.fin = self.t + d + SALLE_ZERO["finale_s"]

    def entrer_zone_suivante(self):
        self.z += 1
        self.s = 0
        self.jauge = 0.0
        self.dans_zone = True
        self.cpt_chasse = 0.0
        self._entree_zone()

    def _entree_zone(self):
        z = self.zone()
        if z["type"] == "zero":
            return
        hp = self.pv_baie()
        o = self.outil_principal(hp)
        self.outil_courant = o
        self.zone_stats.append({"idx": z["idx"], "type": z["type"], "fr": z["fr"], "entree": self.t,
                                "outil": o, "coups_entree": hp / self.degats(o),
                                "valeur_baie": self.valeur_baie(z, 0), "robots0": self.baies_robots,
                                "chute": None, "kg_baie": z["kg_baie"]})

    # -------------------------------------------------- QI
    def maj_qi(self):
        if self.fin is not None and self.t >= self.jalons.get("salle_zero", 1e18):
            self.qi = float(QI_JALONS[7])
            return
        e = self.etape_qi()
        if e >= 6:
            self.qi = QI_JALONS[6] + OFFRES["reserve_qi"] * self.reserve
            return
        hi, lo = QI_JALONS[e], QI_JALONS[e + 1]
        f = max(1 - QI_PART_TRAVAIL, math.exp(-self.pts_etape[e] / QI_P0[e]))
        self.qi = lo + (hi - lo) * f

    # -------------------------------------------------- offres de RITA
    def offre(self):
        self.n_offres += 1
        premier = self.n_offres == 1
        typ = "pot" if premier else OFFRES["cycle"][(self.n_offres - 2) % len(OFFRES["cycle"])]
        z = self.zone()
        cadeau = None
        if typ == "troc":
            for i in ("OUT_EXT", "OUT_HCH", "OUT_MAS", "OUT_ROB", "OUT_IEM"):
                if not self.a(i) and self.prerequis_ok(PAR_ID[i]):
                    cadeau = PAR_ID[i]
                    break
            if cadeau is None:
                vise = max(1.0, self.revenu(300) * 60 * OFFRES["troc_minutes"])
                d = [u for u in self.disponibles() if u["cat"] not in ("badge", "outil") and self.cout(u) >= vise / 2]
                cadeau = min(d, key=lambda u: abs(math.log(max(0.01, self.cout(u)) / vise))) if d else None
            if cadeau is None:
                typ = "pot"
        rate = self.revenu(300)
        if typ == "pot":
            montant = OFFRES["premier_montant"] if premier else arrondi_rond(
                rate * OFFRES["pot_pause_s"] * OFFRES["pot_tentation"])
        elif typ == "epargne":
            _, part = self.ramassage()
            montant = arrondi_rond(OFFRES["epargne_tentation"] * BAIES_PAR_RANGEE * self.valeur_baie() * part)
        else:
            montant = self.cout(cadeau)
        if typ != "troc":
            montant = arrondi_rond(montant * self.fac_chute("argent_offres")) if not premier else montant
        self.acc_pots += self.P["pots"]
        accepte = self.acc_pots >= 1 - 1e-9
        if accepte:
            self.acc_pots -= 1
        self.offres.append((self.t, typ, montant, accepte, z["idx"]))
        if not accepte:
            return
        self.compromission += OFFRES["points"][typ]
        if typ == "troc":
            self.appliquer(cadeau, 0.0, gratuit=True)
            self.gain_offres += montant
            pause = OFFRES["troc_outil_pause_s"] if cadeau["cat"] == "outil" else OFFRES["troc_pause_s"]
            self.act, self.minuteur, self.suite = "pause", pause, None
            return
        self.argent += montant
        self.gain_offres += montant
        self.gain_pas += montant
        if typ == "pot":
            self.act, self.minuteur, self.suite = "pause", OFFRES["pot_pause_s"], None
            return
        if "memoire" not in self.tombes:
            self.reserve += 1

    # -------------------------------------------------- robots et IEM
    def robots(self, dt):
        if "robots" not in self.outils or self.act in ("pause", "scene", "voyage") or self.fin is not None:
            return
        n = EFFETS["ROB_EQU"][self.lv("ROB_EQU")]
        force = EFFETS["ROB_PIN"] ** self.lv("ROB_PIN") / OUTILS["robots"]["baie_s"]
        cible = OUTILS["robots"]["cible_s"] * EFFETS["ROB_POI"] ** self.lv("ROB_POI")
        z = self.zone()
        dps = PV_BAIE * z.get("pv", 1.0) * force
        if self.dans_zone and z["type"] in ("hall", "quartier", "niveau") and self.act not in ("coeur", "objectif",
                                                                                             "verrou"):
            hp = self.pv_baie()
            baies = n * dt / (hp / dps + cible)
            self.baies_robots += baies
            self.recolter(baies, robots=True)
            if not self.a("ROB_RAM_1"):
                self.dette_s += baies * RAMASSAGE["main"][0] * 0.5
            self.progresser(baies)
            return
        if not self.a("ROB_RAM_1"):
            return
        der = [st for st in self.zone_stats if st.get("chute") is not None and st["type"] != "niveau"]
        if not der:
            return
        za = self.zones[der[-1]["idx"]]
        s = len(za["rangees"]) - 1
        hp = self.pv_baie(za, s) * NOIR_RESTE
        dps = PV_BAIE * za["pv"] * force
        baies = n * dt / (hp / dps + cible)
        self.recolter(baies, robots=True, z=za, s=s)

    def iem_tick(self, dt):
        n = self.lv("IEM_FAB")
        if "iem" not in self.outils or n == 0 or self.iem >= self.stock_iem():
            return
        self.iem_fab += dt
        if self.iem_fab >= EFFETS["IEM_FAB"][n]:
            self.iem += 1
            self.iem_fab = 0.0

    def rangees_iem(self):
        k = EFFETS["IEM_VAG"][self.lv("IEM_VAG")]
        if self.a("IEM_RIC_1"):
            k = int(round(k * EFFETS["IEM_RIC"]))
        return k

    # -------------------------------------------------- chasse
    def fin_chasse(self):
        p = self.P["reussite"] + (OUTILS["hache"]["piege_reussite"] if "hache" in self.outils else 0.0)
        self.acc_reussite += min(0.97, p)
        if self.acc_reussite >= 1 - 1e-9:
            self.acc_reussite -= 1
            m_serie = 1 + CHASSE["serie_pas"] * min(self.serie, CHASSE["serie_max"])
            mult = CHASSE["crit_butin"] * (1 + EFFETS["CHS_ECH"] * self.lv("CHS_ECH")) * m_serie
            hp = self.pv_baie()
            portee = max(1.0, self.baies_par_coup(self.outil_principal(hp), hp))
            self.serie += 1
            self.serie_max = max(self.serie_max, self.serie)
            self.n_crits += 1
            self.recolter(portee, crit_mult=mult)
            self.baies_joueur += portee
            self.progresser(CHASSE["crit_jauge"] * m_serie * portee,
                            points=portee * (6 * QI_POINTS["lame"] + QI_POINTS["baie"])
                            + QI_POINTS["critique"] * m_serie)
        else:
            garde = self.a("CHS_PAV_1") or any(CHUTE[q].get("serie_garde") for q in self.tombes)
            self.serie = self.serie // 2 if garde else 0
            self.n_rates += 1

    # -------------------------------------------------- un pas
    def pas(self):
        dt = DT
        self.t += dt
        self.temps_act[self.act] = self.temps_act.get(self.act, 0.0) + dt
        self.iem_tick(dt)
        self.robots(dt)
        if self.act in ("trajet", "borne", "pause", "chasse", "iem", "voyage", "objectif", "coeur", "scene"):
            self.minuteur -= dt
            if self.act in ("trajet", "borne") and not self.vendu and self.minuteur <= self.trajet_total / 2:
                self.vendu = True
                self.magasin()
            if self.minuteur > 0:
                return self._fin_pas()
            act, suite = self.act, self.suite
            self.act, self.suite = "casse", None
            if act == "chasse":
                self.fin_chasse()
            elif act == "iem":
                self.mortes += self.rangees_iem() * BAIES_PAR_RANGEE
            elif act == "objectif" and suite == "secteur":
                self.secteur_suivant()
            elif act == "coeur":
                z = self.zone()
                _, part = self.ramassage()
                v = z["coeur"]["prime_baies"] * self.valeur_baie() * part
                self.encaisser(v, 0.0, direct=True)
                self.n_crits += 1
                self.act, self.minuteur, self.suite = "scene", SCENES["chute_s"], "chute"
            elif act == "scene" and suite == "chute":
                self.chute_zone()
            elif act == "voyage":
                self.entrer_zone_suivante()
            return self._fin_pas()
        if self.fin is not None:
            return self._fin_pas()
        if self.act == "verrou":
            v = PAR_ID[self.suite]
            if self.a(v["id"]):
                self.act, self.minuteur, self.suite = "objectif", SCENES["secteur_s"], "secteur"
                return self._fin_pas()
            self.attente += dt
            if self.argent + self.sac_val >= self.cout(v) and self.t - self.dernier_magasin > 10:
                self.partir_magasin()
                return self._fin_pas()
            self._casser(dt, sans_jauge=True)
            if self.act == "casse":
                self.act = "verrou"
            return self._fin_pas()
        if not self.dans_zone:
            b = self.badge_suivant()
            if b is None or self.a(b):
                self.act, self.minuteur = "voyage", SCENES["voyage_s"]
                return self._fin_pas()
            if self.prerequis_ok(PAR_ID[b]) and self.argent + self.sac_val >= self.cout(PAR_ID[b]):
                self.partir_magasin()
                return self._fin_pas()
            self.attente += dt
            self._casser(dt, hall_tombe=True)
            return self._fin_pas()
        z = self.zone()
        self.offre_t -= dt
        if self.offre_t <= 0:
            self.offre_t += OFFRES["intervalle_s"]
            self.offre()
            if self.act != "casse":
                return self._fin_pas()
        if self.iem >= 1 and self.mortes < 1 and z["type"] == "quartier":
            self.iem -= 1
            self.act, self.minuteur = "iem", OUTILS["iem"]["lancer_s"]
            return self._fin_pas()
        if self.P["chasse_active"] and self.cpt_chasse >= CHASSE["intervalle_s"]:
            self.cpt_chasse -= CHASSE["intervalle_s"]
            self.act, self.minuteur = "chasse", self.temps_chasse()
            return self._fin_pas()
        self._casser(dt)
        return self._fin_pas()

    def _casser(self, dt, sans_jauge=False, hall_tombe=False):
        temps = dt * (1 - self.P["distraction"])
        if self.dette_s > 0:
            d = min(self.dette_s, temps)
            self.dette_s -= d
            temps -= d
        if temps <= 0:
            return
        if hall_tombe:
            der = [st for st in self.zone_stats if st.get("chute") is not None]
            za = self.zones[der[-1]["idx"]]
            s = len(za["rangees"]) - 1
            tb, o, hp = self.temps_baie(morte=True, z=za, s=s, reste=NOIR_RESTE)
            morte, zr, sr = True, za, s
        else:
            morte = self.mortes >= 1
            tb, o, hp = self.temps_baie(morte=morte)
            zr, sr = None, None
        baies = temps / tb
        plein = False
        act0 = self.act
        if not self.a("TUB_3"):
            _, part = self.ramassage()
            kg1 = (zr or self.zone())["kg_baie"] * part
            place = max(0.0, (self.capacite() - self.sac_kg) / max(1e-9, kg1))
            if baies >= place:
                baies, plein = place, True
        self.recolter(baies, z=zr, s=sr)
        self.baies_joueur += baies
        if hall_tombe:
            self.points_qi(baies * 6 * QI_POINTS["lame"])
        else:
            if morte:
                self.mortes = max(0.0, self.mortes - baies)
            if not sans_jauge:
                self.progresser(baies)
            self.cpt_chasse += dt
        if self.act != act0:
            return
        if plein:
            self.partir_magasin()
            return
        if self.act not in ("casse", "verrou"):
            return
        if self.t - self.dernier_magasin >= 45:
            c = self.cible_achat()
            if c is not None and self.argent + self.sac_val >= c:
                self.partir_magasin()

    def _fin_pas(self):
        self.maj_qi()
        cle = f"qi_{self.tier()}"
        if cle not in self.jalons:
            self.jalons[cle] = self.t
        self.gains.append(self.gain_pas)
        self.gains_total += self.gain_pas
        self.gain_pas = 0.0
        self.argent_max = max(self.argent_max, self.argent + self.sac_val)
        if (int(self.t) % 10 == 0 and self.t > 90 and self.fin is None
                and self.act not in ("scene", "voyage", "coeur", "pause")):
            self.vue.append((self.t, self.eta_vue()))

    def jouer(self, t_max=9 * 3600):
        while self.t < t_max:
            self.pas()
            if self.fin is not None and self.t >= self.fin:
                self.jalons["fin"] = self.t
                break
        return self

    # -------------------------------------------------- mesures
    def revenu_par_minute(self):
        n = int(60 / DT)
        return [sum(self.gains[i:i + n]) for i in range(0, len(self.gains), n)]

    def ecarts(self):
        fin = self.jalons.get("descente", self.t)
        ts = [0.0] + [t for t, i, c in self.liste if t <= fin and i != "FIN_CALC"]
        return [b - a for a, b in zip(ts, ts[1:])]


# ============================================================ cibles
def chute_rang(P, k):
    """Heure de chute du k-ième quartier attaqué (1 à 5)."""
    for st in P.zone_stats:
        z = P.zones[st["idx"]]
        if z["type"] == "quartier" and z["rang"] == k:
            return st.get("chute")
    return None


def chute_niveau(P, k):
    for st in P.zone_stats:
        z = P.zones[st["idx"]]
        if z["type"] == "niveau" and z["niveau"] == k:
            return st.get("chute")
    return None


def jalons_profil(P):
    return [
        ("Première vente au revendeur", P.jalons.get("premiere_vente"), ""),
        ("Extincteur (palier 2), premier nouvel outil", P.jalons.get("outil_extincteur"), "< 15 min"),
        ("Hache (palier 3) : fin de la tranche v0.1", P.jalons.get("outil_hache"), "25 à 40 min"),
        ("Chute du Hall Général", P.zone_stats[0].get("chute"), "40 min environ"),
        ("Chute du 1er quartier", chute_rang(P, 1), "+45 min environ"),
        ("Masse (palier 4)", P.jalons.get("outil_masse"), "après le 1er quartier"),
        ("Niveau -1 terminé", chute_niveau(P, 1), ""),
        ("Chute du 2e quartier", chute_rang(P, 2), "+45 min environ"),
        ("Robots retournés (palier 5)", P.jalons.get("outil_robots"), "2 h environ"),
        ("Niveau -2 terminé", chute_niveau(P, 2), ""),
        ("Chute du 3e quartier", chute_rang(P, 3), "+45 min environ"),
        ("Grenades IEM (palier 6)", P.jalons.get("outil_iem"), "après le 3e quartier"),
        ("Niveau -3 terminé", chute_niveau(P, 3), ""),
        ("Chute du 4e quartier", chute_rang(P, 4), "+45 min environ"),
        ("Niveau -4 terminé", chute_niveau(P, 4), ""),
        ("Chute du 5e quartier : descente vers la salle zéro", P.jalons.get("descente"), "4 h environ"),
        ("Salle zéro", P.jalons.get("salle_zero"), ""),
        ("Fin principale", P.jalons.get("fin"), "4 à 6 h"),
    ]


def jouer(profil="moyen", ordre=None, options=None):
    return Partie(profil, ordre=ordre, options=options).jouer()


def inversions_de_prix(P):
    """Niveaux d'une même piste moins chers que le niveau précédent (prix vus par la partie P)."""
    out = []
    pistes = {}
    for u in CATALOGUE:
        pistes.setdefault(u["piste"], []).append(u)
    for pid, us in pistes.items():
        if pid in ("OUT", "BAD_Q", "BAD_N"):
            continue
        us = sorted(us, key=lambda u: u["niveau"])
        for a, b in zip(us, us[1:]):
            if P.cout(b) < P.cout(a):
                out.append(f"{b['id']} ({affiche(P.cout(b))}) < {a['id']} ({affiche(P.cout(a))})")
    return out


def controles(P):
    """Liste (cible, valeur, ok) pour un profil."""
    m = lambda t: t / 60 if t is not None else 1e9
    e = P.ecarts()
    vue = [v for t, v in P.vue]
    out = []
    out.append(("Extincteur avant 15 min", hm(P.jalons.get("outil_extincteur")),
                m(P.jalons.get("outil_extincteur")) < 15))
    out.append(("Fin entre 4 et 6 h", hm(P.jalons.get("fin")), 240 <= m(P.jalons.get("fin")) <= 360))
    out.append(("Écart max entre deux achats <= 3 min", f"{_v(max(e) / 60, 1)} min", max(e) <= 180))
    out.append(("Achat en vue <= 3 min", f"{_v(max(vue), 1)} min", max(vue) <= 3.0))
    part = sum(1 for v in vue if v <= 3.0) / len(vue)
    out.append(("Achat en vue <= 3 min au moins 90 % du temps", f"{100 * part:.0f} %", part >= 0.90))
    inv = inversions_de_prix(P)
    out.append(("Prix croissants dans chaque piste", "; ".join(inv) or "aucune inversion", not inv))
    return out


# ============================================================ calibrage
CIBLES_DUREE = {"hall": 38.0, "quartier": 38.5, "niveau": 6.0}


def fenetres_ere(P):
    """Fenêtres de temps (s) de chaque ère dans une partie : secteurs du Hall, puis chaque quartier avec le
    niveau du dessous qui le précède."""
    st = P.zone_stats
    h = st[0]
    s1 = P.jalons.get("secteur_0_0", h.get("chute"))
    s2 = P.jalons.get("secteur_0_1", h.get("chute"))
    out = {"h1": (0.0, s1), "h2": (s1, s2), "h3": (s2, h["chute"])}
    debut = h["chute"]
    for x in st[1:]:
        z = P.zones[x["idx"]]
        if z["type"] == "quartier" and x.get("chute"):
            m = (debut + x["chute"]) / 2
            out[f"q{z['rang']}a"] = (debut, m)
            out[f"q{z['rang']}b"] = (m, x["chute"])
            debut = x["chute"]
    return out


def revenu_fenetre(P, a, b):
    i, j = int(a / DT), max(int(a / DT) + 1, int(b / DT))
    g = P.gains[i:j]
    return sum(g) / (len(g) * DT) * 60 if g else 0.0


def calibrer(iterations=12, bavard=True):
    """Ajuste ensemble les rangées par secteur (durées visées du profil moyen), l'indice de prix de chaque
    ère (le revenu moyen mesuré pendant l'ère) et le P0 du QI de chaque étape (70 % de l'écart consommé au
    moment du cœur). Les valeurs trouvées sont à recopier en tête de fichier."""
    for it in range(iterations):
        P = jouer("moyen")
        amort = 0.6 if it < iterations - 4 else 0.35
        for st in P.zone_stats:
            if st.get("chute") is None:
                continue
            z = P.zones[st["idx"]]
            reel = (st["chute"] - st["entree"]) / 60
            cible = CIBLES_DUREE[z["type"]]
            fixe = 2.5 if z["type"] != "niveau" else 0.6
            f = ((cible - fixe) / max(0.5, reel - fixe)) ** amort
            if z["type"] == "hall":
                t1 = (P.jalons.get("secteur_0_0", st["chute"]) - st["entree"]) / 60
                f = ((cible - fixe - t1) / max(0.5, reel - fixe - t1)) ** amort
                HALL["rangees"] = HALL["rangees"][:1] + [max(2, round(r * f)) for r in HALL["rangees"][1:]]
            elif z["type"] == "quartier":
                R = RANGS[z["rang"] - 1]
                R["rangees"] = [max(2, round(r * f)) for r in R["rangees"]]
            else:
                N = NIVEAUX[z["niveau"] - 1]
                N["rangees"] = [max(2, round(r * f)) for r in N["rangees"]]
        for e, (a, b) in fenetres_ere(P).items():
            r = revenu_fenetre(P, a, b)
            if r > 0:
                ERE[e] = float(nice(ERE[e] ** amort * r ** (1 - amort) if it else r))
        for e in range(6):
            x = P.pts_chute[e]
            if x:
                QI_P0[e] = int(nice(x / -math.log(1 - QI_PART_ATTENDUE)))
        _appliquer_prix(CATALOGUE)
        if bavard:
            print(f"  essai {it + 1:2d} : fin {hm(P.jalons.get('fin'))}, hache {hm(P.jalons.get('outil_hache'))}, "
                  f"Hall {HALL['rangees']}, rangs {[R['rangees'][0] for R in RANGS]}, "
                  f"niveaux {[N['rangees'][0] for N in NIVEAUX]}")
            print(f"            ERE {ERE}")
            print(f"            P0 {QI_P0}")
    return P


# ============================================================ rapport
def md(entetes, lignes):
    out = ["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in lignes]
    return "\n".join(out)


def nom_zone(P, st):
    z = P.zones[st["idx"]]
    return z["fr"]


def table_jalons(profils):
    jl = {k: jalons_profil(P) for k, P in profils.items()}
    lignes = []
    for i in range(len(jl["moyen"])):
        lignes.append([jl["moyen"][i][0]] + [hm(jl[k][i][1]) for k in profils] + [jl["moyen"][i][2]])
    return md(["Jalon"] + [PROFILS[k]["fr"] for k in profils] + ["Cible"], lignes)


def table_mesures(profils):
    L = []
    for k, P in profils.items():
        e = P.ecarts()
        vue = [v for t, v in P.vue]
        L.append((PROFILS[k]["fr"], len([x for x in P.liste if x[1] != "FIN_CALC"]), _v(max(e) / 60, 1),
                  sum(1 for x in e if x > 180), _v(max(vue), 1), f"{100 * sum(1 for v in vue if v > 3) / len(vue):.1f} %",
                  f"{sum(1 for o in P.offres if o[3])} / {len(P.offres)}", P.compromission,
                  f"{100 * P.temps_act.get('chasse', 0) / P.t:.0f} %", f"{100 * P.gain_crit / P.gains_total:.0f} %",
                  f"{100 * P.gain_robots / P.gains_total:.0f} %", f"{100 * P.gain_offres / P.gains_total:.1f} %",
                  entier(P.gains_total), entier(P.argent_max), P.serie_max))
    return md(["Profil", "Achats", "Écart max (min)", "Écarts > 3 min", "Achat en vue, max (min)",
               "Temps où l'achat en vue > 3 min", "Offres acceptées", "Compromission", "Temps de chasse",
               "Part des critiques", "Part des robots", "Part des offres", "Gains totaux (cr)",
               "Argent max (cr)", "Série max"], L)


def table_zones(P):
    L = []
    for st in P.zone_stats:
        z = P.zones[st["idx"]]
        d = (st["chute"] - st["entree"]) / 60 if st.get("chute") else None
        nb = sum(z["jauge"])
        L.append((z["fr"], hm(st["entree"]), hm(st.get("chute")), f"{d:.0f} min" if d else "-",
                  f"{sum(z['rangees'])} ({entier(nb)})", OUTILS[st["outil"]]["fr"],
                  f"{_v(st['coups_entree'], 1)} → {_v(st.get('coups_sortie', 0), 1)}",
                  affiche(st["valeur_baie"]), _v(st["kg_baie"], 1), f"{100 * st.get('robots', 0):.0f} %",
                  entier(st.get("qi_apres", 0))))
    return md(["Zone", "Entrée", "Chute", "Durée", "Rangées (baies)", "Outil à l'entrée",
               "Coups par baie (entrée → sortie)", "Valeur d'une baie à l'entrée (cr)", "kg par baie",
               "Baies des robots", "QI après"], L)


def table_qi(P):
    noms = ["Hall Général", "1er quartier", "-1 et 2e quartier", "-2 et 3e quartier", "-3 et 4e quartier",
            "-4 et 5e quartier"]
    L = []
    for e in range(6):
        hi, lo = QI_JALONS[e], QI_JALONS[e + 1]
        ecart, p0 = hi - lo, QI_P0[e]
        x = P.pts_chute[e] or 0.0
        reste = max(1 - QI_PART_TRAVAIL, math.exp(-x / p0))
        L.append((noms[e], f"{entier(hi)} → {entier(lo)}", entier(p0), entier(x), f"{100 * (1 - reste):.0f} %",
                  f"-{sig2(ecart / p0)}", f"-{sig2(ecart / p0 * reste)}",
                  f"-{sig2(ecart / p0 * QI_POINTS['critique'])}", f"-{sig2(ecart * reste)}"))
    return md(["Étape", "QI (début → jalon)", "P0 (points)", "Points au cœur (moyen)", "Écart consommé avant le cœur",
               "« -N QI » 1re lame", "« -N QI » dernière lame", "1er critique de l'étape (sans série)",
               "Chute du cœur"], L)


def table_visage(P):
    L = []
    for i, fr, en, seuil in PALIERS_QI:
        L.append((fr, f"> {entier(seuil)}" if seuil >= 0 else "≤ 40", hm(P.jalons.get(f"qi_{i}"))))
    return md(["Visage", "QI", "Atteint à"], L)


def table_activites(P):
    noms = {"casse": "Casser et ramasser", "chasse": "Chasser la pensée", "trajet": "Allers-retours au revendeur",
            "borne": "Bornes d'achat", "pause": "Pauses promises à RITA", "objectif": "Armoires et faisceaux",
            "coeur": "Cœurs", "scene": "Scènes de chute", "voyage": "Monte-charge", "iem": "Lancers d'IEM",
            "verrou": "Attente d'un outil (barricade)"}
    return md(["Activité", "Minutes", "Part"],
              [(noms.get(k, k), f"{v / 60:.0f}", f"{100 * v / P.t:.0f} %")
               for k, v in sorted(P.temps_act.items(), key=lambda x: -x[1])])


def courbes(P, pas_min=15):
    rpm = P.revenu_par_minute()
    fin = P.jalons.get("descente", P.t)
    ach = [(t, i, c) for t, i, c in P.liste if i != "FIN_CALC"]
    L = []
    for a in range(0, int(P.t / 60) + 1, pas_min):
        b = a + pas_min
        seg = rpm[a:b]
        rev = sum(seg) / len(seg) if seg else 0
        ts = [t / 60 for t, i, c in ach if a <= t / 60 < b and t <= fin]
        prev = [t / 60 for t, i, c in ach if t / 60 < a]
        pts = ([prev[-1]] if prev else [0.0]) + ts
        ec = [y - x for x, y in zip(pts, pts[1:])]
        vue = [v for t, v in P.vue if a <= t / 60 < b]
        L.append((f"{a}-{b} min", affiche(rev), len(ts), _v(sum(ec) / len(ec), 1) if ec else "-",
                  _v(max(ec), 1) if ec else "-", _v(max(vue), 1) if vue else "-"))
    return L


def table_courbes(P, pas_min=15):
    return md(["Tranche", "Revenu moyen (cr/min)", "Achats", "Temps moyen entre deux achats (min)",
               "Temps max entre deux achats (min)", "Achat en vue, max (min)"], courbes(P, pas_min))


def table_paliers(P):
    ordre = ["clavier", "extincteur", "hache", "masse", "robots", "iem"]
    ts = [0.0] + [P.jalons.get(f"outil_{o}") for o in ordre[1:]]
    fin = P.jalons.get("fin", P.t)
    L = []
    for k, o in enumerate(ordre):
        t0 = ts[k]
        t1 = next((x for x in ts[k + 1:] if x is not None), fin) if t0 is not None else None
        n = len([1 for t, i, c in P.liste if t0 is not None and t0 <= t < t1 and i != "FIN_CALC"]) if t0 is not None \
            else 0
        L.append((f"{OUTILS[o]['palier']}. {OUTILS[o]['fr']}", hm(t0), f"{(t1 - t0) / 60:.0f} min" if t0 is not None
                  else "-", n))
    return md(["Palier", "Obtenu à", "Durée avant le palier suivant", "Achats pendant ce palier"], L)


def table_offres(P):
    L = []
    noms = {"pot": "Pot-de-vin (pause)", "epargne": "Épargne (rangée réservée)", "troc": "Troc (objet contre pause)"}
    for typ in ("pot", "epargne", "troc"):
        o = [x for x in P.offres if x[1] == typ]
        if not o:
            continue
        m = [x[2] for x in o]
        L.append((noms[typ], len(o), sum(1 for x in o if x[3]), f"{affiche(min(m))} à {affiche(max(m))}"))
    return md(["Type", "Offertes", "Acceptées", "Montants (cr)"], L)


def table_catalogue(P_moyen):
    ach = {i: t for t, i, c in P_moyen.liste}
    L = []
    for u in CATALOGUE:
        c = P_moyen.cout(u)
        L.append((u["id"], u["fr"], u["cat"], u["palier"] or "-", affiche(c) + ("*" if u["indexe"] else ""),
                  ", ".join(traduire_prerequis(x) for x in u["pre"]) or "-", hm(ach.get(u["id"])), u["txt"]))
    return md(["Id", "Nom", "Catégorie", "Palier", "Coût (cr)", "Prérequis", "Achat (moyen)", "Effet"], L)


def traduire_prerequis(x):
    if x.startswith("hall:"):
        _, s, f = x.split(":")
        if float(f) >= 1:
            return f"{int(s) + 1}e secteur du Hall éteint" if int(s) else "1er secteur du Hall éteint"
        return f"{float(f) * 100:.0f} % du {int(s) + 1}{'er' if int(s) == 0 else 'e'} secteur du Hall"
    if x == "chute:hall":
        return "chute du Hall Général"
    if x.startswith("chute:"):
        return f"chute de la {QUARTIERS[x[6:]]['fr']}" if x[6:] in ("vision", "memoire", "voix", "energie") \
            else f"chute du {QUARTIERS[x[6:]]['fr']}"
    if x.startswith("tombes:"):
        n = int(x[7:])
        return "1 quartier tombé" if n == 1 else f"{n} quartiers tombés"
    return x


def variantes():
    base = jouer("moyen")
    fb = base.jalons["fin"]
    res = [("Référence (moyen, ordre par défaut)", base)]
    essais = [
        ("Ne chasse jamais la pensée", {"chasse_active": False}),
        ("Accepte une offre sur trois", {"pots": 1 / 3}),
        ("Accepte toutes les offres", {"pots": 1.0}),
        ("N'épargne jamais (achète le moins cher d'abord)", {"epargne_min": 0.0}),
        ("Garde tout pour l'outil ou le badge suivant dès qu'il est à moins de 10 min",
         {"epargne_min": 10.0, "epargne_stricte": True}),
        ("Un seul achat par passage chez le revendeur", {"achats_par_visite": 1}),
        ("Saute les niveaux du dessous", {"sans_niveaux": True}),
    ]
    for nom, opt in essais:
        res.append((nom, jouer("moyen", options=opt)))
    L = []
    for nom, P in res:
        f = P.jalons.get("fin")
        L.append((nom, hm(f), f"{100 * (f - fb) / fb:+.1f} %" if f else "-", hm(P.jalons.get("outil_hache")),
                  sum(1 for o in P.offres if o[3]), P.compromission, entier(P.gains_total)))
    return md(["Stratégie", "Fin", "Écart", "Hache", "Offres acceptées", "Compromission", "Gains totaux (cr)"], L)


def ordres(profil="moyen"):
    out = []
    for o in itertools.permutations(ORDRE_DEFAUT):
        P = jouer(profil, ordre=list(o))
        out.append((P.jalons.get("fin", P.t), o, P.jalons.get("outil_robots")))
    out.sort()
    return out


def table_ordres(profil):
    o = ordres(profil)
    fins = [x[0] for x in o]
    med = fins[len(fins) // 2]
    txt = [f"Fin la plus rapide {hm(fins[0])}, médiane {hm(med)}, la plus lente {hm(fins[-1])} "
           f"(écart {100 * (fins[-1] - fins[0]) / med:.0f} % de la médiane).", ""]
    sel = o[:3] + o[len(o) // 2 - 1:len(o) // 2 + 1] + o[-3:]
    txt.append(md(["Ordre", "Fin", "Robots"], [(" > ".join(QUARTIERS[q]["fr"] for q in x[1]), hm(x[0]), hm(x[2]))
                                              for x in sel]))
    txt.append("")
    for titre, cle in (("Premier quartier", lambda oo: QUARTIERS[oo[0]]["fr"]),
                       ("Rang de la Vision", lambda oo: f"Vision en {oo.index('vision') + 1}{'re' if oo.index('vision') == 0 else 'e'}")):
        grp = {}
        for f, oo, rb in o:
            grp.setdefault(cle(oo), []).append(f)
        txt.append(md([titre, "Fin moyenne", "Meilleure", "Pire"],
                      [(q, hm(sum(v) / len(v)), hm(min(v)), hm(max(v))) for q, v in sorted(grp.items())]))
        txt.append("")
    return "\n".join(txt)


APPORTS = {
    "extincteur": "gèle les baies en surchauffe (sinon contournées) ; ouvre la barricade du 2e secteur",
    "hache": "boîtes de jonction : chasse x0,7 et +8 points de réussite ; arrachage des rangées ; ouvre les "
             "quartiers, où ses 26 PV valent 1,5 fois l'extincteur ; contrepartie : robots réparateurs (8 %)",
    "masse": "onde de choc sur les baies voisines",
}


def table_gain_outils(P):
    L = []
    for o in ("extincteur", "hache", "masse"):
        av, ap = P.gain_outil.get(o, (None, None))
        if av and ap:
            L.append((f"{OUTILS[o]['palier']}. {OUTILS[o]['fr']}", hm(P.jalons.get(f"outil_{o}")),
                      f"{_v(av[1], 1)} → {_v(ap[1], 1)}", f"{_v(av[0], 2)} s → {_v(ap[0], 2)} s",
                      f"x{_v(av[0] / ap[0], 2)}", APPORTS[o]))
    return md(["Palier", "Acheté à", "Coups par baie (avant → après)", "Temps par baie (avant → après)",
               "Baies par minute", "Ce que l'outil apporte en plus"], L)


V01 = ["FIN_CALC", "SAC_1", "CLV_TCH_1", "CLV_TCH_2", "CLV_MEC_1", "AIM_1", "CHS_CAS_1", "OUT_EXT", "EXT_GIV_1",
       "SAC_2", "OUT_HCH"]


V01_ELARGI = V01 + ["CLV_TCH_3", "CLV_MEC_2", "CLV_CAB_1", "EXT_BOU_1", "EXT_BOU_2", "EXT_LAN_1", "CHS_RET_1",
                    "CHS_ECH_1", "CHS_PAV_1"]


def table_v01_restreinte(liste=None):
    liste = liste or V01
    L = []
    for k in PROFILS:
        P = Partie(k, options={"catalogue": set(liste)})
        while P.t < 90 * 60 and "outil_hache" not in P.jalons:
            P.pas()
        fin = P.jalons.get("outil_hache", P.t)
        ts = [0.0] + [t for t, i, c in P.liste if i != "FIN_CALC" and t <= fin]
        e = [b - a for a, b in zip(ts, ts[1:])]
        L.append((PROFILS[k]["fr"], hm(P.jalons.get("outil_extincteur")), hm(P.jalons.get("outil_hache")),
                  len(ts) - 1, _v(max(e) / 60, 1) if e else "-", entier(P.argent)))
    return md(["Profil", "Extincteur", "Hache", "Achats jusqu'à la hache", "Écart max entre deux achats (min)",
               "Argent en poche à la hache (cr)"], L)


def table_v01(profils):
    L = []
    for k, P in profils.items():
        L.append((PROFILS[k]["fr"], hm(P.jalons.get("outil_extincteur")), hm(P.jalons.get("outil_hache")),
                  entier(P.baies_hache or 0),
                  len([1 for t, i, c in P.liste if t <= (P.jalons.get("outil_hache") or 0) and i != "FIN_CALC"]),
                  sum(1 for o in P.offres if o[0] <= (P.jalons.get("outil_hache") or 0))))
    return md(["Profil", "Extincteur", "Hache (3e palier)", "Baies éteintes avant la hache",
               "Achats avant la hache", "Offres reçues avant la hache"], L)


def _f(v):
    if isinstance(v, bool):
        return "vrai" if v else "faux"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if abs(v) >= 1000:
            return f"{v:.0f}"
        t = f"{v:.4g}"
        if "e" in t:
            t = f"{v:.6f}".rstrip("0").rstrip(".")
        return t.replace(".", ",")
    return str(v)


def parametres_so():
    """(asset, champ, type, valeur) : tout ce qui règle l'économie dans Unity."""
    L = []
    for k, b in BUTIN.items():
        L.append((f"Loot_{k}.asset", "prixDeBase", "float", f"{_f(b['prix'])} cr/{'kg' if b['unite'] == 'kg' else 'pièce'}"))
        L.append((f"Loot_{k}.asset", "masseKg", "float", _f(b["kg"])))
    for k, v in PUCES_CHAUDES.items():
        L.append(("DistrictFall_Refroidissement.asset", f"prixPucesChaudes.{k}", "float", _f(v)))
    for k, e in ELEMENTS.items():
        L.append(("Bay_Standard.asset", f"{k}.nombre", "int", e["n"]))
        L.append(("Bay_Standard.asset", f"{k}.pv", "float", _f(e["pv"])))
        for it, q in e["butin"].items():
            L.append(("Bay_Standard.asset", f"{k}.butin.{it}", "float", _f(float(q))))
    L.append(("Bay_Standard.asset", "baiesParRangee", "int", BAIES_PAR_RANGEE))
    L.append(("EconomySettings.asset", "profondeurPV", "float", _f(PROF_PV)))
    L.append(("EconomySettings.asset", "profondeurButin", "float", _f(PROF_BUTIN)))
    L.append(("EconomySettings.asset", "deplacementParBaieS", "float", _f(DEPLACEMENT_S)))
    L.append(("EconomySettings.asset", "contournerBaieChaudeS", "float", _f(SAUT_CHAUD_S)))
    L.append(("EconomySettings.asset", "rendementParCranDeChaleur", "float", _f(CHALEUR_RENDEMENT)))
    L.append(("EconomySettings.asset", "pvRestantsRangeeNoire", "float", _f(NOIR_RESTE)))
    L.append(("EconomySettings.asset", "achatBorneS", "float", _f(BORNE_S)))
    for k, v in SCENES.items():
        L.append(("PacingSettings.asset", k, "float", _f(v)))
    for k, v in SALLE_ZERO.items():
        L.append(("RoomZero.asset", k, "float", _f(v)))
    for k in ("pv", "valeur", "trajet_s", "chasse_s"):
        L.append(("Zone_HallGeneral.asset", k, "float", _f(float(HALL[k]))))
    L.append(("Zone_HallGeneral.asset", "rangeesParSecteur[]", "int[]", ", ".join(map(str, HALL["rangees"]))))
    L.append(("Zone_HallGeneral.asset", "paradesS[]", "float[]", " ; ".join(_f(x) for x in HALL["parades_s"])))
    L.append(("Zone_HallGeneral.asset", "partBaiesChaudes[]", "float[]", " ; ".join(_f(x) for x in HALL["chaud"])))
    L.append(("Zone_HallGeneral.asset", "outilRequisParSecteur[]", "string[]",
              ", ".join(x or "-" for x in HALL["verrou"])))
    L.append(("Zone_HallGeneral.asset", "coeur.pvEnBaies", "float", _f(float(HALL["coeur"]["pv_baies"]))))
    L.append(("Zone_HallGeneral.asset", "coeur.primeEnBaies", "float", _f(float(HALL["coeur"]["prime_baies"]))))
    for i, R in enumerate(RANGS, start=1):
        a = f"DistrictRank_{i}.asset"
        for k in ("pv", "valeur", "trajet_s", "chasse_s", "parades_s", "chaud"):
            L.append((a, k, "float", _f(float(R[k]))))
        L.append((a, "rangeesParSecteur[]", "int[]", ", ".join(map(str, R["rangees"]))))
        L.append((a, "coeur.pvEnBaies", "float", _f(float(R["coeur"]["pv_baies"]))))
        L.append((a, "coeur.primeEnBaies", "float", _f(float(R["coeur"]["prime_baies"]))))
    for q, Q in QUARTIERS.items():
        a = f"District_{q}.asset"
        L.append((a, "multPV", "float", _f(Q["pv"])))
        L.append((a, "multValeur", "float", _f(Q["valeur"])))
        for k, f in Q["compo"].items():
            L.append((a, f"compositionButin.{k}", "float", _f(f)))
        for k, f in CHUTE[q].items():
            if k in ("fr", "debloque"):
                continue
            L.append((a, f"chute.{k}", "float" if not isinstance(f, bool) else "bool", _f(f)))
    for i, N in enumerate(NIVEAUX, start=1):
        a = f"Level_{i}.asset"
        for k in ("pv", "valeur", "trajet_s", "chasse_s"):
            L.append((a, k, "float", _f(float(N[k]))))
        L.append((a, "rangees", "int", N["rangees"][0]))
    for k, q in COMPO_NIVEAU.items():
        L.append(("LevelBay_Old.asset", f"composition.{k}", "float", _f(float(q))))
    for o, O in OUTILS.items():
        for k, v in O.items():
            if k in ("fr", "en"):
                continue
            L.append((f"Tool_{o}.asset", k, "int" if isinstance(v, int) else "float", _f(v)))
    for k, v in EFFETS.items():
        if isinstance(v, (list, tuple)):
            L.append(("UpgradeEffects.asset", k, "float[]", " ; ".join(_f(float(x)) for x in v)))
        else:
            L.append(("UpgradeEffects.asset", k, "float", _f(v)))
    L.append(("PickupSettings.asset", "sacKg[]", "int[]", ", ".join(map(str, SACS_KG))))
    L.append(("PickupSettings.asset", "main.secondesParBaie", "float", _f(RAMASSAGE["main"][0])))
    L.append(("PickupSettings.asset", "main.partRamassee", "float", _f(RAMASSAGE["main"][1])))
    for i, (s, p) in enumerate(RAMASSAGE["aimant"], start=1):
        L.append(("PickupSettings.asset", f"aimant{i}.secondesParBaie", "float", _f(s)))
        L.append(("PickupSettings.asset", f"aimant{i}.partRamassee", "float", _f(p)))
        L.append(("PickupSettings.asset", f"aimant{i}.rayonM", "float", _f(RAYON_AIMANT_M[i - 1])))
    for k, v in CHASSE.items():
        L.append(("HuntSettings.asset", k, "float", _f(float(v))))
    L.append(("RitaIQ.asset", "jalons[]", "int[]", ", ".join(map(str, QI_JALONS))))
    L.append(("RitaIQ.asset", "partMaxDuTravail", "float", _f(QI_PART_TRAVAIL)))
    L.append(("RitaIQ.asset", "partAttendueAuCoeur", "float", _f(QI_PART_ATTENDUE)))
    L.append(("RitaIQ.asset", "p0ParEtape[]", "int[]", ", ".join(map(str, QI_P0))))
    for k, v in QI_POINTS.items():
        L.append(("RitaIQ.asset", f"points.{k}", "int", v))
    for i, fr, en, seuil in PALIERS_QI:
        L.append(("RitaIQ.asset", f"palier.{i}.seuil", "int", seuil))
        L.append(("RitaIQ.asset", f"palier.{i}.chasse", "float", _f(QI_CHASSE[i])))
        L.append(("RitaIQ.asset", f"palier.{i}.parades", "float", _f(QI_PARADES[i])))
    for k, v in OFFRES.items():
        if k == "cycle":
            L.append(("RitaOffers.asset", k, "string[]", ", ".join(v)))
        elif k == "points":
            for t, p in v.items():
                L.append(("RitaOffers.asset", f"points.{t}", "int", p))
        else:
            L.append(("RitaOffers.asset", k, "int" if isinstance(v, int) else "float", _f(v)))
    for k, v in ERE.items():
        L.append(("UpgradeCatalog.asset", f"indicePrix.{k}", "float", f"{_f(v)} cr/min"))
    L.append(("UpgradeCatalog.asset", "ameliorations[]", "UpgradeDefinition[]",
              f"{len(CATALOGUE)} entrées (id, nom, catégorie, palier, coût, prérequis, effet) : voir upgrades.csv"))
    return L


def ecrire_csv(chemin, P_moyen):
    ach = {i: t for t, i, c in P_moyen.liste}
    cols = ["identifiant", "nom_fr", "nom_en", "categorie", "palier", "cout_credits", "cout_affiche",
            "prix_indexe", "prerequis", "effet_fr", "effet_en", "achat_profil_moyen"]
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for u in CATALOGUE:
            c = u["cout"]
            w.writerow([u["id"], u["fr"], u["en"], u["cat"], u["palier"], f"{c:g}", affiche(c),
                        "oui" if u["indexe"] else "non",
                        " ; ".join(traduire_prerequis(x) for x in u["pre"]), u["txt"], u["txt_en"],
                        hm(ach.get(u["id"])) if u["id"] in ach else ""])


def rapport(args):
    profils = {k: jouer(k) for k in PROFILS}
    P = profils["moyen"]
    print("# FORCE QUIT : sortie du modèle économique\n")
    print(f"Pas de simulation : {DT:.0f} s. Ordre des quartiers par défaut : "
          f"{' > '.join(QUARTIERS[q]['fr'] for q in ORDRE_DEFAUT)}.\n")
    print("## Jalons des quatre profils\n")
    print(table_jalons(profils))
    print("\n## Contrôles\n")
    L = []
    for k, Pk in profils.items():
        for nom, val, ok in controles(Pk):
            L.append((PROFILS[k]["fr"], nom, val, "oui" if ok else "NON"))
    L.append(("Moyen", "Hache entre 25 et 40 min", hm(P.jalons.get("outil_hache")),
              "oui" if 25 * 60 <= P.jalons.get("outil_hache", 0) <= 40 * 60 else "NON"))
    print(md(["Profil", "Cible", "Valeur", "Tenue"], L))
    print("\n## Mesures par profil\n")
    print(table_mesures(profils))
    print("\n## Tranche v0.1 : de l'intro au 3e palier\n")
    print(table_v01(profils))
    print("\n## Profil moyen : temps par zone\n")
    print(table_zones(P))
    print(f"\n### Tranche v0.1 avec son seul catalogue ({len(V01)} articles)\n")
    print(table_v01_restreinte())
    print(f"\n### Tranche v0.1 avec un catalogue élargi aux articles des secteurs 1 et 2 ({len(V01_ELARGI)} articles)\n")
    print(table_v01_restreinte(V01_ELARGI))
    print("\n## Profil moyen : temps par palier d'outil\n")
    print(table_paliers(P))
    print("\n### Gain de chaque outil de frappe à l'achat (profil moyen)\n")
    print(table_gain_outils(P))
    for k in ("rapide", "lent", "corrompu"):
        print(f"\n### Paliers : profil {PROFILS[k]['fr']}\n")
        print(table_paliers(profils[k]))
    print("\n## QI de RITA\n")
    print(table_qi(P))
    print()
    print(table_visage(P))
    print("\n## Profil moyen : temps par activité\n")
    print(table_activites(P))
    print("\n## Courbes (profil moyen, tranches de 15 min)\n")
    print(table_courbes(P))
    for k in ("rapide", "lent", "corrompu"):
        print(f"\n### Courbes : profil {PROFILS[k]['fr']} (tranches de 30 min)\n")
        print(table_courbes(profils[k], 30))
    print("\n## Offres de RITA\n")
    for k in ("moyen", "corrompu"):
        print(f"\n### {PROFILS[k]['fr']}\n")
        print(table_offres(profils[k]))
    pts = [OFFRES["points"][o[1]] for o in P.offres]
    print(f"\nUne partie moyenne reçoit {len(P.offres)} offres ({sum(pts)} points si toutes étaient acceptées) ; "
          f"le tiers vaut {round(sum(pts) / 3)} points. Compromission du profil « accepte tout » : "
          f"{profils['corrompu'].compromission} points ; réserve à la descente : {profils['corrompu'].reserve} "
          f"rangées.")
    print("\n## Améliorations\n")
    print("* prix indexé : il suit le nombre de quartiers tombés quand l'article se débloque "
          "(valeur affichée : celle de l'ordre par défaut).\n")
    print(table_catalogue(P))
    print("\n## Stratégies alternatives (profil moyen)\n")
    print(variantes())
    if not args.rapide:
        for prof in ("moyen", "corrompu"):
            print(f"\n## Ordre des quartiers : profil {PROFILS[prof]['fr']}, 120 ordres\n")
            print(table_ordres(prof))
    print("\n## Lisibilité des montants\n")
    t100 = next((t for t, i, c in P.liste if c >= 100), None)
    cmax = max(u["cout"] for u in CATALOGUE)
    vals = sorted(o[2] for o in P.offres if o[1] != "troc")
    print(f"- Premier prix de 100 cr ou plus payé à {hm(t100)} ; avant, les prix ont des décimales.")
    print(f"- Prix le plus élevé : {affiche(cmax)} cr ; argent maximal en poche : moyen {entier(P.argent_max)} cr, "
          f"rapide {entier(profils['rapide'].argent_max)} cr ; gains d'une partie : {entier(P.gains_total)} cr.")
    print(f"- Offres d'argent du profil moyen : de {affiche(vals[0])} à {affiche(vals[-1])} cr.")
    print("\n## Paramètres à exposer en ScriptableObjects\n")
    print(md(["Asset", "Champ", "Type", "Valeur"], parametres_so()))
    if args.csv:
        ecrire_csv(args.csv, P)
        print(f"\nCatalogue écrit : {args.csv}")


def main():
    ap = argparse.ArgumentParser(description="FORCE QUIT : modèle économique")
    ap.add_argument("--csv", help="écrit le catalogue des améliorations dans ce fichier")
    ap.add_argument("--rapide", action="store_true", help="saute les 2 x 120 ordres de quartiers")
    ap.add_argument("--verifier", action="store_true", help="contrôle les cibles des quatre profils")
    ap.add_argument("--calibrer", action="store_true", help="propose des tailles de jauge")
    a = ap.parse_args()
    if a.calibrer:
        calibrer()
        return
    if a.verifier:
        ok = True
        for k in PROFILS:
            P = jouer(k)
            for nom, val, bon in controles(P):
                print(f"{PROFILS[k]['fr']:13s} {nom:42s} {val:>10s} {'oui' if bon else 'NON'}")
                ok &= bon
        raise SystemExit(0 if ok else 1)
    rapport(a)


if __name__ == "__main__":
    main()
