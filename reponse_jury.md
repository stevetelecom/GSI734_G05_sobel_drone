# Réponses aux questions du jury — GSI734 G05 Sobel

Document de préparation à la soutenance. Les réponses sont alignées sur le code et l'architecture du dépôt : CPU C++ (`cpu/sobel.cpp`), GPU CUDA (`gpu/sobel.cu`), accélérateur (`hw/rtl/conv_accel.v`), application SystemC (`hw/systemc/`) et infrastructure matérielle (`hw/rtl/`, `hw/tb/`).

---

## 1. Coordination, SystemC et intégration

### 1.1 Pourquoi la fenêtre glisse-t-elle en logiciel ?

Parce que le sujet impose un accélérateur qui exécute **une seule convolution à la fois** : il reçoit un voisinage 3×3, calcule une valeur, puis s'arrête. Le parcours de l'image — les boucles `y` et `x` — reste donc dans l'application SystemC, exactement comme dans le C++.

Pour chaque position, SystemC écrit les 9 pixels dans la mémoire d'entrée, envoie `start`, attend `done`, lit le résultat, puis passe à la position suivante. Cette séparation a trois avantages :

- le matériel reste simple : pas de compteur de lignes, pas de buffer d'image, pas de logique de adressage complexe ;
- les trois plateformes appliquent **exactement le même algorithme**, ce qui rend la comparaison des résultats et des temps défendable ;
- le prototype est plus facile à vérifier : on peut tester l'accélérateur seul, puis le wrapper, puis l'ensemble avec SystemC.

Le coût est la réécriture des pixels qui se recouvrent d'une fenêtre à l'autre. Ce coût est assumé et expliqué : il fait partie du protocole demandé.

### 1.2 Pourquoi agir sur le front descendant de l'horloge ?

Le RTL Verilog échantillonne ses bascules sur le **front montant**. Si SystemC écrivait ses sorties au même instant, les deux processus se disputeraient le même événement : selon l'ordre de simulation, le RTL pourrait lire l'ancienne ou la nouvelle valeur, ce qui provoque des courses et des résultats instables.

En pilotant `cpu_app` sur `clk.neg()`, les signaux SystemC changent **au milieu de la période**, lorsque le RTL ne les échantillonne pas. Ils sont donc stables avant le front montant suivant. On obtient une interface propre, un chronogramme lisible et aucun conflit avec les bascules du Verilog.

### 1.3 Que mesurent `CYCLES_ACCEL` et `CYCLES_TOTAL` ?

- **`CYCLES_ACCEL`** : somme, sur toutes les fenêtres, des cycles entre l'impulsion `start` et le signal `done`. C'est le temps du **circuit seul**, sans les échanges de pixels avec le logiciel.
- **`CYCLES_TOTAL`** : tous les cycles de la simulation, depuis la première écriture d'un pixel jusqu'à la dernière lecture du résultat. Cela inclut les 9 écritures par fenêtre, l'impulsion `start`, l'attente de `done` et les cycles de lecture (contrôleur D + RAM).

Le temps physique se calcule avec la fréquence cible :

```text
temps_matériel = cycles / 300 000 000
```

La comparaison honnête avec le CPU se fait sur **`CYCLES_TOTAL`**, car elle inclut le coût réel de l'interface. La ligne `CYCLES_ACCEL` sert à montrer ce que vaut le circuit seul, sans le trafic mémoire. Il ne faut jamais comparer la durée réelle de la simulation xsim : elle n'a aucune signification physique.

---

## 2. Python et CPU

### 2.1 Pourquoi écarter la première exécution ?

La première exécution n'est pas représentative du calcul pur : elle inclut le chargement du programme, les défauts de cache, les allocations mémoire, l'initialisation du runtime et parfois la montée en fréquence du processeur. Ces coûts faussent la moyenne vers le haut.

On effectue donc plusieurs répétitions, on jette la première et on moyenne les suivantes. C'est la même règle pour le CPU et pour le GPU, ce qui rend les mesures comparables. Le nombre de répétitions et la moyenne sont visibles dans le code (`sobel.cpp` et `sobel.cu`).

