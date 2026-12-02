# BD saturée

FORCE QUIT en bande dessinée 3D. Des aplats francs, un trait noir épais, une trame de points dans les ombres. Chaque coup de clavier devient une case de BD, avec son onomatopée en volume, ses étoiles et ses débris qui volent.

Pourquoi ça sert le jeu : le concept est un gag (une IA grande comme une ville, vaincue au clavier par un intérimaire), et la BD est la langue du gag. RITA devient un visage de cartoon qu'on lit à 50 m. En clip vertical ou en miniature Steam, les aplats saturés et le trait restent lisibles même tout petits, et chaque impact donne une image arrêtée qu'on a envie de partager.

## Palette

| Rôle | Nom | Hex |
|---|---|---|
| Fonds sombres, ombres profondes, écrans éteints | Nuit | `#1B1F3B` |
| Couleur dominante : baies, salles, panneaux | Bleu électrique | `#2D7FF9` |
| **Accent** : gains, étoiles, lettrage, poignées, gants | Jaune | `#FFD23F` |
| Danger, impact, bouton « Frapper » ; quartier Voix | Rouge alarme | `#EE4266` |
| Peau de RITA, jauge de QI, bouton « Accepter » | Cyan RITA | `#3BCEAC` |
| Bulles, interface, étiquettes, blancs | Blanc papier | `#FFF8EC` |
| Quartier Vision (cartes graphiques) | Vert GPU | `#35D46A` |
| Quartier Mémoire (bandes, bras robots) | Ambre | `#FF9F1C` |
| Quartier Refroidissement (tuyaux givrés) | Bleu givre | `#8EE8FF` |
| Quartier Énergie (transformateurs, arcs) | Violet arc | `#9B5DE5` |

Trait : noir d'encre `#111111`, réservé aux contours et au lettrage. Ce n'est pas une couleur de remplissage.

Chaque couleur a trois tons : lumière, ombre, ombre profonde (`TONES` dans `style.py`). Les ombres glissent vers le bleu-violet, jamais vers le gris.

## Matières

- Aucune texture photo. Trois aplats par matériau, c'est tout.
- Trame de points à 45° dans les ombres, posée en espace écran.
- Métal, verre, plastique laqué : une tache de brillance blanche, dure, sans dégradé.
- Verre : cyan pâle translucide, reflets en barres blanches, fêlures noires épaisses.
- Or et cuivre : jaune et orange francs, plus une étoile scintillante.
- Écrans et LED : aplats émissifs. Le seul halo autorisé est le smiley néon de RITA.
- Sols : caillebotis et carrelage en grille dessinée dans le shader.

## Lumière

- Une seule lumière principale (soleil), ombres nettes.
- Une lumière de bord colorée, calculée dans le shader : jaune, cyan ou couleur du quartier.
- Pas d'éclairage global, pas d'occlusion ambiante, pas de brume volumétrique.
- Brume en 3 ou 4 paliers d'aplats, seulement au loin.
- Fonds en aplats, en rayons ou en bandes de couleur, comme une case de BD.

## Langage de formes

- Trapu, gonflé, arrondi. Baies bombées, poignées énormes, clavier surdimensionné.
- Débris gros et lisibles : une touche garde sa lettre, une puce garde ses pattes.
- Étincelles en étoiles à 4 ou 8 branches. Éclats de verre en triangles nets.
- Bulles et éclats d'impact en étoile irrégulière.
- Onomatopées en volume dans le décor au moment du coup, une par famille de son, jamais deux presque pareilles sur
  le même écran : « CRAC ! » (vitre), « CLAC ! » (cartes), « ZIP ! » (bandes), « PSCHH ! » (givre), « BZZT ! » (arcs),
  « DRING ! » (standard), « CLING ! » (butin). Mots courts : cinq lettres au plus.
- Personnages en grosses formes simples : tête ronde, nez boule, silhouette lisible en ombre chinoise.
- Chaque outil a une silhouette unique, reconnaissable en noir sur blanc.
- La main du joueur montre toujours ses doigts : gant jaune à quatre doigts posés sur l'objet tenu, revers évasé,
  manche bleu nuit à bande claire qui sort par le coin bas droit. Jamais une forme jaune sans doigts au bord du cadre.
- Le décor donne l'échelle de RITA : baies de 2,3 m empilées sur trois étages, passerelles et garde-corps à hauteur
  d'homme, échelles de service. RITA est toujours plus grande que tout ce qui l'entoure.
- Les hachures de sécurité restent un liseré : en grand aplat, elles deviennent la zone la plus contrastée de l'image.

## Niveau de détail

