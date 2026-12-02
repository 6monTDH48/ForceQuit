# Trois concepts

2026-11-30. Construits à partir de `Research/tendance.md`.

Commun aux trois : jeu solo en vue subjective, 4 à 6 h pour la fin, environ 7,99 $, une vraie fin mise en scène puis un mode libre, en français et en anglais. Titres en anglais pour Steam. Aucun jeu Steam ne porte ces titres ni ne repose sur ces principes.

**Idées écartées en route**, parce qu'un jeu existant les occupe déjà :
- vider un lac à la cuillère : *Don't Drain The Lake*, *Drink the Ocean*, *Sip Fisher* ;
- ouvrir un cadeau géant : *CRACK*, l'œuf géant à ouvrir ;
- aspirer les nuages : *Moon Sweepers*, nettoyer la Lune à la brosse à dents ;
- dégeler une ville prise dans la glace : *Meltopia* ;
- pêcher un monstre : *Kaiju Fishing* ;
- un incrémental de dominos : *Infinidomino*.

---

## 1. SHEAR MOUNTAIN

**Pitch** : la montagne qui domine ton village est un mouton géant endormi, et tu n'as qu'une paire de ciseaux à ongles pour le tondre.
**Accroche Steam** : « The mountain is a sheep. You have nail scissors. »

**Boucle**
1. **Tondre** : on maintient le clic et on balaie. Chaque passage enlève une bande de laine ; une passe continue détache une toison d'un seul tenant et multiplie le gain.
2. **Récolter** : les pelotes dévalent la pente.
3. **Vendre ou convertir** : au village, on vend la laine brute à la coopérative, ou on la fait filer et tricoter pour qu'elle vaille plus.
4. **S'améliorer** : outils, équipement d'escalade, aides.
5. **Tondre plus large et plus haut.**

**Le hook systémique** : la peau tondue a froid. Avec trop de peau à l'air, le mouton frissonne (le sol tremble sous tes pieds), puis se retourne dans son sommeil, ce qui déplace les zones et t'envoie rouler. Pour continuer, on couvre les parties tondues de couvertures tricotées avec sa propre laine. Chaque pelote devient soit de l'argent, soit du confort pour la bête. Il n'y a pas d'échec, mais un vrai arbitrage.

**Paliers d'outils**
1. Ciseaux à ongles : une mèche à la fois
2. Forces de berger
3. Tondeuse électrique à rallonge (la longueur du câble limite la zone, puis vient la batterie)
4. Tondeuse autoportée à crampons, pour grimper sur les flancs
5. Moissonneuse-tondeuse : de larges andains sur le dos plat
6. Dirigeable-rasoir, pour la tête et les oreilles

En parallèle : crampons, grappin, puis parapente rembourré de laine. L'automatisation arrive vers la 2e heure : les tricoteuses du village, puis l'usine de tricot.

**Ce qui change à l'écran**
- La montagne blanche se couvre de bandes rose poudré là où tu passes, et sa forme se révèle : une patte, un flanc, une oreille, un œil fermé.
- Chaque région a sa laine : pleine de bardane sur les pattes, croûtée de boue sous le ventre, feutrée sur le dos, une toison dorée sous le collier.
- Le mouton réagit : chair de poule, frissons, ronflements qui soufflent comme des rafales.
- Au village, les balles de laine s'empilent, la filature devient usine, les habitants portent des pulls et les ponts se couvrent de tricot.

**Le mystère**
- Dans la laine dorment des objets de plusieurs siècles : une houlette grande comme un arbre, une cloche gravée d'un nom effacé, des cartes postales anciennes où la montagne n'existe pas encore.
- Depuis le dos du mouton, on finit par voir que les autres sommets de la vallée respirent aussi. C'est tout un troupeau qui dort.
- La fin : tondu, le mouton se réveille de froid et le village lui enfile un pull géant tricoté avec ta laine. Un sifflement lointain retentit, et toute la chaîne de montagnes se lève et s'en va.

**Trois moments à partager**
1. Tondre son prénom ou un dessin géant sur le flanc, puis le photographier depuis le parapente.
2. L'éternuement : la montagne éternue et t'envoie voler jusqu'à la fontaine du village.
3. Un œil grand comme un lac s'entrouvre pendant que tu tonds la tête.

**Pourquoi c'est fun au-delà de la blague**
- La tonte est un geste qui s'apprend (trajectoires propres, toisons entières) et qui apaise.
- Le terrain est vivant et vertical : chaque équipement d'escalade ouvre une région.
- L'arbitrage entre laine vendue et couvertures donne de vraies décisions.
- Dessiner dans la laine laisse chaque joueur créer sa propre image.