### 2.2 Pourquoi exclure la lecture et l'écriture des fichiers ?

Le sujet demande de comparer **le temps de la phase de calcul**, pas le débit du disque ni le temps passé dans les appels système. La lecture de `image.txt` et l'écriture de `resultat.txt` dépendent du système de fichiers, du cache de l'OS et du format texte ; elles seraient identiques ou variables pour les trois plateformes et masqueraient la différence entre les architectures.

Le chronomètre entoure donc uniquement la fonction `sobel()` : lecture et écriture sont faites avant et après. On précise bien dans le rapport que ce choix mesure le noyau de calcul, et non la latence de bout en bout d'une application réelle. Si l'on voulait comparer une chaîne complète, il faudrait ajouter les entrées/sorties, mais ce n'est pas l'objet de la comparaison demandée.

### 2.3 Comment prouvez-vous que les images sont identiques ?

Trois éléments :

1. **Même contrat d'entrée** : même `image.txt`, même convention de bords (bords non traités), même ordre `p0..p8`, même formule `Gx`, `Gy`, `n = Gx² + Gy²`, même saturation `min(255, floor(sqrt(n)))`.
2. **Comparaison valeur par valeur** : `scripts/compare.py` lit les fichiers `resultat_cpu.txt`, `resultat_gpu.txt` et `resultat_hw.txt`, vérifie qu'ils ont la même longueur et compare chaque valeur. Il affiche la première position différente en cas d'erreur.
3. **Empreinte SHA-256** : le même script calcule une empreinte du contenu normalisé de chaque résultat. Des empreintes identiques prouvent que les fichiers sont identiques, au-delà d'une simple inspection visuelle.

La comparaison est exacte, sans tolérance flottante : les calculs sont en entiers et la racine est ramenée à une valeur entière. C'est cette preuve, et non l'aspect visuel, qui est exigée par le sujet.

---

## 3. GPU et mesures

### 3.1 Pourquoi 16 × 16 threads par bloc ?

Un bloc de 16×16 contient **256 threads**, soit 8 warps de 32 threads. C'est un bon compromis :

- 256 threads offrent assez de parallélisme pour masquer la latence mémoire ;
- c'est un multiple de la taille d'un warp (32), donc aucun warp n'est partiellement inutilisé ;
- la grille est petite pour une image 62×62 : 4×4 blocs suffisent ;
- un bloc plus grand augmenterait la pression sur les registres et pourrait réduire l'occupation ; un bloc plus petit multiplierait les blocs et les surcoûts.

Le découpage 16×16 correspond aussi naturellement à une image : chaque thread traite un pixel de sortie identifié par `(x, y)`.

### 3.2 Que fait `if (x >= ow || y >= oh) return;` ?

Cette condition protège les threads qui dépassent la zone de sortie. La sortie mesure `ow × oh = 62 × 62`, qui n'est pas un multiple de 16. La dernière rangée et la dernière colonne de blocs contiennent donc des threads « en trop ».

Sans ce test, ces threads liraient ou écriraient en dehors des tableaux, ce qui provoquerait des erreurs mémoire ou des résultats faux. Le `return` les élimine proprement : seuls les pixels valides participent au calcul. Cela évite aussi d'ajouter un padding artificiel à l'image.

### 3.3 Pourquoi utiliser `cudaEvent` ?

Le lancement d'un noyau CUDA est **asynchrone** : le CPU rend la main immédiatement, avant que le GPU ait fini. Un chronomètre classique côté CPU mesurerait donc surtout la mise en file et le lancement, pas le calcul réel.

Avec `cudaEventRecord(e0)` avant le noyau, `cudaEventRecord(e1)` après, puis `cudaEventSynchronize(e1)`, on mesure le temps écoulé sur la timeline du GPU. `cudaEventElapsedTime` fournit alors une mesure précise et reproductible. On répète l'opération et on écarte la première exécution, comme pour le CPU.

### 3.4 Ce temps inclut-il les transferts mémoire ?

