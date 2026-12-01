# prepare.py : image JPG/PNG -> recadrage carre centre -> niveaux de gris -> image.txt ("L H" puis H lignes de L pixels 0..255)
# Usage : python3 prepare.py image_originale.jpg image.txt 64   (+ 4e argument optionnel : apercu.png agrandi pour verifier a l'oeil)
import os, sys
import numpy as np
from PIL import Image, ImageOps

src, dst, taille = sys.argv[1], sys.argv[2], int(sys.argv[3])
gris = ImageOps.fit(Image.open(src).convert("L"), (taille, taille), method=Image.LANCZOS)   # recadre au centre, sans deformer
pixels = np.asarray(gris, dtype=np.uint8)
os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)      # cree data/ si absent (git ne garde pas les dossiers vides)
with open(dst, "w") as f:
    f.write(f"{taille} {taille}\n")
    for ligne in pixels:
        f.write(" ".join(map(str, ligne)) + "\n")
if len(sys.argv) > 4:                                        # apercu agrandi (x8, sans lissage) pour controle visuel
    gris.resize((taille * 8, taille * 8), Image.NEAREST).save(sys.argv[4])
print(f"{dst} ecrit : {taille}x{taille}")
