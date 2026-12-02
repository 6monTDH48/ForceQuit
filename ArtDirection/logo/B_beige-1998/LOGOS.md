# FORCE QUIT · logos de la direction B « Beige 1998 »

Quatre pistes nettement différentes. Toutes sont rendues dans Blender 5.2 (EEVEE, transformée « Khronos PBR Neutral ») par des scripts Python : lettres, écrans, papier, comptoir, touches, éclats et étincelles sont des maillages et des shaders construits par script. Aucune image n'est générée par IA ni dessinée à la main.

Toutes les pistes suivent la palette de la direction :

- **Beige** des plastiques de 1998 (neuf et jauni) pour les objets.
- **Vert phosphore** pour RITA et ses écrans.
- **Rouge pizzeria** pour l'accent, avec le **damier rouge et blanc** de la signalétique.
- **Encre** chaude pour les noirs, jamais de noir pur.

Chaque piste montre le geste du jeu ou sa conséquence : un coup de clavier, une machine qui déraille.

| Piste | Nom testé | Lettrage du titre | Licence | Capsule 460 × 215 |
|---|---|---|---|---|
| 1 · PLASTIQUE | FORCE QUIT (+ pastille « −2 QI ») | Fredoka Bold extrudée | SIL OFL 1.1 | très lisible (capitales d'environ 55 px) |
| 2 · ÉCRANS | FORCE QUIT | DejaVu Sans Mono sur écrans cathodiques | Bitstream Vera / DejaVu (libre) | lisible (lettres d'environ 28 px) |
| 3 · LISTING | FORCE QUIT + « IL N'Y A PAS D'INTERRUPTEUR. » | glyphes matriciels dessinés pour le logo | aucune (création du projet) | titre lisible (environ 25 px), sous-titre limite (environ 8 px) |
| 4 · ACCUEIL | FORCE QUIT + RITA | Inter Display Black en relief | SIL OFL 1.1 | titre lisible (environ 24 px), « RITA » limite (environ 8 px) |

## Fichiers

Chaque piste a deux fichiers :

- `logo_N.png` : le logo sur fond transparent, 2400 px de large. Le halo des matières lumineuses (phosphore, étincelles, voyants) est déjà dans l'alpha.
- `logo_N_apercu.png` : le logo posé sur un fond de la direction, 1920 × 1080. Le fond est l'allée du hall 1 avec RITA géante, en profondeur de champ courte (`fond_apercu.py`), sans interface.

`planche_460.png` est le test de lisibilité. Pour chaque piste, elle montre :

- le logo réduit à 440 px de large sur beige, sur encre et sur blanc nappe ;
- l'aperçu réduit ;
- une vraie capsule Steam 460 × 215, où le fond est recadré au format 2,14:1 et le logo est plus petit qu'à 460 px.

Les logos sont rendus à 2800 px, puis recadrés et réduits à 2400 px, sans agrandissement.

## 1 · PLASTIQUE, « FORCE QUIT »

**Idée** : FORCE QUIT est moulé dans le plastique beige des PC de 1998.

- Les lettres sont épaisses, aux gros arrondis. La face est claire, les flancs plus sombres, en deux beiges (neuf et jauni, comme un parc de machines d'âges différents).
- Des détails de boîtier sont moulés dans les lettres :
  - des ouïes dans le F ;
  - trois baies de lecteurs dans le E (CD, disquette, CD) ;
  - un bouton d'alimentation et deux voyants dans le I, avec un post-it « NE PAS ÉTEINDRE » ;
  - un afficheur rouge « 66 » dans la barre du T, comme la fréquence en façade des tours de l'époque.
- Le Q vient de prendre un coup de clavier : il est fêlé (cassure de Voronoï, plastique blanchi aux cassures), sorti de la ligne et penché. Des éclats, des puces et des broches, les touches Échap, F4 et Alt et une gerbe d'étincelles en partent.
- Une pastille rouge « −2 QI » jaillit du coup : c'est le compteur du jeu, et la blague de la piste.

**Lettrage** : Fredoka Bold, SIL Open Font License 1.1, « Copyright 2016 The Fredoka Project Authors » (`Tools/Blender/fonts/Fredoka-Bold.woff2` et `Fredoka-OFL.txt`).

- Le texte est converti en maillage, soudé, puis découpé en une lettre par objet : chaque lettre peut bouger, casser ou recevoir ses détails.
- L'OFL autorise l'usage commercial, logo compris. Seule la revente du fichier de police est interdite.
- Le post-it et la pastille sont aussi en Fredoka. Les légendes des touches sont en Inter (SIL OFL 1.1), avec DejaVu Sans Mono pour les symboles.

**Forces**

- Le titre est fait de la matière du jeu : le plastique qu'on va casser. On comprend le geste sans lire.
- Deux lignes courtes et des lettres très grasses : en capsule, les capitales font environ 55 px de haut. C'est la plus lisible des quatre.
- Le Q cassé et la pastille « −2 QI » racontent la boucle de jeu (on frappe, RITA perd des points) et se déclinent tels quels dans le HUD.
- Elle s'anime facilement : le Q intact pour les menus, le Q qui saute pour l'écran-titre, le I seul (bouton d'alimentation) comme icône.

**Faiblesses**

- Beige sur beige : sur un décor clair de la direction, le titre perd du contraste. L'ombre portée ou un voile sombre sont nécessaires.
- Les détails moulés (baies, voyants, afficheur) disparaissent en capsule. Ils ne servent qu'en grand format.
- Fredoka est aussi la police de la direction C : les deux pistes se ressemblent par la forme des lettres.
- RITA est absente.

**Faisabilité Unity 6 URP**

- Les lettres sont des maillages exportés en FBX, une lettre par objet. Le plastique est un URP Lit avec un Shader Graph de jaunissement par bruit en coordonnées monde.
- Le Q est un prefab pré-fracturé (morceaux de Voronoï calculés dans Blender) qui saute à l'impact.
- Les étincelles et les éclats sont un VFX Graph ou un Particle System, et le halo vient du Bloom URP.

## 2 · ÉCRANS, « FORCE QUIT »

**Idée** : une pile branlante de moniteurs cathodiques beiges, une lettre par écran, écrite en phosphore vert, l'écriture de RITA.

- FORCE est sur la rangée du haut, QUIT dessous, en pyramide renversée. Les boîtiers mélangent beige neuf et beige jauni.
- Le clavier du joueur est planté dans l'écran du E : la dalle s'étoile, des éclats de phosphore et des touches s'envolent, le moniteur bascule.
- Le cordon spiralé du clavier pend, fiche au bout.

**Lettrage** : DejaVu Sans Mono, fournie avec Blender. Sa licence est libre (Bitstream Vera, avec les ajouts DejaVu dans le domaine public) et autorise l'usage commercial et le rendu dans un logo.

- Chaque lettre est pré-rendue en blanc sur noir, épaissie par dilatation d'image (sans les pointes que crée l'option « offset » de Blender), puis affichée par le shader d'écran de la direction : balayage, verre bombé, vignettage.

**Forces**

- Le titre est écrit par l'adversaire, sur ses propres écrans : c'est la piste la plus « RITA » sans montrer son visage.
- Le vert phosphore dans le beige est la signature de la direction. Les écrans portent leur propre fond noir : le titre tient sur tous les fonds.
- Elle s'anime toute seule : lettres qui clignotent, un écran qui s'éteint, le E qui grésille sous le clavier.
- Un écran-lettre seul (le Q, ou le E frappé) fait une icône.

**Faiblesses**

- Neuf écrans se lisent lettre par lettre, moins vite qu'un mot d'un seul bloc.
- Neuf écrans prennent de la place pour peu de lettres : en capsule, les lettres tombent à environ 28 px, deux fois moins que la piste 1.
- DejaVu Sans Mono reste une police standard, sans caractère propre.
- Le E frappé est la lettre la moins lisible, à cause des fêlures.

**Faisabilité Unity 6 URP**

- Le moniteur est le prefab d'écran du jeu, avec le même Shader Graph d'écran cathodique et une texture par lettre.
- La dalle étoilée est un maillage pré-fracturé, et les éclats et étincelles sont des particules.

## 3 · LISTING, « FORCE QUIT » + « IL N'Y A PAS D'INTERRUPTEUR. »

**Idée** : une imprimante matricielle beige, qui tressaute, crache une bannière sur du papier listing.

- Le papier a des bandes vertes, des trous d'entraînement et des pointillés de pliage, comme en 1998.
- FORCE QUIT est imprimé en gros caractères matriciels. Dessous, à l'encre rouge du ruban bicolore, la consigne du post-it du jeu : « IL N'Y A PAS D'INTERRUPTEUR. »
- La bannière ondule, son bout se vrille, retombe et s'empile en accordéon. Une bande perforée arrachée volette près de l'imprimante.
- Les imprimantes qui impriment toutes seules sont un indice de l'intrigue.

**Lettrage** : des glyphes matriciels dessinés pour le logo (`listing.py`). Il n'y a aucune police et aucune licence.

- Le titre utilise des lettres de 8 × 10 gros pixels, chacun imprimé en 2 × 2 points. Le Q descend sous la ligne.
- Le sous-titre est en 5 × 7 points, avec une apostrophe étroite.
- L'encre est un shader : un petit masque (1 pixel = 1 point) est lu en filtrage « au plus proche », puis chaque point est arrondi, bave un peu et s'use avec le ruban.

**Forces**

- C'est la piste la plus singulière, propre à l'époque et à la direction, et la seule qui teste une phrase.
- Le sous-titre pose le ton du jeu (humour sec, menace) et teste un nom long sans toucher au titre.
- Le texte est une donnée. Changer la phrase ou la langue tient en une ligne (argument `sub=` de `logo_3.py`, par exemple « THERE IS NO OFF SWITCH. » si les glyphes manquants sont ajoutés).
- Le papier est son propre fond : le titre tient sur tous les fonds.
- Le même papier peut sortir des imprimantes dans le jeu.

**Faiblesses**

- C'est la moins explosive : il n'y a pas de coup visible, et l'énergie tient au mouvement du papier. Elle risque une lecture « calme ».
- Le format est très large (environ 2,9:1) : en capsule, le titre fait environ 25 px de haut et le sous-titre environ 8 px, à la limite de la lecture.
- La bannière d'imprimante est un code visuel connu : la piste se distingue par le sous-titre et l'imprimante, pas par le lettrage.

**Faisabilité Unity 6 URP**

- La bannière est un ruban maillé le long d'une spline, généré dans Blender ou à l'exécution.
- Le papier est un Shader Graph : masque en filtrage « Point », points procéduraux, bandes vertes et alpha clip pour les trous et le bord déchiré. L'imprimante est un prop.

## 4 · ACCUEIL, « FORCE QUIT » + RITA

**Idée** : RITA tient l'accueil.

- Un comptoir de réception beige porte FORCE QUIT en grandes lettres rouges en relief, comme l'enseigne d'une entreprise, sous un liseré à damier rouge.
- Sur le comptoir, l'écran cathodique de RITA est coiffé d'un vrai casque de standardiste : arceau, écouteurs, perche et micro.
- Un clavier lancé frappe le coin de la dalle : le verre s'étoile, des éclats de phosphore, de plastique et des touches (Échap, F4, Suppr, Alt) s'envolent avec des étincelles.
- RITA panique : yeux ronds, pupilles en tête d'épingle tournées vers le coup, sourcils hauts, grimace aux dents serrées, gouttes de sueur.
- Devant elle, sa plaque de bureau : RITA. À l'autre bout, une sonnette d'accueil attend.

**Lettrage** : Inter Display Black, SIL Open Font License 1.1.

- C'est l'instance figée (taille optique 32, graisse 900) du fichier variable Inter livré avec Blender. Blender ne sait lire que l'instance par défaut d'une police variable : `fonts_ttf.py` produit l'instance avec fontTools. La plaque RITA utilise la même police.
- Le visage est la tête de RITA du module de style de la direction (la même que dans la key art), avec une expression refaite pour le logo.

**Forces**

- C'est la seule piste qui montre le personnage : une mascotte et le conflit du jeu (le joueur contre la standardiste) en une image.
- Le nom long « FORCE QUIT + RITA » se lit sans effort, grâce à la plaque de bureau.
- Le comptoir est son propre fond : le titre rouge sur crème tient sur tous les fonds. En capsule, il fait environ 24 px de haut.
- L'humour est immédiat : un casque sur un écran, une sonnette d'accueil, une grimace.
- Le décor sert aussi au jeu : l'accueil peut être le premier niveau ou le menu principal.

**Faiblesses**

- C'est plus une vignette qu'un logo : pour les petits formats et l'icône, il faudra une version réduite (la façade seule, ou l'écran de RITA seul).
- Inter est une police très répandue et neutre. C'est la composition qui porte l'identité, pas le lettrage.
- Le visage reste petit en capsule : l'expression se perd en dessous d'environ 300 px de large, et la plaque « RITA » descend à environ 8 px.
- Il y a beaucoup d'éléments (comptoir, écran, clavier, touches, sonnette, plaque).

**Faisabilité Unity 6 URP**

- Le comptoir et les lettres sont des maillages simples. Le damier est un Shader Graph.
- L'écran utilise le même Shader Graph d'écran cathodique avec la texture du visage, ou une RenderTexture de la tête 3D de RITA en direct.
- Le clavier et les touches sont les props du jeu, et les éclats et étincelles des particules.

## Recommandation

Ce choix revient à l'équipe. Mon avis :

- La piste 4 « ACCUEIL » est la plus complète pour la page Steam : titre très lisible, personnage, humour et nom long dans une seule image.
- La piste 1 « PLASTIQUE » est le meilleur logo pur. Le titre est la matière du jeu, et c'est la plus lisible en petit : elle ferait l'écran-titre et l'icône.
- Les deux se combinent bien : les lettres en plastique beige de la piste 1 peuvent remplacer les lettres rouges sur la façade du comptoir de la piste 4.
- Le sous-titre de la piste 3, « IL N'Y A PAS D'INTERRUPTEUR. », mérite d'être gardé quelle que soit la piste retenue.
- La piste 2 est la plus proche de l'univers de RITA, mais la plus lente à lire.

## Refaire les images

Tous les scripts sont dans `Tools/Blender/logo/B_beige-1998/` :

- `logo_b.py` : le module commun (scène, éclairage, mots en volume, fracture, cadrage automatique, finitions) ;
- `post.py` : le halo et le recadrage, les aperçus, les capsules et la planche (python3 + PIL) ;
- `listing.py` : les glyphes matriciels et le shader du papier listing ;
- `fonts_ttf.py` : les polices statiques tirées des polices autorisées (Fredoka en ttf, instances d'Inter) ;
- `fond_apercu.py` : le fond des aperçus.

Commandes, depuis `Tools/Blender/` (les sorties en chemin absolu) :

```
./render.sh logo/B_beige-1998/logo_N.py "$PWD/../../ArtDirection/logo/B_beige-1998/logo_N.png" samples=64
./render.sh logo/B_beige-1998/fond_apercu.py <fond.png> samples=48
python3 logo/B_beige-1998/post.py apercu <logo_N.png> <fond.png> <logo_N_apercu.png> w=0.62 cy=0.58 veil=0.55
python3 logo/B_beige-1998/post.py capsule <logo_N.png> <fond.png> <capsules>/capsule_N.png w=0.9 hmax=0.9
python3 logo/B_beige-1998/post.py planche <planche_460.png> <dossier des logos> caps_dir=<capsules>
```

Réglages des aperçus : piste 1 `w=0.62 cy=0.58 veil=0.55`, piste 2 `w=0.64 cy=0.58 veil=0.55`, piste 3 `w=0.74 cy=0.6 veil=0.5`, piste 4 `w=0.56 cy=0.56 veil=0.45`. Le voile est une ombre douce couleur encre derrière le logo, pour qu'il se détache du hall.

Un brouillon se rend avec `pct=50 samples=16`. La piste 2 a été rendue avec `core=0.15 fill=0.6 key=0.85`.