**Non.** Les événements sont enregistrés autour du seul appel :

```cpp
sobel<<<grid, block>>>(d_in, d_out, w, h);
```

Les `cudaMemcpy` hôte → device et device → hôte sont faits **avant** et **après** la zone chronométrée. `TEMPS_GPU_US` mesure donc le noyau de convolution seul, ce qui est cohérent avec le temps CPU qui exclut lui aussi les fichiers.

C'est un choix à expliciter dans le rapport : il permet de comparer la puissance de calcul des trois plateformes, mais il ne donne pas la latence complète d'une application qui devrait transférer l'image. On peut ajouter une mesure séparée des transferts si le jury le demande.

---

## 4. Accélérateur de convolution

### 4.1 Que fait chaque état de la machine d'états ?

La FSM est une machine de Moore à cinq états :

- **`LOAD`** : seul état où `s_tready = 1`. L'accélérateur accepte les mots AXI-Stream un par un et stocke les 9 pixels dans `p[0..8]`. Au 9e mot, il passe à `GRAD`.
- **`GRAD`** : calcule `Gx` et `Gy` à partir des 9 pixels, avec des additions, des soustractions et des décalages. Les deux gradients sont enregistrés, puis l'état passe à `SUMSQ`.
- **`SUMSQ`** : calcule `n = Gx² + Gy²` sur 22 bits, initialise la racine `r` à 0 et l'indice de bit à 7, puis passe à `ROOT`.
- **`ROOT`** : construit la racine entière bit à bit, un bit par cycle (8 cycles). Si `n >= 255² = 65025`, le résultat est directement saturé à 255. Sinon, on teste les bits de poids fort vers le poids faible et on garde la plus grande valeur dont le carré reste inférieur ou égal à `n`.
- **`OUT`** : présente le résultat sur `m_tdata`, avec `m_tvalid = 1` et `m_tlast = 1`. Dès que `m_tready = 1`, le transfert est terminé et la FSM revient à `LOAD` pour la convolution suivante.

Le handshake AXI-Stream est respecté : un mot n'est accepté que si `tvalid` et `tready` sont simultanément à 1.

### 4.2 Pourquoi saturer avant de calculer la racine ?

La norme peut dépasser largement 255 : avec des gradients bornés à ±1020, `n` peut atteindre environ 2 080 800, dont la racine vaut environ 1442. Or la sortie doit être `min(255, floor(sqrt(n)))`.

Si `n >= 255² = 65025`, alors `sqrt(n) >= 255` : la réponse est donc **forcément 255**. Inutile de calculer une racine sur 11 bits pour ensuite la tronquer. On teste ce seuil avant la racine :

- le résultat est exact ;
- le chemin de données de la racine reste sur 8 bits ;
- on économise des cycles et de la logique ;
- on évite de représenter une valeur intermédiaire inutilement grande.

C'est exactement l'application de la règle de saturation du sujet, déplacée au bon endroit.

### 4.3 Pourquoi aucun multiplieur pour `Gx` et `Gy` ?

Les coefficients de Sobel sont uniquement `-2`, `-1`, `0`, `+1` et `+2`. Ces multiplications n'ont pas besoin d'un multiplieur :

- multiplier par 2 revient à décaler d'un bit vers la gauche (`<<< 1`) ;
- multiplier par -1 revient à inverser le signe (complément à deux) ;
- multiplier par 0 revient à ignorer le terme ;
- multiplier par 1 revient à recopier la valeur.

`Gx` et `Gy` sont donc calculés avec des additions, des soustractions et des décalages. C'est plus compact, plus rapide et plus économe en énergie qu'installer neuf multiplieurs. En revanche, le calcul de `Gx²`, `Gy²` et des carrés intermédiaires de la racine utilise bien des multiplications : la remarque du jury concerne la **formation des gradients**, pas l'élévation au carré.

---

## 5. Infrastructure matérielle et wrapper

### 5.1 Pourquoi `ADDR_WIDTH + 1` bits pour les pointeurs de la FIFO ?

