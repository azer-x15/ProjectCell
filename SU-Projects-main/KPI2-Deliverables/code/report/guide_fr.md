---
title: "Comment tester et comprendre le KPI 2"
---

<div class="cover">Guide pour débutants. Les commandes à copier sont dans <code>comment_tester_fr.txt</code> (même dossier).</div>

<div class="key">

**La seule chose à retenir :** le **débit** dit à quelle vitesse on télécharge. L'**entropie (H)** dit si la liaison radio bouge. Le débit peut rester le même alors que H change. C'est ce que montre le projet.

</div>

# 1. Ce qui se passe pendant un test

Vous ouvrez 4 terminaux. Chacun a un seul rôle :

| Terminal | Rôle | Ce que vous faites |
|---|---|---|
| 1 | Serveur : envoie les données | Le lancer et le laisser |
| 2 | Canal radio | **Le changer** : stable, lent, rapide |
| 3 | Trafic : le téléphone télécharge | Le lancer et le laisser |
| 4 | Notre KPI | **Le regarder** |

Un test, c'est donc toujours : *changer le canal dans le terminal 2, attendre 15 secondes, lire le terminal 4.*

# 2. Lire le terminal 4 (le KPI)

Une ligne apparaît chaque seconde :

<div class="formula mono">111.2s H=0.00 bit | mean MCS=13.0 | throughput= 6.17 Mbit/s | PRB used= 32 % | delay= 1.8 ms | UEs=1</div>

| Nom affiché | Unité | Ce que cela veut dire | Plus grand, c'est mieux ? |
|------|---|-------|---------|
| **H** (entropie) | bit | À quel point le MCS bouge (0 à 4,9) | **Ni oui ni non.** 0 = fixe, 3 = bouge beaucoup |
| **mean MCS** (MCS moyen) | aucune | Données par envoi (0 à 28) | **Oui.** Élevé = bon signal |
| **throughput** (débit) | Mbit/s | Vitesse de téléchargement | **Oui**, mais limité par ce que vous envoyez |
| **PRB used** (PRB utilisés) | % | Part de la ressource radio utilisée | **Non**, à trafic égal. Près de 100 % = la cellule est pleine |
| **delay** (délai) | ms | Temps d'attente des données dans l'antenne | **Non.** Petit, c'est mieux |
| **UEs** | nombre | Téléphones connectés | Il faut 1 |

Le premier nombre (111.2s) est le temps depuis le lancement du programme. H et le MCS moyen utilisent les **10 dernières secondes**. Les autres valeurs utilisent la dernière seconde.

## L'échelle de l'entropie

| H | Comment le dire |
|---|---|
| 0 à 0,5 | Le MCS est presque toujours le même |
| 0,5 à 2 | Le MCS bouge un peu, ou entre quelques valeurs |
| Plus de 2 | Le MCS bouge beaucoup |

La valeur 0,5 est la limite utilisée dans le rapport pour dire « il se passe quelque chose ». La valeur 2 est seulement une aide pour la lecture.

**Petit exemple.** En 10 secondes, l'antenne a utilisé le MCS 12 la moitié du temps et le MCS 13 l'autre moitié. Cela fait 2 valeurs utilisées autant l'une que l'autre, donc H = 1 bit. Avec 4 valeurs, H = 2. Avec 8 valeurs, H = 3. Chaque fois que le nombre de valeurs double, H augmente de 1.

# 3. Lire le terminal 3 (iperf3)

<div class="formula mono">[ 5] 47.00-48.00 sec 733 KBytes 6.00 Mbits/sec 1.177 ms 0/577 (0%)</div>

| Partie | Signification | Plus grand, c'est mieux ? |
|---|---|---|
| 47.00-48.00 sec | Quelle seconde du test | - |
| 733 KBytes | Données reçues pendant cette seconde | - |
| **6.00 Mbits/sec** | **Débit** | Oui |
| 1.177 ms | Gigue : irrégularité des paquets | Non, petit, c'est mieux |
| **0/577 (0%)** | **Paquets perdus** / tous les paquets | Non, 0 % est le mieux |

**Attention aux bits et aux octets (*bytes*) :** 1 octet = 8 bits. Donc 6 M**bit**/s ne font que 0,75 M**octet**/s.

Le terminal 4 affiche 6.17 et iperf3 affiche 6.00. C'est normal : l'antenne compte aussi les en-têtes des paquets.

# 4. Lire le terminal 2 (le canal)

