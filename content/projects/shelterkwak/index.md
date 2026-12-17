---
title: "Shelterkwak : la préparation d'un foyer aux crises, suivie palier par palier"
date: 2026-11-09
draft: false
nature: "produit"
description: "Une application locale et hors ligne pour suivre la préparation d'un foyer aux crises civiles (coupures, intempéries, évacuation) : 286 objectifs sur 14 axes, neuf paliers qui se gagnent et se perdent, un inventaire en jours d'autonomie dont les objets prouvent les objectifs, un écran pour le jour J, et une version publique qui tourne sans serveur."
summary: "Application installable sur téléphone, sans compte ni service tiers : un référentiel de 286 objectifs en neuf paliers bloquants, un niveau qui baisse quand les stocks périment, un inventaire en cartes qui calcule les jours d'autonomie et valide ce qu'il prouve, des repères d'achat, un écran Crise hors ligne pour le jour J, et une version publique sur GitHub Pages où les données restent sur l'appareil."
tags: ["python", "fastapi", "sqlite", "react", "typescript", "pwa", "claude code"]
featureImage: "carte.png"
showTableOfContents: true
---

{{< lead >}}
Savoir où en est le foyer face à une coupure d'eau, une tempête ou une évacuation : ce qui est
prêt, ce qui manque, ce qui a périmé. L'application tourne sur le téléphone, sans réseau ; elle
peut se synchroniser avec un PC de la maison, ou s'en passer.
{{< /lead >}}

{{< fiche-projet
    statut="En développement · version publique sans serveur, catalogue revu à chaque conseil"
    periode="Depuis novembre 2026"
    role="Solo : spécification, référentiel, développement"
    stack="Python 3.13, FastAPI, SQLModel, SQLite, React, TypeScript, Vite, PWA, IndexedDB, Tailscale"
    code="https://github.com/gwils28/Shelterkwak"
    demo="https://gwils28.github.io/Shelterkwak/" >}}

{{< stats >}}
{{< stat value="286" label="objectifs" >}}sur 14 axes et 9 paliers, décrits en YAML{{< /stat >}}
{{< stat value="2" label="moteurs de calcul" >}}Python et TypeScript, tenus identiques par des cas de test partagés{{< /stat >}}
{{< stat value="161" label="tests automatisés" >}}102 côté serveur, 59 côté application{{< /stat >}}
{{< /stats >}}

{{< note-ia >}}

{{< alert icon="circle-info" >}}
**Projet en cours.** Cette fiche décrit l'état du dépôt au 17 décembre 2026, quarante-cinq jours
après le premier commit (27 pull requests fusionnées). Depuis la version précédente de cette fiche
(26 novembre), une **tour d'échecs** remplace les vingt et un monuments, un dixième arbre de
compétences s'ajoute (Sports de combat), la redondance des gestes vitaux se valide en trois
marches, l'application apprend à sortir d'une voiture prise par l'eau, et les fiches de premiers
secours de l'enfant et du nourrisson suivent les références nationales de juillet 2026. Les
chiffres sont comptés dans le catalogue et les tests, et seront mis à jour avec le projet.
{{< /alert >}}

{{< alert icon="image" >}}
**Toutes les captures montrent un foyer fictif** (Camille, Sam, leur fille Léa et le chat Moka),
saisi sur une instance de démonstration. L'application n'existe qu'en français : les captures
sont celles de l'interface réelle.
{{< /alert >}}

## Le problème

Les guides officiels de préparation (gouvernement, Croix-Rouge) disent quoi faire : un stock
d'eau, une trousse, un sac d'évacuation, des contacts sur papier. Ils ne disent pas **où en est
mon foyer**, ni ce qui a cessé d'être vrai depuis : les bouteilles qui périment, la batterie
jamais rechargée, la formation aux premiers secours d'il y a trois ans, le bébé arrivé entre-temps.

Je voulais un outil qui :

