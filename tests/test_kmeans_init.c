#include "kmeans_init.h"
#include <assert.h>
#include <string.h>

int main(void) {
    double data[100], a[100], b[100];
    for (int i = 0; i < 100; ++i) data[i] = i;
    for (int method = KMEANS_RANDOM; method <= KMEANS_PLUS_PLUS; ++method) {
        assert(init_kmeans_centroids(data, a, 100, 1, 100, 17, method) == 0);
        assert(init_kmeans_centroids(data, b, 100, 1, 100, 17, method) == 0);
        assert(memcmp(a, b, sizeof(a)) == 0);
        int seen[100] = {0};
        for (int i = 0; i < 100; ++i) {
            int value = (int)a[i];
            assert(value >= 0 && value < 100 && !seen[value]);
            seen[value] = 1;
        }
        assert(init_kmeans_centroids(data, b, 100, 1, 100, 26, method) == 0);
        assert(memcmp(a, b, sizeof(a)) != 0);
    }
    assert(init_kmeans_centroids(data, a, 100, 1, 101, 17, KMEANS_RANDOM) != 0);
    return 0;
}
