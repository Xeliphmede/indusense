---
tags: [livraison, model-card, documentation]
---
# La model card

- À qui s'adresse une **model card** ? :: À un client comme à un auditeur : elle doit être comprise par quelqu'un qui ne programme pas.
- Quelle différence entre une **model card** et une **documentation technique** classique ? :: La doc technique explique comment installer et lancer. La model card dit à quoi sert le modèle, ce qu'il vaut et quand s'en méfier.
- Que veut dire **Out-of-Scope Use** dans une model card ? :: Le hors-usage : ce qu'il ne faut pas faire faire au modèle, même si c'est techniquement possible.
- Quelle différence entre **Direct Use** et **Downstream Use** ? :: Direct : le modèle utilisé tel quel. Downstream : le modèle réentraîné pour une autre tâche, ou intégré dans un système plus large.
- Pourquoi donner le **seuil** avec les métriques d'une model card ? :: Precision et recall n'ont de sens qu'à un seuil donné.
- À quoi sert la section **Environmental Impact** ? :: À déclarer le matériel, la durée, la région de calcul et les émissions estimées de l'entraînement, par exemple avec CodeCarbon.

***

Quelles sont les **huit informations** d'une bonne model card ?
::
1. Usage prévu
2. Hors-usage
3. Données : source, période, déséquilibre
4. Métriques et seuil
5. Limites connues
6. Risques et parades
7. Enjeux de société
8. Version, contact et date de revue

***

Dans quelle **section Hugging Face** ranger : le hors-usage, les limites, les parades, le seuil retenu ?
::
- Hors-usage → *Uses › Out-of-Scope Use*
- Limites → *Bias, Risks, and Limitations*
- Parades → *Recommendations*
- Seuil retenu → *Evaluation*

***

Réécrire cette limite pour qu'elle soit **utile** : « Le modèle peut se tromper. »
::
Dire **combien**, **sur qui** et **quoi faire** :

« Au seuil retenu, il rate 3 résiliations sur 10, surtout chez les clients de moins de 3 mois. Garder les relances habituelles pour eux. »

***

L'**AI Act** impose-t-il une model card ?
::
Pas sous ce nom. Il impose une **documentation technique** aux systèmes à **haut risque** (art. 11), bien plus complète.

La model card en fournit une bonne partie. Pour les autres systèmes, c'est une bonne pratique.

***

Un modèle sur **tableau** et un modèle sur **images** : que change-t-on dans la model card ?
::
Les sections restent les mêmes, le contenu change :

| | Tableau | Images |
|---|---|---|
| Métriques | PR-AUC, recall au seuil | AUROC image et pixel |
| Explication | SHAP | carte d'anomalie |
| Sortie | score, décision, zone | score et carte |
