# B5 — Évaluer un classifieur de pannes : quelles métriques et pourquoi

> Ce document explique les métriques d'évaluation d'une classification binaire et justifie celles retenues
> pour la maintenance prédictive (étape 4 de [b5_maintenance_ml_regression.md](b5_maintenance_ml_regression.md)).
> Les chiffres viennent du notebook [machine-learning.ipynb](../machine-learning.ipynb) : régression logistique,
> cible `label_failure_next_24h`, jeu de **test** (20 145 heures-machine, 17,3 % de pannes).

## 1. Point de départ : probabilité, seuil, matrice de confusion

Le modèle ne répond pas « panne » ou « pas de panne » : il renvoie une **probabilité de panne** par ligne
(`predict_proba`). Pour décider, on fixe un **seuil** : au-dessus, on lève une alerte.

Une fois le seuil fixé, chaque prédiction tombe dans une des quatre cases de la **matrice de confusion**.
Avec notre modèle au seuil 0,34 :

| | prédit « pas de panne » | prédit « panne » |
|---|---|---|
| **réel « pas de panne »** | **VN** = 11 094 — vrais négatifs | **FP** = 5 573 — fausses alertes |
| **réel « panne »** | **FN** = 1 050 — pannes ratées | **VP** = 2 428 — pannes détectées |

Les deux erreurs n'ont pas le même coût :

- **faux négatif (FN)** : la machine tombe en panne sans prévenir → arrêt non planifié, production perdue ;
- **faux positif (FP)** : on envoie un technicien inspecter une machine saine → du temps perdu.

En maintenance, **un FN coûte plus cher qu'un FP**. C'est ce qui oriente tous les choix ci-dessous.

## 2. Métriques qui dépendent du seuil

Elles se calculent à partir de la matrice, donc pour **un** seuil donné.

| Métrique | Formule | Question posée | Notre valeur |
|---|---|---|---|
| **Accuracy** | (VP + VN) / total | Quelle part des prédictions est juste ? | 67,1 % |
| **Rappel** (sensibilité) | VP / (VP + FN) | Sur les vraies pannes, combien en détecte-t-on ? | 69,8 % |
| **Précision** | VP / (VP + FP) | Sur les alertes levées, combien sont justes ? | 30,3 % |
| **Spécificité** | VN / (VN + FP) | Sur les heures saines, combien laisse-t-on tranquilles ? | 66,6 % |
| **F1** | 2 × P × R / (P + R) | Compromis précision / rappel, à poids égal | 0,42 |
| **F2** | 5 × P × R / (4P + R) | Compromis où le rappel compte 2 fois plus | 0,55 |

### Pourquoi l'accuracy est trompeuse

