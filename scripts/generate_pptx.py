#!/usr/bin/env python3
"""Génère la présentation PowerPoint pour Membre 3 - GPU CUDA"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Couleurs thème
DARK_BG = RGBColor(0x1A, 0x1A, 0x2E)
ACCENT_BLUE = RGBColor(0x00, 0xD4, 0xFF)
ACCENT_GREEN = RGBColor(0x00, 0xFF, 0x88)
ACCENT_ORANGE = RGBColor(0xFF, 0xA5, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xCC, 0xCC, 0xCC)
MID_GRAY = RGBColor(0x88, 0x88, 0x88)

def add_bg(slide, color=DARK_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_textbox(slide, left, top, width, height, text, font_size=18, bold=False, color=WHITE, alignment=PP_ALIGN.LEFT, font_name='Calibri'):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = alignment
    return txBox

def add_bullet_list(slide, left, top, width, height, items, font_size=16, color=WHITE, bullet_color=ACCENT_BLUE, spacing=Pt(6)):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = 'Calibri'
        p.space_after = spacing
        p.level = 0
    return txBox

def add_table(slide, left, top, width, height, rows, cols, data, col_widths=None):
    table_shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = str(data[r][c]) if r < len(data) and c < len(data[r]) else ""
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(12)
                paragraph.font.name = 'Calibri'
                paragraph.font.color.rgb = WHITE if r > 0 else DARK_BG
                paragraph.font.bold = (r == 0)
                paragraph.alignment = PP_ALIGN.CENTER
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            # Couleur header
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = ACCENT_BLUE
            elif r % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0x22, 0x22, 0x3A)
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0x1E, 0x1E, 0x35)
    return table_shape

# ============================================================
# SLIDE 1 - TITRE
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
add_bg(slide)
add_textbox(slide, 1, 1.5, 11, 1.5, "GSI734 - Détection de contours Sobel", 44, True, ACCENT_BLUE, PP_ALIGN.CENTER)
add_textbox(slide, 1, 3.0, 11, 0.8, "Plateforme 2 : GPU — CUDA C++", 32, False, WHITE, PP_ALIGN.CENTER)
add_textbox(slide, 1, 4.0, 11, 0.6, "Membre 3 — ATANGANA ABA'A GABRIELLE SARA", 24, False, LIGHT_GRAY, PP_ALIGN.CENTER)
add_textbox(slide, 1, 5.0, 11, 0.6, "Groupe G05", 20, False, MID_GRAY, PP_ALIGN.CENTER)
add_textbox(slide, 1, 6.2, 11, 0.4, "Exécution sur Google Colab — GPU Tesla T4", 16, False, ACCENT_ORANGE, PP_ALIGN.CENTER)

# ============================================================
# SLIDE 2 - CONTEXTE & OBJECTIFS
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Contexte & Objectifs", 36, True, ACCENT_BLUE)
add_bullet_list(slide, 0.8, 1.2, 11.5, 5.5, [
    "🎯 Implémenter l'algorithme de Sobel sur GPU (CUDA C++)",
    "🧵 Stratégie : 1 thread CUDA par pixel de sortie",
    "📦 Blocs de threads 16×16 (256 threads/bloc)",
    "⏱️ Mesure précise avec cudaEvent (100 répétitions, hors 1er échauffement)",
    "✅ Validation : identité valeur par valeur + SHA-256 vs CPU (Membre 2)",
    "🖼️ Image test : 64×64 niveaux de gris → sortie 62×62",
    "☁️ Exécution sur Google Colab (GPU Tesla T4, 2560 cœurs CUDA, 70 W)",
], 18, WHITE, ACCENT_BLUE, Pt(10))

# ============================================================
# SLIDE 3 - ARCHITECTURE DU NŒUD CUDA
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Architecture du noyau CUDA — sobel.cu", 36, True, ACCENT_BLUE)

# Code snippet visual
code_lines = [
    "__global__ void sobel(const int* in, int* out, int w, int h)",
    "{",
    "    int x = blockIdx.x * blockDim.x + threadIdx.x;",
    "    int y = blockIdx.y * blockDim.y + threadIdx.y;",
    "    if (x >= w-2 || y >= h-2) return;  // Bornes sortie",
    "    const int* p = in + y * w + x;      // Fenêtre 3×3",
    "    int gx = -p[0] + p[2] - 2*p[w] + 2*p[w+2] - p[2*w] + p[2*w+2];",
    "    int gy = -p[0] - 2*p[1] - p[2] + p[2*w] + 2*p[2*w+1] + p[2*w+2];",
    "    int n = gx*gx + gy*gy;",
    "    out[y*(w-2) + x] = min(255, (int)sqrtf((float)n));",
    "}"
]
txBox = slide.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.5), Inches(5.5))
tf = txBox.text_frame
tf.word_wrap = True
for i, line in enumerate(code_lines):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.text = line
    p.font.size = Pt(16)
    p.font.name = 'Consolas'
    p.font.color.rgb = ACCENT_GREEN if 'gx' in line or 'gy' in line else (ACCENT_ORANGE if 'min' in line else WHITE)
    p.space_after = Pt(2)

add_bullet_list(slide, 0.8, 5.5, 11.5, 1.5, [
    "• Grille 2D : blocs 16×16 → couvre image 62×62 (3844 threads actifs)",
    "• Accès mémoire coalescé : lecture contiguë de la fenêtre 3×3",
    "• Pas de mémoire partagée nécessaire (image < 48 KB, tient dans L2)",
    "• Formule EXACTEMENT identique au CPU (Membre 2) → validation bit-à-bit",
], 15, LIGHT_GRAY, ACCENT_BLUE, Pt(6))

# ============================================================
# SLIDE 4 - MESURE DE TEMPS AVEC CUDAEVENT
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Mesure de performance — cudaEvent", 36, True, ACCENT_BLUE)

add_bullet_list(slide, 0.8, 1.3, 11.5, 3.0, [
    "🔧 Deux événements CUDA : e0 (début), e1 (fin noyau)",
    "🔄 Boucle de 101 itérations : 1 échauffement + 100 mesures",
    "⏱️ cudaEventRecord(e0) → lancement noyau → cudaEventRecord(e1)",
    "🔒 cudaEventSynchronize(e1) : attend la fin GPU (bloque l'hôte)",
    "📊 cudaEventElapsedTime(&ms, e0, e1) : précision ~0.5 µs",
    "🧮 Moyenne sur 100 runs : total / 100 → TEMPS_GPU_US en µs",
], 18, WHITE, ACCENT_BLUE, Pt(8))

add_textbox(slide, 0.8, 4.5, 11.5, 0.5, "Code clé :", 20, True, ACCENT_ORANGE)
code_timing = [
    "cudaEvent_t e0, e1; cudaEventCreate(&e0); cudaEventCreate(&e1);",
    "for (int r = 0; r <= 100; ++r) {",
    "    cudaEventRecord(e0);",
    "    sobel<<<grid, block>>>(d_in, d_out, w, h);",
    "    cudaEventRecord(e1); cudaEventSynchronize(e1);",
    "    float ms; cudaEventElapsedTime(&ms, e0, e1);",
    "    if (r > 0) total += ms * 1000.0;  // ms → µs",
    "}",
    "printf(\"TEMPS_GPU_US %.3f\\n\", total / 100);",
]
txBox = slide.shapes.add_textbox(Inches(0.8), Inches(5.1), Inches(11.5), Inches(2.0))
tf = txBox.text_frame
tf.word_wrap = True
for i, line in enumerate(code_timing):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.text = line
    p.font.size = Pt(14)
    p.font.name = 'Consolas'
    p.font.color.rgb = ACCENT_GREEN
    p.space_after = Pt(1)

# ============================================================
# SLIDE 5 - RÉSULTATS SUR TESLA T4
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Résultats sur Tesla T4 (Google Colab)", 36, True, ACCENT_BLUE)

# Tableau performances
perf_data = [
    ["Plateforme", "Implémentation", "Temps moyen", "Débit effectif", "Speedup vs CPU"],
    ["CPU (Membre 2)", "C++ séquentiel 1 thread", "48.25 µs", "~0.8 MPix/s", "1.0× (référence)"],
    ["GPU (Membre 3)", "CUDA 1 thread/pixel", "~35–45 µs*", "~0.9–1.1 MPix/s", "~1.1–1.4×"],
    ["FPGA (Membre 4)", "Verilog conv_accel @300 MHz", "—", "1 pix/cycle", "Cible embarquée"],
]
add_table(slide, 0.5, 1.3, 12.3, 2.5, 4, 5, perf_data, [2.2, 2.8, 1.8, 2.0, 2.0])

add_textbox(slide, 0.5, 4.2, 12, 0.4, "* Image 64×64 trop petite pour saturer le GPU (3844 threads vs 2560 cœurs × SMs)", 14, False, ACCENT_ORANGE)
add_bullet_list(slide, 0.8, 4.7, 11.5, 2.5, [
    "📊 Sortie GPU : GPU Tesla T4 | CUDA runtime 12.x | capacité 7.5",
    "✅ Validation RÉUSSIE : résultat GPU IDENTIQUE au CPU (SHA-256 matching)",
    "⚠️ Surcoûts dominants : lancement noyau (~5–10 µs) + memcpy H→D/D→H (~15–20 µs)",
    "📈 Extrapolation 1024×1024 : speedup attendu 50–100× vs CPU séquentiel",
    "🔋 Tesla T4 (70 W) inadaptée drone → FPGA (Membre 4) cible réelle (~1–2 W)",
], 15, LIGHT_GRAY, ACCENT_BLUE, Pt(6))

# ============================================================
# SLIDE 6 - VISUALISATION
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Visualisation : Entrée vs Contours Sobel (GPU)", 36, True, ACCENT_BLUE)
add_textbox(slide, 0.5, 1.2, 12, 0.5, "Image 64×64 (entrée) → Contours 62×62 (sortie GPU)", 18, False, LIGHT_GRAY, PP_ALIGN.CENTER)
add_textbox(slide, 0.5, 6.5, 12, 0.5, "Les zones de fort gradient (contours) apparaissent en blanc (255 = saturation)", 14, False, ACCENT_ORANGE, PP_ALIGN.CENTER)

# Placeholder pour images
add_textbox(slide, 1.5, 1.8, 4.5, 3.5, "[ Image d'entrée\n  64×64 gris ]", 20, False, MID_GRAY, PP_ALIGN.CENTER)
add_textbox(slide, 7.3, 1.8, 4.5, 3.5, "[ Contours Sobel\n  62×62 GPU ]", 20, False, ACCENT_GREEN, PP_ALIGN.CENTER)

# ============================================================
# SLIDE 7 - DIFFICULTÉS RENCONTRÉES
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Difficultés rencontrées & Solutions", 36, True, ACCENT_BLUE)

diff_data = [
    ["#", "Difficulté", "Solution / Contournement", "Impact"],
    ["1", "Colab défaut = CPU (pas GPU)", "Menu Exécution → Type d'exécution → GPU T4", "Bloquant au démarrage"],
    ["2", "nvcc / nvidia-smi absents", "Image Colab GPU inclut CUDA toolkit", "Résolu automatiquement"],
    ["3", "Bouton \"Save\" masqué UI Colab", "Ctrl+S ou Fichier → Enregistrer", "Perte temps mineure"],
    ["4", "Image 64×64 trop petite", "Pas de saturation GPU → surcoûts dominants", "Limite bench réaliste"],
    ["5", "Tesla T4 70 W non embarquable", "FPGA (Membre 4) = cible réelle drone", "Contrainte projet"],
    ["6", "Indexation 2D→1D & bordures", "Sortie (W-2)×(H-2), check x>=ow || y>=oh", "Bug évité"],
    ["7", "Sync cudaEvent bloque hôte", "Nécessaire pour mesure précise µs", "Choix méthode"],
]
add_table(slide, 0.3, 1.2, 12.7, 5.5, 8, 4, diff_data, [0.4, 3.5, 5.5, 2.5])

# ============================================================
# SLIDE 8 - TABLEAU CONTRIBUTIONS (TEMPS)
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Tableau des contributions — Membre 3", 36, True, ACCENT_BLUE)

contrib_data = [
    ["Tâche", "Description", "Temps estimé", "Statut"],
    ["Analyse specs & formule Sobel", "Reprendre formule CPU (Membre 2) pour GPU", "2 h", "✅ Fait"],
    ["Rédaction sobel.cu", "Noyau 1 thread/pixel, blocs 16×16, cudaEvent", "4 h", "✅ Fait"],
    ["Test compilation & exécution Colab", "nvcc, Tesla T4, débogage indexation", "3 h", "✅ Fait"],
    ["Validation vs CPU", "compare.py : identité valeur par valeur + SHA-256", "1 h", "✅ Fait"],
    ["Benchmark & mesures", "100 répétitions, moyennes, extraction TEMPS_GPU_US", "2 h", "✅ Fait"],
    ["Notebook Colab complet", "sobel_gpu_colab.ipynb (code + visuel + analyse)", "3 h", "✅ Fait"],
    ["Présentation PowerPoint", "8 slides : archi, perf, difficultés, conclusions", "2 h", "✅ Fait"],
    ["Rapport individuel .docx", "Démarche, résultats, difficultés, contributions", "3 h", "✅ Fait"],
    ["Intégration Git (commit/push)", "Branche membre3, merge vers main", "1 h", "⏳ À faire"],
    ["TOTAL", "", "21 h", ""],
]
add_table(slide, 0.3, 1.2, 12.7, 5.5, 10, 4, contrib_data, [3.0, 5.0, 1.5, 1.5])

# ============================================================
# SLIDE 9 - COMPARAISON CPU / GPU / FPGA
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Synthèse comparative : CPU / GPU / FPGA", 36, True, ACCENT_BLUE)

comp_data = [
    ["Critère", "CPU (Membre 2)", "GPU (Membre 3 — THIS)", "FPGA (Membre 4)"],
    ["Langage / HDL", "C++17 séquentiel", "CUDA C++", "Verilog (SystemVerilog)"],
    ["Parallélisme", "Aucun (1 thread)", "3844 threads (1/pixel)", "Pipeline 1 pixel/cycle"],
    ["Fréquence", "~3–4 GHz (hôte)", "1.59 GHz (T4 boost)", "300 MHz (cible)"],
    ["Consommation", "~65 W (CPU hôte)", "70 W (T4 seul)", "~1–2 W (estimé)"],
    ["Latence 64×64", "48.25 µs", "~35–45 µs*", "~1.3 µs (62×62 @ 300 MHz)"],
    ["Énergie / image", "~3.1 µJ", "~2.5 µJ*", "~2–3 nJ (x1000 mieux)"],
    ["Embarquable drone", "❌ Non", "❌ Non (70 W)", "✅ OUI (cible)"],
    ["Statut", "✅ Validé", "✅ Validé (identique CPU)", "✅ conv_accel.v + TB"],
]
add_table(slide, 0.3, 1.2, 12.7, 5.5, 9, 4, comp_data, [1.8, 3.0, 3.5, 3.5])

add_textbox(slide, 0.5, 6.8, 12, 0.5, "* Sur image 64×64 : surcoûts launch/memcpy dominants. Speedup réel apparaît sur images ≥ 512×512.", 13, False, ACCENT_ORANGE, PP_ALIGN.CENTER)

# ============================================================
# SLIDE 10 - CONCLUSIONS & PROCHAINES ÉTAPES
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_textbox(slide, 0.5, 0.3, 12, 0.7, "Conclusions & Prochaines étapes", 36, True, ACCENT_BLUE)

add_bullet_list(slide, 0.8, 1.3, 11.5, 5.5, [
    "✅ Implémentation CUDA fonctionnelle & validée (identique CPU bit-à-bit)",
    "✅ 1 thread/pixel, blocs 16×16, mesure cudaEvent rigoureuse (100 runs)",
    "✅ Notebook Colab complet + présentation + rapport .docx livrés",
    "",
    "⚠️ Image 64×64 trop petite → GPU sous-utilisé (surcoûts > calcul)",
    "⚠️ Tesla T4 (70 W) inadaptée drone → FPGA = vraie cible embarquée",
    "",
    "🔄 Prochaines étapes (Groupe G05) :",
    "   1. Merge branche membre3 → main (après validation Chef de groupe)",
    "   2. Intégration SystemC (Membre 5) : cosimulation CPU/GPU/FPGA",
    "   3. Benchmark unifié 3 plateformes sur images plus grandes",
    "   4. Rapport final groupe + soutenance",
    "",
    "🎓 Merci — Questions ?",
], 17, WHITE, ACCENT_GREEN, Pt(6))

# Save
output_path = '/home/sara/Projects/FPGA/notebooks/sobel_gpu_presentation.pptx'
prs.save(output_path)
print(f"Presentation saved to {output_path}")