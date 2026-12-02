# Beige 1998

Le datacenter de RITA, c'est l'informatique de bureau de 1998 en démesuré. Des baies faites de tours beiges empilées, des écrans cathodiques bombés où vit son visage en phosphore vert, des néons de bureau, de la moquette gris-bleu. L'accent vient de la nappe à carreaux de la pizzeria dont RITA était le répondeur.

Pourquoi ça sert le jeu : le secret de la fin (un répondeur de pizzeria, un PC beige dans la salle zéro) est écrit dans chaque objet, et le joueur le comprend après coup. Le monde se reconnaît en une seconde : tout le monde a vu ces écrans, ces claviers et ces post-its. Dans un clip coupé ou une miniature Steam, les valeurs claires et les grosses formes se lisent tout de suite, et la casse claque d'autant plus sur ce fond calme : plastique qui éclate, touches qui volent, verre bombé qui s'étoile en éclats verts. L'écran cathodique porte aussi la dégradation de RITA sans effet ajouté : haute définition, polygones, gros pixels, ASCII, smiley, c'est ce que sait faire un moniteur de 1998.

## Palette

| Rôle | Nom | Hex |
|---|---|---|
| Matière principale : baies, tours, écrans, clavier | Beige plastique | `#D8CFB8` |
| Ombres du plastique, cadres, touches de fonction | Beige ombré | `#A89F88` |
| Sol : dalles de moquette | Moquette gris-bleu | `#5C6B7A` |
| **Accent** : étiquettes, bandeaux, bouton « Frapper », « −2 QI » | Rouge pizzeria | `#D7263D` |
| Fond des étiquettes et de l'interface, nappe | Blanc nappe | `#F4F1EA` |
| RITA, tous ses écrans, et le quartier Vision (cartes 3D) | Vert phosphore | `#7CFF6B` |
| Quartier Mémoire (bandothèque, terminaux ambre) | Ambre terminal | `#FFB000` |
| Quartier Refroidissement (bonbonnes, givre) | Bleu bonbonne | `#8FD8FF` |
| Quartier Énergie (boule plasma, arcs) | Violet plasma | `#B07CFF` |
| Quartier Voix (voyants du standard) | Rouge voyant | `#FF3B4E` |

Tons d'appui : jaune post-it `#FFE066` (objectif, consignes), lumière des néons `#F4F7E8`, encre de l'interface `#2A2723`, beige jauni `#CFC3A2`, rebond des murs `#B4AD9B`, brume `#DCD3BD`, étincelles `#FFB43A`, afficheurs 7 segments `#FF2A1A`.

Règle d'usage : le vert appartient à RITA. Le rouge appartient à la pizzeria, à l'interface et aux coups. Une couleur de quartier ne sort pas de son quartier ; dans le hall, seul le vert de RITA colore la lumière.

## Matières

- Plastique ABS mat, au grain fin. Il jaunit par plaques, se salit dans les creux et porte des rayures légères. Deux beiges : neuf et jauni, mélangés au hasard dans les baies.
- Verre bombé des écrans : émission phosphore, lignes de balayage, coins arrondis, vignettage et reflet net.
- Moquette en dalles de 50 cm, velours en damier, taches de café. Faux plafond à dalles minérales piquées.
- Damier rouge et blanc imprimé : bandeaux des baies, chants des portes, étiquettes, nappe, boîte à pizza.
- Papier : post-its gondolés, listing à bandes vertes, cartons écrits au feutre.
- Butin toujours brillant : or des puces, cuivre, circuits verts, éclats d'écran phosphorescents.
- Quartiers : givre pailleté, porcelaine vernie, cuivre, bande magnétique brune, bakélite noire des fiches.

## Lumière

- Jour de bureau artificiel. Des rangées de néons blancs un peu verts, et un rebond chaud sur le beige.
- Ombres douces et colorées, jamais bouchées. La brume de poussière fond le bout des allées dans le beige, pas dans le noir.
- Dans le hall, le vert de RITA est la seule grande lumière colorée.
- Dans un quartier, sa couleur prend le relais : voyants, écrans, lampes et brume teintée. Les néons restent blancs pour garder le bureau.
- La casse se lit en lumière : étincelles ambrées, verre vert qui luit, halo du point d'impact.
- Dehors, crépuscule rose et violet. Fenêtres vertes des halls, vapeur rosée des tours de refroidissement.

## Langage de formes

- Boîtes aux angles arrondis et aux gros biseaux, massives, un peu jouet.
- Une baie est un empilement : armoire vitrée, PC de bureau posé dessus, écran bombé ou imprimante à listing.
- Les allées se lisent par la répétition des écrans, des bandeaux à damier et des afficheurs rouges.
- Des câbles spiralés de téléphone partout : clavier, combinés, et le cordon géant de l'écran de RITA.
- Personnages en formes simples et franches. Le revendeur tient en trois signes : casquette, moustache, manteau doublé de barrettes.
- Les six outils se distinguent en silhouette : plaque du clavier, bouteille, hache, masse, robot, grenade.

## Niveau de détail

