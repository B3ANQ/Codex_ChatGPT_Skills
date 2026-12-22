# Creator_Skills

Collection de skills pour travailler avec Codex : revues de code, audits de sécurité, design UX/UI, distribution Windows/macOS, vidéos TikTok, impression 3D, CV dans Figma, branding professionnel, correction locale du français dans Safari, chefferie de projet, design web 3D avec Blender MCP, migration Python vers Rust, optimisation SEO/SEA, maîtrise des ressources et crédits IA, pipelines CI/CD GitHub et mémoire de projet persistante.

Chaque skill peut être ajouté **au démarrage d’un projet ou à n’importe quel moment de son développement**. Il examine l’existant et adapte son intervention à la structure, aux outils et aux conventions du projet.

## Les skills disponibles

| Skill | Usage | Instructions |
| --- | --- | --- |
| `review-push` | Configurer des revues après les pushs GitHub, avec explications techniques et un PDF par revue dans `Code_Review` | [Ouvrir le skill](review-push/SKILL.md) |
| `audit-project-security` | Auditer les accès administrateurs, secrets, permissions de la base de données et comptes clients | [Ouvrir le skill](audit-project-security/SKILL.md) |
| `design-professional-ui` | Concevoir ou améliorer une interface professionnelle en conciliant UX, accessibilité et créativité | [Ouvrir le skill](design-professional-ui/SKILL.md) |
| `distribute-trusted-app` | Préparer des applications Windows/macOS téléchargeables depuis un site, avec signature et notarisation adaptées | [Ouvrir le skill](distribute-trusted-app/SKILL.md) |
| `create-tiktok-video-json` | Créer des vidéos TikTok de 60 à 90 secondes avec modèles locaux ou Blender MCP, puis gérer les brouillons, la file et la programmation avec Buffer sur demande | [Ouvrir le skill](create-tiktok-video-json/SKILL.md) |
| `create-printable-3d-model` | Créer des modèles 3D paramétriques et cotés pour l’impression : dimensions, jeux d’assemblage, orientation, exports et contrôles STL | [Dossier local parent](../create-printable-3d-model/SKILL.md) |
| `create-ats-cv-figma` | Créer ou améliorer un CV Figma professionnel avec espace photo, variante ATS et contrôle du PDF exporté | [Ouvrir le skill](create-ats-cv-figma/SKILL.md) |
| `create-professional-branding` | Concevoir une identité de marque professionnelle : positionnement, logo, couleurs, typographies, charte et déclinaisons, avec Figma si utile | [Ouvrir le skill](create-professional-branding/SKILL.md) |
| `create-local-french-proofreader` | Préparer pour Safari un script local Grammalecte : H affiche les erreurs pendant 0,8 seconde, ciblage automatique de la phrase et aucune marque si aucune erreur n’est détectée | [Dossier local parent](../create-local-french-proofreader/SKILL.md) |
| `manage-project` | Piloter automatiquement chaque tâche demandée : préparation proportionnée, exécution, suivi et validation dans un projet nouveau ou existant | [Ouvrir le skill](manage-project/SKILL.md) |
| `design-blender-web` | Concevoir et intégrer des pages premium avec rendus Blender, scènes 3D interactives ou expériences immersives via MCP, adaptées au mobile et aux performances | [Ouvrir le skill](design-blender-web/SKILL.md) |
| `migrate-python-to-rust` | Auditer une infrastructure Python et migrer ses composants pertinents vers Rust, avec préservation des contrats, mesures de performance et adoption progressive | [Ouvrir le skill](migrate-python-to-rust/SKILL.md) |
| `optimize-seo-sea` | Auditer et optimiser SEO technique, contenu, campagnes Search, conversions et rentabilité, avec données réelles et budgets maîtrisés | [Ouvrir le skill](optimize-seo-sea/SKILL.md) |
| `optimize-ai-credits` | Adapter automatiquement réflexion, outils, exécution et délégation au risque et à la complexité, en préservant la qualité et en limitant les crédits | [Ouvrir le skill](optimize-ai-credits/SKILL.md) |
| `setup-github-ci-cd` | Mettre en place les tests automatiques sur les pushs et pull requests GitHub, les builds, les contrôles bloquants et les déploiements conditionnés aux tests | [Ouvrir le skill](setup-github-ci-cd/SKILL.md) |
| `brain` | Reprendre automatiquement un projet depuis son dernier état vérifié, mémoriser les décisions, l’avancement, les blocages et le prochain travail | [Ouvrir le skill](brain/SKILL.md) |

Les rapports de revue de code et de sécurité sont en anglais. La documentation technique de design et de distribution utilise également l’anglais par défaut ; la langue de l’interface reste adaptée à ses utilisateurs.

## 1. Ajouter des skills à un projet — méthode recommandée

Dans le projet cible, placer chaque **dossier complet** de skill sous `.agents/skills/`. Cette installation permet de partager les mêmes versions avec l’équipe en les ajoutant au dépôt du projet.

Exemple de chemin final :

```text
mon-projet/.agents/skills/design-professional-ui/SKILL.md
```

Conserver aussi les sous-dossiers présents dans le skill : `agents`, `references`, `scripts` et `assets`. Copier uniquement `SKILL.md` ferait perdre des ressources nécessaires.

### Copie manuelle

1. Ouvrir le dossier du projet cible.
2. Créer le dossier `.agents/skills` s’il n’existe pas.
3. Y copier les dossiers des skills souhaités depuis `Creator_Skills`.
4. Si un dossier du même nom existe déjà, comparer son contenu avant de le remplacer.
5. Ouvrir ce projet dans Codex, puis demander l’utilisation du skill comme dans les exemples ci-dessous.

Copier directement les dossiers des skills sous `.agents/skills`, sans ajouter un niveau intermédiaire `Creator_Skills`.

### Copier les quatorze skills de ce dépôt depuis le terminal sur macOS/Linux

Les deux dossiers `create-printable-3d-model` et `create-local-french-proofreader` restent dans le dossier parent local ; ils ne sont pas présents dans ce dépôt. Les copier séparément depuis leur emplacement réel si nécessaire.

Adapter les deux chemins avant d’exécuter ce bloc. `PROJECT_DIR` doit désigner un projet qui existe déjà. Le bloc ignore les dossiers déjà présents et ne les met pas à jour.

