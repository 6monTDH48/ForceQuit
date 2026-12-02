# Bible artistique de FORCE QUIT

**Statut : définitive (Phase 5, 2 décembre 2026).** Direction B « Beige 1998 », choisie par l'utilisateur. C'est la source de vérité de tous les assets : en cas de désaccord, elle l'emporte sur la fiche `moodboard/B_beige-1998/DIRECTION.md` et sur les planches. La critique détaillée de la direction est dans `moodboard/B_beige-1998/CRITIQUE.md` ; les écarts avec la fiche sont listés en section 17.

## 1. Le style

- L'informatique de bureau de 1998, démesurée : des baies faites de tours beiges, des écrans cathodiques bombés où vit RITA en phosphore vert, des néons, de la moquette gris-bleu.
- Le rouge et blanc de la pizzeria dont RITA était le répondeur signe les coups, l'interface et les étiquettes.
- Un fond clair et calme, pour que la casse éclate : plastique qui saute, touches qui volent, verre qui s'étoile, or qui gicle.

Les piliers :
1. **Lisible en miniature** : grosses formes, valeurs franches, aucun texte minuscule.
2. **La casse est ce qu'il y a de plus lumineux** dans l'image.
3. **Drôle et vivant, jamais cosy** : chaque plan large contient un verbe du jeu (frapper, traquer, ramasser) et des signes de vie (RITA qui parle, voyants, pensée qui file).
4. **Le secret est dans les objets** : tout vient d'un bureau de 1998, jusqu'au PC beige de la salle zéro.

## 2. La palette

| Rôle | Nom | Hex | Constante de `Palette.cs` |
|---|---|---|---|
| Matière principale : baies, tours, écrans, clavier | Beige plastique | `#D8CFB8` | `Plastic` |
| Plastique jauni, mélangé au hasard | Beige jauni | `#CFC3A2` | `PlasticAged` |
| Ombres du plastique, cadres, touches de fonction | Beige ombré | `#A89F88` | `PlasticShade` |
| Sol de l'allée | Moquette gris-bleu | `#5C6B7A` | `Carpet` |
| Fond des étiquettes et de l'interface, nappe | Blanc nappe | `#F4F1EA` | `Tablecloth` |
| Contours et textes de l'interface, sombres du décor | Encre | `#2A2723` | `Ink` |
| Fentes, socles, charpente dans l'ombre | Encre douce | `#3F3B34` | `InkSoft` |
| **Accent** : frapper, refuser, −QI, enseignes | Rouge pizzeria | `#D7263D` | `PizzeriaRed` |
| RITA : visage, écrans, pensée, voyants des baies | Vert phosphore | `#7CFF6B` | `Phosphor` |
| Fond du tube cathodique | Tube éteint | `#0E1A10` | `TubeDark` |
| Compteurs : QI, numéros de baie | Rouge 7 segments | `#FF2A1A` | `SevenSeg` |
| Cagnotte : fond du LCD | LCD | `#B5BE9C` | `Lcd` |
| Argent et gains | Or | `#F2B33D` | `Gold` |
| Objectif, consignes | Jaune post-it | `#FFE066` | `PostIt` |
| Étincelles | Jaune étincelle | `#FFD27A` | `Spark` |
| Lumière des néons | Néon | `#F4F7E8` | `Neon` |
| Rebond des murs, ambiance | Rebond beige | `#B4AD9B` | `Bounce` |
| Brume de poussière | Brume | `#DCD3BD` | `Haze` |
| Circuits imprimés du butin | Vert circuit | `#2E5B3A` | `Circuit` |
| Fils de cuivre du butin | Cuivre | `#C8763E` | `Copper` |
| Manche du joueur | Bleu de travail | `#33476A` | `Workwear` |
| Bande réfléchissante, chromes | Argent | `#E6E2D3` | `Reflective` |

Les quartiers du cerveau de RITA :

| Quartier | Nom | Hex | Constante |
|---|---|---|---|
| Vision (cartes 3D) | Jade | `#2FD6A0` | `Vision` |
| Mémoire (bandothèque, terminaux) | Ambre terminal | `#FFB000` | `Memory` |
| Refroidissement (bonbonnes, givre) | Bleu bonbonne | `#8FD8FF` | `Cooling` |
| Énergie (boule plasma, arcs) | Violet plasma | `#B07CFF` | `Power` |
| Voix (standard à fiches) | Rose voyant | `#FF5A7A` | `Voice` |

Le dehors, au crépuscule :

