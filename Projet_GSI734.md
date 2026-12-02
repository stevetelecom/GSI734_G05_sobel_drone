| ![](media/image1.png) | **REPUBLIQUE DU CAMEROUN**<br>Paix – Travail – Patrie<br>UNIVERSITE D’EBOLOWA<br>**ECOLE SUPERIEURE DE TRANSPORT, DE LOGISTIQUE ET DE COMMERCE**<br>**DEPARTEMENT DE GENIE INFORMATIQUE**<br>BP. 22 AMBAM<br>Téléphone. : (+237) 222 482 412<br>E-Mail: estlc@estlc.unv-ebolowa.cm | **REPUBLIC OF CAMEROON**<br>Peace – Work - Fatherland<br>THE UNIVERSITY OF D’EBOLOWA<br>**HIGHER INSTITUTE OF TRANSPORT, LOGISTICS AND COMMERCE**<br>**DEPARTMENT OF COMPUTER ENGINEERING**<br>PO-Box: 22 AMBAM<br>Phone: (+237) 222 482 412<br>E-Mail: estlc@estlc.unv-ebolowa.cm | ![](media/image2.png) |
|---|---|---|---|

**Projet GSI734 - Architectures FPGA, GPU, Arduino**

GSI 734 · ARCHITECTURES FPGA, GPU, ARDUINO

# Détection de contours embarquée : trois architectures à l’évaluation

Prototyper la même opération de détection de contours de Sobel sur un CPU (Google Colab), un GPU (Colab, Tesla T4 / A100) et un accélérateur matériel dédié (Verilog/SystemVerilog + SystemC, 300 MHz) — puis comparer.

Le Ministère de la Défense veut savoir ce que chaque famille d’architecture apporte réellement à l’analyse d’images à bord d’un drone de surveillance. Trois candidats sont sur la table : une exécution logicielle sur processeur, une exécution parallèle sur processeur graphique, ou un circuit conçu sur mesure.

LES TROIS CANDIDATS

| ![](media/image3.jpeg)<br>PLATEFORME 1<br>**CPU — C++ sur Google Colab**<br>Boucle séquentielle à fenêtre glissante. Sert de référence de temps. | ![](media/image4.jpeg)<br>PLATEFORME 2<br>**GPU — Colab, T4 / A100**<br>Un thread par pixel de sortie : parallélisation des convolutions. | ![](media/image5.png)<br>PLATEFORME 3<br>**Accélérateur dédié**<br>Verilog/SystemVerilog + SystemC, simulé à 300 MHz. |
|---|---|---|

> PREMIER OBJECTIF DU PROJET
>
> Le projet ne demande pas de concevoir un accélérateur de réseau de neurones : il demande de **prototyper une opération simple et de la mesurer sur trois plateformes**. Cette opération, c’est la détection de contours de Sobel (*edge detection*), obtenue par une fenêtre glissante 3×3 (*3x3 sliding window*) — exactement la mécanique d’une couche de convolution. Les trois plateformes reçoivent la même image, produisent la même image de contours, et l’on compare les temps obtenus. Tout se fait **en simulation et sur petits formats** : c’est la seule façon d’explorer une architecture matérielle avant d’engager un budget de conception.

Énoncé · **Projet Système sur Puce**

# 1. Objectif et contexte

Le Ministère de la Défense souhaite doter la prochaine génération de drones de surveillance d’une capacité d’analyse d’images à bord. **L’objectif final** est de faire tourner un réseau de neurones convolutionnel (CNN) dans le drone, afin d’identifier des personnes recherchées : un CNN enchaîne des convolutions pour extraire des caractéristiques de l’image, puis une couche entièrement connectée prédit la classe.

![](media/image6.png)

**Figure 1.** L’horizon du projet : la chaîne CNN complète — convolutions et *pooling*, puis couches entièrement connectées et classification.