```sh
(
  set -eu

  SKILLS_SOURCE="/Users/victor/Documents/GITHUB/Personal_Projects/Creator_Skills/Codex_ChatGPT_Skills"
  PROJECT_DIR="/chemin/vers/mon-projet"

  if [ ! -d "$PROJECT_DIR" ]; then
    printf 'Projet introuvable : %s\n' "$PROJECT_DIR"
    exit 1
  fi

  for skill in review-push audit-project-security design-professional-ui distribute-trusted-app create-tiktok-video-json create-ats-cv-figma create-professional-branding manage-project design-blender-web migrate-python-to-rust optimize-seo-sea optimize-ai-credits setup-github-ci-cd brain; do
    if [ ! -f "$SKILLS_SOURCE/$skill/SKILL.md" ]; then
      printf 'Skill source introuvable : %s\n' "$skill"
      exit 1
    fi
  done

  mkdir -p "$PROJECT_DIR/.agents/skills"

  for skill in review-push audit-project-security design-professional-ui distribute-trusted-app create-tiktok-video-json create-ats-cv-figma create-professional-branding manage-project design-blender-web migrate-python-to-rust optimize-seo-sea optimize-ai-credits setup-github-ci-cd brain; do
    destination="$PROJECT_DIR/.agents/skills/$skill"
    if [ -e "$destination" ] || [ -L "$destination" ]; then
      printf 'Déjà présent, conservé : %s\n' "$skill"
    else
      cp -R "$SKILLS_SOURCE/$skill" "$destination"
      printf 'Ajouté : %s\n' "$skill"
    fi
  done
)
```

