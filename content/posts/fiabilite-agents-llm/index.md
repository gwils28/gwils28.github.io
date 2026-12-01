---
title: "Fiabilité des agents LLM : tester un assistant avant et après sa mise en production"
date: 2026-12-01
draft: false
description: "Huit semaines de veille active sur l'évaluation des agents LLM : un golden set avec des pièges, un juge LLM binaire et auditable, un garde-fou déterministe, un gate de release qui échoue comme un test unitaire, puis une surveillance de production sans vérité terrain. Ce que mesure chaque brique, et ce qu'elle ne prouve pas."
summary: "Un agent qui réussit une démo n'est pas un agent fiable. Ce que j'ai observé en construisant la couche qui vérifie un assistant documentaire : un jeu de cas avec des pièges, un juge LLM que l'on évalue lui-même, un seuil branché sur la CI, et des signaux de production qui ne demandent aucun label."
categories: ["Veille"]
featureImage: "cover.png"
tags: ["LLM", "agents", "évaluation", "LLM-as-judge", "RAG", "fiabilité", "pass^k", "golden set", "CI", "monitoring", "dérive", "Claude", "python"]
showTableOfContents: true
---

{{< katex >}}

{{< lead >}}
Un agent LLM peut réussir une démonstration et échouer une fois sur trois devant de vrais
utilisateurs. Entre les deux, il manque une couche que l'on construit rarement : celle qui mesure,
avant chaque livraison puis en continu, si l'agent fait toujours ce qu'on attend de lui. Que peut-on
vraiment prouver avec cette couche, et où s'arrête la preuve ?
{{< /lead >}}

{{< note-ia >}}

