# Néon clinique

Un datacenter de nuit, froid comme un bloc opératoire. Des allées de baies qui se perdent dans la brume, des milliers de voyants bleu glacier, et RITA qui flotte au-dessus en hologramme fil de fer. L'intérimaire y entre avec la seule chose chaude du décor : un clavier beige.

Pourquoi ça sert le jeu : le concept est un duel entre une machine immense et un employé minuscule, et le froid contre le chaud le raconte sans un mot. L'ambre n'apparaît que quand le joueur casse quelque chose : étincelles, puces d'or, euros. Dans un clip de cinq secondes ou une miniature Steam, on voit donc le coup et le gain avant de lire un chiffre. Le ton reste drôle grâce à RITA, qui se dégrade à vue d'œil, et aux objets de bureau perdus dans ce décor de science-fiction.

## Palette

| Rôle | Nom | Hex |
|---|---|---|
| Fond, ombres, interstices (jamais de noir pur) | Abysse | `#0B0F16` |
| Baies, structures, acier peint | Acier baie | `#3A4456` |
| Voyants, réglettes, monde de RITA | Bleu glacier | `#7FD3FF` |
| **Accent** : joueur, coups, étincelles, argent | Étincelle ambre | `#FFB347` |
| Clavier et objets de bureau (seule chaleur) | Beige bureau | `#E8E2D2` |
| Gant du joueur, nitrile fluo (famille ambre) | Orange gant | `#F06400` |
| Quartier Vision (cartes graphiques) | Vert calcul | `#3DDC84` |
| Quartier Mémoire (bandothèque, robots) | Ambre bande | `#FFB000` |
| Quartier Refroidissement (tuyaux givrés) | Bleu givre | `#9EE7FF` |
| Quartier Énergie (transformateurs, arcs) | Violet arc | `#A66BFF` |
| Quartier Voix (standard téléphonique) | Rouge ligne | `#FF4757` |

Tons d'appui : sol et caillebotis `#4C5566`, brume `#2C3B4F`, cœur de l'hologramme `#BFEFFF`, lumière des réglettes `#BFD2E6`, poignet tricot du joueur `#24272B`.

Règle d'usage : le bleu glacier appartient à RITA et au bâtiment. L'ambre appartient au joueur et à l'argent : compteur d'euros, bouton « Frapper », prix, étincelles, veste du revendeur, gant du joueur. Une couleur de quartier ne sort jamais de son quartier.

- Le joueur ne porte jamais de bleu ni de violet. L'ancien gant pervenche virait au lilas et se confondait avec le violet Énergie.
- À trancher : l'ambre bande du quartier Mémoire (`#FFB000`) est presque l'ambre joueur (`#FFB347`). Deux sorties possibles, détaillées dans `CRITIQUE.md` :
  - passer Mémoire en orange-rouge de bande magnétique ;
  - ou réserver l'ambre au butin dans ce quartier.

## Matières

- Acier peint semi-mat. Usure claire sur les arêtes, pas de saleté.
- Tôle perforée en quinconce, avec de la lumière derrière les trous.
- Caillebotis laqué très brillant : il reflète les voyants et le butin.
- Verre fumé des portes de baie. Il étoile sous le coup.
- Plastique beige du clavier, légèrement translucide. C'est la seule matière chaude.
- Butin toujours brillant : or, cuivre, circuits verts, éclats de verre.
- Hologramme de RITA : fil de fer additif et points de lumière, jamais de surface pleine.
- Quartiers : givre bosselé, porcelaine vernie, bakélite et laiton, peinture industrielle.

## Lumière

- Nuit froide. Réglettes au plafond, en lignes régulières.
- Tout ce qui émet a un halo. Rien n'est blanc pur.
- Contre-jour dans la brume au bout des allées : le décor se dissout au lieu de buter sur un mur.
- Brume :
  - jamais à moins d'une quinzaine de mètres de l'objectif ;
  - jamais sur le premier tiers de l'image ;
  - teintée glacier, jamais blanc laiteux.
- Les plans se séparent par la lumière, pas par la brume. Quand la brume part de 3 m, toute l'image tombe dans des gris moyens.
- Pas de profondeur de champ en jeu. Dans les planches, f/11, sauf en plan macro.
- Noirs relevés vers l'abysse. On lit toujours les formes dans l'ombre, mais chaque image garde de vrais sombres.
- Une seule source chaude par plan : les étincelles, le butin ou la lampe du revendeur.
- Dans un quartier, sa couleur remplace le glacier sur ce qui brille. Les réglettes restent froides.

## Langage de formes