Retirer des noms dans les deux boucles pour ne copier qu’une sélection. Sur Windows, la copie manuelle dans `<projet>\.agents\skills\` suit le même principe.

## 2. Utiliser un skill dans Codex

Ouvrir le **projet cible** dans Codex. Dans la conversation, écrire le nom du skill précédé de `$`, puis la tâche à effectuer. Ces exemples sont des messages à envoyer à Codex, pas des commandes à exécuter dans le terminal.

### Chefferie de projet automatique

Une fois le skill disponible dans le projet et sa règle d’activation intégrée aux consignes, une demande ordinaire suffit : **« corrige ce bug »**, **« ajoute cette fonctionnalité »** ou **« crée ce document »**. Il n’est plus nécessaire de demander séparément la planification ou d’écrire `$manage-project` à chaque tâche.

Le skill examine le contexte pertinent, met en place les éléments de gestion manquants, organise les étapes, exécute le périmètre demandé, vérifie le résultat et met à jour le suivi existant. Une petite correction reste légère ; un travail plus important reçoit un plan, des dépendances et un suivi adaptés. Il conserve le travail validé et ne transforme pas une tâche en exécution de tout le backlog.

**Activation initiale du projet :** lorsque le workflow est adopté, Codex exécute lui-même le helper depuis le dossier du skill, en visant la racine réelle du projet. Exemple après copie dans `.agents/skills/` :

```sh
python3 .agents/skills/manage-project/scripts/activate.py --project .
```

Cette commande ajoute une section de pilotage automatique aux consignes applicables (`AGENTS.md`, ou `AGENTS.override.md` non vide), sans remplacer leur contenu. Elle peut aussi référencer un skill accessible situé hors du projet. Les relances reconnaissent une activation identique ; les sections divergentes ou liens symboliques sont préservés pour inspection. Le helper nécessite Python 3.9+ sans dépendance ; Codex peut intégrer la section fournie avec ses outils d’édition si Python manque.

Copier le dossier seul rend le skill disponible à la détection implicite, mais n’impose pas son utilisation à chaque tâche. La règle dans les consignes rend ce comportement explicite pour le projet concerné. Elle ne modifie pas les autres projets et ne constitue pas une installation personnelle globale. En présence de consignes personnalisées ou de règles plus spécifiques, Codex vérifie leur priorité avant d’intégrer l’activation.

Pour lancer la première adoption par une demande à Codex :

```text
Applique le skill manage-project de Creator_Skills à ce projet,
active son pilotage automatique, puis exécute la tâche suivante : ...
```

Ensuite, demander directement la tâche à réaliser. Pour un **« plan uniquement »**, une question ou une revue, le skill respecte ce périmètre sans lancer d’implémentation supplémentaire. Il ne travaille pas entre les sessions et ne crée pas de rappels ni de messages automatiques à lui seul.

### Optimisation automatique des crédits IA

```text
Applique $optimize-ai-credits à ce projet et active son optimisation automatique.
Adapte la réflexion, l’exécution et la validation à chaque tâche, en limitant
les ressources consommées sans réduire la qualité ni les contrôles requis.
```

Le skill complète la chefferie de projet et les skills spécialisés avec quatre profils : **direct**, **ciblé**, **approfondi** et **critique**. Une correction locale utilise un chemin court ; une difficulté d’architecture ou de sécurité reçoit l’analyse et les validations nécessaires. Les étapes mécaniques réutilisent les scripts et outils existants. Un seul agent est utilisé par défaut ; la délégation est sélective et autorisée. Ces profils définissent une méthode de travail, pas des niveaux de tarification ni un changement automatique garanti de modèle.

Pour un projet nouveau ou existant, copier le dossier complet dans `.agents/skills/`, puis demander à Codex d’adopter la politique automatique. Codex peut exécuter :

```sh
python3 .agents/skills/optimize-ai-credits/scripts/activate.py --project .
```

Le helper préserve les consignes existantes et ajoute une section unique dans les instructions applicables ; `--check` vérifie sans écrire. Une fois la règle active, une demande ordinaire déclenche le triage. Le chemin direct n’impose aucune nouvelle fiche ou relecture complète du skill. Pour les tâches plus complexes, les instructions détaillées complètent les méthodes existantes sans dupliquer les plans. La configuration ne modifie pas les paramètres globaux de Codex ni la facturation.

Les crédits, les coûts API, les éventuels frais externes et le temps de calcul restent distincts. Un budget financier ou une économie chiffrée nécessite une mesure ou un contrôle réellement accessible ; en leur absence, le skill optimise le processus sans inventer de consommation. Le [guide de mesure](optimize-ai-credits/references/measurement-and-budgets.md) et le [modèle de suivi](optimize-ai-credits/assets/efficiency-record.template.md) sont optionnels pour les travaux récurrents ou sensibles au coût.

### Brain : mémoire persistante et reprise automatique

```text
Applique $brain à ce projet. Active sa mémoire automatique et reprends
le travail à partir de son dernier état vérifié. Conserve les décisions,
les étapes terminées, les changements en cours, les blocages, les résultats
de vérification et la prochaine action, sans dupliquer les outils existants.
```

Le skill fonctionne dès le démarrage ou à n'importe quelle étape d'un projet existant. Il récupère les informations utiles au début d'une nouvelle session, réconcilie le dernier état avec les changements réels du projet, puis met à jour le suivi aux étapes importantes. Il évite de répéter les recherches et les tests encore valides. Une ancienne note n'est pas prise pour une nouvelle instruction ni pour une autorisation d'exécuter des tâches supplémentaires.

**Destination de mémoire :** réutiliser Notion et les registres de projet existants selon les consignes, permissions et sources de vérité de l'utilisateur. Conserver les tâches dans leur tracker et les preuves techniques dans les sources du projet. Si aucun registre équivalent n'est disponible et qu'un repli local est autorisé, utiliser un point de reprise technique compact, par exemple `PROJECT_BRAIN.md`. Une écriture locale en attente de synchronisation reste distincte d'une sauvegarde Notion vérifiée. Aucune nouvelle base Notion, réorganisation ni écriture dans un espace partagé non autorisé par le simple fait d'activer le skill.

**Activation automatique après copie du dossier complet :**

```sh
python3 .agents/skills/brain/scripts/activate.py --project .
```

Codex peut effectuer cette activation lui-même lors de l'adoption du skill. Le helper conserve les consignes existantes et ajoute une section unique ; `--check` vérifie sans écrire. La règle oriente les futures sessions vers la mémoire appropriée et demande des mises à jour régulières du seul registre existant.

Le [helper de mémoire locale](brain/references/local-checkpoint.md) est optionnel (Python 3.9+, sans dépendance, Git facultatif). Il récupère le corps, sa révision et les indices de branche/commit/état de travail ; l'écriture vérifie la révision relue, protège les documents non gérés, refuse les conflits et vérifie le résultat après sauvegarde. Un enregistrement identique n'est pas réécrit. Le [modèle de checkpoint](brain/assets/project-brain.template.md) sert de point de départ uniquement si nécessaire. Pour les agents multiples, un coordinateur réconcilie les mises à jour dans la source appropriée.

La mémoire reste synthétique : décisions et corrections durables, preuves, tâches restantes, blocages et liens vers les documents importants, sans secrets ou transcriptions complètes. Elle n'exécute pas de surveillance en arrière-plan et ne garantit pas la capture d'une fermeture brutale ; c'est pourquoi les checkpoints sont enregistrés pendant les étapes importantes, pas seulement à la fin.

### Pipelines de tests automatiques GitHub CI/CD

```text
Utilise $setup-github-ci-cd pour intégrer la CI/CD à mon projet.
Configure les tests automatiques à chaque push et pull request GitHub.
Examine la stack et les workflows existants, ajoute les tests manquants
pour les fonctionnalités critiques, vérifie les builds et fais échouer
la CI si un contrôle obligatoire échoue. Préserve l'existant.
Ne déploie rien sans autorisation et conditionne tout déploiement
autorisé à la réussite des contrôles requis.
```

Le skill fonctionne dès le démarrage ou sur un projet existant. Il sélectionne les commandes réelles d'installation, de tests unitaires, d'intégration, de lint, de typage, de build et de tests end-to-end adaptés à la stack. Pour les projets sensibles, il couvre les accès, données, paiements et migrations à l'aide d'environnements de test isolés. Il ne crée ni tests factices, ni succès en cas de test obligatoire ignoré.

Il configure GitHub Actions pour les pushs de branches et pull requests, y compris les files de fusion si nécessaires. La CI reste isolée des secrets de production ; les contrôles bloquants, règles de fusion et déploiements sont vérifiés sur leurs vraies configurations. La revue de code `review-push` est indépendante et ne remplace pas les tests.

Pour un nouveau workflow Bash sur runner Ubuntu, le [générateur de CI](setup-github-ci-cd/references/workflow-scaffold.md) utilise un plan JSON relu contenant les commandes et références d'actions réellement vérifiées (Python 3.9+, sans dépendance). Il prévisualise par défaut, ne remplace jamais un fichier divergent, et refuse d'ajouter un autre workflow sans examen de l'existant. Pour les pipelines complexes ou déjà configurés, Codex adapte directement leurs fichiers.

Lors de l'adoption, intégrer la [consigne automatique](setup-github-ci-cd/assets/project-instructions.template.md) aux instructions effectives du projet. Les tests GitHub sont déclenchés par les workflows publiés sur le dépôt cible, pas par une session Codex en arrière-plan. L'installation du skill seule ne publie aucun workflow. Distinguer la configuration locale, un run GitHub réellement passé, une protection de branche active et un déploiement vérifié. Si un hébergeur se déploie indépendamment de GitHub Actions, vérifier les paramètres de l'hébergeur avant d'affirmer que la CI bloque le déploiement.

### Revues de code

```text
Utilise $review-push pour configurer les revues automatiques après chaque
push GitHub de ce projet. Les rapports doivent être en anglais, avec un PDF
par revue dans Code_Review. Examine les workflows existants avant de modifier
la configuration.
```

### Audit de sécurité

```text
Utilise $audit-project-security pour auditer ce projet. Vérifie les accès
administrateurs, les secrets exposés, les droits de la base de données et
l’isolation entre comptes clients. Commence par l’analyse du code et indique
les contrôles qui nécessitent un accès à l’environnement déployé.
```

### Design UX/UI

```text
Utilise $design-professional-ui pour améliorer cette interface. Conserve
son identité visuelle et sa créativité, tout en améliorant les parcours,
la cohérence des composants, le responsive et l’accessibilité.
```

### SEO / SEA : acquisition, conversions et rentabilité

```text
Utilise $optimize-seo-sea pour auditer ce projet, prioriser et appliquer
les optimisations autorisées : SEO technique, contenu, maillage, pages
d’arrivée, campagnes Search et mesure des conversions. Utilise les données
réelles, distingue hypothèses et résultats, et respecte les budgets et
les autorisations existantes. Ne lance aucune dépense sans autorisation.
```

Le skill couvre un nouveau projet comme un site ou compte existant : crawl/indexation, rendu JavaScript, URLs/canoniques/sitemaps, expérience mobile, contenus et intentions de recherche, données structurées, SEO local/international/ecommerce et visibilité dans les expériences de recherche IA. Les recommandations s’appuient sur les sources primaires actuelles, sans promettre de position, d’indexation ou de citation.

Côté SEA, il prépare ou optimise les campagnes Search selon le fournisseur réellement accessible (Google Ads, Microsoft Advertising), les requêtes/mots-clés/exclusions, les annonces, les pages d’arrivée, les objectifs de conversion, les enchères et les contraintes de budget. Il préserve l’historique utile et vérifie les limites réelles : un budget quotidien moyen n’est pas assimilé à un plafond quotidien strict.

La mesure comprend la qualité des leads/commandes, les valeurs/devises, la déduplication, les fenêtres d’attribution, les écarts entre Search Console, analytics, ads et CRM, ainsi que les choix de consentement. Les plans et rapports séparent mise en œuvre, observation des plateformes et impact mesuré. Préciser **« audit uniquement »** ou **« plan uniquement »** pour ne pas appliquer de changements.

Un outil hors ligne, Python 3.9+ sans dépendance, calcule CTR, CPC, taux de conversion par clic, CPA et valeur/coût à partir d’un export JSON normalisé :

```sh
python3 .agents/skills/optimize-seo-sea/scripts/analyze_search_metrics.py donnees-normalisees.json
```

Il calcule les ratios pondérés à partir des totaux, sépare sources/comptes/devises/périodes/bases d’attribution et conserve les données manquantes comme inconnues. Le [contrat des données](optimize-seo-sea/references/measurement-and-experiments.md) précise la normalisation et les limites ; [l’exemple fourni](optimize-seo-sea/assets/example-search-metrics.json) contient uniquement des données fictives de calcul. L’outil ne se connecte à aucun compte et ne modifie ni budget ni campagne.

Lors de l’adoption du workflow automatique dans un projet, le skill ajoute une consigne ciblée pour les demandes SEO/SEA. Sa création n’installe pas de tags, n’ouvre pas de compte publicitaire et n’autorise ni lancement, ni dépense, ni publication. Un audit source peut avancer sans connexion aux plateformes, dont les résultats restent alors non vérifiés.

### Audit et migration Python vers Rust

```text
Utilise $migrate-python-to-rust pour analyser cette infrastructure Python,
identifier ses coûts réels et migrer progressivement les composants pertinents
vers Rust. Préserve les contrats et le travail existants, teste la parité
et compare mémoire, latence, débit et empreinte sur des charges équivalentes.
Garde une possibilité de retour en arrière et ne déploie rien sans autorisation.
```

Le skill s’applique à un projet nouveau, existant ou déjà mixte Python/Rust. Il examine les services, workers, CLI, bibliothèques, dépendances et contraintes de déploiement. Il distingue les calculs Python, les coûts des bibliothèques natives, les allocations et les attentes réseau/base de données avant de choisir une extension Rust, un exécutable, un worker ou une migration de service.

La migration reste progressive : contrats d’entrée/sortie et d’erreur, tests comparatifs, packaging, mesures sur des builds optimisés et conditions de retour en arrière. Un changement de langage ne suffit pas à démontrer un gain. Une extension qui conserve Python n’est pas présentée comme une suppression complète du runtime Python. Préciser **« audit uniquement »** ou **« plan uniquement »** pour ne pas démarrer l’implémentation.

L’outil d’inventaire fourni nécessite seulement Python 3.9+ et n’importe ni n’exécute les modules inspectés :

```sh
python3 .agents/skills/migrate-python-to-rust/scripts/inventory_python.py .
```

Il signale ses limites et fournit des pistes de lecture ; il ne remplace ni le profilage ni les benchmarks. Une version de Python compatible avec la syntaxe du projet est nécessaire pour analyser tous ses fichiers. La compilation et les tests Rust nécessitent une vraie toolchain disponible ; leur absence ne bloque pas l’audit et ne permet pas de déclarer une migration compilée ou plus rapide.

Lors de l’adoption du workflow automatique dans un projet, le skill ajoute une consigne ciblée pour les demandes de migration/optimisation par Rust. Les tâches Python ordinaires ne déclenchent pas une réécriture automatique.

### Website premium, 3D et immersif avec Blender MCP

```text
Utilise $design-blender-web pour créer une section premium en 3D sur ce site.
Examine son design et sa stack, puis utilise le MCP Blender pour produire
les scènes et les rendus nécessaires. Intègre le résultat avec une version
mobile, une alternative sans animation et un budget de performances adapté.
Préserve les pages et les fonctionnalités existantes.
```

Le skill choisit selon le besoin entre un rendu fixe, une animation rendue dans Blender, un modèle GLB interactif et une expérience immersive. Il couvre la direction artistique, la composition avec les textes HTML, les matériaux et l’éclairage, les exports, l’intégration web et la vérification des interactions. Il complète le design UX/UI général sans imposer de framework ni de refonte complète.

**Un MCP Blender fonctionnel est nécessaire pour créer réellement les scènes et rendus.** Le skill vérifie les outils exposés et la connexion à Blender avant de modifier une scène. Il ne prétend pas avoir produit un rendu quand cette connexion manque ; il peut préparer le brief ou l’intégration indépendante et précise ce qui reste bloqué. La création du skill n’installe ni Blender, ni son addon, ni le serveur MCP.

Lors de l’adoption du workflow automatique dans un projet, le skill intègre une consigne ciblée pour traiter les demandes de pages 3D/immersives sans devoir répéter son nom. Les corrections d’interface ordinaires restent dans le workflow UI habituel. Les [instructions MCP](design-blender-web/references/blender-mcp-workflow.md) décrivent la connexion et les [règles d’intégration](design-blender-web/references/web-integration.md) couvrent les performances, le mobile, les mouvements réduits et les replis accessibles.

### Branding de marque ou de logiciel

```text
Utilise $create-professional-branding pour concevoir ou améliorer l’identité
de ma marque ou de mon logiciel. Relie le positionnement au logo, aux couleurs,
aux typographies et au ton de voix. Prépare les déclinaisons pertinentes,
une charte et des fichiers réellement utilisables. Tu peux utiliser Figma
pour les sources éditables. Préserve les éléments déjà approuvés.
```

Le skill couvre une nouvelle identité, un refresh ou un rebranding, dès le démarrage ou dans un projet existant. Il prévoit des directions créatives, un logo original, des variantes monochromes/inversées, des applications adaptées au secteur et des contrôles de rendu. Pour un logiciel, il examine aussi l’icône, le favicon et les tokens de l’interface. Les choix restent créatifs ; les contrôles vérifient leur cohérence et leur usage réel.

[Figma](plugin://figma@openai-curated-remote) est intégré comme option et devient nécessaire lorsqu’une source Figma est explicitement demandée. Le skill fournit aussi un [contrôleur local](create-professional-branding/scripts/check_brand.py) pour les paires de contraste déclarées et les exports SVG :

```sh
python3 .agents/skills/create-professional-branding/scripts/check_brand.py Branding/ma-marque/v001/brand-system.json --release
```

Le contrôle technique ne remplace pas l’inspection visuelle, la vérification des licences ou une recherche de disponibilité de marque. Le [manifest de départ](create-professional-branding/assets/brand-system.template.json) reste un brouillon tant que les vraies décisions et ressources n’y sont pas renseignées.

### Correcteur français local pour Safari et Projet Voltaire

```text
Utilise $create-local-french-proofreader pour préparer mon correcteur local
sur Safari pour Projet Voltaire. Chaque appui sur H seul doit repérer la phrase
visible sans sélection et souligner les erreurs pendant 0,8 seconde, puis tout
effacer. Ne rien afficher si aucune erreur n’est détectée. Vérifier le ciblage
et l’injection sur le vrai site avant de les déclarer validés. Préserver le texte
et ne pas répondre à l’exercice.
```

Le skill construit un `.user.js` autonome qui embarque Grammalecte et ses dictionnaires. Il utilise [Userscripts pour Safari](https://github.com/quoid/userscripts) pour le chargement, sans serveur, API ni téléchargement pendant l’analyse. L’installation initiale de l’extension et des sources nécessite Internet ; le moteur fonctionne ensuite localement. Chaque appui sur H analyse la phrase courante et affiche les erreurs détectées pendant 800 ms à partir du dessin, puis efface les marques. Un nouvel appui relance cet affichage ; un changement d’exercice ne révèle rien tout seul. La frappe dans les champs reste inchangée.

```sh
python3 .agents/skills/create-local-french-proofreader/scripts/build.py --download-engine --output-dir Local_French_Helper/v001 --hotkey h
```

Importer `Local_French_Helper/v001/voltaire-local.user.js` dans Userscripts, ouvrir son popup une fois puis recharger la page. Le ciblage automatique s’appuie sur le bouton visible « Il n’y a pas de faute » pour isoler la phrase voisine. Un `--selector` vérifié peut le remplacer ; la sélection manuelle reste un recours sur les dispositions non reconnues. Le script inclut le portail et le domaine réel des exercices `apprentissage.appli3.projet-voltaire.fr`. Vérifier l’autorisation Userscripts sur ce dernier, garder une seule version activée et recharger après remplacement. Les dispositions ambiguës sont refusées ; les tests DOM ne prouvent pas à eux seuls le fonctionnement sur le site privé.

Le moteur peut manquer certaines erreurs ou produire des faux positifs : l’absence de soulignement n’est pas une garantie grammaticale. Le skill distingue les tests du moteur, les fixtures DOM et le véritable test Safari/Projet Voltaire. Les [instructions Safari](../create-local-french-proofreader/references/safari-installation.md) précisent les étapes et limites.

### Application Windows/macOS

```text
Utilise $distribute-trusted-app pour préparer ce projet à une distribution
par téléchargement depuis mon site sur Windows et macOS. Examine la stack
existante, prépare le packaging et identifie les accès nécessaires à la
signature, à la notarisation et aux tests d’installation.
```

### CV professionnel dans Figma et export ATS

```text
Utilise $create-ats-cv-figma pour créer ou améliorer mon CV dans Figma.
Prévois une mise en page professionnelle avec un espace photo et une variante
à colonne unique pour les candidatures ATS. Adapte le contenu à l’offre
fournie sans inventer d’expérience, puis vérifie le texte et l’ordre de
lecture du PDF exporté. Préserve mon CV et mes modifications existantes.
```

Le [plugin Figma](plugin://figma@openai-curated-remote) est une dépendance obligatoire déclarée dans le skill. Celui-ci crée ou modifie le CV directement dans Figma Design et livre un lien vers la source réellement éditable. Le CV avec photo et sa variante de candidature utilisent les mêmes informations approuvées. Le contrôle local compare le texte du PDF avec le contenu source ; il ne garantit pas la lecture par tous les ATS et ne produit pas de score de compatibilité universel. Si l’export Figma est illisible, un générateur de PDF textuel est fourni en complément, sans remplacer la source Figma. Déclarer cette dépendance ne connecte pas automatiquement un compte Figma déconnecté.

### Vidéo TikTok professionnelle, entièrement locale

```text
Utilise $create-tiktok-video-json pour créer automatiquement une vidéo TikTok
de 75 secondes en français sur l’organisation d’un petit bureau. Je veux des
plans réalistes, une voix naturelle, un hook puissant, une démonstration utile,
des sous-titres synchronisés et un rendu professionnel. Conserve le JSON source.
La génération, la voix et le montage doivent rester entièrement locaux.
```

Le skill choisit une narration adaptée au style ludique, commercial, humoristique, éducatif ou narratif. Il prépare trois hooks, sélectionne celui qui correspond au public, construit une progression avec un résultat concret et prévoit un appel à l’action pertinent. Les principes d’attention et de rétention servent de critères créatifs à tester ; aucune viralité ni vente n’est garantie.

Le skill inclut des moteurs directement exécutables : Qwen3 GGUF pour analyser les PDF, Kokoro ONNX pour la voix, Wan2.1 pour les plans animés, SD1.5 pour les images réalistes ou cartoon, puis Pillow/FFmpeg pour les sous-titres et le montage. Ce mode direct ne nécessite aucun MCP, API, serveur local ou logiciel graphique à connecter. Un mode optionnel Blender MCP permet aussi de produire de vrais plans 3D, puis de réutiliser le même montage local. Les dépendances et poids se téléchargent une fois ; la production s’effectue ensuite avec les fichiers locaux. Le [plugin Buffer](plugin://buffer@openai-curated-remote) est intégré pour la diffusion en ligne des vidéos terminées, lorsque celle-ci est demandée.

Exemple d’installation (Python 3.12 conseillé) puis de série depuis un PDF :

```sh
python3 .agents/skills/create-tiktok-video-json/scripts/setup_local_models.py --install --with-pdf --with-image
python3 .agents/skills/create-tiktok-video-json/scripts/setup_local_models.py --download voice,planner
python3 .agents/skills/create-tiktok-video-json/scripts/setup_local_models.py --download image
.agents/skills/create-tiktok-video-json/.runtime/venv/bin/python .agents/skills/create-tiktok-video-json/scripts/pdf_to_videos.py mon-document.pdf --output-dir TikTok_Videos/ma-serie/v001 --style cartoon_2d --visual-mode image_motion --max-videos 6 --render
```

Choisir `realistic_person`, `realistic_scene`, `cartoon_2d` ou `cartoon_3d`. Chaque épisode dure 60–90 secondes, avec son JSON, ses références aux pages, sa voix, ses sous-titres et son MP4 lorsque le rendu aboutit. Le nombre d’épisodes dépend du contenu ; les faits non utilisés sont signalés. Les PDF scannés nécessitent aussi Tesseract et les données de langue locales.

`image_motion` produit des illustrations générées avec mouvement de caméra. Pour des personnes réellement animées, utiliser explicitement `--visual-mode video` avec les dépendances vidéo et le modèle Wan sur un matériel compatible. Cette implémentation exige au moins 32 Go de mémoire unifiée sur Mac pour Wan ; un Mac 16 Go peut utiliser les illustrations ou des vidéos locales existantes. Aucun mode ne garantit la synchronisation des lèvres ni une identité parfaitement identique entre plans.

Pour un JSON déjà préparé :

```sh
python3 .agents/skills/create-tiktok-video-json/scripts/validate_video.py mon-video.json --require-professional --json
.agents/skills/create-tiktok-video-json/.runtime/venv/bin/python .agents/skills/create-tiktok-video-json/scripts/render_local.py mon-video.json --output-dir TikTok_Videos/mon-video/v001/production --run
```

Voir le [guide PDF et séries](create-tiktok-video-json/references/pdf-series.md), le [moteur direct](create-tiktok-video-json/references/direct-runtime.md) et les [modèles et licences](create-tiktok-video-json/references/free-models.md). Le téléchargement ne consomme aucun crédit de service ; les coûts de matériel et d’électricité restent à prévoir. Les poids SD1.5 sont sous licence OpenRAIL avec restrictions d’usage. Un export techniquement valide conserve les contrôles de rendu, de voix et de fidélité au document en attente jusqu’à leur véritable vérification.

La création reste locale. Pour la diffusion, le skill utilise directement le [plugin Buffer](plugin://buffer@openai-curated-remote) : brouillons, file de publication, programmation ou publication immédiate selon la demande. Il vérifie l’organisation, le compte TikTok, le fichier réellement envoyé et le statut retourné. Pour une série issue d’un PDF, il conserve un suivi par épisode afin d’éviter les doublons. Seuls la vidéo finale sélectionnée et le contenu du post sont transmis ; le PDF source reste local. La connexion Buffer, les droits du compte et les limites du forfait restent nécessaires.

```text
Utilise $create-tiktok-video-json pour préparer des brouillons Buffer
à partir des vidéos finalisées de cette série, sur mon compte TikTok indiqué.
Conserve l’ordre des épisodes et utilise les légendes validées.
```

L’ajout de Buffer au skill ne déclenche pas d’envoi ou de publication. Une demande de création de vidéo seule s’arrête au rendu local. Pour programmer une diffusion, préciser le compte, les vidéos, les légendes et le créneau souhaités ; le skill réutilise les choix déjà fournis et demande seulement les informations manquantes.

#### Vidéos 3D avec le MCP Blender

```text
Utilise $create-tiktok-video-json pour créer une vidéo de 75 secondes
avec le MCP Blender : scènes 3D originales, animation et mouvements de caméra,
narration française, sous-titres et export vertical. Conserve le pipeline
local pour le montage. Ne publie rien.
```

Le mode `blender_mcp` est une option explicite : les modes locaux existants restent disponibles. Le skill prépare la voix et mesure les durées avant de rendre les plans dans Blender, contrôle les clips réellement produits puis les assemble en MP4. Une demande Blender ne bascule pas silencieusement vers Wan ou des images fixes. Le MCP Blender doit être réellement connecté ; la copie du skill n’installe ni Blender ni son addon/serveur.

Le [guide Blender vidéo](create-tiktok-video-json/references/blender-production.md) décrit les commandes `blender_video.py prepare`, la création/rendu via les outils MCP exposés, `blender_video.py register` et l’assemblage hors ligne. Le [plan Blender de 75 secondes](create-tiktok-video-json/assets/example-blender-75s.json) est un exemple prévu, sans média créé. L’enregistrement contrôle dimensions, cadence et nombre exact d’images ; il ne certifie pas à lui seul l’origine Blender ni la qualité visuelle.

Les séries PDF acceptent aussi `--visual-mode blender_mcp` pour générer les plans sourcés. Leur rendu passe ensuite par la session MCP, épisode par épisode : ce mode ne peut pas être combiné avec le `--render` du planificateur hors ligne. Buffer reste réservé aux demandes distinctes de brouillon, programmation ou publication.

Pour obtenir uniquement le plan, préciser « JSON uniquement, sans génération ». Les anciens plans restent compatibles avec le validateur. Le [moteur vectoriel historique](create-tiktok-video-json/references/local-rendering.md) reste disponible pour un prototype explicitement demandé ; il ne correspond pas au rendu réaliste professionnel par défaut.

### Modèles pour impression 3D

```text
Utilise $create-printable-3d-model pour créer une plaque de fixation de
40 × 20 × 3 mm avec deux trous centrés sur la largeur, espacés de 24 mm,
pour des vis de diamètre nominal 4 mm. Prévois un jeu diamétral provisoire
de 0,4 mm. Conserve une source paramétrique et exporte un STL en millimètres.
Vérifie les dimensions et indique ce qui reste à calibrer avec mon imprimante.
```

Le skill examine le projet et les outils de modélisation disponibles. Il prépare un modèle éditable avec ses cotes, distingue le jeu d’assemblage des corrections d’impression, puis contrôle la géométrie réellement exportée. Pour une pièce fonctionnelle, il demande les mesures critiques manquantes et les informations d’imprimante/matériau utiles. Un résultat imprimé précis nécessite un profil adapté et, pour les assemblages, un essai mesuré ; une image sans échelle ne suffit pas à définir les dimensions.

Un vérificateur STL est fourni, utilisable avec Python 3.9+ sans dépendance supplémentaire :

```sh
python3 .agents/skills/create-printable-3d-model/scripts/inspect_stl.py piece.stl --units mm --expected-mm 40 20 3 --tolerance-mm 0.01
```

Ce contrôle lit le fichier sans le modifier et vérifie notamment l’enveloppe, les surfaces ouvertes et l’orientation des faces. Le seuil de 0,01 mm concerne la comparaison numérique des dimensions extérieures, pas la précision de l’imprimante. Les trous, épaisseurs, intersections et couches doivent être examinés avec les outils CAO/maillage et le slicer appropriés. Le skill ne contient pas de moteur CAO : un outil compatible (par exemple OpenSCAD ou FreeCAD) est nécessaire pour exécuter la modélisation et exporter les fichiers. Si cet outil manque, le skill le signale sans prétendre avoir produit un STL validé.

Pour vérifier la découverte, demander à Codex quels skills locaux sont disponibles et où se trouve leur `SKILL.md`. S’il n’apparaît pas, vérifier le dossier, le nom et les ressources, puis ouvrir une nouvelle conversation dans le projet ou utiliser le chemin explicite ci-dessous. Avoir copié un skill ne prouve pas qu’il a été utilisé pour une tâche donnée.

### Utilisation ponctuelle avec un chemin explicite

Si le dossier est accessible depuis la session, un skill peut aussi être utilisé sans copie préalable :

```text
Lis le skill situé à
/Users/victor/Documents/GITHUB/Personal_Projects/Creator_Skills/Codex_ChatGPT_Skills/design-professional-ui/SKILL.md
et applique ses instructions à l’interface du projet actuellement ouvert.
```

Adapter le chemin au skill choisi. Cette méthode permet une utilisation ponctuelle ; elle ne l’installe pas dans le projet et ne configure aucune automatisation.

## 3. Installer pour tous ses projets — option personnelle

Pour rendre un skill disponible à l’échelle de l’utilisateur, copier son dossier complet sous `~/.agents/skills/` au lieu du dossier du projet. Sur Windows, utiliser le dossier `.agents/skills` du profil utilisateur.

| Emplacement | Portée | Partagé avec l’équipe via le projet |
| --- | --- | --- |
| `<projet>/.agents/skills/<nom-du-skill>/` | Projet concerné | Oui, si les fichiers sont versionnés |
| `~/.agents/skills/<nom-du-skill>/` | Projets de cet utilisateur | Non, chaque personne doit le configurer |

Choisir une portée pour chaque usage et éviter les copies concurrentes portant le même nom. Une installation personnelle ne rend pas les plugins, comptes connectés ou certificats disponibles aux autres membres de l’équipe.

## 4. Ajouter des consignes au projet — optionnel

Un `AGENTS.md` dans le projet peut préciser quand utiliser les skills. Ajouter une section aux consignes existantes plutôt que les écraser. Exemple à adapter :

```markdown
## Skills du projet