Une FIFO de profondeur `2^ADDR_WIDTH` utilise `ADDR_WIDTH` bits pour adresser les cases. Avec seulement ces bits, les pointeurs de lecture et d'écriture seraient égaux à la fois quand la FIFO est **vide** et quand elle est **pleine** : impossible de distinguer les deux situations.

On ajoute donc un bit de poids fort, dit bit de débordement ou de phase. Les adresses utilisent les `ADDR_WIDTH` bits de poids faible ; le bit supplémentaire indique si l'écrivain a fait un tour de plus que le lecteur :

- pointeurs entièrement égaux → FIFO vide ;
- mêmes bits de poids faible mais bits de poids fort différents → FIFO pleine.

La FIFO du cours utilise en plus un **code de Gray** pour les pointeurs : d'un incrément à l'autre, un seul bit change. Cela évite les valeurs intermédiaires invalides lors du passage d'un domaine d'horloge à l'autre. Même si notre prototype utilise une seule horloge, on conserve la FIFO du cours telle quelle.

### 5.2 Quelle latence a la RAM et comment les contrôleurs l'absorbent-ils ?

La `dual_port_ram` est synchrone en lecture : l'adresse est présentée sur un front montant, et la donnée correspondante est disponible au front suivant. La latence est donc de **1 cycle**.

Les contrôleurs intègrent cette latence dans leur séquence :

- **Contrôleur B** : `IDLE → READ → SEND`. En `READ`, il présente l'adresse et attend un cycle ; en `SEND`, il capture `rdata`, positionne `tvalid` et attend `tready`.
- **Contrôleur D** : il enregistre `cpu_raddr`, puis la RAM répond au cycle suivant. L'application SystemC attend 3 cycles après avoir posé l'adresse, ce qui couvre le contrôleur et la RAM.
- **Contrôleur A** : il enregistre les signaux d'écriture du CPU pendant un cycle avant de les présenter à la RAM, ce qui évite les courses et stabilise les données.
- **Contrôleur C** : il écrit le mot reçu quand `s_tvalid = 1`, puis lève `done` pour signaler que le résultat est lisible.

Ces états supplémentaires sont le prix d'une interface propre : on ne suppose jamais que la donnée est disponible immédiatement.

### 5.3 Pourquoi les 9 valeurs sont-elles renvoyées plusieurs fois au matériel ?

Parce que les fenêtres 3×3 **se recouvrent**. Pour deux pixels de sortie voisins horizontalement, six des neuf pixels sont communs ; seule une colonne change. Le même pixel est donc réutilisé de nombreuses fois.

Le sujet impose que le matériel ne voie qu'une seule fenêtre à la fois et que le glissement soit fait par le logiciel SystemC. SystemC réécrit donc les 9 valeurs à chaque position. Ce n'est pas une erreur ni un manque d'optimisation : c'est le comportement attendu.

Le volume reste modeste : pour une image 64×64, il y a 62×62 = 3 844 fenêtres, soit 34 596 mots de 9 pixels. Une architecture avec buffer de lignes ou cache interne réduirait ce trafic, mais ajouterait de la complexité et s'éloignerait du prototype demandé. Le sujet privilégie la simplicité et la vérifiabilité.

---

## 6. Synthèse pour la soutenance

Trois idées à retenir :

1. **La correction passe avant la performance** : les trois résultats doivent être identiques valeur par valeur et par SHA-256. Un seul pixel différent révèle un problème d'indices, de bords ou de saturation.
2. **Les mesures doivent être comparables** : même image, même convention, temps du noyau seul pour CPU/GPU, cycles convertis à 300 MHz pour le matériel, première exécution écartée.
3. **La conclusion doit être nuancée** : le GPU de Colab est un accélérateur de centre de données, pas une carte embarquée de quelques watts. Sur une petite image, le GPU est dominé par le lancement du noyau et le matériel séquentiel peut être plus lent que le CPU. L'intérêt du matériel dédié est ailleurs : déterminisme, latence maîtrisée, consommation et intégration — mais au prix d'un coût de conception.