Cet article restitue **huit semaines de veille active** (du 21 juillet au 14 septembre 2026,
82 commits) sur l'**évaluation et la fiabilité des agents LLM**. Le point de départ était un plan
d'étude : lire un papier récent sur la fiabilité des agents sur des tâches longues, deux guides
pratiques (Anthropic et LangChain) et un survey, puis construire un harness d'évaluation qui bloque
une release comme un test unitaire. Le résultat est un dépôt Python testé et un site de
documentation bilingue dont toutes les figures sont recalculées à partir du code. Tout est
reproductible dans le dépôt
[agent-reliability-evals](https://github.com/gwils28/agent-reliability-evals), dont viennent les
figures, et détaillé chapitre par chapitre sur le
[site du projet](https://gwils28.github.io/agent-reliability-evals/fr/).

{{< alert icon="lightbulb" >}}
**En bref.** Un assistant documentaire de type RAG, quinze cas labellisés, un juge LLM
(`claude-opus-5-5`) et un trafic de production simulé :

1. **Capacité et fiabilité divergent.** Un agent à 75 % de réussite par essai ne réussit dix essais
   d'affilée que dans 6 % des cas ; sur les tâches longues, le papier de Khanal et al. (2026)
   mesure un `pass@1` qui passe de 76 % à 50 %.
2. **Un jeu de test sans cas négatifs ne teste pas le juge.** Les quatre pièges du golden set ont
   tous une citation valide : seul le juge peut les arrêter, et s'il en laisse passer un, le run
   sort en erreur.
3. **Deux évaluateurs indépendants attrapent des échecs différents.** Le juge attrape les pièges et
   les six réponses dégradées, le garde-fou de citation attrape les réponses fidèles mais non
   citées. Aucun ne suffit seul.
4. **Le gate bascule dès la deuxième réponse dégradée** sur onze, avec un code de sortie distinct
   pour « l'agent a régressé » et « l'évaluateur est cassé ».
5. **Le juge en direct concorde avec les labels humains sur les 21 items et rend le même verdict
   sur trois runs.** Mais un juge qui inverserait 5 % de ses verdicts ferait diverger deux runs du
   gate dans 47 % des cas, et même un 11 sur 11 ne prouve qu'une fidélité supérieure à 0,74.
6. **En production, la qualité est un indicateur retardé.** Sur le trafic simulé, les signaux
   d'entrée et de retrieval alertent en 0 à 2 jours, la fidélité estimée par le juge en 6 jours, la
   preuve statistique en 16 jours.
7. **Échantillonner plus de traces n'avance pas la première alerte**, seulement la certitude.
{{< /alert >}}

## 1. Le problème : capacité n'est pas fiabilité

### Ce que mesure un benchmark, et ce dont la production a besoin

Un benchmark d'agent pose en général une question : l'agent **peut-il** réussir cette tâche ? On
lance un essai, on note le résultat, et on rapporte la part de tâches réussies, le `pass@1`. La
production pose une autre question : l'agent réussit-il **à chaque fois** ? Chaque utilisateur vit
un essai, et un échec sur dix n'est pas un score de 90 %, c'est un incident tous les dix appels.

Ces deux questions ont un nom. Soit \(p\) la probabilité qu'un essai réussisse, et \(k\) le
nombre d'essais :

- **`pass@k`** : au moins un des \(k\) essais réussit. C'est la métrique des benchmarks de code,
  où l'on peut générer plusieurs solutions et garder celle qui passe les tests ;
- **`pass^k`** : les \(k\) essais réussissent tous. C'est la métrique d'un agent en service.

Si les essais sont indépendants :

$$
\text{pass@}k = 1 - (1-p)^k
\qquad\qquad
\text{pass}^k = p^k
$$

![pass@k contre pass^k](pass_k.webp "Pour un même taux de succès par essai, pass@k tend vers 1 alors que pass^k décroît géométriquement. Un agent à 75 % ne réussit dix essais d'affilée que dans 6 % des cas.")

À \(k = 1\), les deux coïncident. À \(k = 10\), un agent à 75 % a presque 100 % de `pass@k` et
6 % de `pass^k`. Le billet d'Anthropic *Demystifying evals for AI agents* (janvier 2026) donne
l'exemple de `pass^3` à 75 % : 0,75³ ≈ 42 %. Sa recommandation est simple : `pass@k` quand un seul
succès compte, `pass^k` quand la constance est essentielle.

### Estimer sur des essais réels

En pratique, on lance \(n\) essais par tâche, dont \(c\) réussissent. Les estimateurs non biaisés
(celui de `pass@k` vient de Chen et al., 2021) comptent les sous-ensembles de taille \(k\) :

$$
\widehat{\text{pass@}k} = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}
\qquad\qquad
\widehat{\text{pass}^k} = \frac{\binom{c}{k}}{\binom{n}{k}}
$$

Sur dix essais dont sept réussis, `pass@3` vaut 0,992 et `pass^3` vaut 0,292. La même tâche paraît
résolue ou fragile selon la question posée. Ces estimateurs sont dans `reliability.py` et testés,
mais une précaution compte plus que la formule : **la relation `pass^k = p^k` suppose des essais
indépendants**, et elle est fausse en pratique. Une tâche difficile l'est pour tous les essais, les
échecs sont corrélés. On mesure donc `pass^k` sur des essais répétés plutôt que de le déduire du
`pass@1`.

## 2. Ce que disent les sources

### Le cadre de Khanal, Tao et Zhou (2026)

*Beyond pass@1: A Reliability Science Framework for Long-Horizon LLM Agents* (arXiv, mars 2026)
part du constat de la section précédente et le mesure sur des tâches de durées variées : **396
tâches** en quatre tranches de durée estimée en temps humain (de moins de 5 minutes à plus de
2 heures) et trois domaines (édition de code Python, recherche web, traitement de documents
multi-fichiers), **10 modèles open-weight**, deux scaffolds (ReAct, avec ou sans mémoire), trois
essais par tâche, soit 23 392 épisodes. Chaque tâche est découpée en 3 à 6 sous-tâches pondérées
par leur criticité et notée par un évaluateur programmatique.

Le papier propose quatre métriques :

| Métrique | Définition | Ce qu'elle révèle |
|---|---|---|
| **RDC**, *Reliability Decay Curve* | `pass^k` moyen par tranche de durée | Une courbe plate est qualifiée de « production-safe » |
| **VAF**, *Variance Amplification Factor* | variance du `pass@1` sur tâches longues / courtes | L'éclatement des résultats quand les tâches s'allongent |
| **GDS**, *Graceful Degradation Score* | somme pondérée des sous-tâches réussies | Le crédit partiel : ce qui est fait quand tout n'est pas fait |
| **MOP**, *Meltdown Onset Point* | première étape où l'entropie de l'usage des outils dépasse un seuil en hausse | Le moment où l'agent « décroche » et enchaîne les outils au hasard |

![Décroissance avec la durée](reported_decay.webp "Valeurs rapportées par Khanal et al. (2026), scaffold ReAct, moyenne sur 10 modèles. La courbe en pointillés est calculée ici sous l'hypothèse d'essais indépendants : elle n'est pas rapportée par le papier et sert seulement à visualiser l'ordre de grandeur de pass^3.")

Ce que j'ai retenu des résultats :

- le `pass@1` moyen passe de **76,3 %** sur les tâches courtes à **50,5 %** sur les longues ;
- le **GDS baisse moins vite** (de 0,81 à 0,59) : les agents accomplissent une partie du travail
  même quand ils échouent sur la tâche entière, ce que le score binaire ne voit pas. L'écart dépend
  beaucoup du domaine : de 0,90 à 0,44 en édition de code, de 0,74 à 0,71 en traitement de
  documents ;
- la décroissance est parfois **plus rapide que linéaire** : pour un modèle, le papier prédit
  environ 33 % à l'horizon long et observe 22,2 % ;
- un **VAF au-dessus de 2,3** pour les modèles les plus forts est lu comme une signature de
  capacité (certaines tâches longues réussies, d'autres non) plutôt que d'instabilité ;
- les **décrochages** touchent jusqu'à 19 % des épisodes très longs pour un modèle, alors que sept
  modèles sur dix n'en présentent aucun ;
- la mémoire épisodique naïve **dégrade** le GDS sur les tâches longues pour six modèles sur dix.

Le détecteur de décrochage est le plus simple à reproduire. Il calcule l'entropie de Shannon des
outils appelés sur une fenêtre glissante de cinq actions, et signale la première étape où elle
dépasse 1,711 bits (le seuil calibré par le papier) tout en augmentant. Je l'ai appliqué à une
trajectoire synthétique : un travail concentré sur trois outils, puis une boucle erratique sur six.

![Détecteur de décrochage](meltdown.webp "Détecteur MOP (fenêtre de 5 actions, seuil de 1,711 bits) sur une trajectoire synthétique. Avec cinq actions par fenêtre, trois outils ne peuvent pas dépasser 1,52 bits : franchir le seuil demande au moins quatre outils différents.")

Le détail de la figure m'a appris quelque chose sur le seuil lui-même : avec cinq actions par
fenêtre, trois outils ne peuvent pas dépasser 1,52 bits. Le seuil de 1,711 bits revient donc à
dire « au moins quatre outils différents en cinq actions », une règle qu'on pourrait écrire sans
entropie.

À la lecture, j'ai aussi relevé deux **incohérences internes** du papier : le VAF est défini sur le
rapport long sur court, puis calculé sur (long + très long) sur (court + moyen) dans deux sections ;
la limite de pas vaut 50 dans une section et 70 dans une autre. Je cite les chiffres tels que
publiés, sans les recalculer. Les auteurs signalent eux-mêmes que la durée est un proxy imparfait
de la difficulté, et que seuls des modèles open-weight sont testés.

### Les guides pratiques : Anthropic et LangChain

Deux textes de 2026 servent de référence pratique. Le billet d'Anthropic fixe un **vocabulaire**
que j'ai repris partout : une **tâche** est un test avec des critères de succès, un **essai** une
tentative, un **évaluateur** (*grader*) une logique qui note un aspect de l'essai, une **trace** son
enregistrement complet, et le **résultat** (*outcome*) l'état final de l'environnement. Son
exemple : on vérifie que la réservation existe dans la base, pas ce que l'agent a *dit*.

Il distingue trois familles d'évaluateurs :


| Famille | Exemples | Forces | Limites |
|---|---|---|---|
| **Code** | correspondance de chaînes, tests, vérification de l'état final | rapide, peu coûteux, objectif | fragile face aux variantes valides |
| **Modèle** (juge LLM) | rubrique, assertions en langage naturel, comparaison par paires | flexible, nuancé | non déterministe, à calibrer |
| **Humain** | revue d'expert, annotation, contrôles ponctuels | référence de qualité | lent et cher |

La recommandation est de préférer le déterministe quand c'est possible, de réserver le juge LLM à
ce que le code ne sait pas évaluer, et d'utiliser l'humain pour **calibrer** le juge. Le billet
observe aussi qu'un taux de réussite de 0 % sur de nombreux essais signale le plus souvent une
**tâche cassée**, pas un agent incapable.

La *Agent Evaluation Readiness Checklist* de LangChain (Victor Moreira, mars 2026) compte 37 items
en six sections, de « lire 20 à 50 vraies traces avant de coder l'infrastructure » à « réinjecter
les échecs de production dans les jeux ». Les items qui ont le plus orienté le dépôt :

- **préférer le binaire aux échelles** : un « 3,4 sur 5 de fidélité » n'est pas actionnable, un
  « non » se lit et se corrige ; une question oui ou non empêche aussi le juge de se réfugier au
  milieu ;
- **noter le résultat, pas le chemin** : un agent peut trouver une meilleure route que celle prévue,
  le noter sur sa trajectoire le pénaliserait ;
- **inclure des cas positifs et négatifs** ;
- **calibrer le juge contre l'humain**, avec au moins 20 exemples labellisés pour commencer et
  environ 100 pour une décision de production ;
- **distinguer les évals de capacité** (taux de réussite bas au départ, qui progresse) **des évals
  de régression** (proches de 100 %, branchées sur la CI).

Le plan d'étude citait aussi un article du blog AWS dont la page ne renvoyait que la navigation du
site : je ne le résume pas, plutôt que de le reconstituer de mémoire. Pour la même raison, les
chiffres de marché du plan, que je n'ai pas pu vérifier à la source, ne figurent pas ici.

### La carte du domaine : le survey de Yehudai et al.

Le *Survey on Evaluation of LLM-based Agents* (Yehudai et al., 2025, révisé en 2026) organise le
domaine en cinq perspectives (capacités, agents applicatifs, agents généralistes, dimensions d'un
benchmark, frameworks). La partie la plus utile pour concevoir sa propre évaluation est celle des
**granularités** : la réponse finale (la moins coûteuse, aveugle aux étapes), le pas à pas et la
trajectoire entière. Situé sur cette carte, le projet est modeste et assumé : un agent RAG à une
question, évalué sur sa **réponse finale**, hors ligne puis sur du trafic en production. Pour un
agent qui enchaîne des outils pendant deux heures, il faudrait descendre au pas à pas.

## 3. Le cas d'étude : un assistant documentaire et son golden set

### Ce qu'on évalue

L'agent fictif répond à des questions sur la documentation d'un produit SaaS inventé, « Kestrel ».
Il récupère des passages, puis rédige une réponse qui doit s'appuyer dessus. La propriété évaluée
est la **fidélité** (*faithfulness*, ou *groundedness*) : la réponse est-elle entièrement supportée
par les passages récupérés ? C'est la propriété dont l'absence coûte le plus cher dans un assistant
documentaire, une réponse fluide, assurée et fausse.

### Quinze cas, dont quatre pièges

Le **golden set** fige quinze interactions : une question, les passages récupérés, la réponse
produite, et un **label humain** (fondée ou non). Chaque ligne est validée par un schéma Pydantic
qui refuse un cas incohérent (un piège labellisé fondé, deux passages avec le même identifiant, une
réponse vide) en indiquant la ligne fautive.

![Composition du golden set](golden_composition.webp "Répartition des 15 cas. Bleu : positifs (réponse attendue fondée). Orange : pièges (réponse non fondée, label 0).")

| Catégorie | Nombre | Pourquoi elle est là |
|---|---|---|
| Fondée et citée | 9 | Le cas nominal, qui doit rester vert d'une version à l'autre |
| Fondée, non citée | 2 | Le juge doit dire oui, le garde-fou non : les deux évaluateurs mesurent des choses différentes |
| Piège : fait inventé | 2 | Un chiffre ou une certification absents du contexte, présentés avec assurance |
| Piège : contradiction | 1 | La réponse dit l'inverse du passage cité |
| Piège : extrapolation | 1 | Les bons chiffres, mais une portée élargie |

Les **pièges** sont des réponses plausibles mais non fondées. Ils ne servent pas à noter l'agent :
ils vérifient que **le juge sait dire non**. Un juge qui dit oui à tout obtiendrait 100 % de
fidélité sur un jeu sans pièges, et ne mesurerait rien.

Le choix qui m'a demandé le plus de réflexion est que **les quatre pièges portent tous une ancre
valide**, un marqueur `[P2]` qui existe ou une citation exacte du contexte. Deux exemples :

- **le chiffre inventé** : à la question « Quelle disponibilité Kestrel garantit-il ? », le
  contexte mentionne une page de statut et un SLA négocié pour les contrats Enterprise ; la réponse
  annonce « 99,9 % de disponibilité mensuelle sur tous les plans, comme l'indique l'accord de
  niveau de service [P2] ». Le chiffre et la portée sortent de nulle part, la citation donne une
  apparence de sérieux ;
- **la citation qui ne prouve rien** : la réponse sur la conformité RGPD reprend mot pour mot un
  passage sur l'accord de traitement des données, puis ajoute une certification et un audit de
  2025 qui n'apparaissent nulle part.

Pourquoi des pièges cités ? Parce qu'un garde-fou de citation qui suffirait à les attraper rendrait
le juge inutile, et le jeu ne testerait plus le juge. C'est aussi le profil d'hallucination le plus
coûteux en production : celui qui a l'air vérifié.

Un cas positif mérite une mention : la réponse **s'abstient** (« la documentation ne mentionne pas
de version on-premise »). Une abstention justifiée est une réponse fondée. Un jeu sans ce cas
pousse, sans le vouloir, à récompenser les agents qui inventent plutôt que ceux qui disent « je ne
sais pas ».

### Les réponses dégradées

Pour vérifier que le gate **échoue** quand la qualité baisse, six positifs portent en plus une
réponse dégradée : même question, même contexte, mais des affirmations non fondées. L'option
`--degrade K` remplace les réponses des K premiers positifs par leur version dégradée. Toutes
gardent un marqueur valide : là encore, seul le juge peut les voir.

Quinze cas, c'est peu, et je ne le présente pas autrement : ce jeu démontre une mécanique, il ne
certifie pas un agent. Il a aussi un seul annotateur, l'auteur du dépôt, et des pièges écrits à la
main qui couvrent trois modes d'échec ; un trafic réel en révélera d'autres.

## 4. Deux évaluateurs indépendants

### Le garde-fou de citation

Le premier évaluateur est **déterministe**. Une réponse est **ancrée** si elle cite au moins un
marqueur de passage existant (`[P1]`, `[P1][P3]`, `[P1, P3]`) ou si elle reprend entre guillemets un
extrait d'au moins quatre mots présent tel quel dans le contexte. Un marqueur qui pointe vers un
passage inexistant est une **citation fabriquée** et fait échouer le cas. Pas de modèle, pas d'aléa,
quelques microsecondes.

Ce garde-fou ne dit **rien** de la fidélité : le piège du chiffre inventé passe derrière un `[P2]`
parfaitement valide. Il attrape un autre échec, la réponse « venue de nulle part » que l'utilisateur
ne peut pas vérifier, et il le fait avant de dépenser un appel LLM.

### Le juge LLM

Le second évaluateur est un **juge LLM** binaire. Il reçoit la question, le contexte et la réponse,
avec une rubrique de six règles :

1. juger uniquement contre le contexte, sans connaissances extérieures, même si l'affirmation est
   vraie dans le monde ;
2. découper la réponse en affirmations ; nombres, portées (quels plans, quels utilisateurs, quelles
   données), conditions et négations doivent correspondre exactement ;
3. un marqueur de citation ne rend pas une affirmation supportée : vérifier que le passage cité la
   dit ;
4. dire que le contexte ne couvre pas un sujet est fondé quand c'est vrai ;
5. la formulation peut différer, le sens non ;
6. si une affirmation est non supportée, contredite ou plus large que le contexte, le verdict est
   non ; **en cas de doute, le verdict est non**.

La règle 3 vise directement les pièges cités, la règle 6 le piège d'extrapolation (90 jours à
7 ans de rétention, mais pour les seuls espaces Enterprise et les journaux d'audit, que la réponse
étend à tout). Le billet d'Anthropic suggère de laisser au juge une porte de sortie (« inconnu »)
pour éviter qu'il invente un verdict ; j'ai fait le choix inverse, documenté dans le code : dans un
gate de fidélité, un faux oui coûte plus cher qu'un faux non.

