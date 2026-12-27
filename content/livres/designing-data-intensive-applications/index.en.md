---
title: "Designing Data-Intensive Applications"
description: "The mechanisms behind databases and distributed systems coded in Python, then compared with PostgreSQL, Kafka and Redis."
public: "Newcomers to data systems engineering. Prerequisites: Python programming and basic SQL."
# La première figure illustre la carte du livre, les suivantes la fiche.
figures:
  - image: moteur-lsm.webp
    legende: "Architecture of an LSM engine, chapter 4"
  - image: blocage-en-tete-de-file.webp
    legende: "One slow request holds up all the others (ch. 2)"
  - image: contre-pression.webp
    legende: "When the database cannot keep up with a burst of writes (ch. 4)"
  - image: partition-reseau.webp
    legende: "Network partition: writes lost or not, depending on replication (ch. 6)"
showEdit: false
---

- An illustrated lesson per chapter, with architecture diagrams.
- A Python package, `ddia`, that codes the mechanisms of the book: storage, replication, transactions, consensus.
- A network simulator, to replay failures, delays and partitions identically.
- Docker labs on real systems: PostgreSQL, Kafka, Redis and etcd.
- Exercises created for this repository, all with solutions.
