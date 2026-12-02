# Décisions

Chaque décision : la date, ce qui est décidé, pourquoi, et qui l'a prise. Une décision remplacée reste ici, marquée « remplacée ».

## 2026-11-30 — Pas de Higgsfield
Décidé par l'utilisateur : trop cher. Les images, la direction artistique et le logo sont faits dans Blender par Claude.

## 2026-12-01 — Pas de Meshy
Décidé par l'utilisateur. La 3D est modélisée par script Python dans Blender. Les notes sur les deux outils abandonnés sont archivées dans `Docs/archive/TOOLS-higgsfield-meshy.md`.

## 2026-12-01 — Deuxième série de concepts
La première série (SHEAR MOUNTAIN, HAUL AWAY, SUNJAR) a été refusée par l'utilisateur : pas assez fun à jouer, univers qui ne lui plaisait pas. La deuxième série est restée dans l'énergie des jeux cités dans le brief. Voir `Docs/CONCEPTS.md` et `Docs/archive/CONCEPTS-v1-refuses.md`.

## 2026-12-02 — Concept retenu : FORCE QUIT
Choisi par l'utilisateur parmi STOMPWAY, FORCE QUIT et NOISE COMPLAINT. « FORCE QUIT » reste un titre de travail. Un nom plus facile à trouver sur Steam, par exemple « FORCE QUIT RITA », sera tranché avec le logo en Phase 5.

## 2026-12-02 — Unity 6000.6.11f1
Version par défaut du chemin « paved » de la skill new-unity-project (la dernière version stable), plutôt que la LTS 6000.3.29f1. Taille équivalente. Le passage à une future LTS se fera avec `unity projects upgrade`.

## 2026-12-02 — Licence Unity Personal
Choisie par l'utilisateur, qui en a accepté les conditions (https://unity.com/legal/editor-terms-of-service/software).

## 2026-12-02 — Aucun service en ligne
Exigence du brief. Le projet n'est pas relié à Unity Cloud : pas de compte joueur, pas de classement en ligne, pas de diagnostics en ligne. La sauvegarde est locale, en JSON.

## 2026-12-02 — Installation en deux temps
Il restait 17 Go libres. L'éditeur (4,97 Go à télécharger, 10,2 Go installé) a été installé seul, puis le module Windows Build Support (Mono) (0,38 Go, 1 Go installé). Cela limite le pic d'espace disque pendant l'installation. Après les deux installations, il restait 10 Go libres.

## 2026-12-02 — Voix de RITA avec eSpeak NG
eSpeak NG 1.52.0 (GPL v3) a été installé avec Homebrew, avec l'accord de l'utilisateur. Il sert seulement à pré-rendre les fichiers audio des répliques ; le programme n'est jamais livré avec le jeu. Pas de voix neuronale.

## 2026-12-02 — CLAUDE.md adapté au pipeline Blender
Le brief demande de reprendre ses règles telles quelles. C'est fait, sauf pour les passages qui nommaient Higgsfield et Meshy (rôles, autonomie, assets non générables, pipeline artistique, audio, ciel, journal). Ils décrivent maintenant le pipeline Blender, la synthèse audio et eSpeak NG, conséquence des deux premières décisions.

## 2026-12-02 — Nom du dossier et nom affiché
Le dossier du projet s'appelle `ForceQuit` (sans espace). Le nom affiché du jeu est « FORCE QUIT ». Les namespaces sont `ForceQuit.<Module>`.