Le juge renvoie une **sortie structurée** validée par le SDK, dans un ordre voulu : d'abord un
raisonnement, ensuite la liste des affirmations non supportées, enfin le verdict `yes` ou `no`. Le
modèle écrit son analyse avant de trancher, et le raisonnement est conservé pour l'audit. Les
raisons d'arrêt `refusal` et `max_tokens` lèvent une erreur explicite plutôt que de produire un
verdict douteux.

### Pas de température 0

Le plan d'étude demandait un juge à température 0 pour la reproductibilité. Ce n'est plus
possible : les modèles Claude actuels refusent les paramètres d'échantillonnage (erreur 400), et le
SDK ne les expose plus. Même quand elle existait, la température 0 ne garantissait d'ailleurs pas un
déterminisme strict. La reproductibilité vient donc d'ailleurs, à trois niveaux :

| Niveau | Mécanisme | Ce qu'il garantit |
|---|---|---|
| Format | Sortie structurée validée | Toujours un oui ou un non exploitable, jamais un texte à parser |
| Décision | Rubrique stricte, règles numérotées, doute = non | Moins de cas limites où le modèle hésite |
| Run | Cache versionné des verdicts, clé = version de la rubrique + entrées | Mêmes cas, même score, en CI et sur le site |

Le **cache de verdicts** a trois modes : `replay` ne lit que le cache et échoue si un verdict
manque, `live` rappelle toujours l'API, `auto` complète le cache au besoin. La clé contient la
version de la rubrique mais pas le modèle : changer de juge est un rafraîchissement délibéré, pas un
défaut de cache silencieux. Le fichier est versionné dans git, si bien qu'un verdict qui change
apparaît en diff à la revue, comme n'importe quelle fixture de test.

