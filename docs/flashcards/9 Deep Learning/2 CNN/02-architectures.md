---
tags: [deep-learning, cnn, architectures]
---
# Architectures profondes

- Comment évolue le **nombre de filtres** avec la profondeur d'un CNN ? :: Il augmente en général : les motifs complexes, combinaisons des motifs simples, sont plus nombreux. ^jeswjez9v
- Comment évolue la **taille des feature maps** avec la profondeur d'un CNN ? :: Leur hauteur et leur largeur diminuent, par pooling ou par un pas (*stride*) de 2. ^r56gbdc78
- Que détectent les **premières couches** d'un CNN, et les dernières ? :: Les premières : des formes simples (traits, bords). Les dernières : des formes complexes. ^rtuhwrwmn
- Quelle est l'idée d'**Inception** ? :: Appliquer plusieurs tailles de filtres en parallèle, puis concaténer les résultats. ^c98t7ryvv
- À quoi servent les filtres **1×1** dans Inception ? :: À réduire le nombre de canaux avant les convolutions plus coûteuses (3×3, 5×5). ^wsv4m5ase
- Quelle est l'idée de **ResNet** ? :: Des connexions résiduelles : l'entrée d'un bloc est ajoutée à sa sortie, $y = F(x) + x$. ^ue3badmuq
- Quel est l'intérêt des **connexions résiduelles** ? :: Elles permettent des réseaux bien plus profonds : le gradient circule mieux et un bloc inutile peut se réduire à l'identité. ^v4fp4vw4j
- Quelle est l'idée de **DenseNet** ? :: Chaque couche reçoit, concaténées, les sorties de toutes les couches précédentes du bloc. ^ddi6xt3d7
- Qu'est-ce que le **vanishing gradient** ? :: Le gradient rétrécit en remontant le réseau : les premières couches n'apprennent presque plus. ^z98fipc7n
