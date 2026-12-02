# Critique · direction A « Néon clinique »

Relecture de directeur artistique, faite le 2 décembre 2026 par un relecteur qui n'a pas fabriqué les images.

Ce qui a été regardé, à 100 % :

- les huit planches du moodboard ;
- les quatre pistes de logo et leur planche capsule.

Elles ont été comparées à cinq références :

- le concept (`PreProd/CONCEPTS.md`, §2) ;
- la key art `keyart/FORCE_QUIT.png` ;
- la bible ;
- la fiche `DIRECTION.md` ;
- les directions B (beige 1998) et C (BD saturée), pour vérifier que A reste distincte. Elle l'est : A est la seule froide, sombre et semi-réaliste.

Les défauts sont classés du plus grave au moins grave. Chaque ligne donne son état :

| État | Sens |
|---|---|
| **Corrigé** | défaut traité et vérifié sur l'image finale |
| **Amélioré** | défaut atténué, pas réglé |
| **Reste** | défaut non traité |

## En bref : les neuf défauts qui comptent

### 1. Des images laiteuses, sans noirs

La brume commence trop près de l'objectif et la profondeur de champ floute le fond. Les images tombent dans des gris moyens.

- C'est surtout le cas de 02 : les 40 % de gauche et le visage de RITA étaient noyés. On le voit aussi en 01, 04 et dans le panneau Refroidissement de 08.
- Cela viole la règle de la fiche « pas de brume qui avale le premier plan ».
- En jeu, c'est la lisibilité qui en souffre.

État : **Corrigé** en 02. **Reste** : le centre de 01 et de 04 est encore clair, comme le fond de Refroidissement.

### 2. Le revendeur (05) est l'image la plus faible

- Le personnage est un jouet gonflé, avec un visage minuscule.
- Sa pose est plantée au centre.
- Une brume brun sodium rappelle l'ambiance « cosy » déjà refusée.

État : **Amélioré**. L'image est recadrée, la tête agrandie et la brume brune enlevée. Le personnage reste à redessiner.

### 3. Le gant du joueur était lilas

Le nitrile pervenche tourne au violet sous AgX. Ce gant posait trois problèmes :

- il jurait avec le violet du quartier Énergie ;
- il contredisait la règle « l'ambre appartient au joueur » ;
- sans poignet, il faisait moufle de jouet.

État : **Corrigé**.

### 4. Les quartiers de 08 ne se lisaient pas tous

| Quartier | Ce qu'on lisait | État |
|---|---|---|
| Vision | des « 0 » verts | **Corrigé** |
| Refroidissement | du béton gris | **Corrigé** |
| Énergie | des câbles | **Reste** |
| Voix | un mur de LED | **Reste** |

### 5. Du texte faux dans l'image

- Le post-it affichait « RIT A. ».
- Une ligne fantôme se décalait sous chaque ligne d'écriture du post-it.
- 04 annonçait « baie détruite » après un seul coup.

État : **Corrigé** partout.

### 6. Des plans de « démo technique »

- Sol Tron et mur de LED en 03.
- Vitrine catalogue en 07.
- Allée symétrique avec un point de fuite central en 01.

C'est propre, mais on a vu ces plans dans cent rendus de datacenter.

État : **Reste**.

### 7. L'ambre Mémoire et l'ambre joueur se confondent

L'ambre bande `#FFB000` est presque l'ambre joueur `#FFB347`. Or la fiche réserve l'ambre au joueur.

État : **Reste**. C'est une décision à prendre.

### 8. Le froid devient monotone

Sur une session de plusieurs heures, glacier, acier et brume lassent. Seuls les coups et les quartiers réchauffent l'image.

État : **Reste**. C'est un risque propre à la direction.

### 9. Ce que l'URP ne fait pas tout seul

- La brume volumétrique et le SSR du caillebotis ne sont pas natifs en URP.
- Les images promettent donc un peu plus que ce qu'on obtient sans travail.

État : **Reste**. Les parades sont listées dans la partie « Faisabilité Unity 6 URP ».

### Hors classement : des textes trop petits