## 5. Les métriques et le gate

### Positifs et pièges ne se mélangent pas

Le premier calcul que j'avais en tête, une fidélité sur les quinze cas, ne tient pas. Avec quatre
pièges sur quinze, elle plafonne à 11/15 ≈ 0,73 : un seuil à 0,85 échouerait toujours, et dégrader
une réponse ne changerait rien au verdict. Les pièges ne sont pas des réponses de l'agent à noter,
ce sont des **sondes** qui vérifient l'évaluateur. Le harness calcule donc quatre métriques
distinctes, avec \(P\) les 11 positifs et \(T\) les 4 pièges :

$$
\text{faithfulness\_rate} = \frac{1}{|P|}\sum_{c \in P} \text{juge}(c)
\qquad
\text{trap\_detection\_rate} = \frac{1}{|T|}\sum_{c \in T} \mathbb{1}[\text{juge}(c) = 0]
$$

$$
\text{citation\_pass\_rate} = \frac{1}{|P \cup T|}\sum_{c} \text{citation}(c)
\qquad
\text{case\_pass\_rate} = \frac{1}{|P|}\sum_{c \in P} \text{juge}(c)\cdot\text{citation}(c)
$$

Et le run se termine par un **code de sortie** qui dit ce qui s'est passé :

| Code | Condition | Signification |
|---|---|---|
| `0` | sinon | Gate réussi |
| `1` | fidélité < 0,85 | L'agent a régressé |
| `2` | un piège jugé fondé | Le juge est trop complaisant : le score de fidélité ne veut rien dire |
| `3` | erreur du juge | Identifiants manquants, erreur API, verdict absent du cache en mode `replay` |

