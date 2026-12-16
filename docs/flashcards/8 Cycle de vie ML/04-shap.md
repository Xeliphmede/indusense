---
tags: [sprint-2, shap]
---
# SHAP

- Qu'est-ce qu'une **valeur SHAP** ? :: La contribution d'une feature à **une** prédiction.
- De quelle théorie vient **SHAP** ? :: De la théorie des jeux : chaque feature reçoit sa part équitable de la prédiction.
- Qu'est-ce que la **valeur de base** dans SHAP ? :: La prédiction moyenne du modèle.
- À quelle question répond le **summary plot** ? :: Globalement, quelles features comptent, et dans quel sens ?
- À quelle question répond le **waterfall** ? :: Pourquoi **cette** prédiction, pour cette observation ?
- SHAP montre-t-il la **cause** d'une panne ? :: Non : il montre ce que le modèle utilise, pas ce qui cause le phénomène.
- Une seule feature explique presque tout : que **soupçonner** ? :: Une fuite de données.
- Que devient la valeur SHAP de deux features **corrélées** ? :: Leur contribution se répartit entre elles.
- Comment prouver une **causalité**, puisque SHAP ne le fait pas ? :: Par l'expérimentation, par exemple un test A/B.
- Summary plot : que représente la **couleur** d'un point ? :: La valeur de la feature, basse ou haute.
- Summary plot : que représente la **position horizontale** d'un point ? :: Son effet sur la prédiction, c'est-à-dire sa valeur SHAP.

***

Comment SHAP **décompose-t-il** une prédiction ?
::
Prédiction = valeur de base + somme des contributions des features

Contribution positive : elle pousse vers la panne. Négative : vers le sain.

***

Quel **explainer** SHAP choisir selon le modèle ?
::
- **Tree** : modèles à base d'arbres, exact et rapide
- **Kernel** : tout modèle, mais lent
- **Deep** : réseaux de neurones, approché

***

Citer quatre raisons d'**expliquer** un modèle.
::
- **Confiance** : l'opérateur agit sur une alerte qu'il comprend
- **Débogage** : repérer une fuite ou un biais
- **Conformité** : RGPD, AI Act
- **Amélioration** : voir où le signal manque

***

Comment présenter `shap[pression] = +0,42` à un **opérateur** ?
::
Avec des mots métier et une action :

« La pression (5,8 bar, +38 % par rapport à la normale) est le facteur principal. Inspection dans les 4 h. »
