// sobel.cu : plateforme 2 (GPU), C++ / CUDA uniquement. UN THREAD PAR PIXEL DE SORTIE.
// Usage : ./sobel_gpu image.txt resultat_gpu.txt [repetitions]
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <vector>
#include <cuda_runtime.h>

// Verifie chaque appel CUDA : on s'arrete avec un message clair en cas d'erreur
#define CHECK(call) do { cudaError_t e = (call); if (e != cudaSuccess) { \
    fprintf(stderr, "ERREUR CUDA %s ligne %d : %s\n", #call, __LINE__, cudaGetErrorString(e)); return 1; } } while (0)

// Noyau : meme formule et meme convention (sortie (L-2)x(H-2)) que le C++ CPU
__global__ void sobel(const int* in, int* out, int w, int h)
{
    const int x = blockIdx.x * blockDim.x + threadIdx.x;       // colonne du pixel de sortie
    const int y = blockIdx.y * blockDim.y + threadIdx.y;       // ligne du pixel de sortie
    const int ow = w - 2, oh = h - 2;
    if (x >= ow || y >= oh) return;                            // threads en trop de la derniere grille
    const int* p = in + y * w + x;                             // coin haut-gauche de la fenetre
    const int gx = -p[0] + p[2] - 2 * p[w] + 2 * p[w + 2] - p[2 * w] + p[2 * w + 2];
    const int gy = -p[0] - 2 * p[1] - p[2] + p[2 * w] + 2 * p[2 * w + 1] + p[2 * w + 2];
    const int n  = gx * gx + gy * gy;                          // <= 2 080 800 : exact en float
    out[y * ow + x] = min(255, (int)sqrtf((float)n));          // min(255, |G|)
}

int main(int argc, char** argv)
{
    if (argc < 3) { fprintf(stderr, "usage: %s image.txt resultat.txt [rep]\n", argv[0]); return 1; }
    const int rep = (argc > 3) ? atoi(argv[3]) : 100;

    std::ifstream f(argv[1]);
    int w, h;
    if (!(f >> w >> h)) { fprintf(stderr, "image.txt illisible\n"); return 1; }
    std::vector<int> in(w * h), out((w - 2) * (h - 2));
    for (auto& v : in) f >> v;

    int *d_in, *d_out;
    CHECK(cudaMalloc(&d_in,  in.size()  * sizeof(int)));
    CHECK(cudaMalloc(&d_out, out.size() * sizeof(int)));
    CHECK(cudaMemcpy(d_in, in.data(), in.size() * sizeof(int), cudaMemcpyHostToDevice));

    const dim3 block(16, 16);                                  // 256 threads par bloc
    const dim3 grid((w - 2 + block.x - 1) / block.x, (h - 2 + block.y - 1) / block.y);

    cudaEvent_t e0, e1;
    CHECK(cudaEventCreate(&e0));  CHECK(cudaEventCreate(&e1));
    double total = 0;                                          // moyenne apres avoir ecarte la 1re execution
    for (int r = 0; r <= rep; ++r) {
        CHECK(cudaEventRecord(e0));
        sobel<<<grid, block>>>(d_in, d_out, w, h);
        CHECK(cudaGetLastError());
        CHECK(cudaEventRecord(e1));
        CHECK(cudaEventSynchronize(e1));
        float ms = 0;
        CHECK(cudaEventElapsedTime(&ms, e0, e1));
        if (r > 0) total += ms * 1000.0;                       // ms -> us
    }
    CHECK(cudaMemcpy(out.data(), d_out, out.size() * sizeof(int), cudaMemcpyDeviceToHost));

    std::ofstream o(argv[2]);
    o << w - 2 << " " << h - 2 << "\n";
    for (int y = 0; y < h - 2; ++y) {
        for (int x = 0; x < w - 2; ++x) o << out[y * (w - 2) + x] << (x < w - 3 ? " " : "");
        o << "\n";
    }

    cudaDeviceProp prop;  int rt = 0;
    CHECK(cudaGetDeviceProperties(&prop, 0));  CHECK(cudaRuntimeGetVersion(&rt));
    printf("GPU %s | CUDA runtime %d.%d | capacite %d.%d\n", prop.name, rt / 1000, (rt % 100) / 10, prop.major, prop.minor);
    printf("TEMPS_GPU_US %.3f\n", total / rep);
    cudaEventDestroy(e0);  cudaEventDestroy(e1);
    cudaFree(d_in);  cudaFree(d_out);
    return 0;
}
