---
tags: [données, gold]
---
# Gold

- Quelles informations une **feature** peut-elle utiliser ? :: Seulement celles qui sont **disponibles** à l'instant de prédiction t.
- Quand peut-on donner le **label 0** à une ligne ? :: Quand tout l'horizon a été observé sans événement. Sinon le label est « inconnu ».
- Comment découper des données **datées** ? :: Dans l'ordre du temps : train, puis validation, puis test, séparés par un écart au moins égal à l'horizon de la cible.
- Comment découper quand une **même entité** a plusieurs lignes ? :: Par groupes (`GroupKFold`), pour que l'entité ne soit pas à la fois en train et en test.
- Comment découper des lignes **indépendantes** avec une classe rare ? :: Par tirage aléatoire **stratifié**.
- Où peut-on appliquer **SMOTE** ? :: Seulement sur les données d'entraînement ; en validation croisée, sur la partie entraînement de chaque pli.
- Que faut-il essayer **avant SMOTE** pour une classe rare ? :: Pondérer les classes (`class_weight`) et ajuster le seuil de décision.
- Quelle proportion de classes garder en **validation et test** ? :: La vraie proportion, sans rééquilibrage.

***

Quelle phrase résume le **contrat** d'un jeu Gold ?
::
« Pour **[population]**, à **[instant t]**, prédire **[événement]** dans **[horizon H]**, afin de **[décision]**. »

***

Pourquoi mettre les transformations dans un **`Pipeline`** scikit-learn ?
::
Elles s'apprennent sur le **train seul**, puis s'appliquent telles quelles à la validation et au test : pas de fuite.