**Risques techniques**
- La fourrure d'une bête grande comme une montagne : shader à coques près du joueur, carte de normales au loin.
- Le masque de tonte, peint dans une texture : les UV du modèle Meshy devront être refaits dans Blender.
- Une surface qui respire : fausse respiration en vertex shader, plateforme mobile pour le joueur.
- Le troupeau final : Meshy ne sait riguer que des humanoïdes, donc rig simple dans Blender ou animation procédurale.

**Intention artistique** : un diorama pastoral, tactile et chaleureux : collines vert tendre, laine crème gonflée comme des cumulus, peau rose poudré, lumière dorée de fin d'été. Des formes rondes et dodues, des matières douces (laine, tricot, bois peint), un village miniature aux toits rouges.

**Voisins sur Steam**
- *Only Sheep* : des moutons broutent une montagne d'herbe.
- *Sheepscape* : la tonte en mini-jeu dans une ferme.
- *A Game About Cutting Grass* : 4 avis, preuve que la tonte seule ne suffit pas. D'où la créature vivante et le froid.

---

## 2. HAUL AWAY

**Pitch** : un matin, la marée dépose sur ta plage une corde qui file jusqu'à l'horizon ; tu tires, et elle ne finit jamais.
**Accroche Steam** : « There's a rope on the beach. It doesn't end. Pull. »

**Boucle**
1. **Haler** : clics alternés main gauche, main droite, avec du poids et des à-coups.
2. **Récolter** : la corde s'enroule en tas, et tout ce qui y est accroché arrive : coquillages à perles, bouteilles, caisses, ancres, épaves.
3. **Vendre ou convertir** : la corde se vend au mètre au cordier, les trouvailles au brocanteur. On peut aussi garder la corde pour construire : ponts, filets de pêche qui rapportent tout seuls, tyroliennes qui ouvrent des raccourcis.
4. **S'améliorer** : outils et aides.
5. **Tirer plus fort.**

