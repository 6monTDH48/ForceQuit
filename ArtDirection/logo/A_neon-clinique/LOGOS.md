# FORCE QUIT · logos de la direction A « Néon clinique »

Il y a quatre pistes vraiment différentes, toutes rendues dans Blender par script. Les titres n'utilisent aucune police : le lettrage est dessiné en géométrie.

Les couleurs suivent la règle de la direction :

- **Glacier** pour RITA et le bâtiment.
- **Ambre** pour le joueur, le coup et les étincelles.
- **Beige** pour le clavier, seule matière chaude.
- **Abysse** pour les noirs, jamais de noir pur.

Chaque piste montre un coup de clavier, pas une enseigne au repos.

| Piste | Nom testé | Lettrage du titre | Licence | Capsule 460 × 215 |
|---|---|---|---|---|
| 1 · ENSEIGNE | FORCE QUIT | dessin original SIGNAL | aucune (création du projet) | très lisible |
| 2 · TOUCHES | FORCE QUIT RITA | touches modélisées, légendes DejaVu Sans Mono | Bitstream Vera / DejaVu (libre) | lisible, la plus faible |
| 3 · AFFICHEUR | FORCE QUIT · DATACENTER SMASHER | 16 segments dessinés ; sous-titre DejaVu Sans Mono | aucune / Bitstream Vera (libre) | titre lisible, sous-titre limite |
| 4 · RITA | FORCE QUIT RITA | dessin original FRAPPE ; plaque DejaVu Sans Mono | aucune / Bitstream Vera (libre) | titre lisible, « RITA » limite |

## Fichiers

Chaque piste a deux fichiers :

- `logo_N.png` : fond transparent, 2400 px de large. Le halo et l'ombre portée sont déjà dans l'alpha, et les bords s'éteignent en fondu.
- `logo_N_apercu.png` : le logo sur le fond de la direction, l'avenue du hall B à hauteur d'œil (1920 × 1080).

`planche_460.png` compare les quatre pistes. Pour chacune, elle montre l'aperçu et la capsule Steam 460 × 215 à taille réelle.

Les logos sont rendus plus grands que l'image finale, puis réduits à 2400 px, sans agrandissement.

## 1 · ENSEIGNE, « FORCE QUIT »

**Idée**

- Le titre est une enseigne de hall en acrylique éclairée par la tranche. La face est en dégradé glacier, la tranche et l'arête sont lumineuses.
- L'enseigne est posée sur une contre-plaque d'acier sombre cernée d'un liseré néon.
- Le Q vient de prendre le coup de clavier :
  - il est décroché et tourné ;
  - il est fêlé, avec des fêlures ambrées près de l'impact et glacier plus loin ;
  - des éclats et une gerbe d'étincelles ambrées en partent.
- Les lettres voisines tremblent encore. Un reflet balaie l'acrylique.

**Lettrage** : SIGNAL, des capitales larges et carrées dont tous les angles sont coupés à 45°.

- C'est un dessin original en polygones (`glyphs.py`), extrudé et biseauté.
- Il n'utilise aucune police et ne demande aucune licence.

**Forces**

- La piste se lit d'un coup d'œil. C'est la plus lisible en capsule : les lettres font environ 58 px de haut à 460 px de large.
- Elle raconte le jeu en une image : une chose de RITA, un coup, ça casse.
- Elle se décline facilement :
  - avec le Q intact pour les menus ;
  - avec le Q qui saute pour l'écran-titre animé ;
  - avec la lettre Q seule comme icône.

**Faiblesses**

- Le nom court « FORCE QUIT » seul est peu recherchable sur Steam (voir PreProd/CONCEPTS.md). Il faudra lui ajouter un sous-titre ou la plaque « RITA » de la piste 4.
- Le glacier domine. C'est la couleur de RITA, et l'ambre du joueur ne vit que dans les étincelles.
- Le lettrage à pans coupés reste dans un registre « sport ou tech » assez attendu.

## 2 · TOUCHES, « FORCE QUIT RITA »

**Idée** : le titre est tapé sur un morceau de clavier arraché.

- Les touches beiges sont l'objet du jeu. La plaque d'acier perforée est rétroéclairée en glacier.
- La touche Entrée porte « RITA » en verre bleu lumineux.
- À côté, un interrupteur nu montre sa tige ambrée.
- Le bord gauche du clavier est cassé net, avec des débris.
- Les touches « Échap » et « F4 » s'envolent : ce sont les gestes que tout le monde essaie pour quitter un programme, sans raccourci d'une marque.
- Une gerbe d'étincelles part de la plaque rompue.

**Lettrage** : les touches sont modélisées (profil de touche de bureau, cuvette sphérique). La flèche d'Entrée est en géométrie.

