---
title: "Contextual Retrieval : du RAG naïf aux chunks contextualisés"
date: 2026-10-16
draft: false
description: "Deux semaines de veille active sur la recherche documentaire pour LLM : BM25, recherche hybride, reranker et chunks contextualisés mesurés un par un sur 1 147 questions financières, puis un pipeline fixe comparé à un agent qui pilote sa propre recherche. Ce que rapporte chaque couche, ce qu'elle coûte, et où se déplace le problème."
summary: "Sur des rapports financiers, une recherche vectorielle seule réunit toutes les preuves pour 67 % des questions ; avec trois couches de plus, 94 %. Ce que j'ai observé en mesurant chaque couche, puis en laissant un agent chercher à la place du pipeline."
categories: ["Veille"]
featureImage: "cover.png"
tags: ["RAG", "recherche d'information", "Contextual Retrieval", "BM25", "reranking", "RAG agentique", "évaluation", "FinQA", "LLM", "python"]
showTableOfContents: true
---

{{< katex >}}

{{< lead >}}
Un assistant documentaire peut se tromper parce que son modèle raisonne mal, ou parce qu'on ne lui a
jamais donné la bonne page. Vues de l'extérieur, les deux pannes se ressemblent. Que gagne-t-on à
réparer la recherche, couche par couche, et que reste-t-il à réparer ensuite ?
{{< /lead >}}

{{< note-ia >}}

