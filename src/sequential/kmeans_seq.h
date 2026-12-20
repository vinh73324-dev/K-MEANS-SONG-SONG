#ifndef KMEANS_SEQ_H
#define KMEANS_SEQ_H

#include <stddef.h>
#include "kmeans_init.h"

// Đơn giản hóa việc lấy index dữ liệu khi lưu trữ dạng mảng 1D
#define IDX(i, j, D) (((size_t)i * (size_t)D + (size_t)j))

// Cấu trúc lưu trữ kết quả chạy thuật toán Kmeans
typedef struct{
    double* centroids;
    int* labels;
    double sse;
    int iterations;
    double init_time;
    double compute_time;
} KmeansResult;

// Giải phóng bộ nhớ với cấu trúc KmeansResult
void free_kmeans_result(KmeansResult* result);

// Hàm trả về kết quả bài toán
KmeansResult run_kmeans_seq(
    const double* data,
    size_t n,
    int d,
    int k,
    int max_iter,
    double tol,
    KmeansInitMethod init_method,
    unsigned int seed
);

#endif