| Rôle | Nom | Hex | Constante |
|---|---|---|---|
| Ciel au zénith | Violet crépuscule | `#3E3160` | `SkyZenith` |
| Ciel à mi-hauteur | Mauve | `#8A5C86` | `SkyMid` |
| Horizon | Pêche | `#F0A27E` | `SkyHorizon` |
| Lampadaires | Sodium | `#FFB25E` | `Sodium` |
| Vapeur des tours de refroidissement | Vapeur rosée | `#E9B8B0` | `Steam` |
| Brume du dehors | Brume mauve | `#9C7A96` | `HazeOutdoor` |

Les règles :
- **Le vert appartient à RITA.** Dans le hall, aucun vert hors de son visage, de ses écrans, de la pensée et des voyants. Les circuits du butin sont d'un vert sombre de matière, jamais lumineux.
- **Le rouge pizzeria veut dire frapper, refuser, perdre du QI.** Le rouge 7 segments ne sert qu'aux compteurs.
- **Jaune post-it pour les consignes, or pour l'argent, jaune étincelle pour la casse.** Ces trois jaunes ne s'échangent pas.
- **Une couleur de quartier ne sort pas de son quartier.** Dans un quartier : 60 % de beige et de néon blanc, 30 % de la couleur du quartier, 10 % d'accents. Jamais de monochromie.
- **Le damier rouge et blanc est un bandeau** de 6 à 8 cm au plus (chants, étiquettes, barre de titre) : jamais un mur, jamais deux damiers côte à côte, atténué au loin contre le moiré.
- **Les valeurs** : les sombres descendent jusqu'à l'encre, jamais au noir pur. Entre 3 et 8 % des pixels sous 20 % de luminance. Le sujet (RITA, l'impact, la pensée) est toujours la zone la plus contrastée. Contrôle obligatoire en miniature (480 × 270) et en niveaux de gris.
- **L'émission** : un rouge émissif doit rester rouge après le bloom. Les 7 segments et les voyants restent sous une intensité HDR de 2. Seuls les étincelles, l'éclair d'impact et le noyau de la pensée montent jusqu'au blanc.
- **Accessibilité** : la pensée a toujours un noyau blanc ; sa couleur se change dans les options (vert, blanc, jaune, magenta).

## 3. Les matières

| Matière | Aspect | Blender (`style.py`) | Unity URP |
|---|---|---|---|
| Plastique ABS | Mat, grain fin. Jaunit par plaques, crasse dans les creux, rayures légères. Neuf et jauni mélangés au hasard. | `S.plastic(nom, hex, yellow=, grime=, scratch=)`, `S.M("beige")`, `S.M("beige_old")`, `S.M("beige_shade")` | URP Lit, lissé 0,25 à 0,35. Normal map de grain 512 tuilée. Masque de jaunissement et de crasse cuit dans Blender (1024 par objet héros, atlas 2048 partagé par les baies). Teinte par instance entre neuf et jauni. |
| Verre bombé d'écran | Dalle bombée, coins arrondis, reflet net d'un néon, fond du tube très sombre. | `S.rita_screen(mode, lines=, strength=)`, `S.crt_mat(...)` | Shader Graph « CRT » unique (section 7), lissé 0,95. |
| Verre de porte | Incolore, faces visibles, reflets, fissures blanches. Jamais vert. | `S.glass()`, `S.glass_fracture(...)` | URP Lit transparent, lissé 0,9. Décal d'étoile, maillage pré-fracturé en 2 ou 3 variantes. |
| Moquette | Dalles de 60 cm, velours en damier discret, taches de café. Ne vire pas au sarcelle. | `S.M("carpet")` | URP Lit, 1024 tuilée, lissé 0,05. |
| Faux plancher | Dalles beiges perforées, une rangée devant chaque façade. | `S.raised_floor()` | URP Lit, perforations en texture et normal map, 512. |
| Charpente et néons | Charpente beige mate, rangées de néons suspendus. Pas de faux plafond continu dans le hall : il cacherait l'écran géant. | `S.troffer()`, `S.lamp_bar(pos, 2.0, 160, "neon")` | URP Lit ; néons en maillages émissifs (intensité 2 à 3) plus lumières de zone cuites. |
| Damier imprimé | Rouge pizzeria et blanc nappe, carreaux de 1 à 1,5 cm. | `S.gingham(nom, 0.025, "damier")` | Texture 256 tuilée, biais de mip +0,5. |
| Papier | Post-its gondolés, listing à bandes vertes, cartons au feutre. | `S.postit()` | URP Lit, texte rendu dans Blender, plan légèrement courbé. |
| Métal | Acier peint rouge (extincteur, fer de hache), acier forgé (masse), chrome (poignées), laiton (IEM). | matériaux de `style.py` | URP Lit, métallique 0,8 à 1, lissé 0,4 à 0,6, usure par masque. |
| Butin | Or des puces, cuivre, circuit vert sombre, éclats d'écran phosphorescents. Toujours plus brillant que son support. | `S.loot_protos()`, `S.gpu98()`, `S.ram_stick()`, `S.floppy()` | URP Lit métallique, lissé 0,7 à 0,85, léger liseré émissif. Éclats d'écran émissifs. |
| Fibre de verre | Manches d'outils, gris encre avec une bande de prise crème. | — | URP Lit, lissé 0,45. |
| Bois | Seulement pour le matériel utilitaire usé (palettes du parking, manche de départ de la masse) : gris, délavé, jamais verni ni chaud. | — | URP Lit, lissé 0,15. |

## 4. La lumière

| Lieu | Lumière | Couleur dominante |
|---|---|---|
| Hall Général | Rangées de néons blancs suspendus sous une charpente beige, rebond chaud sur le beige, une lumière zénithale douce par la verrière. Ombres douces et colorées, jamais bouchées. | Le vert de RITA (écran géant, écrans d'accueil, pensée) est la seule grande lumière colorée. |
| Variété du hall | Bloc sud clair ; barricade en surchauffe (voyants rouges, lueur orangée, vapeur) ; bloc nord blindé aux néons qui grésillent ; rangées éteintes (néons coupés, voyants morts) ; lueur rose du crépuscule par la verrière ; sol couvert d'or et de verre au fil de la partie. | Néon blanc, plus les touches ci-contre. |
| Local technique | Un néon qui clignote, des tableaux électriques, plus sombre que le hall. | Néon, rouge des voyants. |
| Verrière sur la vallée | Contre-jour du crépuscule. | Pêche et violet. |
| Parking | Ciel du crépuscule, lampadaires au sodium, néon de la trappe de la camionnette. Les fenêtres des halls sont vertes. Le premier plan garde ses couleurs propres. | Sodium et mauve. |
| Menu principal | L'allée de l'intro, RITA en grand, néons qui respirent lentement, profondeur de champ. | Néon et vert de RITA. |
| Quartiers (après la v0.1) | Les néons restent blancs ; voyants, écrans, lampes et brume prennent la couleur du quartier, selon la règle 60/30/10. | Couleur du quartier. |
| Niveaux du dessous et salle zéro | Les néons meurent, le phosphore gagne. La salle zéro garde le seul PC vraiment allumé. | Vert de RITA, puis beige. |

La mise en œuvre dans URP :
- **Rendu** : Forward+, Linear, HDR, SMAA en qualité haute.
- **Lumière directe** : une lumière directionnelle douce (la verrière), ombres en 2048, 3 cascades, 60 m. Au plus 8 lumières temps réel visibles : impacts, écran de RITA près du joueur, pensée.
- **Lumière indirecte** : tout en Adaptive Probe Volumes, avec une densité de 1 m près des allées jouables et de 3 m ailleurs. Les néons et les écrans comptent comme lumières cuites et surfaces émissives.
- **Scénarios d'éclairage** : deux scénarios d'APV, « hall allumé » et « hall éteint », mélangés selon la part de rangées encore allumées. Ce mélange vaut pour tout le hall : une rangée qui s'éteint se lit par ses néons coupés, ses voyants morts et une lumière temps réel d'allée qui baisse.
- **Lightmaps** : jamais dans le hall, car elles ne suivent pas le mélange des scénarios. Elles sont permises au parking et dans le monte-charge.
- **Reflection probes** : une boîte cuite par bloc de rangées, une au parking.
- **Brouillard** : exponentiel au carré. Hall : densité 0,006, couleur Brume `#DCD3BD`. Parking : densité 0,004, couleur Brume mauve `#9C7A96`.
- **Global Volume du hall**, valeurs de départ à étalonner :

| Effet | Réglage |
|---|---|
| Tonemapping | Neutral |
| Bloom | seuil 1,0 ; intensité 0,45 ; dispersion 0,65 ; teinte blanche |
| Color Adjustments | exposition 0 ; contraste +10 ; saturation +6 |
| White Balance | température +6 ; teinte −3 (des néons un peu verts) |
| Vignette | intensité 0,22 ; douceur 0,45 |
| SSAO (renderer feature) | intensité 0,6 ; rayon 0,35 ; force sur la lumière directe 0,25 |
| Profondeur de champ | seulement dans le menu, en Bokeh, mise au point sur RITA |
| Grain, aberration chromatique | aucun en jeu : la dégradation passe par l'écran de RITA |

- **Étalonnage** : avant de produire les assets, on fait une scène d'étalonnage Blender et Unity côte à côte, avec les mêmes objets et la même lumière. La courbe Neutral d'URP n'est pas la vue Khronos PBR Neutral de Blender, et le seuil de bloom d'URP ne se règle pas dans le même espace. On cale le Volume sur les ancrages.

## 5. Formes, détail, budgets et conventions

Le langage de formes :
- Des boîtes aux angles arrondis et aux gros biseaux (2 à 4 cm sur un boîtier de 40 cm) : massives, un peu jouet.
- Une baie est un empilement : armoire vitrée, PC de bureau posé dessus, écran cathodique ou imprimante à listing.
- Les allées se lisent par la répétition des écrans, des bandeaux à damier et des afficheurs rouges.
- Des câbles spiralés de téléphone partout : clavier, combinés, et le cordon géant de l'écran de RITA.
- Les personnages sont faits de formes simples et franches.
- Pas de long couloir symétrique et vide dans un plan large : décaler la caméra, casser la symétrie par un objet au premier plan.

Les cotes du hall (GDD) :
- Baie : 0,6 m de large, 1,1 m de profondeur, 2,4 m hors tout. Façade : 6 lames, 2 ventilateurs, une colonne de voyants.
- Rangées de 18 baies, allées de 2,8 m, transversales de 3 m, boulevard sud de 6 m.
- Chemins de câbles à 2,7 m au-dessus des rangées, boîtes de jonction au bout sud des rangées.
- Faux plancher en dalles de 60 cm.
- Écran géant : une coque de 14 à 17 m, pendue à une charpente relevée vers 16 à 18 m. Vu du monte-charge, il occupe 15 à 18 % de la largeur de l'image.
- Yeux du joueur à 1,62 m, champ de vision horizontal de 90°.

| Catégorie | Triangles | Textures |
|---|---|---|
| Outil en main (clavier, extincteur, hache) | 5 000 à 10 000 | 1024 à 2048 |
| Baie proche (4 variantes, pièces détachables comprises) | 4 000 à 6 000 | atlas partagé 2048 |
| Baie lointaine, dessinée par lots | 300 à 800 | même atlas |
| Pièce de butin | 200 à 1 500 | atlas 1024 |
| Moniteur cathodique | 3 000 à 5 000 | 1024, plus une RenderTexture 512 |
| Personnage (Marco) | environ 30 000 | 2048 |
| Camionnette | 10 000 à 15 000 | 2048 |
| Décor lointain (vallée, tours) | 1 000 à 3 000 par objet | 512 à 1024 |

- **Densité de texels** : 512 pixels par mètre pour le décor proche, 1 024 pour les objets en main.
- **Échelle** : 1 unité = 1 m. Export FBX depuis Blender avec les transformations appliquées.
- **Pivots** : au sol, au centre de l'empreinte pour le décor ; au point de prise pour les outils ; au point d'attache pour les pièces détachables.
- **LOD** : LOD0 et LOD1 (50 %) pour les baies et les outils. La baie lointaine est un modèle à part.
- **Nommage** : fichiers `FQ_<Catégorie>_<Nom>_<Variante>` (par exemple `FQ_Rack_Tower_A.fbx`, `FQ_Tool_Keyboard.fbx`, `FQ_Loot_GPU98.fbx`), objets Blender du même nom, matériaux `M_<Nom>`, textures `T_<Nom>_<Canal>` (BaseColor, Normal, Mask).
- **Collisions** : des boîtes simples, jamais de MeshCollider sur une pièce dynamique.
- **Pièces cassables** : 2 ou 3 variantes pré-cassées par pièce.

## 6. Les objets clés

- **La baie** : armoire vitrée beige à porte de verre incolore. Derrière la vitre : 6 lames, 2 ventilateurs, une colonne de voyants verts. Dessus : un PC de bureau dont l'afficheur rouge montre le numéro de la baie (01 à 18), et un écran cathodique (terminal vert faible, au plus 25 % de l'éclat de la pensée) ou une imprimante à listing. Bandeau à damier de 6 cm sur le chant, étiquette « B-04-01 » lisible. Ses étapes de casse suivent le GDD (8.1). Deux règles : chaque étape change la silhouette d'une façon visible à 10 m ; l'alerte d'une vitre étoilée (voyants rouges qui clignotent) ne se confond pas avec la surchauffe (lueur orangée, vapeur).
- **Le clavier** : AZERTY complet, épais, beige. Touches détachables aux légendes d'encre lisibles (contraste d'au moins 4,5:1), Échap rouge, cordon spiralé et sa fiche. Au repos, tenu par son bout droit, incliné de 35 à 45°. Sa silhouette est une plaque nette.
- **Les touches qui volent** : 1 à 3 par coup ordinaire, des lettres AZERTY ordinaires, face caméra au sommet de leur course. Échap s'envole seulement au coup critique.
- **L'extincteur** : bouteille rouge pizzeria, étiquette crème, tuyau noir, poignée chromée. Sa silhouette est une bouteille.
- **La hache d'incendie** : fer rouge pizzeria au tranchant poli, avec son pic ; manche en fibre de verre gris encre, bande de prise crème. Reconnaissable à 320 px.
- **La masse** (après la v0.1) : tête d'acier forgé, manche en bois gris délavé, plus épais que celui de la hache. L'amélioration « Manche en fibre » le passe en fibre noire.
- **Le robot retourné** (après la v0.1) : corps-boîte beige, un œil rouge, deux pinces, un post-it « À MOI ».
- **La grenade IEM** (après la v0.1) : cinq couronnes de six grosses touches, cuillère et goupille à anneau en laiton, allumeur sombre. Son effet est une démagnétisation d'écran cathodique : une onde irisée qui tord l'image, puis une ligne blanche qui se referme. Jamais de bleu électrique.
- **Le butin** : puces noires à broches dorées, barrettes de mémoire, cartes graphiques de 1998, fils de cuivre, éclats de verre incolores, éclats d'écran verts, disquettes. Il brille toujours plus que le sol, et ses bulles de prix sont en or.
- **Les bras du joueur** : manche en bleu de travail avec une bande réfléchissante, sur 12 % de l'image au plus ; gant de cuir fauve au pouce lisible.