Un modèle qui répond **toujours « pas de panne »** obtient 82,7 % d'accuracy sur le test… sans détecter une seule
panne (rappel 0 %). Notre modèle, qui en détecte 70 %, n'obtient que 67,1 %. L'accuracy classe donc le modèle
inutile devant le modèle utile : quand une classe est majoritaire (83 % d'heures saines), elle écrase le score.

### Précision et rappel : un compromis

Baisser le seuil fait lever plus d'alertes : le **rappel monte** (on rate moins de pannes) mais la **précision
baisse** (plus de fausses alertes). Monter le seuil fait l'inverse. Aucun seuil ne maximise les deux.

### F1, F2, Fβ : résumer le compromis en un chiffre

Le **Fβ** combine précision et rappel ; β dit combien de fois le rappel compte plus que la précision :

- **F1** (β = 1) : les deux comptent autant ;
- **F2** (β = 2) : le rappel compte 2 fois plus → adapté quand rater une panne coûte plus cher ;
- **F0,5** (β = 0,5) : la précision compte 2 fois plus → adapté quand les fausses alertes sont le vrai problème.

## 3. Métriques sans seuil

Elles évaluent les **probabilités** elles-mêmes, pour **tous les seuils à la fois** : on trace une courbe en
faisant varier le seuil de 1 à 0, puis on mesure l'aire sous la courbe (AUC). Elles servent à **comparer des
modèles** sans avoir encore choisi de seuil.

| Métrique | Courbe tracée | Valeur d'un modèle au hasard | Notre valeur (test) |
|---|---|---|---|
| **ROC-AUC** | rappel en fonction du taux de fausses alertes (FP / heures saines) | 0,5 | 0,762 |
| **PR-AUC** (`average_precision_score`) | précision en fonction du rappel | taux de panne ≈ 0,17 | 0,577 |

### ROC-AUC : flatteuse quand la classe positive est rare

Son axe horizontal divise les fausses alertes par le **nombre d'heures saines**, qui est énorme. Nos 5 573
fausses alertes n'y pèsent que 33 % (5 573 / 16 667) : la courbe a l'air bonne. Pourtant, sur le terrain,
**7 alertes sur 10 sont fausses**. La ROC-AUC ne le montre pas.

Elle se lit aussi comme une probabilité : « si je tire une heure en panne et une heure saine au hasard, le
modèle donne-t-il un score plus élevé à la panne ? » Ici, 76 % du temps.

### PR-AUC : centrée sur les pannes

La précision compare les fausses alertes **aux vraies alertes**, pas à la masse des heures saines : elle ne se
laisse pas diluer. La PR-AUC regarde donc uniquement ce qui nous intéresse : la classe rare.

Sa référence est le **taux de panne** : un modèle au hasard a une précision égale à la proportion de pannes,
quel que soit le rappel. Notre 0,577 vaut environ **3,3 fois le hasard** (0,173) : nettement mieux, mais
encore loin de 1.

## 4. Notre choix, en deux temps

### Temps 1 — juger le modèle : PR-AUC

- elle se concentre sur la **classe rare** (les pannes) ;
- elle **ne dépend d'aucun seuil**, donc elle permet de **comparer des modèles** entre eux (régression
  logistique aujourd'hui, modèles à arbres en B7) ;
- sa **référence** est claire (le taux de panne), donc on sait ce que vaut le score.

### Temps 2 — utiliser le modèle : seuil choisi au F2, puis matrice de confusion

En production, il faut bien trancher oui/non. Le seuil par défaut (0,5) n'a pas de sens métier, d'autant que
`class_weight="balanced"` a décalé les probabilités vers la panne. On choisit le seuil qui **maximise le F2**,
parce qu'une panne ratée coûte plus cher qu'une inspection pour rien.

Sur la validation :

| Seuil | Précision | Rappel | F2 |
|---|---|---|---|
| 0,5 (par défaut) | 54,5 % | 51,0 % | 0,517 |
| **0,34 (retenu, F2 max)** | 33,9 % | 66,7 % | **0,558** |

La **matrice de confusion** traduit ensuite ce choix en chiffres métier, que l'atelier peut accepter ou non :
sur le test, **1 050 pannes ratées** contre **5 573 inspections inutiles**. Si c'est trop d'inspections, on
change β (F1, voire F0,5) : moins d'alertes, mais plus de pannes ratées.

> En résumé : **la PR-AUC dit si le modèle est bon ; le F2 et la matrice de confusion disent comment
> l'utiliser.**

## 5. Règle de méthode : validation pour régler, test pour juger

Le seuil (comme les hyperparamètres) se règle sur la **validation**. Le **test** n'est lu **qu'une fois**, à la
fin, avec le modèle et le seuil figés. Choisir le seuil sur le test rendrait le score final trop optimiste :
on aurait ajusté le modèle à la période qu'il est censé n'avoir jamais vue.

## 6. Pour aller plus loin

D'autres métriques existent, non utilisées ici :

- **log-loss** et **score de Brier** : jugent si les probabilités sont **fiables** (une probabilité de 0,3 doit
  correspondre à 30 % de pannes réelles). Utiles si on veut afficher une probabilité à l'atelier plutôt qu'une
  alerte oui/non ;
- **MCC** (coefficient de corrélation de Matthews) : un score unique à seuil fixé, qui utilise les quatre cases
  de la matrice et reste fiable malgré le déséquilibre ;
- **coût métier** : si on connaît le coût d'un arrêt et celui d'une inspection, on peut choisir le seuil qui
  minimise directement `coût_FN × FN + coût_FP × FP`, au lieu de passer par un β.

## Ressources

- [scikit-learn — Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [average_precision_score (PR-AUC)](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)
- [precision_recall_curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html)
- [fbeta_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.fbeta_score.html)