- **mesure** la préparation par des critères vérifiables (« 14 jours d'eau pour ce foyer »),
  pas par un sentiment ;
- **régresse** quand la réalité change : un stock périmé ne compte plus, une compétence non
  pratiquée expire ;
- **s'adapte au foyer** : un appartement au 6e étage n'a pas les mêmes priorités qu'une maison
  isolée, un foyer avec un enfant ou un traitement à délivrance limitée non plus ;
- **marche sans réseau**, puisque c'est précisément le jour où le réseau manque qu'on en a
  besoin ;
- **garde les données à la maison** : la composition du foyer, ses fragilités de santé et
  l'emplacement de son matériel n'ont rien à faire sur un serveur tiers.

## Où en est le projet

{{< timeline >}}

{{< timelineItem icon="check" header="v1 · Le moteur et le référentiel" badge="2 novembre" subheader="Une spécification issue d'une interview" >}}
Spécification écrite à partir d'une interview, puis catalogue YAML (niveaux,
axes, objectifs, besoins, questionnaire), moteur de niveaux en Python pur, API FastAPI et
interface React avec la colonne en SVG.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="v2 · Hors ligne sur téléphone" badge="2 novembre" subheader="Le moteur porté en TypeScript" >}}
Application installable (PWA), journal d'opérations dans le navigateur, synchronisation avec le
serveur du PC par Tailscale. Le moteur Python reste la référence ; sa copie TypeScript rejoue
les mêmes cas de test.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Quatre conseils de relecture" badge="6 au 9 novembre" subheader="Le catalogue confronté à trois points de vue" >}}
À chaque conseil, trois agents relisent l'application et le catalogue, chacun sous un angle
différent, puis débattent ; je valide le plan avant sa mise en œuvre. Ils ont apporté l'écran
Crise, le sursis de 30 jours, les axes Moral, Défense et Cybersécurité, la condition physique,
et corrigé des contenus faux ou dangereux.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Inventaire en cartes et compétences" badge="8 et 9 novembre" subheader="Des cartes à cinq niveaux, des arbres de talents" >}}
L'inventaire devient un jeu de cartes à cinq niveaux avec un état des lieux chiffré ; les
compétences deviennent neuf arbres de talents.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Cartes sensibles et repères d'achat" badge="9 et 10 novembre" subheader="Le conseil du 9 novembre et une revue du marché" >}}
Les cartes d'armes, d'alcool et de tabac ne s'affichent plus qu'aux foyers qui les déclarent ;
des contenus sont corrigés. Un expert à part, le Fourrier, ajoute des repères d'achat vérifiés
par palier. Sept monuments et six risques déclarables s'ajoutent.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Preuves et compétences par personne" badge="11 et 12 novembre" subheader="Deux conseils le même jour" >}}
Posséder un objet ou maîtriser un talent valide désormais les objectifs qu'il garantit : 283
liens audités un par un. Les talents se comptent par personne, avec des talents critiques à
doubler. Le garde-manger reçoit son panier type.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Onglet Objectifs refait" badge="14 novembre" subheader="Le palier en cours d'abord" >}}
L'onglet s'ouvre sur le palier à construire, avec sa progression et des groupes repliables.
Deux cartes s'ajoutent à l'inventaire : la corde et les biens d'échange.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Trois domaines de compétences" badge="26 novembre" subheader="Le huitième conseil" >}}
Les neuf arbres se rangent sous Protéger, Tenir et S'organiser, chacun avec ses talents « à ta
portée ». Aucun talent ne change d'arbre.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Version publique, serveur facultatif" badge="26 novembre" subheader="GitHub Pages et un guide de partage" >}}
L'application est publiée sur GitHub Pages et démarre sans serveur. La synchronisation avec le PC
devient un réglage de l'onglet Foyer, protégé par un jeton. Le scénario de bout en bout est réparé.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Les gestes vitaux en trois marches" badge="3 décembre" subheader="Le neuvième conseil" >}}
Le palier 9 se validait avec un seul talent maîtrisé à deux. La redondance devient trois
objectifs : les gestes de la première minute au palier 5, tous les gestes vitaux au palier 8, un
exercice sans la personne qui sait le mieux au palier 9.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Sortir d'une voiture prise par l'eau" badge="4 décembre" subheader="Le dixième conseil" >}}
Un objectif pour les foyers motorisés, un talent, des brise-vitres dans le kit véhicule et une
fiche Crise.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="La tour remplace les monuments" badge="4 et 5 décembre" subheader="Le onzième conseil, puis plusieurs maquettes" >}}
Une seule tour d'échecs de neuf assises, dont on choisit la couleur des briques, remplace les
vingt et un monuments et leurs animations.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Sports de combat et nouveaux repères d'achat" badge="5 au 8 décembre" subheader="Trois revues du marché" >}}
Un dixième arbre de talents, des cartes de défense visibles sur demande, des repères pour la
caisse à outils, la porte, l'alarme et la bibliothèque papier.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Premiers secours de l'enfant et du nourrisson" badge="8 décembre" subheader="Les références nationales de juillet 2026" >}}
Les fiches Étouffement et Arrêt cardiaque couvrent l'enfant et le nourrisson, selon les gestes
révisés en juillet 2026. Le scénario de bout en bout démarre son propre serveur sur une base jetable.
{{< /timelineItem >}}

{{< /timeline >}}

## Ce que fait l'application

### Une tour de neuf assises

Le niveau du foyer est une tour d'échecs de neuf assises, posées une à une. Chaque assise
correspond à un palier, et chaque palier à un horizon de résilience :

