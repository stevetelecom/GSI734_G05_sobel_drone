# releve_temps.py : tableau des temps (CPU, GPU, materiel a 300 MHz).
# Usage : python3 releve_temps.py data ["modele CPU"] ["modele GPU"]
# Les modeles par defaut sont ceux reellement utilises sur Colab (G05).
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

# Modele de CPU : argument, sinon la machine Colab du notebook CPU soumis
cpu_nom = sys.argv[2] if len(sys.argv) > 2 else "Intel Xeon @ 2.20 GHz (Colab, 2 vCPU)"
# Modele de GPU : argument, sinon celui inscrit dans gpu.log par le noyau CUDA
m = re.search(r"GPU\s+(.+?)\s+\|", open(os.path.join(d, "gpu.log")).read())
gpu_nom = sys.argv[3] if len(sys.argv) > 3 else (m.group(1) + " (Colab)" if m else "GPU (Colab)")

print("| Plateforme | Materiel / modele | Temps du noyau | Gain vs CPU |\n|---|---|---|---|")
print(f"| 1 - CPU (C++) | {cpu_nom} | {t_cpu:.2f} us | x1 |")
print(f"| 2 - GPU (CUDA C++) | {gpu_nom} | {t_gpu:.2f} us | {g(t_gpu)} |")
print(f"| 3 - Materiel (accelerateur seul) | simulation, 300 MHz | {t_hw:.2f} us ({int(cyc)} cycles) | {g(t_hw)} |")
print(f"| 3 - Materiel (total ecriture + calcul + lecture) | simulation, 300 MHz | {t_hw_tot:.2f} us ({int(cyc_tot)} cycles) | {g(t_hw_tot)} |")