Le nombre est la **perte de signal** (*path loss*), en **dB** : ce que le signal perd en chemin. **Plus petit, c'est mieux.**

| Perte | Signal | MCS |
|---|---|---|
| 0 dB | très bon | environ 24 |
| 8 dB (« stable ») | moyen | environ 13 |
| 12 dB | faible | environ 8 |
| 18 dB | très mauvais | environ 2 |
| 20 dB ou plus | le téléphone est perdu | - |

« slow » (lent) et « fast » (rapide) font bouger la perte entre 3 et 13 dB.

# 5. Les tests et ce qu'ils montrent

Ces valeurs ont été mesurées avec les commandes du fichier texte. Les vôtres seront proches. Le débit est en Mbit/s.

| Test | H | MCS | Débit | PRB utilisés | Ce qu'on apprend |
|------|---|---|----|-----|-----------|
| **A** stable | 0 | 13 | 6,2 | 31 % | Rien ne bouge |
| **B** lent | **3,1** | 12 | 6,2 | 18 à 55 % | L'antenne suit le signal |
| **C** rapide | **1,3** | 8,5 | 6,2 | 47 % | L'antenne est trop lente pour suivre |
| **D** plus de trafic | 0 | 13 | 10,3 | 52 % | H ignore le trafic |
| **E** signal très mauvais | 0 | 2 | 3,6 | 90 % | H = 0 n'est pas toujours bon |
| **F** débit maximal | moins de 0,5 | 24 | 35 à 45 | 70 à 85 % | La limite du réseau |
| **G** MCS bloqué | 0 | 6 | 6,2 | 64 % | H = 0 peut vouloir dire « bloqué » |

**La comparaison importante est A, B, C :** même débit, H différent.

**Pourquoi C est-il plus bas que B ?** L'antenne baisse le MCS d'un coup, mais le remonte seulement petit à petit. Avec des variations rapides, elle n'a pas le temps de remonter. Elle reste vers le MCS 8 ou 9, donc le MCS bouge moins.

# 6. Comment conclure

Ne lisez jamais H seul. Lisez **H, puis le MCS, puis le débit** :

| H | MCS | Débit | Conclusion |
|----|------|---|-----------|
| environ 0 | normal ou élevé | normal | Liaison stable, tout va bien |
| élevé | bouge | normal | **Le signal bouge, et le débit le cache** |
| moyen | plus bas que d'habitude | normal | Le signal change trop vite pour l'antenne |
| environ 0 | bas | normal | Liaison faible ou bloquée : regarder les PRB utilisés |
| environ 0 | très bas | baisse | Signal très mauvais |
| (no data) | - | 0 | Pas de trafic : lancer iperf3 |

# 7. Erreurs fréquentes

- **Lire trop tôt.** Après un changement, attendez 15 secondes. H a besoin de 10 secondes pour oublier le passé.
- **Croire qu'un H élevé est mauvais.** Avec des variations lentes, un H élevé montre que l'antenne fait son travail et suit le signal.
- **Croire que H = 0 est bon.** Voir les tests E et G.
- **Croire que 6 Mbit/s est le maximum.** C'est seulement ce que nous envoyons (`-b 6M`). Le maximum est donné par le test F.
- **Oublier de revenir à « stable »** avant le test suivant.

# 8. Questions possibles d'un professeur

**Pourquoi l'entropie et pas le MCS moyen ?** La moyenne donne le niveau, pas le mouvement. Un MCS de 13 tout le temps, ou un MCS de 6 la moitié du temps et de 20 l'autre moitié, donnent la même moyenne (13). L'entropie vaut 0 dans le premier cas et 1 dans le second.

**Pourquoi fixer le trafic à 6 Mbit/s ?** Pour garder le même débit dans tous les tests. Ainsi, si H change, la cause est le canal radio.

**Pourquoi 10 secondes ?** Avec une fenêtre plus courte, la valeur n'est pas stable. Avec une fenêtre plus longue, elle réagit plus lentement.

**Votre KPI est-il meilleur que les PRB utilisés ?** Il n'est pas plus rapide. Mais les PRB utilisés augmentent aussi avec le trafic (test D). H ne le fait pas : il indique donc mieux la cause.

**Quelle est la limite principale ?** Le compteur est pour toute la cellule. Avec plusieurs téléphones, leurs MCS sont mélangés. Et il faut lire H avec le MCS et la qualité du signal.
