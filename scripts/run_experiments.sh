#!/usr/bin/env bash
# Chạy từ Git Bash hoặc Bash bằng lệnh bash scripts/run_experiments.sh.
# Dừng ngay khi một bước lỗi để tránh tổng hợp từ dữ liệu chưa đo đủ.
set -euo pipefail
cd "$(dirname "$0")/.."

case "${1:-}" in
    "") [[ $# -eq 0 ]] || exit 2 ;;
    --compare-init) [[ $# -eq 1 ]] || exit 2 ;;
    *) echo "Cách dùng: bash scripts/run_experiments.sh [--compare-init]" >&2; exit 2 ;;
esac

# Có thể đặt PYTHON thành đường dẫn tới Python đã cài NumPy, pandas và Matplotlib.
PYTHON_CHECK='import numpy, pandas, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot'
if [[ -z "${PYTHON:-}" ]]; then
    if command -v python3 >/dev/null && python3 -c "$PYTHON_CHECK" 2>/dev/null; then
        PYTHON=python3
    else
        PYTHON=python
    fi
fi
# Kiểm tra các thư viện trước khi bắt đầu các lượt đo tốn thời gian.
export PYTHONUTF8=1
"$PYTHON" -c "$PYTHON_CHECK"
# -B buộc biên dịch lại cả bốn chương trình với cờ hiện tại trong Makefile.
if command -v mingw32-make >/dev/null 2>&1; then
    mingw32-make -B all
else
    make -B all
fi
if [[ $# -eq 0 ]]; then
    "$PYTHON" scripts/benchmark.py
fi
"$PYTHON" scripts/benchmark.py --compare-init
"$PYTHON" scripts/plot_results.py
echo "Đã xuất biểu đồ trong plots/ và bảng tổng kết trong results/tong_ket.md"
