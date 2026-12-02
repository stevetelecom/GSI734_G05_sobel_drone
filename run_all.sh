#!/bin/bash
# run_all.sh : de l'image aux trois images de contours et au tableau des temps.
# - CPU : recalcule en local dans data/resultat_cpu_local.txt (la reference Colab
#   data/resultat_cpu.txt n'est jamais ecrasee si elle existe deja) ;
# - GPU : recalcule en local seulement si nvcc est present (idem pour la reference Colab) ;
# - materiel : simulation Vivado/SystemC via hw/run.sh (necessite Vivado dans le PATH).
set -e
cd "$(dirname "$0")"
mkdir -p data images
IMG=$(ls image/image_originale.* | head -1)

echo "1 - Preparation de l'image"
python3 scripts/prepare.py "$IMG" data/image.txt 64

echo "2 - Calcul CPU local (C++)"
g++ -O2 -std=c++17 -o cpu/sobel_cpu cpu/sobel.cpp
./cpu/sobel_cpu data/image.txt data/resultat_cpu_local.txt 100 | tee data/cpu_local.log
if [ -f data/resultat_cpu.txt ]; then
    cmp -s data/resultat_cpu.txt data/resultat_cpu_local.txt \
        && echo "   CPU local identique a la reference Colab" \
        || echo "   ATTENTION : CPU local different de data/resultat_cpu.txt"
else
    cp data/resultat_cpu_local.txt data/resultat_cpu.txt
    cp data/cpu_local.log data/cpu.log
fi

echo "3 - Calcul GPU local (si nvcc present)"
if command -v nvcc > /dev/null; then
    nvcc -O2 -arch=native -o gpu/sobel_gpu gpu/sobel.cu \
        || nvcc -O2 -arch=sm_75 -o gpu/sobel_gpu gpu/sobel.cu
    ./gpu/sobel_gpu data/image.txt data/resultat_gpu_local.txt 100 | tee data/gpu_local.log
    if [ -f data/resultat_gpu.txt ]; then
        cmp -s data/resultat_gpu.txt data/resultat_gpu_local.txt \
            && echo "   GPU local identique a la reference Colab" \
            || echo "   ATTENTION : GPU local different de data/resultat_gpu.txt"
    else
        cp data/resultat_gpu_local.txt data/resultat_gpu.txt
        cp data/gpu_local.log data/gpu.log
    fi
else
    echo "   nvcc absent : on garde data/resultat_gpu.txt et data/gpu.log issus de Colab"
fi

echo "4 - Simulation materielle (Vivado/SystemC)"
bash hw/run.sh

echo "5 - Comparaison et releve des temps"
python3 scripts/compare.py data | tee data/comparaison.txt
python3 scripts/releve_temps.py data | tee data/releve_temps.txt

echo "6 - Rendu des contours"
python3 scripts/render.py data/image.txt data/resultat_cpu.txt images/contours_cpu.png
python3 scripts/render.py data/image.txt data/resultat_gpu.txt images/contours_gpu.png
python3 scripts/render.py data/image.txt data/resultat_hw.txt  images/contours_hw.png
python3 scripts/montage.py data images/comparaison_trois_plateformes.png

echo "Termine : images/contours_{cpu,gpu,hw}.png et data/releve_temps.txt"