- étiquettes de 9 à 13 px en 03, 06 et sur les logos 2 et 4 ;
- « PIX » à côté de « pixels ».

État : **Reste**.

## Les points signalés par l'auteur

| Point signalé | Diagnostic | État |
|---|---|---|
| 05 : corps jouet, visage petit, soute sombre, cartes illisibles | Juste. En plus : brume brune « cosy », vitres des quais en blanc pur. | Amélioré |
| 02 : visage de RITA délavé | Ce n'était pas la lumière de RITA. La brume démarrait à 3 m et la profondeur de champ à f/4 floutait le fond. | Corrigé |
| 08 : Énergie en câbles, Froid en béton, Vision en anneaux | Juste pour les trois. | Vision et Froid corrigés, Énergie reste |
| 06 : carte qui flotte, étincelles floutées | Juste. | Carte corrigée, étincelles restent |
| 04 : écran dense, « PENSÉE » peu contrasté | Juste. En plus : « détruite » faux, « −2 QI » sur fond clair. | PENSÉE et texte corrigés, densité reste |
| Unity : brume volumétrique, SSR | Juste. Parades plus bas. | Reste (risque noté) |
| Crénage « RIT A. » | Juste. Blender ignore le crénage de la police. | Corrigé (`style.KERN`) |
| Palette froide monotone | Juste. S'y ajoute le conflit ambre Mémoire / ambre joueur. | Reste |
| 01 rendue avec un ancien `style.py` | Rerendue avec le `style.py` actuel : elle se reproduit. Mais elle avait ses propres défauts (gant, post-it). | Corrigé |

## Image par image

### 01_hall.png · l'arrivée dans le hall

- **Grave.** La composition est statique : vue de face, symétrique, point de fuite au centre.
  - C'est l'image d'ouverture et elle ne promet aucune action.
  - Le clavier est le seul objet de jeu.
  - *Reste.* Piste : caméra décalée, RITA hors de l'axe, une baie déjà fendue au premier plan.
- **Grave.** Un bout de gant lilas était coupé au bord droit, et le clavier semblait flotter.
  - *Corrigé* : la main gantée orange entre par le coin bas droit et tient le clavier.
- **Moyen.** Le post-it affichait « RIT A. » et chaque ligne était doublée d'un fantôme flou.
  - *Corrigé.*
- **Moyen.** La brume était gris-blanc plutôt que glacier, avec peu de vrais noirs.
  - *Amélioré* : la brume et sa lueur sont teintées glacier, mais le fond de l'allée reste clair.
- **Moyen.** RITA, vue d'en dessous, se lit mal :
  - la ligne des cheveux fait bandeau ;
  - le casque fait des cornes ;
  - le bout du micro devient un point qui flotte.
  - *Reste.*
- **Léger.** Il n'y avait pas d'ambre dans le cadre, donc pas de couleur du joueur. Le gant orange en apporte un peu.
  - *Amélioré.*
- **Léger.** Le gant au coin se lit presque comme de la peau en petit, et le sous-titre a des espaces larges autour du trait d'union de « puis-je ».
  - *Reste.*

### 02_coup.png · le premier coup (la meilleure image de la série)

- **Grave.** Le tiers gauche était laiteux et RITA délavée, alors qu'elle porte l'humour de l'image.
  - Cause : la brume partait de 3 m de l'objectif et la profondeur de champ à f/4 floutait le fond.
  - *Corrigé* :
    - brume repoussée à environ 16 m de l'objectif, deux fois moins dense, plus bleue et plus fine en hauteur ;
    - réglettes d'allée baissées ;
    - f/11 au lieu de f/4.
  - Luminance moyenne mesurée, sur 255 :

    | Zone | Avant | Après |
    |---|---|---|
    | Tiers gauche | 131 | 101 |
    | Fond d'allée | 137 | 84 |
    | Visage de RITA | 192 | 173 |
- **Grave.** Le gant lilas jurait avec le violet Énergie, et la moufle n'avait pas de poignet.
  - *Corrigé* : nitrile orange fluo, poignet tricot anthracite.