## 7. RITA

- **Le visage** : une standardiste stylisée aux traits simples, grands yeux et sourire de service, avec un casque de standardiste et son micro. C'est la même tête dans tous les états.
- **Le moniteur** : un seul modèle de moniteur cathodique beige, en trois tailles : l'écran de baie, l'écran d'accueil, et l'écran géant pendu à la charpente par un cordon spiralé géant, avec l'afficheur rouge de son QI dessous.
- **Les expressions** (GDD 13.4) : sourire, inquiétude, sueur, cri, « marchande » pour les offres, colère polie, panique. La bouche suit une courbe d'amplitude calculée sur la voix.
- **Les cinq états** (seuils du GDD 13.2) : chacun se distingue des autres à 320 px de large.

| État | À partir de | Rendu |
|---|---|---|
| Haute définition | QI 14 000 | Visage net en phosphore, balayage fin. |
| Polygones | QI 5 000 | L'image découpée en grands triangles pleins d'une seule teinte (une vingtaine sur la largeur du visage), 3 à 5 niveaux de vert, quelques sommets décalés. Pas de fil de fer. |
| Pixels | QI 1 800 | Gros pixels (environ 40 sur la largeur), 4 niveaux. |
| ASCII | QI 600 | Grille d'environ 28 × 20 caractères en DejaVu Sans Mono gras, choisis par luminance. Les yeux et la bouche sont de gros signes. |
| Smiley | QI 40 | Un tracé net : deux points, une courbe, et le bout du micro. |

