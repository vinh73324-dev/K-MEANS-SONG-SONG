#include "kmeans_init.h"

#include <errno.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/*
 * Bộ sinh số giả ngẫu nhiên SplitMix64.
 * Tham số:
 *   - state: Con trỏ tới biến trạng thái 64-bit cục bộ (giúp tái lập kết quả theo seed và an toàn đa luồng).
 * Trả về:
 *   - Một số nguyên không dấu 64-bit ngẫu nhiên phân phối đều trong [0, 2^64 - 1].
 */
static uint64_t random_u64(uint64_t* state) {
    // Tiến trạng thái lên một bước bằng hằng số tỷ lệ vàng 64-bit để phủ kín chu kỳ 2^64
    uint64_t value = (*state += UINT64_C(0x9e3779b97f4a7c15));

    // Khuếch tán và trộn bit (avalanche mixing) qua các phép dịch bit, XOR và nhân hằng số nguyên tố
    value = (value ^ (value >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
    value = (value ^ (value >> 27)) * UINT64_C(0x94d049bb133111eb);
    return value ^ (value >> 31);
}

/*
 * Sinh số nguyên ngẫu nhiên trong nửa khoảng [0, bound) không bị thiên vị phép chia dư (modulo bias).
 * Kỹ thuật: Rejection Sampling (loại bỏ vùng dư thừa ở đầu dải số 64-bit).
 * Tham số:
 *   - state: Con trỏ tới trạng thái của bộ sinh số ngẫu nhiên.
 *   - bound: Giới hạn trên (không bao gồm bound, yêu cầu bound > 0).
 * Trả về:
 *   - Chỉ số ngẫu nhiên thuộc [0, bound - 1] với xác suất bằng nhau tuyệt đối.
 */
static size_t random_bounded(uint64_t* state, size_t bound) {
    uint64_t limit = (uint64_t)bound;

    // Tính số lượng giá trị dư thừa ở đầu dải 2^64:
    // Trong số học không dấu 64-bit, (-limit) tương đương với (2^64 - limit).
    // Do đó, threshold = (2^64 - limit) % limit = 2^64 % limit.
    uint64_t threshold = (uint64_t)(-limit) % limit;

    uint64_t value;
    do {
        value = random_u64(state);
        // Nếu value rơi vào [0, threshold - 1], bỏ qua và sinh lại số khác.
        // Vùng giá trị còn lại [threshold, 2^64 - 1] có kích thước chia hết trọn vẹn cho limit.
    } while (value < threshold);

    // Ánh xạ đều về khoảng [0, limit - 1]
    return (size_t)(value % limit);
}

static int init_random_centroids(
    const double* data,
    double* centroids,
    size_t n,
    int d,
    int k,
    unsigned int seed
){
    uint64_t state = seed;

    // Khởi tạo mảng hệ số
    if (n > SIZE_MAX / sizeof(size_t)) {
        return -1;
    }
    size_t* indices = malloc(n * sizeof(*indices));
    if (!indices) {
        return -1;
    }
    for (size_t i = 0; i < n; i++){
        indices[i] = i;
    }

    // Chọn tâm cụm ngẫu nhiên trên dữ liệu đã có, đảm bảo không trùng lặp
    for (int c = 0; c < k; c++){
        size_t rand_idx = (size_t)c + random_bounded(&state, n - (size_t)c);

        // Đổi vị trí index
        size_t temp = indices[c];
        indices[c] = indices[rand_idx];
        indices[rand_idx] = temp;

        size_t chosen_point = indices[c];

        // Sao chép tọa độ của điểm được chọn vào tâm thứ c
        memcpy(
            &centroids[(size_t)c * d],
            &data[chosen_point * d],
            d * sizeof(double)
        );
    }

    free(indices);
    return 0;
}


/* Sinh số đều trong [0, 1) với 53 bit từ trạng thái cục bộ. */
static double uniform_unit(uint64_t* state) {
    return (double)(random_u64(state) >> 11) * 0x1p-53;
}

/* Lưu khoảng cách bình phương gần nhất để cập nhật một lần cho mỗi tâm mới. */
static int init_plus_plus(const double* data, double* centroids, size_t n,
                          int d, int k, unsigned int seed) {
    double* nearest = malloc(n * sizeof(*nearest));
    if (!nearest) {
        return -1;
    }
    for (size_t i = 0; i < n; ++i) {
        nearest[i] = INFINITY;
    }

    uint64_t state = seed;
    size_t chosen = (size_t)(uniform_unit(&state) * (double)n);
    if (chosen >= n) {
        chosen = n - 1;
    }
    for (int c = 0; c < k; ++c) {
        const double* point = data + chosen * (size_t)d;
        memcpy(centroids + (size_t)c * d, point, (size_t)d * sizeof(*point));
        if (c + 1 == k) {
            break;
        }

        nearest[chosen] = -1.0;  /* Đánh dấu dòng đã chọn. */
        double total = 0.0;
        size_t first_unused = n;
        size_t last_positive = n;
        for (size_t i = 0; i < n; ++i) {
            if (nearest[i] < 0.0) {
                continue;
            }
            if (first_unused == n) {
                first_unused = i;
            }
            double distance = 0.0;
            for (int j = 0; j < d; ++j) {
                double diff = data[i * (size_t)d + j] - point[j];
                distance += diff * diff;
            }
            if (!isfinite(distance)) {
                free(nearest);
                return -1;
            }
            if (distance < nearest[i]) {
                nearest[i] = distance;
            }
            if (nearest[i] > 0.0) {
                total += nearest[i];
                last_positive = i;
            }
        }
        if (!isfinite(total)) {
            free(nearest);
            return -1;
        }
        if (total == 0.0) {
            // Các tọa độ còn lại đã được đại diện, chọn một dòng chưa dùng.
            chosen = first_unused;
            continue;
        }

        double threshold = uniform_unit(&state) * total;
        double cumulative = 0.0;
        chosen = last_positive;  /* Dự phòng sai số làm tròn. */
        for (size_t i = 0; i < n; ++i) {
            if (nearest[i] > 0.0) {
                cumulative += nearest[i];
                if (cumulative > threshold) {
                    chosen = i;
                    break;
                }
            }
        }
    }
    free(nearest);
    return 0;
}

int init_kmeans_centroids(const double* data, double* centroids, size_t n,
                          int d, int k, unsigned int seed, KmeansInitMethod method) {
    if (!data || !centroids || d <= 0 || k <= 0 || n < (size_t)k ||
        n > SIZE_MAX / sizeof(double) / (size_t)d) {
        return -1;
    }
    switch (method) {
        case KMEANS_INIT_RANDOM:
            return init_random_centroids(data, centroids, n, d, k, seed);
        case KMEANS_INIT_PLUS_PLUS:
            return init_plus_plus(data, centroids, n, d, k, seed);
        default:
            return -1;
    }
}

const char* kmeans_init_name(KmeansInitMethod method) {
    return method == KMEANS_INIT_PLUS_PLUS ? "kmeans++" : "random";
}

int parse_kmeans_init_options(int* argc, char* argv[], KmeansInitMethod* method,
                              unsigned int* seed) {
    *method = KMEANS_INIT_RANDOM;
    *seed = 17;
    int out = 5;
    for (int i = 5; i < *argc; ++i) {
        if (strcmp(argv[i], "--init") == 0) {
            if (++i >= *argc) {
                return -1;
            }
            if (strcmp(argv[i], "kmeans++") == 0) {
                *method = KMEANS_INIT_PLUS_PLUS;
            } else if (strcmp(argv[i], "random") == 0) {
                *method = KMEANS_INIT_RANDOM;
            } else {
                return -1;
            }
        } else if (strcmp(argv[i], "--seed") == 0) {
            if (++i >= *argc || argv[i][0] < '0' || argv[i][0] > '9') {
                return -1;
            }
            errno = 0;
            char* end;
            unsigned long value = strtoul(argv[i], &end, 10);
            if (errno == ERANGE || *end != '\0' || value > UINT_MAX) {
                return -1;
            }
            *seed = (unsigned int)value;
        } else if (strncmp(argv[i], "--", 2) == 0) {
            return -1;
        } else {
            argv[out++] = argv[i];
        }
    }
    *argc = out;
    argv[out] = NULL;
    return 0;
}