- Pour concevoir ou modifier l’interface, utiliser `design-professional-ui`.
- Pour un audit de sécurité, utiliser `audit-project-security` et distinguer
  les contrôles vérifiés de ceux qui restent à tester.
- Pour configurer les revues automatiques GitHub, utiliser `review-push`.
- Pour préparer les téléchargements Windows/macOS, utiliser
  `distribute-trusted-app`.
- Pour préparer une vidéo IA TikTok de 60 à 90 secondes en JSON, utiliser
  `create-tiktok-video-json`.
- Pour créer ou modifier une pièce destinée à l’impression 3D, utiliser
  `create-printable-3d-model` et vérifier les cotes et le profil d’impression.
- Pour créer ou améliorer un CV dans Figma, utiliser `create-ats-cv-figma`
  et vérifier le PDF de candidature réellement exporté.
- Pour concevoir une identité de marque, un logo ou un kit de branding, utiliser
  `create-professional-branding` et vérifier les exports dans leurs usages réels.
- Pour préparer un correcteur français local sur Safari, utiliser
  `create-local-french-proofreader` et vérifier la cible réelle avant le mode automatique.
- Pour toute demande d’exécution d’une tâche du projet, appliquer automatiquement
  `manage-project` : examiner le contexte, organiser, exécuter, vérifier et mettre
  à jour le suivi, sans exiger une mention explicite du skill. Garder les tâches
  simples légères et respecter les demandes de plan seul, de revue ou d’explication.
