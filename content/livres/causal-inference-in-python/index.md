---
title: "Causal Inference in Python"
description: "Chaque estimateur recodé à la main, puis validé sur des simulations où le vrai effet est connu."
public: "Les personnes qui découvrent l'inférence causale. Prérequis : programmer en Python et connaître les bases du machine learning et des statistiques."
# La première figure illustre la carte du livre, les suivantes la fiche.
figures:
  - image: controle-synthetique.webp
    legende: "Contrôle synthétique, chapitre 9"
  - image: biais-de-selection.webp
    legende: "Avec un ciblage, la différence naïve triple le vrai effet (ch. 2)"
  - image: ponderation.webp
    legende: "Après pondération, les groupes redeviennent comparables (ch. 5)"
  - image: double-ml.webp
    legende: "Le Double ML, étape par étape (ch. 7)"
showEdit: false
---

- Un cours illustré par chapitre, où chaque concept part d'une question métier.
- Un paquet Python, `cip`, avec les estimateurs codés à la main et testés.
- Des simulations où le vrai effet est connu, pour mesurer le biais des méthodes naïves.
- Des exercices créés pour ce dépôt, tous corrigés : le livre n'en propose pas.