- **Le rafistolage** : plus le QI baisse, plus l'écran est réparé à la main (post-it, scotch, fêlures, court-circuit).
- **Le shader « CRT »** : un seul Shader Graph à modes, qui lit une RenderTexture du visage (512 × 384). Réglages de départ : 240 lignes de balayage à 35 %, courbure 0,08, coins arrondis, vignettage 0,3, halo léger, fond du tube `#0E1A10`, reflet net d'un néon. Mode pixels par arrondi des UV ; mode polygones par une texture de facettes pré-calculée ; mode ASCII par un atlas DejaVu de 16 niveaux. La v0.1 n'utilise que la haute définition et les polygones, au coup critique.
- **La pensée** : un noyau blanc et un halo vert, au moins 4 fois plus lumineuse que les écrans des baies, avec une traînée de 2 m. Elle file dans les chemins de câbles, et les écrans qu'elle longe grésillent.

## 8. Marco, le revendeur

- **Silhouette en trois signes** : casquette, moustache, long manteau ouvert doublé de barrettes de mémoire. Lunettes noires.
- **Sous le manteau** : un polo gris chiné, jamais un marcel ni un ventre en sphère. Mains en moufle avec un pouce. Un téléphone à clapet.
- **Proportions** : 1,75 m, tête un peu grosse (un sixième de la hauteur), formes simples, environ 30 000 triangles.
- **Couleurs** : manteau brun-gris `#6E6252` (`MarcoCoat` dans `Palette.cs`), doublure de barrettes (vert circuit et or), casquette encre douce avec un écusson crème, polo `#9A9A92`.
- **Animations** : au repos, il respire, consulte son téléphone, compte ses barrettes ; en parlant, il hoche la tête, fait des gestes de la main, et sa moustache bat au rythme du babillage. Pose de référence : accoudé au comptoir, de trois quarts. Squelette simple fait dans Blender.
- **La camionnette** : blanche et fatiguée, jantes mates. Trappe latérale ouverte sous un tube néon, comptoir avec balance et caisse. Panneau perforé beige avec l'extincteur et la hache à vendre, et des emplacements verrouillés marqués d'un post-it. Tableau blanc « Cours de la barrette » à la courbe qui baisse, « Contrat RITA » au pare-brise. Lettrage peint à la main, rouge pizzeria cerné de crème : « MARCO · PIÈCES D'OCCASION · ACHAT TOUT MATÉRIEL · PAIEMENT COMPTANT ».