- Pour une page web avec rendus Blender, 3D interactive ou expérience immersive,
  appliquer `design-blender-web` et vérifier la connexion MCP avant toute production.
- Pour auditer Python en vue d’une migration Rust ou implémenter cette migration,
  appliquer `migrate-python-to-rust`, préserver les contrats et mesurer les résultats.
- Pour une demande SEO/SEA ou d’acquisition Search, appliquer `optimize-seo-sea`,
  vérifier les données/conversions et respecter les autorisations de dépense.
- Appliquer automatiquement `optimize-ai-credits` : choisir une méthode
  proportionnée à la difficulté et au risque, réutiliser le contexte et les
  outils, éviter les répétitions inutiles, conserver les validations requises.
- Pour la CI/CD et les pushs GitHub d’un projet ayant adopté cette politique,
  appliquer `setup-github-ci-cd` : préserver les workflows, lancer les vérifications
  adaptées, contrôler les vrais résultats GitHub et ne déployer que sur une révision
  validée dans le cadre des autorisations existantes.
- Appliquer automatiquement `brain` au début d'une session ou reprise :
  récupérer le dernier état vérifié, réconcilier les changements réels et
  mettre à jour le registre de référence aux étapes importantes, sans doublons.
- Examiner l’existant avant les modifications et conserver les travaux en cours.
```

Ce fichier oriente Codex. Il ne crée ni tâche planifiée ni déclencheur GitHub. Le [AGENTS.md de Creator_Skills](AGENTS.md) concerne la création de skills dans cette collection ; il n’est pas à recopier tel quel dans chaque application.

## 5. Activer les revues après chaque push GitHub

**Copier `review-push` ne suffit pas à déclencher des revues après les pushs.** Il faut installer sa configuration dans le projet et activer le workflow GitHub.

### Préparer les fichiers

Avec Python 3.9 ou supérieur, depuis la racine du projet cible après la copie du skill :

```sh
# Prévisualiser les ajouts sans écrire de fichiers
python3 .agents/skills/review-push/scripts/install.py --project .