- Architecture rectiligne, haute et répétitive : baies, allées, grilles, rangées de 1U.
- Le rythme vient de la répétition. Une baie éteinte ou cassée casse le rythme et attire l'œil.
- Les objets de bureau sont les seules formes rondes et chaudes : clavier, post-it, tasse, chaise.
- RITA se simplifie en perdant du QI : visage lisse, polygones, pixels, ASCII, smiley.
- Chaque outil se lit en silhouette : clavier plat, bouteille, hache, masse, robot, grenade.

## Niveau de détail

- PBR semi-réaliste, détail moyen.
- Vrai détail sur les objets héros : clavier, baie frappée, outils, butin, revendeur.
- Le lointain se résume en shader : voyants, perforations, étiquettes, brume.
- Des milliers d'éléments, toujours en instances.

## Typographie

- Inter : phrases et libellés d'interface.
- DejaVu Sans Mono : la machine. RITA, compteurs, QI, prix, enseignes, titres de planche, légendes des touches.
- Fredoka Bold : l'écrit à la main. Post-it, craie, carton du revendeur.
- Enseignes en lettrage modélisé (OUTILLAGE, HALL B).
- Attention : dès qu'on épaissit Inter, Blender perd la barre du « A » et la queue du « Q » (police variable à contours superposés). Tout « QI » et toute capitale épaissie passent en mono. Unity n'a pas ce défaut.
- Blender ignore aussi le crénage des polices : « RITA. » s'écrivait « RIT A. ».
  - `style.KERN` corrige les paires TA, AT, AV, LT, T., P., To… avec `text_obj(..., kerning=True)`.
  - Les post-it l'activent toujours.
  - Jamais sur le mono.

## Interdits

- Pas de lumière chaude hors de l'ambre : pas de bois cosy, pas de lampe douce, pas de plante.
- Pas de noir pur, pas de blanc pur.
- Pas de couleur saturée hors de l'accent et des quartiers.
- Pas de rondeur dans l'architecture.
- Pas de marque, de logo, de fenêtre d'OS reconnaissable, d'assistant trombone, d'emoji.
- Pas de texte minuscule. Une étiquette se lit à la taille d'une miniature.
- Pas de brume qui avale le premier plan.

## Bloc de style Blender

Module : `Tools/Blender/moodboard/A_neon-clinique/style.py`. Chaque scène l'importe.

```python
import style as S
sc = S.setup(samples=48, exposure=0.1)   # EEVEE, AgX Punchy, raytracing, volumes locaux
cam = S.Cam(loc, cible, lens=24)          # cam.at(sx, sy, prof), cam.scr(p) : placement en coordonnées d'écran

# matériaux types
S.m_paint("A_Baie", col=S.C["baie"], wear=0.4)        # acier peint usé
S.m_perforated(glow=S.E["glacier"], glow_s=2.0)       # tôle perforée éclairée par-derrière
S.m_grating()                                         # caillebotis laqué
S.m_glass()                                           # verre fumé
S.m_led_field()                                       # voyants par milliers, aléatoire par instance
S.m_beige()                                           # plastique du clavier
S.m_holo_grid("A_Holo", S.E["holo"], 6.0)             # hologramme fil de fer
S.rack_hero(seed=3, glass=True)                       # baie héros ; S.rack_proto() pour les instances

# lumières
S.area_rect(loc, cible, 0.25, 1.6, 70, S.E["neon"])   # réglette de plafond
S.hall_fog(0.014, pmin, pmax, glow=0.016)             # brume locale qui s'illumine au fond
S.sparks(P, axe, normale)                             # gerbe d'étincelles ambre

# post-traitement
S.post(bloom=0.6, threshold=0.9, lift=0.5, vignette=0.3, dispersion=0.003, streaks=0.2,
       mist=dict(start=300, depth=9000, amount=0.85))
ov = S.Overlay(); ov.text(...); ov.render(propre, sortie)  # calque 2D net, polices exactes
```

- Brume : cubes de volume locaux. Un volume branché sur le monde donne une image noire en EEVEE.
- Encre des post-it : un objet séparé, sans ombre portée. Sinon le biais des cartes d'ombre dessine un texte fantôme sous chaque ligne. En Unity, ce sera un decal ou une texture.
- Joueur : `S.m_glove()`, nitrile orange fluo à picots, et `S.m_cuff()`, poignet tricot. `S.sleeve()` les utilise par défaut.
- Butin : `S.chip_proto(lid=True)` donne une puce à capot doré. Sans capot, les puces se lisent comme des carrés gris.
- Post : noirs relevés vers l'abysse, bloom au seuil 0,9, traînées horizontales seulement sur les étincelles, légère dispersion chromatique, vignette.
- Perspective aérienne par la passe Mist, appliquée à la géométrie seulement : le ciel garde son dégradé.
- Les modèles sont tous faits par script : boîtes, tours (lathe), balayages (sweep), métaballes, instances Geometry Nodes.