- Les légendes utilisent DejaVu Sans Mono, fournie avec Blender. Sa licence est libre : Bitstream Vera, avec les ajouts DejaVu dans le domaine public.
- Cette licence autorise l'usage commercial et le rendu dans un logo. La seule contrainte vise la redistribution du fichier de police.
- La graisse est obtenue par dilatation géométrique (`logo_a.bold_text_mesh`) et non par l'option « offset » de Blender, qui trouait le R.

**Forces**

- Le nom long « FORCE QUIT RITA » se lit comme une commande qu'on tape, et RITA est la touche qu'on enfonce.
- La matière est tactile et chaude. C'est la seule piste où le beige du clavier porte le titre.
- Une touche « RITA » seule ferait une excellente icône d'application ou de favori.

**Faiblesses**

- C'est la plus faible en capsule. Les légendes font environ 11 px de haut, et le mot se lit touche par touche plus que comme un bloc.
- Les légendes sont dans une police standard, avec moins de caractère propre que les titres dessinés.
- Le bloc est large et chargé (débris, touches volantes) : il faudra une version épurée pour les petits formats.

## 3 · AFFICHEUR, « FORCE QUIT · DATACENTER SMASHER »

**Idée** : le titre s'affiche sur l'afficheur 16 segments du hall, celui qui compte le QI de RITA.

- Les segments éteints restent visibles sous la vitre fumée.
- Le coup tombe dans la case vide entre les deux mots : la vitre est étoilée, et la moitié du E et du Q qui touche l'impact surchauffe en ambre.
- Un câble arraché crache des étincelles, l'autre est coupé net.
- Dessous, une ligne défilante en points LED ambrés porte le sous-titre.

**Lettrage**

- Les segments sont dessinés en géométrie (table `SEG16` de `glyphs.py`) et inclinés de 8°. Ils n'utilisent aucune police.
- Le sous-titre est en DejaVu Sans Mono (même licence libre que la piste 2). Le shader le transforme en matrice de points.
- Le sous-titre « Datacenter Smasher » vient de PreProd/CONCEPTS.md. Il est en anglais, comme le titre, et se change en une ligne avec l'argument `sub=` de `logo_3.py`.

**Forces**

- C'est la plus « jeu vidéo d'interface » : elle s'anime toute seule, avec défilement, segments qui clignotent et chiffre du QI qui chute.
- Elle est cohérente avec le HUD et les afficheurs du décor.
- C'est la seule qui teste un sous-titre recherchable.

**Faiblesses**

- L'afficheur 16 segments est un code visuel répandu, donc moins propre au jeu.
- Le Q en segments ressemble à un O barré, ce qui ralentit la lecture.
- L'étoile de la vitre entre les deux mots peut se lire comme deux-points.
- En capsule, le titre tient (environ 45 px), mais le sous-titre descend à environ 10 px : c'est limite.

## 4 · RITA, « FORCE QUIT RITA »

**Idée** : le duel en emblème.

- Le visage holographique de RITA sert de médaillon : fil de fer glacier, état haute définition, expression paniquée, goutte de sueur.
- Le titre ambré, penché et cerné de trait abysse lui passe devant la bouche. RITA est bâillonnée par « FORCE QUIT » : la bouche et le micro du casque sont retirés.
- Le côté frappé du visage se désagrège en pixels, et des étincelles partent du Q.
- Sous le titre, une plaque nominative « RITA » en lettres machine donne le nom long.

**Lettrage**

- Le titre utilise FRAPPE, des capitales étroites penchées de 11° avec des coupes d'élan. C'est un dessin original (`glyphs.py`) en émail ambré : dégradé, arête vive, trait abysse et liseré ambre pour tous les fonds.
- La plaque utilise DejaVu Sans Mono (licence libre), graissée en dilatation carrée pour garder des angles vifs.
- Le visage vient du module de style de la direction (`style.rita`), comme l'avatar du jeu.

**Forces**

- C'est la seule piste qui montre le personnage. Elle donne une mascotte mémorisable et le conflit du jeu en une image.
- Le contraste ambre contre glacier, c'est-à-dire joueur contre RITA, est la règle de couleur du jeu.
- Le nom recherchable est intégré.
- C'est la meilleure candidate pour la capsule principale et les réseaux.

**Faiblesses**

- Le format est haut (1,54 : 1). En capsule horizontale, le titre est plus petit (environ 46 px), et « RITA » descend à environ 9 px.
- L'hologramme perd de sa force sur un fond clair.
- C'est la plus complexe à décliner en une couleur ou en très petit : il faudra une version titre seul.
- Elle demande deux passes de rendu, parce que l'hologramme est additif.

## Test de réduction, capsule Steam 460 × 215

La capsule est faite avec `post.py capsule` : le logo occupe au plus 90 % × 84 % de la capsule, posé sur le fond de la direction avec un voile abysse doux.

| Piste | Taille du logo | Hauteur du titre | Verdict |
|---|---|---|---|
| 1 | 396 × 181 | environ 58 px | se lit instantanément ; l'étincelle reste lisible |
| 2 | 323 × 181 | légendes environ 11 px | lisible si on regarde ; le bloc de touches se reconnaît |
| 3 | 414 × 176 | environ 45 px, sous-titre environ 10 px | titre net ; sous-titre limite |
| 4 | 277 × 181 | environ 46 px, « RITA » environ 9 px | titre et visage nets ; plaque limite |

