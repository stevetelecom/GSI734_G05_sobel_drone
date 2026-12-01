#!/bin/bash
# run_all.sh : de l'image a la comparaison finale (CPU local, GPU si nvcc present, materiel xsim)
set -e
cd "$(dirname "$0")"
mkdir -p data
IMG=$(ls image/image_originale.* | head -1)

python3 scripts/prepare.py "$IMG" data/image.txt 64

g++ -O2 -std=c++17 -o cpu/sobel_cpu cpu/sobel.cpp
./cpu/sobel_cpu data/image.txt data/resultat_cpu.txt 100 | tee data/cpu.log

if command -v nvcc > /dev/null; then
    nvcc -O2 -arch=native -o gpu/sobel_gpu gpu/sobel.cu
    ./gpu/sobel_gpu data/image.txt data/resultat_gpu.txt 100 | tee data/gpu.log
else
    echo "nvcc absent : on garde data/resultat_gpu.txt et data/gpu.log issus de Colab"
fi

bash hw/run.sh
python3 scripts/compare.py data | tee data/comparaison.txt
python3 scripts/releve_temps.py data | tee data/releve_temps.txt
python3 scripts/render.py data/image.txt data/resultat_hw.txt data/contours_hw.png
