---
tags: [deep-learning, transfer-learning]
---
# Transfer learning

- **Transfer learning** ::: Réutiliser un réseau déjà entraîné sur une autre tâche.
- Que veut dire « **geler** » (*freeze*) une couche ? :: Rendre ses poids non entraînables : ils ne changent plus.
- Quelles couches **geler** en priorité ? :: Les premières, car elles détectent des formes simples, utiles à toutes les images.
- Avec **beaucoup de données**, faut-il geler plus ou moins de couches ? :: Moins : on peut réentraîner plus de couches.
- Pourquoi le transfer learning marche-t-il si bien sur les **images** ? :: De nombreux CNN ont déjà été entraînés sur des millions d'images labellisées.

***

Quelles sont les **deux façons** de réutiliser un CNN pré-entraîné ?
::
- **Encodeur** : la sortie d'une couche cachée devient l'entrée d'un autre modèle (réseau, random forest, boosting…)
- **Point de départ** : geler les premières couches, réentraîner les dernières
