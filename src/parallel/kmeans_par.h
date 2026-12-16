#ifndef KMEANS_PAR_H
#define KMEANS_PAR_H

#include "kmeans_seq.h" // Tái sử dụng struct KmeansResult, macro IDX và hàm free_kmeans_result

KmeansResult run_kmeans_par(
    const double* data, 
    size_t n, 
    int d, 
    int k,
    int max_iter, double tol, 
    KmeansInitMethod init_method,
    unsigned int seed,
    int num_threads);

#endif