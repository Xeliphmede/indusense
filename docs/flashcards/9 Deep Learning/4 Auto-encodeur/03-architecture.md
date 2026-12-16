---
tags: [auto-encodeur, architecture]
---
# Architecture et entraînement

- Quelle couche Keras **agrandit** l'image dans le décodeur ? :: `Conv2DTranspose` (ou `UpSampling2D` suivi de `Conv2D`).
- Comment une `Conv2D` peut-elle **réduire** la taille de l'image ? :: Avec un pas de 2 (`strides=2`), qui divise chaque côté par deux.
- Quelle **activation de sortie** pour des pixels dans $[0, 1]$ ? :: `sigmoid`
- Comment calcule-t-on le **ratio de compression** ? :: Nombre de valeurs en entrée ÷ nombre de valeurs dans le latent.
- Quel est l'intérêt de la perte **SSIM** par rapport à la MSE ? :: Elle compare la structure de l'image : elle est plus sensible aux altérations de texture.
- À quoi sert l'**early stopping** ? :: À arrêter l'entraînement quand la perte de validation ne baisse plus, pour limiter le surapprentissage.

***

Quelle est l'architecture de l'auto-encodeur demandée dans le TP ?
::
- Encodeur : **3 convolutions**
- Décodeur : **3 déconvolutions**
- Sortie : `sigmoid`

Optimiseur Adam, perte MSE (ou SSIM).

***

Que risque-t-on si le ratio de compression est **proche de 1** ?
::
Le modèle apprend une quasi-**identité** : il reconstruit aussi les défauts, et le signal d'anomalie disparaît.

C'est le piège central du TP.

***

Entrée 256×256×3, latent 32×32×128 : quel est le ratio de compression, et qu'en conclure ?
::
$196\,608 \div 131\,072 = 1{,}5$

C'est très faible : la taille de l'image baisse, mais le nombre de filtres compense. Le goulot est **trop large**.

***

Compléter l'appel d'entraînement d'un auto-encodeur :

```python
model.fit(x_train, ???, validation_data=(x_val, ???))
```
::
```python
model.fit(x_train, x_train, validation_data=(x_val, x_val))
```

La cible est l'entrée.
