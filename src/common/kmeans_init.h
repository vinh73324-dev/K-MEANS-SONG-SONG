#ifndef KMEANS_INIT_H
#define KMEANS_INIT_H
#include <stddef.h>

typedef enum { KMEANS_RANDOM, KMEANS_PLUS_PLUS } KmeansInit;
const char *kmeans_init_name(KmeansInit method);
/* Remove recognized options from argv, retaining positional arguments. */
int parse_kmeans_options(int *argc, char **argv, KmeansInit *method, unsigned int *seed);
int init_kmeans_centroids(const double *data, double *centroids,
                          size_t n, int d, int k, unsigned int seed, KmeansInit method);
#endif