- Peu d'objets, gros, détaillés là où tombe le regard : touches, puces, écrans, visage de RITA.
- Rien de plus petit que 6 px à l'écran en 1080p.
- Trait constant en pixels : 3 à 6 px en 1080p, plus épais pour les objets héros.
- Les salles se répètent : une baie détaillée, instanciée des centaines de fois.

## Typographie

- Fredoka Bold (licence OFL) pour tout : bulles, interface, étiquettes, lettrage.
- Lettrage d'impact modelé en volume, construit pour se lire même jaune sur crème : face jaune cernée d'un trait
  noir, volume cisaillé vers le bas à droite (bloc plein du ton d'ombre de la couleur de flanc, visible de face),
  contour noir autour de toute la silhouette (face et volume), éclat blanc derrière. Lettres espacées d'au moins
  15 % de leur taille, inclinées de 5° au plus, chacune un peu devant la précédente.
- DejaVu Sans Mono pour les afficheurs LED (« QI 14 000 ») et l'écran ASCII.
- Capitales pour les étiquettes et les onomatopées. Casse normale pour les dialogues.
- Textes courts. Un mot d'impact, une phrase de bulle.

## Interdits

- Dégradés lisses, matériaux PBR, textures photo.
- Gris neutres : une ombre est bleu-violet ou elle n'existe pas.
- Brume volumétrique, profondeur de champ, flou de mouvement réaliste.
- Néon partout : l'émissif reste rare.
- Plus d'une lumière principale et d'une lumière de bord.
- Trame sur le visage de RITA et sur l'interface : aplats purs.
- Logos, marques, personnes réelles, interfaces copiées d'un système existant, assistant trombone.
- Emoji.

## Bloc de style Blender

Module commun : `Tools/Blender/moodboard/C_bd-saturee/style.py`, importé par les huit scènes.

```python
import style as st
sc = st.setup(samples=32)        # EEVEE, vue « Standard » (les hex sortent tels quels),
                                 # sans lancer de rayons ni GI, monde noir, filtre 1.0 px
st.set_look(gain=1.0, t1=0.07, t2=0.42, t3=0.9,      # seuils des 3 tons + reflet
            cells=240, dot=0.64, deepdot=0.30,        # trame : 240 cellules en largeur
            rimw=0.62)                                # largeur de la bande de bord
cam = st.camera(pos, cible, lens=27)
st.key_light((0.4, 0.6, -0.7), shadow=True, angle=0.5)   # un soleil, ombre nette
st.rim_light((1.0, 0.3, -0.5), "jaune", width=0.62)      # bord coloré, calculé dans le shader
st.fog(start=8, end=60, bands=4, amount=0.6, c="bleu")   # brume en paliers
m = st.toon("baie", "bleu", rim=1.0, gloss=0.0, dots=1.0)  # 3 tons + trame + bord + brillance
u = st.flat("ecran", "cyan")                                # aplat pur : interface, lettrage, écrans
st.ink(obj, px=4)                # contour : coque inversée (Solidify vers l'extérieur, encre en face arrière)
st.onoma("CRAC !", loc, size=0.06, shear=(0.1, -0.13), face_ink=0.05)  # lettrage d'impact (volume cisaillé, contours à plat)
st.hand_grip(clavier, info, elbow=(1.1, -0.2, 0.6))                    # main gantée, doigts sur les touches, manche vers le coin
st.backdrop("bleu", kind="rays") # fond plat, rayons ou bandes
st.post(bloom=0.0)               # pas d'étalonnage, halo seulement pour les LED
st.render(OUT)
```

- Shader `BD_Toon` : Diffuse → Shader to RGB → luminance → seuils → Base / Ombre / Profond, trame en coordonnées Window, brillance par seuil sur un Glossy, bord par Layer Weight × N·direction, brume par Map Range en paliers, sortie Émission.
- Matériaux types : `toon` (tout le décor), `flat` (interface, bulles, lettrage), `glass` (vitres), `pattern_toon` (grilles, panneau perforé), `led_mat`.
- Briques réutilisables : baie, clavier à touches lisibles, main gantée et manche (`hand_grip`), carte graphique, barrette, puce, cuivre, vitre étoilée, outils, camionnette, revendeur, mur de bandes, bras robot, tuyau givré, transformateur, standard à fiches, onomatopée, bulle, post-it.
- Onomatopées : le volume est l'extrusion de la lettre cisaillée (face avant fixe, face arrière décalée vers le bas à droite) ; le trait autour de la face est la lettre grossie posée juste derrière elle ; le contour extérieur, cinq copies grossies le long du cisaillement, posées derrière le volume. Pas de coque inversée sur les lettres : ses parois avant mangeaient les lettres fines (le I de « CLING »).
- Rendu : 1920×1080, 32 échantillons (16 à 50 % pour les brouillons). 6 à 30 s par image sur M3 (01, avec ses trois étages de baies instanciées, est la plus lourde), 45 s pour la planche 08 (5 vignettes). Moins de 1 Go de RAM.

## Faisabilité Unity 6 URP

Shaders et effets :
- Toon : un Shader Graph Unlit avec lumière personnalisée. Lumière principale + atténuation d'ombre → deux seuils → trois couleurs par matériau. Une passe, coût faible.
- Trame : Screen Position × nombre de cellules, rotation 45°, rayon du point selon la zone d'ombre. Quelques nœuds.
- Lumière de bord : Fresnel × seuil sur N·direction. Direction et couleur en propriétés globales, changées par quartier.
- Contours : coque inversée en seconde passe (Renderer Feature « Render Objects », face avant masquée, extrusion en espace écran pour un trait constant en pixels). Normales lissées à précalculer dans un canal UV à l'import.
- Brume en paliers : posterize de la distance dans le même shader.
- Onomatopées et bulles : maillages exportés depuis Blender, affichés face caméra, animation d'échelle de 0,25 s. Coût négligeable.
- Visage de RITA : formes vectorielles plates sur l'écran rond. Pixels et polygones en textures, ASCII en TextMeshPro mono, smiley néon en émissif + bloom.
- Interface : UI Toolkit ou uGUI, mêmes aplats, contours de 6 px, Fredoka Bold.

Coût de production des modèles :
- Tout est fait de primitives scriptées : cubes biseautés, tubes, profils extrudés, textes extrudés. Pas de sculpt, pas de texture peinte.
- Export FBX après application des modificateurs, sans la coque d'encre (refaite dans Unity).
- Estimation : une demi-journée par objet héros pour passer du script de rendu à l'export propre (pivot, échelle, collision). Les débris se génèrent en lot.

Risques :
- Trame en espace écran : effet « porte de douche » quand la caméra bouge. À tester tôt. Repli : trame ancrée à l'objet, ou trame appliquée en post-traitement sur un masque d'ombre.
- Coque inversée sur les arêtes vives : trous aux coins sans normales lissées. Sur les petits débris, couper le contour au-delà de quelques mètres.
- Le style ne pardonne pas : un seul asset PBR importé casse l'image. Tous les objets doivent passer par le shader toon.
- Une seule lumière : les effets de panne ou d'alarme se font en changeant les couleurs globales, pas avec des lampes.
- Le rouge sert au danger et au quartier Voix : bien séparer les deux par la forme.

## Images

- `01_hall.png` : le seuil du monte-charge, cadre sombre à liseré de hachures ; un canyon de baies sur trois étages, passerelles à garde-corps jaunes, échelles ; au bout, sous le dôme, le visage géant de RITA qui salue ; panneau « QI 14 000 » ; post-it « ÉTEINDRE RITA. » sur le clavier tenu par la main gantée.
- `02_coup.png` : premier coup, le clavier étoile la vitre, les touches volent, « CRAC ! », « −2 QI », RITA vexée au fond ; la main gantée et la manche bleu nuit en bas à droite.
- `03_rita.png` : les cinq têtes de RITA, de QI 14 000 à QI 3 : HD, polygones, pixels, ASCII (un terminal : lignes de code en sourdine, visage en caractères, invite « > _ »), smiley néon (seul halo de la direction).
- `04_interface.png` : interface en jeu, argent et gain, jauge de QI, « −2 QI », offre « Je vous paie 5 € pour arrêter. » dont la bulle pointe vers RITA, rusée et entièrement visible.
- `05_revendeur.png` : Marco et sa camionnette ouverte sur le parking, RITA géante dans le ciel du soir, cours de la barrette en chute.
- `06_butin.png` : le butin sur le caillebotis, cartes graphiques, barrettes, puces aspirées vers le joueur, gains en euros, « CLING ! ».
- `07_outils.png` : les six paliers d'outils au panneau perforé de Marco, numérotés, six silhouettes distinctes.
- `08_quartiers.png` : planche des cinq quartiers en vignettes, chacun avec son onomatopée : Vision « CLAC ! », Mémoire « ZIP ! », Refroidissement « PSCHH ! », Énergie « BZZT ! », Voix « DRING ! ».

La relecture critique de la direction, avec ce qui a été corrigé et ce qui reste, est dans `CRITIQUE.md`.