**Le hook systémique** : de l'autre côté, quelque chose tire aussi. Les contre-coups suivent un rythme qu'on apprend à lire : tenir quand ça tire, haler quand ça lâche. Les objets coincés obligent à choisir entre couper (rapide, mais l'objet est perdu) et haler (lent, mais précieux).

**Paliers d'outils**
1. Les mains nues
2. Gants et harnais : tirer avec tout le corps
3. Le cabestan : tourner en marchant
4. Le tracteur du port
5. Le treuil à vapeur
6. Tout le village : une ligne de tir à la corde qui s'allonge à chaque habitant recruté

**Ce qui change à l'écran**
- La corde enroulée forme des collines, puis des montagnes, sur la plage.
- Le port se couvre de ponts suspendus, de filets, de balançoires et de tyroliennes faits de ta corde.
- Les objets remontés sont de plus en plus anciens et étranges.
- Au large, une ombre se rapproche, puis un phare.

**Le mystère**
- Qui tient l'autre bout ? Des bouteilles accrochées à la corde contiennent des messages qui répondent aux tiens (« Arrêtez de tirer si fort, on a renversé la soupe »).
- Les vieilles cartes montrent une île deux fois plus grande.
- Au bout de la corde se trouve l'autre moitié de l'île, partie à la dérive il y a deux siècles. Ses habitants tirent eux aussi, depuis le début.
- La fin : les deux moitiés se ressoudent pendant une fête des retrouvailles, puis le mode libre s'ouvre.

**Trois moments à partager**
1. Le premier contre-coup, qui te traîne dans les vagues.
2. Une épave entière qui sort de l'eau, accrochée à la corde, et s'échoue sur la plage.
3. Le phare de l'autre moitié qui surgit à l'horizon.

**Pourquoi c'est fun au-delà de la blague**
- Le halage a du poids et du rythme.
- Chaque mètre est un ticket de loterie : on se demande toujours ce qui va sortir de l'eau.
- La corde sert deux fois : en argent ou en construction, et cette construction transforme le port et ta façon de te déplacer.
- Les outils changent complètement le geste : haler, marcher en rond, conduire, diriger une foule.

**Risques techniques**
- Une corde crédible sur des kilomètres : spline et mesh procédural, physique seulement près du joueur.
- Les tas de corde qui grossissent : meshes procéduraux.
- La mer stylisée et l'écume.
- Les objets qui émergent : séquences scriptées.
- L'île qui approche : décor lointain dans la brume.
- La monotonie du geste, à surveiller dès la greybox.

**Intention artistique** : un port de pêche venteux de l'Atlantique : maisons colorées sur granit, mer vert-de-gris, embruns, éclaircies de fin de tempête. Des matières brutes (chanvre, bois mouillé, ciré jaune) et des formes trapues. La corde sert de fil graphique à tout le jeu, jusque dans le logo.

**Voisins**
- *Kaiju Fishing* : pêcher des monstres géants (à venir).
- *Benthic* : un incrémental de profondeur.
- Un jeu de game jam sur itch.io où l'on tire une corde, sans but.

Aucun jeu Steam ne repose sur ce principe.

---

## 3. SUNJAR

**Pitch** : le soleil s'est éteint ; avec un pot de confiture, attrape assez de lucioles pour en rallumer un.
**Accroche Steam** : « The sun went out. You have a jam jar. »

**Boucle**
1. **Attraper** : on balaie les essaims qui fuient, on les attire à la lumière ou à la musique. Un coup de pot qui en prend cinquante d'un coup vaut un combo.
2. **Récolter** plusieurs espèces : jaunes et communes, vertes et farouches, bleues qui ne viennent qu'à la musique, rouges rares et rapides.
3. **Dépenser la lumière** :
   - lanternes vendues aux habitants ;
   - rues éclairées, où les boutiques rouvrent ;
   - serres, où l'on cultive de nouveau ;
   - phare, qui attire les nuées migratrices.
4. **S'améliorer** : filets, appâts, pièges.
5. **Attraper plus et plus loin**, et nourrir le Grand Bocal suspendu au-dessus de la place, le futur soleil.

**Le hook systémique** : la lumière est à la fois la monnaie et le progrès visible. Chaque lanterne posée attire des lucioles, mais aussi leurs prédateurs (grenouilles, chauves-souris), qui te les disputent. Où éclairer d'abord est un vrai choix.

**Paliers d'outils**
1. Le pot de confiture
2. L'épuisette à papillons
3. La lanterne-appât
4. L'aspirateur à lucioles
5. Les pièges lumineux et les cerfs-volants-filets (automatisation)
6. La lentille du phare, qui attire des nuées entières

**Ce qui change à l'écran**
- Au début, le monde est noir d'encre. Chaque luciole ajoute de la lumière : fenêtres, rues, puis forêt et champs.
- Les plantes repoussent et les habitants sortent.
- Le Grand Bocal grossit jusqu'à éclairer toute la vallée.

**Le mystère**
- Pourquoi le soleil s'est-il éteint ? Une poussière d'écailles tombe comme de la neige, de grandes ombres passent devant les étoiles, les nuages sont troués comme rongés.
- La révélation : un papillon de nuit grand comme la Lune a mangé le soleil. Les papillons de nuit adorent la lumière.
- La fin : ton soleil de lucioles l'attire. Il revient, tourne autour… et recrache l'ancien. Le matin se lève avec deux soleils.

**Trois moments à partager**
1. Une nuée de milliers de lucioles aspirée d'un coup.
2. La silhouette du papillon géant qui passe devant les étoiles.
3. Le lever du soleil de lucioles.

**Pourquoi c'est fun au-delà de la blague**
- Chasser des essaims vivants : les lire, les attirer, les piéger.
- Un réseau de lumière à gérer, avec de vrais choix.
- Un monde qui sort littéralement du noir, et dont chaque recoin éclairé est une récompense.

**Risques techniques**
- Des milliers de lucioles : VFX Graph ou instances GPU avec un comportement de nuée simple.
- Une nuit lisible sans être trop sombre.
- Beaucoup de petites lumières : émissif et bloom plutôt que des lumières dynamiques.
- Le rendu de nuit fait ou défait le jeu.
- Le geste de capture doit être vraiment satisfaisant.

**Intention artistique** : une nuit bleu profond, violette sur les bords, percée de lumières ambrées et vertes. Un village de bois et de pierre aux fenêtres chaudes, des plantes qui luisent. Formes rondes, ambiance de conte, contraste maximal entre l'obscurité et la chaleur des lucioles.

**Voisins**
- *Twilight Haven* : jeu de game jam où le soleil est mort et où l'on vend des lucioles.
- *Fireflies* : aventure d'un esprit-luciole (à venir).

Aucun jeu Steam ne repose sur ce principe.

---

## Recommandation

**SHEAR MOUNTAIN.**
- C'est le seul des trois dont l'image suffit à faire la blague : une montagne qui est un mouton se comprend en une seconde, sans le son.
- La tonte produit d'elle-même l'avant/après que les joueurs adorent.
- La créature vivante apporte le décalage qui manque aux jeux de tonte.
- Le froid fournit un hook systémique difficile à cloner.
- C'est le terrain le moins encombré, et ses risques techniques sont connus.

**HAUL AWAY** vient juste derrière : c'est le meilleur mystère pour les streamers, mais son geste risque davantage la monotonie. **SUNJAR** est le plus beau des trois, mais le moins drôle.