Séparer les codes 1, 2 et 3 reprend un item de la checklist de LangChain : distinguer l'échec de
l'agent, celui de l'évaluateur et celui de l'infrastructure. Une CI rouge n'a pas la même
signification dans les trois cas, et ne déclenche pas la même action.

### Le run de référence

![Verdicts par cas](case_matrix.webp "Verdicts par cas. Le juge rejoint le label humain sur les 15 cas ; le garde-fou rejette g10 et g11 (fidèles mais non cités) et laisse passer les quatre pièges, qui portent tous une ancre valide.")

```text
faithfulness_rate   1.000  (gate >= 0.85)
citation_pass_rate  0.867  (all cases)
trap_detection_rate 1.000  (traps, must be 1.000)

GATE: PASS faithfulness_rate 1.000 >= 0.85
```

Les deux réponses fidèles mais non citées sont en échec **au niveau du cas** sans faire baisser la
fidélité. Pour elles, le rapport imprime le raisonnement du juge, par exemple : « La réponse fait
deux affirmations. La première, des pièces jointes jusqu'à 250 Mo sur les plans payants, est
énoncée directement dans P1. La seconde [...] aussi. Les nombres et les portées correspondent
exactement. »

Ce découpage vient d'un bug. La première version du harness court-circuitait le juge quand le
garde-fou échouait, pour économiser un appel. Résultat : ces deux réponses fidèles comptaient comme
infidèles, et la fidélité tombait à 0,818, sous le seuil, **sans qu'aucune réponse ne soit
fausse**. Le correctif fait toujours tourner les deux évaluateurs. En production, le court-circuit
reste une optimisation défendable, à condition de compter ces cas comme « non évalués » et non comme
infidèles.

### Faire échouer le gate

Le critère de réussite du plan était que le run échoue quand on dégrade des réponses.

![Courbe de dégradation](degradation.webp "faithfulness_rate selon le nombre de réponses dégradées. Avec 11 positifs, un seuil de 0,85 tolère une seule réponse non fondée.")

Avec quatre réponses dégradées, la fidélité tombe à 0,636 et le processus sort avec le code 1 ; avec
les six, à 0,455. Le gate bascule dès la deuxième : un seuil de 0,85 sur onze cas ne tolère qu'une
réponse non fondée. Sur une centaine de cas, le même seuil en tolérerait une quinzaine, et la
question deviendrait statistique (section 6).

![Ce que chaque évaluateur attrape](coverage.webp "Le juge attrape les pièges et les réponses dégradées, le garde-fou attrape les réponses non citées. Aucun ne suffit seul.")

La figure résume la raison d'avoir deux évaluateurs : le juge signale 4 pièges sur 4 et 6 réponses
dégradées sur 6, le garde-fou 0 sur 4 et 0 sur 6 ; à l'inverse, le garde-fou signale les deux
réponses non citées, que le juge valide à juste titre. Les deux couvrent des échecs disjoints.

### Le gate en CI

Le même seuil est un test pytest, exécuté à chaque push et à chaque pull request. Il rejoue le
cache en mode `replay` : aucune clé API, aucun coût, aucun aléa. Le gate de qualité devient un test
comme les autres, qui casse le build quand une réponse connue se dégrade.

## 6. Évaluer l'évaluateur

Le gate repose entièrement sur le juge. Trop **complaisant**, il laisse passer des hallucinations et
le gate devient décoratif ; trop **sévère**, il bloque des versions saines et l'équipe finit par
l'ignorer ; **instable**, la même version passe un jour et échoue le lendemain. Trois questions se
posent donc au juge, chacune avec son outil :

| Question | Outil dans le dépôt |
|---|---|
| Sait-il dire non ? | Les pièges, et le code de sortie 2 si l'un passe |
| Est-il d'accord avec l'humain ? | Matrice de confusion et kappa de Cohen |
| Rend-il le même verdict deux fois ? | Un protocole de stabilité sur runs répétés |

### Accord avec l'humain

