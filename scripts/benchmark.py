"""Chạy benchmark từ thư mục gốc và chỉ công bố CSV khi đo đủ các cấu hình."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

THREADS = (1, 2, 4, 8, 12, 16)
KMEANS = ("n/n_10000", "base", "n/n_1000000", "d/d_2", "d/d_10", "k/k_3", "k/k_10")
DOT = ("small", "medium", "large")
RESULTS = Path("results")


def measure(task, source, threads, output, samples=None, init_method='random', seed=17):
    """Đo bản tuần tự và từng cấu hình OpenMP trên cùng một tệp đầu vào.

    task chọn chương trình kmeans hoặc dot, source trỏ tới tệp CSV và
    threads liệt kê số luồng cần đo. Mỗi cấu hình chạy một lượt làm nóng
    và ghi năm lượt đo vào output. Thư mục samples nhận mẫu phân cụm 2D.
    Nếu chương trình C trả mã lỗi, subprocess.run sẽ dừng đợt đo.
    """
    label = source.stem
    task_name = "K-means" if task == "kmeans" else "Tích vô hướng"
    thread_list = ", ".join(map(str, threads))
    print(f"Đang đo {task_name}: bộ dữ liệu {label}; OpenMP {thread_list} luồng.", flush=True)
    # p = 0 chỉ dùng để chọn bản tuần tự. p = 1 chạy OpenMP một luồng.
    for p in (0, *threads):
        mode = "par" if p else "seq"
        exe = Path("bin") / f"{task}_{mode}"
        if os.name == "nt":
            exe = exe.with_suffix(".exe")
        args = [exe, source]
        if task == "kmeans":
            args.append("blobs")
        args.append(label)
        for run in range(6):
            # Lượt 0 làm nóng. Lưu mẫu 2D ở lượt này để loại chi phí ghi khỏi số đo.
            command = [*args, str(run), output if run else "none"]
            if task == "kmeans":
                suffix = f"_{p}t" if p else ""
                sample = "none"
                if samples is not None and not run and label == "d_2":
                    sample = samples / f"sample_{mode}_blobs_d_2{suffix}.csv"
                command.append(sample)
            if p:
                command.append(str(p))
            if task == "kmeans":
                command.extend(("--init", init_method, "--seed", str(seed)))
            subprocess.run(command, check=True)


def main():
    """Chuẩn bị dữ liệu và xuất kết quả sau khi đo đủ các cấu hình của từng bài.

    Nếu thiếu tệp hoặc có tệp rỗng, gọi lại trình sinh dữ liệu cho cả bài đó.
    """
    parser = argparse.ArgumentParser(description="Chạy thực nghiệm K-means và tích vô hướng.")
    parser.add_argument("--compare-init", action="store_true",
                        help="So sánh hai cách khởi tạo trên base.csv qua seed 17–26.")
    options = parser.parse_args()
    # Tắt tự điều chỉnh số luồng của OpenMP. Lịch chia khối do mã C quyết định.
    os.environ["OMP_DYNAMIC"] = "FALSE"
    RESULTS.mkdir(exist_ok=True)
    if options.compare_init:
        compare_initializations()
        return
    for task, folder, labels, filename in (
        ("kmeans", "kmeans/sweep", KMEANS, "kmeans_sweep_results.csv"),
        ("dot", "dot_product", DOT, "dot_results.csv"),
    ):
        paths = [Path("data") / folder / f"{label}.csv" for label in labels]
        if any(not path.exists() or not path.stat().st_size for path in paths):
            subprocess.run([sys.executable, "scripts/generate_data.py", task], check=True)
        # Ghi tạm để giữ được CSV của lần chạy trước nếu một cấu hình gặp lỗi.
        with TemporaryDirectory(dir=RESULTS) as tmp:
            output = Path(tmp) / filename
            for source in paths:
                # Khảo sát D, K ở 16 luồng. Các mức N và tệp mốc dùng đủ sáu mức luồng.
                threads = (16,) if source.stem.startswith(("d_", "k_")) else THREADS
                measure(task, source, threads, output, Path(tmp))
            for sample in Path(tmp).glob("sample_*.csv"):
                destination = RESULTS / "kmeans_sweep_samples" / sample.name
                destination.parent.mkdir(exist_ok=True)
                sample.replace(destination)
            output.replace(RESULTS / filename)
            print(f"Đã lưu kết quả: {RESULTS / filename}", flush=True)


def compare_initializations():
    """Đo hai cách khởi tạo với cùng seed ở bản tuần tự và OpenMP 16 luồng."""
    source = Path("data/kmeans/sweep/base.csv")
    if not source.is_file() or source.stat().st_size == 0:
        subprocess.run([sys.executable, "scripts/generate_data.py", "kmeans"], check=True)
    with TemporaryDirectory(dir=RESULTS) as tmp:
        output = Path(tmp) / "kmeans_init_results.csv"
        for seed in range(17, 27):
            for method in ("random", "kmeans++"):
                method_name = "ngẫu nhiên" if method == "random" else "K-means++"
                print(f"Đang so sánh khởi tạo {method_name}, hạt giống {seed}.", flush=True)
                measure("kmeans", source, (16,), output, init_method=method, seed=seed)
        output.replace(RESULTS / output.name)
        print(f"Đã lưu kết quả: {RESULTS / output.name}", flush=True)


if __name__ == "__main__":
    main()
