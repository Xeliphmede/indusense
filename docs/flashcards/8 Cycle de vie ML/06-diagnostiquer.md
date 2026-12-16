---
tags: [cycle-de-vie, diagnostic, cas, quiz]
---
# Diagnostiquer un modèle

- F1 de **0,99 sur le train** et de **0,62 sur le test** : quel diagnostic ? :: Un **surapprentissage** : le modèle a appris le bruit du train et généralise mal.
- F1 de **0,61 sur le train** et de **0,60 sur le test** : quel diagnostic ? :: Probablement un **sous-apprentissage** : le modèle est trop simple, ou les features n'apportent pas assez d'information.

***

Score **excellent sur le test, décevant en production** : que soupçonner ?
::
- Une **fuite de données** : une feature est inconnue au moment réel de la prédiction
- Un découpage **aléatoire** de données datées : le modèle a vu le futur
- Un **prétraitement différent** en production
- Une **dérive** : les données ont changé depuis l'entraînement

***

Une feature écrase toutes les autres dans SHAP et l'AUC atteint **0,99**. Comment vérifier qu'il n'y a pas de fuite ?
::
1. Demander **quand** cette valeur est connue : avant ou après l'événement à prédire ?
2. Vérifier qu'elle n'est pas calculée à partir de la **cible**
3. Réentraîner **sans elle** et comparer
4. Tester sur une période plus récente

***

SHAP montre que le **nombre de visites chez le médecin** pousse la prédiction vers « malade ». Faut-il réduire les visites ?
::
Non : SHAP montre une **corrélation** apprise par le modèle, pas une cause.

Une santé fragile explique à la fois les visites et la maladie : c'est un **facteur de confusion**.

***

Six mois après sa mise en service, un modèle de recommandation **perd en performance** car les habitudes des clients ont changé. Que faire ?
::
C'est l'étape **Surveiller** du cycle de vie :
1. Confirmer la **dérive** (données d'entrée, performance)
2. **Réentraîner** sur des données récentes
3. Comparer au modèle en service avant de le remplacer

***

Un réglage poussé gagne **+0,005 de PR-AUC** pour **10 fois plus de CO₂**. Que décider ?
::
Garder la version sobre, sauf si ce gain a une vraie valeur pour le métier.

On raisonne en **coût par point de performance**. Il faut aussi vérifier que le gain dépasse l'écart-type de la validation croisée : sinon, c'est peut-être du bruit.

***

Dans MLflow, comment enregistrer : le **learning rate**, le **F1**, une **image** de matrice de confusion, le nom de l'**auteur** ?
::
- Learning rate → **param** (`log_param`)
- F1 → **metric** (`log_metric`)
- Image → **artifact** (`log_artifact`)
- Auteur → **tag** (`set_tag`)

***

Que signifiaient les quatre anciens **stages** du Model Registry de MLflow ?
::
- **None** : version enregistrée, sans statut
- **Staging** : candidat validé, en test
- **Production** : en service
- **Archived** : retiré, gardé pour l'historique

On les croise encore, mais ils sont **dépréciés** : on utilise maintenant des alias, comme `@champion`.