## 9. L'interface

La mise en œuvre : uGUI et TextMeshPro. Panneaux et boutons en sprites 9 tranches, carreaux en texture répétée, ombre portée en sprite décalé, polices SDF de TextMeshPro, animations LitMotion en temps non mis à l'échelle. La fenêtre d'offre est un Canvas dans le monde, à 1,8 m, un peu à gauche, inclinée vers le joueur, sans couvrir le centre.

| Élément | Règle |
|---|---|
| Panneau | Beige plastique, coins très arrondis (rayon de 16 px à 1080p), contour d'encre de 3 px, ombre portée franche (6 px, encre à 35 %). |
| Barre de titre | Bandeau à carreaux de nappe, titre en Fredoka Bold sur une étiquette blanc nappe, voyant « EN LIGNE » vert à droite. |
| Boutons | Des touches de clavier : capuchon beige biseauté, légende en Fredoka. Survol : s'éclaircit et monte de 2 px. Appui : descend de 4 px, ombre réduite. Désactivé : beige ombré, légende à 40 %. Bouton principal : rouge pizzeria, texte blanc nappe. |
| Compteurs | Le QI en 7 segments rouges partout, HUD compris. La cagnotte en LCD de calculette (fond LCD, chiffres d'encre). Segments éteints à 10 % au plus, jamais dans les espaces. |
| Post-it | Objectif et consignes, jaune post-it, légèrement tourné (±3°). |
| Tampons | « CRITIQUE », « SÉRIE ×N » : encre rouge pizzeria, un peu tournés. |
| Pastilles | « −2 QI » en blanc sur rouge pizzeria, contour d'encre. Les gains en or. |
| Icônes | Pictogrammes Lucide (licence ISC), recolorés à l'encre, trait de 2 px. Jamais d'emoji. |

- **Tailles minimales à 1080p** : texte courant 22 px, indications de touche 16 px, chiffres 28 px, titres 36 px. Contrôle à 480 px de large.
- **Animations** : apparition en 0,18 s (échelle de 0,92 à 1 avec un léger dépassement), disparition en 0,12 s, chiffres qui défilent, pastilles qui giclent et retombent.
- **Le HUD de la v0.1** (GDD 17.2) : cagnotte en haut à gauche ; QI en haut au centre ; objectif sur post-it ; sac en bas à droite (« 0,7 / 25 kg », une jauge par famille, pictogrammes) ; point de visée au centre ; sous-titres à onglet « RITA » au-dessus des outils ; tampon de série et sa jauge sous le QI ; barre d'outils en touches numérotées de 1 à 6, paliers verrouillés sous cadenas. Le bandeau du haut fait 9 % de la hauteur au plus, avec des marges de 32 px, et rien ne passe au-dessus du point de fuite : l'écran géant reste visible.
- **La jauge de QI** est en segments égaux par jalon (14 000, 5 000, 1 800, 600, 40, 3), pas en échelle linéaire.
- **Le logotype « QI »** est dessiné à part : en Fredoka, le Q se lit « a ».

## 10. La typographie

| Police | Rôle | Licence |
|---|---|---|
| Fredoka Bold | Interface, titres, boutons, étiquettes, enseignes, post-its, sous-titres | SIL OFL 1.1 |
| Inter SemiBold | Légendes des touches du clavier ; option d'accessibilité pour les sous-titres | SIL OFL 1.1 |
| DejaVu Sans Mono, gras | Ce qu'affichent les écrans de RITA : terminal, ASCII | Licence DejaVu, libre (dérivée de Bitstream Vera) |
| Afficheur 7 segments, maison | QI, numéros de baie, compteurs | Dessinée pour le jeu dans Blender, assemblée avec fontTools, convertie en police SDF de TextMeshPro |

Les sous-titres : deux lignes au plus, 30 px, sur un fond d'encre à 80 %, avec un onglet au nom de celui qui parle.

## 11. Les effets visuels

La mise en œuvre : Particle System en pools (pas de VFX Graph), décals URP, maillages pré-fracturés. Pas de paquet Splines : les cordons sont des maillages Blender ou des LineRenderer.

La recette d'un coup ordinaire :

| Élément | Couleur | Quantité | Durée |
|---|---|---|---|
| Éclair au contact | Blanc | 1 | 0,05 s |
| Étincelles, étirées et additives, en éventail vers le haut et le fond, jamais vers la caméra | Jaune étincelle, cœur blanc | 6 à 10 | 0,25 à 0,4 s |
| Éclats de verre (maillages) | Incolore | 8 à 20 | figés après 2 s |
| Éclats d'écran | Vert phosphore, émissif | 3 à 6 | s'éteignent en 1 s |
| Touches (physiques) | Beige, légende face caméra | 1 à 3 | figées après 3 s |
| Lame éjectée | Sa carte cassée en deux, puces, 25 à 40 confettis de broches dorées | 1 par étape | — |
| Poussière | Brume | 1 bouffée | 0,6 s |
| Pastille « −2 QI » | Blanc sur rouge pizzeria | 1 | 0,8 s |

- **Le coup critique** : pastille « −37 QI » 1,6 fois plus grosse, tampon « CRITIQUE », Échap qui s'envole, l'écran de RITA qui passe en polygones.
- **Budgets** : 150 objets physiques actifs au plus (au-delà, les plus anciens se figent), 300 particules visibles au plus. L'additif est réservé aux étincelles, à l'éclair et aux halos.
- **Couleurs** : pas de bleu dans les effets hors du quartier Refroidissement. Le givre est blanc crème.

## 12. Les voix

Une voix fixe par personnage. eSpeak NG 1.52 sert hors du jeu et n'est jamais livré avec lui ; seuls les fichiers audio entrent dans le projet. Les voix MBROLA et les variantes d'eSpeak NG qui portent le nom d'une personne ne sont pas utilisées.

| Voix | Outil | Réglages de départ |
|---|---|---|
| RITA, français | eSpeak NG, voix `fr`, variante `f3` | `espeak-ng -v fr+f3 -s 160 -p 58 -a 150` |
| RITA, anglais | eSpeak NG, voix `en-us`, variante `f3` | `espeak-ng -v en-us+f3 -s 165 -p 58 -a 150` |
| RITA, chuchotements | eSpeak NG, variante `whisperf` | `espeak-ng -v fr+whisperf -s 150` (`en-us+whisperf` en anglais) |
| Marco | Babillage synthétisé avec numpy | Voix d'homme : fondamentale de 120 Hz (±2 demi-tons), 8,5 syllabes par seconde, impulsions vocales passées dans 3 filtres de formants (voyelles a, é, i, o, ou tirées au hasard), intonation de la phrase (montante pour une question), son placé à la camionnette. |

Le traitement de la voix de RITA suit le GDD (16.5) : un traitement commun (silences coupés, −16 LUFS, doublage de 8 ms à ±5 cents, petite réverbération), puis un traitement par palier de QI. Ces réglages se valident à l'écoute ; toute modification se note ici.

## 13. Les interdits

- Pas de noir pur ni d'ombre bouchée. Pas de nuit bleue (c'était la direction A).
- Pas de contour encré sur la 3D, pas d'aplats de bande dessinée (direction C) : seule l'interface a un contour.
- Pas de confort : ni bois verni, ni lampe dorée, ni guirlande, ni mobilier chaleureux. Le chaud vient du plastique et des néons.
- Pas d'écran plat ni de LED blanche moderne : tout est cathodique, à 7 segments ou à voyant.
- Pas de damier en grande surface.
- Pas de vert hors de RITA dans le hall ; pas de bleu dans les effets hors du Refroidissement.
- Pas de marque, de logo, de fenêtre ou d'invite de commande d'un système connu, de trombone, d'emoji, ni de personne réelle.
- Pas de texte minuscule : une étiquette se lit à la taille d'une miniature.
- Pas de long couloir symétrique et vide dans un plan large.

