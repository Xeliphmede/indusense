# Auto-encodeur

## En une phrase

Un auto-encodeur est un réseau de neurones qui apprend à **recopier son entrée** en passant par un **goulot
d'étranglement**. Comme il ne peut pas tout garder, il est obligé d'apprendre l'essentiel.

## Le principe

```
 entrée x  ──►  ENCODEUR  ──►  code z  ──►  DÉCODEUR  ──►  reconstruction x̂
 (image)        compresse      (goulot,      décompresse     (copie de x)
                               petit)
```

- **Encodeur** : réduit l'entrée à un petit vecteur, le **code** (on parle aussi d'**espace latent**).
- **Goulot** : le code est plus petit que l'entrée. C'est la contrainte qui force à résumer.
- **Décodeur** : reconstruit l'entrée à partir du code.
- **Erreur de reconstruction** : l'écart entre `x` et `x̂`, par exemple la moyenne des `(x − x̂)²` (MSE).
  L'entraînement cherche à la rendre la plus petite possible.

Il n'y a **pas d'étiquette** : la cible, c'est l'entrée elle-même. C'est de l'apprentissage **non supervisé** (ou
« auto-supervisé »).

**Analogie** : résumer un livre en 10 lignes, puis réécrire le livre à partir du résumé. Pour les livres du genre
qu'on connaît, ça marche bien. Pour un livre d'un genre jamais lu, la réécriture est mauvaise.

## Pourquoi l'utiliser

| Usage | Idée |
|---|---|
| **Détection d'anomalies** | On l'entraîne seulement sur des exemples **normaux**. Il reconstruit bien le normal, mal l'inhabituel. Une erreur forte signale une anomalie. |
| **Réduction de dimension** | Le code `z` est un résumé compact des données (une version non linéaire de l'ACP). |
| **Débruitage** | On lui donne une entrée bruitée et on lui demande l'entrée propre. |
| **Extraction de features** | L'encodeur, une fois entraîné, sert d'entrée à un autre modèle. |
| **Génération** | La variante *variationnelle* (VAE) permet de créer de nouveaux exemples. |

Son grand atout en détection d'anomalies : **aucune anomalie étiquetée n'est nécessaire**. C'est précieux quand les
défauts sont rares, variés ou coûteux à annoter.

## La détection d'anomalies, pas à pas

1. **Entraîner** sur des données normales uniquement.
2. **Mesurer** l'erreur de reconstruction de chaque nouvel exemple.
3. **Fixer un seuil** sur une validation qui ne contient que du normal. Par exemple, le 95ᵉ ou le 99ᵉ percentile des
   erreurs : on accepte 1 à 5 % de fausses alertes.
4. **Décider** : erreur supérieure au seuil, donc anomalie.
5. **Localiser** (pour les images) : la carte `|x − x̂|` pixel par pixel montre *où* la reconstruction échoue.

```
 erreur ▲
        │                         ▲▲  ▲   anomalies
 seuil ─┼───────────────────────────────────────
        │  ●●●●●●●●●●●●●●●●●●            normaux
        └──────────────────────────────────────►
```

## Comment le construire (images)

On utilise un **auto-encodeur convolutif** (CNN) :

- **Encodeur** : des couches `Conv2D` qui réduisent la taille de l'image (pas de 2, ou `MaxPooling`) et augmentent le
  nombre de filtres. Par exemple 256 → 128 → 64 → 32 pixels de côté.
- **Décodeur** : le miroir de l'encodeur, avec `Conv2DTranspose` ou `UpSampling2D` + `Conv2D`, pour revenir à la taille
  d'origine.
- **Sortie** : `sigmoid` si les pixels sont normalisés dans `[0, 1]`.
- **Perte** : MSE ou MAE ; SSIM (similarité de structure) pour être moins sensible au flou.
- **Entraînement** : optimiseur Adam, arrêt précoce (*early stopping*) sur la perte de validation.

```python
from tensorflow import keras
from tensorflow.keras import layers

inputs = keras.Input(shape=(256, 256, 3))
x = layers.Conv2D(32, 3, strides=2, padding="same", activation="relu")(inputs)   # 128
x = layers.Conv2D(64, 3, strides=2, padding="same", activation="relu")(x)        # 64
code = layers.Conv2D(128, 3, strides=2, padding="same", activation="relu")(x)    # 32 : goulot
x = layers.Conv2DTranspose(64, 3, strides=2, padding="same", activation="relu")(code)
x = layers.Conv2DTranspose(32, 3, strides=2, padding="same", activation="relu")(x)
outputs = layers.Conv2DTranspose(3, 3, strides=2, padding="same", activation="sigmoid")(x)

model = keras.Model(inputs, outputs)
model.compile(optimizer="adam", loss="mse")
model.fit(x_train, x_train, validation_data=(x_val, x_val), epochs=50,   # cible = entrée
          callbacks=[keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True)])

errors = ((x_test - model.predict(x_test)) ** 2).mean(axis=(1, 2, 3))   # une erreur par image
```

### Les réglages qui comptent

| Réglage | Trop petit | Trop grand |
|---|---|---|
| **Taille du goulot** | reconstruction floue, tout paraît anormal | il recopie tout, anomalies comprises |
| **Profondeur / filtres** | ne capte pas les détails | apprend même l'inhabituel, et s'entraîne lentement |
| **Époques** | sous-apprentissage | surapprentissage (à surveiller sur la validation) |

## Comment l'évaluer

- **Score par exemple** : l'erreur de reconstruction (moyenne, ou **maximum** de la carte d'erreur pour les petits
  défauts).
