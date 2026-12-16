---
tags: [données, gold]
---
# Gold

- Quelles informations une **feature** peut-elle utiliser ? :: Seulement celles connues **avant** l'instant de décision t.
- Quand peut-on donner le **label 0** à une ligne ? :: Quand tout l'horizon a été observé sans événement. Sinon le label est « inconnu ».
- Comment découper des données **datées** ? :: Train, puis validation, puis test dans le temps, avec un écart d'au moins l'horizon entre eux.
- Comment découper quand une **même entité** a plusieurs lignes ? :: Par groupes (`GroupKFold`), pour que l'entité ne soit pas à la fois en train et en test.
- Comment découper des lignes **indépendantes** avec une classe rare ? :: Par tirage aléatoire **stratifié**.
- Où peut-on appliquer **SMOTE** ? :: Seulement sur le train, à l'intérieur de chaque pli.
- Que faut-il essayer **avant SMOTE** pour une classe rare ? :: `class_weight` et le choix du seuil.
- Quelle proportion de classes garder en **validation et test** ? :: La vraie proportion, sans rééquilibrage.

***

Quelle phrase résume le **contrat** d'un jeu Gold ?
::
« Pour **[population]**, à **[instant t]**, prédire **[événement]** dans **[horizon H]**, afin de **[décision]**. »

***

Pourquoi mettre les transformations dans un **`Pipeline`** scikit-learn ?
::
Elles s'apprennent sur le **train seul**, puis s'appliquent telles quelles à la validation et au test : pas de fuite.
