# GSI734 - Détection de contours de Sobel (groupe G05)

Projet GSI734 : même opération de détection de contours de Sobel sur trois plateformes :

1. **CPU** : C++17 séquentiel, exécuté dans Google Colab ;
2. **GPU** : CUDA C++, un thread par pixel de sortie, exécuté dans Google Colab (Tesla T4) ;
3. **Matériel** : accélérateur de convolution Verilog/SystemVerilog + application SystemC, simulé à 300 MHz.

Les trois plateformes reçoivent la même image 64×64 en niveaux de gris et produisent la même image de contours 62×62. Le projet est validé par l'identité bit à bit des trois résultats et par la comparaison des temps.

## Équipe

| Membre | Nom | Rôle principal |
|---|---|---|
| 1 | MEKONTSO OLIVIER STEVE | coordination, SystemC, intégration, README, rapport, ZIP |
| 2 | KWETAT TCHATAT LESLIE STAELE | Python, CPU C++, notebook CPU |
| 3 | ATANGANA ABA'A GABRIELLE SARA | noyau CUDA, notebook GPU, relevé des temps, PowerPoint |
| 4 | ABOSSOLO BERTRAND | accélérateur de convolution `conv_accel.v` et banc de test |
| 5 | MBAMI MBAKOP LIONEL JOSPIN | infrastructure matérielle, mémoires, contrôleurs, wrapper, testbenches |

## 1. Prérequis

### 1.1 Machine locale (plateforme matérielle)

| Élément | Version utilisée |
|---|---|
| Système | Ubuntu 22.04.5 LTS |
| Python | 3.10.12 |
| Pillow | 9.0.1 |
| NumPy | 1.21.5 |
| Matplotlib | 3.5.1 |
| g++ | 12.3.0 |
| Vivado / xsim | 2024.2 |
| SystemC | 2.3.3 (`$SYSTEMC_HOME=/home/whitehack/tools/systemc-2.3.3`) |
| GPU local | aucun (le GPU est utilisé sur Colab) |

Vivado doit être chargé dans le terminal avant la simulation :

```bash
source /chemin/vers/Vivado/2024.2/settings64.sh
```

### 1.2 Google Colab (plateformes CPU et GPU)