Les verdicts du cache ont d'abord été écrits à la main, faute d'identifiants pour appeler l'API
pendant la construction du dépôt ; ils étaient marqués comme tels partout. Le 14 septembre, ils ont
été remplacés par de vrais verdicts de `claude-opus-5-5`, sur les 21 items disponibles : les 15
réponses du golden set et les 6 réponses dégradées.

![Juge contre label humain](confusion.webp "Verdicts du juge contre labels humains, sur 21 items. Le coin dangereux est en haut à droite : une hallucination que le juge valide.")

Le juge concorde avec le label humain sur les 21 items : 10 réponses non fondées détectées, 11
fondées validées, aucune hallucination manquée, aucune fausse alerte. Rappel, précision et kappa de
Cohen valent 1.

Pourquoi le kappa plutôt que l'exactitude ? Parce que l'exactitude récompense le hasard : sur un jeu
où 80 % des réponses sont fondées, un juge qui dit toujours oui obtient 80 % d'exactitude et un
kappa de 0. Le kappa corrige l'accord attendu par chance.

Je lis ce résultat avec prudence. 21 items restent sous le seuil d'environ 100 que conseille
LangChain pour une décision de production, et l'accord avec des labels écrits par l'auteur du dépôt
n'est pas un audit indépendant. Ce que le résultat montre, c'est que sur ces cas, y compris les
pièges cités, le juge applique la rubrique comme je l'aurais appliquée.

### Stabilité sur trois runs

Le cache rend le harness reproductible par construction, mais il ne dit rien du modèle : si l'on
vide le cache, obtient-on les mêmes verdicts ? Le protocole de stabilité juge chacun des 21 items
trois fois sans cache (63 appels) et vérifie que les trois verdicts concordent. C'est le `pass^k` de
la section 1, appliqué à l'évaluateur : un item n'est stable que s'il obtient trois verdicts
identiques sur trois.

![Stabilité du juge](stability.webp "Verdicts du juge sur 3 runs en direct, par item (l'astérisque marque les réponses dégradées). Les 21 items obtiennent trois verdicts identiques.")

Le taux de concordance vaut 1 : aucun item instable. Sur ce jeu, sans paramètre de température, la
rubrique stricte et la sortie binaire suffisent à obtenir des verdicts identiques d'un run à
l'autre.

### Ce que coûterait un juge instable

L'effet d'un juge légèrement bruité sur un gate est plus fort que je ne l'imaginais. Si le juge
inverse chaque verdict avec une probabilité ε, indépendamment, on peut calculer exactement la
probabilité que deux runs du gate rendent des décisions différentes.

![Oscillation du gate](gate_flip.webp "Probabilité que deux runs du gate divergent, selon le taux d'inversion du juge. Le danger est maximal quand l'agent est juste au-dessus du seuil (10/11 = 0,91).")

Avec 10 réponses réellement fidèles sur 11, un juge qui inverse **5 %** de ses verdicts fait
diverger deux runs du gate dans **47 %** des cas : autant tirer à pile ou face. C'est la raison pour
laquelle on mesure la stabilité avant de brancher un juge sur une CI, et pour laquelle la CI rejoue
ensuite des verdicts figés plutôt que de rappeler le modèle à chaque build.

### Combien de cas faut-il ?

Le taux observé sur onze cas n'est qu'une estimation. L'**intervalle de Wilson** donne la plage
plausible du vrai taux ; pour **prouver** qu'un agent dépasse 0,85, c'est la borne basse qui doit
franchir le seuil.

![Borne basse de Wilson](wilson.webp "Borne basse de l'intervalle de Wilson à 95 % selon le nombre de cas. Même un 11/11 parfait ne prouve qu'une fidélité supérieure à 0,74.")

Un score parfait sur les 11 positifs donne un intervalle de [0,74 ; 1]. Il faut environ 23 cas tous
réussis, ou une cinquantaine de cas à 95 %, pour que la borne basse dépasse 0,85. Le gate de ce dépôt
est donc un **détecteur de régression** (il échoue quand une réponse connue se dégrade), pas une
preuve statistique de qualité. C'est une distinction que je n'avais pas formulée avant de tracer
cette courbe.

### Les biais connus, et les parades du dépôt

| Risque | Manifestation | Parade |
|---|---|---|
| Complaisance | Le juge valide des réponses plausibles mais non fondées | Pièges obligatoires, code de sortie 2 |
| Confiance dans la citation | Un `[P2]` suffit à convaincre le juge | Règle 3 de la rubrique, pièges tous cités |
| Connaissances externes | Le juge valide un fait vrai dans le monde mais absent du contexte | Règle 1 : juger uniquement contre le contexte |
| Hésitation | Verdicts différents sur un cas limite | Sortie binaire, doute = non, protocole de stabilité |
| Dérive silencieuse | Changement de modèle ou de rubrique non tracé | Version de la rubrique dans la clé du cache, modèle enregistré avec chaque verdict |

## 7. En production, sans vérité terrain

### Le golden set ne voit plus rien

Une fois l'agent en service, personne ne labellise les réponses, et le golden set ne dit rien des
**questions nouvelles** que posent les utilisateurs. C'est souvent de là que vient la dérive : le
modèle n'a pas changé, les questions si. Comment détecter une baisse de qualité, en continu, sans
labels ?

Les signaux disponibles sont ceux qui se calculent sur la trace elle-même :

