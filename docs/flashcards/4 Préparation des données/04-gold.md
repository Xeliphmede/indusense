---
tags: [données, gold]
---
# Gold

- Quelles informations une **feature** peut-elle utiliser ? :: Seulement celles qui sont **disponibles** à l'instant de prédiction t. ^rxtwwi2bw
- Quand peut-on donner le **label 0** à une ligne ? :: Quand tout l'horizon a été observé sans événement. Sinon le label est « inconnu ». ^c5ab64u28
- Comment découper des données **datées** ? :: Dans l'ordre du temps : train, puis validation, puis test, séparés par un écart au moins égal à l'horizon de la cible. ^c2gd62u9p
- Comment découper quand une **même entité** a plusieurs lignes ? :: Par groupes (`GroupKFold`), pour que l'entité ne soit pas à la fois en train et en test. ^fag5yeurg
- Comment découper des lignes **indépendantes** avec une classe rare ? :: Par tirage aléatoire **stratifié**. ^dvzwc5dan
- Où peut-on appliquer **SMOTE** ? :: Seulement sur les données d'entraînement ; en validation croisée, sur la partie entraînement de chaque pli. ^t3ktwt6bz
- Que faut-il essayer **avant SMOTE** pour une classe rare ? :: Pondérer les classes (`class_weight`) et ajuster le seuil de décision. ^z83g6ggyt
- Quelle proportion de classes garder en **validation et test** ? :: La vraie proportion, sans rééquilibrage. ^jp9demg72

***

Quelle phrase résume le **contrat** d'un jeu Gold ?
::
« Pour **[population]**, à **[instant t]**, prédire **[événement]** dans **[horizon H]**, afin de **[décision]**. »
^wk3uj6sym

***

Pourquoi mettre les transformations dans un **`Pipeline`** scikit-learn ?
::
Elles s'apprennent sur le **train seul**, puis s'appliquent telles quelles à la validation et au test : pas de fuite.
^xssyvwpfi
