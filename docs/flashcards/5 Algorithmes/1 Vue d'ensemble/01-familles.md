---
tags: [algorithmes, familles]
---
# Familles et problèmes

- Apprentissage **supervisé** ::: Les données contiennent la réponse attendue (l'étiquette). ^pgve7t5g2
- Apprentissage **non supervisé** ::: Les données n'ont pas d'étiquette : on découvre une structure. ^ppyyqa2aj
- Apprentissage **par renforcement** ::: Un agent apprend par essais et erreurs à choisir les actions qui maximisent sa récompense cumulée. ^bkbfav7tw
- Différence entre **régression** et **classification** ? :: La régression prédit une valeur numérique, la classification une classe parmi une liste connue. ^h9uvjhspj
- Différence entre **classification** et **clustering** ? :: Classification : les classes sont connues d'avance. Clustering : les groupes sont découverts. ^gp9xuef7d
- Différence entre **k-NN** et **K-means** ? :: k-NN : supervisé, k **voisins**. K-means : non supervisé, K **groupes**. ^fsyf2xz8n
- Quels modèles n'ont **pas besoin de normalisation** ? :: Ceux à base d'arbres : decision tree, random forest, gradient boosting. ^m4x39r89u
- Pourquoi **normaliser** avant k-NN, SVM ou K-means ? :: Ils comparent les points par des distances ou des produits scalaires : une variable à grande échelle écraserait les autres. ^qhqftmxhv

***

Quel algorithme essayer en premier sur des **données en tableau** ?
::
- Une baseline simple : régression linéaire ou logistique
- **Random forest**, bon « par défaut »
- **Gradient boosting** pour viser la meilleure performance
^nqrw2njym