## 14. Le bloc de style Blender

Le module de la direction est `Tools/Blender/moodboard/B_beige-1998/style.py`. En Phase 6, il devient le module de production, avec les corrections des ancrages (cotes de la baie, charpente, polygones pleins, couleurs de la section 2). Chaque scène l'importe et se rend uniquement par `Tools/Blender/render.sh`, qui ne laisse tourner qu'un seul Blender à la fois (Mac M3 de 8 Go).

```python
import style as S
S.BAIE_W, S.BAIE_D = 0.6, 1.1             # cotes du GDD
sc = S.setup(samples=48)                  # EEVEE + raytracing, vue Khronos PBR Neutral, look None, ombres 1024
S.world_office("#B4AD9B", 0.1)            # rebond chaud des murs beiges (0,07 à 0,35 selon la scène)
cam = S.Cam(pos, cible, lens=18)          # yeux à 1,62 m, 90° horizontaux

S.M("beige"), S.M("beige_old"), S.M("beige_shade")
S.M("carpet"), S.raised_floor(), S.gingham(nom, 0.025, "damier")
S.rita_screen("hd", lines=150, strength=3.8)
S.M("seg_on"), S.bm_seven_seg(bm, "14 000", ...)

S.lamp_bar(pos, 2.0, 160, "neon")         # néon suspendu
kit.sun(energy=2.3, color=S.lin("#FFF4DE"))   # zénithale douce par la verrière
kit.area(..., color=S.lin("#8CFF7A"))      # lueur de RITA ; la couleur du quartier ailleurs
S.haze(0.0035, "#E4DCC6")                 # poussière de bureau, volume local

S.post(bloom=0.5, threshold=0.9, vignette=0.22, mist=dict(start=25, depth=170, color=S.lin("#DCD3BD"), amount=0.45))
S.finish(ui=U)                            # rend la scène, pose le calque d'interface net par-dessus
```