Mais on ne choisit pas une architecture pour un CNN sans savoir d’abord ce que chaque plateforme vaut sur l’opération qui domine le calcul : la convolution. Un CNN représente par ailleurs une charge très lourde à implémenter en matériel, hors de portée d’un projet semestriel.

C’est pourquoi la phase de prototypage porte sur une opération **simple, représentative et vérifiable à l’œil** : la **détection de contours de Sobel**, calculée par une fenêtre glissante 3×3. Sobel applique un noyau sur chaque voisinage de l’image — c’est la mécanique exacte d’une couche de convolution, en réduit. Si une plateforme est lente ou mal adaptée sur Sobel, elle le sera sur un CNN ; si elle est rapide et donne un résultat exact, elle mérite d’être étudiée plus loin.

Les trois plateformes exécutent donc **la même tâche**, avec les mêmes entrées et le même format de sortie. Le projet se juge sur deux choses : les trois images de contours doivent être **identiques**, et les trois temps d’exécution doivent être **mesurés et comparés honnêtement**.

# 2. Comprendre la détection de contours de Sobel

Un **contour** est un endroit de l’image où l’intensité change brutalement : le bord d’un toit, le contour d’une voiture, la limite entre une route et un trottoir. Détecter les contours, c’est repérer ces variations. On les trouve en calculant le **gradient** de l’image : sa variation horizontale (notée *G*<sub>x</sub>) et sa variation verticale (*G*<sub>y</sub>).

L’opérateur de Sobel calcule ces deux variations avec deux noyaux 3×3 que l’on fait glisser sur l’image : *G*<sub>x</sub> réagit aux contours verticaux, *G*<sub>y</sub> aux contours horizontaux.

**G<sub>x</sub> — variations horizontales**

| −1 | 0 | +1 |
|----|---|----|
| −2 | 0 | +2 |
| −1 | 0 | +1 |

et

**G<sub>y</sub> — variations verticales**

| −1 | −2 | −1 |
|----|----|----|
| 0  | 0  | 0  |
| +1 | +2 | +1 |

Le principe est celui d’une **fenêtre glissante**. Pour chaque pixel de l’image, on extrait son voisinage 3×3, on le multiplie terme à terme avec le noyau, puis on additionne les neuf produits. On obtient une valeur de gradient. La fenêtre se décale ensuite d’un pixel vers la droite, puis d’une ligne, et l’on recommence jusqu’au dernier pixel.

La force du contour se mesure par la norme du gradient, que l’on ramène ensuite dans la plage 0–255 :

|G| = √(G<sub>x</sub>² + G<sub>y</sub>²) puis pixel<sub>sortie</sub> = min(255, |G|)

La figure ci-dessous montre le résultat attendu : à gauche l’image d’entrée en niveaux de gris, à droite l’image de contours produite par Sobel. Les zones uniformes deviennent noires, les transitions deviennent claires.

![](media/image7.jpeg)

**Figure 2.** Image d’entrée en niveaux de gris (*grayscale image*), à gauche, et résultat de la détection de contours de Sobel, à droite, pour un affichage normalisé. Les contours des façades, des fenêtres et des véhicules ressortent en clair.

