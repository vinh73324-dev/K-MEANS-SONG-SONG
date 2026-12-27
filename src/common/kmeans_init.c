#include "kmeans_init.h"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <errno.h>
#include <limits.h>
#include <math.h>

/* Local reproducible generator for sampling data points, independent of threads. */
static uint64_t next_random(uint64_t *state) {
    uint64_t z = (*state += UINT64_C(0x9e3779b97f4a7c15));
    z = (z ^ (z >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94d049bb133111eb);
    return z ^ (z >> 31);
}

static size_t random_index(uint64_t *state, size_t bound) {
    uint64_t b = (uint64_t)bound, threshold = (uint64_t)(-b) % b, value;
    do { value = next_random(state); } while (value < threshold);
    return (size_t)(value % b);
}

const char *kmeans_init_name(KmeansInit method) {
    return method == KMEANS_PLUS_PLUS ? "kmeans++" : "random";
}

int parse_kmeans_options(int *argc, char **argv, KmeansInit *method, unsigned int *seed) {
    int out = 1;
    *method = KMEANS_RANDOM;
    *seed = 17;
    for (int i = 1; i < *argc; ++i) {
        if (strcmp(argv[i], "--init") == 0) {
            if (++i >= *argc) goto invalid;
            if (strcmp(argv[i], "random") == 0) *method = KMEANS_RANDOM;
            else if (strcmp(argv[i], "kmeans++") == 0) *method = KMEANS_PLUS_PLUS;
            else goto invalid;
        } else if (strcmp(argv[i], "--seed") == 0) {
            if (++i >= *argc || argv[i][0] < '0' || argv[i][0] > '9') goto invalid;
            char *end;
            errno = 0;
            unsigned long value = strtoul(argv[i], &end, 10);
            if (errno || *end || value > UINT_MAX) goto invalid;
            *seed = (unsigned int)value;
        } else if (strncmp(argv[i], "--", 2) == 0) {
            goto invalid;
        } else {
            argv[out++] = argv[i];
        }
    }
    argv[out] = NULL;
    *argc = out;
    return 0;
invalid:
    fprintf(stderr, "Tùy chọn không hợp lệ. Dùng --init random|kmeans++ và --seed <số nguyên không âm>.\n");
    return -1;
}

int init_kmeans_centroids(const double *data, double *centroids,
                          size_t n, int d, int k, unsigned int seed, KmeansInit method) {
    if (!data || !centroids || d <= 0 || k <= 0 || n < (size_t)k ||
        n > SIZE_MAX / sizeof(size_t) || n > SIZE_MAX / sizeof(double) ||
        n > SIZE_MAX / (size_t)d / sizeof(double) ||
        (method != KMEANS_RANDOM && method != KMEANS_PLUS_PLUS)) return -1;
    uint64_t state = seed;
    if (method == KMEANS_RANDOM) {
        size_t *indices = malloc(n * sizeof(*indices));
        if (!indices) return -1;
        for (size_t i = 0; i < n; ++i) indices[i] = i;
        for (size_t c = 0; c < (size_t)k; ++c) {
            size_t pos = c + random_index(&state, n - c);
            size_t tmp = indices[c]; indices[c] = indices[pos]; indices[pos] = tmp;
            memcpy(centroids + c * d, data + indices[c] * d, (size_t)d * sizeof(double));
        }
        free(indices);
        return 0;
    }
    double *nearest = malloc(n * sizeof(*nearest));
    unsigned char *selected = calloc(n, sizeof(*selected));
    if (!nearest || !selected) { free(nearest); free(selected); return -1; }
    for (size_t i = 0; i < n; ++i) nearest[i] = INFINITY;
    size_t chosen = random_index(&state, n);
    for (int c = 0; c < k; ++c) {
        selected[chosen] = 1;
        memcpy(centroids + (size_t)c * d, data + chosen * d, (size_t)d * sizeof(double));
        if (c + 1 == k) break;
        double total = 0.0;
        for (size_t i = 0; i < n; ++i) {
            if (selected[i]) { nearest[i] = 0.0; continue; }
            double distance = 0.0;
            for (int j = 0; j < d; ++j) {
                double diff = data[i * d + j] - data[chosen * d + j];
                distance += diff * diff;
            }
            if (!isfinite(distance)) { free(nearest); free(selected); return -1; }
            if (distance < nearest[i]) nearest[i] = distance;
            total += nearest[i];
        }
        if (!isfinite(total)) { free(nearest); free(selected); return -1; }
        chosen = 0;
        while (selected[chosen]) ++chosen;
        if (total > 0.0) {
            double threshold = (next_random(&state) >> 11) * 0x1.0p-53 * total;
            double cumulative = 0.0;
            for (size_t i = 0; i < n; ++i) {
                if (selected[i] || nearest[i] == 0.0) continue;
                chosen = i; /* Last positive weight is a rounding fallback. */
                cumulative += nearest[i];
                if (cumulative > threshold) break;
            }
        }
    }
    free(nearest);
    free(selected);
    return 0;
}
