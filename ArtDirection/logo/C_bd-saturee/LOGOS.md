# FORCE QUIT : logos, direction C « BD saturée »

Quatre pistes nettement différentes, toutes rendues dans Blender 5.2 (EEVEE, transformée « Standard », couleurs exactes)
par des scripts Python. Rien n'est dessiné à la main ni généré par IA d'image : lettres, touches, panneaux, éclats et
contours sont des maillages construits par script.

| Piste | Nom testé | Idée en une ligne | Logo (PNG transparent) |
|---|---|---|---|
| 1 « CRAC ! » | FORCE QUIT | le titre est l'onomatopée du premier coup de clavier | `logo_1.png` 2400 x 1642 |
| 2 « Q-RITA » | FORCE QUIT | le Q de QUIT est la tête de RITA, sa queue est son câble arraché | `logo_2.png` 2400 x 2300 |
| 3 « TOUCHES » | **FORCE QUIT RITA** | un morceau de clavier arraché ; la touche Entrée s'appelle RITA | `logo_3.png` 2400 x 1126 |
| 4 « NE RÉPOND PAS » | **FORCE QUIT + « RITA ne répond pas »** | la fenêtre d'alerte de RITA, FORCE QUIT est le bouton qu'on écrase | `logo_4.png` 2400 x 1340 |

Chaque piste a aussi son aperçu `logo_N_apercu.png` (1920 x 1080, sur un fond de la direction).
`planche_460.png` est le test de lisibilité : chaque logo à 460 px de large sur bleu, jaune et nuit, l'aperçu réduit,
et une vraie capsule Steam 460 x 215 (l'aperçu recadré au format 2,14:1, où le logo est plus petit qu'à 460 px).

## Lettrage commun

- **Police : Fredoka Bold**, SIL Open Font License 1.1, « Copyright 2016 The Fredoka Project Authors »
  (`Tools/Blender/fonts/Fredoka-Bold.woff2` et `Fredoka-OFL.txt`). L'OFL autorise l'usage commercial, logo compris ;
  seule la revente de la police elle-même est interdite. Les légendes de touches et le texte de l'onglet sont aussi en Fredoka.
- **Les lettres ne sont pas du texte** : chaque glyphe est converti en géométrie (contours de la police, volume extrudé
  à la main, face avant et flancs séparés). Le contour d'encre est une coque inversée calculée exactement (somme de
  Minkowski du glyphe et d'un disque, par champ de distance puis carrés marchants) : épaisseur constante, coins ronds,
  aucune pointe ni éventail. Le logo final est donc un dessin propre au jeu, retouchable lettre par lettre (I cassé,
  C rouvert, Q remplacé par une tête).
- **Marque** : une police libre n'est pas distinctive en soi ; ce qui l'est, c'est la construction (I cassé, Q-tête,
  clavier, fenêtre d'alerte). C'est elle qu'il faudrait déposer, pas le lettrage seul.
- Palette de la direction : nuit `#1B1F3B`, bleu `#2D7FF9`, jaune `#FFD23F`, rouge `#EE4266`, cyan `#3BCEAC`,
  blanc papier `#FFF8EC`, encre des contours ; ajouts propres aux logos : ambre `#FFA21F` (piste 1), lilas `#E4DDF2`
  (piste 2), rose pâle `#FFE3EA` et bordeaux `#8E1C45` (piste 4).

## Piste 1 « CRAC ! » (`logo_1.py`)

**Idée.** Le titre est le bruit du premier coup de clavier. FORCE QUIT en lettres penchées qui grossissent et se
bousculent, face jaune vers ambre avec un reflet blanc, flancs rouges tramés, contour d'encre ; posées sur un éclat
d'impact blanc, doublé d'un éclat rouge et d'une ombre nuit, avec des traits d'impact. Le I de QUIT casse en deux
(cassure en dents de scie, éclats de lettre) ; les touches ÉCHAP, ALT et F4 s'envolent.

**Points forts.**
- La plus explosive : « jeu d'action comique » se lit en une demi-seconde, aucun risque de lecture cosy.
- Très lisible : deux lignes courtes, capitales d'environ 45 px (FORCE) et 60 px (QUIT) à 460 px de large.
- L'éclat blanc lui sert de fond propre : elle tient sur les trois fonds et sur n'importe quelle capture.
- Le I cassé et les touches qui volent racontent le geste du jeu ; tout s'anime facilement à l'écran titre.

