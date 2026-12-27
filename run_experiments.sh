#!/usr/bin/env bash
# Chạy từ Git Bash hoặc Bash bằng lệnh bash scripts/run_experiments.sh.
# Dừng ngay khi một bước lỗi để tránh tổng hợp từ dữ liệu chưa đo đủ.
set -euo pipefail
cd "$(dirname "$0")/.."

# -B buộc biên dịch lại cả bốn chương trình với cờ hiện tại trong Makefile.
if command -v mingw32-make >/dev/null 2>&1; then
    mingw32-make -B all SHELL=cmd.exe
else
    make -B all
fi

# Có thể đặt PYTHON thành đường dẫn tới Python đã cài NumPy, pandas và Matplotlib.
if [[ -z "${PYTHON:-}" ]]; then
    if command -v python3 >/dev/null && python3 -c "import numpy, pandas, matplotlib" 2>/dev/null; then
        PYTHON=python3
    else
        PYTHON=python
    fi
fi
# Kiểm tra các thư viện trước khi bắt đầu các lượt đo tốn thời gian.
export PYTHONUTF8=1
"$PYTHON" -c "import numpy, pandas, matplotlib"
"$PYTHON" scripts/benchmark.py "$@"
"$PYTHON" scripts/plot_results.py
echo "Đã xuất biểu đồ trong plots/ và bảng tổng kết trong results/tong_ket.md"