| Niveau | Nom | Ce que le foyer tient |
|---|---|---|
| 1 | Initié | Quelques heures de coupure : 24 h d'eau et de vivres, une lumière, les numéros d'urgence |
| 2 | Éveillé | Connaît ses risques, a ses papiers, ses contacts et un plan de base |
| 3 | Paré | 3 jours sans eau courante, électricité ni ravitaillement |
| 4 | Prévoyant | 14 jours confiné ou coupé du réseau |
| 5 | Endurant | 3 mois de rupture partielle, une épargne de précaution |
| 6 | Aguerri | 6 mois de réserves, des compétences pratiques entretenues |
| 7 | Autonome | Produit une partie de son eau, de sa nourriture et de son énergie |
| 8 | Résilient | Intégré à une communauté d'entraide, transmet ce qu'il sait |
| 9 | Anti-fragile | Tout est éprouvé en conditions réelles, chaque crise améliore le plan |

Les paliers sont **bloquants** : le niveau 4 n'est atteint que si tous les objectifs requis des
niveaux 1 à 4 sont validés, sur tous les axes. Un foyer très avancé sur l'eau mais sans plan
d'évacuation reste donc au palier de son maillon faible, et l'accueil dit lequel.

![L'accueil : la tour, la prochaine étape et l'autonomie](tour.webp "Le foyer fictif est au niveau 3, à 22 objectifs sur 39 du niveau 4, dont les briques dorées montrent l'avancement. L'assise III est fissurée : la validation des batteries externes a expiré et le foyer a jusqu'au 3 janvier pour la refaire. À droite, la prochaine étape et les jours d'autonomie. Données fictives.")

Le niveau 9 ne s'achète pas : il demande d'**éprouver** le foyer (7 jours sans eau du réseau,
72 heures disjoncteur coupé, une évacuation réelle en moins de 15 minutes, un exercice inopiné
avec son groupe), et presque tous ses critères sont à refaire chaque année.

Jusqu'au 5 décembre, le niveau se montrait sous la forme d'un monument au choix parmi vingt et
un, animés (colonne, pyramide, tour Eiffel, moaï, fusée…), sans lien entre eux ni avec la
préparation d'un foyer. Le conseil du 4 décembre a jugé une autre idée : le logement du foyer vu
en coupe, chaque axe représenté par un objet en quatre états. Les trois experts ont approuvé la
démarche, mais relevé un biais : « le dessin raconte un foyer qui s'équipe, alors que le modèle
est un foyer qui s'organise ». Ils ont aussi relevé des objets contraires au catalogue, comme une
caméra, un serveur de sauvegarde à la maison ou un radiateur électrique pendant une coupure. Après
la maquette révisée, un abri, un dôme, une forteresse et une échelle sobre, j'ai retenu une seule
tour, sans animation ni décor. Seule personnalisation : la couleur des briques, parmi dix teintes.

![La tour en quatre couleurs](tour-couleurs.webp "La même tour en brique, ardoise, mousse et nuit : la couleur ne change rien au niveau. Données fictives.")

### Un niveau qui peut baisser

Le niveau ne se garde pas une fois pour toutes. Il redescend quand :

- **un stock périme** : un article périmé cesse aussitôt de compter dans l'autonomie ;
- **une validation expire** : une compétence à pratiquer, un équipement à tester, un exercice à
  refaire ont une durée de validité ;
- **une échéance saisonnière passe** : le bois rentré avant novembre, le ramonage avant octobre ;
- **le foyer change** : un membre de plus augmente les besoins et peut rendre applicables de
  nouveaux objectifs.

Pour éviter qu'une seule batterie oubliée fasse tomber plusieurs paliers d'un coup, une validation
expirée entre d'abord en **sursis** de 30 jours : l'assise se fissure mais reste debout. Les
stocks périmés, eux, n'ont pas de sursis. Ce compromis est sorti du premier conseil : un stock
non renouvelé n'existe pas, mais une chute brutale fait abandonner l'outil.

![Le parcours du foyer](parcours.webp "Le foyer fictif monte au niveau 3 début octobre, retombe au niveau 1 quand une grand-mère sous traitement à délivrance limitée le rejoint (de nouveaux objectifs deviennent requis), puis remonte quand elle repart. En dessous, le journal de chaque action.")

### 286 objectifs adaptés au foyer