**Points faibles.**
- L'éclat « BD » est une convention du genre : la piste la moins propriétaire, elle peut sembler générique.
- RITA en est absente.
- Beaucoup d'éléments (touches, étoiles, éclats de verre) : pour l'icône et les petits formats, il faut une version
  réduite (lettres et éclat seuls). La cassure du I ne se voit plus en dessous de 300 px.

## Piste 2 « Q-RITA » (`logo_2.py`)

**Idée.** Le Q de QUIT est la tête de RITA : écran rond (expression « panique »), cerclage crème, micro-casque rouge.
La queue du Q est son câble d'alimentation, dont la prise vient d'être arrachée (étincelles). Lettres en volume, face
blanc papier vers lilas, flancs bleus tramés, contour d'encre, puis liseré blanc, liseré d'encre et ombre nuit :
un logo-autocollant qui contient sa propre icône (la tête seule).

**Points forts.**
- Mascotte = marque : la plus mémorable, la tête seule fait l'icône Steam, l'avatar, le favicon, le produit dérivé.
- Raconte le jeu d'un regard : on débranche l'IA, et elle panique.
- La finition autocollant (liseré blanc + ombre) rend la piste lisible sur tous les fonds sans rien ajouter.

**Points faibles.**
- Presque carrée : à 460 px de large ses capitales font environ 70 px, mais dans la capsule 460 x 215 elle doit tenir
  en hauteur et elles tombent à environ 30 px.
  Il faudra une variante horizontale (tête à gauche, FORCE QUIT sur deux lignes à droite).
- Le Q ne se lit comme Q que grâce au câble ; sans lui, c'est « FORCE UIT ».
- La plus « mignonne » des quatre (joues roses, gouttes) : à garder nerveuse (étincelles, prise arrachée), sinon elle
  glisse vers le cosy refusé.

## Piste 3 « TOUCHES » : FORCE QUIT RITA (`logo_3.py`)

**Idée.** Le logo est un morceau de clavier arraché du bureau : les touches écrivent FORCE / QUIT, le Q vient d'être
éjecté (il vole, sa tige rouge reste dans le trou), et la grosse touche Entrée rouge porte RITA et la flèche ↵ :
valider, c'est éteindre RITA. Plaque nuit au bord gauche déchiqueté, éclats, éclat jaune derrière le Q, traits d'impact
jaunes au-dessus de la touche RITA. C'est la piste du **nom long cherchable : « FORCE QUIT RITA »**.

**Points forts.**
- La plus cohérente avec le jeu : le clavier est l'arme, on lit le logo comme on joue.
- Le nom long s'intègre sans sous-titre ajouté : RITA est une touche.
- Très horizontale : la plus facile à caser en capsule 460 x 215, en bannière et en en-tête de page Steam.

**Points faibles.**
- Lettre par lettre, la lecture est plus lente qu'un mot dessiné ; les légendes ne font qu'environ 17 px à 460 px
  (elles restent nettes, noir sur blanc).
- Le Q éjecté peut faire hésiter une seconde (« Q » à part, puis « UIT »).
- La perspective marquée complique une version plate (icône, impression une couleur) ; les lettres-touches sont
  un motif connu dans la tech, il ne faut pas que la piste ait l'air d'une marque de périphériques.

## Piste 4 « NE RÉPOND PAS » : FORCE QUIT, RITA ne répond pas (`logo_4.py`)

