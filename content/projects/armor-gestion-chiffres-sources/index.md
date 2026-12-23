---
title: "RAG financier : un assistant qui cite la source de chaque chiffre, ou refuse de répondre"
date: 2026-12-23
draft: false
nature: "labo"
description: "Appliquer la veille sur le Contextual Retrieval à un client fictif de la gestion d'actifs : un garde-fou sans LLM qui ramène à zéro les chiffres non sourcés, deux générateurs comparés sur les mêmes questions, puis la chaîne complète sur 20 rapports annuels, 5 486 pages."
summary: "Un client fictif exige « zéro chiffre non sourcé ». Un garde-fou déterministe tient la promesse, sur 100 questions puis sur 20 rapports annuels complets. Il garantit la provenance, pas l'exactitude : une réponse sur cinq reste fausse, et bien sourcée."
tags: ["RAG", "LLM", "garde-fou", "évaluation", "FinQA", "Claude", "Docling", "pgvector", "OpenSearch", "FastAPI", "python", "finance"]
featureImage: "cover.png"
showTableOfContents: true
---

{{< lead >}}
Dans une réponse à un analyste financier, un chiffre inventé est pire qu'une absence de réponse. Peut-on
garantir que chaque nombre vient d'un document, et que vaut cette garantie une fois obtenue ?
{{< /lead >}}

{{< fiche-projet
    statut="Terminé · étude sur 100 questions, puis application locale"
    periode="31 juillet – 10 août 2026"
    stack="Python, Claude Sonnet 5.5, Qwen 2.5 7B, Docling, PostgreSQL + pgvector, OpenSearch, LangGraph, FastAPI, Docker, GitHub Actions"
    code="https://github.com/gwils28/contextual-retrieval/tree/main/deliverable-2-armor-gestion" >}}

{{< stats >}}
{{< stat value="0" label="chiffre non sourcé servi" >}}avec garde-fou ; sans lui, 47 questions sur 100 avec le petit modèle local, 2 avec Sonnet{{< /stat >}}
{{< stat value="37 → 75" label="réponses justes sur 100" >}}en changeant seulement de générateur, derrière le même garde-fou{{< /stat >}}
{{< stat value="1 sur 5" label="fausse, mais sourcée" >}}la limite du garde-fou : il vérifie la provenance, pas le raisonnement{{< /stat >}}
{{< /stats >}}

{{< note-ia >}}

Cette fiche applique à un cas client l'article
[Contextual Retrieval : du RAG naïf aux chunks contextualisés]({{< relref "/posts/contextual-retrieval" >}}).
L'article mesurait la recherche documentaire couche par couche, et montrait qu'une fois la recherche
réparée, le problème passe à la génération. Je reprends ici là où il s'arrête.

## L'objectif

**Armor Gestion** est un gestionnaire d'actifs régional inventé. Ses analystes passent environ 30 % de
leur temps à chercher dans des rapports annuels, et un premier pilote RAG leur a servi des chiffres
inventés. La demande tient en une phrase : **zéro chiffre non sourcé**, chaque nombre doit citer la
cellule de tableau ou la phrase dont il vient.

Le client est fictif, les documents sont réels : des rapports annuels américains, et les questions de
calcul du jeu **FinQA**. Je voulais apprendre trois choses :

- transformer une exigence de confiance en **règle vérifiable par du code** ;
- mesurer **ce que cette règle coûte**, en réponses perdues, en temps et en argent ;
- savoir si les choix faits sur de courtes pages **tiennent sur des rapports entiers**.

## Provenance n'est pas exactitude

Le modèle ne calcule jamais lui-même. Il écrit un petit calcul, où chaque nombre indique le passage
(*chunk*) dont il est tiré, et du code l'exécute. Vérifier la provenance devient alors mécanique : le
nombre est-il écrit dans le passage cité ?

Trois réponses réelles montrent ce que cette question attrape, et ce qu'elle laisse passer.

![Trois réponses réelles face au garde-fou](cases.webp "Les deux premières réponses viennent du modèle local, la troisième de Claude Sonnet 5.5. Les nombres sont écrits comme dans les documents, avec un point décimal.")

- **À gauche**, le calcul est juste mais l'adresse est fausse. Il suffit de corriger l'adresse.
- **Au centre**, le modèle a multiplié par 100 pour obtenir un pourcentage. Ce 100 n'est écrit nulle
  part : la réponse est refusée, alors qu'elle était juste. C'est le prix d'une règle stricte.