## Faisabilité Unity 6 URP (temps réel)

Tous les éléments sont des maillages produits par script Blender et exportables en FBX. Aucun ne demande de lancer de rayons.

**Pistes 1 et 4**

- Lettres extrudées, de quelques milliers de triangles chacune avec le biseau.
- Matériau URP Lit avec émission en dégradé, par couleur de sommet ou texture 1D, plus un matériau émissif pour l'arête.
- Bloom URP pour le halo.
- Étincelles en Particle System ou VFX Graph, avec billboards étirés.
- Fêlures : maillage de lignes émissif ou décal.
- Le Q décroché s'anime en Timeline.

**Piste 2**

- Un seul maillage de touche, instancié.
- Légendes en décal URP ou en atlas.
- Plaque perforée en Shader Graph (motif de trous procédural, même formule qu'ici) ; Entrée en verre émissif.

**Piste 3**

- Segments dans un seul maillage, avec une couleur de sommet par segment (allumé, éteint ou chaud). Le texte peut donc changer en jeu par script.
- Matrice LED en Shader Graph, en coordonnées objet.

**Piste 4**

- Même hologramme que l'avatar de RITA : Unlit additif, grille et traits.
- Désintégration en particules.
- Plaque en TextMeshPro avec DejaVu Sans Mono, ou en maillage.

## Fabrication

Les scripts sont dans `Tools/Blender/logo/A_neon-clinique/` :

- `glyphs.py` : lettrages dessinés et fêlures, en Python pur.
- `logo_a.py` : aides Blender (lettres, contre-plaques par dilatation, étincelles à l'échelle, rendu en deux passes, texte gras sans artefact).
- `logo_1.py` à `logo_4.py` : une scène par piste.
- `fond_apercu.py` : le fond des aperçus.
- `lot.py` : plusieurs scènes dans un seul Blender.
- `post.py` : finition hors Blender avec numpy et PIL (halo, ombre, recadrage, aperçus, capsules, planche).
- `legendes.txt` : légendes de la planche.

Tous les rendus passent par `render.sh`, un seul à la fois. Les sorties brutes vont dans un dossier de brouillons, noté `<brut>` ci-dessous.

```sh
cd ForceQuit/Tools/Blender
# rendus (un fichier de jobs pour lot.py, une ligne par image) :
#   logo_1.py <brut>/logo_1_brut.png pct=124 samples=64
#   logo_2.py <brut>/logo_2_brut.png pct=120 samples=64
#   logo_3.py <brut>/logo_3_brut.png pct=118 samples=64
#   logo_4.py <brut>/logo_4_brut.png pct=100 samples=64      (écrit aussi logo_4_brut_noir.png)
#   fond_apercu.py <brut>/fond_apercu.png pct=100 samples=32
./render.sh logo/A_neon-clinique/lot.py <brut>/rapport.txt jobs=<brut>/jobs.txt

P=logo/A_neon-clinique/post.py; A=../../ArtDirection/logo/A_neon-clinique
python3 $P logo <brut>/logo_1_brut.png $A/logo_1.png
python3 $P logo <brut>/logo_2_brut.png $A/logo_2.png thr=0.8
python3 $P logo <brut>/logo_3_brut.png $A/logo_3.png
python3 $P logo <brut>/logo_4_brut.png $A/logo_4.png noir=<brut>/logo_4_brut_noir.png glow=0.55 thr=0.7
python3 $P apercu <brut>/fond_apercu.png $A/logo_1.png $A/logo_1_apercu.png w=0.64 cy=0.42 veil=0.55
#   logo_2 : w=0.66 cy=0.43 ; logo_3 : w=0.66 cy=0.42 ; logo_4 : w=0.5 cy=0.44
python3 $P capsule <brut>/fond_apercu.png $A/logo_1.png <brut>/logo_1_capsule.png w=0.9 h=0.84 veil=0.6
python3 $P planche_logos $A/planche_460.png $A <brut> logo/A_neon-clinique/legendes.txt titre="..."
```

Dans Unity, le halo n'a pas besoin d'être cuit dans l'image, puisque le Bloom URP le produit. Pour obtenir la même image sans halo ni ombre, ajouter `glow=0 shadow=0` à `post.py logo`.

## Avis

Je recommande d'associer le lettrage de la piste 1 et la mécanique de la piste 4 :

- les capitales SIGNAL, dont le Q décroché, pour la lisibilité et l'énergie en petit ;
- la plaque « RITA » ou le visage de RITA pour le nom recherchable et le personnage.

Les autres pistes se recyclent dans le jeu :

- l'afficheur de la piste 3 comme écran-titre animé ou HUD ;
- la touche « RITA » de la piste 2 comme icône d'application.
