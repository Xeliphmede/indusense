---
tags: [deep-learning, cnn, resnet, quiz]
---
Pourquoi une **connexion résiduelle** aide-t-elle le gradient à remonter ?
::
Un bloc calcule $y = F(x) + x$. Sa dérivée est :

$$\frac{\partial y}{\partial x} = \frac{\partial F}{\partial x} + 1$$

Le **+1** laisse passer le gradient même si celui de $F$ est presque nul. Sans lui, les petits gradients se multiplient couche après couche et disparaissent.

***

Pourquoi un bloc résiduel **inutile** ne dégrade-t-il pas le réseau ?
::
Il lui suffit d'apprendre $F(x) = 0$, avec des poids proches de 0 : la sortie est alors $x$, c'est-à-dire l'**identité**.

Sans connexion résiduelle, des couches ordinaires devraient apprendre à recopier leur entrée, ce qui est difficile.
