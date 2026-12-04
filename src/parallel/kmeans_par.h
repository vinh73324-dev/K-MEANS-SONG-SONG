#ifndef KMEANS_PAR_H
#define KMEANS_PAR_H

#include "../sequential/kmeans_seq.h" // Tái sử dụng struct KMeansResult, macro IDX và hàm free_kmeans_result

/**
 * @brief Thực thi thuật toán phân cụm K-means phiên bản SONG SONG sử dụng OpenMP.
 *        Áp dụng kỹ thuật tích lũy cục bộ theo luồng (Thread-Local Accumulation)
 *        để tránh Race Condition và False Sharing.
 * 
 * @param data        Mảng 1D phẳng chứa dữ liệu đầu vào kích thước (N * D).
 * @param n           Số điểm dữ liệu (N).
 * @param d           Số chiều dữ liệu (D).
 * @param k           Số lượng cụm cần phân chia (K).
 * @param max_iter    Số vòng lặp tối đa cho phép.
 * @param tol         Ngưỡng sai số hội tụ (epsilon) của độ dịch chuyển tâm cụm.
 * @param seed        Hạt giống sinh số ngẫu nhiên (cần đặt giống bản tuần tự để đối chiếu).
 * @param num_threads Số luồng OpenMP thực thi song song.
 * @return            Cấu trúc KMeansResult chứa kết quả phân cụm, SSE, số vòng lặp và thời gian.
 */
KMeansResult run_kmeans_par(
    const double* data, 
    size_t n, 
    int d, 
    int k,
    int max_iter, double tol, unsigned int seed,
    int num_threads);

#endif