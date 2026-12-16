---
tags: [auto-encodeur, architecture]
---
# Architecture et entraînement

- Quelle couche Keras **agrandit** l'image dans le décodeur ? :: `Conv2DTranspose` (ou `UpSampling2D` suivi de `Conv2D`). ^m4s9we8dw
- Comment une `Conv2D` peut-elle **réduire** la taille de l'image ? :: Avec un pas de 2 (`strides=2`, `padding="same"`), qui divise la hauteur et la largeur par deux. ^d6exww5r3
- Quelle **activation de sortie** pour des pixels dans $[0, 1]$ ? :: `sigmoid` ^a3w7pnpj3
- Comment calcule-t-on le **ratio de compression** ? :: Nombre de valeurs en entrée ÷ nombre de valeurs dans le latent. ^d2v69296r
- Quel est l'intérêt de la perte **SSIM** par rapport à la MSE ? :: Elle compare la luminance, le contraste et la structure de petites zones, au lieu de pixels isolés : elle est plus sensible aux textures. ^a6txrrag8
- À quoi sert l'**early stopping** ? :: À arrêter l'entraînement quand la perte de validation ne baisse plus, pour limiter le surapprentissage. ^nq8d6eukf

***

Quelle est l'architecture typique d'un auto-encodeur **convolutif** ?
::
- **Encodeur** : des convolutions qui réduisent la taille de l'image
- **Goulot** : le code latent
- **Décodeur** : des **convolutions transposées** qui retrouvent la taille d'origine
- **Sortie** : `sigmoid` si les pixels sont dans $[0, 1]$

« Déconvolution » est un abus de langage courant pour convolution transposée.
^mhphce5hm

***

Que risque-t-on si le ratio de compression est **proche de 1** ?
::
Le modèle peut apprendre une quasi-**identité** : il reconstruit aussi les anomalies, et leur erreur ne ressort plus.
^k32fj2jga

***

Entrée 256×256×3, latent 32×32×128 : quel est le ratio de compression, et qu'en conclure ?
::
$196\,608 \div 131\,072 = 1{,}5$

C'est très faible : la hauteur et la largeur baissent, mais le nombre de canaux compense. Le goulot est probablement **trop large**.
^eierrajeg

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
^c3web93de