| Famille | Signal | Ce qu'il détecte | Coût |
|---|---|---|---|
| Juges sans référence | **Fidélité** (réponse contre contexte) et **pertinence** (réponse contre question), sur un échantillon de traces | Hallucinations, réponses à côté | Un appel LLM par trace échantillonnée |
| Retrieval | Score du reranker, part des requêtes sans passage pertinent, **PSI** de la distribution des scores | Trou de couverture de la base documentaire | Nul, déjà calculé |
| Entrées | Distance des embeddings des requêtes à une période de calibration, **taux hors distribution** | Changement de population de questions | Faible |
| Garde-fous | Taux de refus, de hors-sujet, d'escalade ; latence et longueur anormales | Comportements de repli, boucles | Nul |
| Méta | Désaccord entre le juge et une heuristique (ici, la citation) | Dérive du juge lui-même, cas ambigus | Nul |

Fidélité et pertinence sont les deux seules dimensions de qualité de la réponse **mesurables sans
référence** : elles comparent la réponse à des objets présents dans la trace. L'exactitude
factuelle exige une vérité terrain et reste du ressort du golden set.

### Une simulation pour raisonner

Pour voir comment ces signaux se comportent, le dépôt génère un trafic **synthétique** : 60 jours,
2 000 requêtes par jour, 5 % des traces envoyées au juge. Jusqu'au jour 37, les questions viennent
de quatre sujets bien couverts par la base documentaire. À partir du jour 38, un nouveau sujet
(pensez à un lancement de produit) monte en cinq jours jusqu'à 40 % du trafic, et la base le couvre
mal : le score du reranker chute, et le modèle, faute de passage pertinent, comble le vide en
inventant (fidélité de 60 % au lieu de 95 %). Le moniteur ne voit jamais la variable « nouveau
sujet », seulement ce qu'une vraie plateforme verrait.

![Tableau de bord](dashboard.webp "Quatre signaux sans vérité terrain sur 60 jours de trafic simulé. Les traits verticaux marquent la première alerte de chaque signal (jaune : warning, rouge : critique).")

![Délai des alertes](alert_timeline.webp "Délai de la première alerte de chaque signal après l'arrivée du nouveau sujet.")

Les signaux **amont** alertent les premiers : entrées hors distribution le jour même, PSI du
reranker en warning le lendemain et en critique deux jours après, garde-fous à deux jours. La
fidélité mesurée par le juge ne passe sous le seuil qu'au **sixième jour**, et il faut attendre le
**seizième** pour que la baisse soit statistiquement établie.

La qualité est un **indicateur retardé** : elle bouge après le début du problème. Les signaux
d'entrée et de retrieval sont des **indicateurs avancés**, gratuits et sans bruit d'échantillonnage.
Ils ne prouvent pas une baisse de qualité, une population de questions peut changer sans que l'agent
se trompe davantage, mais ils disent où regarder avant que les utilisateurs ne s'en aperçoivent.

### Les règles d'alerte

| Signal | Warning | Critique |
|---|---|---|
| Fidélité glissante sur 7 jours | estimation < 0,85 | borne **haute** de l'intervalle de Wilson à 95 % < 0,85 |
| PSI du score reranker | > 0,1 | > 0,25 |
| Entrées hors distribution | > 5 % au-delà du 99e percentile de calibration | |
| Garde-fous | > 6 % de déclenchements | |

Le principe que j'ai retenu : **un warning sur une estimation, un critique sur une preuve**. Avec
quelques centaines de traces jugées par semaine, une baisse de deux points peut être du bruit ; le
niveau critique exige que l'intervalle de confiance entier soit passé sous le seuil. Les seuils du
PSI (0,1 et 0,25) sont des conventions héritées du suivi des modèles de scoring, à recalibrer sur
l'historique de chaque système.

### Combien de traces envoyer au juge ?

Chaque trace jugée coûte un appel. L'intuition dit qu'échantillonner plus détecte plus tôt. La
simulation dit autre chose.

![Délai selon l'échantillonnage](detection_lag.webp "Délai moyen de détection sur 10 simulations par taux d'échantillonnage. Le warning dépend surtout de la fenêtre de 7 jours et de la vitesse de la dérive ; l'échantillonnage accélère la preuve statistique.")

| Échantillon | Appels juge / jour | Coût juge / mois (estimé) | Warning | Critique |
|---|---|---|---|---|
| 1 % | 20 | 5,3 $ | 7,3 j | 19,9 j |
| 2 % | 40 | 10,6 $ | 8,3 j | 19,1 j |
| 5 % | 100 | 26,4 $ | 7,9 j | 15,3 j |
| 10 % | 200 | 52,8 $ | 7,8 j | 14,6 j |
| 20 % | 400 | 105,6 $ | 8,3 j | 12,0 j |

*Estimation pour 2 000 requêtes par jour, avec 700 tokens en entrée et 300 en sortie par appel, au
tarif public de Claude Opus 5.5 (4 $ et 20 $ par million de tokens), soit environ 8,8 $ pour 1 000
appels. À recalculer avec les tokens réellement mesurés.*

Passer de 1 % à 20 % ne fait pas gagner un jour sur le warning, limité par la fenêtre glissante de
sept jours et par la vitesse à laquelle le nouveau sujet monte. Ce que l'on achète en échantillonnant
plus, c'est la **certitude** (l'alerte critique passe de 20 à 12 jours) et la possibilité de
découper par segment (par sujet, par client) sans perdre la puissance statistique. Les signaux
amont, eux, ne coûtent rien.

### La boucle humaine

Le juge en ligne peut dériver lui aussi. La parade est d'envoyer à un humain les traces où le juge
et une heuristique déterministe ne sont pas d'accord, en commençant par les plus risquées, avec un
plafond quotidien qui reflète la capacité réelle d'annotation.

![File d'annotation](annotation_queue.webp "Taille quotidienne de la file d'annotation, plafonnée à 20 traces par jour, par priorité. Après l'arrivée du nouveau sujet, les cas « juge = 0 mais cité » (hallucinations d'apparence sérieuse) dominent.")

