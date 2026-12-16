---
tags: [auto-encodeur, évaluation]
---
# Évaluation

- Que mesure l'**AUROC** ? :: La capacité à donner un score plus élevé aux anomalies qu'aux normaux, **sans choisir de seuil**.
- Que vaut l'AUROC d'un modèle qui répond **au hasard** ? :: 0,5 (1 pour un modèle parfait).
- Que montre la **heatmap** d'erreur $\lvert x - \hat{x} \rvert$ ? :: **Où** la reconstruction échoue, donc où se trouve probablement le défaut.
- Pourquoi l'**accuracy** est-elle trompeuse avec peu d'anomalies ? :: Un modèle qui répond toujours « normal » obtient un score élevé sans rien détecter.

***

Quelle différence entre AUROC **niveau image** et AUROC **niveau pixel** ?
::
- **Image** : la pièce est-elle défectueuse ?
- **Pixel** : le défaut est-il bien localisé ? (comparaison avec le masque de vérité terrain)

***

Quelles quatre images afficher côte à côte pour juger un résultat à l'œil ?
::
Original, reconstruction, heatmap, masque de vérité terrain.