Les objectifs sont répartis sur 14 axes : eau, alimentation, énergie, santé, abri, sécurité,
communication, mobilité, compétences, finances, communauté, moral, défense personnelle et
cybersécurité. Chacun a un niveau, une explication (« pourquoi c'est important ») et une nature :
une action cochée à la main, une compétence à revalider, ou un stock calculé depuis l'inventaire.

Un objectif ne s'affiche qu'aux foyers qu'il concerne :

- **le lieu de vie** : un appartement n'a pas à faire de feu de camp ni à stocker du carburant à
  la cave, mais doit savoir utiliser un réchaud sans s'intoxiquer ;
- **les membres** : enfant, bébé, senior, animal ;
- **le véhicule** : un foyer qui déclare une voiture doit savoir faire demi-tour devant une route
  inondée, reporter un trajet en vigilance orange ou rouge et sortir d'une voiture prise par l'eau.
  En crue, on meurt surtout en voulant passer, et il reste environ une minute pour sortir par la
  vitre ;
- **les particularités de santé** : douze au total, des lunettes au traitement à délivrance
  limitée. Pour les lunettes, une paire de secours et une ordonnance copiée au niveau 2, une paire
  dans le sac d'évacuation au niveau 3, deux paires et un kit de réparation au niveau 5 ;
- **les risques déclarés** : inondation, froid, canicule, risque industriel ; six autres
  (tempêtes, glissements de terrain, épidémie, cyberattaque, terrorisme, guerre) se déclarent
  déjà, sans encore changer le catalogue.

Les épreuves physiques (marcher 15 km avec un sac, savoir nager) ont une **variante adaptée**
pour les foyers dont un membre a une mobilité réduite : l'exigence porte sur la capacité du
foyer, pas sur la forme de chacun.

L'onglet Objectifs s'ouvre sur le **palier en cours**, celui qu'il faut construire : son horizon,
la progression des requis, puis des onglets À faire, À revalider et Validés, un filtre par axe et
des groupes repliables. Chaque ligne se déplie sur le pourquoi, le rythme de revalidation, les
dates et ce qui l'a validée.

![L'onglet Objectifs](objectifs.webp "Le palier IV, Prévoyant, en cours : 22 requis sur 39, dix-neuf objectifs à faire, filtrables par axe. Données fictives.")

![Des objectifs validés par l'inventaire](objectif-preuve.webp "Le palier II, entièrement validé : plusieurs objectifs l'ont été grâce à un objet possédé, au niveau indiqué. Données fictives.")

À l'inscription, un questionnaire adaptatif de 26 questions décrit le foyer, son lieu de vie
actuel et visé (« une maison à la campagne dans deux ans »), ce qui est déjà en place et le
niveau visé. L'application en déduit un niveau de départ. Les objectifs propres au lieu visé sont
proposés à part, dans une section « Préparer la suite ».

### Un inventaire en jours d'autonomie

L'inventaire répond à une question : **combien de jours tient le foyer** ? Chaque article a une
quantité, une date de péremption et un emplacement ; l'autonomie est la somme des articles non
périmés divisée par le besoin journalier du foyer, calculé membre par membre (4 L d'eau par
adulte, 2,5 L par enfant, 0,3 L pour un chat ; 2 200 kcal par adulte).

Le matériel prend la forme de **101 cartes** réparties en dix catégories, chacune avec cinq
niveaux (rustique, commun, confirmé, épique, légendaire). Le niveau d'une carte dépend de sa
qualité, de ses options, de la quantité, du contenu minimal (pour une trousse ou un sac) ou, pour
une réserve, des jours d'autonomie. Les cartes sensibles restent à l'écart : les armes ne
s'affichent qu'aux foyers qui le déclarent, l'alcool, le tabac et les armes de défense sont « sur
demande », derrière « Voir aussi ». Une case de l'onglet Foyer les affiche toutes, sans les
compter dans l'avancement.

![L'inventaire en cartes](inventaire.webp "40 cartes possédées sur les 73 qui concernent ce foyer, en couleur avec leur niveau ; les autres restent grisées. Données fictives.")

![La fiche d'une réserve](fiche-objet.webp "La réserve d'eau : son niveau découle de l'autonomie (20 jours, niveau confirmé), et la fiche liste les objectifs qu'elle sert, validés ou à faire. Données fictives.")

### Ce qu'un objet ou un talent prouve

Au départ, posséder un objet ne validait rien : il fallait cocher l'objectif à part, au risque de
valider deux fois la même chose ou d'en oublier. Le conseil du 11 novembre a classé un par un les
283 liens entre objets, talents et objectifs : un lien **prouve** quand la possession ou le talent
suffit, **contribue** quand il aide sans suffire. Les trois experts se sont accordés seuls sur
93 % des liens ; l'agent principal a tranché les 19 désaccords. Quelques principes en sont sortis :

- **posséder prouve un état, jamais un savoir-faire** : avoir l'outil n'est pas savoir s'en
  servir, et aucun objet ne prouve une compétence (règle vérifiée au chargement) ;
- **un talent prouve un savoir-faire, pas une possession** ;
- **le lien se pose au niveau qui couvre tout l'objectif** : une radio prouve « une radio testée,
  avec piles de rechange » à partir du niveau commun, pas avant ;
- **un lien trompeur se retire** : il est pire qu'un lien absent.

Une preuve n'est pas une opération enregistrée : elle se recalcule à chaque rejeu du journal,
datée de la déclaration de l'objet ou de l'acquisition du talent. Retirer l'objet fait retomber
l'objectif, sauf s'il a aussi été validé à la main.

![La fiche d'un objet et ses preuves](fiche-radio.webp "La radio : possédée au niveau commun, elle valide d'elle-même « radio à piles ou à dynamo, testée » (✓ auto) ; au niveau épique, elle validerait le poste CB. Le relais vers le quartier, lui, ne fait que contribuer. Données fictives.")

### Des repères d'achat et un panier type

Une fiche d'objet ouvre aussi, pour une partie des cartes, des **repères d'achat** palier par
palier : les critères qui comptent, puis deux ou trois modèles avec une fourchette de prix et le
marché où on les trouve. Ils viennent d'un expert à part, le Fourrier, chargé d'une revue du
marché : 92 paliers sur 29 cartes, dont 70 vérifiés le 9 novembre et les autres en décembre
(kit véhicule, caisse à outils, porte, alarme, équipement de combat, bibliothèque papier). La
première session plafonnait à 200 recherches web et beaucoup de sites ont refusé l'accès : ce qui
n'a pas pu être vérifié est resté vide, rien n'a été rempli de mémoire. Une commande liste les
repères vérifiés il y a plus d'un an.

![Les repères d'achat d'une carte](reperes-achat.webp "La radio, au palier confirmé : les critères, le choix du Fourrier et deux autres modèles, avec leur prix et leur marché. « Des repères, pas des obligations. » Données fictives.")

Le garde-manger a un **panier type** au niveau commun : treize denrées pour tenir trois jours sans
cuisson, avec leur part des calories, leur durée de conservation et des précautions si le foyer
compte un enfant. Les quantités sont calculées pour le foyer, et une ligne se coche quand un
article relié est en stock. Le 3 décembre, le chocolat noir a laissé sa place aux oléagineux
(amandes, noisettes, noix de cajou) : il doublait une carte de l'inventaire.

![Le panier type du garde-manger](panier-type.webp "Le panier type pour ce foyer : 18 300 kcal sur trois jours, avec pour chaque denrée sa quantité, sa durée de conservation et une précaution pour Léa quand il en faut une. Données fictives.")

L'état des lieux résume l'inventaire : le maillon faible, l'autonomie par catégorie face aux
repères de 3 jours, 14 jours, 3 mois et 6 mois, une **projection sur douze mois** qui montre
quand l'autonomie chute au fil des péremptions, sans rien consommer ni racheter, et les achats
les plus utiles.

![L'état des lieux de l'inventaire](etat-des-lieux.webp "Le maillon faible est le combustible de cuisson (5 jours). Dans la projection, l'eau tombe à zéro à l'automne 2027, quand les bonbonnes périment. Données fictives.")

### Dix arbres de compétences, en trois domaines

Les compétences sont rangées en dix spécialités (condition physique, soigneur, bricoleur,
cuisinier, protecteur, rassembleur…), chacune un arbre de talents en cinq rangs, sur trois ou
quatre branches : 136 talents en tout. Un talent se coche quand ses prérequis sont acquis,
avec ce qui le prouve (un diplôme, une épreuve), une date et le **nombre de personnes du foyer**
qui le maîtrisent.

Neuf arbres affichés côte à côte faisaient beaucoup. Le conseil du 26 novembre les a regroupés en
trois **domaines** : **Protéger** (soigneur, condition physique, protecteur), **Tenir** (cuisinier,
bricoleur, pisteur) et **S'organiser** (stratège, rassembleur, transmetteur). Les trois experts ont
proposé le même regroupement chacun de leur côté. Ils ont aussi refusé de fusionner les arbres :
trois grilles de 20 cases n'en offrent que 60 pour 121 talents, et les premiers coupés auraient
été les savoirs lents (potager, conserves) dont la chaîne de prérequis fait la pédagogie. Aucun
talent n'a changé d'arbre, pour que personne ne perde un rang déjà gagné. Chaque domaine affiche
sa progression et « À ta portée » : six talents disponibles au plus, les gestes vitaux d'abord.

Le 5 décembre, un dixième arbre rejoint Protéger : **Sports de combat**, en trois branches
(pieds-poings, corps à corps et sol, self-défense réaliste). Ses trois objectifs sont des bonus :
ils ne bloquent aucun palier, et la règle de l'axe Défense reste de fuir et d'alerter.

![L'onglet Compétences](competences.webp "17 talents acquis sur 133 pour un appartement ; huit talents critiques acquis, dont cinq ont un remplaçant. Le domaine Protéger est ouvert, avec ses talents à portée et ses quatre arbres. Données fictives.")

![L'arbre Sports de combat](combat.webp "Rang I acquis sur deux branches : la garde et les chutes. Le dernier rang, le combat sous stress, prouve l'objectif bonus de sparring. Données fictives.")

Neuf gestes vitaux sont **critiques** (alerter, gestes qui sauvent, PSC1, couper l'eau et
l'électricité, le réchaud, un feu qui démarre, sortir de la fumée, chaleur et froid, traiter
l'eau) : en tête de l'onglet, l'application dit combien ont un remplaçant. Le conseil du
3 décembre a constaté que l'objectif de redondance, au palier 9, se validait avec le seul talent
« Alerter » coché à deux : le foyer choisissait ce qu'il doublait. Il est devenu trois marches :

- **palier 5** : les gestes de la première minute (alerter, couper l'essentiel, un feu qui
  démarre, sortir de la fumée, la combustion en sécurité) maîtrisés par au moins deux personnes. « Dans un
  incendie ou une intoxication au CO, la seule personne qui sait est souvent la victime » ;
- **palier 8** : tous les gestes vitaux du lieu de vie maîtrisés à deux. Un geste visé et non
  acquis bloque désormais la preuve ;
- **palier 9** : un exercice annuel où un départ de feu, une coupure et un blessé sont gérés sans
  la personne qui sait le mieux.

Pour un adulte seul, un proche formé et joignable en quelques minutes compte parmi les personnes
qui maîtrisent un geste. Certains talents portent un badge « à entretenir » au bout d'un an, sans
rien retirer.

![L'arbre du Soigneur](competences-soigneur.webp "Le Soigneur et sa quatrième branche, Accidents et climat : « ×2 » quand deux personnes maîtrisent un geste, « 1 » en orange quand une seule le sait. Données fictives.")

### Un écran pour le jour J

Le bouton rouge « Crise » reste visible sur chaque page. Il ouvre un écran pensé pour une
personne sous stress, qui fonctionne hors ligne et s'imprime :

- les boutons d'appel (15, 112, 18, 17, et le 114 par SMS) et un rappel de respiration ;
- les fiches réflexes, repliées : **premiers secours** (arrêt cardiaque, hémorragie, monoxyde de
  carbone, coup de chaleur…) puis **situations** (coupure d'eau, inondation, voiture dans l'eau,
  évacuation, intrusion, téléphone perdu ou piratage…), filtrées selon les risques et les membres
  du foyer ;
- les fiches du foyer : contacts, points de rendez-vous, qui fait quoi, fiches médicales ;
- où est le matériel, d'après l'inventaire, et les réserves en eau de boisson seule.

![L'écran Crise sur ordinateur](crise.webp "Les numéros d'urgence d'abord, puis les fiches de premiers secours et les situations qui concernent ce foyer, dont la voiture dans l'eau puisqu'il a déclaré un véhicule. Données fictives.")

Le 8 décembre, la revue des livres de secourisme a relevé que les références nationales des
premiers secours citoyens, révisées en juillet 2026, changent des gestes chez l'enfant et le
nourrisson (compressions du nourrisson avec deux pouces superposés, plus de cinq insufflations
au départ). Les fiches Étouffement et Arrêt cardiaque ont été réécrites en conséquence. Aucun
manuel de librairie conforme n'existait encore : c'est à revérifier début 2027.

![La fiche Voiture dans l'eau](crise-voiture.webp "Cinq étapes courtes, pensées pour être lues sous stress : renoncer à passer, sortir par la vitre, les enfants du plus grand au plus petit, et appeler une fois dehors.")

### Sur le téléphone, sans réseau

L'application s'installe sur Android comme une application. Le moteur, le catalogue et les
données vivent sur le téléphone : en mode avion, tout fonctionne.

![L'application sur téléphone](telephone.webp "À gauche, la tour et la barre d'onglets ; à droite, l'écran Crise avec la fiche Arrêt cardiaque ouverte, qui couvre aussi l'enfant. Données fictives.")

Elle s'installe de deux façons, cumulables :

- **depuis le PC du foyer**, qui sert l'application, synchronise le téléphone et l'ordinateur et
  garde une sauvegarde. Il est joignable par Tailscale, en HTTPS, à la maison comme dehors, sans
  rien exposer sur Internet ;
- **depuis [la version publique](https://gwils28.github.io/Shelterkwak/)** sur GitHub Pages, qui
  ne sert que les fichiers de l'application. Elle démarre sans serveur : le foyer reste sur
  l'appareil, et l'application rappelle de faire une sauvegarde au bout de 30 jours. Elle peut
  ensuite se synchroniser avec le PC du foyer, en saisissant son adresse Tailscale et un jeton
  dans l'onglet Foyer.

L'onglet Foyer donne aussi deux modes opératoires prêts à suivre : ajouter un membre du foyer sur
son téléphone, ou faire essayer l'application à un autre foyer, avec un message d'invitation à
copier. Un autre foyer utilise la version publique et garde ses données chez lui : il ne reçoit ni
l'adresse du serveur ni le jeton.

![Le guide de partage de l'onglet Foyer](partage.webp "« Faire essayer l'application à un autre foyer » : le lien vers la version publique, l'installation sur Android, iPhone et PC, et une sauvegarde par mois. Données fictives.")

## Comment c'est construit

### Un journal d'opérations plutôt qu'un état

Rien n'est stocké tel quel : chaque modification est une **opération** immuable (valider un
objectif, ajouter un article, changer le foyer), horodatée et identifiée. L'état du foyer,
son niveau et tout son historique se reconstruisent en rejouant le journal dans l'ordre.

{{< mermaid >}}
flowchart LR
    T["Téléphone<br/>PWA + IndexedDB"] -->|opérations| S["Serveur du PC<br/>FastAPI + SQLite"]
    P["Navigateur du PC<br/>PWA + IndexedDB"] -->|opérations| S
    S -->|opérations des autres appareils| T
    S -->|opérations des autres appareils| P
    T --> M1["Moteur TypeScript<br/>rejoue le journal"]
    S -.->|lecture seule| M2["Moteur Python<br/>la référence"]
{{< /mermaid >}}

Ce choix règle quatre problèmes d'un coup :

- **la synchronisation** : chaque appareil envoie les opérations que le serveur ne connaît pas
  et reçoit celles des autres. Deux modifications de la même chose se départagent par
  l'horodatage : la dernière écrite gagne ;
- **l'historique** : la courbe du niveau n'est pas enregistrée mais recalculée, y compris aux
  dates où un stock périme ou un sursis se termine, les seuls moments où le niveau change sans
  action ;
- **les changements de règles** : quand un conseil déplace un objectif d'un palier, le niveau
  se recalcule sur tout le journal, sans migration de données. Seule contrainte : un identifiant
  d'objectif ne se renomme jamais, puisqu'il est stocké ;
- **les nouveautés sans nouvelle opération** : les preuves, le panier type, le nombre de
  personnes qui maîtrisent un talent s'ajoutent comme des champs facultatifs ou des calculs au
  rejeu ; les anciennes opérations restent valides.

Le serveur ne calcule rien pour l'application : il garde la copie partagée du journal et sert
les fichiers. Une sauvegarde JSON du journal s'exporte depuis l'onglet Foyer.

### Un serveur facultatif

Puisque tout le calcul se fait dans le navigateur, le serveur n'est qu'une copie du journal. La
version publique en tire parti : elle démarre sans serveur, et chaque appareil choisit le sien
(aucun, celui qui sert l'application, ou une adresse Tailscale). Changer de serveur renvoie tout
le journal au nouveau, qui ignore les opérations qu'il connaît déjà.

Une page publique qui parle à un serveur privé demande trois réglages côté serveur : un **jeton**
facultatif sur toutes les routes de l'API (comparé à temps constant), les **origines autorisées**
(CORS), et l'en-tête qui autorise une page publique à appeler une adresse du réseau privé. Il n'y
a pas de comptes : un serveur garde un seul foyer, et Tailscale filtre déjà les appareils.

### Deux moteurs, un seul comportement

Pour fonctionner hors ligne, le moteur de niveaux doit tourner dans le téléphone, donc en
TypeScript. Mais le moteur Python est plus simple à tester et à faire relire. Les deux existent,
et le Python fait foi : un script génère depuis lui des cas de test (foyers, journaux, dates),
que les tests du front rejouent pour vérifier que le moteur TypeScript donne exactement le même
résultat, preuves comprises. Un test échoue si les cas n'ont pas été régénérés après un
changement du catalogue.

### Le contenu hors du code

Les objectifs, les besoins journaliers, le questionnaire, les cartes d'objets, les talents, les
fiches Crise et les repères d'achat vivent dans des fichiers YAML, pas dans le code. Ajouter un
objectif, c'est ajouter une entrée :

```yaml
  - id: eau.exemple
    level: 4                 # palier
    kind: check              # check | skill | stock
    required: true           # false : bonus, ne bloque pas le palier
    contexts: [periurbain, rural]
    revalidate_days: 365     # expire et fait baisser le niveau
    title: …
    why: …
```

Le catalogue est validé au démarrage (références, niveaux, ordre des niveaux d'un objet, aucun
objet qui prouve une compétence, parts du panier à 100 %), et un test vérifie que chaque lieu de
vie garde au moins un objectif requis par palier, pour qu'aucun foyer n'atteigne le sommet sur
des paliers vides.

### Un catalogue relu en conseil

Le catalogue est la partie la plus délicate : un critère mal placé décourage, un contenu faux
peut être dangereux. Je l'ai fait relire par un **conseil de trois agents IA**, chacun avec un
angle : le Pisteur (autonomie en milieu rural), le Tacticien (crise urbaine et logistique) et la
Sentinelle (santé, publics vulnérables, psychologie). Chacun analyse seul, sans connaître l'avis
des autres ; l'agent principal vérifie leurs constats dans le code, mène le débat et rédige une
synthèse que je valide ou non. Onze conseils ont chacun leur compte rendu daté dans le dépôt,
comme les cinq revues du marché du Fourrier.

Quelques corrections qui en sont sorties :

| Constat | Décision |
|---|---|
| Un feu de camp exigé en appartement | Feu et carburant réservés au périurbain et au rural, réchaud sûr en ville |
| Les épreuves physiques bloquaient à vie un foyer avec un membre à mobilité réduite | Une variante adaptée, l'exigence reste pour les autres |
| Le niveau 3 comptait 27 critères requis, dont plusieurs sans rapport avec « tenir 72 h » | Allégé à 19, le reste déplacé au niveau 4 |
| Une formation PSC1 exigée au niveau 3, à réserver des semaines à l'avance | « Gestes qui sauvent » (2 h, gratuit) au niveau 3, PSC1 au niveau 4 |
| Les stocks estimés à l'inscription ne périmaient jamais | Ils périment au bout de six mois s'ils ne sont pas confirmés |
| Des pastilles à l'argent données pour purifier l'eau, un masque FFP2 contre les fumées | Chlore ou dioxyde de chlore pour l'eau ; le FFP2 arrête les particules, ni le CO ni les gaz |
| Des cartes d'armes, d'alcool et de tabac proposées à tous les foyers | Les armes seulement avec le tag correspondant ; alcool, tabac et armes de défense sur demande |
| Une bombe lacrymogène rangée dans la pièce refuge | Déconseillée avec un asthmatique ou un bébé, hors de la pièce de confinement |
| Un talent coché ne disait pas combien de personnes le maîtrisent | On l'indique ; un objectif « chaque adulte » n'est prouvé que si elles sont aussi nombreuses que les adultes |
| Le palier 9 se validait avec le seul talent « Alerter » maîtrisé à deux | Trois marches : gestes de la première minute (palier 5), tous les gestes vitaux (palier 8), exercice sans le référent (palier 9) |
| Rien ne couvrait la sortie d'une voiture prise par l'eau | Un objectif au palier 3 pour les foyers motorisés, un talent, des brise-vitres et une fiche Crise |
| Un logement en coupe proposé pour remplacer les monuments, avec une voiture au palier 7 et un serveur de sauvegarde à la maison | Objets contraires au catalogue (repli à vélo, copie hors du domicile) ; j'ai fini par choisir une tour sobre |

{{< alert icon="triangle-exclamation" >}}
**Limite connue** : ces relectures sont faites par des agents IA, pas par des secouristes, des
médecins ou des juristes. Les fiches de premiers secours reprennent des gestes publics et
renvoient vers les formations officielles (Gestes qui sauvent, PSC1), mais le catalogue n'a pas
été validé par un professionnel. Les repères d'achat sont des repères, pas des recommandations
testées. L'application aide à s'organiser ; elle ne remplace ni une formation ni les consignes
des autorités.
{{< /alert >}}

## La suite

Les conseils ont laissé des chantiers reportés : alléger le niveau 4, suivre les talents membre
par membre, compter vraiment le réseau proche dans la redondance des gestes vitaux, doubler aussi
les savoirs lents (conserves, chauffage au bois), des variantes adaptées pour les talents
physiques (mobilité réduite, grossesse, maladie respiratoire), ordonner les arbres d'un domaine
selon le lieu de vie, dire où apprendre chaque talent,
expliquer dans l'application une redescente de palier due à un changement de règle, et surtout
une **relecture par un secouriste** des fiches de premiers secours et de l'arbre du Soigneur.
D'autres cartes attendent leurs repères d'achat, et les six nouveaux risques déclarables ne
changent pas encore les objectifs proposés.

Le scénario de bout en bout (téléphone et PC, mode avion, synchronisation) démarre désormais son
propre serveur sur une base jetable ; il reste à le faire tourner en intégration continue, où
seuls les tests du front passent aujourd'hui, avant chaque publication sur GitHub Pages. L'application n'a pas encore été
essayée sur iPhone. Restent ensuite les rappels de revalidation et un essai sur un petit serveur
domestique.

## Essayer

Le plus simple est d'ouvrir [la version publique](https://gwils28.github.io/Shelterkwak/) et de
l'installer : rien à configurer, les données restent sur l'appareil. Pour l'héberger chez soi :

```bash
git clone https://github.com/gwils28/Shelterkwak
cd Shelterkwak
make install   # dépendances Python (uv) et Node
make check     # lint, tests, parité des moteurs, build
make run       # l'application sur http://127.0.0.1:8000
```

L'installation sur un téléphone Android, avec Tailscale, est décrite dans `docs/telephone.md`,
et la synchronisation de la version publique avec le PC du foyer dans `docs/hebergement.md`.
