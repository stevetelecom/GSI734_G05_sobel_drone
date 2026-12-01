# render.py : image.txt + resultat*.txt -> contours.png (entree a gauche, contours a droite)
# Usage : python3 render.py image.txt resultat_cpu.txt contours.png
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def lire(chemin):
    with open(chemin) as f:
        w, h = map(int, f.readline().split())
        return np.array([list(map(int, f.readline().split())) for _ in range(h)], dtype=np.uint8)

entree, contours = lire(sys.argv[1]), lire(sys.argv[2])
fig, ax = plt.subplots(1, 2, figsize=(8, 4))
ax[0].imshow(entree, cmap="gray", vmin=0, vmax=255);   ax[0].set_title("Entree (gris)")
ax[1].imshow(contours, cmap="gray", vmin=0, vmax=255); ax[1].set_title("Contours (Sobel)")
for a in ax: a.axis("off")
plt.tight_layout();  plt.savefig(sys.argv[3], dpi=120)
print("image ecrite :", sys.argv[3])