- Modèles simples mais finis, PBR semi-réaliste.
- Vrai détail sur les objets héros : clavier AZERTY complet avec ses légendes, baie frappée, écrans, outils, butin, revendeur.
- Le reste est peint par shader : moquette, faux plafond, voyants, façades des baies lointaines.
- Les baies en quatre variantes plus une version lointaine, toujours en instances.

## Typographie

- Fredoka Bold : interface, étiquettes, enseignes, post-its, cartons.
- Afficheurs 7 segments : rouges pour les baies et le QI, LCD gris-vert pour la cagnotte.
- DejaVu Sans Mono : ce qu'affichent les écrans de RITA (terminal, ASCII).
- Inter : seulement les petites légendes des touches de clavier, en haut à gauche comme en 1998.
- Interface maison : panneaux beiges à coins très arrondis, contour d'encre épais, ombre portée franche, barre de titre à carreaux de nappe, boutons en touches de clavier, voyant « EN LIGNE ».
- Piège : dans Blender, Inter épaissi perd la barre du « A ». Les libellés passent en Fredoka.

## Interdits

- Pas de noir pur ni d'ombre bouchée. Pas de nuit bleue : c'est la direction A.
- Pas de contour encré sur la 3D ni d'aplats de BD : c'est la direction C. Seule l'interface a un contour.
- Pas de confort : pas de bois, de lampe dorée ni de guirlande. Le chaud vient du plastique et des néons.
- Pas d'écran plat ni de LED blanche moderne. Tout est cathodique, à 7 segments ou à voyant.
- Le damier reste un accent : bandeaux, étiquettes, chants, nappe. Jamais un mur entier.
- Pas de marque, de logo, de fenêtre ou d'invite de commande d'un système connu, de trombone, d'emoji.
- Pas de texte minuscule : une étiquette se lit à la taille d'une miniature.

## Bloc de style Blender

Module : `Tools/Blender/moodboard/B_beige-1998/style.py`. Chaque scène l'importe et se rend par `Tools/Blender/render.sh`.

```python
import style as S
sc = S.setup(samples=48)                  # EEVEE + raytracing, vue Khronos PBR Neutral, look None, ombres 1024
S.world_office("#B4AD9B", 0.1)            # rebond chaud des murs beiges (0,07 a 0,35 selon la scene)
cam = S.Cam(pos, cible, lens=17)          # cam.at(sx, sy, prof) et cam.scr(p) : placement en coordonnees d'ecran

# materiaux types
S.M("beige"), S.M("beige_old"), S.M("beige_shade")      # S.plastic(nom, hex, yellow=, grime=, scratch=) : ABS mat
S.M("carpet"), S.M("ceiling"), S.raised_floor()          # moquette, faux plafond, faux plancher perfore
S.gingham(nom, 0.025, "damier")                          # carreaux de pizzeria (ou "gingham" pour la nappe)
S.rita_screen("hd", lines=150, strength=3.8)             # ecran de RITA : hd, poly, pixels, ascii, smiley, terminal
S.crt_mat(nom, image, cells=(20, 15), levels=3)          # n'importe quelle image en phosphore a gros pixels
S.M("seg_on"), S.bm_seven_seg(bm, "14 000", ...)         # afficheurs rouges
S.glass(), S.frost(), S.jack_panel(), S.led_rand()

# modeles par script
S.hall(), S.baie(), S.crt(), S.keyboard(), S.keycap(), S.postit(), S.troffer(), S.plant(), S.printer()
S.loot_protos(), S.gpu98(), S.ram_stick(), S.floppy(), S.pizza_box(), S.water_cooler(), S.chair()
S.dealer(), S.van(), S.valley(), S.extinguisher(), S.fire_axe(), S.sledgehammer(), S.repair_robot(), S.emp_grenade()
S.glove_hand(), S.work_sleeve(), S.spiral_cord()

# casse
S.glass_fracture(...), S.sparks(...), S.phosphor_shard(...), S.bolt(...), S.steam_puffs(...)

# lumieres
S.lamp_bar(pos, 2.0, 160, "neon")         # neon de bureau (area rectangle)
kit.sun(energy=2.3, color=S.lin("#FFF4DE"))   # zenithale douce a travers le toit
kit.area(..., color=S.lin("#8CFF7A"))      # lueur de RITA ; la couleur du quartier ailleurs
S.haze(0.0035, "#E4DCC6")                 # poussiere de bureau, volume local

# post-traitement et interface
S.post(bloom=0.5, threshold=0.9, vignette=0.22, mist=dict(start=25, depth=170, color=S.lin("#DCD3BD"), amount=0.45))
U = S.UI(); U.window(...); U.keycap(...); U.seg7(...); U.label(...)
S.finish(ui=U)                            # rend la scene, pose le calque d'interface net par-dessus
```

