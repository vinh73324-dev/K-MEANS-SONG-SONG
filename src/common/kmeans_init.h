#ifndef KMEANS_INIT_H
#define KMEANS_INIT_H

#include <stddef.h>

typedef enum {
    KMEANS_INIT_RANDOM,
    KMEANS_INIT_PLUS_PLUS
} KmeansInitMethod;

/* Chọn K dòng dữ liệu làm tâm ban đầu. Trả 0 khi thành công, -1 khi lỗi. */
int init_kmeans_centroids(const double* data, double* centroids, size_t n,
                          int d, int k, unsigned int seed, KmeansInitMethod method);

/* Chuyển phương pháp thành nhãn dùng trong CSV. */
const char* kmeans_init_name(KmeansInitMethod method);

/* Đọc --init và --seed, giữ lại các đối số vị trí trong argv. */
int parse_kmeans_init_options(int* argc, char* argv[], KmeansInitMethod* method,
                              unsigned int* seed);

#endif