- **À droite**, tout est sourcé et tout est faux : le modèle a lu le solde du *début* de 2015 au lieu de
  celui de la *fin*. Le garde-fou n'a aucun moyen de le voir.

## La démarche

{{< steps >}}
{{< step number="1" title="Un protocole figé" >}}
Questions, métriques, tests statistiques et objectifs sont écrits avant toute exécution. Les réglages se
font sur 100 questions de développement ; les questions d'évaluation ne servent qu'une fois.
{{< /step >}}
{{< step number="2" title="Un garde-fou, deux générateurs" >}}
Un modèle ouvert de 7 milliards de paramètres sur ma machine, et Claude Sonnet 5.5 par API. Mêmes
questions, mêmes passages, même prompt : seul le générateur change.
{{< /step >}}
{{< step number="3" title="Un dossier de conception" >}}
Architecture cible, objectifs de service, coûts, protection des données, plan d'un mois et risques,
rédigés à partir des mesures.
{{< /step >}}
{{< step number="4" title="La chaîne complète" >}}
Vingt rapports annuels entiers, de la page PDF à l'API, avec une nouvelle évaluation sur 145 questions.
{{< /step >}}
{{< /steps >}}

### Le garde-fou, étape par étape

![Le garde-fou en trois étapes](gate.webp "Sur 100 questions, le modèle local cite mal près d'une fois sur deux ; déplacer la citation suffit le plus souvent. Sonnet se trompe rarement d'adresse.")

La deuxième étape est la plus utile. Quand un nombre n'est pas dans le passage cité mais figure dans un
autre passage fourni au modèle, du code déplace la citation. Aucun nombre ne change, aucun modèle n'est
appelé. La demande initiale prévoyait aussi une quatrième étape : redemander une réponse au modèle en lui
signalant ses erreurs.

## Les résultats sur 100 questions

### Le coût du garde-fou dépend du générateur

![Sort des 100 questions selon le garde-fou](variants.webp "« Calcul invalide » : le modèle a répondu, mais son calcul ne s'exécute pas. Une réponse refusée part vers un analyste.")

Dès qu'un garde-fou est en place, plus aucun chiffre non sourcé n'est servi. Reste ce qu'il coûte :

- avec le **modèle local**, refuser sans réparer fait tomber les réponses justes de 40 à 16. La
  re-citation en ramène 37 ;
- avec **Sonnet**, le garde-fou ne coûte aucune réponse juste ;
- **régénérer n'a rien apporté**. Pendant la mise au point, une consigne plus insistante a même fait
  servir neuf réponses de plus, toutes les neuf fausses. J'ai retiré cette étape.

### Le générateur compte plus que le reste

![Comparaison des deux générateurs](generators.webp "Le même garde-fou, avec re-citation, est placé derrière les deux modèles.")

C'est la seule différence que les tests statistiques confirment dans cette étude. L'article situait le
goulot d'étranglement dans la génération ; voici sa taille : 38 points.

J'ai aussi reposé la question de l'**agent**, qui cherche lui-même au lieu de lire une fois ce qu'on lui
donne. Avec un modèle plus fort, il ne montre toujours pas de gain (74 réponses justes contre 75) et coûte
1,9 fois plus. Il s'arrête presque aussitôt, jugeant les passages de départ suffisants.

### Quand la référence se trompe

Sonnet donne 19 réponses comptées fausses. En les relisant pour cette fiche, j'en ai trouvé au moins cinq
où c'est la **réponse de référence** qui pose problème. À la question du taux de variation des redevances
entre 8,4 et 9,3 millions, par exemple, le modèle répond 10,7 %, FinQA affiche aussi 10,7 %, mais le calcul
de référence qui sert à noter donne 9,3. Je n'ai pas corrigé les scores : les règles étaient figées. Ils
sont donc probablement un peu sévères.

## Passer à de vrais rapports

Ces 100 questions portaient sur des pages déjà extraites et bien découpées. Un client, lui, envoie des PDF
entiers, de 270 pages en moyenne ici. J'ai donc construit la chaîne complète.

![Architecture de la chaîne complète](architecture.webp "En haut, le travail fait une fois par rapport. En bas, le trajet d'une question, jusqu'à la réponse accompagnée de ses cellules ou de ses phrases sources.")

Chaque chunk reçoit un en-tête simple (entreprise, année, section) tiré des métadonnées, car seuls 12 %
des chunks contiennent le nom de leur entreprise. J'ai renoncé à faire rédiger une notice par un LLM pour
chaque chunk, comme dans l'article : il restait environ 11,5 heures de calcul. Sur un essai partiel, l'en-tête apportait
déjà l'essentiel du gain.

