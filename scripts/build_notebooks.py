import base64, json, sys, os

image, taille = sys.argv[1], sys.argv[2]
lire = lambda p: open(p).read()
b64 = base64.b64encode(open(image, "rb").read()).decode()
ext = os.path.splitext(image)[1]

def code(src): return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": src.splitlines(True)}
def md(src):   return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(True)}
def ecrire(nom, contenu): return code(f"%%writefile {nom}\n{contenu}")

commun = [
    code(f"import base64\nopen('image_originale{ext}','wb').write(base64.b64decode('{b64}'))\nprint('image d origine ecrite')"),
    ecrire("prepare.py", lire("scripts/prepare.py")),
    code(f"!python3 prepare.py image_originale{ext} image.txt {taille}"),
]
env_py = code("# Versions Python et bibliotheques (a consigner dans le README)\nimport sys, PIL, numpy, matplotlib\nprint('Python', sys.version.split()[0], '| Pillow', PIL.__version__, '| NumPy', numpy.__version__, '| Matplotlib', matplotlib.__version__)")
def telecharge(nom, fichiers):
    return code("# Telecharge les resultats (ne fait rien hors Colab)\nimport zipfile\nwith zipfile.ZipFile('%s', 'w') as z:\n    for f in %r: z.write(f)\ntry:\n    from google.colab import files\n    files.download('%s')\nexcept ImportError:\n    print('hors Colab : archive %s creee, pas de telechargement')" % (nom, fichiers, nom, nom))
def rendu(res, nom):
    return [ecrire("render.py", lire("scripts/render.py")),
            code(f"!python3 render.py image.txt {res} {nom}\nfrom IPython.display import Image, display\ndisplay(Image('{nom}'))")]

cpu = [md("# GSI734 - Plateforme 1 : CPU (C++)"),
       code("# Materiel exact (a consigner dans le rapport)\n!lscpu | grep -E 'Model name|^CPU\\(s\\)|MHz'\n!g++ --version | head -1"),
       env_py, *commun,
       ecrire("sobel.cpp", lire("cpu/sobel.cpp")),
       code("!g++ -O2 -std=c++17 -o sobel_cpu sobel.cpp\n!./sobel_cpu image.txt resultat_cpu.txt 100 | tee cpu.log"),
       *rendu("resultat_cpu.txt", "contours_cpu.png"),
       telecharge("resultats_cpu.zip", ["image.txt", "resultat_cpu.txt", "cpu.log", "contours_cpu.png"])]

gpu = [md("# GSI734 - Plateforme 2 : GPU (CUDA C++)"),
       code("# Materiel exact (a consigner dans le rapport)\n!nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv\n!nvcc --version | tail -2\n"
            "import subprocess\nassert subprocess.run(['nvidia-smi'], capture_output=True).returncode == 0, 'Activer un GPU : Execution > Modifier le type d execution > GPU'"),
       env_py, *commun,
       ecrire("sobel.cu", lire("gpu/sobel.cu")),
       code("!nvcc -O2 -arch=native -o sobel_gpu sobel.cu || nvcc -O2 -arch=sm_75 -o sobel_gpu sobel.cu\n!./sobel_gpu image.txt resultat_gpu.txt 100 | tee gpu.log"),
       ecrire("sobel.cpp", lire("cpu/sobel.cpp")),
       ecrire("compare_gpu.py", "import sys\na=open('resultat_cpu.txt').read().split(); b=open('resultat_gpu.txt').read().split()\nprint('CPU vs GPU :', 'IDENTIQUE' if a==b else 'DIFFERENT')\nassert a==b"),
       code("!g++ -O2 -std=c++17 -o sobel_cpu sobel.cpp && ./sobel_cpu image.txt resultat_cpu.txt 100 | tee cpu.log\n!python3 compare_gpu.py"),
       *rendu("resultat_gpu.txt", "contours_gpu.png"),
       telecharge("resultats_gpu.zip", ["image.txt", "resultat_gpu.txt", "gpu.log", "resultat_cpu.txt", "cpu.log", "contours_gpu.png"])]

def nb(cells): return {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": []}, "kernelspec": {"name": "python3", "display_name": "Python 3"}}, "nbformat": 4, "nbformat_minor": 0}
os.makedirs("notebooks", exist_ok=True)
# 3e argument optionnel : liste des notebooks a regenerer, ex. "GSI734_GPU" (defaut : les deux)
cibles = sys.argv[3].split(",") if len(sys.argv) > 3 else ["GSI734_CPU", "GSI734_GPU"]
for nom, cells in (("GSI734_CPU", cpu), ("GSI734_GPU", gpu)):
    if nom not in cibles:
        continue
    json.dump(nb(cells), open(f"notebooks/{nom}.ipynb", "w"), indent=1);  print("ecrit : notebooks/%s.ipynb" % nom)