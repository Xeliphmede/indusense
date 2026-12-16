---
tags: [robustesse, securite, adversarial]
---
# Attaques adversariales

- Que cherche une **attaque adversariale** ? :: À faire changer la décision du modèle avec une modification minime de l'entrée, souvent invisible à l'œil.
- Une attaque adversariale peut-elle être **physique** ? :: Oui : un autocollant sur un panneau ou un motif sur un vêtement peut tromper un modèle de vision.
- Quelle différence entre attaque **adversariale** et **empoisonnement** ? :: L'attaque adversariale modifie l'entrée au moment de la prédiction. L'empoisonnement modifie les données d'entraînement.
- À quoi sert l'**entraînement adversarial** ? :: À rendre le modèle plus résistant, en lui montrant pendant l'entraînement des exemples attaqués avec leur bonne étiquette.

***

Comment la méthode **FGSM** fabrique-t-elle un exemple adversarial ?
::
$$x' = x + \varepsilon \cdot \text{signe}(\nabla_x L)$$

1. Calculer le gradient de l'erreur par rapport à **l'image**, pas aux poids
2. Garder seulement son signe, pour chaque pixel
3. Ajouter un tout petit pas $\varepsilon$ dans ce sens, qui **augmente** l'erreur

***

Pourquoi une modification **invisible** suffit-elle à tromper un réseau ?
::
Chaque pixel change très peu, mais **tous dans le pire sens**. Sur des milliers de pixels, ces petits effets s'additionnent et font basculer le score.

Un bruit aléatoire de même taille se compense en grande partie : il trompe beaucoup moins.

***

Citer quatre **parades** aux attaques adversariales.
::
- Contrôler l'origine et l'**intégrité** des entrées
- Détecter les entrées **OOD**
- Faire de l'**entraînement adversarial**
- Garder une **supervision humaine** sur les cas importants

Aucune ne suffit seule : on les cumule.