> EXEMPLE CHIFFRÉ — DE LA FENÊTRE 3×3 AU PIXEL DE SORTIE
>
> IMAGE D’ENTRÉE — EXTRAIT 9×9
>
> | 80 | 179 | 82 | 32 | 49 | 48 | 39 | 144 | 74 |
> |---|---|---|---|---|---|---|---|---|
> | 86 | 154 | 67 | 30 | 60 | 65 | 47 | 145 | 92 |
> | 86 | 148 | 66 | 26 | 48 | 54 | 43 | 138 | 96 |
> | 82 | 166 | 98 | **27** | **53** | **65** | 57 | 138 | 115 |
> | 83 | 168 | 108 | **27** | **154** | **217** | 211 | 223 | 227 |
> | 81 | 168 | 117 | **29** | **184** | **252** | 244 | 245 | 244 |
> | 89 | 165 | 111 | 29 | 150 | 186 | 179 | 179 | 179 |
> | 147 | 186 | 77 | 30 | 105 | 128 | 124 | 123 | 123 |
> | 118 | 110 | 50 | 29 | 89 | 118 | 116 | 116 | 113 |
>
> → noyaux Sobel 3×3
>
> IMAGE DE CONTOURS — 1ER PIXEL : **255**
>
> Un seul pixel de sortie pour cette position de la fenêtre.
>
> La fenêtre 3×3 en rouge est la position courante : elle produit **un seul** pixel de sortie : la valeur 255 ci-contre. On décale ensuite la fenêtre d’un pixel pour obtenir le pixel suivant.
>
> G<sub>x</sub> = (−1)(27) + (1)(65) + (−2)(27) + (2)(217) + (−1)(29) + (1)(252) = **641**
>
> G<sub>y</sub> = (−1)(27) + (−2)(53) + (−1)(65) + (1)(29) + (2)(184) + (1)(252) = **451**
>
> |G| = √(641² + 451²) ≈ **784** → saturé à **255**
>
> Ce pixel devient donc **blanc** : c’est un contour net, à la limite entre une zone sombre et une zone très claire.

> **Convention à respecter.** Les pixels du bord de l’image n’ont pas de voisinage 3×3 complet : ils ne sont pas traités, et l’image de sortie mesure donc (largeur − 2) × (hauteur − 2) pixels. Si vous préférez compléter l’image par des zéros (*padding*), gardez la même convention sur les trois plateformes — c’est la seule condition pour que les résultats soient comparables.

# 3. Les trois plateformes et le pipeline

Le protocole est identique pour les trois plateformes, ce qui rend la comparaison possible : la même image d’entrée, le même format de fichier texte intermédiaire, et le même rendu final. La figure suivante résume ce pipeline.

![](media/image8.png)

**Figure 3.** Pipeline du prototype. Les pixels transitent par un simple fichier texte — c’est ce qui permet de faire circuler les données entre Colab, le code C++/CUDA et le simulateur matériel local.

**Le format d’échange.** Le fichier image.txt contient sur sa première ligne les dimensions de l’image (largeur puis hauteur), puis une ligne par ligne de pixels, avec les valeurs de 0 à 255 séparées par des espaces. C’est un format trivial à lire en Python, en C++, en CUDA comme en SystemC : il sert de contrat entre les trois plateformes. Chaque groupe travaille sur sa propre image d’entrée — téléchargée librement, mais jamais partagée entre deux groupes (règle détaillée en 6.2).

## Plateforme 1 — CPU, en C++ sur Google Colab

Le protocole se déroule dans un notebook Colab, en trois temps.

**a. Préparation (Python).** Le script charge une image réelle, la convertit en niveaux de gris, puis écrit ses valeurs de pixels dans image.txt : une ligne de texte par ligne de pixels.

**b. Calcul (C++).** Le programme C++ ouvre image.txt, lit les dimensions, alloue un tableau à deux dimensions et y charge tous les pixels. Il applique ensuite la fenêtre glissante de Sobel sur chaque position, puis écrit la matrice résultat dans resultat.txt, au même format. Le temps mesuré est celui de la seule phase de calcul : lecture et écriture des fichiers exclues.

**c. Rendu (Python).** Un second script relit resultat.txt, reconstruit l’image de contours et affiche côte à côte l’image d’entrée en niveaux de gris et l’image de contours.

## Plateforme 2 — GPU, sur Google Colab

Le protocole est identique : mêmes scripts Python, même fichier image.txt, même fichier resultat.txt, même rendu. Seule la phase de calcul change : au lieu d’une boucle séquentielle, on écrit un noyau GPU (*kernel*) où chaque thread traite un pixel de sortie. Chaque thread lit son voisinage 3×3, applique les deux noyaux de Sobel et écrit son résultat — des milliers de pixels sont ainsi traités simultanément.

