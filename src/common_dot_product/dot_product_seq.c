#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#include "io.h"
#include "timer.h"

double compute_dot_product_seq(const double* a, const double* b, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += a[i] * b[i];
    }
    return sum;
}

int main(int argc, char* argv[]) {
    if (argc < 4) {
        fprintf(stderr, "Cach dung: %s <input_csv> <size_label> <run_id> [output_csv]\n", argv[0]);
        return 1;
    }

    const char* input_file  = argv[1];
    const char* size_label  = argv[2];
    int run_id              = atoi(argv[3]);
    const char* output_file = (argc >= 5) ? argv[4] : "results/dot_results.csv";
    const int threads       = 1;

    ExecutionTimer timer = {0.0, 0.0, 0.0, 0.0};

    // 1. Đọc 2 vector A, B từ file
    double t_io_start = omp_get_wtime();
    size_t n = 0;
    double* a = NULL;
    double* b = NULL;
    if (read_dot_product_data(input_file, &a, &b, &n) != 0) {
        return 1;
    }
    timer.io_time = omp_get_wtime() - t_io_start;

    // 2. Tính tích vô hướng tuần tự
    double t_comp_start = omp_get_wtime();
    double dot_result = compute_dot_product_seq(a, b, n);
    timer.compute_time = omp_get_wtime() - t_comp_start;

    // 3. Ghi kết quả benchmark nếu không truyền "none" hoặc "-"
    if (strcmp(output_file, "none") != 0 && strcmp(output_file, "-") != 0) {
        if (append_dot_product_benchmark(output_file, "sequential", size_label, n, threads, run_id,
                                        timer.init_time, timer.io_time, timer.compute_time, dot_result) != 0) {
            free(a);
            free(b);
            return 1;
        }
    }

    free(a);
    free(b);
    return 0;
}