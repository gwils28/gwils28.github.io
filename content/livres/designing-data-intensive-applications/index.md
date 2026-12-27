---
title: "Designing Data-Intensive Applications"
description: "Les mécanismes des bases de données et des systèmes distribués recodés en Python, puis confrontés à PostgreSQL, Kafka et Redis."
public: "Les personnes qui découvrent l'ingénierie des systèmes de données. Prérequis : programmer en Python et connaître les bases de SQL."
# La première figure illustre la carte du livre, les suivantes la fiche.
figures:
  - image: moteur-lsm.webp
    legende: "Architecture d'un moteur LSM, chapitre 4"
  - image: blocage-en-tete-de-file.webp
    legende: "Une requête lente bloque toutes les suivantes (ch. 2)"
  - image: contre-pression.webp
    legende: "Quand la base ne suit plus une rafale d'écritures (ch. 4)"
  - image: partition-reseau.webp
    legende: "Coupure réseau : écritures perdues ou non selon la réplication (ch. 6)"
showEdit: false
---

- Un cours illustré par chapitre, avec des diagrammes d'architecture.
- Un paquet Python, `ddia`, qui recode les mécanismes du livre : stockage, réplication, transactions, consensus.
- Un simulateur de réseau, pour rejouer pannes, retards et coupures à l'identique.
- Des labs Docker sur de vrais systèmes : PostgreSQL, Kafka, Redis et etcd.
- Des exercices créés pour ce dépôt, tous corrigés.
