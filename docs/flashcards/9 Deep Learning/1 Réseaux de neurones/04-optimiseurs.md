---
tags: [deep-learning, optimiseurs, adam]
---
# Fonctionnement des optimiseurs

- À quoi sert un **optimiseur** ? :: À décider comment modifier chaque poids à partir de son gradient, pour faire baisser la fonction de coût.
- Que veut dire **Adam** ? :: *Adaptive Moment Estimation* : il estime deux moments du gradient, sa moyenne et la moyenne de ses carrés.
- À quoi servent **$\beta_1$** et **$\beta_2$** dans Adam ? :: À régler la mémoire des deux moyennes mobiles : 0,9 pour les gradients, 0,999 pour leurs carrés (valeurs par défaut).
- À quoi sert **ε** dans Adam ? :: À éviter une division par zéro quand les gradients sont presque nuls.
- Pourquoi **Adam** demande-t-il moins de réglages que SGD ? :: Il adapte la taille du pas à chaque poids : un même taux d'apprentissage convient à des gradients d'échelles différentes.
- Quel avantage **SGD avec momentum** garde-t-il parfois sur Adam ? :: Bien réglé, il peut mieux généraliser, notamment sur des tâches de classification d'images.
- Que change **AdamW** par rapport à Adam ? :: Il applique le *weight decay* directement aux poids, séparément du gradient : la régularisation est plus efficace.

***

Comment le **momentum** met-il à jour un poids ?
::
$$v_t = \beta\, v_{t-1} + g_t \qquad w \leftarrow w - \eta\, v_t$$

- $v$ accumule les gradients passés, comme une **vitesse** ($\beta \approx 0{,}9$)
- Gradients de même sens : on accélère
- Gradients de sens opposés : ils se compensent, donc moins d'oscillations

***

Comment **RMSProp** met-il à jour un poids ?
::
$$s_t = \rho\, s_{t-1} + (1 - \rho)\, g_t^2 \qquad w \leftarrow w - \frac{\eta}{\sqrt{s_t} + \varepsilon}\, g_t$$

- Gradients souvent grands → pas **réduit**
- Gradients souvent petits → pas **agrandi**

***

Comment **Adam** met-il à jour un poids, étape par étape ?
::
1. Moyenne des gradients : $m_t = \beta_1 m_{t-1} + (1 - \beta_1)\, g_t$
2. Moyenne de leurs carrés : $v_t = \beta_2 v_{t-1} + (1 - \beta_2)\, g_t^2$
3. Correction du départ à 0 : $\hat{m}_t = \dfrac{m_t}{1 - \beta_1^t}$ et $\hat{v}_t = \dfrac{v_t}{1 - \beta_2^t}$
4. Mise à jour : $w \leftarrow w - \eta\, \dfrac{\hat{m}_t}{\sqrt{\hat{v}_t} + \varepsilon}$

$m$ donne la **direction**, $v$ règle la **taille** du pas.

***

Pourquoi Adam **corrige-t-il le biais** de $m$ et $v$ au début ?
::
Les deux moyennes partent de 0, donc elles sont trop petites aux premières étapes.

Exemple avec $\beta_1 = 0{,}9$ : $m_1 = 0{,}1\, g_1$. En divisant par $1 - 0{,}9 = 0{,}1$, on retrouve $g_1$.
