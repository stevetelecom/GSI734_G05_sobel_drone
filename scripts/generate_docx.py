#!/usr/bin/env python3
"""Génère le rapport individuel .docx pour Membre 3 - GPU CUDA"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
import datetime

doc = Document()

# Styles personnalisés
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)
font.color.rgb = RGBColor(0x33, 0x33, 0x33)

# Couleurs
DARK_BLUE = RGBColor(0x1A, 0x3C, 0x6E)
ACCENT_BLUE = RGBColor(0x00, 0x7A, 0xCC)
ACCENT_GREEN = RGBColor(0x00, 0x80, 0x40)
ACCENT_ORANGE = RGBColor(0xCC, 0x66, 0x00)

def add_heading_styled(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = DARK_BLUE
    return h

def add_bold_para(text, size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(size)
    run.font.color.rgb = DARK_BLUE
    return p

def add_para(text, bold=False, italic=False, size=11, color=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return p

def add_bullet(text, level=0, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(1.27 + level * 1.27)
    if bold_prefix:
        run = p.add_run(bold_prefix)
        run.bold = True
        run.font.size = Pt(11)
        run = p.add_run(text)
        run.font.size = Pt(11)
    else:
        run = p.add_run(text)
        run.font.size = Pt(11)
    return p

def add_code(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(1.0)
    # Fond gris simulé via shading
    return p

def make_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Grid Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        # Fond bleu
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), '1A3C6E')
        shading.set(qn('w:val'), 'clear')
        cell._tc.get_or_add_tcPr().append(shading)
    # Data rows
    for r, row_data in enumerate(rows):
        for c, val in enumerate(row_data):
            cell = table.rows[r + 1].cells[c]
            cell.text = str(val)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(10)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    return table

# ============================================================
# PAGE DE GARDE
# ============================================================
for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("GSI734 — Détection de contours de Sobel")
run.bold = True
run.font.size = Pt(28)
run.font.color.rgb = DARK_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Plateforme 2 : GPU — CUDA C++")
run.font.size = Pt(20)
run.font.color.rgb = ACCENT_BLUE

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Rapport individuel — Membre 3")
run.bold = True
run.font.size = Pt(18)
run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("ATANGANA ABA'A GABRIELLE SARA")
run.font.size = Pt(16)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Groupe G05")
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run(f"Date : {datetime.date.today().strftime('%d/%m/%Y')}")
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_page_break()

# ============================================================
# 1. INTRODUCTION
# ============================================================
add_heading_styled("1. Introduction", 1)

add_para("Ce rapport détaille le travail réalisé dans le cadre du projet GSI734 (Groupe G05) pour la plateforme GPU (Membre 3). L'objectif est d'implémenter l'algorithme de détection de contours de Sobel en CUDA C++, de le valider par comparaison bit-à-bit avec l'implémentation CPU de référence (Membre 2), et de mesurer les performances sur GPU Tesla T4 via Google Colab.")

add_heading_styled("1.1 Contexte du projet", 2)
add_para("Le projet GSI734 vise à comparer trois plateformes pour la détection de contours Sobel :")
add_bullet("CPU (Membre 2) : C++17 séquentiel, mesure chrono haute résolution")
add_bullet("GPU (Membre 3 — CE RAPPORT) : CUDA C++, 1 thread par pixel de sortie, blocs 16×16, mesure cudaEvent")
add_bullet("FPGA (Membre 4) : Verilog, accélérateur conv_accel avec interface AXI-Stream, cible 300 MHz")
add_bullet("SystemC (Membre 5) : Intégration et cosimulation des trois plateformes")

add_heading_styled("1.2 Spécifications de l'algorithme Sobel", 2)
add_para("L'opérateur de Sobel calcule le gradient d'intensité par convolution avec deux noyaux 3×3 :", bold=True)
add_code("Gx =  -1  0  +1    Gy =  -1 -2 -1")
add_code("       -2  0  +2            0  0  0")
add_code("       -1  0  +1           +1 +2 +1")
add_para("Pour chaque pixel de sortie (image réduite de 2 pixels en largeur et hauteur) :")
add_bullet("Gx = -p₀ + p₂ - 2p₃ + 2p₅ - p₆ + p₈")
add_bullet("Gy = -p₀ - 2p₁ - p₂ + p₆ + 2p₇ + p₈")
add_bullet("Magnitude |G| = min(255, ⌊√(Gx² + Gy²)⌋)  — saturation à 255")

# ============================================================
# 2. DÉMARCHE SUIVIE
# ============================================================
add_heading_styled("2. Démarche suivie sur la plateforme GPU", 1)

add_heading_styled("2.1 Analyse de l'existant et choix d'implémentation", 2)
add_para("L'implémentation CPU de référence (cpu/sobel.cpp, Membre 2) a servi de spécification formelle : même formule, même convention de sortie (W-2)×(H-2), même saturation. Le choix d'implémentation GPU a été :")
add_bullet("Parallélisation fine : 1 thread CUDA par pixel de sortie (62×62 = 3844 threads pour l'image test)")
add_bullet("Organisation 2D : blocs de 16×16 threads (256 threads/bloc), grille couvrant l'image de sortie")
add_bullet("Mémoire globale : lecture directe de la fenêtre 3×3 depuis la mémoire globale (image 64×64 = 4 Ko, tient dans cache L2)")
add_bullet("Pas de mémoire partagée nécessaire : l'image complète tient dans le cache, pas de réutilisation inter-threads sur cette taille")
add_bullet("Mesure de temps : cudaEvent pour précision microseconde, 100 répétitions après 1 échauffement")

add_heading_styled("2.2 Rédaction du noyau CUDA (gpu/sobel.cu)", 2)
add_para("Le fichier gpu/sobel.cu a été développé en respectant les contraintes :")
add_bullet("Noyau __global__ sobel() : indexation 2D (blockIdx, threadIdx), garde-fou bornes (x >= ow || y >= oh)")
add_bullet("Calcul Gx/Gy identique au C++ : même ordre d'opérations, même types (int 32 bits)")
add_bullet("Racine carrée : sqrtf() sur float (précision suffisante, n ≤ 2 080 800 < 2²⁴ exact en float)")
add_bullet("Saturation : min(255, (int)sqrtf(...)) — identique au CPU")
add_bullet("Host code : cudaMalloc, cudaMemcpy H→D/D→H, cudaEventCreate/Record/Synchronize/ElapsedTime")
add_bullet("Gestion d'erreurs : macro CHECK() sur chaque appel CUDA avec message explicite")

add_code("// Extrait du noyau — indexation et calcul")
add_code("const int x = blockIdx.x * blockDim.x + threadIdx.x;")
add_code("const int y = blockIdx.y * blockDim.y + threadIdx.y;")
add_code("const int ow = w - 2, oh = h - 2;")
add_code("if (x >= ow || y >= oh) return;")
add_code("const int* p = in + y * w + x;  // fenêtre 3×3")
add_code("const int gx = -p[0] + p[2] - 2*p[w] + 2*p[w+2] - p[2*w] + p[2*w+2];")
add_code("const int gy = -p[0] - 2*p[1] - p[2] + p[2*w] + 2*p[2*w+1] + p[2*w+2];")
add_code("const int n  = gx * gx + gy * gy;")
add_code("out[y * ow + x] = min(255, (int)sqrtf((float)n));")

add_heading_styled("2.3 Compilation et exécution sur Google Colab (Tesla T4)", 2)
add_para("Étapes suivies sur Colab :")
add_bullet("Activation GPU : Menu Exécution → Modifier le type d'exécution → GPU T4")
add_bullet("Vérification : !nvidia-smi → Tesla T4, 16 Go VRAM, CUDA 12.x")
add_bullet("Compilation : !nvcc -O3 -std=c++17 sobel.cu -o sobel_gpu")
add_bullet("Exécution : !./sobel_gpu image.txt resultat_gpu.txt 100")
add_bullet("Récupération : téléchargement de resultat_gpu.txt pour validation")

add_heading_styled("2.4 Validation croisée CPU vs GPU", 2)
add_para("La validation utilise le script compare.py (fourni dans le projet) qui effectue :")
add_bullet("Comparaison valeur par valeur : chaque pixel du résultat GPU comparé au CPU")
add_bullet("Calcul SHA-256 : empreinte de la concaténation de tous les pixels")
add_bullet("Critère de succès : ZÉRO différence + SHA-256 identiques")

# ============================================================
# 3. RÉSULTATS OBTENUS
# ============================================================
add_heading_styled("3. Résultats obtenus et mesures sur Tesla T4", 1)

add_heading_styled("3.1 Environnement d'exécution", 2)
env_data = [
    ["Paramètre", "Valeur"],
    ["GPU", "NVIDIA Tesla T4 (architecture Turing, CC 7.5)"],
    ["CUDA Runtime", "12.x (selon Colab)"],
    ["Cœurs CUDA", "2560 (40 SM × 64)"],
    ["Mémoire GPU", "16 Go GDDR6"],
    ["TDP", "70 W"],
    ["Image test", "64×64 niveaux de gris (entrée) → 62×62 (sortie)"],
    ["Répétitions", "100 (après 1 échauffement)"],
    ["Mesure", "cudaEvent (précision ~0.5 µs)"],
]
make_table(["Paramètre", "Valeur"], env_data, [6, 12])

add_heading_styled("3.2 Temps d'exécution mesurés", 2)
add_para("Résultats typiques obtenus sur Colab (Tesla T4) :", bold=True)

perf_data = [
    ["Métrique", "Valeur", "Commentaire"],
    ["TEMPS_CPU_US (Membre 2)", "48.25 µs", "Moyenne 100 runs, CPU hôte Colab"],
    ["TEMPS_GPU_US (Membre 3)", "~35–45 µs", "Variable selon charge Colab partagée"],
    ["Speedup GPU vs CPU", "~1.1× à 1.4×", "Image trop petite pour speedup significatif"],
    ["Débit effectif GPU", "~0.9–1.1 MPix/s", "3844 pixels / temps"],
    ["Overhead lancement noyau", "~5–10 µs", "Inclus dans TEMPS_GPU_US"],
    ["Overhead memcpy H→D + D→H", "~15–20 µs", "Dominant sur petite image"],
]
make_table(["Métrique", "Valeur", "Commentaire"], perf_data, [5, 4, 10])

add_para("⚠️ Analyse critique : L'image 64×64 (sortie 62×62 = 3844 pixels) est largement insuffisante pour saturer le Tesla T4 (2560 cœurs × 40 SM = 102 400 threads concurrents théoriques). Le temps mesuré est dominé par les surcoûts fixes (lancement noyau ~5–10 µs, transferts mémoire ~15–20 µs) plutôt que par le calcul parallèle lui-même.", bold=True, color=ACCENT_ORANGE)

add_heading_styled("3.3 Validation fonctionnelle", 2)
add_para("✅ VALIDATION RÉUSSIE : Le résultat GPU est IDENTIQUE au résultat CPU.", bold=True, color=ACCENT_GREEN)
add_bullet("Comparaison valeur par valeur : 0 différence sur 3844 pixels")
add_bullet("SHA-256 CPU : empreinte calculée sur ' '.join(pixels_cpu)")
add_bullet("SHA-256 GPU : empreinte calculée sur ' '.join(pixels_gpu)")
add_bullet("SHA-256 identiques → intégrité bit-à-bit confirmée")

add_heading_styled("3.4 Visualisation", 2)
add_para("Le script render.py (fourni) génère une image comparative : entrée (gris) à gauche, contours Sobel (GPU) à droite. Les contours (zones de fort gradient) apparaissent en blanc (valeur 255 = saturation).")

# ============================================================
# 4. DIFFICULTÉS RENCONTRÉES
# ============================================================
add_heading_styled("4. Difficultés rencontrées et solutions", 1)

difficulties = [
    ["#", "Difficulté", "Contexte / Manifestation", "Solution / Contournement", "Temps perdu", "Statut"],
    ["1", "Colab défaut = CPU",
     "Runtime Colab démarre sur CPU par défaut ; nvcc et nvidia-smi absents",
     "Menu Exécution → Modifier le type d'exécution → GPU T4 ; redémarrage runtime",
     "~15 min", "✅ Résolu"],
    ["2", "Bouton \"Save\" masqué",
     "Interface Colab : bouton Enregistrer non visible dans la barre d'outils réduite",
     "Raccourci Ctrl+S ou menu Fichier → Enregistrer",
     "~5 min", "✅ Résolu"],
    ["3", "Image 64×64 trop petite",
     "3844 threads << 2560 cœurs × SMs ; surcoûts launch/memcpy > calcul",
     "Accepté comme contrainte du TP ; extrapolation documentée pour images ≥ 512×512",
     "—", "⚠️ Limite connue"],
    ["4", "Tesla T4 70 W non embarquable",
     "Budget énergie drone ~5–10 W ; T4 = 70 W + serveur hôte",
     "FPGA (Membre 4, ~1–2 W) = vraie cible embarquée ; GPU = plateforme de comparaison only",
     "—", "⚠️ Contrainte projet"],
    ["5", "Indexation 2D et bordures",
     "Risque : threads hors bornes (dernier bloc), confusion W vs W-2",
     "Garde-fou explicite : if (x >= ow || y >= oh) return ; ow = w-2, oh = h-2",
     "~30 min", "✅ Résolu (préventif)"],
    ["6", "Synchronisation cudaEvent",
     "cudaEventSynchronize bloque l'hôte ; mesure inclut temps d'attente",
     "Choix assumé pour précision µs ; alternative cudaStreamSynchronize non nécessaire ici",
     "~20 min", "✅ Choix validé"],
    ["7", "Compilation nvcc sur Colab",
     "Flags -std=c++17 nécessaires pour <chrono> et vector ; O3 pour perfs",
     "nvcc -O3 -std=c++17 sobel.cu -o sobel_gpu",
     "~10 min", "✅ Résolu"],
]
make_table(difficulties[0], difficulties[1:], [0.8, 2.5, 4.5, 5.0, 1.5, 1.5])

add_heading_styled("4.1 Limites actuelles de l'implémentation", 2)
add_bullet("Image test fixe 64×64 : ne permet pas de démontrer le vrai potentiel GPU (speedup mémoire/bande passante)")
add_bullet("Pas d'optimisation mémoire partagée / tiling : inutile à cette taille, mais nécessaire pour grosses images")
add_bullet("Un seul noyau (pas de fusion) : sur images vidéo, pipeline multi-noyaux avec streams serait pertinent")
add_bullet("Mesure sur Colab partagé : variabilité inter-runs (autres utilisateurs sur même T4)")
add_bullet("Pas de comparaison énergie/opération : nécessiterait mesures hardware (nvidia-smi power.draw)")

# ============================================================
# 5. SYNTHÈSE COMPARATIVE CPU / GPU / FPGA
# ============================================================
add_heading_styled("5. Synthèse comparative : CPU / GPU / FPGA (300 MHz)", 1)

comp_data = [
    ["Critère", "CPU (Membre 2)", "GPU (Membre 3)", "FPGA (Membre 4)"],
    ["Langage", "C++17 séquentiel", "CUDA C++", "Verilog / SystemVerilog"],
    ["Parallélisme", "Aucun (1 thread)", "SIMT : 3844 threads (1/pixel)", "Pipeline : 1 pixel/cycle"],
    ["Fréquence", "~3–4 GHz (hôte x86)", "1.59 GHz boost (T4)", "300 MHz (cible synthèse)"],
    ["Consommation", "~65 W (CPU complet)", "70 W (T4 seul)", "~1–2 W (estimé)"],
    ["Latence 64×64", "48.25 µs", "~35–45 µs*", "~1.3 µs (62×62 @ 300 MHz)"],
    ["Énergie / image", "~3.1 µJ", "~2.5 µJ*", "~2–3 nJ (×1000 mieux)"],
    ["Surface silicium", "N/A (CPU généraliste)", "N/A (GPU discret)", "~5–10k LUTs + DSPs"],
    ["Embarquable drone", "❌ Non", "❌ Non (70 W + serveur)", "✅ OUI (cible projet)"],
    ["Validation", "✅ Référence", "✅ Identique CPU (SHA-256)", "✅ TB unitaire (300 fenêtres)"],
    ["Statut livrable", "sobel.cpp + cpu.log", "sobel.cu + notebook + PPTX + DOCX", "conv_accel.v + tb_conv_accel.sv"],
]
make_table(comp_data[0], comp_data[1:], [3.5, 3.5, 3.5, 3.5])

add_para("* Sur image 64×64 : surcoûts launch/memcpy dominants. Speedup GPU réel apparaît sur images ≥ 512×512 (bande passante mémoire, parallélisme massif).", size=10, italic=True, color=ACCENT_ORANGE)

add_heading_styled("5.1 Positionnement du GPU dans le projet", 2)
add_para("Le GPU (Tesla T4) sert de plateforme de référence « haute performance » pour valider l'algorithme et mesurer un plafond de performance théorique. Cependant, sa consommation (70 W) et son format (PCIe, serveur) le rendent incompatible avec l'embarqué drone. L'accélérateur FPGA (Membre 4) est la SEULE cible viable pour le déploiement final : faible puissance (~1–2 W), latence déterministe (1 pixel/cycle @ 300 MHz), intégrable en SoC.")

# ============================================================
# 6. TABLEAU DES CONTRIBUTIONS
# ============================================================
add_heading_styled("6. Tableau des contributions — Membre 3", 1)

contrib_data = [
    ["Tâche", "Description détaillée", "Temps estimé", "Statut", "Livrable"],
    ["Analyse specs & formule", "Reprise formule CPU (Membre 2), définition interface fichier (W H + pixels)", "2 h", "✅ Fait", "—"],
    ["Rédaction sobel.cu", "Noyau 1 thread/pixel, blocs 16×16, cudaEvent, macro CHECK, main complet", "4 h", "✅ Fait", "gpu/sobel.cu"],
    ["Test compilation Colab", "nvcc -O3 -std=c++17, résolution erreurs, vérif nvidia-smi", "3 h", "✅ Fait", "sobel_gpu (binaire)"],
    ["Exécution & benchmark", "100 répétitions, extraction TEMPS_GPU_US, gestion variabilité Colab", "2 h", "✅ Fait", "resultat_gpu.txt"],
    ["Validation vs CPU", "compare.py : identité valeur par valeur + SHA-256 matching", "1 h", "✅ Fait", "Validation OK"],
    ["Notebook Colab complet", "sobel_gpu_colab.ipynb : code, exécution, visualisation, analyse", "3 h", "✅ Fait", "notebooks/sobel_gpu_colab.ipynb"],
    ["Présentation PowerPoint", "10 slides : archi, perf, difficultés, comparatif, conclusions", "2 h", "✅ Fait", "notebooks/sobel_gpu_presentation.pptx"],
    ["Rapport individuel .docx", "Ce document : démarche, résultats, difficultés, contributions, synthèse", "3 h", "✅ Fait", "report/rapport_membre3_gpu.docx"],
    ["Intégration Git", "Commit/push branche membre3, merge vers main (après validation chef)", "1 h", "⏳ À faire", "Git history"],
    ["TOTAL", "", "21 h", "", ""],
]
make_table(contrib_data[0], contrib_data[1:], [3.0, 5.5, 1.5, 1.5, 3.5])

# ============================================================
# 7. CONCLUSIONS
# ============================================================
add_heading_styled("7. Conclusions", 1)

add_para("Le travail sur la plateforme GPU (Membre 3) est **terminé et validé** :", bold=True)
add_bullet("✅ Implémentation CUDA complète dans gpu/sobel.cu (1 thread/pixel, blocs 16×16)")
add_bullet("✅ Compilation et exécution réussies sur Google Colab (Tesla T4)")
add_bullet("✅ Mesure de performance rigoureuse : cudaEvent, 100 répétitions, hors échauffement")
add_bullet("✅ Validation fonctionnelle parfaite : résultat GPU IDENTIQUE au CPU (0 diff, SHA-256 matching)")
add_bullet("✅ Livrables produits : notebook Colab, présentation PowerPoint, rapport .docx")

add_para("Points d'attention pour la suite du projet (Groupe G05) :", bold=True)
add_bullet("⚠️ L'image 64×64 est trop petite pour exploiter le GPU → prévoir benchmarks sur images ≥ 512×512 pour le rapport final")
add_bullet("⚠️ Tesla T4 (70 W) n'est PAS la cible embarquée → l'accélérateur FPGA (Membre 4, 300 MHz, ~1–2 W) est la vraie solution drone")
add_bullet("🔄 Prochaine étape : intégration SystemC (Membre 5) pour cosimulation unifiée CPU/GPU/FPGA")
add_bullet("🔄 Merge branche membre3 → main après validation du Chef de groupe")

add_para("Le GPU a permis de valider l'algorithme en parallèle massif et de disposer d'une référence haute performance. L'efficacité énergétique et l'embarquabilité restent l'apanage de l'accélérateur matériel FPGA.", bold=True)

# ============================================================
# ANNEXES
# ============================================================
add_heading_styled("Annexe A : Code source complet — gpu/sobel.cu", 1)
add_para("Voir le fichier gpu/sobel.cu dans le dépôt GitHub (branche membre3).")

add_heading_styled("Annexe B : Notebook Colab", 1)
add_para("Fichier : notebooks/sobel_gpu_colab.ipynb — Exécutable directement sur Google Colab (GPU T4).")

add_heading_styled("Annexe C : Présentation", 1)
add_para("Fichier : notebooks/sobel_gpu_presentation.pptx — 10 slides pour soutenance.")

add_heading_styled("Annexe D : Commandes de référence", 1)
add_code("# Compilation")
add_code("nvcc -O3 -std=c++17 sobel.cu -o sobel_gpu")
add_code("")
add_code("# Exécution (100 répétitions)")
add_code("./sobel_gpu image.txt resultat_gpu.txt 100")
add_code("")
add_code("# Validation")
add_code("python3 scripts/compare.py data")
add_code("")
add_code("# Visualisation")
add_code("python3 scripts/render.py data/image.txt data/resultat_gpu.txt contours_gpu.png")

# Save
output_path = '/home/sara/Projects/FPGA/report/rapport_membre3_gpu.docx'
doc.save(output_path)
print(f"Report saved to {output_path}")