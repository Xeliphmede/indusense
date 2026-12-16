---
tags: [auto-encodeur, variantes, fonctionnement]
---
# Comment fonctionnent les variantes

- Quelle différence entre un auto-encodeur et une **ACP** pour réduire la dimension ? :: L'ACP ne fait que des combinaisons linéaires. L'auto-encodeur, avec ses activations, peut apprendre une compression **non linéaire**.
- Comment utiliser un auto-encodeur pour l'**extraction de features** ? :: Après l'entraînement, on garde l'encodeur seul : son code latent devient l'entrée d'un autre modèle.
- Quelle idée derrière **MemAE** ? :: Le décodeur reconstruit à partir de codes normaux gardés en mémoire : une anomalie est donc reconstruite comme du normal, et son erreur ressort.

***

Comment entraîne-t-on un auto-encodeur **débruitant**, et à quoi sert-il ?
::
1. On ajoute du bruit à l'entrée $x$
2. Le réseau reçoit la version bruitée
3. La perte compare sa sortie à l'entrée **propre** $x$

Il sert à retirer du bruit, et il ne peut pas se contenter de recopier : ses features sont plus robustes.

***

Comment fonctionne un auto-encodeur **variationnel** (VAE) ?
::
1. L'encodeur donne une moyenne $\mu$ et un écart-type $\sigma$
2. On tire un code $z = \mu + \sigma \times \varepsilon$, avec $\varepsilon$ aléatoire (loi normale)
3. Le décodeur reconstruit à partir de $z$

La perte additionne l'erreur de **reconstruction** et la **divergence KL**, qui garde les codes proches d'une loi normale. On peut donc y tirer de nouveaux codes.

***

Comment **PatchCore** détecte-t-il une anomalie ?
::
1. Un CNN pré-entraîné extrait les features de petites zones d'images **normales**
2. On garde un échantillon représentatif en **mémoire**
3. Pour une nouvelle image, on mesure la distance de chaque zone à sa plus proche voisine en mémoire
4. Une grande distance signale une anomalie

***

Quelle différence entre **PaDiM** et **PatchCore** ?
::
Les deux partent des features d'un CNN pré-entraîné.

- **PaDiM** : résume le normal par une **loi gaussienne par position** de l'image, et mesure une distance de Mahalanobis. Il suppose des images alignées
- **PatchCore** : garde une **mémoire** de features et cherche la plus proche voisine, quelle que soit la position

***

Comment fonctionne une méthode **Student-Teacher** pour les anomalies ?
::
1. Le **teacher** est un réseau pré-entraîné, figé
2. Le **student** apprend à imiter ses features, sur des images normales seulement
3. Face à une anomalie, le student imite mal : l'**écart** entre les deux sert de score