> **Attention à l’équité de la comparaison.** Colab met à disposition un GPU Tesla T4 ou A100 selon la session allouée : ce sont des accélérateurs bien plus puissants que le GPU d’une carte Jetson Nano. Nous ne disposons pas de Jetson Nano ; le GPU de Colab sert donc de représentant de la classe « GPU », pas d’une carte embarquée précise.
>
> Le rapport doit donc **obligatoirement** consigner le matériel réellement utilisé : modèle de CPU (nombre de cœurs, fréquence), modèle de GPU (T4 ou A100), version de CUDA et type de session Colab. Sans ces informations, les chiffres ne veulent rien dire.

## Plateforme 3 — Accélérateur matériel, en local

Ici, plus de Colab : on copie image.txt sur un ordinateur où l’environnement Vivado et SystemC est installé. Le code SystemC lit le fichier, reconstruit le tableau de pixels, puis alimente le pipeline matériel décrit à la section suivante. L’application CPU — le modèle SystemC — écrit les valeurs dans une mémoire interne au sous-système matériel. Cette mémoire alimente un accélérateur de convolution qui exécute **une seule convolution à la fois** — celle d’une fenêtre 3×3 — et dépose le résultat dans une FIFO de sortie. La FIFO est vidée vers une mémoire de sortie, que SystemC relit pour remplir un tableau de résultats. C’est le logiciel qui fait glisser la fenêtre, comme dans la version C++ : le matériel ne voit jamais l’image entière, seulement le voisinage courant. Une fois le calcul terminé, SystemC écrit resultat.txt.

Ce fichier revient ensuite sur Colab (ou est traité par le script Python de l’étudiant), qui le reconvertit en image de contours. On dispose alors des trois images à comparer.

# 4. L’accélérateur de convolution

Cette section précise ce que la plateforme 3 doit réellement construire. L’architecture d’ensemble est celle de la figure ci-dessous : le logiciel prépare les données, les dépose en mémoire d’entrée, l’accélérateur calcule, le résultat repart en mémoire de sortie.

![](media/image9.png)

**Figure 4.** Vue d’ensemble du SoC.

## Ce que l’accélérateur n’est pas

Il ne s’agit **ni d’un réseau systolique**, **ni d’un ensemble de cœurs de calcul parallèles**, ni d’une matrice d’unités de calcul qui traiteraient plusieurs fenêtres en même temps. Aucune de ces architectures n’est exigée, et aucune n’est interdite non plus : le sujet ne porte pas sur la micro-architecture, il porte sur la comparaison des plateformes.

L’accélérateur exécute **une seule convolution**. Le logiciel lui envoie une suite séquentielle d’opérations : une convolution, puis la suivante, puis la suivante, jusqu’à la dernière position de l’image. C’est exactement la philosophie du code C++ de la plateforme 1 — une boucle qui parcourt l’image — sauf que les multiplications ne sont plus faites par le processeur, mais par le circuit.

## Le volume de données d’une convolution

Une convolution, ici, c’est **une fenêtre 3×3** : neuf valeurs de pixels, et les neuf coefficients du noyau. La FIFO d’entrée doit donc contenir **l’intégralité des neuf valeurs du voisinage** avant que le calcul ne commence ; l’accélérateur les lit, effectue les neuf produits, en fait la somme, et produit **une seule valeur de sortie**. C’est cette valeur qui est renvoyée dans la FIFO de sortie.

> **Les neuf valeurs, pas moins.** Un accélérateur qui ne conserverait que trois valeurs à la fois, ou qui attendrait que les données arrivent au fil de l’eau pour commencer à multiplier, ne respecte pas la consigne : le voisinage complet doit être disponible dans la FIFO, puis la convolution est exécutée d’un bloc.
>
> **Le cas Sobel.** Sobel demande deux gradients : *G*<sub>x</sub> et *G*<sub>y</sub>, puis la norme |G| (section 2). Deux organisations sont acceptables : calculer les deux gradients dans le même passage — dix-huit multiplications — puis la norme dans le circuit ; ou réutiliser l’accélérateur deux fois, une fois par noyau, et combiner les deux résultats. Le choix est libre, du moment que le résultat final est identique à celui du C++.

