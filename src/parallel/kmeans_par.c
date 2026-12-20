#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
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
    KmeansInitMethod init_method,
    unsigned int seed,
    int num_threads
){
    // === ĐO INIT TIME ===
    double init_time_start = omp_get_wtime();
    omp_set_num_threads(num_threads);

    KmeansResult result = {0};
    if (!data || k <= 0 || d <= 0 || n < (size_t)k ||
        (size_t)k > SIZE_MAX / sizeof(double) / (size_t)d ||
        n > SIZE_MAX / sizeof(int)) {
        fprintf(stderr, "Dữ liệu hoặc kích thước mảng K-means không hợp lệ.\n");
        return result;
    }

    // Tính một lần trong init_time, dự kiến 16 KiB tọa độ cho mỗi khối.
    size_t raw_chunk = 16384 / ((size_t)d * sizeof(double));
    const size_t max_chunk = n / (16 * (size_t)omp_get_max_threads());
    if (max_chunk > 0 && raw_chunk > max_chunk) {
        raw_chunk = max_chunk;
    }
    const size_t chunk_size = raw_chunk < 16 ? 16 : ((raw_chunk + 15) / 16) * 16;

    const size_t num_coords = (size_t)k * d;
    result.centroids = malloc(num_coords * sizeof(double));
    result.labels = calloc(n, sizeof(int));
    int* counts = malloc((size_t)k * sizeof(int));
    double* new_centroids = malloc(num_coords * sizeof(double));

    if (!result.centroids || !result.labels || !counts || !new_centroids ||
        init_kmeans_centroids(data, result.centroids, n, d, k, seed, init_method) != 0) {
        fprintf(stderr, "Không thể cấp phát bộ nhớ hoặc chọn tâm ban đầu cho K-means.\n");
        free(counts);
        free(new_centroids);
        free_kmeans_result(&result);
        return result;
    }

    int iter = 0;
    double sse = 0.0;

    result.init_time = omp_get_wtime() - init_time_start;

    // === ĐO COMPUTE TIME ===
    double compute_time_start = omp_get_wtime();

    for (iter = 0; iter < max_iter; iter++){
        memset(new_centroids, 0, num_coords * sizeof(double));
        memset(counts, 0, k * sizeof(int));

        // 1. Gán điểm vào cụm gần nhất và cộng dồn tâm
        #pragma omp parallel for schedule(dynamic, chunk_size) \
            reduction (+: new_centroids[:num_coords]) \
            reduction (+: counts[:k])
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
            
            // Cộng dồn tọa độ chuẩn bị tìm tâm mới
            for (int j = 0; j < d; j++){
                new_centroids[IDX(best_cluster, j, d)] += data[IDX(i, j, d)];
            }
        }

        // 2. Cập nhật tâm cụm và tìm khoảng cách lớn nhất giữa các tâm trước và sau cập nhật
        double max_sq_cent_diff = 0.0;
        #pragma omp parallel for schedule(static) \
            reduction(max: max_sq_cent_diff)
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

    // Tính hàm mục tiêu
    #pragma omp parallel for schedule(dynamic, chunk_size) \
        reduction(+: sse)
    for (size_t i = 0; i < n; i++){
        int c = result.labels[i];
        double dist = 0.0;
        for (int j = 0; j < d; j++){
            double diff = data[IDX(i, j, d)] - result.centroids[IDX(c, j, d)];
            dist += diff * diff;
        }
        sse += dist;
    }


    result.compute_time = omp_get_wtime() - compute_time_start;

    result.iterations = iter;
    result.sse = sse;

    free(counts);
    free(new_centroids);

    return result;
}