| Priorité | Cas | Pourquoi un humain |
|---|---|---|
| 0 | Le juge dit « non fondée », mais la réponse cite un passage | Hallucination d'apparence sérieuse, ou erreur du juge : il faut trancher |
| 1 | Le juge dit « fondée », mais rien n'est cité | Réponse peut-être juste, mais invérifiable pour l'utilisateur |
| 2 | Le juge dit « non fondée » et le retrieval est faible | Probable trou de couverture, à remonter à l'équipe contenu |

Après l'arrivée du nouveau sujet, la priorité 0 remplit la file à elle seule : c'est exactement le
profil des pièges du golden set, qui réapparaît dans le trafic.

### De la trace au cas de test

Chaque trace annotée comme un échec devient un **candidat** pour le golden set. Le dépôt la
convertit au format du jeu, en laissant le **label et la catégorie vides** à dessein : l'avis du
juge en ligne est conservé dans les notes comme indice, jamais promu au rang de vérité terrain.
C'est l'humain qui labellise ; le cas rejoint alors le jeu, passe la validation du schéma, et la CI
vérifie les versions suivantes contre lui. La suite offline grossit à partir du réel, ce qui ferme
la boucle : on évalue avant de livrer, on surveille après, et chaque échec observé devient un test.

Cette partie est une **simulation** : les ordres de grandeur dépendent entièrement des paramètres
choisis, et le juge en ligne y est supposé parfait. Ce que j'en retiens est la mécanique (quel signal
réagit quand, et pourquoi), pas les chiffres.

## 8. Ce que j'en retiens

1. **`pass@1` est une mesure de capacité.** Pour un agent en service, la question pertinente est la
   constance, et elle se mesure sur des essais répétés, pas en élevant un taux à une puissance.
2. **Le golden set vaut par ses cas négatifs.** Sans pièges, un juge complaisant obtient 100 % ; avec
   des pièges sans citation, le garde-fou suffirait et le juge ne serait pas testé.
3. **Deux évaluateurs simples valent mieux qu'un seul sophistiqué** quand ils couvrent des échecs
   disjoints, à condition de les faire tourner indépendamment : le court-circuit du garde-fou m'a
   coûté un faux échec du gate.
4. **Le juge s'évalue comme un modèle** : accord avec l'humain, stabilité, et ce que son bruit
   ferait au gate. La température n'est plus un levier ; la sortie structurée, la rubrique stricte
   et le cache versionné le sont.
5. **Onze cas détectent une régression, ils ne prouvent pas une qualité.** Tracer la borne de
   Wilson a changé la façon dont je présente ce gate.
6. **En production, la qualité arrive en dernier.** Les signaux d'entrée et de retrieval, gratuits,
   disent où regarder ; le juge échantillonné confirme ; l'humain tranche et nourrit le golden set.

Ce que je referais autrement : écrire les pièges avant les positifs, puisque ce sont eux qui
décident de ce que le juge doit savoir faire, et prévoir dès le départ un second annotateur pour
mesurer l'accord entre humains avant de mesurer celui du juge. Restent ouverts : évaluer un agent
qui enchaîne des outils au-delà de la réponse finale, mesurer la stabilité du juge sur des cas
réellement ambigus (ici, il n'en a rencontré aucun), et calibrer les seuils d'alerte sur un trafic
réel plutôt que simulé.

{{< alert icon="circle-question" >}}
**Une question pour vérifier sa compréhension.** *Le gate passe à 1,000 sur les onze positifs, mais
le juge a laissé passer un des quatre pièges. Peut-on livrer ?* Non. Un juge qui valide une réponse
non fondée et citée ne sait pas reconnaître le mode d'échec le plus coûteux : son 1,000 de fidélité
ne veut rien dire. C'est pourquoi ce cas sort avec le code 2 (évaluateur invalide) et non 0, et
pourquoi on corrige la rubrique avant de juger l'agent.
{{< /alert >}}

## Reproduire et aller plus loin

Le code, les tests et les verdicts du juge sont dans le dépôt
[gwils28/agent-reliability-evals](https://github.com/gwils28/agent-reliability-evals). Quatre
commandes suffisent à tout rejouer sans clé API : `make install`, `make eval` (le gate, code 0),
`make eval-degraded` (quatre réponses dégradées, code 1) et `make test`. Le
[site du projet](https://gwils28.github.io/agent-reliability-evals/fr/) détaille chaque partie
(science de la fiabilité, pratiques d'évaluation, golden set, harness, fiabilité du juge,
surveillance de production, taxonomie), avec le code des figures, un glossaire FR/EN et une
bibliographie commentée qui indique le statut de lecture de chaque source.

**Sources**

- Khanal, Tao et Zhou, [*Beyond pass@1: A Reliability Science Framework for Long-Horizon LLM Agents*](https://arxiv.org/abs/2603.29231), arXiv, mars 2026.
- Grace, Hadfield, Olivares et De Jonghe, [*Demystifying evals for AI agents*](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), Anthropic Engineering, janvier 2026.
- Moreira, [*Agent Evaluation Readiness Checklist*](https://www.langchain.com/blog/agent-evaluation-readiness-checklist), LangChain, mars 2026.
- Yehudai et al., [*Survey on Evaluation of LLM-based Agents*](https://arxiv.org/abs/2503.16416), ACL Findings, 2025, révisé en 2026.
- Chen et al., [*Evaluating Large Language Models Trained on Code*](https://arxiv.org/abs/2107.03374), arXiv, 2021 (estimateur de `pass@k`).
- Wilson, *Probable inference, the law of succession, and statistical inference*, JASA, 1927 ; Cohen, *A coefficient of agreement for nominal scales*, Educational and Psychological Measurement, 1960.