## Qui fait glisser la fenêtre ? Le logiciel

C’est le point le plus important, et c’est celui qui distingue ce projet d’un accélérateur autonome. **Le glissement de la fenêtre reste dans le logiciel SystemC**, exactement comme la boucle du C++. Pour chaque position de la fenêtre, SystemC écrit dans la mémoire d’entrée les neuf valeurs du voisinage courant, puis déclenche l’accélérateur.

Les valeurs sont donc **dupliquées** d’une position à l’autre : une même colonne de pixels est renvoyée plusieurs fois au matériel, puisque les fenêtres se recouvrent. Ce n’est pas un problème — c’est même le comportement attendu. Le volume reste modeste, le format reste simple, et surtout le matériel n’a aucune logique de parcours d’image à porter.

La FIFO joue le rôle de sas : il va chercher les neuf valeurs dans la mémoire d’entrée et les présente à l’accélérateur **de façon séquentielle**, dans l’ordre convenu. L’accélérateur les accumule dans ses registres internes jusqu’à disposer du voisinage complet, puis calcule.

## Le protocole, en une phrase

SystemC écrit les neuf valeurs, positionne un signal de démarrage ; l’accélérateur charge la fenêtre depuis la FIFO d’entrée, effectue la convolution, écrit le résultat dans la FIFO de sortie et signale la fin ; SystemC lit la valeur, la range dans son tableau de résultats, passe à la position suivante. Ce cycle se répète pour chaque pixel de l’image de sortie.

![](media/image10.png)

**Figure 5.** Prototype du SoC : les modules à réaliser. Le glissement de la fenêtre est assuré par l’application SystemC ; le bloc matériel n’exécute qu’une convolution à la fois.

Seule l’application CPU est écrite en SystemC ; le reste du prototype est en Verilog/SystemVerilog. L’application remplit la mémoire d’entrée au moyen d’un contrôleur de mémoire, puis envoie le signal de démarrage à un second contrôleur chargé d’alimenter l’accélérateur au travers de la FIFO. Le résultat traverse une FIFO de sortie, puis la mémoire de sortie, avant d’être relu par SystemC.

## Votre liberté de conception

Le nom du module, son découpage interne, sa machine d’états, le nombre de cycles par convolution, la largeur des données, la présence ou non d’un pipeline interne : **tout cela vous appartient**. Vous pouvez appeler votre bloc conv_accel, sobel_core, conv3x3 ou autrement, et l’organiser comme vous le jugez bon — une machine d’états unique, un multiplieur réutilisé neuf fois, neuf multiplieurs en parallèle, peu importe.

> **Quatre contraintes seulement, toutes liées à la comparaison :**
>
> - **Une convolution par activation** : une fenêtre 3×3 en entrée, une valeur en sortie.
> - **Le voisinage complet dans la FIFO** avant le début du calcul.
> - **Un résultat numérique identique** à celui du C++ et du CUDA pour la même image.
> - **Une image de la taille que vous voulez** : aucune dimension n’est imposée. Le noyau, lui, est imposé : 3×3, celui de Sobel.

Pour la comparaison, utilisez **la même image** que sur CPU et GPU : c’est la seule façon de vérifier que les trois plateformes produisent bien les mêmes contours. Une image de 64×64 pixels se simule confortablement et suffit largement à voir apparaître les contours ; si vous choisissez plus grand, prévoyez le temps de simulation en conséquence.

# 5. Mesures et comparaison

Le projet ne vaut que par ses mesures. Voici ce qui doit être relevé, et comment.

**Sur CPU et sur GPU.** On mesure le temps d’horloge murale (*wall-clock*) de la seule phase de calcul, celle qui applique Sobel. On répète l’exécution plusieurs fois sur la même image et l’on retient la moyenne, après avoir écarté la première exécution — elle inclut la compilation et le transfert des données. On consigne le matériel exact (voir l’encadré de la section 3).