### La recherche devient plus difficile

![Recherche des preuves selon le découpage](chunking.webp "Avec le meilleur découpage, 18 % des questions n'ont toujours pas toutes leurs preuves parmi les 20 premiers chunks.")

Le client demandait un découpage qui respecte les tableaux. Il fait moins bien que le découpage naïf,
comme dans l'article. Une explication plausible, vue sur quelques exemples et non testée : en isolant un
tableau, on le sépare de la phrase qui l'introduit, dont les questions reprennent souvent les mots.

### Ce que deviennent les réponses

![Sort des 145 questions](outcomes.webp "Quand il manque une preuve, le système refuse une fois sur deux. Quand il a tout, il se trompe encore dans près d'un cas sur cinq.")

| Objectif fixé avant les résultats | Mesure | Atteint |
|---|---|---|
| Aucun chiffre non sourcé servi | 0 | oui |
| Toutes les preuves dans les 10 premiers chunks, pour 80 % des questions | 76 % | **non** |
| 95 % des réponses en moins de 10 secondes | 3,5 s par l'API, sur les questions de développement | oui |
| 40 % de temps de recherche en moins | non mesuré | à tester avec des analystes |

Le système répond juste à **66 %** des questions, pour environ 19 $ les 1 000. L'agent en fait 63 %, à 40 $ :
là encore, aucun gain montré. Parmi les nombres servis qui viennent d'un tableau, 98 % sont reliés à leur
cellule exacte.

## Ce qui a coincé

- **Une virgule a suffi à refuser de bonnes réponses.** Un nombre recopié « 1,120 » était coupé à la
  virgule, donc introuvable dans sa source. Le garde-fou était juste, sa lecture des nombres ne l'était
  pas.
- **Relier les questions aux rapports.** FinQA fournit des extraits, pas des positions dans un PDF. Une
  vérification à la main a montré une ligne associée à un tableau sans rapport ; après correction, 90 %
  des 1 090 questions ont pu être entièrement rattachées.
- **L'agent ne lisait pas les tableaux entiers.** Son outil ne renvoyait qu'un chunk. Le défaut a été
  corrigé pendant la mise au point, avant l'évaluation.
- **L'objectif de recherche est manqué.** 76 % au lieu de 80 % : je l'avais fixé avant de voir les
  résultats, je le rapporte tel quel.

## Ce que j'en retiens

- **Une promesse de confiance gagne à devenir une règle simple.** « Zéro chiffre non sourcé » se vérifie
  sans aucun modèle, et tient sur les deux jeux de questions.
- **Cette règle ne remplace pas la relecture.** Les réponses doivent être présentées comme des brouillons
  sourcés, avec la cellule citée à côté de chaque nombre.
- **Réparer la citation vaut mieux que redemander la réponse.** La réparation est gratuite et ne crée
  aucun nouveau nombre.
- **Une demande de client se teste aussi.** Le découpage par tableau, l'agent et la régénération étaient
  au cahier des charges ; aucun n'a montré de gain ici.
- **Lire les erreurs une par une** m'en a appris plus que le score, y compris sur les défauts du jeu de
  test.

**Les limites.** Les échantillons sont petits (100 et 145 questions, soit environ ±8 à 9 points) et
les questions de FinQA portent sur une seule page, ce qui avantage le pipeline fixe. Un seul modèle par API
a été testé. Enfin, envoyer des documents à une API extérieure demande un examen de conformité, que le
dossier liste sans le trancher.

La suite logique serait d'ajouter à chaque tableau la phrase qui l'introduit, et de faire essayer l'outil
par de vrais analystes : le temps gagné est la seule promesse du cahier des charges que je n'ai pas pu
mesurer.

## Reproduire

```bash
git clone https://github.com/gwils28/contextual-retrieval && cd contextual-retrieval
uv sync --all-packages --all-extras
make l2             # étude sur 100 questions, depuis les réponses enregistrées
make armor-report   # tableaux des rapports complets, sans appel à l'API
make armor-gate     # contrôle de la recherche, exécuté aussi par la CI
```

Relancer la chaîne depuis les PDF demande Docker, une carte graphique NVIDIA et une clé d'API. Le
[dossier de conception](https://github.com/gwils28/contextual-retrieval/tree/main/deliverable-2-armor-gestion)
contient l'étude sur 100 questions et la décision sur le garde-fou ;
l'[application](https://github.com/gwils28/contextual-retrieval/tree/main/armor-gestion) et son évaluation
sur les rapports complets sont dans un dossier voisin.
