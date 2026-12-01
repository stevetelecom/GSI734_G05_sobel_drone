// cpu_app.cpp : lit image.txt, fait glisser la fenetre 3x3, pilote le SoC, ecrit resultat_hw.txt
#include "cpu_app.h"
#include <fstream>
#include <iostream>
#include <vector>

void cpu_app::run()
{
    long long cycles = 0, cyc_accel = 0;                    // cycles totaux / cycles start->done
    cpu_we.write(SC_LOGIC_0); start.write(SC_LOGIC_0); fin.write(SC_LOGIC_0);
    cpu_waddr.write(0); cpu_wdata.write(0); cpu_raddr.write(0);

    while (rstn.read() != SC_LOGIC_1) wait();               // attend la fin du reset
    for (int i = 0; i < 20; ++i) wait();                    // laisse les resets internes des FIFO se relacher

    std::ifstream f("image.txt");                           // format : "L H" puis H lignes de L pixels
    int w = 0, h = 0;
    if (!(f >> w >> h)) { std::cerr << "image.txt illisible\n"; fin.write(SC_LOGIC_1); return; }
    std::vector<int> in(w * h), out((w - 2) * (h - 2));
    for (auto& v : in) f >> v;

    for (int y = 1; y < h - 1; ++y)
        for (int x = 1; x < w - 1; ++x) {
            for (int k = 0; k < 9; ++k) {                   // 1) les 9 pixels du voisinage -> memoire d'entree
                cpu_we.write(SC_LOGIC_1);
                cpu_waddr.write(sc_lv<4>(k));
                cpu_wdata.write(sc_lv<8>(in[(y - 1 + k / 3) * w + (x - 1 + k % 3)]));
                wait(); ++cycles;
            }
            cpu_we.write(SC_LOGIC_0);
            start.write(SC_LOGIC_1); wait(); ++cycles;      // 2) impulsion de demarrage (1 cycle)
            start.write(SC_LOGIC_0); wait(); ++cycles;      //    'done' de l'image precedente retombe ici
            long long c0 = cycles;
            while (done.read() != SC_LOGIC_1) { wait(); ++cycles; }   // 3) attend la fin de la convolution
            cyc_accel += (cycles - c0) + 2;
            cpu_raddr.write(0); wait(); wait(); wait(); cycles += 3;  // 4) lit le resultat (controleur D + RAM : 2 cycles de latence)
            out[(y - 1) * (w - 2) + (x - 1)] = (int)cpu_rdata.read().to_uint();
        }

    std::ofstream o("resultat_hw.txt");                     // 5) meme format que CPU et GPU
    o << w - 2 << " " << h - 2 << "\n";
    for (int y = 0; y < h - 2; ++y) {
        for (int x = 0; x < w - 2; ++x) o << out[y * (w - 2) + x] << (x < w - 3 ? " " : "");
        o << "\n";
    }
    o.close();
    std::cout << "CYCLES_TOTAL " << cycles << "\nCYCLES_ACCEL " << cyc_accel << std::endl;
    fin.write(SC_LOGIC_1);                                  // previent tb.sv : fin de simulation
    wait();
}
