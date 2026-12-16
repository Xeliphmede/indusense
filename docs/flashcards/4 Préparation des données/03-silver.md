---
tags: [données, silver]
---
# Silver

- Une conversion de type échoue en Silver : quelle valeur écrire ? :: `NULL` et le motif de l'échec, **jamais 0**.
- Où vont les lignes **inutilisables** en Silver ? :: En **quarantaine**, avec leur motif, jamais à la poubelle.
- Quand peut-on **supprimer** une valeur atypique ? :: Seulement si l'erreur est prouvée : une valeur rare est parfois le phénomène cherché (fraude, maladie).
- Quels trous peut-on **combler** en Silver ? :: Des trous courts, avec une règle fixe qui n'apprend rien des données, en signalant chaque valeur imputée dans une colonne dédiée.
- Une donnée **pseudonymisée** est-elle anonyme ? :: Non, elle reste une donnée personnelle au sens du RGPD pour qui peut refaire le lien.

***

Deux lignes ont la **même clé** mais des valeurs différentes : que faire ?
::
C'est un **conflit**, réglé par une règle écrite : source prioritaire, version la plus récente ou moyenne justifiée.

Jamais « la première ligne du fichier ».

***

Pourquoi ne pas faire la **mise à l'échelle** ou le remplissage par la médiane en Silver ?
::
Ces transformations calculent des **statistiques** (moyenne, écart-type, médiane). Elles s'apprennent **sur le train seul**, donc après le découpage. Sinon, il y a fuite de données.

***

Quel **contrôle de comptage** faire avant de publier le Silver ?
::
Lignes reçues = gardées + doublons + quarantaine
