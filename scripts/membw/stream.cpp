// stream.cpp — Canonical EPYC 9655 DRAM bandwidth microbenchmark (read-only + STREAM copy/triad).
// Derived from INF-70 C0 bench_readbw.cpp; replaces retired hsmp.py (/dev/hsmp absent).
//
// Build: g++ -O3 -march=native -fopenmp -o scripts/membw/stream scripts/membw/stream.cpp
// Run (1 NUMA node, 24T):
//   OMP_NUM_THREADS=24 OMP_PROC_BIND=spread OMP_PLACES=cores OMP_WAIT_POLICY=active \
//   taskset -c 0-23 numactl --membind=0 scripts/membw/stream 2.0 5 0
// Run (whole socket, 96T):
//   OMP_NUM_THREADS=96 OMP_PROC_BIND=spread OMP_PLACES=cores OMP_WAIT_POLICY=active \
//   taskset -c 0-95 numactl --interleave=all scripts/membw/stream 2.0 5 0
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <immintrin.h>
#include <omp.h>
#include <sched.h>
#include <sys/mman.h>

static double now() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

static float * alloc_array(size_t bytes, bool huge) {
    void * p = nullptr;
    if (posix_memalign(&p, 1u << 21, bytes) != 0) {
        fprintf(stderr, "alloc failed\n");
        exit(1);
    }
    if (huge) {
        madvise(p, bytes, MADV_HUGEPAGE);
    }
    return (float *) p;
}

static const char * env_or(const char * k, const char * d) {
    const char * v = getenv(k);
    return v ? v : d;
}

int main(int argc, char ** argv) {
    const double gib  = argc > 1 ? atof(argv[1]) : 2.0;
    const int    reps = argc > 2 ? atoi(argv[2]) : 5;
    const int    huge = argc > 3 ? atoi(argv[3]) : 0;
    const size_t n    = ((size_t) (gib * (double) (1ull << 30))) / sizeof(float) / 16 * 16;
    const double bytes = (double) n * sizeof(float);

    float * a = alloc_array(n * 4, huge);
    float * b = alloc_array(n * 4, huge);
    float * c = alloc_array(n * 4, huge);
    const int nth = omp_get_max_threads();

    // Parallel first-touch so pages follow active numactl/membind policy.
    #pragma omp parallel for schedule(static)
    for (size_t i = 0; i < n; i++) {
        a[i] = 1.0f;
        b[i] = 2.0f;
        c[i] = 0.0f;
    }

    // Placement census: which NUMA node each OpenMP thread landed on.
    std::vector<int> cpus(nth, -1);
    #pragma omp parallel
    { cpus[omp_get_thread_num()] = sched_getcpu(); }
    int node_of[1024];
    for (int i = 0; i < 1024; i++) node_of[i] = -1;
    int nnodes = 0;
    for (int k = 0; k < 16; k++) {
        char path[128];
        snprintf(path, sizeof path, "/sys/devices/system/node/node%d/cpulist", k);
        FILE * f = fopen(path, "r");
        if (!f) break;
        nnodes = k + 1;
        char buf[1024];
        if (fgets(buf, sizeof buf, f)) {
            char * s = buf;
            while (*s && *s != '\n') {
                long lo = strtol(s, &s, 10), hi = lo;
                if (*s == '-') hi = strtol(s + 1, &s, 10);
                for (long q = lo; q <= hi && q < 1024; q++) node_of[q] = k;
                if (*s == ',') s++;
            }
        }
        fclose(f);
    }
    int per_node[16] = {0};
    for (int t = 0; t < nth; t++) {
        if (cpus[t] >= 0 && node_of[cpus[t]] >= 0) per_node[node_of[cpus[t]]]++;
    }

    printf("threads=%d array=%.2f GiB x3 reps=%d hugepage=%d OMP_PROC_BIND=%s OMP_PLACES=%s OMP_WAIT_POLICY=%s\n",
           nth, gib, reps, huge, env_or("OMP_PROC_BIND", "(unset)"), env_or("OMP_PLACES", "(unset)"),
           env_or("OMP_WAIT_POLICY", "(unset)"));
    printf("threads per NUMA node:");
    for (int k = 0; k < nnodes; k++) printf(" n%d=%d", k, per_node[k]);
    printf("\n");

    volatile float sink = 0;
    auto best = [&](auto fn) {
        double bt = 1e30;
        for (int r = 0; r < reps; r++) {
            double t0 = now();
            fn();
            bt = std::min(bt, now() - t0);
        }
        return bt;
    };

    double t_read = best([&] {
        float s = 0;
        #pragma omp parallel for simd reduction(+:s) schedule(static)
        for (size_t i = 0; i < n; i++) s += a[i];
        sink += s;
    });
    double t_dot = best([&] {
        float s = 0;
        #pragma omp parallel for simd reduction(+:s) schedule(static)
        for (size_t i = 0; i < n; i++) s += a[i] * b[i];
        sink += s;
    });
    const size_t K = 2560, R = n / K;
    std::vector<float> x(K, 0.5f), y(R, 0.0f);
    double t_gemv = best([&] {
        #pragma omp parallel for schedule(static)
        for (size_t r = 0; r < R; r++) {
            const float * row = a + r * K;
            float s = 0;
            #pragma omp simd reduction(+:s)
            for (size_t k = 0; k < K; k++) s += row[k] * x[k];
            y[r] = s;
        }
        sink += y[R / 2];
    });
    double t_copy = best([&] {
        #pragma omp parallel for simd schedule(static)
        for (size_t i = 0; i < n; i++) c[i] = a[i];
        sink += c[n / 2];
    });
    double t_copynt = best([&] {
        #pragma omp parallel for schedule(static)
        for (size_t i = 0; i < n; i += 16) _mm512_stream_ps(c + i, _mm512_load_ps(a + i));
        _mm_sfence();
        sink += c[n / 2];
    });
    double t_triad = best([&] {
        #pragma omp parallel for simd schedule(static)
        for (size_t i = 0; i < n; i++) c[i] = a[i] + 3.0f * b[i];
        sink += c[n / 2];
    });

    printf("%-10s %9s   %s\n", "kernel", "GB/s", "counting convention");
    printf("%-10s %9.1f   %s\n", "read-sum",  bytes / t_read / 1e9,            "bytes read only, 1 array");
    printf("%-10s %9.1f   %s\n", "read-dot",  2 * bytes / t_dot / 1e9,         "bytes read only, 2 arrays");
    printf("%-10s %9.1f   %s\n", "gemv-2560", (double) R * K * 4 / t_gemv / 1e9, "bytes read only, 2560-wide rows");
    printf("%-10s %9.1f   %s\n", "copy",      2 * bytes / t_copy / 1e9,        "read+write counted (STREAM copy); DRAM traffic ~1.5x with RFO");
    printf("%-10s %9.1f   %s\n", "copy-NT",   2 * bytes / t_copynt / 1e9,      "read+write counted; non-temporal stores, no RFO");
    printf("%-10s %9.1f   %s\n", "triad",     3 * bytes / t_triad / 1e9,       "2 reads + 1 write counted (STREAM triad)");
    return sink == 12345.0f ? 1 : 0;
}
