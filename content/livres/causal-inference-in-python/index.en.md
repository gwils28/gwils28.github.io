---
title: "Causal Inference in Python"
description: "Every estimator coded by hand, then validated on simulations where the true effect is known."
public: "Newcomers to causal inference. Prerequisites: Python programming, basic machine learning and statistics."
# La première figure illustre la carte du livre, les suivantes la fiche.
figures:
  - image: controle-synthetique.webp
    legende: "Synthetic control, chapter 9"
  - image: biais-de-selection.webp
    legende: "With targeting, the naive difference triples the true effect (ch. 2)"
  - image: ponderation.webp
    legende: "After weighting, the groups become comparable again (ch. 5)"
  - image: double-ml.webp
    legende: "Double ML, step by step (ch. 7)"
showEdit: false
---

- An illustrated lesson per chapter, where each concept starts from a business question.
- A Python package, `cip`, with the estimators coded by hand and tested.
- Simulations where the true effect is known, to measure the bias of naive methods.
- Exercises created for this repository, all with solutions: the book has none.
