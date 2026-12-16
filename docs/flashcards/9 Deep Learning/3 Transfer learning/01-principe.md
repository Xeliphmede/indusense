---
tags: [deep-learning, transfer-learning]
---
# Transfer learning

- **Transfer learning** ::: Réutiliser un modèle entraîné sur une tâche comme base pour une autre tâche. ^vdcq8ubvh
- Que veut dire « **geler** » (*freeze*) une couche ? :: Rendre ses poids non entraînables : ils ne changent plus. ^bhd4646nz
- Quelles couches **geler** en priorité ? :: Les premières : elles détectent des motifs généraux (bords, textures), utiles à presque toutes les images. ^evvtpivu6
- Avec **beaucoup de données**, faut-il geler plus ou moins de couches ? :: Moins : on peut réentraîner plus de couches. ^i94newvrx
- Pourquoi le transfer learning marche-t-il si bien sur les **images** ? :: Des CNN entraînés sur des millions d'images (ImageNet) ont appris des motifs visuels généraux, réutilisables ailleurs. ^wbkgqwiei

***

Quelles sont les **deux façons** de réutiliser un CNN pré-entraîné ?
::
- **Extraction de features** : réseau entièrement gelé, sa sortie devient l'entrée d'un autre modèle (couches `Dense`, random forest…)
- **Fine-tuning** : geler les premières couches et réentraîner les dernières, avec un petit taux d'apprentissage
^a8nm78jw9
