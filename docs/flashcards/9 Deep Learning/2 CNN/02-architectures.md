---
tags: [deep-learning, cnn, architectures]
---
# Architectures profondes

- Comment évolue le **nombre de filtres** avec la profondeur d'un CNN ? :: Il augmente : il y a plus de features complexes que de features simples.
- Comment évolue la **taille de l'image** avec la profondeur d'un CNN ? :: Elle diminue petit à petit.
- Que détectent les **premières couches** d'un CNN, et les dernières ? :: Les premières : des formes simples (traits, bords). Les dernières : des formes complexes.
- Quelle est l'idée d'**Inception** ? :: Appliquer plusieurs tailles de filtres en parallèle, puis concaténer les résultats.
- À quoi servent les filtres **1×1** dans Inception ? :: À contrôler la profondeur, donc le nombre de canaux.
- Quelle est l'idée de **ResNet** ? :: Des connexions résiduelles qui « sautent » des couches.
- Quel est l'intérêt des **connexions résiduelles** ? :: Elles permettent des réseaux bien plus profonds : une couche inutile peut devenir une simple identité.
- Quelle est l'idée de **DenseNet** ? :: Chaque couche reçoit les sorties de toutes les couches précédentes du bloc.
- Qu'est-ce que le **vanishing gradient** ? :: Le gradient devient presque nul dans les premières couches, qui n'apprennent plus.
