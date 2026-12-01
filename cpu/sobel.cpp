#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>

// Calcul seul (c'est lui qui est chronometre)
static void sobel(const std::vector<int>& in, std::vector<int>& out, int w, int h)
{
    const int ow = w - 2;
    for (int y = 1; y < h - 1; ++y)
        for (int x = 1; x < w - 1; ++x) {
            const int* p = &in[(y - 1) * w + (x - 1)];          // coin haut-gauche de la fenetre
            const int gx = -p[0] + p[2] - 2 * p[w] + 2 * p[w + 2] - p[2 * w] + p[2 * w + 2];
            const int gy = -p[0] - 2 * p[1] - p[2] + p[2 * w] + 2 * p[2 * w + 1] + p[2 * w + 2];
            const long n = (long)gx * gx + (long)gy * gy;
            out[(y - 1) * ow + (x - 1)] = std::min(255, (int)std::sqrt((double)n));   // min(255, |G|)
        }
}

int main(int argc, char** argv)
{
    if (argc < 3) { std::cerr << "usage: " << argv[0] << " image.txt resultat.txt [rep]\n"; return 1; }
    const int rep = (argc > 3) ? std::atoi(argv[3]) : 100;

    std::ifstream f(argv[1]);                                    // lecture (non chronometree)
    int w, h;
    if (!(f >> w >> h)) { std::cerr << "image.txt illisible\n"; return 1; }
    std::vector<int> in(w * h), out((w - 2) * (h - 2));
    for (auto& v : in) f >> v;

    double total = 0;                                            // moyenne apres avoir ecarte la 1re execution
    for (int r = 0; r <= rep; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        sobel(in, out, w, h);
        auto t1 = std::chrono::steady_clock::now();
        if (r > 0) total += std::chrono::duration<double, std::micro>(t1 - t0).count();
    }

    std::ofstream o(argv[2]);                                    // ecriture (non chronometree)
    o << w - 2 << " " << h - 2 << "\n";
    for (int y = 0; y < h - 2; ++y) {
        for (int x = 0; x < w - 2; ++x) o << out[y * (w - 2) + x] << (x < w - 3 ? " " : "");
        o << "\n";
    }
    std::cout << "TEMPS_CPU_US " << total / rep << "\n";
    return 0;
}