- La brume se fait par des cubes de volume locaux, jamais par un volume branché sur le monde : EEVEE rend alors une image noire.
- Le visage de RITA est pré-rendu en niveaux de gris, puis converti en phosphore par le matériau d'écran.
- L'interface est une seconde scène orthographique en couleurs exactes, posée sur le rendu par ffmpeg.
- Tous les modèles sont faits par script : boîtes biseautées, tours, balayages, métaballes, instances de Geometry Nodes.

## 15. Les images d'ancrage

Six images de `ArtDirection/anchors/`, choisies dans le moodboard B. **Elles sont provisoires** : la critique a montré qu'aucune planche ne tient encore toutes les cotes, les chiffres et les textes du GDD. La liste de leurs corrections est dans `anchors/README.md`. Chaque ancrage est rendu à nouveau, corrigé, avant la production des assets qu'il fixe.

| Ancrage | Ce qu'il fixe |
|---|---|
| `01_hall` | Le hall vu du monte-charge : cotes, charpente et néons, sol, signalétique, écran géant, budget de vert, valeurs. |
| `03_rita` | Le moniteur, le shader d'écran, les cinq états, les expressions, le rafistolage. |
| `02_coup` | La frappe et ses effets, le butin qui gicle, la pastille « −2 QI ». |
| `07_outils` | Les six outils à la même échelle : silhouettes, matières, prix. |
| `04_interface` | Le HUD de la v0.1, la fenêtre d'offre, le kit d'interface. |
| `05_revendeur` | Marco, la camionnette, le parking et la vallée au crépuscule. |