**Idée.** Le logo est la fenêtre d'alerte du jeu, en BD : panneau papier épais, onglet nuit « RITA NE RÉPOND PAS » avec
la tête de RITA en pastille, et l'énorme bouton rouge FORCE QUIT qu'un curseur écrase (traits de clic, éclat jaune,
coin du panneau cassé qui s'envole). À côté, un minuscule bouton « Attendre », que personne ne choisira.
**Nom long testé : FORCE QUIT, sous-titre « RITA ne répond pas »** (en anglais : « RITA Is Not Responding »).
Aucune fenêtre d'un système existant : ni barre de titre, ni boutons système, ni icône d'alerte connue.

**Points forts.**
- La blague que tout joueur PC comprend : le pitch du jeu tient dans le logo.
- Le sous-titre cherchable fait partie du dessin au lieu d'être collé dessous.
- Très lisible : FORCE QUIT blanc sur rouge, capitales d'environ 30 px à 460 px, sous-titre encore lisible (environ 14 px).
- Le bouton est un appel à cliquer, et le même langage sert directement à l'interface (menus, boutons).

**Points faibles.**
- Composition rectangulaire : plus « écran d'interface » que « logo », silhouette moins mémorable que la tête de RITA.
- Le sous-titre est en français : la version anglaise demande une nouvelle mise en page (onglet plus long).
- « Attendre » est illisible en petit (c'est un gag de détail, pas une information).
- À garder strictement inventée : la piste perd tout si elle se met à ressembler à une vraie boîte de dialogue.

## Résultats à 460 px et en capsule Steam

Les quatre pistes se lisent à 460 px de large sur bleu, jaune et nuit (`planche_460.png`). En vraie capsule 460 x 215 :
1 et 4 restent immédiates ; 3 se lit sans peine (touches noir sur blanc) ; 2 est la plus petite à cause de son format
carré. Les `logo_N.png` servent aussi de logo de bibliothèque Steam (PNG transparent, à réduire pour tenir dans 1280 x 720).

## Recommandation

Piste 4 en logo principal : c'est la seule qui porte à la fois le pitch, RITA et un nom long cherchable, et elle reste
très lisible en capsule. La tête de RITA de la piste 2 comme icône (bibliothèque, réseaux, favicon). L'énergie de la
piste 1 (touches qui volent, I qui casse) pour l'animation de l'écran titre. Si l'on veut un logo-objet plutôt qu'une
scène, la piste 3 est la plus propre au jeu.

## Fabrication et faisabilité Unity 6 URP

- Tout est maillage construit par Python dans Blender (lettres extrudées, touches biseautées, panneau, bouton, câble,
  éclats) et s'exporte en FBX tel quel.
- Ombrage toon du kit : seuils de lumière, trame demi-teinte en espace écran, liseré de lumière. Se refait en Shader
  Graph URP (rampe + trame en coordonnées écran).
- Contours d'encre : coques inversées livrées comme maillages séparés (le contour décalé est calculé une fois dans
  Blender), pas de Solidify ni de post-process à l'exécution ; contours à plat (lettres sur le bouton, piste 4) en
  maillages plats.
- Liserés d'autocollant (piste 2) et ombres portées : aplats face caméra, à calculer une fois (maillage ou sprite).
- Pour Steam, les logos s'utilisent en PNG ; en jeu, le même logo peut vivre en 3D temps réel à l'écran titre.

## Corrections faites à la revue

- C de FORCE (piste 2) qui se lisait G : la couche d'encre de l'autocollant se voyait dans l'œil du C et le refermait.
  L'œil est rouvert (coupe à 90 %, E écarté) et le liseré blanc le remplit (`sticker(..., fill=[C])`).
- Polygones concaves remplis comme leur enveloppe (normale de face absente avant la triangulation) : I cassé (1),
  plaque (3), coin du panneau et curseur (4). Corrigé dans `logo_bd.poly_data`.
- Curseur de la piste 4 : posé sur le coin cassé, blanc sur blanc, il se lisait comme un éclat ; redressé, réduit,
  posé sur le rouge.
- Traits d'impact de la touche RITA : ils tombaient sur la touche E comme des rayures ; ils sont maintenant jaunes,
  sur la plaque libre.

## Reproduire

Toujours par `render.sh` (un seul Blender à la fois). Depuis `Tools/Blender` :

```
./render.sh logo/C_bd-saturee/logo_1.py <dossier>/logo_1.png
./render.sh logo/C_bd-saturee/logo_1.py <dossier>/logo_1_apercu.png mode=apercu
./render.sh logo/C_bd-saturee/logo_2.py <dossier>/logo_2.png           (idem logo_2_apercu, logo_3, logo_3_apercu)
./render.sh logo/C_bd-saturee/fond_apercu.py <tmp>/fond_hall.png samples=24
./render.sh logo/C_bd-saturee/logo_4.py <dossier>/logo_4.png
./render.sh logo/C_bd-saturee/logo_4.py <dossier>/logo_4_apercu.png mode=apercu plate=<tmp>/fond_hall.png
python3 logo/C_bd-saturee/planche_460.py <dossier> <dossier>/planche_460.png
```

Plusieurs images d'un coup : `./render.sh logo/C_bd-saturee/batch.py <rapport.txt> jobs=<fichier>` (une ligne
« scène sortie arguments » par image ; chemins sans espaces). Les finales sont rendues avec `samples=32`.

Scripts (`Tools/Blender/logo/C_bd-saturee/`) : `logo_bd.py` (module commun : lettres en volume, contours exacts,
liserés d'autocollant, cadrage logo et aperçu), `logo_1.py` à `logo_4.py`, `fond_apercu.py` (couloir du data center
pour l'aperçu 4), `batch.py`, `planche_460.py`. Le kit partagé (`kit.py`, `render.sh`) n'a pas été modifié ; le style
vient de `Tools/Blender/moodboard/C_bd-saturee/style.py`.