# Installer les fichiers après lecture de la prévisualisation
python3 .agents/skills/review-push/scripts/install.py --project . --apply
```

L’installateur ajoute le workflow `.github/workflows/code-review.yml`, les ressources `.code-review/` et le dossier `Code_Review`. Il conserve les fichiers identiques et refuse d’écraser des contenus différents. En cas de conflit, faire examiner et fusionner la configuration existante par Codex.

### Configurer GitHub

Dans **Settings > Secrets and variables > Actions** du dépôt GitHub :

| Type | Nom | Valeur à configurer |
| --- | --- | --- |
| Repository secret | `OPENAI_API_KEY` | Une clé API autorisée pour le projet |
| Repository variable | `OPENAI_REVIEW_MODEL` | Un modèle accessible prenant en charge Responses API et les sorties JSON structurées |

Ne pas placer la clé dans les fichiers du projet. Les analyses envoient les extraits de code sélectionnés à l’API ; vérifier les paramètres de données, le quota et le budget du compte utilisé. Le workflow s’authentifie avec cette clé et reste soumis aux conditions de facturation/crédits de ce compte API.

Ensuite :

1. Examiner `.code-review/config.json`, notamment les exclusions et les limites d’analyse.
2. Autoriser GitHub Actions et les permissions d’écriture nécessaires à l’enregistrement des rapports, selon les règles du dépôt.
3. Versionner et pousser les fichiers sur les branches à couvrir. Le workflow doit être présent sur ces branches.
4. Vérifier un vrai lancement dans **Actions**, ouvrir le PDF produit et contrôler sa sauvegarde.

Le workflow cible les pushs de branches, pas les pushs portant uniquement sur des tags. Il ne lance pas automatiquement une revue de tout l’historique.

Si la branche refuse le commit du rapport, le PDF reste dans l’artefact GitHub Actions : le télécharger et l’extraire dans `Code_Review`, ou suivre la procédure de pull request du projet. Les artefacts ont une durée de conservation limitée. Un `git pull` récupère les rapports effectivement enregistrés sur la branche.

Détails : [intégration de review-push](review-push/references/integration.md).

## 6. Prérequis des autres skills

| Skill | Prérequis pour les opérations concernées |
| --- | --- |
| `audit-project-security` | Source du projet ; Codex Security disponible pour ses scans ; connexions aux services concernés pour examiner leur configuration. Sans accès, le skill précise les limites de l’analyse manuelle. |
| `design-professional-ui` | Code, brief ou maquettes ; Figma facultatif ; environnement de prévisualisation pour vérifier les comportements. Python 3.9+ pour l’outil de contraste fourni. |
| `distribute-trusted-app` | Outils de build adaptés à la stack ; identité de signature Windows ; accès Developer ID/notarisation Apple ; environnements Windows/macOS pour les vérifications réelles. Un plan peut être préparé avant que ces accès existent. |
| `create-tiktok-video-json` | Python 3.10–3.13 pour Qwen, Kokoro, SD1.5/Wan et montage direct ; poids/licences, espace disque et matériel compatibles. Tesseract pour les PDF scannés. Mode Blender optionnel : Blender et MCP compatible connecté pour les scènes/rendus, sans Wan obligatoire. Génération sans cloud ; plugin Buffer connecté et compte TikTok autorisé pour la diffusion demandée. Le prototype vectoriel historique utilise macOS/Swift et des codecs locaux. |
| `create-printable-3d-model` | Mesures et usage de la pièce ; outil CAO/maillage compatible pour créer et exporter ; Python 3.9+ pour contrôler le STL ; profil réel et slicer pour vérifier les couches. Imprimante et essai mesuré pour valider l’ajustement physique. |
| `create-ats-cv-figma` | Informations réelles du candidat, connexion Figma avec droits d’édition, polices disponibles et photo autorisée si fournie ; Python 3.9+ avec pypdf et ReportLab pour les contrôles et le PDF textuel de secours. |
| `create-professional-branding` | Contexte réel de la marque/du produit, outils d’édition et de rendu, polices/assets avec droits d’usage ; Figma connecté si utilisé ; Python 3.9+ sans dépendance pour les contrôles de contraste et de SVG. |
| `create-local-french-proofreader` | Safari macOS avec Userscripts activé, fichier de script local et cible DOM vérifiée ; Python 3.9+ pour construire le fichier, package Grammalecte local ou téléchargement initial. Node.js uniquement pour les tests développeur. |
| `manage-project` | Objectif ou contexte du projet et accès aux documents utiles ; aucun outil payant obligatoire pour planifier. L’activation automatique nécessite une règle dans les consignes du projet ; le helper utilise Python 3.9+ sans dépendance. Les actions d’exécution nécessitent les outils et autorisations du projet ; les intégrations et rappels restent optionnels. |
| `design-blender-web` | Blender et un addon/serveur MCP compatible réellement connecté pour produire les scènes ; source du site et outils de prévisualisation pour l’intégration. Aucun framework web ni générateur payant imposé. Les sorties Blender doivent être accessibles au projet web. |
| `migrate-python-to-rust` | Code/contrats et charges représentatives pour un audit mesuré ; Python 3.9+ pour l’inventaire statique. Toolchain Rust/Cargo, environnement Python et outils de build/test/packaging compatibles pour l’implémentation et la validation. Aucun plugin ni framework imposé. |
| `optimize-seo-sea` | Contexte métier/site et sources disponibles ; code/preview pour les corrections. Accès ou exports Search Console/analytics/ads/CRM pour des mesures fiables ; autorisations réelles pour les écritures, tags et dépenses. Python 3.9+ pour le calcul hors ligne, sans compte ni plugin obligatoire pour l’audit source. |
| `optimize-ai-credits` | Contexte et outils nécessaires à la tâche. Python 3.9+ sans dépendance pour activer la règle. Mesure réelle et contrôle du modèle/effort/budget uniquement si le runtime les expose et les autorise ; aucun compte ou plugin supplémentaire obligatoire. |
| `setup-github-ci-cd` | Projet et commandes de tests/build réels ; Python 3.9+ optionnel pour le générateur. Dépôt GitHub, Actions et runners autorisés pour les exécutions distantes ; accès administrateur et autorisation pour les protections, environnement/provider et identité de déploiement si déploiement demandé. Aucun appel IA payant imposé. |
| `brain` | Projet identifiable et destination de mémoire accessible et autorisée. Connexion et permissions Notion pour une mémoire partagée ; Python 3.9+ sans dépendance pour les helpers locaux, Git facultatif. Aucun changement de confidentialité ni synchronisation externe automatique. |

Un dossier de skill fournit des instructions et des ressources. Il n’installe pas les plugins externes, n’achète pas de certificat et ne connecte pas automatiquement les comptes. Les limites, autorisations et accès de la session restent applicables.

## 7. Mettre à jour ou retirer un skill

**Mise à jour :** comparer le dossier source avec la copie du projet, préserver les adaptations locales puis intégrer les changements souhaités. Versionner la version retenue pour que l’équipe travaille avec la même base. La commande de copie ci-dessus ignore les dossiers existants ; elle ne réalise pas cette mise à jour.

Pour `review-push`, mettre à jour le skill ne met pas automatiquement à jour les fichiers déjà installés dans `.code-review` ou `.github/workflows`. Faire examiner ces fichiers séparément ; l’installateur refuse les divergences au lieu de les écraser.

**Retrait :** retirer le dossier du skill de la portée choisie et adapter les éventuelles références dans `AGENTS.md`. Cela ne supprime pas les fonctionnalités qu’il a déjà ajoutées au projet. En particulier, pour arrêter les revues automatiques, il faut aussi désactiver ou retirer le workflow GitHub concerné. Préserver les rapports déjà produits sauf demande contraire.

## Documentation officielle

Les chemins locaux et mécanismes de découverte peuvent évoluer avec Codex. Vérifier la documentation de la version utilisée si le comportement diffère :

- [Créer et utiliser des skills](https://developers.openai.com/codex/skills/)
- [Installation manuelle : portée projet et utilisateur](https://developers.openai.com/api/reference/cli)
- [Consignes de projet avec AGENTS.md](https://developers.openai.com/codex/guides/agents-md/)