- Brume : cubes de volume locaux, jamais un volume branché sur le monde (image noire dans EEVEE).
- Post : bloom au seuil 0,85 à 1, vignette légère, brume de profondeur beige par la passe Mist.
- Le visage de RITA est pré-rendu en niveaux de gris (cache dans le dossier temporaire), puis converti en phosphore par le shader d'écran.
- L'interface est une seconde scène orthographique en couleurs exactes, posée sur le rendu par ffmpeg.
- Tous les modèles sont faits par script : boîtes biseautées, tours (lathe), balayages, métaballes, instances Geometry Nodes.

## Faisabilité Unity URP

Shaders et effets :

- Plastique : URP Lit, avec une texture de jaunissement et de crasse cuite depuis Blender, ou un Shader Graph à bruit en coordonnées monde.
- Écran cathodique : un Shader Graph émissif. Texture du visage, lignes de balayage, gros pixels (UV arrondis), coins arrondis, vignettage, sur une dalle bombée. Les cinq états de RITA sont cinq textures, ou le visage 3D rendu à basse résolution dans une RenderTexture.
- Afficheurs, voyants, néons : émissif et bloom. L'état allumé ou éteint de chaque baie passe par l'instancing.
- Éclairage d'intérieur clair : lightmaps cuites et Adaptive Probe Volumes. Les scénarios d'éclairage d'Unity 6 font la transition quand une rangée s'éteint.
- Tonemapping Neutral d'URP : il correspond à la vue Khronos PBR Neutral des planches. Bloom par Volume.
- Brume : brouillard URP chaud et quelques cartes douces. Pas besoin de volumétrie.
- Vitre étoilée : decal et mesh préfracturé. Éclats verts et touches : VFX Graph en mesh particles, ou rigidbodies dans la limite de 150 objets.
- Étincelles : VFX Graph en Stretched Billboard additif.
- Arcs et boule plasma : LineRenderer secoué à chaque image et sphère à fresnel. Givre : Shader Graph triplanaire à paillettes.
- Câbles spiralés et bande magnétique : meshes générés le long d'une spline (package Splines).
- Interface : UI Toolkit, panneaux en 9-slice, motif à carreaux en texture, Fredoka SDF, police 7 segments maison.

Coût de production des modèles :

- Kit de baie (armoire, PC, écran ou imprimante, quatre variantes et version lointaine) : 1 semaine, déjà écrit en script.
- Clavier AZERTY, touches détachables, cordon spiralé : 3 à 4 jours.
- Écrans cathodiques en trois tailles et leur shader : 3 jours.
- Six outils : 1 semaine. Butin : 3 à 4 jours.
- RITA et ses cinq états : 1 semaine.
- Revendeur et camionnette : 1 semaine et demie, avec un rig simple. Vallée : instances et une carte de fond.
- Chaque quartier : 10 à 15 props, environ 1 semaine.

Risques :

- Le beige peut paraître terne ou cosy. La casse doit rester très lumineuse et la lumière contrastée.
- Quatre à six heures de beige peuvent lasser. Chaque quartier doit changer la couleur de la lumière, pas seulement les objets.
- Un intérieur clair coûte plus cher à éclairer qu'une nuit. Lightmaps et APV obligatoires, jamais de lumières dynamiques par milliers.
- Le concept prévoyait une palette qui se réchauffe en descendant jusqu'au beige de la salle zéro. Ici, tout est beige : la progression passe par la lumière (néons qui meurent, phosphore qui gagne) et la salle zéro garde le seul PC vraiment allumé.
- Le rétro peut sembler daté à un jeune public. L'humour de RITA et de la signalétique doit rester visible dans chaque plan.

## Images

- `01_hall.png` : le monte-charge s'ouvre sur l'allée de baies beiges. RITA sourit sur un écran géant pendu aux fermes, son QI en afficheur rouge dessous, et son premier sous-titre s'affiche. Clavier en main, post-it de consigne.
- `02_coup.png` : le coup de clavier. La vitre s'étoile, Échap, F4, Suppr, R, Z et E s'envolent dans une gerbe d'étincelles et de puces.
- `03_rita.png` : cinq écrans sur une nappe de pizzeria, de QI 14 000 à QI 3. Plus le QI baisse, plus l'écran est rafistolé : post-it, scotch, fêlures, court-circuit.
- `04_interface.png` : l'interface en jeu. Cagnotte en LCD de calculette, jauge de QI phosphore, « −2 QI », pot-de-vin de RITA avec [Accepter] et [Frapper], objectif sur post-it, outils en touches numérotées.
- `05_revendeur.png` : le revendeur au crépuscule, manteau ouvert doublé de barrettes, camionnette « Pièces d'occasion », vallée de halls et tours de refroidissement.
- `06_butin.png` : le butin au ras du faux plancher. Carte 3D, barrette, puces dorées, cuivre, disquette, touches, bulles de prix et « Ramasser ».
- `07_outils.png` : la vitrine « Prix cassés », dont le S s'est décroché. Six piles de PC, de 1 à 6 boîtiers, du clavier offert à la grenade IEM.
- `08_quartiers.png` : cinq bureaux de 1998 dans cinq couleurs. Mur d'yeux verts et baie de cartes 3D qui éclate, bandothèque ambre, fontaines à eau géantes et tuyau givré qui cède, boule plasma géante, standard à fiches arrachées.
