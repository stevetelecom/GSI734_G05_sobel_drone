# releve_temps.py : tableau des temps (CPU, GPU, materiel a 300 MHz).  Usage : python3 releve_temps.py data
import os, re, sys

d = sys.argv[1]
def cherche(log, cle):
    m = re.search(cle + r"\s+([0-9.]+)", open(os.path.join(d, log)).read())
    if not m: sys.exit(f"{cle} introuvable dans {log}")
    return float(m.group(1))

t_cpu, t_gpu = cherche("cpu.log", "TEMPS_CPU_US"), cherche("gpu.log", "TEMPS_GPU_US")
cyc, cyc_tot = cherche("hw.log", "CYCLES_ACCEL"), cherche("hw.log", "CYCLES_TOTAL")
t_hw, t_hw_tot = cyc / 300e6 * 1e6, cyc_tot / 300e6 * 1e6        # cycles / 300 MHz, en microsecondes
g = lambda t: f"x{t_cpu / t:.2f}"
print("| Plateforme | Materiel / modele | Temps du noyau | Gain vs CPU |\n|---|---|---|---|")
print(f"| 1 - CPU (C++) | a consigner (Colab) | {t_cpu:.2f} us | x1 |")
print(f"| 2 - GPU (CUDA C++) | T4 ou A100 (Colab) | {t_gpu:.2f} us | {g(t_gpu)} |")
print(f"| 3 - Materiel (accelerateur seul) | simulation, 300 MHz | {t_hw:.2f} us ({int(cyc)} cycles) | {g(t_hw)} |")
print(f"| 3 - Materiel (total ecriture + calcul + lecture) | simulation, 300 MHz | {t_hw_tot:.2f} us ({int(cyc_tot)} cycles) | {g(t_hw_tot)} |")
