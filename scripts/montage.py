# montage.py : les trois images de contours cote a cote + preuve d'identite.
# Usage : python3 montage.py data images/comparaison_trois_plateformes.png
import hashlib, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = sys.argv[1]
sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.join("images", "comparaison_trois_plateformes.png")

def lire(nom):
    with open(os.path.join(d, nom)) as f:
        w, h = map(int, f.readline().split())
        return np.array([list(map(int, f.readline().split())) for _ in range(h)], dtype=np.uint8)

def sha(nom):
    valeurs = open(os.path.join(d, nom)).read().split()
    return hashlib.sha256(" ".join(valeurs).encode()).hexdigest()

noms = [("resultat_cpu.txt", "CPU (C++)"),
        ("resultat_gpu.txt", "GPU (CUDA, Tesla T4)"),
        ("resultat_hw.txt", "Materiel (300 MHz)")]
images = [lire(n) for n, _ in noms]
empreintes = [sha(n) for n, _ in noms]
identiques = all(img.shape == images[0].shape for img in images) and all(
    np.array_equal(images[0], img) for img in images[1:])

fig, ax = plt.subplots(1, 3, figsize=(12, 4.6))
for a, img, (_, titre), h in zip(ax, images, noms, empreintes):
    a.imshow(img, cmap="gray", vmin=0, vmax=255)
    a.set_title(f"{titre}\nSHA-256 {h[:16]}...")
    a.axis("off")
verdict = "IDENTIQUES (0 difference)" if identiques else "DIFFERENTES"
fig.suptitle(f"Detection de contours de Sobel - trois plateformes : {verdict}", fontsize=12)
plt.tight_layout()
os.makedirs(os.path.dirname(sortie) or ".", exist_ok=True)
plt.savefig(sortie, dpi=120)
print("image ecrite :", sortie)
print("resultats identiques :", identiques)
if not identiques:
    sys.exit(1)