Cet article restitue **deux semaines de veille active** (du 15 au 29 juillet 2026, 31 commits) sur la
**recherche d'information pour le RAG** (*Retrieval-Augmented Generation* : on cherche des passages,
on les colle dans le prompt, le modèle répond). Je suis à l'aise avec la statistique et le machine
learning, mais je partais presque débutant en recherche d'information. J'en avais acquis les notions en
étudiant *AI Engineering* de Chip Huyen, dont j'ai mis les
[travaux pratiques en ligne](https://github.com/gwils28/AI_Engineering__ByTheBook) : BM25, recherche
hybride, reranking, essayés sur un petit corpus de dix documents. Il me restait à les éprouver sur de
vrais rapports, avec un protocole de mesure. J'ai procédé en quatre temps :
lire les sources et réécrire les briques de base, monter un banc d'essai sur des rapports financiers,
brancher un générateur et un agent, puis confronter le tout à une revue de littérature. Le code, les
protocoles et les résultats sont dans le dépôt
[contextual-retrieval](https://github.com/gwils28/contextual-retrieval). Les figures sont tracées à
partir de ses fichiers de résultats et de ses notebooks, que j'ai réexécutés pour cet article.

{{< alert icon="lightbulb" >}}
**En bref.** 380 pages de rapports annuels, 1 147 questions pour la recherche, 100 pour la
génération, un modèle ouvert de 7 milliards de paramètres :

1. **Chaque couche de recherche apporte un gain mesurable.** La part des questions dont toutes les
   preuves sont retrouvées passe de 0,674 (recherche dense) à 0,726 (hybride), 0,840 (reranker) puis
   **0,944** (chunks contextualisés).
2. **Les chunks contextualisés rapportent presque autant que le reranker**, et l'essentiel de leur
   coût se paie une fois, à l'indexation.
3. **Mon intuition sur les tableaux était fausse.** Un chunk par ligne, avec ses en-têtes, fait
   nettement moins bien qu'un découpage aveugle.
4. **Une fois la recherche réparée, le problème est ailleurs.** Le pipeline fixe a toutes les preuves
   pour 94 questions sur 100 et en rate 67.
5. **L'agent n'a pas montré de gain** : 0,18 d'exactitude contre 0,28, pour 7,6 fois le coût. L'écart
   n'est pas significatif sur 100 questions.
6. **Ses traces disent pourquoi** : 97 % de ses lectures de chunks portent sur des passages qu'il
   avait déjà sous les yeux.
{{< /alert >}}

## 1. Le problème : deux pannes qui se ressemblent

### La recherche ou la génération

Un RAG dit « naïf » tient en quatre étapes : **découper** les documents en morceaux (*chunks*),
**encoder** chaque morceau en vecteur, **récupérer** les *k* plus proches de la question, **générer**
la réponse. Une mauvaise réponse a alors deux origines possibles, qui appellent des remèdes opposés.

| Panne | Ce qui s'est passé | Où est le remède |
|---|---|---|
| **De recherche** | Le passage utile n'était pas dans les *k* premiers | Découpage, représentation, classement |
| **De génération** | Le passage était là, mais le modèle l'a mal lu | Modèle, prompt, format de sortie |

Si l'on ne regarde que la réponse finale, on ne peut pas les distinguer, et l'on risque de retoucher
le prompt alors que le bon passage n'a jamais atteint le modèle. Tout le projet suit donc une même
règle : **la recherche est jugée sur les passages retrouvés, la génération sur la réponse**, et les
deux ne sont croisées qu'à la fin.

### Un tableau coupé en deux

Un exemple tiré du jeu de test servira de fil rouge. La question porte sur Republic Services, une
entreprise américaine de gestion des déchets : *de quel pourcentage la provision pour créances
douteuses a-t-elle baissé en 2018 ?* Le calcul est simple, (34,3 − 38,9) / 38,9, soit environ −11,8 %.
Encore faut-il retrouver les deux nombres.

![Un tableau découpé de deux façons](cut_table.webp "Le même tableau, découpé par fenêtres de 200 tokens ou ligne par ligne. À gauche, la coupure tombe au milieu de la première ligne : le libellé reste dans un chunk, les valeurs passent dans l'autre, et les années sont perdues.")

Le découpage naïf coupe tous les 200 tokens, sans regarder ce qu'il coupe. Le chunk 335 contient les
bons chiffres, mais plus rien ne dit de quelle année ils datent, ni de quelle entreprise. Le cas n'est
pas isolé : sur l'ensemble du jeu, **9,9 %** des faits utiles sont coupés entre deux chunks, et
**27 %** des lignes de tableau utiles sont séparées de leur ligne d'en-tête.

## 2. Les briques de base

### La recherche dense compare des sens

Un **modèle d'embedding** transforme un texte en vecteur, de sorte que des textes de sens proche
tombent près l'un de l'autre. On classe les chunks par **similarité cosinus** avec la question :

$$
\cos(q, d) = \frac{q \cdot d}{\lVert q \rVert\,\lVert d \rVert}
$$

Question et document sont encodés séparément, ce qui permet de calculer les vecteurs des documents une
fois pour toutes. C'est aussi la limite de la méthode : toute la nuance d'un passage doit tenir dans un
seul vecteur.

### BM25 compte des mots

**BM25** classe les documents selon les mots qu'ils partagent *littéralement* avec la question :

$$
\text{BM25}(q,d)=\sum_{t\in q}\text{IDF}(t)\cdot\frac{tf(t,d)\,(k_1+1)}{tf(t,d)+k_1\left(1-b+b\,\dfrac{|d|}{\text{avgdl}}\right)}
$$

La formule se lit en trois idées : un mot rare pèse plus qu'un mot courant (\(\text{IDF}\)), répéter un
mot rapporte de moins en moins (\(k_1\)), et un document long est pénalisé parce qu'il contient plus de
mots par hasard (\(b\)).

![Anatomie de BM25](bm25_anatomy.webp "À gauche, le calcul du notebook, terme par terme : le mot 4417 n'apparaît que dans un document et porte l'essentiel du score. Au centre et à droite, l'effet des deux réglages de la formule, à IDF égal.")

J'ai réécrit BM25 de zéro, avec la bibliothèque `rank-bm25` comme référence pour les tests. J'y ai
appris un détail absent des manuels que j'avais lus : quand un mot figure dans plus de la moitié des
documents, son IDF devient négatif, et la bibliothèque le remplace par un plancher. Mes premiers tests
échouaient pour cette raison.

### Ce que chacun rate

Le premier notebook compare les deux moteurs sur un corpus jouet de douze phrases financières.

![Scores des deux moteurs sur un corpus jouet](toy_heatmap.webp "Douze phrases, cinq requêtes en anglais. La recherche dense donne un score à tout, avec des écarts faibles. BM25 donne zéro à presque tout, avec des écarts nets quand un mot rare correspond.")

Trois colonnes résument l'essentiel :

- **« share buyback »** : la phrase cible dit *repurchased shares*. Aucun mot commun, BM25 donne zéro
  partout ; la recherche dense la trouve par le sens ;
- **« KX-4417 »** : les deux moteurs ont raison, mais la recherche dense sépare KX-4417 de KX-4471 de
  0,04 seulement, là où BM25 les sépare d'un facteur 2,4 ;
- **« CECL »** : les deux échouent. Le texte parle de *current expected credit loss* sans jamais écrire
  le sigle. Aucune combinaison des deux moteurs ne peut rattraper ce cas.

Je m'attendais à voir la recherche dense se tromper sur les identifiants proches, et ce n'est pas
arrivé. Sur douze phrases, une marge mince suffit. La faiblesse supposée restait à démontrer sur un
vrai corpus (section 6).

### Fusionner deux classements

La **recherche hybride** lance les deux moteurs et fusionne leurs listes. Leurs scores ne sont pas
comparables (un cosinus est borné, un score BM25 ne l'est pas). La **Reciprocal Rank Fusion** (RRF)
contourne la difficulté en ne gardant que les rangs :

$$
\text{RRF}(d)=\sum_{\text{listes }L} \frac{1}{k+\text{rang}_L(d)}\qquad(k=60\text{ par convention})
$$

![Reciprocal Rank Fusion](rrf.webp "Un document présent dans les deux listes cumule deux contributions et passe devant. Avec k = 60, le premier rang ne vaut que 1,15 fois le dixième : c'est la présence dans les deux listes qui compte.")

Un piège rencontré au passage : quand BM25 donne zéro à tous les documents, son « classement » n'est
que l'ordre du corpus. Il ne faut transmettre à la fusion que les documents de score positif.

### Relire avec un cross-encodeur

Le **reranker** est un modèle qui lit la question et un passage *ensemble*. Il peut vérifier que
« 2018 » dans la question correspond bien à la colonne 2018 du tableau, ce qu'une comparaison de deux
vecteurs ne garantit pas.

![Bi-encodeur et cross-encodeur](two_encoders.webp "Le bi-encodeur résume chaque texte avant de les comparer. Le cross-encodeur met en relation chaque mot de la question avec chaque mot du chunk, au prix d'une lecture par candidat et par requête.")

Comme rien ne peut être précalculé, on ne lui confie qu'une présélection. D'où l'organisation en deux
étages, qui est celle du banc d'essai :

![Le pipeline de recherche](funnel.webp "Le premier étage vise le rappel, le second la précision.")

## 3. Ce que disent les sources

### Contextual Retrieval, d'Anthropic

L'idée publiée par Anthropic en 2024 agit plus tôt, sur ce qu'on indexe. Avant l'indexation, un LLM
reçoit le document entier et un chunk, et rédige **une courte notice qui situe ce chunk dans son
document**. On colle la notice devant le chunk, puis on construit les deux index, dense et BM25, sur le
texte enrichi. Voici ce que cela donne sur le chunk 335, avec la notice réellement produite :

![Le chunk avant et après contextualisation](context_card.webp "La notice restitue ce que la coupure avait fait perdre : le sujet, la date, l'entreprise. Le chunk, absent du top 10 des quatre moteurs, y entre à chaque fois.")

Le chunk n'a pas changé d'un caractère, il est devenu *trouvable*. En relisant la notice, j'ai aussi vu
une erreur : elle parle de « l'année 2014 » pour un rapport de 2018. L'explication est dans les
données, où FinQA remplace souvent un tiret long par son code Unicode, « 2014 ». Le modèle l'a pris pour une
année. L'erreur est sans effet sur cette question, mais une notice rédigée par un LLM reste une donnée
générée, à relire par échantillon.

Pour réduire le coût, le document entier est mis en cache et partagé par tous ses chunks. Anthropic
annonce environ 1 dollar par million de tokens de documents, payé une fois.

![Les résultats d'Anthropic](anthropic.webp "Les réductions de 49 % et 67 % souvent citées sont relatives, sur un taux d'échec déjà bas. En absolu, elles valent 2,8 et 3,8 points.")

Les deux lectures sont exactes. Elles ne disent pas la même chose à quelqu'un qui doit décider.

### A-RAG : laisser le modèle chercher

Tout ce qui précède est un **pipeline fixe** : les mêmes étapes pour chaque question. Le **RAG
agentique** donne au modèle des outils de recherche et le laisse décider quoi chercher, puis quand
s'arrêter. A-RAG (Du et al., 2026) en propose trois, de granularités différentes : recherche par
mots-clés, recherche sémantique, lecture d'un chunk. Les recherches ne renvoient que des extraits, et
le modèle n'ouvre un chunk que s'il lui semble prometteur.

Le papier rapporte 74,1 % de réponses justes sur MuSiQue, un jeu de questions à plusieurs étapes,
contre 52,8 % pour un RAG naïf avec le même modèle (GPT-5-mini). Il observe aussi que les erreurs
restantes deviennent surtout des erreurs de raisonnement : mieux chercher **déplace** le problème. Je
retrouverai ce constat, sous une autre forme, en section 7.

### Ce que la lecture attentive a corrigé

Lire les sources en entier plutôt que leurs résumés a fait tomber deux idées de mon plan de départ :
l'outil de mots-clés d'A-RAG n'est pas BM25 mais une correspondance exacte sans index, et l'agent ne
consomme moins de tokens que le RAG naïf que sur deux des cinq jeux de données du papier.

## 4. Le banc d'essai

### FinQA, détourné en jeu de recherche

**FinQA** (Chen et al., 2021) rassemble des questions de calcul sur des rapports annuels américains.
Chaque question est annotée avec ses **faits support** : les phrases ou lignes de tableau qui
contiennent les nombres du calcul. Mon corpus réunit les 380 pages du jeu de test (100 entreprises)
dans un seul index. C'est petit, mais rempli de **quasi-doublons** : 71 entreprises y ont des pages de
plusieurs années, avec les mêmes tableaux et les mêmes formules.

Le jeu n'a pas été conçu pour la recherche, et il a fallu l'adapter. Ses questions ont été écrites
devant la page : seules **7,6 %** nomment leur entreprise. « Quelle est la variation des loyers entre
2015 et 2016 ? » n'a pas de réponse unique dans un index commun. Le protocole ajoute donc le nom de
l'entreprise devant chaque question, une information qu'un analyste possède toujours.

### Deux découpages, un piège

Je compare le découpage **naïf** (1 702 chunks) à un découpage **« table-aware »** où chaque ligne de
tableau devient un chunk avec ses en-têtes (4 024 chunks). Je pensais que le second gagnerait.

Une précaution s'impose : les chunks naïfs sont deux fois plus longs (178 tokens en moyenne contre 80).
Comparer les deux à *k* égal revient à comparer deux tailles de prompt. Le protocole mesure donc aussi
la réussite **à budget de tokens égal**.

### La métrique : tout ou rien

Une soustraction a besoin de ses deux nombres. La métrique principale est `pass_all@10` : 1 si
**toutes** les preuves de la question figurent dans les 10 premiers chunks, 0 sinon. Elle est plus
sévère que les métriques habituelles, qui se contentent d'un passage utile.

### Un protocole figé avant le premier chiffre

Données, métriques, configurations et tests statistiques ont été écrits dans un fichier YAML avant
toute lecture de résultat. Trois choix comptent pour la suite :

- **des intervalles par bootstrap** : on rééchantillonne les questions 10 000 fois pour estimer de
  combien le score bougerait avec d'autres questions ;
- **des tests appariés** (McNemar) : deux configurations répondent aux mêmes questions, seules
  comptent celles qui changent de camp ;
- **une correction de Holm** : avec dix tests, le risque d'un faux positif au moins peut atteindre
  40 % ; la correction le ramène à 5 %.

Ce protocole a eu un coût. En vérifiant 25 questions à la main, j'ai découvert que 38 tableaux sur 379
n'ont pas de ligne d'en-tête, et que mon code prenait leur première ligne de données pour des titres de
colonnes. J'ai corrigé et jeté une première exécution, dont aucun score n'avait été lu.

Les notices ont été rédigées par **Qwen 2.5 7B**, sur la carte graphique d'un portable : 5 726 chunks,
environ une heure et demie.

## 5. Ce que rapporte chaque couche

![Résultats par couche](layers.webp "Chaque couche s'ajoute aux précédentes. Les six gains sont significatifs après correction de Holm.")

Avec le découpage naïf, on passe de deux questions sur trois à plus de neuf sur dix. BM25 seul, absent
de la figure, obtient 0,735 : sur ces documents, compter des mots fait mieux que la recherche dense
seule (0,674). Je ne m'y attendais pas.

### Gains et pertes

![Questions gagnées et perdues](won_lost.webp "Ajouter le reranker au pipeline naïf résout 141 questions et en fait perdre 11.")

Aucune couche n'est sans régression. Le bilan est ici très déséquilibré en faveur de chaque ajout,
mais la moyenne seule l'aurait caché. C'est la vue que je regarde désormais en premier.

### Le prix en latence

![Qualité et latence](latency.webp "Chaque flèche relie une configuration à sa version contextualisée.")

La figure se lit en deux mouvements. Le reranker déplace vers la **droite** : 11 points contre environ
350 ms par requête. Le contexte déplace surtout vers le **haut** : le travail a été fait à
l'indexation. Une réserve cependant : les chunks enrichis sont plus longs, et le reranker met 91 ms de
plus à les lire.

Le point qui m'intéresse le plus est `contextual_hybrid`, sans reranker : 0,892 en 9 ms, soit mieux que
le pipeline complet sans contexte (0,840 en 355 ms). Cette comparaison n'était pas dans les tests
prévus, je la donne donc comme une observation.

## 6. Où la recherche échoue encore

### Le découpage le plus fin fait moins bien

Le découpage table-aware perd avec les quatre configurations testées, de 13 à 23 points. Ce n'est pas
un effet du *k* égal : avec 2 000 tokens pour chacun, l'écart se réduit (0,926 contre 0,848 pour la
configuration complète) sans disparaître.

![Granularité et réussite](granularity.webp "À gauche, découper par ligne transforme beaucoup de questions à un chunk en questions à plusieurs. À droite, chaque chunk supplémentaire à retrouver fait baisser le taux de réussite.")

Le fil rouge illustre le mécanisme. Les quatre lignes annotées de Republic Services, réunies dans deux
chunks voisins avec le découpage naïf, en occupent quatre avec l'autre. La configuration complète en
retrouve trois sur quatre : pour `pass_all`, c'est un échec. Le moteur atteint presque toujours la
bonne page (au moins une preuve dans 95,8 % des cas), puis manque une ligne.

Je n'ai testé qu'une variante, un chunk par ligne. Un chunk par tableau, ou une ligne retrouvée puis
étendue à son tableau entier, pourrait donner un autre résultat.

### Se tromper d'entreprise

![Les causes d'échec](failure_modes.webp "Le contexte fait presque disparaître les confusions d'entreprise : de 39 à 2 avec le découpage naïf. Ce qui reste est surtout incomplet.")

Dans un corpus de documents jumeaux, trouver le bon type de tableau chez la mauvaise entreprise est une
erreur facile. Les notices la corrigent en grande partie : d'après mon
décompte, 68 % d'entre elles nomment l'entreprise, contre 30 % des chunks bruts. Cela
suggère une solution plus directe : filtrer sur les métadonnées.

![Trois façons de fournir l'entreprise](entity.webp "Restreindre la recherche à la bonne entreprise fait gagner 9,5 points aux chunks bruts, sans modèle supplémentaire.")

Quand l'entreprise est connue, un simple **filtre** porte les chunks bruts à 0,935, presque le niveau
des chunks contextualisés sans filtre (0,944). Les deux leviers se recouvrent : avec le filtre, le
contexte n'ajoute plus que 3,5 points. Une bonne part de sa valeur tient donc, sur ce corpus, à la
distinction entre documents qui se ressemblent.

### Quand BM25 rattrape la recherche dense

La démonstration que le corpus jouet n'avait pas donnée arrive ici : **148 questions** où BM25 réunit
toutes les preuves et la recherche dense non. Un cas chez Adobe porte sur les intérêts et pénalités
liés aux positions fiscales. BM25 classe le bon tableau deuxième, grâce à des mots rares partagés avec
la question. La recherche dense place en tête un tableau de charges de restructuration : même
entreprise, même vocabulaire comptable, mauvais tableau. Elle reconnaît le sujet et brouille le poste
exact.

## 7. Et la réponse ? Pipeline fixe contre agent

La recherche retrouve maintenant toutes les preuves pour 94 % des questions. J'ai alors branché un
générateur, et posé la question d'architecture : faut-il lire une fois ce que la recherche a trouvé, ou
laisser le modèle chercher lui-même ?

### Quatre systèmes comparés

![Les quatre systèmes comparés](systems.webp "L'oracle sert de plafond. L'agent part du même top 10 que le pipeline fixe : il ne peut qu'ajouter des preuves.")

- le **pipeline fixe** lit une fois les 10 chunks de la meilleure configuration ;
- l'**agent** part de ces mêmes 10 chunks et peut chercher par mots-clés ou par sens, lire un chunk ou
  une page entière. Il s'arrête quand il s'estime prêt, ou après 6 appels. Budget épuisé, il refuse de
  répondre plutôt que de deviner ;
- la **cascade** n'appelle l'agent que si la réponse du pipeline fixe paraît douteuse ;
- l'**oracle** reçoit exactement les bons chunks. Il n'est pas déployable : il mesure ce que vaut le
  générateur quand la recherche est parfaite.

Le générateur est le même partout, Qwen 2.5 7B. Il ne calcule jamais : il écrit un petit programme où
chaque nombre cite le chunk dont il est tiré, et du code l'exécute.

```json
{"status": "answer",
 "steps": [
  {"op": "subtract",
   "arg1": "5829", "arg1_chunk": 2,
   "arg2": "5735", "arg2_chunk": 2},
  {"op": "divide",
   "arg1": "#0", "arg1_chunk": 0,
   "arg2": "5735", "arg2_chunk": 2}]}
```

Ce format vient de quatre versions du prompt, mises au point sur 100 questions de développement. Les
100 questions d'évaluation, distinctes, n'ont servi qu'une fois.

### Le goulot s'est déplacé

![Diagnostic question par question](diagnosis.webp "Le croisement des deux étapes. Le pipeline fixe échoue 67 fois avec toutes les preuves sous les yeux, et 5 fois seulement par défaut de recherche.")

C'est la figure qui a le plus changé ma lecture du projet. Améliorer encore la recherche n'agirait que
sur les cinq carrés foncés du pipeline fixe. Même l'oracle, avec les bons chunks et rien d'autre,
plafonne à 44 bonnes réponses.

L'écart entre l'oracle (0,44) et le pipeline fixe (0,28) est instructif aussi : le second lit environ
2 500 tokens, le premier 260. Les preuves sont presque toujours là dans les deux cas, mais noyées parmi
d'autres dans le second. C'est une explication plausible, que je n'ai pas isolée.

### L'agent coûte plus et ne montre pas de gain

![Exactitude et coût](cost.webp "Coût équivalent si le même modèle était appelé par API (0,30 dollar par million de tokens).")

| Système | Preuves complètes | Exactitude | Réponses fausses | Refus |
|---|---|---|---|---|
| Oracle | 1,00 | 0,44 [0,34 ; 0,54] | 0,34 | 0,12 |
| **Pipeline fixe** | 0,94 | **0,28** [0,19 ; 0,37] | 0,40 | 0,05 |
| Agent | 0,98 | 0,18 [0,11 ; 0,26] | 0,31 | 0,33 |
| Cascade | 0,98 | 0,21 [0,13 ; 0,29] | 0,32 | 0,21 |

*Le reste des questions correspond à des programmes invalides, qui ne s'exécutent pas.*

L'agent trouve bien des preuves manquantes (0,98 contre 0,94), et répond moins souvent juste. L'écart
avec le pipeline fixe **n'est pas significatif** : 17 questions perdues, 7 gagnées, p = 0,38 après
correction. Cent questions ne permettent donc pas d'affirmer que l'agent est moins bon. Elles ne
montrent pas non plus de gain, alors qu'il coûte 7,6 fois plus cher et met 2,7 fois plus de temps. C'est
sur cette base que le dossier de décision du dépôt retient le pipeline fixe.

### Une cascade vaut ce que vaut son signal

La cascade s'appuie surtout sur un **contrôle d'ancrage** : chaque nombre du programme figure-t-il bien
dans le chunk cité ? L'idée semblait naturelle, une réponse mal sourcée étant suspecte.

![Le signal d'escalade](signal.webp "Un bon signal se déclenche sur les réponses fausses et se tait sur les justes. Le contrôle d'ancrage laisse la même proportion de réponses justes des deux côtés.")

Les réponses ancrées sont justes dans 31 % des cas, les autres dans 28 %. Sur les
questions de développement, le défaut venait surtout de citations erronées, pas de nombres inventés. La cascade envoie donc 65 questions sur 100 vers l'agent, sur
un critère qui ne distingue presque rien. Ce défaut était visible sur les questions de développement ;
la règle étant déjà figée, je l'ai conservée et je rapporte le résultat tel quel.

## 8. Lire les traces plutôt que le score

Le dernier bloc est une lecture : la revue de Singh et al. sur le RAG agentique (version d'avril 2026).
Elle fournit un vocabulaire, et une recommandation que j'ai aussitôt appliquée : évaluer le
**processus**, pas seulement le résultat.

### Six appels, un seul utile

![La trace d'une question perdue](agent_trace.webp "Une trace réelle, rejouée depuis le notebook. Cinq appels sur six ne rapportent rien que l'agent n'ait déjà.")

Le pipeline fixe répond juste à cette question en une lecture. L'agent, parti des mêmes passages,
vérifie ce qu'il a déjà, ne découvre du nouveau qu'au sixième appel, et épuise son budget.

### Le même comportement à l'échelle

![Bilan des appels d'outils](tool_calls.webp "Les recherches font apparaître du nouveau trois fois sur quatre. Les lectures n'ajoutent rien quatre fois sur cinq.")

L'agent cherche correctement, puis n'ouvre pas ce qu'il a trouvé : **97 %** de ses lectures de chunks
portent sur son top 10 de départ. Quand il s'arrête de lui-même (71 questions), il fait jeu égal avec
le pipeline fixe. Quand il épuise son budget (29 questions), il obtient zéro par construction, là où le
pipeline fixe en réussit 38 %.

Le score disait que l'agent perdait. Les traces suggèrent une piste : refuser la relecture d'un passage
déjà présent dans le contexte. C'est une hypothèse, que je n'ai pas testée. Ces deux analyses ont
d'ailleurs été définies après avoir vu les résultats : elles expliquent, elles ne classent pas.

### La revue face aux mesures

| Leçon de la revue | Ce que j'observe ici |
|---|---|
| Le RAG agentique n'est pas toujours le bon choix par défaut | Va dans le même sens : aucun gain montré, pour 7,6 fois le coût |
| La recherche reste le principal goulot d'étranglement | Pas ici : une fois la recherche réparée, le goulot est la génération |
| L'autonomie exige des limites explicites | Oui, mais elles ne suffisent pas : borner la boucle n'apprend pas à s'arrêter |
| Il faut évaluer le processus | Oui : c'est ce qui a rendu la défaite de l'agent compréhensible |

La revue distingue aussi utilement un **workflow**, dont le chemin est écrit dans le code (ma cascade),
d'un **agent**, qui choisit son chemin (ma boucle). Ses tableaux comparatifs sont en revanche des
jugements qualitatifs : aucune architecture n'y est exécutée face à une autre. Je m'en sers pour nommer
les choses, pas pour choisir.

## 9. Coûts et limites

![Économie des couches](layer_economics.webp "Les couches de recherche s'achètent en millisecondes, la boucle d'agent en secondes. Le contexte demande en plus un appel de LLM par chunk, une seule fois.")

Ces résultats sont à lire avec leurs limites :

- **un petit corpus** : 380 pages. Un vrai fonds documentaire contient bien plus de passages
  trompeurs, les scores absolus y seraient sans doute plus bas ;
- **un seul modèle**, ouvert et de taille modeste, pour les notices comme pour les réponses. La
  conclusion sur l'agent porte sur ce générateur, pas sur le RAG agentique en général ;
- **100 questions** pour la génération, soit environ ±9 points : seuls de grands écarts y seraient
  visibles ;
- **un jeu favorable au pipeline fixe** : FinQA demande un ou deux faits d'une même page. Les agents
  sont conçus pour des recherches en plusieurs étapes, presque absentes ici ;
- **une règle de correspondance tolérante** : l'écart admis est de 0,005 en absolu pour les réponses
  inférieures à 1, si bien qu'un taux faux de 2,7 % a été compté juste. Les exactitudes sont donc
  plutôt optimistes.

## 10. Ce que j'en retiens

1. **Séparer la recherche de la génération a tout éclairé.** Sans l'oracle et la table de diagnostic,
   j'aurais continué d'améliorer une recherche qui n'était plus le problème.
2. **Le contexte répare ce que le découpage abîme.** Sur des documents qui se ressemblent, dire d'où
   vient un passage compte autant que mieux le classer.
3. **Un filtre sur les métadonnées mérite d'être essayé tôt** quand l'entité est connue : c'est le gain
   le moins cher que j'ai mesuré.
4. **Un découpage plus soigné n'est pas forcément meilleur.** Il dépend de ce que les questions
   demandent de réunir.
5. **Un signal d'escalade se vérifie avant de s'en servir**, sur des questions de développement.
6. **Un agent s'évalue à ses traces.** Le score indique l'écart, la trace en donne la raison.

Ce que je referais autrement : brancher un générateur et un oracle bien plus tôt, même sommaires, pour
savoir où se situe le problème avant d'optimiser une étape ; et choisir une tolérance relative pour
comparer les réponses numériques. Restent ouverts la recherche d'une ligne étendue à son tableau, un
agent empêché de relire ce qu'il connaît, et des questions qui demandent de croiser plusieurs
documents.

{{< alert icon="circle-question" >}}
**Une question pour vérifier sa compréhension.** *Votre assistant répond juste à 30 % des questions. On
vous propose d'ajouter un reranker. Que mesurez-vous d'abord ?* La part des questions dont toutes les
preuves atteignent déjà le modèle. Si elle est basse, le reranker peut aider. Si elle est à 94 %, comme
ici, il ne peut agir que sur les 6 % restants : c'est la lecture qu'il faut travailler.
{{< /alert >}}

## Reproduire et aller plus loin

La suite est dans la
[fiche Labo Armor Gestion]({{< relref "/projects/armor-gestion-chiffres-sources" >}}) : un client fictif qui
exige que chaque chiffre soit sourcé, un générateur plus fort, et des rapports annuels complets.

Le code, les protocoles et les résultats question par question sont dans le dépôt
[gwils28/contextual-retrieval](https://github.com/gwils28/contextual-retrieval). `uv sync` puis
`make test` vérifient l'installation, `make b2-data` télécharge FinQA, et `make course` réexécute les
notebooks à partir des résultats versionnés. Relancer le banc d'essai complet (`make b2`, `make b3`) demande un GPU, et un serveur Ollama pour la
génération. Chaque bloc y a son cours en français et en anglais, sa fiche de révision et ses exercices
corrigés, avec un [glossaire](https://github.com/gwils28/contextual-retrieval/blob/main/GLOSSARY.md)
commun.

**Sources**

- Anthropic, [*Introducing Contextual Retrieval*](https://www.anthropic.com/engineering/contextual-retrieval), 2024.
- Du et al., [*A-RAG: Scaling Agentic RAG via Hierarchical Retrieval Interfaces*](https://arxiv.org/abs/2602.03442), arXiv, 2026.
- Singh, Ehtesham, Kumar, Talaei Khoei et Vasilakos, [*Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG*](https://arxiv.org/abs/2501.09136), arXiv, version 4, avril 2026.
- Young Gao, [*RAG Is Not Dead: Advanced Retrieval Patterns That Actually Work in 2026*](https://dev.to/young_gao/rag-is-not-dead-advanced-retrieval-patterns-that-actually-work-in-2026-2gbo), dev.to, 2026.
- Chen et al., *FinQA: A Dataset of Numerical Reasoning over Financial Data*, EMNLP, 2021.
- Cormack, Clarke et Büttcher, *Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods*, SIGIR, 2009.