- **AUROC** : capacité à classer les anomalies au-dessus des normaux, sans choisir de seuil.
- **Précision et rappel au seuil choisi** : combien de fausses alertes, combien de défauts manqués.
- **Localisation (images)** : comparer la carte d'erreur au masque de vérité terrain (AUROC pixel).
- **À l'œil** : afficher original, reconstruction et carte d'erreur côte à côte.

## Les pièges

1. **Il reconstruit trop bien, même les anomalies.** Un réseau trop puissant, ou un goulot trop large, apprend à tout
   recopier. Vérifier que l'erreur des anomalies est vraiment plus haute que celle des normaux.
2. **Il reconstruit trop mal.** Avec un goulot trop étroit, tout est flou, et l'erreur est forte partout. Les vrais
   défauts se noient dans ce bruit.
3. **Le flou de la MSE.** La MSE pousse vers des images floues. L'erreur se concentre alors sur les contours et les
   textures fines, ce qui crée des fausses alertes. Essayer MAE, SSIM, ou une combinaison.
4. **Les petits défauts disparaissent dans la moyenne.** Une rayure fine pèse peu dans l'erreur moyenne de l'image.
   Utiliser le maximum, ou un percentile élevé, de la carte d'erreur.
5. **Des anomalies dans les données d'entraînement.** Le modèle les apprend comme normales. Nettoyer le jeu
   d'entraînement.
6. **Un seuil choisi sur le test.** C'est une fuite : le score devient optimiste. Le seuil se fixe sur une validation
   **normale**, séparée de l'entraînement.
7. **Une augmentation qui imite une anomalie.** Si on montre au modèle une transformation qui ressemble à un défaut, il
   apprend que ce défaut est normal. N'augmenter qu'avec des variations réalistes du normal.
8. **Des variations normales jamais vues.** Un éclairage, une position ou un fond nouveaux font monter l'erreur, et
   produisent des fausses alertes. Couvrir ces variations dans l'entraînement.
9. **Une normalisation incohérente.** Il faut le même prétraitement à l'entraînement et en production, et des données
   dans `[0, 1]` si la sortie est une `sigmoid`.
10. **Une métrique trompeuse.** Avec peu d'anomalies, l'accuracy est élevée même si le modèle ne détecte rien.
    Préférer AUROC, précision et rappel.

## Variantes

| Variante | Particularité |
|---|---|
| **Débruitant** (DAE) | apprend à retirer un bruit ajouté à l'entrée : plus robuste |
| **Parcimonieux** (*sparse*) | force la plupart des neurones du code à rester éteints |
| **Variationnel** (VAE) | le code est une distribution : on peut générer de nouveaux exemples |
| **Convolutif** | encodeur et décodeur en convolutions : adapté aux images |

**Bon à savoir** : un auto-encodeur **linéaire** entraîné en MSE retrouve l'ACP. En détection d'anomalies sur images,
l'auto-encodeur est une **référence pédagogique** (*baseline*). Des méthodes plus récentes, fondées sur des réseaux
pré-entraînés (PatchCore, PaDiM), font souvent mieux.

## À retenir

- Un auto-encodeur apprend à **recopier** à travers un **goulot** : il garde l'essentiel.
- Entraîné sur du **normal**, il reconstruit mal l'**inhabituel** : l'erreur devient un score d'anomalie.
- Pas besoin d'anomalies étiquetées, mais il faut un **seuil** fixé sur une **validation normale**.
- Tout se joue dans l'équilibre du goulot : ni trop large (il recopie tout), ni trop étroit (il floute tout).
- On évalue avec AUROC, précision et rappel, et une carte d'erreur pour **localiser**.
