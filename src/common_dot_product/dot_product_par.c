/*
 * dot_product_par.c
 * Bài A1 - Tích vô hướng 2 vector: phiên bản SONG SONG (OpenMP, reduction).
 *
 * Cách dùng:
 *   ./dot_product_par <input_path> <size_label> <run_id> <threads> [output_path]
 *   - input_path : file CSV do scripts/generate_data.py sinh ra
 *   - size_label : small | medium | large
 *   - run_id     : số thứ tự lần chạy (1..5)
 *   - threads    : số luồng OpenMP (1, 2, 4, 8, ...)
 *   - output_path: file CSV ghi kết quả (mặc định results/dot_product_results.csv,
 *                  truyền "none" hoặc "-" để không ghi file)
 *
 * Biên dịch (từ thư mục gốc repo):
 *   gcc -std=c99 -O2 -fopenmp -Isrc/common src/common_dot_product/dot_product_par.c \
 *       src/common/io.c src/common/timer.c -o dot_product_par.exe
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

#include "io.h"
#include "timer.h"

#define DEFAULT_OUTPUT_PATH "results/dot_product_results.csv"

/*
 * Tính tích vô hướng song song bằng reduction: mỗi luồng giữ một tổng riêng,
 * cuối vòng lặp OpenMP gộp lại, nên không có race condition và không cần critical/atomic.
 */
static double run_dot_product_par(const double* vec_a, const double* vec_b, size_t n) {
    double dot_result = 0.0;
    #pragma omp parallel for schedule(static) reduction(+:dot_result)
    for (size_t i = 0; i < n; i++) {
        dot_result += vec_a[i] * vec_b[i];
    }
    return dot_result;
}

int main(int argc, char* argv[]) {
    if (argc < 5 || argc > 6) {
        fprintf(stderr, "Cach dung: %s <input_path> <size_label> <run_id> <threads> [output_path]\n", argv[0]);
        return 1;
    }

    const char* input_file = argv[1];
    const char* size_label = argv[2];
    int run_id = atoi(argv[3]);
    int threads = atoi(argv[4]);
    const char* output_file = (argc == 6) ? argv[5] : DEFAULT_OUTPUT_PATH;

    if (run_id < 1) {
        fprintf(stderr, "Loi: run_id phai >= 1\n");
        return 1;
    }
    if (threads < 1) {
        fprintf(stderr, "Loi: threads phai >= 1\n");
        return 1;
    }

    double* vec_a = NULL;
    double* vec_b = NULL;
    size_t n = 0;

    ExecutionTimer timer;
    timer_init(&timer);

    /* 1. Pha I/O: đọc dữ liệu */
    double t_io = timer_now();
    if (read_dot_product_data(input_file, &vec_a, &vec_b, &n) != 0) {
        return 1; /* hàm đọc đã tự in lỗi và giải phóng bộ nhớ */
    }
    timer_record_io(&timer, t_io);

    /* 2. Pha Init: thiết lập số luồng OpenMP, khởi tạo biến kết quả */
    double t_init = timer_now();
    omp_set_num_threads(threads);
    double dot_result = 0.0;
    timer_record_init(&timer, t_init);

    /* 3. Pha Compute: chỉ đo phần tính tích vô hướng */
    double t_comp = timer_now();
    dot_result = run_dot_product_par(vec_a, vec_b, n);
    timer_record_compute(&timer, t_comp);

    /* 4. Tổng kết và ghi benchmark */
    timer_finalize(&timer);
    printf("parallel,%s,%zu,%d,%d,init=%.9f,io=%.9f,compute=%.9f,total=%.9f,result=%.12e\n",
           size_label, n, threads, run_id,
           timer.init_time, timer.io_time, timer.compute_time, timer.total_time, dot_result);

    if (strcmp(output_file, "none") != 0 && strcmp(output_file, "-") != 0) {
        if (append_dot_product_benchmark(output_file, "parallel", size_label, n, threads, run_id,
                                         timer.init_time, timer.io_time, timer.compute_time,
                                         dot_result) != 0) {
            fprintf(stderr, "Loi: khong ghi duoc file ket qua %s\n", output_file);
            free(vec_a);
            free(vec_b);
            return 1;
        }
    }

    free(vec_a);
    free(vec_b);
    return 0;
}