Les planches `06_butin` et `08_quartiers` du moodboard restent des références secondaires.

## 16. Ce qu'il faudra changer dans le projet

- `Palette.cs` : remplacer les couleurs provisoires par celles de la section 2. Les noms des quartiers (Vision, Memory, Cooling, Power, Voice) restent, avec les nouvelles valeurs. *Fait le 2 décembre 2026.*
- Global Volume, brouillard et réglages URP : section 4 (Forward+, SMAA, APV et deux scénarios d'éclairage, ombres en 2048). *Volume, SSAO, brouillard et ombres faits le 2 décembre 2026 ; restent les APV, les deux scénarios et les reflection probes.*
- Polices : ajouter DejaVu Sans Mono et la police 7 segments, et le logotype « QI ».
- Matériaux de la greybox : recolorer avec la palette. *Fait le 2 décembre 2026 (outil `BeigeLook`).*

## 17. Écarts avec la fiche B

- L'interface est en uGUI et TextMeshPro, pas en UI Toolkit.
- Les effets sont en Particle System, pas en VFX Graph ; pas de paquet Splines.
- La lumière du hall passe par les APV et deux scénarios, sans lightmaps.
- Le sol est en dalles de 60 cm, pas de 50 ; le hall n'a pas de faux plafond continu.
- La baie mesure 0,6 × 1,1 × 2,4 m ; `style.py` la faisait de 0,9 m de large.
- Couleurs : Vision passe en jade, Voix en rose voyant, les étincelles en jaune. Sont ajoutés : l'or, l'encre, l'encre douce, le tube éteint, le LCD, le vert circuit, le bleu de travail, l'argent et les couleurs du crépuscule.
- Le damier est limité à un bandeau de 6 à 8 cm.
- L'état polygones est fait de facettes pleines, sans fil de fer.
- L'IEM et le givre ne sont plus bleus.
- Le bois est permis pour le matériel utilitaire usé seulement.
- Le logo est au format 2:1 (2048 × 1024) sur fond transparent ; la piste et le nom affiché sur Steam reviennent à l'utilisateur.
