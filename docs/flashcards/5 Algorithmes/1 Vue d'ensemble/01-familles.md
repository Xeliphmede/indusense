---
tags: [algorithmes, familles]
---
# Familles et problèmes

- Apprentissage **supervisé** ::: Les données contiennent la réponse attendue (l'étiquette).
- Apprentissage **non supervisé** ::: Les données n'ont pas d'étiquette : on découvre une structure.
- Apprentissage **par renforcement** ::: Un agent apprend par essais et erreurs à choisir les actions qui maximisent sa récompense cumulée.
- Différence entre **régression** et **classification** ? :: La régression prédit une valeur numérique, la classification une classe parmi une liste connue.
- Différence entre **classification** et **clustering** ? :: Classification : les classes sont connues d'avance. Clustering : les groupes sont découverts.
- Différence entre **k-NN** et **K-means** ? :: k-NN : supervisé, k **voisins**. K-means : non supervisé, K **groupes**.
- Quels modèles n'ont **pas besoin de normalisation** ? :: Ceux à base d'arbres : decision tree, random forest, gradient boosting.
- Pourquoi **normaliser** avant k-NN, SVM ou K-means ? :: Ils comparent les points par des distances ou des produits scalaires : une variable à grande échelle écraserait les autres.

***

Quel algorithme essayer en premier sur des **données en tableau** ?
::
- Une baseline simple : régression linéaire ou logistique
- **Random forest**, bon « par défaut »
- **Gradient boosting** pour viser la meilleure performance
