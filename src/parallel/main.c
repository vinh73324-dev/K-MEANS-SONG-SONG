#include <stdio.h>
#include <stdlib.h>
#include <omp.h>
#include <stddef.h>
#include <string.h>
#include "kmeans_par.h"
#include "io.h"
#include "timer.h"

int main(int argc, char* argv[]){
    KmeansInit init_method;
    unsigned int seed;
    if (parse_kmeans_options(&argc, argv, &init_method, &seed) != 0) return 1;
    if (argc < 5 || argc > 8){
        fprintf(stderr, "Chạy theo format sau: %s <input_path> <data_type> <size_label> <run_id> [output_path] [sample_path] [num_threads] [--init random|kmeans++] [--seed N]\n", argv[0]);
        return 1;
    }

    const char* input_file = argv[1];
    const char* data_type = argv[2];
    const char* size_label = argv[3];
    int run_id = atoi(argv[4]);
    const char* output_file = (argc >= 6) ? argv[5] : "results/kmeans_results.csv";
    const char* sample_file = (argc >= 7) ? argv[6] : NULL;

    // Nếu không truyền tham số cuối, tự động lấy số luồng lớn nhất có thể
    int threads = (argc >= 8) ? atoi(argv[7]) : omp_get_max_threads();
    if (threads <= 0){
        threads = omp_get_max_threads();
    }

    // Thiết lập tham số mặc định
    const double tol = 1e-6;
    const int max_iter = 100;

    ExecutionTimer timer = {0.0, 0.0, 0.0, 0.0};

    // Đo io time
    double time_io_start = omp_get_wtime();
    size_t n = 0;
    int d = 0, k = 0;
    double* data = read_kmeans_data(
        input_file,
        &n,
        &d,
        &k
    );
    timer_record_io(&timer, time_io_start);

    if (!data) {
        return 1;
    }
    if (n < (size_t)k){
        fprintf(stderr, "Số lượng điểm dữ liệu (N) không được nhỏ hơn số tâm cụm (K)");
        free(data);
        return 1;
    }

    // Chạy thuật toán song song
    KmeansResult result = run_kmeans_par(
        data,
        n,
        d,
        k,
        max_iter,
        tol,
        init_method, seed,
        threads
    );
    if (!result.centroids || !result.labels) {
        free(data);
        return 1;
    }

    timer.init_time = result.init_time;
    timer.compute_time = result.compute_time;

    // Tiến hành ghi kết quả tâm cụm và nhãn nếu cần
    if (sample_file != NULL 
        && strcmp(sample_file, "none") != 0 
        && strcmp(sample_file, "-") != 0)
        {
            // double time_write_start = omp_get_wtime();
            if (write_kmeans_clusters(
                sample_file,
                result.centroids,
                result.labels,
                n,
                d,
                k
            ) != 0) {
                free_kmeans_result(&result);
                free(data);
                return 1;
            }
            // timer.io_time += (omp_get_wtime() - time_write_start);
        }

    // Tính tổng thời gian io, init, tính toán
    timer_finalize(&timer);

    // Ghi kết quả benchmark
    if (strcmp(output_file, "none") != 0 && strcmp(output_file, "-") != 0) {
        if (append_kmeans_benchmark(output_file, "parallel", data_type, size_label,
                                    k, threads, run_id,
                                    timer.io_time, timer.init_time, timer.compute_time,
                                    result.sse, result.iterations, kmeans_init_name(init_method), seed) != 0) {
            free_kmeans_result(&result);
            free(data);
            return 1;
        }
    }

    free_kmeans_result(&result);
    free(data);
    return 0;

}   
