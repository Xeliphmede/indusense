---
tags: [algorithmes, choisir, cas, quiz]
---
Quelles questions se poser, **dans l'ordre**, pour choisir une famille de modèles ?
::
1. A-t-on une **cible** connue ? Non → clustering, réduction de dimension, anomalies, associations
2. La cible est-elle un **nombre** (régression) ou une **classe** (classification) ?
3. Les données sont-elles un **tableau**, ou des images, du son, du texte ?
4. Faut-il surtout **expliquer**, ou viser la **performance** ?

***

Estimer le **prix d'un appartement** et pouvoir expliquer le calcul au client : quel premier modèle ?
::
La **régression linéaire**.
- La cible est un nombre
- Chaque coefficient se lit directement : « +3 000 € par m², le reste étant égal »

***

Savoir si un client va **résilier**, avec une **probabilité** pour appeler les plus à risque d'abord : quel premier modèle ?
::
La **régression logistique**.
- La cible est binaire
- Elle donne une probabilité, qui permet de trier les clients

La régression linéaire ne convient pas : sa sortie peut descendre sous 0 ou dépasser 1.

***

Trier des e-mails en **spam / non-spam** à partir de leurs mots, très vite : quel modèle ?
::
**Naive Bayes**.

Il lui suffit de compter les mots dans chaque classe : l'entraînement est presque immédiat, même avec des milliers de mots différents.

***

Justifier un refus de crédit par des règles « **si… alors…** » : quel modèle ?
::
Un **arbre de décision peu profond**.

Chaque chemin, de la racine à une feuille, est une règle lisible. Une forêt ou un boosting en combinent des centaines : on ne peut plus les lire.

***

Découper une clientèle en **groupes homogènes**, sans catégorie définie à l'avance : quel modèle, et quel piège de nom ?
::
**K-means** : il n'y a pas de cible, c'est du clustering.

Piège : **k-NN** est supervisé, il a besoin d'exemples déjà étiquetés.

***

Repérer des **transactions inhabituelles** sans aucun exemple de fraude étiqueté : quel modèle ?
::
**Isolation Forest** : il n'a pas besoin d'étiquettes, il isole les points rares.

Avec assez de fraudes étiquetées, on passerait à une **classification** déséquilibrée, en général plus performante.

***

Savoir quels produits sont **achetés ensemble** pour créer des offres groupées : quel modèle ?
::
Les **règles d'association** (Apriori).

Il produit des règles « si pâtes, alors sauce tomate », jugées par leur support, leur confiance et leur lift.

***

Pourquoi **K-means** convient-il mal pour trouver des zones de forte activité sur des **positions GPS** ?
::
- Il faut fixer le nombre de zones à l'avance
- Il affecte chaque point au centre le plus proche : une zone allongée, comme une avenue, est mal découpée
- Il range de force les points isolés dans un groupe

**DBSCAN** évite ces trois problèmes.

***

Résumer **50 variables très corrélées** en 3 ou 4 indicateurs avant un autre modèle : **PCA** ou **t-SNE** ?
::
La **PCA** : elle garde le maximum de variance, et la même projection s'applique ensuite aux nouvelles données.

**t-SNE** sert à visualiser : il n'apprend pas de transformation réutilisable sur de nouveaux points.

***

Viser la **meilleure performance** pour prédire des ventes à partir d'un grand tableau : quel modèle, et quelle limite surveiller ?
::
Le **gradient boosting** (XGBoost, LightGBM, CatBoost).

Limite : des arbres n'**extrapolent** pas. Si les ventes montent au-delà de ce qu'ils ont vu, leur prédiction plafonne.

***

Un bon modèle **par défaut** sur un tableau, sans gros réglage, avec l'**importance** des variables : lequel ?
::
La **random forest**.

Attention : son importance par défaut (baisse d'impureté) favorise les variables aux nombreuses valeurs distinctes. L'importance **par permutation** est plus fiable.

***

Un tableau de 20 variables et quelques milliers de lignes : **deep learning** ou **modèle à base d'arbres** ?
::
Un **modèle à base d'arbres** (random forest, gradient boosting) : souvent plus performant sur cette taille, plus rapide à entraîner et plus simple à expliquer.

Le deep learning prend l'avantage sur les images, le son et le texte.

***

Reconnaître des **fruits abîmés sur des photos** : quel modèle, et pourquoi pas une régression logistique sur les pixels ?
::
Un **CNN**, de préférence pré-entraîné.

Une régression logistique donne un poids à chaque **position** de pixel : si le fruit se déplace, rien ne correspond plus. Un CNN cherche le motif partout dans l'image.

***

La **détection d'anomalies** est-elle supervisée ou non supervisée ?
::
Le plus souvent **non supervisée** : les anomalies sont trop rares ou trop variées pour être étiquetées.

Si l'on n'apprend que sur des exemples normaux, on parle aussi de détection *semi-supervisée* ou *one-class*.
