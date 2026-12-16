---
tags: [sprint-2, shap]
---
# SHAP

- Qu'est-ce qu'une **valeur SHAP** ? :: La contribution d'une feature à **une** prédiction, par rapport à la prédiction moyenne.
- De quelle théorie vient **SHAP** ? :: De la théorie des jeux (**valeurs de Shapley**) : la contribution d'une feature est moyennée sur toutes les combinaisons des autres features.
- Qu'est-ce que la **valeur de base** dans SHAP ? :: La prédiction moyenne du modèle sur un jeu de données de référence.
- À quelle question répond le **summary plot** ? :: Globalement, quelles features comptent, et dans quel sens ?
- À quelle question répond le **waterfall** ? :: Pourquoi **cette** prédiction, pour cette observation ?
- SHAP montre-t-il la **cause** d'un phénomène ? :: Non : il montre ce que le modèle utilise pour prédire, pas ce qui cause le phénomène.
- Une seule feature explique presque tout : que **soupçonner** ? :: Une fuite de données.
- Que devient la valeur SHAP de deux features **corrélées** ? :: La contribution peut se répartir entre elles : chacune paraît alors moins importante qu'elle ne l'est.
- Comment prouver une **causalité**, puisque SHAP ne le fait pas ? :: Par l'expérimentation, par exemple un test A/B.
- Summary plot : que représente la **couleur** d'un point ? :: La valeur de la feature, basse ou haute.
- Summary plot : que représente la **position horizontale** d'un point ? :: Son effet sur la prédiction, c'est-à-dire sa valeur SHAP.

***

Comment SHAP **décompose-t-il** une prédiction ?
::
Prédiction = valeur de base + somme des contributions des features

Contribution positive : elle **augmente** la prédiction. Négative : elle la **diminue**.

En classification, cette somme est souvent exprimée en *log-odds*, pas en probabilité.

***

Quel **explainer** SHAP choisir selon le modèle ?
::
- **Tree** : modèles à base d'arbres, calcul exact et rapide
- **Kernel** : n'importe quel modèle, mais approché et lent
- **Deep** : réseaux de neurones, approché

***

Citer quatre raisons d'**expliquer** un modèle.
::
- **Confiance** : l'utilisateur comprend la prédiction avant d'agir
- **Débogage** : repérer une fuite ou un biais
- **Conformité** : RGPD, AI Act
- **Amélioration** : voir quelles features manquent ou n'apportent rien

***

Comment présenter `shap[taux_endettement] = +0,42` à un **non-spécialiste** ?
::
Avec des mots métier, la valeur réelle de la feature et sans le score brut :

« Votre taux d'endettement (45 %) est le facteur qui a le plus pesé dans ce refus de crédit. »