## 2026-12-02 — Paquets du projet
Ajoutés avec `unity command package add`, jamais en éditant `manifest.json` : Input System 1.20.1, Cinemachine (API 3.x, résolu en paquet cœur 6.6.0), ProBuilder 6.1.4, Shader Graph 17.6.0, URP 17.6.0 (fourni par le modèle), uGUI 2.6.0 (TextMeshPro inclus), Test Framework 1.8.0, Pipeline 1.0.1 (pilotage de l'éditeur par la CLI). Retiré : Version Control (`com.unity.collab-proxy`), inutile puisque le projet n'est pas relié à Unity Cloud et que le code est suivi par git.

## 2026-12-02 — Tweens avec LitMotion plutôt que PrimeTween
PrimeTween ne s'installe pas par une URL git (pas de `package.json` à la racine de son dépôt). Il aurait fallu ajouter un registre OpenUPM à la main dans `manifest.json`, ce que les règles du projet interdisent. LitMotion 2.0.2 (licence MIT), rapide et sans allocation, s'installe par URL git : `https://github.com/annulusgames/LitMotion.git?path=src/LitMotion/Assets/LitMotion#v2.0.2`.

## 2026-12-02 — Interface en uGUI et TextMeshPro
Jamais `OnGUI`. Choix par défaut de la skill `ui` pour l'interface d'un jeu neuf, sans préférence de l'utilisateur : Canvas, Layout Groups et TextMeshPro, bien adaptés au HUD et au menu animé.

## 2026-12-02 — Bible provisoire et palette unique
`ArtDirection/bible.md` a été écrite en version courte à partir de la key art, pour régler le socle visuel. Toutes les couleurs du code viennent de `Assets/_Project/Scripts/Core/Palette.cs`. Valeurs corrigées en regardant les captures du socle :
- brume `#0F1622` → `#2C3B4F` : le fond des allées devenait noir, alors que la key art montre une brume bleu-gris ;
- baies `#1B2230` → `#3A4456` et sol `#2E3642` → `#4C5566` : trop sombres pour un rendu physique (environ 1,5 % de la lumière renvoyée), les façades restaient invisibles ;
- lumière ambiante relevée (ciel `#35506B`, horizon `#2E3A4C`, sol `#1E1B18`).
La bible complète sera réécrite en Phase 5, avec les trois directions artistiques.

## 2026-12-02 — Un profil de post-traitement par scène
Le modèle URP avait mis le profil du jeu comme profil par défaut des niveaux de qualité PC et Mobile. Le look s'appliquait donc deux fois et ne pouvait pas changer d'une scène à l'autre. Les niveaux de qualité utilisent maintenant le profil neutre d'URP (`DefaultVolumeProfile`). Le Global Volume de chaque scène porte son ambiance : `GameVolumeProfile` pour le jeu ; le menu aura le sien, avec la profondeur de champ.

## 2026-12-02 — Nom de la société : à trancher
`companyName` vaut encore `DefaultCompany`. Ce nom fixe le dossier de la sauvegarde locale (`~/Library/Application Support/<société>/<jeu>` sur Mac). À décider avec l'utilisateur en même temps que le nom du studio, avant la première version publique. La question sera posée en Phase 5, avec le logo et le nom du jeu sur Steam.

## 2026-12-02 — Polices du jeu
Inter (texte de l'interface, trois graisses) et Fredoka Bold (titres et enseignes), toutes deux sous licence SIL OFL 1.1. Inter vient de Blender 5.2, Fredoka de la Phase 2 : aucun téléchargement. Les fichiers WOFF2 ont été convertis en TTF avec fontTools ; le module Python `brotli` manquant a été remplacé par un petit module qui appelle le binaire Homebrew `brotli`, pour ne rien installer. Sources et licences : `Assets/_Project/ThirdParty/LICENSES.md`. Les atlas TextMeshPro (2 Mo chacun) sont suivis par git LFS.

## 2026-12-02 — Argent en centimes
Tous les montants sont des entiers en centimes (`long`), jamais des `float` : pas d'erreur d'arrondi sur des milliers de ventes. Affichage français : « 1 234,56 € ».

## 2026-12-02 — Play Mode rapide et état statique
Le rechargement de domaine est désactivé à l'entrée en Play Mode (option de l'éditeur du modèle de projet), pour itérer vite. En contrepartie, chaque liste, événement ou compteur statique se remet à zéro dans une méthode `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]`. Le premier test l'a montré : des abonnements de test survivaient d'une session à l'autre.

## 2026-12-02 — Couches physiques et clavier en main
Couches : 6 Player, 7 Loot, 8 Debris, 9 ViewModel. Le joueur traverse le butin et les débris, le butin traverse les débris (il retombe au sol au lieu de rester coincé). Le clavier tenu en main est rendu par une caméra superposée (couche ViewModel, champ de vision fixe de 55°), pour ne jamais rentrer dans les baies.

## 2026-12-02 — Économie de la greybox
Valeurs reprises du brouillon de modèle économique du GDD (`Docs/economy/model.py`, encore en révision) : baie du Hall de 6 PV (porte vitrée 2, lames 4), 1,49 € et 5,07 kg de butin en moyenne (verre 0,03 €/kg, cuivre 0,30 €/kg, puce 0,04 €, barrette 0,25 €, carte graphique 4 € dans 6 % des baies) ; sac de 20 kg ; Sac cabas 3,50 € pour 45 kg ; clavier 1 PV à 2,5 coups/s ; Extincteur 54 € (4 PV, 1,1 coup/s) ; Hache d'incendie 51 € (10 PV, 0,95 coup/s) ; QI de départ 14 000, 2 points par coup. Le coup critique ×3 est provisoire : le GDD prévoit une autre règle. Tout sera réaligné sur le GDD final.

## 2026-12-02 — Boutique de la greybox
Une seule borne, qui propose l'offre la moins chère entre le prochain outil (par palier) et la prochaine amélioration. Suffisant pour tester la boucle ; la vraie boutique (liste, comparaison, achat au clic) arrive en Phase 7.

## 2026-12-02 — Chasse à la pensée de RITA
La pensée se cache dans une baie, fuit dès que le joueur approche à moins de 5,5 m, mais jamais en passant à moins de 2,5 m de lui (sauf en panique). Elle finit donc acculée au fond d'une allée, et un coup sur sa baie est critique. Sans cette règle, elle survolait le joueur et la chasse ne finissait jamais.

## 2026-12-02 — Baies de la greybox
Baie de 0,78 × 2,4 × 1 m, trois par emplacement : 150 baies dans le hall de contrôle. Formes faites avec ProBuilder, enregistrées en maillages `.asset` partagés par toutes les baies (pas un maillage par instance). La casse se lit en 6 étapes : vitre fêlée, vitre en miettes, puis quatre lames éjectées. Les lames glissent hors de la baie et tombent au pied du joueur (1,8, 2,3 ou 2,8 m/s selon l'outil, réglé dans les ScriptableObjects des outils), pour ne pas passer devant la caméra.

## 2026-12-02 — Kit Blender dans le projet
Le kit de rendu de la pré-production est copié dans `Tools/Blender`. Les scènes le trouvent par la variable `FQ_KIT_DIR`, que `render.sh` exporte. `render.sh` pose un verrou pour qu'un seul Blender tourne à la fois (Mac de 8 Go).

## 2026-12-02 — Trois directions artistiques soumises
Phase 5 : trois pistes nettement différentes, chacune avec 8 images et 4 logos rendus dans Blender : A néon clinique (prolonge la key art), B beige 1998 (bureautique de fin des années 90, écran phosphore vert, rouge et blanc de pizzeria), C BD saturée (aplats, contours encrés, trames, onomatopées). L'utilisateur choisit.

## 2026-12-02 — Menu debug hors du jeu final
Le menu F1 n'existe que dans l'éditeur, dans les builds de développement, ou quand le jeu est lancé avec l'option `-debug`. Dans un build normal, il se détruit au démarrage. Pas de directive de compilation ni d'objet réservé à l'éditeur : l'option `-debug` doit pouvoir l'activer sur un build normal, pour les testeurs.

## 2026-12-02 — Recommencer en rechargeant la scène
« Recommencer la partie » recharge la scène Game. Remettre les baies en état sur place n'est pas fiable : les lames détachées, les vitres cachées et les matériaux changés ne reviennent pas. Avant le rechargement, le curseur est rendu et la vitesse du jeu remise à 1, sinon le joueur se retrouve bloqué.

## 2026-12-02 — Butin et débris : figer plutôt que refuser
Au-delà de 120 objets de butin en vol ou de 120 débris, le plus ancien encore en mouvement est figé sur place. Le butin n'est jamais refusé : un objet déjà tiré au sort (la carte graphique à 6 %) apparaît toujours. Le total reste borné par les 150 baies.

## 2026-12-02 — Secousse de caméra
Le recul part vers l'arrière et le bas, dans le repère de la caméra (l'écouteur Cinemachine travaille en repère caméra). Il est plafonné à 0,22 m (`PlayerTuning.hitKickMax`) et suit le temps réel : il continue pendant la micro-pause d'impact.

## 2026-12-02 — Direction artistique : Beige 1998
L'utilisateur a choisi la direction B, « Beige 1998 », après avoir vu les planches des trois directions : informatique de bureau de la fin des années 90 démesurée, plastique beige jauni, écrans cathodiques à phosphore vert où vit RITA, rouge et blanc de nappe de pizzeria en accent. Elle raconte l'origine de RITA (le répondeur d'une pizzeria en 1998) dans chaque image. Les directions A (néon clinique) et C (BD saturée) restent archivées dans `ArtDirection/moodboard/`. Suite : logos de B, critique et retouches de B, puis bible définitive, images d'ancrage, logo final, key art et `ArtDirection/assets.md`.


## 2026-12-02 — Bible définitive et ancrages provisoires
La bible artistique définitive (`ArtDirection/bible.md`) part de la fiche B et de sa critique. Elle tranche : interface en uGUI et TextMeshPro ; effets en Particle System ; lumière du hall en Adaptive Probe Volumes avec deux scénarios, sans lightmaps ; cotes de la baie du GDD ; Vision et Voix décalées de couleur ; or pour l'argent ; bois réservé au matériel usé ; réglages des voix de RITA et de Marco. Les six images d'ancrage sont des planches du moodboard B copiées telles quelles. La critique a montré qu'aucune ne tient encore toutes les cotes et les textes du GDD : elles restent provisoires, et chacune sera rendue à nouveau avec ses corrections (`ArtDirection/anchors/README.md`) avant la production des assets qu'elle fixe. Raison : l'utilisateur approche de sa limite d'usage hebdomadaire, et ces rendus demandent plusieurs heures d'agents.

## 2026-12-02 — Pré-production rangée dans le projet
Comme le demande le brief, le contenu de `PreProd/` est dans le projet : `CLAUDE.md` à la racine ; brief, concepts, recherche, GDD, économie et brouillons dans `Docs/` ; anciens fichiers dans `Docs/archive/` ; key arts et scènes de la Phase 2 dans `ArtDirection/keyart/preprod/`. Le dossier `PreProd/` n'existe plus. Les chemins des documents vivants sont corrigés ; le brief, le journal, les décisions et le changelog gardent leurs chemins d'origine.

## 2026-12-02 — Logo, nom du studio et titre Steam : en attente
Les quatre pistes de logo de B ont été montrées à l'utilisateur, avec la préférence de Claude pour la piste 4 ACCUEIL (RITA standardiste frappée par un clavier, titre rouge). La critique de B propose une synthèse : les lettres en plastique de la piste 1 cernées d'encre, suivies d'une touche Entrée rouge « RITA », au format 2:1. Titre proposé : « FORCE QUIT RITA ». Ces trois choix reviennent à l'utilisateur.

## 2026-12-02 — Look de la greybox posé par un outil d'éditeur
L'outil `Assets/_Project/Scripts/Editor/BeigeLook.cs` (menu « FORCE QUIT > Appliquer le look Beige 1998 ») pose les valeurs de départ de la bible : couleurs tirées de `Palette.cs`, réglages de la section 4. Ensuite, les valeurs vivent dans les assets (matériaux, profil de volume, renderer, scène) et s'étalonnent dans l'inspecteur. Relancer l'outil efface cet étalonnage : il sert quand on change la palette ou qu'on reconstruit la greybox.

## 2026-12-02 — Néons d'allée en projecteurs
Les 18 lumières d'allée sont des projecteurs de 160° tournés vers le sol, couleur Néon, et non plus des lumières ponctuelles : à 60 cm du plafond, elles y faisaient des taches brûlées. Le plafond ne reçoit que l'ambiance, comme la charpente dans l'ombre de la bible. C'est un substitut : la lumière des néons passera par les Adaptive Probe Volumes et ses deux scénarios, et le budget de 8 lumières temps réel visibles sera tenu à ce moment-là.

## 2026-12-02 — Cuivre et manteau du revendeur dans la palette
La bible citait le cuivre du butin sans lui donner de code : `Copper` `#C8763E` est ajouté au tableau de la section 2 et à `Palette.cs`. Le manteau de Marco (`#6E6252`, section 8) devient `MarcoCoat`, pour que toute couleur du code vienne de `Palette.cs`.

## 2026-12-02 — HUD : textes clairs à contour d'encre
En attendant le kit d'interface de la section 9 (panneaux beiges, LCD, police 7 segments), le HUD garde sa mise en page et prend les couleurs de la bible : textes blanc nappe, argent en or, QI en rouge 7 segments, alertes en rouge pizzeria, tous cernés d'encre. Un texte d'encre à contour clair a été essayé : sur Inter SemiBold, le contour de TextMeshPro mange le trait et le texte disparaît sur le beige.

## 2026-12-02 — Sauvegarde : le module Save reste en bas
Le GDD (section 22) range Save juste au-dessus de Core, sous Progression, et `ForceQuit.Progression` le référençait déjà. Save ne connaît donc aucun type du jeu : il porte le format (`SaveData`), les fichiers (`SaveFiles`), les déclencheurs et l'API (`SaveSystem`). Chaque module y inscrit sa part par `ISaveParticipant` : `GameSession` (argent, sac, outils, améliorations, outil en main), `RitaBrain` (QI et baies : son cerveau) et `FirstPersonController` (position et regard). `ForceQuit.Gameplay` et `ForceQuit.Player` référencent maintenant `ForceQuit.Save`. Un objet caché, créé au lancement et gardé d'une scène à l'autre (comme celui de `TimeControl`), fait tourner le minuteur et applique la partie dans `SceneManager.sceneLoaded`, après les `Awake` et avant les `Start` : la pensée de RITA choisit sa baie parmi les baies restaurées. Aucune scène n'a été modifiée.

## 2026-12-02 — Sauvegarde : fichiers et règles
- Réglages dans `Assets/_Project/Data/Save/Resources/SaveConfig.asset`, chargés par `Resources.Load` : le menu peut demander s'il existe une sauvegarde sans aucune référence dans sa scène.
- Dans l'éditeur, les fichiers vont dans le sous-dossier `Editeur` de `persistentDataPath`, pour ne jamais toucher la partie d'un build sur la même machine. Aucune écriture ni suppression hors du Play Mode.
- Écriture : un seul fil d'écriture, qui ne garde que la dernière demande ; chaque instantané porte un numéro, et un instantané plus ancien n'écrase jamais un plus récent. `File.Replace` remplace `save.json` d'un coup et range l'ancien en `save.bak1` (l'ancien `save.bak1` passe en `save.bak2`). En quittant et en revenant au menu, l'écriture est faite sur le fil principal et attend la fin de celles en cours.
- Lecture : `save.json`, puis `save.bak1`, puis `save.bak2` ; la première lisible gagne (JSON valide, identifiant du jeu, version connue, montants positifs). Après un chargement depuis une copie, le fichier principal abîmé est mis de côté sous `save.corrompu`, pour ne pas entrer dans la rotation des copies. La migration par version est prête (une table de fonctions, vide en version 1).
- Baies : 5 octets par baie (l'étape, puis la vie en flottant 32 bits petit-boutiste), dans l'ordre des noms, en base64 (1 000 caractères pour 150 baies), avec une empreinte FNV-1a des noms. Si le plan du hall a changé, les baies ne sont pas restaurées et un avertissement le dit. L'octet unique par baie du GDD suppose des PV entiers ; les améliorations de dégâts et le critique donnent des PV fractionnaires.
- Au chargement, les lames éjectées sont reposées, figées, en tas déterministe au pied de leur baie (deux colonnes de deux, décalages tirés d'une graine faite du nom de la baie), sans butin ni événement.
- « Nouvelle partie » ne détruit pas l'ancienne : elle devient `save.bak1`, comme le promet le GDD (« Une copie de secours est gardée »). « Effacer la sauvegarde » (F1) supprime tous les fichiers et suspend l'écriture jusqu'à la prochaine partie : sans cela, la partie en cours se réécrirait aussitôt.
- Le joueur revient à sa position exacte : les points sûrs du GDD (entrée d'allée, monte-charge) n'existent pas encore. Le butin au sol n'est pas encore sauvegardé.
- `EconomyConfig.loot` liste les cinq butins : le sac les retrouve par identifiant. Un identifiant inconnu est ignoré avec un avertissement.

## 2026-12-02 — Options : un fichier à part, gérées par Save
- `settings.json` vit à côté de la sauvegarde, et ni « Nouvelle partie » ni « Effacer la sauvegarde » n'y touchent. `GameSettings` et `SettingsService` sont dans `ForceQuit.Save`, le module le plus bas que tous lisent ; `ForceQuit.Audio` référence maintenant Save.
- Lecture par `JsonUtility.FromJsonOverwrite` par-dessus les valeurs par défaut (un champ absent garde sa valeur), bornes appliquées à la lecture et à chaque changement, écriture d'un coup (fichier temporaire puis `File.Replace`), jamais hors du Play Mode dans l'éditeur. Écrites à la fermeture des options, au départ du carton et en quittant si quelque chose a changé.
- La qualité est enregistrée par nom de niveau (`PC`, `PC Basse`), pas par numéro : Unity retire du jeu les niveaux exclus de la plateforme, si bien qu'en Play Mode « Mobile » disparaît et « PC » devient le niveau 0. Les libellés (Basse, Haute) sont associés aux noms dans `SettingsDefaults`. « Valeurs par défaut » remet le niveau trouvé au lancement.
- Deux niveaux pour l'instant, « PC Basse » et « PC » ; les quatre préréglages du GDD (19) viendront avec `PerformanceBudget`.
- `QualityLevelGuard` (éditeur) remet le niveau de qualité de l'éditeur à la sortie du Play Mode : sans lui, un changement fait en jeu restait dans `QualitySettings.asset`.
- Résolution et affichage ne s'appliquent que dans un build ; dans l'éditeur, « Écran » montre la taille de la vue Game. Plein écran exclusif seulement sous Windows ; ailleurs, « Plein écran » est le plein écran fenêtré.

## 2026-12-02 — Mixeur créé par l'API interne de l'éditeur
Unity n'a pas d'API publique pour créer un AudioMixer. `MixerBuilder` appelle par réflexion la classe interne `AudioMixerController` (`CreateMixerControllerAtPath`, `CreateNewGroup`, `AddChildToParent`, `AddExposedParameter`) ; un mixeur neuf n'a aucune vue, et `AddGroupToCurrentView` plantait tant qu'une `MixerGroupView` n'était pas créée. Aucun YAML écrit à la main. Volumes en décibels : 20·log10(volume), plancher à -80 dB. Le mixeur ignore `SetFloat` pendant `Awake` : les valeurs sont posées par un objet caché, dans `Start` puis à chaque chargement de scène. La baisse de 6 dB de la pause est ajoutée en code au volume général, sans instantané du mixeur : les curseurs ne la cassent pas.

## 2026-12-02 — Menus construits en code
Démarrage, menu, pause et options sont construits par script au lancement (uGUI et TextMeshPro) d'après un seul `UiTheme` (polices, sprites, tailles, marges, durées) : pas de prefab d'interface à retoucher à la main, et tout le style se règle dans un ScriptableObject. Mise à l'échelle sur la hauteur (référence 1920×1080) : rien ne déborde sur un écran large. Les scènes ne portent que le décor et un composant par écran (`BootFlow`, `MainMenuScreen`, `PauseMenu`). Le décor du menu est copié de la scène Game par `MenuSceneBuilder` : on le reconstruit quand le hall change. Les animations d'interface ignorent le temps de jeu, arrêté pendant la pause.

## 2026-12-02 — Champ de vision en degrés horizontaux
Le GDD demande 90° par défaut, réglables de 75 à 110° horizontaux. Le réglage est converti en champ vertical selon le format de l'écran (`Camera.HorizontalToVerticalFieldOfView`) : 58,7° en 16:9, un peu plus serré que les 62° verticaux d'avant, et le même cadrage en largeur sur un écran large.

## 2026-12-02 — Menu provisoire en attendant la direction artistique finale
Logo : copie de `ArtDirection/logo/B_beige-1998/logo_1.png` dans `Art/UI/Logo/Logo.png` ; il suffit de remplacer ce fichier (le baker ne l'écrase pas). Le coup figé et la key art du GDD (17.7) attendent les modèles finaux. Pas de musique (la source existe, sans morceau) ni de son d'interface avant la phase audio. Les boutons Nouvelle partie et Crédits du GDD ne sont pas faits : Jouer demande confirmation avant d'écraser une partie.


## 2026-12-03 — Sauvegarde : toujours en quittant, et dès le début d'une nouvelle partie
Relecture adverse. En quittant, la partie n'était écrite que si quelque chose avait changé depuis la dernière sauvegarde (vente, achat, plus d'1 m parcouru...). Deux conséquences : le temps de jeu et les petits déplacements étaient perdus, et après « Nouvelle partie », quitter sans rien faire laissait l'ancienne partie en `save.bak1` comme seule partie lisible : « Continuer » la rechargeait en annonçant « Partie restaurée depuis la copie de secours ». Le GDD (section 18) demande une sauvegarde « en quittant », sans condition. Désormais la sortie du jeu écrit toujours la partie en cours, et une nouvelle partie est écrite dès son chargement (l'ancienne reste la première copie de secours). « Quitter le jeu » dans la pause n'écrit plus lui-même : la sortie s'en charge, une seule écriture au lieu de deux identiques qui poussaient une copie de secours utile hors de la rotation.

## 2026-12-03 — Appli macOS de la v0.1
Construite par `BuildPipeline` depuis l'éditeur ouvert : Apple Silicon seulement (ARM64), Mono, version normale sans les outils de développement. Le disque n'avait plus que 2,7 Go libres : une version universelle (Intel en plus) doublerait les binaires pour un public qu'on ne vise pas encore. L'identifiant d'application vaut encore celui du modèle URP (`com.Unity-Technologies.com.unity.template.urp-blank`) : il sera fixé avec le nom du studio, comme `companyName`.