| Élément | Valeur utilisée |
|---|---|
| CPU Colab | Intel Xeon @ 2,20 GHz, 2 vCPU (certaines sessions Colab donnent un AMD EPYC 7B12 ; c'est la session du notebook soumis qui fait foi) |
| g++ Colab | 13.3.0 |
| Python Colab (notebook CPU) | 3.13.18 |
| Python Colab (notebook GPU) | 3.13.16 |
| Pillow / NumPy / Matplotlib | 11.3.0 / 2.4.6 / 3.10.0 |
| GPU Colab | NVIDIA Tesla T4, 16 Go GDDR6, 2 560 cœurs CUDA, compute capability 7.5, 1,59 GHz boost, 70 W |
| CUDA | 13.0.88 (`nvcc` release 13.0, V13.0.88) |
| Pilote NVIDIA | 580.82.07 |
| Type de session | Colab gratuit, accélérateur « GPU T4 » pour le notebook GPU, « Aucun » pour le notebook CPU |

Le notebook GPU exige un runtime GPU. Sans GPU, sa deuxième cellule s'arrête avec un message explicite.

## 2. Arborescence

```
GSI734_G05_sobel_drone/
|-- README.md
|-- run_all.sh
|-- image/image_originale.jpg
|-- data/
|   |-- image.txt
|   |-- resultat_cpu.txt  resultat_gpu.txt  resultat_hw.txt
|   |-- cpu.log  gpu.log  hw.log
|   |-- comparaison.txt  releve_temps.txt
|   `-- environnement_local.txt
|-- scripts/
|   |-- prepare.py  render.py  compare.py  build_notebooks.py
|   |-- releve_temps.py  montage.py  collect_env.sh
|-- cpu/sobel.cpp
|-- gpu/sobel.cu
|-- notebooks/GSI734_CPU.ipynb  GSI734_GPU.ipynb
|-- hw/
|   |-- rtl/    axis_fifo.v conv_accel.v dual_port_ram.v
|   |           mem_ctrl_a.v mem_ctrl_b.v mem_ctrl_c.v mem_ctrl_d.v wrapper.v
|   |-- tb/     tb_conv_accel.sv tb_soc.v tb_image.v
|   |-- systemc/ cpu_app.cpp tb_top.sv
|   `-- run.sh  run_unit.sh
|-- images/contours_cpu.png contours_gpu.png contours_hw.png
|          comparaison_trois_plateformes.png
`-- report/rapport.pdf presentation.pptx
```

## 3. Format d'échange

`data/image.txt` contient :

- première ligne : `largeur hauteur` (ici `64 64`) ;
- puis une ligne par ligne de l'image, avec les valeurs de 0 à 255 séparées par des espaces.

Les résultats utilisent le même format, avec les dimensions de sortie `62 62` (les bords ne sont pas traités : pas de padding). Les trois plateformes respectent cette convention.

Chemins attendus par les scripts (tous relatifs à la racine du dépôt) :

| Rôle | Chemin |
|---|---|
| Image d'entrée d'origine | `image/image_originale.jpg` |
| Image convertie en texte | `data/image.txt` |
| Résultat CPU | `data/resultat_cpu.txt` + `data/cpu.log` |
| Résultat GPU | `data/resultat_gpu.txt` + `data/gpu.log` |
| Résultat matériel | `data/resultat_hw.txt` + `data/hw.log` |
| Comparaison et temps | `data/comparaison.txt`, `data/releve_temps.txt` |
| Images de contours | `images/contours_cpu.png`, `images/contours_gpu.png`, `images/contours_hw.png` |

## 4. Ordre d'exécution

### 4.1 Tout exécuter en local (CPU local + matériel)

```bash
source /chemin/vers/Vivado/2024.2/settings64.sh
./run_all.sh
```

Le script :

1. régénère `data/image.txt` depuis `image/image_originale.jpg` ;
2. recompile et exécute le CPU C++ en local (`data/resultat_cpu_local.txt`, `data/cpu_local.log`) et vérifie qu'il est identique à la référence Colab `data/resultat_cpu.txt` ;
3. recompile et exécute le GPU en local **seulement si `nvcc` est présent** ; sinon il conserve les résultats GPU issus de Colab ;
4. lance la co-simulation matérielle `hw/run.sh` (Vivado + SystemC) ;
5. produit `data/comparaison.txt`, `data/releve_temps.txt` et les trois images de contours ;
6. produit la planche comparative `images/comparaison_trois_plateformes.png`.

Les fichiers `data/resultat_cpu.txt`, `data/cpu.log`, `data/resultat_gpu.txt` et `data/gpu.log` sont les mesures **de référence issues de Colab** ; `run_all.sh` ne les écrase pas lorsqu'ils existent.

### 4.2 Exécution pas à pas

```bash
# 1. Image -> fichier texte
python3 scripts/prepare.py image/image_originale.jpg data/image.txt 64

# 2. CPU C++ (local)
g++ -O2 -std=c++17 -o cpu/sobel_cpu cpu/sobel.cpp
./cpu/sobel_cpu data/image.txt data/resultat_cpu.txt 100 | tee data/cpu.log

# 3. GPU CUDA (machine avec nvcc, ou Colab)
nvcc -O2 -arch=native -o gpu/sobel_gpu gpu/sobel.cu \
    || nvcc -O2 -arch=sm_75 -o gpu/sobel_gpu gpu/sobel.cu
./gpu/sobel_gpu data/image.txt data/resultat_gpu.txt 100 | tee data/gpu.log

# 4. Matériel (Vivado + SystemC)
bash hw/run.sh

# 5. Comparaison et temps
python3 scripts/compare.py data | tee data/comparaison.txt
python3 scripts/releve_temps.py data | tee data/releve_temps.txt

# 6. Images
python3 scripts/render.py data/image.txt data/resultat_cpu.txt images/contours_cpu.png
python3 scripts/render.py data/image.txt data/resultat_gpu.txt images/contours_gpu.png
python3 scripts/render.py data/image.txt data/resultat_hw.txt  images/contours_hw.png
python3 scripts/montage.py data images/comparaison_trois_plateformes.png
```

### 4.3 Notebooks Colab

Les notebooks sont **autonomes** : ils écrivent eux-mêmes l'image, les scripts, `sobel.cpp` et `sobel.cu`, compilent et exécutent.

1. Ouvrir <https://colab.research.google.com> ;
2. **Fichier > Importer le notebook**, choisir `notebooks/GSI734_CPU.ipynb` ou `notebooks/GSI734_GPU.ipynb` ;
3. **Exécution > Modifier le type d'exécution** :
   - notebook CPU : accélérateur **Aucun (CPU)** ;
   - notebook GPU : accélérateur **GPU T4** ;
4. **Exécution > Tout exécuter** ;
5. La dernière cellule télécharge `resultats_cpu.zip` ou `resultats_gpu.zip`.

Le notebook GPU compile aussi le CPU sur la même image et affiche `CPU vs GPU : IDENTIQUE` : c'est la preuve d'identité exigée. C'est pour cela que son ZIP contient aussi `resultat_cpu.txt` et `cpu.log`.

> **Pourquoi le notebook GPU affiche aussi des résultats CPU ?** Choisir l'accélérateur « GPU T4 » dans Colab ne supprime pas le processeur : le GPU est ajouté au runtime. Le notebook GPU exécute donc volontairement le CPU C++ puis le noyau CUDA sur la même image, afin de comparer les deux et de prouver l'identité bit à bit. Le notebook CPU, lui, s'exécute avec l'accélérateur « Aucun (CPU) ».

> **Remarque de l'enseignant.** Le GPU n'est invoqué que pendant l'exécution d'un noyau CUDA ; tout le reste du notebook (préparation de l'image, compilation du C++, mesure CPU) s'exécute sur le CPU. Il est donc possible de tout faire dans un seul notebook. Le groupe fournit les **deux notebooks exécutés** pour séparer clairement les plateformes et parce que le sujet demande le notebook CPU et le notebook GPU ; les deux ont été téléchargés depuis Colab après exécution complète.

#### 4.3.1 Télécharger les résultats depuis Colab (si l'affichage des cellules ne fonctionne pas)

Il arrive que Colab n'affiche pas les sorties et montre le message :

```text
Impossible de charger les fichiers JavaScript requis pour l'affichage des éléments de sortie.
Ceci peut être dû à l'expiration de votre connexion à votre compte Google ou au fait que
votre navigateur n'autorise pas les cookies tiers. Veuillez actualiser la page.
```

C'est un problème d'**affichage** du navigateur (cookies tiers, session Google expirée), pas une erreur du code : les cellules ont bien tourné et les fichiers sont produits. Les résultats restent donc téléchargeables.

**Méthode 1 — panneau Fichiers (recommandée, surtout pour le notebook CPU)**

1. Exécuter **Exécution > Tout exécuter** et attendre la fin (les cellules peuvent rester visuellement vides) ;
2. ouvrir le panneau **Fichiers** (icône dossier à gauche). Y figurent `contours.png`, `image.txt`, `resultat_cpu.txt` (ou `resultat_gpu.txt`), `cpu.log` (ou `gpu.log`) et l'archive `resultats_cpu.zip` / `resultats_gpu.zip` ;
3. double-cliquer sur l'archive `resultats_cpu.zip` ou `resultats_gpu.zip` : Colab la télécharge ;
4. si l'archive n'apparaît pas, télécharger les fichiers un par un : clic droit sur le fichier > **Télécharger** ;
5. en cas de blocage, actualiser la page (`F5`), autoriser les cookies tiers pour `colab.research.google.com`, ou ouvrir Colab dans une fenêtre de navigation privée, puis relancer « Tout exécuter ».

**Méthode 2 — télécharger le notebook exécuté (avec ses sorties)**

**Fichier > Télécharger > Télécharger .ipynb**. Le fichier obtenu contient les sorties déjà calculées : il suffit de l'ouvrir dans Colab ou Jupyter pour les revoir, même si l'affichage direct a échoué.

### 4.4 Régénérer les notebooks

```bash
python3 scripts/build_notebooks.py image/image_originale.jpg 64
# ou seulement le GPU :
python3 scripts/build_notebooks.py image/image_originale.jpg 64 GSI734_GPU
```

## 5. Résultats

### 5.1 Identité des trois résultats

```text
CPU vs GPU : IDENTIQUE
CPU vs HW  : IDENTIQUE
SHA-256 cpu : e8a1b327678d89ce9e760b26848bf707f86f59e646ec19ff8d1ff44a4d0a2633
SHA-256 gpu : e8a1b327678d89ce9e760b26848bf707f86f59e646ec19ff8d1ff44a4d0a2633
SHA-256 hw  : e8a1b327678d89ce9e760b26848bf707f86f59e646ec19ff8d1ff44a4d0a2633
```

Les trois images de contours sont également identiques pixel pour pixel (SHA-256 `6575495b2c5f3c19cf2c00629319dcabcae10c7494b798001a91a435e134125a`).

### 5.2 Tableau des temps

Voir `data/releve_temps.txt`. Valeurs de référence :

| Plateforme | Matériel / modèle | Temps du noyau | Gain vs CPU |
|---|---|---|---|
| 1 - CPU (C++) | Intel Xeon @ 2,20 GHz (Colab, 2 vCPU) | 44,26 µs | ×1 |
| 2 - GPU (CUDA C++) | Tesla T4 (Colab) | 48,19 µs | ×0,92 |
| 3 - Matériel (accélérateur seul) | simulation, 300 MHz | 609,61 µs (182 882 cycles) | ×0,07 |
| 3 - Matériel (total écriture + calcul + lecture) | simulation, 300 MHz | 763,37 µs (229 010 cycles) | ×0,06 |

**Lecture critique.** Sur cette image 64×64 (3 844 pixels de sortie), le GPU est **légèrement plus lent que le CPU** (48,19 µs contre 44,26 µs, soit ×0,92). Ce n'est pas une erreur de mesure : le temps du noyau est dominé par le lancement du noyau et les transferts mémoire, et 3 844 pixels ne suffisent pas à saturer les 2 560 cœurs du Tesla T4. Le GPU devient intéressant sur de grandes images ou un flux vidéo. Le Tesla T4 est de plus un accélérateur de centre de données (70 W) qui ne représente pas la cible embarquée d'un drone. L'accélérateur matériel, déterministe et séquentiel (une convolution à la fois), est plus lent sur ce petit format mais reste la cible réaliste pour l'embarqué.

**Variabilité des mesures Colab.** Les temps dépendent de la session et de la charge de la machine :

- CPU : 44,2644 µs (notebook CPU soumis, Intel Xeon), 31,2379 µs (CPU mesuré dans le notebook GPU soumis), 15,1462 µs (ancienne session AMD EPYC) et 151,95 µs lors d'une session très chargée (valeur aberrante, écartée) ;
- GPU : 48,185 µs dans le notebook GPU soumis, 6,758 µs lors d'une autre session. Le notebook fait 100 répétitions après échauffement, mais l'ordonnancement Colab reste variable.

Les valeurs officielles retenues sont celles des notebooks soumis : **CPU 44,26 µs** et **GPU 48,19 µs**. Le rapport doit mentionner cette variabilité et ne pas présenter un écart entre deux sessions comme un gain d'architecture.

## 6. Détails des plateformes

### 6.1 CPU (`cpu/sobel.cpp`)

Boucle séquentielle, fenêtre glissante 3×3, sortie `(L−2)×(H−2)`, saturation `min(255, √(Gx²+Gy²))`. Le temps est mesuré avec `std::chrono::steady_clock` autour du seul calcul, 100 répétitions après échauffement. Lecture et écriture des fichiers exclues.

### 6.2 GPU (`gpu/sobel.cu`)

Un thread par pixel de sortie, blocs 16×16, garde-fou de bornes, même formule et même saturation que le CPU. Le temps est mesuré avec `cudaEvent` autour du seul noyau, 100 répétitions après échauffement.

### 6.3 Matériel (`hw/`)

- `conv_accel.v` : une convolution 3×3 par activation, une valeur en sortie ;
- `wrapper.v` : deux RAM double port, quatre contrôleurs mémoire, deux FIFO AXI-Stream et l'accélérateur ;
- `cpu_app.cpp` : application SystemC qui fait glisser la fenêtre et pilote le matériel ;
- `tb_top.sv` : banc de test global de co-simulation DPI-C.

`hw/run.sh` compile le RTL, compile l'application C++ avec `xsc`, élabore avec `xelab` puis simule avec `xsim`. Il écrit `data/resultat_hw.txt`, `data/hw.log`, et `data/hw.log` contient :

```text
CYCLES_TOTAL 229010
CYCLES_ACCEL 182882
```

Le temps matériel est `cycles / 300 000 000` secondes.

Tests unitaires 100 % Verilog :

```bash
bash hw/run_unit.sh accel   # accélérateur seul
bash hw/run_unit.sh soc     # wrapper, 3 fenêtres
bash hw/run_unit.sh image   # image complète
```

## 7. Dépannage

| Problème | Cause / solution |
|---|---|
| `nvcc` absent en local | normal : le GPU s'exécute sur Colab ; `run_all.sh` conserve alors les résultats GPU du dépôt |
| `xvlog` / `xelab` introuvables | Vivado n'est pas chargé : `source .../settings64.sh` |
| Notebook GPU : « Activer un GPU » | choisir **Exécution > Modifier le type d'exécution > GPU T4** |
| Colab : « Impossible de charger les fichiers JavaScript requis pour l'affichage des éléments de sortie » | problème d'affichage du navigateur (cookies tiers ou session Google expirée), pas le code ; recharger, autoriser les cookies tiers, changer de navigateur, puis télécharger les résultats par le panneau **Fichiers** ou le notebook via **Fichier > Télécharger** (voir § 4.3.1) |
| Résultats CPU/GPU invisibles dans Colab | les cellules ont quand même tourné : ouvrir le panneau **Fichiers**, télécharger `resultats_cpu.zip` / `resultats_gpu.zip` (voir § 4.3.1) |
| `SystemC` introuvable | définir `SYSTEMC_HOME` et charger Vivado, ou utiliser le SystemC intégré à Vivado |
| Résultat différent | vérifier la convention des bords `(L−2)×(H−2)`, l'indexation et la saturation |

## 8. Livrables

- Rapport final PDF (`report/rapport.pdf`) avec page de garde et tableau des contributions signé ;
- notebooks Colab exécutés (`notebooks/GSI734_CPU.ipynb`, `notebooks/GSI734_GPU.ipynb`) ;
- code C++ et `data/resultat_cpu.txt` ;
- noyau CUDA et `data/resultat_gpu.txt` ;
- sources Verilog/SystemVerilog, testbenches et modèle SystemC ;
- `data/resultat_hw.txt` produit par la simulation matérielle ;
- image d'origine `image/image_originale.jpg` ;
- trois images de contours et `images/comparaison_trois_plateformes.png` ;
- relevé des temps `data/releve_temps.txt` ;
- présentation `report/presentation.pptx` ;
- ce README.

Archive à remettre : `GSI734_G05_sobel_drone.zip`.
