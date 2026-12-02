# Higgsfield et Meshy (abandonnés le 2026-12-01, trop chers)

Notes gardées au cas où. Le pipeline actuel est dans ../TOOLS.md.

## Connexion des serveurs MCP

### Higgsfield
- Connecteur personnalisé dans Claude : Réglages, Connecteurs, Ajouter un connecteur personnalisé, URL `https://mcp.higgsfield.ai/mcp`, connexion OAuth dans le navigateur. Abonnement payant requis, chaque génération consomme des crédits.
- Une fois ajouté, Claude peut l'activer pour la session en cours (disponible au tour suivant, sans redémarrer).
- Solution de repli documentée par Higgsfield : la CLI `@higgsfield/cli` (`higgsfield auth login`) et les skills `higgsfield-ai/skills`.

### Meshy
- Pas de serveur distant pour Claude : serveur local `@meshy-ai/meshy-mcp-server` lancé par `npx`.
- Clé API (préfixe `msy_`) à créer sur https://www.meshy.ai/developers/keys, plan Pro ou supérieur.
- Commande, à lancer par l'utilisateur pour que la clé ne transite jamais par Claude :
  `claude mcp add -s user meshy --env MESHY_API_KEY=msy_TA_CLE -- npx -y @meshy-ai/meshy-mcp-server`
- Chargé au démarrage de la session suivante.

## Higgsfield : modèles (à confirmer)

Liste publique (page CLI de Higgsfield) en attendant l'outil de listing du MCP :

| Type | Modèles annoncés | Usage prévu |
|---|---|---|
| Image | Nano Banana Pro | key art, moodboards, fiches de production pour Meshy (accepte des images de référence, gère le texte) |
| Image | GPT Image 2.5 | logos et visuels avec texte, en concurrence avec Nano Banana Pro |
| Image | Soul 2.0 (+ Soul ID) | visages humains récurrents, cohérents d'une image à l'autre |
| Image | Seedream 5.0 Lite, Google Omni Flash | variantes rapides, textures, à évaluer |
| Vidéo | Kling 3, Seedance 2.0 et 2.5 | trailers et plans animés, à comparer |
| Audio | 5 modèles annoncés (voix, synthèse vocale) | voix des personnages ; musique et bruitages à vérifier |

À relever dès la connexion : la liste exacte des modèles par type, leurs paramètres, les voix disponibles (voice_id), le coût en crédits, et quels modèles audio savent faire de la musique et des bruitages.

## Meshy : outils (28, documentation officielle)

| Famille | Outils |
|---|---|
| Génération 3D | `meshy_text_to_3d`, `meshy_image_to_3d`, `meshy_multi_image_to_3d`, `meshy_text_to_3d_refine` |
| Post-traitement | `meshy_remesh`, `meshy_retexture`, `meshy_rig`, `meshy_animate`, `meshy_convert`, `meshy_resize`, `meshy_uv_unwrap`, `meshy_text_to_motion`, `meshy_list_animations` (gratuit) |
| Image | `meshy_text_to_image`, `meshy_image_to_image`, `meshy_creative_lab` |
| Tâches | `meshy_get_task_status`, `meshy_list_tasks`, `meshy_cancel_task`, `meshy_download_model`, `meshy_list_models` |
| Impression 3D (inutile ici) | `meshy_send_to_slicer`, `meshy_analyze_printability`, `meshy_process_multicolor`, `meshy_repair_printability`, `meshy_auto_split` |
| Compte | `meshy_check_balance`, `meshy_list_usage` |

Usage prévu : fiches multi-vues vers `meshy_multi_image_to_3d`, polycount ajusté avec `meshy_remesh`, personnages avec `meshy_rig` puis `meshy_animate` ou `meshy_text_to_motion`, variantes de paliers avec `meshy_retexture`.

### Paramètres réels (lus dans le code source du serveur, `meshy-dev/meshy-mcp-server`, `src/schemas/`)

`meshy_multi_image_to_3d` :
- images : `file_paths` (1 à 4 chemins absolus locaux, .png/.jpg/.webp, la face en premier) ou `image_urls`, ou `input_task_id`
- `image_enhancement` (booléen), `enable_pbr` (booléen, faux par défaut), `pose_mode` (`"t-pose"` ou `"a-pose"`)
- `target_polycount` (100 à 300 000) ne s'applique qu'avec `should_remesh: true` ; `topology` (`"quad"` ou `"triangle"`)
- `target_formats` : tableau, `["fbx"]` accepté
- `texture_resolution` (`2k`, `4k`, `8k`), `texture_prompt`, `texture_image_urls` (la face en premier), `remove_lighting`
- `multi_view_thumbnails: true` demande les vignettes face, dos, gauche, droite (le résultat renvoie au minimum `thumbnail_url`)
- `ai_model` : `latest` (Meshy 7.1) par défaut

Réglages du pipeline : `image_enhancement: false`, `enable_pbr: true`, `pose_mode: "t-pose"` pour les personnages, `target_formats: ["fbx"]`, `should_remesh: true` avec `target_polycount` selon le budget.

Autres outils :
- Les générations renvoient un `task_id` : suivre avec `meshy_get_task_status`, puis télécharger avec `meshy_download_model` (`task_id`, `format: "fbx"`, `save_to` en chemin absolu, textures incluses). Les liens Meshy expirent après 3 jours : toujours télécharger.
- `meshy_remesh` : `input_task_id` ou `model_url`, `target_polycount` (30 000 par défaut), `topology`, `target_formats`.
- `meshy_retexture` : un seul style parmi `text_style_prompt`, `image_style_url`, `multiview_image_urls` ; `enable_pbr` ; `enable_original_uv` (vrai par défaut).
- `meshy_rig` : humanoïdes seulement, `height_meters` (1,7 par défaut), marche et course offertes. Un quadrupède devra être animé autrement (Blender ou animation procédurale).
- `meshy_animate` : `rig_task_id` plus `action_id`, `action_ids` (jusqu'à 10) ou `motion_task_id` ; 3 crédits par animation ; option `post_process` `change_fps`.
- `meshy_text_to_motion` : `prompt`, `duration` de 2 à 10 s, `mode: "prime"` (FBX, 10 crédits).
- `meshy_list_animations` (gratuit) : filtres `search`, `category` (`WalkAndRun`, `BodyMovements`, `DailyActions`, `Fighting`, `Dancing`).
- Ne pas confondre avec le serveur hébergé `mcp.meshy.ai`, réservé à ChatGPT pour l'instant, dont les noms d'outils diffèrent.

À relever dès la connexion : le solde (`meshy_check_balance`) et la liste complète des animations prédéfinies (`meshy_list_animations`).
