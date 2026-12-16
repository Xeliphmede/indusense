---
tags: [deep-learning, auto-encodeur, patchcore, cas, quiz]
---
# PatchCore en détail, et cas pratiques

- Que veut dire « **entraîner** » PatchCore ? :: Remplir sa **mémoire** (*memory bank*) avec les features d'images normales. Aucun poids n'est modifié.
- Comment PatchCore donne-t-il un **score à l'image entière** ? :: À partir de sa zone la plus anormale : la plus grande distance à la mémoire parmi toutes les zones. Une petite anomalie n'est donc pas noyée dans une moyenne.
- Le **99ᵉ centile** est-il un score d'anomalie ? :: Non, c'est une **règle pour fixer le seuil**. Elle s'applique à un score, comme la MSE, la SSIM ou une distance.
- Plusieurs photos montrent le **même objet** : comment les répartir entre train et test ? :: Toutes dans le même jeu. Sinon, le modèle est testé sur un objet déjà vu, et le score est trop optimiste.

***

Qu'est-ce qui distingue **PatchCore** d'un **auto-encodeur** ?
::
| | Auto-encodeur | PatchCore |
|---|---|---|
| Entraînement | oui, des poids | non, une mémoire |
| Réseau | appris sur le normal | pré-entraîné, gelé |
| Score | erreur de reconstruction | distance au plus proche voisin |
| Coût caché | réglages (goulot, perte) | mémoire et recherche de voisins |

Les deux n'ont besoin que d'images **normales**.

***

À quoi sert le **coreset** dans PatchCore, et comment est-il choisi ?
::
À ne garder qu'une petite part de la mémoire (1 à 10 %, par exemple), pour chercher plus vite sans perdre en variété.

Sélection **gloutonne** :
1. Partir d'un vecteur
2. Ajouter le vecteur **le plus éloigné** de ceux déjà choisis
3. Recommencer jusqu'à la taille voulue

Un tirage au hasard oublierait plus facilement les aspects normaux mais rares.

***

Pourquoi PatchCore utilise-t-il les couches **intermédiaires** du CNN pré-entraîné ?
::
- **Premières couches** : trop simples (bords, couleurs)
- **Dernières couches** : trop liées aux classes d'ImageNet, et trop grossières pour localiser
- **Couches intermédiaires** : des motifs assez riches, avec une position encore précise

***

On a 200 images **normales** de validation. Combien dépassent un seuil au **99ᵉ**, puis au **95ᵉ centile** ?
::
- 99ᵉ centile → environ **2** images (1 %)
- 95ᵉ centile → environ **10** images (5 %)

Un centile plus bas détecte plus d'anomalies, mais lance plus de fausses alertes.

Avec si peu d'images, le 99ᵉ centile dépend de 2 ou 3 valeurs : il est peu **stable**.

***

L'**éclairage** varie un peu d'une photo à l'autre et le score MSE lance de fausses alertes. Quel score essayer, et pourquoi ?
::
La **SSIM**.

Exemple : toute une zone passe de 0,5 à 0,6 de luminosité moyenne, sans autre changement.
- **MSE** : chaque pixel a un écart de 0,1, donc l'erreur monte partout
- **SSIM** : contraste et structure sont intacts, et le terme de luminance reste à environ 0,98

Limite : dans les zones très **sombres**, le même écart fait nettement baisser la SSIM.

***

Beaucoup d'images normales, **très peu d'anomalies** étiquetées : dans quel jeu mettre ces anomalies ?
::
Jamais dans l'entraînement : le modèle doit apprendre le **normal**.
- **Test** : la plus grande part, pour mesurer la détection
- **Validation** : quelques-unes, si on s'en sert pour choisir le modèle ou le seuil

Une même anomalie ne sert jamais aux deux.