**Sur la plateforme matérielle.** Le simulateur donne un nombre de cycles d’horloge. On en déduit le temps qu’aurait le circuit réel à la fréquence visée :

t<sub>matériel</sub> = nombre de cycles ÷ 300 000 000 s<sup>−1</sup>

Autrement dit, à 300 MHz, un cycle dure environ 3,33 ns : un calcul de 30 000 cycles correspond à 100 µs de temps matériel. C’est ce temps-là qu’il faut comparer aux temps CPU et GPU — pas la durée réelle de la simulation, qui est bien plus longue et n’a aucune signification physique.

| **Plateforme** | **Matériel / modèle** | **Temps du noyau** | **Gain vs CPU** |
|----------------|-----------------------|--------------------|-----------------|
| 1 — CPU (C++)  | à consigner (Colab)   | … ms               | ×1              |
| 2 — GPU (CUDA) | T4 ou A100 (Colab)    | … ms               | …×              |
| 3 — Matériel   | Simulation, 300 MHz   | … µs / … cycles    | …×              |

Ce tableau est le cœur du livrable. Il doit être accompagné d’une **lecture critique** : le GPU de Colab est un accélérateur de centre de données, refroidi et alimenté sans contrainte, alors que la cible finale est une carte embarquée de quelques watts. Un facteur d’accélération spectaculaire sur A100 ne se transpose donc pas tel quel dans un drone. L’intérêt de la comparaison est de situer les ordres de grandeur et de montrer ce que coûte, en surface et en conception, le passage au matériel dédié.

Enfin, la **vérification fonctionnelle** est aussi importante que la performance : les trois images de contours doivent être identiques. On compare les fichiers resultat.txt valeur par valeur ; un écart sur un pixel signale une erreur d’indices, de gestion des bords ou de saturation.

# 6. Livrables et remise du dossier

Tout ce que vous produisez est remis **dans une seule archive ZIP**, envoyée par courriel à l’adresse communiquée en cours. Un dossier incomplet n’est pas corrigé : c’est la première chose que le jury vérifie.

## 6.1 Contenu de l’archive

- Le **rapport** au format PDF, avec la page de garde au nom de tous les membres du groupe
- Le **notebook Google Colab téléchargé** (.ipynb), dans son état final, cellules exécutées et résultats visibles
- Le **code C++** et son fichier resultat.txt
- Le **noyau CUDA** et son fichier resultat.txt
- Les **sources Verilog/SystemVerilog**, les bancs de test (*testbenches*) et le **modèle SystemC** de l’accélérateur
- Le **fichier** resultat.txt produit par le prototype matériel
- L’**image d’origine** utilisée par le groupe, dans son format d’origine (JPG, PNG, BMP…)
- Les **trois images de contours** côte à côte, accompagnées de la preuve de leur identité
- Le **relevé des temps** : CPU, GPU, et cycles matériels avec le temps équivalent à 300 MHz
- La **présentation PowerPoint** (.pptx)
- Le fichier README.md décrivant les prérequis et l’ordre d’exécution

**Tout doit tourner sans intervention de ma part.** L’archive contient **l’intégralité des sources et des scripts** — en particulier tout ce qui concerne la conception matérielle — de sorte que je puisse lancer la simulation directement depuis vos scripts. **Une seule erreur et le produit est considéré comme non fonctionnel.**

La même exigence s’applique aux notebooks : j’ouvre le fichier, je clique **« Exécuter tout »** (*Run all*), et le résultat doit se produire sans erreur, dans l’ordre des cellules, sans manipulation manuelle. C’est vrai pour le notebook CPU, pour le notebook GPU, pour le code C++ et pour la simulation matérielle SystemC/Vivado. Un notebook qui exige de lancer les cellules une par une, de téléverser un fichier à la main ou de modifier un chemin est refusé.

