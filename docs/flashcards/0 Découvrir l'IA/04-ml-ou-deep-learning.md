---
tags: [ia, introduction, quiz]
---
# Machine learning ou deep learning ?

- Quelle différence entre **machine learning classique** et **deep learning** pour les features ? :: En ML classique, un humain les construit, puis le modèle prédit. En deep learning, le réseau apprend lui-même à les extraire des données brutes.
- Détecter une tumeur sur une radiographie : **ML classique** ou **deep learning** ? :: Deep learning : dans une image, aucun pixel n'a de sens seul, et les motifs utiles sont trop complexes à décrire à la main.

***

Un tableau donne la surface, le nombre de pièces et le prix d'appartements. On veut prédire le prix. Que représentent une **ligne**, la colonne **surface** et la colonne **prix** ?
::
- Ligne → une **observation** (un appartement)
- Surface → une **feature** (entrée)
- Prix → la **target** (sortie à prédire)

***

En apprentissage supervisé, que donne-t-on à l'algorithme, et qu'obtient-on : à l'**entraînement**, puis à l'**inférence** ?
::
- **Entraînement** : entrées + réponses connues → le modèle (les règles apprises)
- **Inférence** : nouvelles entrées + modèle → des prédictions
