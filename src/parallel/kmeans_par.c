#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
#include <math.h>
#include <omp.h>
#include "kmeans_par.h"
#include "timer.h"

KmeansResult run_kmeans_par(
    const double* data, 
    size_t n, 
    int d, 
    int k,
    int max_iter, double tol, 
    unsigned int seed,
    int num_threads
){
    // === ĐO INIT TIME ===
    double init_time_start = omp_get_wtime();
    omp_set_num_threads(num_threads);

    KmeansResult result = {NULL, NULL, 0.0, 0, 0.0, 0.0};
    result.centroids = (double*)malloc(k * d * sizeof(double));
    result.labels = (int*)calloc(n, sizeof(int));

    int* counts = (int*)malloc(k * sizeof(int));
    double* new_centroids = (double*)malloc(k * d * sizeof(double));

    init_random_centroids(
        data,
        result.centroids,
        n,
        d,
        k,
        seed
    );

    int iter = 0;
    double sse = 0.0;

    result.init_time = omp_get_wtime() - init_time_start;

    // === ĐO COMPUTE TIME ===
    double compute_time_start = omp_get_wtime();

    for (iter = 0; iter < max_iter; iter++){
        memset(new_centroids, 0, k * d * sizeof(double));
        memset(counts, 0, k * sizeof(int));
        sse = 0.0;

        #pragma omp parallel for schedule(static) \
            reduction(+: new_centroids[:k*d]) \
            reduction(+: counts[:k]) \
            reduction(+: sse)
        // Gán điểm vào cụm gần nhất
        for (size_t i = 0; i < n; i++){
            double min_dist = INFINITY;
            int best_cluster = 0;
            for (int c = 0; c < k; c++){
                double curr_dist = 0;
                for (int j = 0; j < d; j++){
                    double diff = (data[IDX(i, j, d)] - result.centroids[IDX(c, j, d)]);
                    curr_dist += diff * diff;
                }
                if (curr_dist < min_dist){
                    min_dist = curr_dist;
                    best_cluster = c;
                }
            }
            result.labels[i] = best_cluster;
            counts[best_cluster] += 1;
            sse += min_dist;
            
            // Cộng dồn tọa độ chuẩn bị tìm tâm mới
            for (int j = 0; j < d; j++){
                new_centroids[IDX(best_cluster, j, d)] += data[IDX(i, j, d)];
            }
        }

        // Cập nhật tâm cụm
        double max_sq_cent_diff = 0.0;
        #pragma omp parallel for schedule(static) reduction(max: max_sq_cent_diff)
        for (int c = 0; c < k; c++){
            double sq_cent_diff = 0.0;
            if(counts[c] > 0){
                for (int j = 0; j < d; j++){
                    double updated_dim_val = new_centroids[IDX(c, j, d)] / counts[c];
                    double diff = updated_dim_val - result.centroids[IDX(c, j, d)];
                    sq_cent_diff += diff * diff;
                    result.centroids[IDX(c, j, d)] = updated_dim_val;
                }
                if (sq_cent_diff > max_sq_cent_diff){
                    max_sq_cent_diff = sq_cent_diff;
                }
            }
        }

        // Điều kiện dừng
        if (max_sq_cent_diff < tol * tol){
            iter++;
            break;
        }

    }
    result.compute_time = omp_get_wtime() - compute_time_start;

    result.iterations = iter;
    result.sse = sse;

    free(counts);
    free(new_centroids);

    return result;
}