Un fichier README.md accompagne l’archive et décrit précisément ce qu’il faut pour exécuter votre système : version de Python et bibliothèques, présence ou non d’un GPU, version de CUDA, version de Vivado et de SystemC, ordre d’exécution des scripts, chemins attendus pour les fichiers d’entrée et de sortie, et toute variable à définir. Ce fichier est la première chose que j’ouvre ; s’il manque, le dossier est incomplet.

> Nommez l’archive selon le modèle GSI734_G\<numéro\>\_\<nom_court\>.zip — par exemple GSI734_G03_sobel_drone.zip.

## 6.2 L’image : une image propre à chaque groupe

**Deux groupes ne peuvent pas travailler sur la même image.** Vous êtes libres de télécharger n’importe quelle image sur Internet — une photo, un dessin, une capture — et de l’utiliser telle quelle. La seule règle est qu’elle doit être *votre* image : aucune autre équipe ne doit utiliser la même. Ce n’est pas une contrainte de création, c’est une contrainte d’honnêteté : chacun doit faire son propre travail, sur ses propres données.

L’image d’origine est un livrable à part entière : elle est déposée dans le ZIP dans son format d’origine, et c’est elle qui sert d’entrée aux trois plateformes. Une image identique à celle d’un autre groupe, ou reprise d’un exemple du cours, est sanctionnée comme un travail non original.

## 6.3 Le rapport

Le rapport est rédigé, puis enregistré au format **PDF** et placé dans l’archive ZIP remise par courriel avant la date limite indiquée en cours. Il est structuré en quatre parties :

1. **Le problème** : la demande du Ministère de la Défense, l’opération de Sobel, ce que l’on cherche à comparer et pourquoi.
2. **Votre travail** : la démarche suivie sur les trois plateformes, les choix d’implémentation, les résultats obtenus et les mesures.
3. **Les difficultés rencontrées** : ce qui n’a pas fonctionné du premier coup, ce que vous avez changé, ce qui reste imparfait — cette partie est attendue, pas pénalisée.
4. **Le tableau des contributions** : ce que chaque membre a fait et le temps qu’il y a consacré.

## 6.4 Le tableau des contributions

Le tableau figure dans le rapport, en annexe. Il indique ce que chaque membre a réellement fait et le nombre d’heures qu’il y a consacrées, et il est **signé par tous les membres du groupe**. Il sert à vérifier que le temps déclaré correspond à la nature et au volume des tâches : le jury peut interroger chacun sur sa part, et un écart entre les heures annoncées et ce que le membre sait expliquer est relevé dans l’évaluation.

| **Membre**  | **Tâches réalisées** | **Fichiers concernés** | **Heures** |
|-------------|----------------------|------------------------|------------|
| Nom, prénom | …                    | …                      | … h        |
| Nom, prénom | …                    | …                      | … h        |
| Nom, prénom | …                    | …                      | … h        |
| Nom, prénom | …                    | …                      | … h        |
| **Total**   |                      |                        | **… h**    |

Détaillez les tâches : « écriture du noyau CUDA », « banc de test de la FIFO », « mesures CPU et mise en forme du tableau », « rédaction de la section 2 ». Une ligne par membre et par tâche significative vaut mieux qu’une ligne unique et vague.

## 6.5 La présentation

Chaque groupe prépare un **PowerPoint** et vient présenter son travail **devant toute la classe et les membres du jury**, lors des séances de soutenance planifiées en fin de semestre. La présentation s’appuie sur les trois images de contours, le tableau des temps et la recommandation d’architecture ; chaque membre doit être capable de présenter la partie qu’il a réalisée.

**Ce qui est évalué.** L’exactitude des résultats (les trois images doivent être identiques), la rigueur des mesures et la conscience de leurs limites, la qualité de la conception matérielle, l’originalité de l’image et la clarté de la présentation orale. Le tableau des contributions est examiné comme le reste du dossier.
