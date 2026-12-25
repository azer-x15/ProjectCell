---
title: "L'entropie du MCS, expliquée simplement"
---

<div class="cover">CELL, Projet 3, KPI 2 (version courte et simple du rapport)<br>Sorbonne Université<br>Auteurs : <span class="todo">[noms du groupe]</span></div>

<div class="key">

**En une phrase :** le débit d'un téléphone peut sembler parfaitement stable alors que son signal radio bouge beaucoup ; nous avons construit un nombre qui le montre.

</div>

# 1. Le problème

Un téléphone reçoit des données d'une antenne. Le signal radio est parfois bon, parfois mauvais.

L'antenne s'adapte tout le temps. C'est comme une **voiture sur une route avec des côtes** :

| Voiture | Réseau 5G | Nom |
|---|---|---|
| Vitesse de la voiture | Vitesse du téléchargement | **Débit** (*throughput*) |
| Rapport de la boîte de vitesses | Quantité de données mise dans chaque envoi | **MCS** (de 0 à 28) |
| Effort du moteur | Part de la ressource radio utilisée | **PRB utilisés** |

Dans une côte, le conducteur change de rapport et le moteur travaille plus, mais la voiture garde la **même vitesse**. Si on regarde seulement la vitesse, on ne voit pas les côtes.

En 5G, c'est pareil. Si on regarde seulement le débit, on ne voit pas que le signal radio bouge. C'est « l'angle mort » que nous voulons montrer.

# 2. Notre idée

Nous regardons les **rapports de vitesse** : l'antenne utilise-t-elle toujours le même MCS, ou beaucoup de MCS différents ?

Le nombre qui mesure cela s'appelle l'**entropie**. Son unité est le **bit**.

| Entropie | Signification |
|---|---|
| **0 bit** | Toujours le même MCS |
| **1 bit** | Comme 2 MCS utilisés autant l'un que l'autre |
| **3 bits** | Comme 8 MCS utilisés autant les uns que les autres : le MCS bouge beaucoup |

Nous la calculons chaque seconde, avec les données des 10 dernières secondes. L'antenne compte déjà combien de fois elle utilise chaque MCS. Nous avons écrit un petit programme (une « xApp ») qui lit ce compteur et calcule l'entropie. Nous n'avons pas modifié l'antenne.

# 3. Ce que nous avons fait

Nous avons utilisé un réseau 5G complet qui tourne sur un seul ordinateur : un cœur de réseau, une antenne, un téléphone et un contrôleur. La radio est simulée. Nous pouvons donc rendre le signal meilleur ou moins bon quand nous voulons.

Le téléphone télécharge toujours à la même vitesse. Nous avons changé seulement le signal radio :

- **Stable :** le signal ne bouge pas.
- **Variations lentes :** bon, mauvais, bon, mauvais… toutes les 10 secondes.
- **Variations rapides :** la même chose, mais toutes les 0,4 seconde.

Nous avons fait chaque test trois fois.

# 4. Ce que nous avons trouvé

![Le débit est le même dans les trois tests. Notre KPI est différent à chaque fois.](../../results/plots/comparison_simple_fr.png){width=100%}

**Le débit ne voit rien. Notre KPI voit la différence en 1 à 2 secondes.**

**Pourquoi l'entropie est-elle plus basse avec les variations rapides ?** L'antenne peut baisser le MCS d'un coup, mais elle le remonte seulement petit à petit. Quand le signal change trop vite, elle n'a pas le temps de remonter. Elle reste sur un MCS bas. Donc le MCS bouge moins.

**Et s'il y a juste plus de trafic ?** Nous avons aussi essayé 10 Mbit/s avec un signal stable. L'entropie est restée à 0. C'est bien : notre KPI réagit au signal radio, pas au trafic.

# 5. Ce que notre KPI ne sait pas faire

- **0 ne veut pas toujours dire « bon ».** Cela veut seulement dire que le MCS ne bouge pas. Le MCS peut aussi être bloqué, ou toujours très bas. Il faut donc aussi regarder le MCS et la qualité du signal.
- **Il n'est pas plus rapide que tous les autres KPI.** Les « PRB utilisés » voient aussi les variations, au même moment. Mais ils bougent aussi quand il y a plus de trafic : ils ne donnent donc pas la cause.
- **Nous avons testé un seul téléphone, dans un simulateur.** Avec plusieurs téléphones, le compteur les mélange tous.

# 6. Est-ce que cela coûte cher ?

Non. Le programme utilise environ 2 % d'un cœur de processeur et environ 12 Mo de mémoire.

# 7. Conclusion

Un débit stable ne prouve pas que le signal radio est stable. L'entropie du MCS montre ce que le débit cache. Elle est simple, peu coûteuse, et fonctionne sans modifier l'antenne. Il faut la lire avec le MCS et la qualité du signal.

*Tous les nombres viennent de nos propres mesures. La version complète, avec tous les détails, est `report.pdf` (en anglais). Pour essayer vous-même, voir le dossier `guide/`.*