## Faisabilité Unity URP

Shaders et effets :

- Acier, verre, caillebotis : URP Lit, et Complex Lit pour le vernis du caillebotis et du clavier.
- Voyants : un Shader Graph en grille UV, avec un hash par instance (GPU instancing). Des milliers de voyants pour le prix d'une texture.
- RITA : Unlit additif, fresnel, lignes de balayage, désintégration par masque de bruit. Les cinq états sont cinq meshes ou un shader à paliers.
- Brume : URP n'a pas de volumétrie native. Brouillard de hauteur en post, cartes de brume douces, et un volume local en raymarching léger pour les plans héros.
- Bloom et Tonemapping par Volume. Une LUT tirée de l'AgX Punchy de Blender garde les couleurs.
- Étincelles : VFX Graph en Stretched Billboard, couleur HDR, additif.
- Arcs : LineRenderer aux points secoués chaque image, avec une lumière qui clignote.
- Vapeur : soft particles.
- Reflets du caillebotis : sondes de réflexion en box projection. Le SSR demande une Renderer Feature (absent d'URP en standard).
- Vitre étoilée : decal plus mesh préfracturé.
- Calque d'interface : UI Toolkit. Polices Inter, DejaVu Sans Mono, Fredoka.

Coût de production des modèles :

- Kit d'allée modulaire (baie héros, baie instanciée, dalle, réglette, chemin de câbles) : 1 à 2 semaines.
- Clavier, six outils, butin : 1 semaine. Ce sont des boîtes, des tours et des balayages.
- RITA et ses cinq états : 1 à 2 semaines.
- Revendeur : 1 semaine plus le rig. Le corps en métaballes doit être remaillé proprement.
  - Il faut d'abord le redessiner : silhouette, attitude, yeux visibles.
  - Le personnage actuel fait jouet gonflé (voir `CRITIQUE.md`).
- Camionnette et parking : 1 semaine. Vallée lointaine : instances et une carte de fond.
- Chaque quartier : 10 à 15 props, environ 1 semaine.

Risques :

- La brume coûte cher en URP. Prévoir les cartes et le brouillard de hauteur dès le départ.
- Trop de bloom donne une bouillie. Seuil haut, et l'ambre réservé au joueur.
- Le froid peut lasser sur la durée. Les quartiers et l'ambre doivent rythmer la partie.
- Jamais de vraies lumières par milliers : tout en émissif, plus quelques lumières clés.
- Deux ou trois lumières ombrées par plan au maximum. 02 sature déjà le buffer d'ombres d'EEVEE.
- Les images ne doivent pas dépendre de la brume volumétrique ni de la profondeur de champ pour séparer les plans. URP n'aura ni l'une ni l'autre gratuitement.
- En vue à la première personne, le clavier doit rester grand dans le cadre, sinon le chaud disparaît.

## Images

- `01_hall.png` : les portes du monte-charge s'ouvrent sur le hall, et RITA flotte au-dessus des allées. La main gantée d'orange tient le clavier et son post-it.
- `02_coup.png` : premier coup de clavier dans la vitre. Elle étoile, Échap et F4 s'envolent, l'ambre jaillit. RITA grimace au fond de l'allée, que la brume ne noie plus.
- `03_rita.png` : les cinq états du visage de RITA, de la haute définition au smiley.
- `04_interface.png` : l'interface en jeu, avec :
  - le compteur d'euros ;
  - la jauge de QI ;
  - « −2 QI » ;
  - le marqueur de pensée ;
  - le pot-de-vin de RITA.
- `05_revendeur.png` : le revendeur vu d'en bas sur le parking, une carte graphique à la main. Derrière lui : la camionnette ouverte, RITA dans le ciel et la vallée des datacenters.
- `06_butin.png` : le butin sur le caillebotis. Une carte graphique posée dans un tas de puces dorées, avec barrettes, cuivre et prix en ambre.
- `07_outils.png` : les six paliers d'outils en vitrine, du clavier offert à la grenade IEM.
- `08_quartiers.png` : les cinq quartiers du cerveau de RITA, chacun dans sa couleur. Une carte graphique éjectée en Vision, des tuyaux blancs de givre en Refroidissement.
- `CRITIQUE.md` : la relecture de la direction, avec les défauts classés, les corrections faites et ce qui reste.