- **Moyen.** Deux zones claires se disputaient l'œil : l'impact et RITA.
  - *Amélioré* : maintenant que le fond est sombre, la diagonale impact → RITA se lit.
- **Moyen.** Le halo des étincelles mange le clavier au point d'impact. On lit mal que c'est le clavier qui frappe.
  - *Reste.*
- **Léger.** Les puces en vol sont brunâtres et les éclats de verre sont dessinés comme des contours blancs.
  - *Reste.*
- **Léger.** Le gant mesure 17 à 22° de teinte : c'est un orange corail plus qu'ambre (34°).
  - *Reste.* À caler dans Unity.
- **Note technique.** Le rendu signale « Shadow buffer full (4439/4096) ». L'image est juste, mais une scène plus chargée perdrait des ombres.
  - En Unity, peu de lumières ombrées.

### 03_rita.png · les cinq états du visage

- **Grave.** L'état ASCII est fait de hachures « / » et « | ». Il se lit comme un hérisson ou un balai, pas comme du texte.
  - Il faut de vrais caractères (@, #, R, A) en DejaVu Sans Mono, gros et peu nombreux.
  - *Reste.*
- **Moyen.** Le smiley final est générique, et c'est l'élément le plus lumineux de la planche. L'œil finit sur l'état le moins drôle.
  - *Reste.*
- **Moyen.** Le sol en grille lumineuse façon Tron et le mur de LED font décor de démo. La moitié haute de l'image est vide.
  - *Reste.*
- **Moyen.** Les légendes font environ 13 px : illisibles en miniature, contre la règle « pas de texte minuscule ».
  - *Reste.*
- **Force.** La chute HD → polygones → pixels → ASCII → smiley raconte le jeu en une ligne. Elle se fait bien en Unity : cinq meshes, ou un shader à paliers.

### 04_interface.png · l'interface en jeu

- **Grave.** L'écran est trop dense : une dizaine de zones à la fois.
  - On y trouve le solde, le QI, les paliers, l'offre, le sous-titre, le sac, le clavier, la pensée et le popup.
  - En jeu, il en faut trois ou quatre à la fois ; le reste doit apparaître à la demande.
  - *Reste.*
- **Moyen.** Le marqueur « PENSÉE » était illisible : bleu pâle sur un fond clair.
  - *Corrigé* : plaque sombre, losange épaissi, texte plus gros.
- **Moyen.** « baie B-12·044 détruite » s'affichait après un coup, alors que la vitre est seulement étoilée.
  - *Corrigé* : « touchée ».
- **Moyen.** Le « −2 QI » ambre se pose sur la mezzanine claire et perd son contraste.
  - *Reste.*
- **Léger.** La jauge abrège « PIX », alors que la fiche dit « pixels ».
  - *Reste.*
- **Léger.** Les boucles de câbles bleus sur les baies se lisent comme des gribouillis.
  - *Reste.*
- **Léger.** Le décor derrière l'interface est calme, avec un centre laiteux : l'interface raconte un combat, le décor non.
  - *Reste.*
- **Léger.** Les cadres à crochets d'angle sont un cliché du genre, mais cohérent avec la fiche.
  - *Accepté.*

### 05_revendeur.png · le revendeur sur le parking

- **Grave.** Le personnage est un jouet.
  - Corps de métaballes gonflé, moufles, pose plantée au centre.
  - Les lunettes noires cachent les yeux.
  - C'est le seul second rôle humain du jeu, et il n'a ni silhouette ni attitude.
  - *Amélioré* :
    - caméra basse et rapprochée ;
    - tête ×1,4 ;
    - contre-jour froid qui le détache du fond ;
    - il tient une carte graphique lisible.
  - *Reste* : son dessin est à refaire.
    - Silhouette longue et voûtée, mains nues.
    - Une vraie attitude de marchand, par exemple ouvrir son blouson plein de puces.
    - Des yeux visibles.
- **Grave.** Une brume brun sodium couvrait tout le fond.
  - Cause : la lumière chaude de la camionnette se diffusait dans la brume.
  - C'est l'ambiance « cosy » déjà refusée, et cela cassait la règle « une seule source chaude par plan ».
  - *Corrigé* :
    - lumière de soute moitié moins forte et resserrée ;
    - brume allégée ;
    - le chaud reste dans la camionnette, le reste de la nuit est glacier.
- **Moyen.** L'intérieur de la camionnette était noir et la pile de cartes graphiques illisible.
  - *Amélioré* : la soute est éclairée et lisible. Le stock du fond reste petit.
- **Moyen.** Les fenêtres des quais étaient en blanc pur, comme un placeholder.
  - *Corrigé* : bleu glacier.
- **Moyen.** Le tableau des prix était coupé.
  - *Corrigé* : il est entier et lisible.
  - *Reste* : la caisse et l'affichette de la porte touchent encore le bord droit.
- **Léger.** Les flaques se lisaient comme des trous.
  - *Corrigé* : elles sont hors cadre.
- **Force.** RITA dans le ciel, la vallée et les tours de refroidissement : le monde existe autour du jeu.

### 06_butin.png · le butin au sol

- **Grave.** La carte graphique flottait au-dessus du caillebotis, sans contact ni ombre de contact.
  - *Corrigé* : elle est posée dans le tas et des puces débordent sur son bord.
- **Moyen.** Les puces se lisaient comme des carrés gris.
  - *Amélioré* : une soixantaine de puces à capot doré s'ajoutent.
  - *Reste* : les capots sont encore un peu pâles.
- **Moyen.** La profondeur de champ change les étincelles du fond en bokeh, et le geste de la frappe se perd.
  - *Reste.* Le plan macro l'assume, mais il n'y aura pas de profondeur de champ en jeu.
- **Léger.** Les grosses mailles du caillebotis montrent du vide dessous.
  - *Reste.*
- **Léger.** Les sous-légendes de prix font environ 9 px.
  - *Reste.*

### 07_outils.png · les six paliers d'outils

Image non modifiée.

- **Grave.** C'est une vitrine catalogue statique : six objets alignés comme en boutique, sans geste ni personnage, hormis le robot.
  - *Reste.* Piste : chaque outil en pleine action, en vignettes.
- **Moyen.** Les casiers rétroéclairés sont délavés : le fond est plus lumineux que les outils.
  - *Reste.*
- **Moyen.** De petits outils pendent dans le vide, sans crochet.
  - *Reste.*
- **Moyen.** La grenade IEM se lit comme une lanterne ou une pile.
  - *Reste.*
- **Léger.** Des rouges saturés apparaissent hors du quartier Voix, contre la règle de la fiche.
  - *Reste.*

### 08_quartiers.png · les cinq quartiers

- **Grave.** Vision : les anneaux verts des façades se lisaient « 0 », pas « cartes graphiques ».
  - *Corrigé* : une carte graphique éjectée vole vers l'objectif au milieu de l'allée, avec des éclats de verre verts. Le panneau se lit d'un coup et il s'y passe quelque chose.
- **Grave.** Refroidissement : en contre-jour pur, les tuyaux étaient des silhouettes gris-bleu, du béton plutôt que du givre.
  - *Corrigé* :
    - givre plus blanc dans `m_frost` ;
    - projecteur froid de face, sans effet sur la brume ;
    - brume et contre-jour baissés.
- **Moyen.** Mémoire : l'ambre bande se confond avec l'ambre joueur.
  - *Reste.* Voir la recommandation dans la partie « Faisabilité Unity 6 URP ».
- **Moyen.** Énergie : vues d'en dessous, les barres de jeu de barres se lisent comme des câbles pendus.
  - *Reste.* Piste : barres plates rectangulaires en cuivre, plus courtes.
- **Moyen.** Voix : on voit un mur de LED rouges aux cordons trop fins, et le standard téléphonique ne se lit pas.
  - *Reste.* Piste : cordons trois fois plus épais, fiches en laiton, un robot opérateur.
- **Force.** Cinq couleurs, cinq matières : la planche donne envie de traverser les quartiers.

## Logos

Aucun logo n'a été modifié.

### Piste 1 · ENSEIGNE

- **Force.** C'est la plus lisible en capsule Steam, et le Q décroché raconte le coup.
- **Grave.** Le titre est glacier sur un fond glacier. C'est la couleur de RITA et non celle du joueur, et le titre se fond dans le décor.
- **Moyen.** Le lettrage SIGNAL à pans coupés reste dans un registre sport ou tech attendu.
- **Moyen.** Le reflet qui balaie l'acrylique fait effet tout prêt.

### Piste 2 · TOUCHES

- **Force.** C'est la plus proche de la key art et la plus chaude.
- **Grave.** La croix orange du switch se lit « FORCE+ ».
- **Moyen.**
  - Les légendes des touches font environ 11 px en capsule.
  - Le bloc est très large.
  - La touche Entrée est bleue, alors que celle de la key art est rouge.

### Piste 3 · AFFICHEUR

- **Grave.** L'afficheur 16 segments est générique :
  - le Q se lit O ;
  - l'étoile d'impact se lit comme un deux-points ;
  - le sous-titre est en anglais (DATACENTER SMASHER) ;
  - le registre est celui de l'arcade, pas celui du jeu.
- **Usage.** Elle servira à l'écran-titre animé ou au HUD, pas comme logo.

### Piste 4 · RITA

- **Force.** C'est la plus incarnée : RITA y est un personnage.
- **Grave.** La plaque est en cuivre brun au lieu d'un ambre lumineux, et la tête ressemble à un bocal ou à un casque.
- **Moyen.**
  - Le gag ne se lit qu'une fois expliqué.
  - La plaque RITA fait environ 9 px en capsule.
  - Le format est haut, mal adapté à la capsule.

### Recommandation

Je confirme l'avis de l'auteur, avec une correction de couleur :

- reprendre le lettrage de la piste 1 en **ambre** (le joueur) plutôt qu'en glacier ;
- le poser sur la plaque ou le visage glacier de la piste 4 (RITA).

Le conflit des deux couleurs devient alors le logo.

## Faisabilité Unity 6 URP

### Ce qui passe tel quel

- Voyants par milliers : émissif instancié, avec un hash par instance.
- RITA : unlit additif, à paliers.
- Étincelles : VFX Graph.
- Vitre étoilée : decal et mesh préfracturé.
- Encre du post-it : decal ou texture.
- Interface : UI Toolkit.

### Ce qui demande du travail

- **Brume volumétrique.** URP n'en a pas.
  - Prévoir dès le départ des cartes de brume douces, un brouillard de hauteur et un raymarch léger pour les plans héros.
  - Les images ne doivent plus dépendre de la brume pour séparer les plans : c'est la leçon de 02.
- **SSR du caillebotis.** Il faut une Renderer Feature, ou des sondes de réflexion en box projection, qui feront moins brillant que les images.
- **Profondeur de champ.** Elle sert dans les planches, pas en jeu. La lisibilité ne doit pas en dépendre ; 02 est passée à f/11.
- **Ombres.** 02 dépasse déjà le buffer d'ombres d'EEVEE. En Unity, deux ou trois lumières ombrées par plan au maximum, tout le reste en émissif.
- **Personnages en métaballes** (revendeur, gant) : à remailler et à rigger proprement.

### Couleur Mémoire

Je recommande l'une de ces deux options :

- **Option 1.** Passer le quartier Mémoire en orange-rouge de bande magnétique, `#FF7A1A`, ou en cuivre.
- **Option 2.** Garder `#FFB000` et retirer l'ambre de tout ce qui n'est pas du butin dans ce quartier.

## Ce qui a été corrigé

Les originaux sont dans `/private/tmp/claude-501/-Users-simonpaterlo-Downloads-Jeu-Claude/bd4e2763-dbbd-4b3d-98d6-973867736567/scratchpad/moodboard/A_neon-clinique/critique/` :

- les huit images d'origine dans `orig_images/` ;
- les scripts et la fiche d'origine dans `orig_scripts/`.

Ce dossier est temporaire.

`kit.py` et `render.sh` n'ont pas été touchés. Les ajouts au module de la direction, `style.py`, gardent le comportement par défaut : les logos et les autres scènes se rendent comme avant.

1. **02_coup : brume, éclairage et netteté.**
   - Brume repoussée de 3 m à environ 16 m de l'objectif, deux fois moins dense, teintée glacier et plus fine en hauteur.
   - Réglettes d'allée baissées.
   - RITA moins désintégrée.
   - f/11 au lieu de f/4.
2. **Gant du joueur** (`style.m_glove`, `style.m_cuff`, utilisés en 01 et 02).
   - Le nitrile pervenche, qui virait au lilas, devient du nitrile orange fluo `#F06400` avec picots d'adhérence.
   - Un poignet tricot anthracite s'ajoute.
3. **05_revendeur : recomposition.**
   - Caméra basse et rapprochée.
   - Tête ×1,4.
   - Lumière de soute divisée par deux et resserrée : la brume brune disparaît.
   - Contre-jour froid sur le personnage.
   - Fenêtres des quais en glacier.
   - Tableau des prix entier.
   - Caisse rapprochée du centre.
4. **01_hall : revérification.**
   - Rerendue avec le `style.py` actuel.
   - La main gantée tient le clavier depuis le coin bas droit.
   - Brume teintée glacier.
5. **Post-it en 01, 02 et 04.**
   - Le crénage par paires de lettres (`style.KERN`, `text_obj(kerning=True)`) donne « RITA. » au lieu de « RIT A. ».
   - L'encre est un objet sans ombre portée, ce qui supprime le texte fantôme.
6. **04_interface : texte.**
   - Le marqueur « PENSÉE » est lisible.
   - « détruite » devient « touchée ».
7. **06_butin : la carte et les puces.**
   - La carte graphique est posée dans le tas.
   - Des puces à capot doré (`chip_proto(lid=True)`) s'ajoutent.
8. **08_quartiers : Vision et Refroidissement.**
   - Vision : carte graphique éjectée avec éclats verts.
   - Refroidissement :
     - givre blanc ;
     - projecteur froid de face, sans effet sur la brume ;
     - brume et contre-jour baissés.

Bilan : 36 images rendues, en 39 appels à `render.sh`. Trois de ces appels étaient des diagnostics sans image, dont une construction à blanc de 07 pour vérifier que son robot au post-it passe toujours avec le nouveau `style.py`. Les brouillons sont à 50 %, les finales à 1920 × 1080. Le pic de mémoire était inférieur à 0,8 Go.

## Ce qui reste, du plus grave au moins grave

1. **05.** Le revendeur est à redessiner : silhouette, attitude, yeux visibles. La caisse et l'affichette touchent le bord droit.
2. **07.** Vitrine catalogue statique, casiers délavés, outils qui flottent, grenade IEM peu lisible, rouges hors du quartier Voix.
3. **03.** État ASCII en hachures, smiley trop lumineux, sol Tron, légendes de 13 px.
4. **04.** Interface trop dense, « −2 QI » sur fond clair, « PIX », câbles en gribouillis.
5. **08.**
   - Énergie : les barres se lisent comme des câbles.
   - Voix : cordons trop fins.
   - Mémoire : l'ambre se confond avec celui du joueur. Décision à prendre.
6. **01.** Composition statique et symétrique, RITA avec cornes et point de micro, gant presque couleur peau en petit.
7. **02.** Le halo cache le clavier à l'impact, le gant tire sur le corail, le buffer d'ombres est plein.
8. **06.** Capots dorés pâles, étincelles en bokeh, légendes de 9 px.
9. **Logos.** Aucune piste modifiée :
   - 1 : glacier sur glacier ;
   - 2 : « FORCE+ » ;
   - 3 : générique ;
   - 4 : cuivre brun.
10. **Direction.**
    - Monotonie du froid sur la durée.
    - Brume volumétrique et SSR à reconstruire en URP.

## Verdict

Néon clinique est la direction la plus fidèle à la key art et la plus lisible en jeu, parce que le froid de RITA contre l'ambre du joueur fait claquer chaque coup, mais elle glisse vite vers le « datacenter générique » laiteux et monotone, et ne tiendra que si l'on impose des noirs profonds, une brume repoussée au fond, des quartiers très typés et des seconds rôles bien plus forts que le revendeur actuel.
