#!/usr/bin/env bash
set -e  # Dừng ngay lập tức nếu có bất kỳ lệnh nào báo lỗi

# ==============================================================================
# CẤU HÌNH THỰC NGHIỆM CHUNG
# ==============================================================================
SIZES=("small" "medium" "large")
KMEANS_TYPES=("blobs" "uniform" "varied_std")
THREADS_LIST=(1 2 4 8 12 16)   # Điều chỉnh theo số luồng CPU thực tế của máy
NUM_RUNS=5               # Số lần chạy lặp lại mỗi cấu hình để lấy trung bình

RESULTS_DIR="results"
SAMPLES_DIR="$RESULTS_DIR/samples"
KMEANS_CSV="$RESULTS_DIR/kmeans_results.csv"
DOT_CSV="$RESULTS_DIR/dot_results.csv"

# Tự động nhận diện đuôi .exe trên Windows (MSYS2 / Git Bash)
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OS" == "Windows_NT" ]]; then
    EXT=".exe"
else
    EXT=""
fi

BIN_KMEANS_SEQ="./bin/kmeans_seq${EXT}"
BIN_KMEANS_PAR="./bin/kmeans_par${EXT}"
BIN_DOT_SEQ="./bin/dot_seq${EXT}"
BIN_DOT_PAR="./bin/dot_par${EXT}"

# ==============================================================================
# 0. KIỂM TRA & SINH DỮ LIỆU TỰ ĐỘNG (NẾU CHƯA CÓ)
# ==============================================================================
echo "=========================================================="
echo "0. KIEM TRA DU LIEU DAU VAO"
echo "=========================================================="
if [ ! -f "data/kmeans/blobs/large.csv" ] || [ ! -f "data/dot_product/large.csv" ]; then
    echo "[INFO] Chua co du lieu day du. Dang chay scripts/generate_data.py..."
    python scripts/generate_data.py
else
    echo "[INFO] Du lieu da san sang. Bo qua buoc sinh lai."
fi

# ==============================================================================
# 1. BIÊN DỊCH TOÀN BỘ DỰ ÁN (K-MEANS + DOT PRODUCT)
# ==============================================================================
echo "=========================================================="
echo "1. BIEN DICH MA NGUON (BUILD ALL)"
echo "=========================================================="
if command -v mingw32-make &> /dev/null; then
    mingw32-make all
else
    make all
fi

mkdir -p "$RESULTS_DIR" "$SAMPLES_DIR"
rm -f "$KMEANS_CSV" "$DOT_CSV" "$SAMPLES_DIR"/*.csv

# ==============================================================================
# 2. CHẠY NHÁP LÀM NÓNG CACHE (WARM-UP RUN)
# ==============================================================================
echo ""
echo "=========================================================="
echo "2. CHAY NHAP LAM NONG CACHE (WARM-UP)"
echo "=========================================================="
if [ -f "data/kmeans/blobs/small.csv" ]; then
    "$BIN_KMEANS_SEQ" "data/kmeans/blobs/small.csv" blobs small 0 none none > /dev/null
    "$BIN_KMEANS_PAR" "data/kmeans/blobs/small.csv" blobs small 0 none none 4 > /dev/null
fi
if [ -f "data/dot_product/small.csv" ]; then
    "$BIN_DOT_SEQ" "data/dot_product/small.csv" small 0 none > /dev/null
    "$BIN_DOT_PAR" "data/dot_product/small.csv" small 0 none 4 > /dev/null
fi
echo "[INFO] Warm-up hoan tat!"

# ==============================================================================
# 3. THỰC NGHIỆM BÀI CHUNG A1: TÍCH VÔ HƯỚNG (DOT PRODUCT)
# ==============================================================================
echo ""
echo "=========================================================="
echo "3. THUC NGHIEM DOT PRODUCT ($NUM_RUNS LAN / CAU HINH)"
echo "=========================================================="

for size in "${SIZES[@]}"; do
    INPUT_DOT="data/dot_product/${size}.csv"
    if [ ! -f "$INPUT_DOT" ]; then
        echo "[WARN] Khong tim thay file: $INPUT_DOT -> Bo qua!"
        continue
    fi

    echo ">>> Dot Product - Kich thuoc: ${size} ($INPUT_DOT) <<<"

    # Bản tuần tự
    for (( run=1; run<=NUM_RUNS; run++ )); do
        "$BIN_DOT_SEQ" "$INPUT_DOT" "$size" "$run" "$DOT_CSV"
    done

    # Bản song song OpenMP
    for t in "${THREADS_LIST[@]}"; do
        for (( run=1; run<=NUM_RUNS; run++ )); do
            "$BIN_DOT_PAR" "$INPUT_DOT" "$size" "$run" "$DOT_CSV" "$t"
        done
    done
done

# ==============================================================================
# 4. THỰC NGHIỆM BÀI CHÍNH: PHÂN CỤM K-MEANS
# ==============================================================================
echo ""
echo "=========================================================="
echo "4. THUC NGHIEM K-MEANS ($NUM_RUNS LAN / CAU HINH)"
echo "=========================================================="

for dtype in "${KMEANS_TYPES[@]}"; do
    for size in "${SIZES[@]}"; do
        INPUT_KM="data/kmeans/${dtype}/${size}.csv"
        if [ ! -f "$INPUT_KM" ]; then
            echo "[WARN] Khong tim thay file: $INPUT_KM -> Bo qua!"
            continue
        fi

        echo ">>> K-means - Bo du lieu: ${dtype} - ${size} ($INPUT_KM) <<<"

        # Bản tuần tự (xuất sample tại run=1 của tập small)
        for (( run=1; run<=NUM_RUNS; run++ )); do
            if [[ "$size" == "small" && "$run" -eq 1 ]]; then
                SAMPLE_FILE="$SAMPLES_DIR/sample_seq_${dtype}_${size}.csv"
            else
                SAMPLE_FILE="none"
            fi
            "$BIN_KMEANS_SEQ" "$INPUT_KM" "$dtype" "$size" "$run" "$KMEANS_CSV" "$SAMPLE_FILE"
        done

        # Bản song song OpenMP (xuất sample tại run=1, 4 luồng của tập small)
        for t in "${THREADS_LIST[@]}"; do
            for (( run=1; run<=NUM_RUNS; run++ )); do
                if [[ "$size" == "small" && "$run" -eq 1 && "$t" -eq 4 ]]; then
                    SAMPLE_FILE="$SAMPLES_DIR/sample_par_${dtype}_${size}_${t}t.csv"
                else
                    SAMPLE_FILE="none"
                fi
                "$BIN_KMEANS_PAR" "$INPUT_KM" "$dtype" "$size" "$run" "$KMEANS_CSV" "$SAMPLE_FILE" "$t"
            done
        done
    done
done

echo ""
echo "=========================================================="
echo "HOAN TAT TOAN BO THUC NGHIEM!"
echo "- Ket qua Dot Product: $DOT_CSV"
echo "- Ket qua K-means:     $KMEANS_CSV"
echo "- Cac file Sample:     $SAMPLES_DIR/"
echo "=========================================================="