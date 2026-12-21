import argparse
import os
import sys
from pathlib import Path
from shutil import copyfileobj

import numpy as np


def write_kmeans_data(path, points, k):
    """Ghi dòng N,D,K và mỗi điểm trên một dòng CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    n, d = points.shape
    with path.open("w", encoding="utf-8", newline="") as output:
        output.write(f"{n},{d},{k}\n")
        np.savetxt(output, points, delimiter=",", fmt="%.6f")
    print(f"Đã sinh {path} (N={n}, D={d}, K={k})")


def copy_kmeans_with_k(source, path, k):
    """Sao chép nguyên các dòng tọa độ và ghi K vào tệp mới."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as original, path.open("wb") as output:
        n, d, _ = original.readline().decode("ascii").strip().split(",")
        output.write(f"{n},{d},{k}\n".encode("ascii"))
        copyfileobj(original, output)
    print(f"Đã sinh {path} (N={n}, D={d}, K={k})")


def generate_kmeans_data(root=Path("data/kmeans/sweep"), seed=18):
    """Sinh bảy bộ khảo sát từ một mẫu gồm năm cụm Gaussian."""
    total_points = 1_000_000
    base_points = 100_000
    base_dimensions = 5
    cluster_count = 5

    rng = np.random.default_rng(seed)
    centers = rng.uniform(0.0, 100.0, size=(cluster_count, 10))
    labels = np.tile(np.arange(cluster_count), total_points // cluster_count)
    rng.shuffle(labels)
    # Mỗi chiều có cùng độ lệch chuẩn 2. Mỗi hàng thuộc một tâm duy nhất.
    points = centers[labels] + rng.normal(0.0, 2.0, size=(total_points, 10))
    base_file = root / "base.csv"

    write_kmeans_data(base_file, points[:base_points, :base_dimensions], cluster_count)
    write_kmeans_data(root / "n/n_10000.csv", points[:10_000, :base_dimensions], cluster_count)
    write_kmeans_data(root / "n/n_1000000.csv", points[:, :base_dimensions], cluster_count)
    write_kmeans_data(root / "d/d_2.csv", points[:base_points, :2], cluster_count)
    write_kmeans_data(root / "d/d_10.csv", points[:base_points], cluster_count)
    for k in (3, 10):
        copy_kmeans_with_k(base_file, root / f"k/k_{k}.csv", k)


def generate_dot_product_data(
    file_name, 
    size, 
    low = 0.0, 
    high = 100.0, 
    seed = 17
):
    """
    Hàm sinh dữ liệu cho bài toán tích vô hướng 2 vector:
    - Sinh 2 vector A, B
    - Ghi kết quả vào file CSV
    """
    print(f"Đang sinh dữ liệu tích vô hướng cho vector {size} thành phần -> {file_name}")
    # Thực hiện sinh 2 vector A, B
    np.random.seed(seed)
    A = np.random.uniform(low, high, size)
    B = np.random.uniform(low, high, size)

    # Thực hiện tạo file (nếu chưa có file) và tiến hành ghi dữ liệu
    os.makedirs(os.path.dirname(file_name), exist_ok = True)
    with open(file_name, "w", encoding = "utf-8") as f:
        f.write(f"{size}\n")
        np.savetxt(f, [A], delimiter = ",", fmt = "%.6f")
        np.savetxt(f, [B], delimiter = ",", fmt = "%.6f")

    print(f"Dữ liệu TVH đã lưu vào {file_name}")


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Sinh dữ liệu thực nghiệm.")
    parser.add_argument(
        "dataset", choices=("all", "kmeans", "dot"), nargs="?", default="all",
        help="Chọn bộ dữ liệu cần sinh. Mặc định sinh cả hai bài.",
    )
    args = parser.parse_args()

    if args.dataset in ("all", "kmeans"):
        generate_kmeans_data()
    if args.dataset in ("all", "dot"):
        for size_label, size in (("small", 100_000), ("medium", 5_000_000), ("large", 20_000_000)):
            generate_dot_product_data(f"data/dot_product/{size_label}.csv", size)
