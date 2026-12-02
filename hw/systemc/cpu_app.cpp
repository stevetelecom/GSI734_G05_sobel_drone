// cpu_app.cpp : application CPU en C++ (compilee par xsc, liee a SystemVerilog par DPI-C).
// tb_top.sv appelle cpu_step() UNE FOIS PAR PERIODE, au front descendant : la fonction est une machine
// d'etats qui lit 'done' et 'rdata', puis fixe les signaux du CPU (valables jusqu'au prochain appel).
// Meme algorithme que la boucle : pour chaque fenetre -> 9 ecritures, start, attente de done, lecture.
#include <svdpi.h>
#include <fstream>
#include <iostream>
#include <vector>

namespace {
enum Etat { ATTENTE_RESET, STABILISATION, ECRITURE, DEMARRAGE, ARRET_START, ATTENTE_DONE, LECTURE, FINI };
Etat etat = ATTENTE_RESET;
bool debut = true;
int compteur = 0, polls = 0, w = 0, h = 0, x = 1, y = 1, k = 0;
std::vector<int> in, out;
long long cycles = 0, cyc_accel = 0;                       // cycles totaux / cycles start->done
int o_we = 0, o_waddr = 0, o_wdata = 0, o_start = 0, o_raddr = 0, o_fin = 0;   // sorties vers le RTL

bool charge_image() {                                      // format : "L H" puis H lignes de L pixels
    std::ifstream f("image.txt");
    if (!(f >> w >> h)) return false;
    in.assign(w * h, 0);  out.assign((w - 2) * (h - 2), 0);
    for (auto& v : in) f >> v;
    return true;
}
void termine(bool ok) {                                    // ecrit resultat_hw.txt et leve 'fin'
    if (ok) {
        std::ofstream o("resultat_hw.txt");                // meme format que CPU et GPU
        o << w - 2 << " " << h - 2 << "\n";
        for (int j = 0; j < h - 2; ++j) {
            for (int i = 0; i < w - 2; ++i) o << out[j * (w - 2) + i] << (i < w - 3 ? " " : "");
            o << "\n";
        }
        std::cout << "CYCLES_TOTAL " << cycles << "\nCYCLES_ACCEL " << cyc_accel << std::endl;
    }
    o_fin = 1;  etat = FINI;
}
void ecrit_pixel() {                                       // 1 des 9 pixels du voisinage -> memoire d'entree
    if (k == 0 && x == 1) std::cout << "[cpu_app] ligne " << y << "/" << h - 2 << "  cycles=" << cycles << std::endl;
    o_we = 1;  o_waddr = k;  o_wdata = in[(y - 1 + k / 3) * w + (x - 1 + k % 3)];
    ++k;  ++cycles;
    if (k == 9) etat = DEMARRAGE;
}
}  // namespace

extern "C" void cpu_step(int done, int rdata, int rstn, int* we, int* waddr, int* wdata, int* start, int* raddr, int* fin)
{
    if (debut) { std::cout << "[cpu_app] demarrage de l'application CPU (DPI-C)" << std::endl; debut = false; }

    if (etat == ATTENTE_RESET && rstn) { etat = STABILISATION; compteur = 0; }
    else if (etat == STABILISATION && ++compteur >= 20) {  // laisse les resets internes des FIFO se relacher
        if (!charge_image()) { std::cerr << "image.txt illisible" << std::endl; termine(false); }
        else { std::cout << "[cpu_app] reset termine, debut du calcul" << std::endl; etat = ECRITURE; k = 0; ecrit_pixel(); }
    }
    else if (etat == ECRITURE) ecrit_pixel();
    else if (etat == DEMARRAGE)  { o_we = 0; o_start = 1; ++cycles; etat = ARRET_START; }      // impulsion de 1 cycle
    else if (etat == ARRET_START) { o_start = 0; ++cycles; etat = ATTENTE_DONE; polls = 0; }   // 'done' precedent retombe
    else if (etat == ATTENTE_DONE) {
        if (done) { cyc_accel += polls + 2;  o_raddr = 0;  compteur = 0;  cycles += 3;  etat = LECTURE; }
        else if (++polls > 2000) { std::cerr << "[cpu_app] ERREUR : done jamais leve (fenetre " << x << "," << y << ")" << std::endl; termine(false); }
        else ++cycles;
    }
    else if (etat == LECTURE && ++compteur >= 3) {         // controleur D + RAM : 2 cycles de latence
        out[(y - 1) * (w - 2) + (x - 1)] = rdata & 0xFF;
        if (++x > w - 2) { x = 1; ++y; }                   // fenetre suivante
        if (y > h - 2) termine(true);
        else { etat = ECRITURE; k = 0; ecrit_pixel(); }
    }
    *we = o_we; *waddr = o_waddr; *wdata = o_wdata; *start = o_start; *raddr = o_raddr; *fin = o_fin;
}
