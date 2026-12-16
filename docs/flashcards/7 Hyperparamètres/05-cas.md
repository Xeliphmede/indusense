---
tags: [hyperparametres, cas, quiz]
---
On garde les hyperparamètres qui donnent le meilleur score sur le **test**. Pourquoi ce score est-il trop optimiste ?
::
Parmi beaucoup d'essais, le meilleur doit une part de son score à la **chance** : ses réglages conviennent aux particularités de ce test.

Le test a servi à choisir, il n'est plus indépendant. On choisit sur la validation, et on garde le test pour la fin.

***

Que font la **grille**, la **random search** et **TPE** des résultats des essais passés ?
::
- **Grille** : rien, elle teste toutes les combinaisons prévues
- **Random search** : rien, chaque tirage est indépendant
- **TPE** : il s'en sert pour proposer des réglages proches des meilleurs essais
